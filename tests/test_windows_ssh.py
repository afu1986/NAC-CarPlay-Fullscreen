"""Regression tests for native Windows SSH trust and reconnect behavior."""

import base64
import hashlib
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import main


class WindowsSshTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="nac ssh test ")
        self.addCleanup(temp.cleanup)
        self.directory = Path(temp.name)
        self.address = "192.168.4.4"
        self.client = main.WindowsConnection(self.address, self.directory / "ctl")
        self.adapter = "00:11:22:33:44:55"
        key = b"Test fixture for the host key data"
        self.key = base64.b64encode(key)
        self.fingerprint = "SHA256:" + base64.b64encode(hashlib.sha256(key).digest()).decode().rstrip("=")

    def scan_line(self, key):
        return self.address.encode() + b" ssh-ed25519 " + key + b"\n"

    def login(self, command, **kwargs):
        trace = Path(command[command.index("-E") + 1])
        trace.write_text(f"debug1: Server host key: ssh-ed25519 {self.fingerprint}\n", encoding="ascii")
        self.assertIn("StrictHostKeyChecking=ask", command)
        self.assertEqual(command[-1], main.HARDWARE_ADDRESS_COMMAND)
        self.assertIsNone(kwargs.get("stdin"))
        return subprocess.CompletedProcess(command, 0, (self.adapter + "\n").encode(), b"")

    def open_client(self, scanned_keys, *, probe_error=None):
        def run(command, **kwargs):
            if command[0] == "ssh-keyscan.exe":
                return subprocess.CompletedProcess(command, 0, scanned_keys, b"")
            if "-E" in command:
                return self.login(command, **kwargs)
            self.assertTrue(command[-1].endswith("; true"))
            self.assertEqual(kwargs["stdin"], subprocess.DEVNULL)
            self.assertIsNone(kwargs["input"])
            self.assertEqual(kwargs["timeout"], main.WINDOWS_SSH_PROBE_TIMEOUT)
            if probe_error is not None:
                raise probe_error
            return subprocess.CompletedProcess(command, 0, b"", b"")

        with (
            patch.object(main.shutil, "which", return_value="installed"),
            patch.object(main.subprocess, "run", run),
            patch.object(main, "progress"),
        ):
            self.client.open()

    def test_only_verified_key_is_pinned_for_operations_and_reboot(self):
        other_key = base64.b64encode(b"untrusted fixture")
        self.open_client(self.scan_line(other_key) + self.scan_line(self.key))
        self.assertEqual(self.client.known_hosts.read_bytes(), self.scan_line(self.key))
        path = self.client.known_hosts.as_posix().replace("%", "%%")
        for reconnect in (False, True):
            command = self.client.command("true", reconnect=reconnect)
            self.assertIn("StrictHostKeyChecking=yes", command)
            self.assertIn("UpdateHostKeys=no", command)
            self.assertIn(f"HostKeyAlias={self.address}", command)
            self.assertIn(f'UserKnownHostsFile="{path}"', command)
            self.assertIn(f'GlobalKnownHostsFile="{path}"', command)
            self.assertNotIn("-S", command)
            self.assertIn(main.HARDWARE_ADDRESS_COMMAND, command[-1])
            self.assertIn(self.adapter, command[-1])
            self.assertTrue(command[-1].endswith("; true"))

    def test_keyscan_mismatch_stops_before_transfer(self):
        with self.assertRaisesRegex(main.InstallerError, "Could not verify"):
            self.open_client(self.scan_line(base64.b64encode(b"different key")))
        self.assertFalse(self.client.known_hosts.exists())

    def test_probe_timeout_reports_the_windows_connection_stage(self):
        timeout = subprocess.TimeoutExpired("ssh.exe", main.WINDOWS_SSH_PROBE_TIMEOUT, stderr=b"test diagnostic")
        with patch.object(main, "DETAILS", True), patch("sys.stderr") as stderr:
            with self.assertRaisesRegex(main.InstallerError, "SSH connection test timed out"):
                self.open_client(self.scan_line(self.key), probe_error=timeout)
        stderr.write.assert_any_call("test diagnostic")

    def test_archive_upload_still_pipes_payload_to_ssh(self):
        self.open_client(self.scan_line(self.key))
        payload = b"archive\x00bytes"
        with patch.object(main.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, b"", b"")) as run:
            self.client.run("tar -xf -", data=payload)
        self.assertIsNone(run.call_args.kwargs["stdin"])
        self.assertEqual(run.call_args.kwargs["input"], payload)

    def test_changed_device_is_rejected_even_after_reboot(self):
        self.open_client(self.scan_line(self.key))
        failure = subprocess.CompletedProcess(
            [], main.DEVICE_CHANGED_STATUS, b"", b"NAC_STATUS DEVICE_CHANGED\n"
        )
        with patch.object(main.subprocess, "run", return_value=failure):
            with self.assertRaisesRegex(main.InstallerError, "adapter identity changed"):
                self.client.run("true")
            with self.assertRaisesRegex(main.InstallerError, "adapter identity changed"):
                main.wait_for_reboot(self.client, "boot-before")

    def test_first_reboot_poll_can_wait_for_adapter_to_appear(self):
        self.open_client(self.scan_line(self.key))
        results = [
            subprocess.TimeoutExpired("ssh", 12),
            subprocess.CompletedProcess([], main.DEVICE_UNAVAILABLE_STATUS, b"", b"NAC_STATUS DEVICE_UNAVAILABLE\n"),
            subprocess.CompletedProcess([], 0, b"boot-after\nenabled\nactive\nactive\nactive\n", b""),
        ]
        with (
            patch.object(main.subprocess, "run", side_effect=results) as run,
            patch.object(main.time, "sleep"),
            patch.object(main, "progress"),
        ):
            self.assertTrue(main.wait_for_reboot(self.client, "boot-before"))
        self.assertEqual(run.call_count, 3)
        self.assertEqual(run.call_args.kwargs["stdin"], subprocess.DEVNULL)

    def test_projection_reboot_checks_hashes_mounts_and_android_auto_service(self):
        self.open_client(self.scan_line(self.key))
        targets = main.projection.load_targets("44.07.33.32")
        result = subprocess.CompletedProcess([], 0, b"boot-after\nenabled\nactive\nactive\nactive\n", b"")
        for root_was_writable, access in ((False, "ro"), (True, "any")):
            with self.subTest(root_was_writable=root_was_writable):
                with patch.object(main.subprocess, "run", return_value=result) as run, patch.object(main, "progress"):
                    self.assertTrue(main.wait_for_reboot(
                        self.client, "boot-before", targets=targets, firmware="44.07.33.32",
                        root_was_writable=root_was_writable,
                    ))
                command = run.call_args.args[0][-1]
                self.assertIn("systemctl is-active --quiet nac-aa-auto-open.service", command)
                self.assertIn(f"detect_root_mount {access} >/dev/null", command)
                self.assertIn("verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip ro", command)
                self.assertIn("sha256sum -c -", command)
                self.assertIsNone(run.call_args.kwargs["stdin"])
                self.assertEqual(
                    run.call_args.kwargs["input"].decode().splitlines(),
                    [f"{item.after}  /{item.path}" for item in targets],
                )


if __name__ == "__main__":
    unittest.main()
