#!/usr/bin/env python3
"""Install the NAC CarPlay fullscreen component over an existing SSH login."""

import argparse
import base64
import hashlib
import io
import ipaddress
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from datetime import datetime
from pathlib import Path

from components.carplay_fullscreen.profile import (
    DIRECTORY, FIRMWARE, SERVICE, ProfileError, load_targets, sha,
)
from components.projection import profile as projection
from languages import LANGUAGES, MESSAGES

HERE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
VERSION = "0.3.16"
TITLE = "CarPlay / Android Auto Fullscreen"
LIME = "38;5;148"
BANNER = r"""
 ____    ____        _____           _
|  _ \  / ___|      |_   _|   __ _  (_) __      __   __ _   _ __
| | | | \___ \        | |    / _` | | | \ \ /\ / /  / _` | | '_ \
| |_| |  ___) |  _    | |   | (_| | | |  \ V  V /  | (_| | | | | |
|____/  |____/  (_)   |_|    \__,_| |_|   \_/\_/    \__,_| |_| |_|
                      - Justin Tsai (afu1986)
""".strip("\n")
STAGE_PATTERN = r"/tmp/nac-oneclick\.[A-Za-z0-9]+"
HOST_KEY_PATTERN = r"SHA256:[A-Za-z0-9+/]{43}"
HARDWARE_ID_PATTERN = r"[0-9a-f]{64}"
HARDWARE_ADDRESS_COMMAND = "cat /sys/class/net/unifi0/address"
DEVICE_UNAVAILABLE_STATUS = 75
DEVICE_CHANGED_STATUS = 76
WINDOWS_SSH_PROBE_TIMEOUT = 20
DEVICE_STATUS_EVENTS = {
    DEVICE_UNAVAILABLE_STATUS: "DEVICE_UNAVAILABLE",
    DEVICE_CHANGED_STATUS: "DEVICE_CHANGED",
}
LANG = "en"
DETAILS = False

EVENTS = {
    "PANEL_OK": "Detected a 1920×720 WHD panel.",
    "READ_ONLY": "Verified read-only storage mounts.",
    "ROOT_ALREADY_RW": "System storage is already writable. The tool will leave its mount mode unchanged.",
    "SERVICES_STOP": "Stopping CarPlay services.",
    "ROOT_RW": "Temporarily opening system storage for writing.",
    "MEDIA_RW": "Temporarily opening interface storage for writing.",
    "WRITE": "Installing fullscreen CarPlay, sidebar and touch changes.",
    "RESTORE": "Restoring files from the backup.",
    "TOUCH_ENABLED": "Touch switching is enabled at boot.",
    "TOUCH_DISABLED": "Touch switching is disabled at boot.",
    "WRITE_VERIFIED": "Verified the saved files.",
    "MEDIA_RO": "Interface storage is read-only again.",
    "ROOT_RO": "System storage is read-only again.",
    "SERVICES_START": "Reloading and starting CarPlay services.",
    "UP_TO_DATE": "The NAC already matches the requested state.",
    "ROLLED_BACK": "Reverted the changes from this attempt.",
    "ROLLBACK_FAILED": "Automatic rollback failed. Keep the backup and stop retrying.",
    "UNEXPECTED_TYPE": "Unexpected file type on the NAC.",
    "UNEXPECTED_SERVICE": "Unexpected service startup configuration.",
    "UNSUPPORTED_PANEL": "The NAC panel mode is unsupported.",
    "ROOT_MOUNT_MISMATCH": "Unexpected system mount source or access mode.",
    "MEDIA_MOUNT_MISMATCH": "Unexpected eMMC mount source or access mode.",
    "DATASTORE_MISMATCH": "Unexpected NAC datastore location.",
    "TEST_OVERLAY": "A target is covered by a temporary mount.",
    "UNSUPPORTED_VERSION": "A NAC file differs from the supported states.",
    "DEPLOYMENT_BUSY": "Another deployment holds the NAC lock.",
    "CHANGED_SINCE_BACKUP": "A target changed after the backup was taken.",
    "DEVICE_UNAVAILABLE": "The NAC factory network adapter identity is unavailable.",
    "DEVICE_CHANGED": "The NAC network adapter identity changed between SSH connections.",
    "ANDROID_AUTO_SOURCE_MISMATCH": "Android Auto requires matching stock services and screen-area configuration.",
    "ANDROID_AUTO_EXPERIMENT": "A temporary Android Auto modification is still active.",
    "SYSTEM_INFO_EXPERIMENT": "A temporary system information modification is still active.",
    "SYSTEM_INFO_UPDATE_BUSY": "The NAC is running a software update. Try again once it finishes.",
    "MEDIA_RO_DEFERRED": "The interface storage will be checked after reboot.",
    "ROOT_RO_DEFERRED": "The system storage will be checked after reboot.",
}


class InstallerError(RuntimeError):
    pass


def t(message, **values):
    return MESSAGES[LANG].get(message, message).format(**values)


def neon(text, code):
    if sys.stdout.isatty() and os.environ.get("TERM") != "dumb" and "NO_COLOR" not in os.environ:
        return f"\x1b[{code}m{text}\x1b[0m"
    return text


def show_banner():
    print(neon(f"{t(TITLE)} v{VERSION}", f"1;{LIME}"))
    print(neon(BANNER, f"1;{LIME}"))
    print("NAC root with ESP32 > VLud open-my-nac  https://vlud.net/open-my-nac.html")
    print("技術支援夥伴 [93法系技术工作室] [法系男神 Chunchai Chang]")
    print(neon("----------------------- / / / -----------------------", LIME), flush=True)


def progress(message, **values):
    print(f"{datetime.now():%H:%M:%S}  {t(message, **values)}", flush=True)


def check_firmware(release):
    values = [line.removeprefix("VERSION_ID=") for line in release.splitlines()
              if line.startswith("VERSION_ID=")]
    match = None
    if len(values) == 1:
        match = re.fullmatch(r"""(["']?)NAC_SOC_SYS_([0-9]+(?:\.[0-9]+){3})_NAC(?:-r[0-9]+)?\1""", values[0])
    if match is None or not re.search(r"\bWAVE_W4_NAC\b", release):
        raise InstallerError(t("The head unit did not identify itself as NAC Wave 4."))
    firmware = match[2]
    if firmware not in projection.FIRMWARES:
        progress("Detected {firmware}. Vehicle testing covers only {tested}. The verified file hashes still apply.",
                 firmware=firmware, tested=", ".join(projection.FIRMWARES))
    return firmware


def profile_manifest(targets):
    return "".join(f"{item.path} {item.permissions} {item.after} {','.join(item.allowed)}\n"
                   for item in targets).encode()


def target_hashes(connection, paths):
    paths = sorted(paths)
    arguments = " ".join(shlex.quote("/" + path) for path in paths)
    reply = connection.run(
        f"for p in {arguments}; do "
        'if [ -f "$p" ] && [ ! -L "$p" ]; then d=$(sha256sum "$p") || exit 1; d=${d%% *}; '
        'elif [ ! -e "$p" ] && [ ! -L "$p" ]; then d=absent; else d=unexpected; fi; '
        'printf "%s %s\\n" "${p#/}" "$d"; done'
    ).decode().splitlines()
    rows = [re.fullmatch(r"([a-zA-Z0-9_./@-]+) ([a-f0-9]{64}|absent|unexpected)", line) for line in reply]
    if len(rows) != len(paths) or not all(rows) or {row[1] for row in rows} != set(paths):
        raise InstallerError(t("Could not read or validate the required data."))
    return {row[1]: row[2] for row in rows}


def compatible_profile(connection, profiles):
    installed = target_hashes(connection, {item.path for _, targets in profiles for item in targets})
    closest = None
    for profile in profiles:
        _, targets = profile
        mismatches = [item.path for item in targets if installed[item.path] not in (item.after, *item.allowed)]
        if not mismatches:
            return profile
        if closest is None or len(mismatches) < len(closest):
            closest = mismatches
    raise ProfileError("Unexpected firmware file at {path}.", closest[0])


def build_payload(targets, read, *, full_projection=False, restore_state=None):
    manifest = profile_manifest(targets)
    directory = projection.DIRECTORY if full_projection else DIRECTORY
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w", format=tarfile.GNU_FORMAT) as tar:
        def add(path, data):
            member = tarfile.TarInfo(path)
            member.size = len(data)
            member.mode = 0o644
            tar.addfile(member, io.BytesIO(data))

        add("profile.tsv", manifest)
        add("deploy.sh", (directory / "deploy.sh").read_bytes())
        add("mounts.sh", (projection.DIRECTORY / "mounts.sh").read_bytes())
        for item in targets:
            if restore_state is None:
                data = item.materialize(read)
            else:
                current = restore_state[item.path]
                if current == "absent":
                    continue
                data = read(item.path)
                if sha(data) != current:
                    raise ProfileError("A file changed during restore preflight at {path}.", item.path)
            add("payload/" + item.path, data)
            if full_projection and item.stock_edits is not None:
                if sha(data) == item.before:
                    stock = data
                else:
                    stock = item.stock(item.materialize(lambda _: data))
                add("stock/" + item.path, stock)
    return archive.getvalue(), manifest


class Connection:
    def __init__(self, host, control):
        self.host = f"root@{host}"
        self.control = str(control)
        self.host_key = None

    def open(self):
        trace = Path(self.control).with_name("ssh-host-key.log")
        trace.unlink(missing_ok=True)
        subprocess.run(
            ["ssh", "-C", "-v", "-E", str(trace), "-o", "FingerprintHash=sha256",
             "-o", "StrictHostKeyChecking=ask", "-o", "ConnectTimeout=7",
             "-o", "ControlPersist=90", "-S", self.control, "-MNf", self.host], check=True
        )
        _, self.host_key = verified_host_key(trace)

    def close(self):
        subprocess.run(["ssh", "-S", self.control, "-O", "exit", self.host],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)

    def command(self, command, *, reconnect=False):
        options = ["ssh", "-T", "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes"]
        if reconnect:
            options.extend(("-o", "ConnectTimeout=3"))
        else:
            options.extend(("-o", "ConnectTimeout=7", "-S", self.control))
        return [*options, self.host, command]

    def run(self, command, *, data=None, timeout=None):
        result = subprocess.run(
            self.command(command),
            stdin=subprocess.DEVNULL if data is None else None,
            input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout,
        )
        code = DEVICE_STATUS_EVENTS.get(result.returncode)
        if code and f"NAC_STATUS {code}".encode() in result.stderr.splitlines():
            raise InstallerError(t(EVENTS[code]))
        result.check_returncode()
        return result.stdout

    def deploy(self, stage, mode):
        with tempfile.TemporaryFile() as result:
            command = self.command(f"/bin/sh {stage}/deploy.sh {stage} {mode}")
            with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=result,
                                  stderr=subprocess.PIPE, text=True, encoding="utf-8",
                                  errors="replace") as process:
                for line in process.stderr:
                    prefix, _, code = line.strip().partition(" ")
                    if prefix == "NAC_STATUS" and code in EVENTS:
                        progress(EVENTS[code])
                    elif DETAILS:
                        print(line.rstrip(), file=sys.stderr)
                status = process.wait()
                if status:
                    raise InstallerError(t("The NAC operation failed (exit status {status}).", status=status))
            result.seek(0)
            return result.read()


def verified_host_key(trace):
    match = re.search(
        rf"^debug1: Server host key: (\S+) ({HOST_KEY_PATTERN})\s*$",
        trace.read_text(encoding="utf-8", errors="replace"), re.MULTILINE,
    )
    if match is None:
        raise InstallerError(t("Could not read the verified SSH host key."))
    return match.groups()


class WindowsConnection(Connection):
    """Use fresh OpenSSH sessions pinned to the key and adapter checked at login."""

    def __init__(self, host, control):
        super().__init__(host, control)
        self.address = host
        self.adapter_address = None
        self.known_hosts = control.with_name("nac-known-hosts")
        self.options = ["ssh.exe", "-T", "-p", "22", "-o", "ControlMaster=no", "-o", "ControlPath=none"]

    def open(self):
        for executable in ("ssh.exe", "ssh-keyscan.exe"):
            if shutil.which(executable) is None:
                raise InstallerError(t("Install the Windows OpenSSH Client before connecting. Missing: {executable}.",
                                       executable=executable))
        trace = self.known_hosts.with_name("ssh-host-key.log")
        if DETAILS:
            progress("Opening the initial Windows SSH session to identify the NAC.")
        result = subprocess.run(
            [*self.options, "-v", "-E", str(trace), "-o", "BatchMode=no",
             "-o", "StrictHostKeyChecking=ask", "-o", "FingerprintHash=sha256",
             "-o", "ConnectTimeout=7", self.host, HARDWARE_ADDRESS_COMMAND],
            stdout=subprocess.PIPE,
        )
        if result.returncode and DETAILS and trace.is_file():
            lines = trace.read_text(encoding="utf-8", errors="replace").splitlines()
            print("\n".join(lines[-8:]), file=sys.stderr)
        result.check_returncode()
        key_type, self.host_key = verified_host_key(trace)
        self.adapter_address = parse_hardware_address(result.stdout)
        scan_type = {"ssh-rsa": "rsa", "ssh-ed25519": "ed25519", "ssh-dss": "dsa"}.get(key_type)
        if key_type in {"ecdsa-sha2-nistp256", "ecdsa-sha2-nistp384", "ecdsa-sha2-nistp521"}:
            scan_type = "ecdsa"
        if scan_type is None:
            raise InstallerError(t("This NAC SSH host key type is unsupported on Windows."))
        if DETAILS:
            progress("Verifying the NAC SSH host key for Windows reconnections.")
        scan = subprocess.run(
            ["ssh-keyscan.exe", "-T", "5", "-p", "22", "-t", scan_type, self.address],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        for line in scan.stdout.splitlines():
            fields = line.split()
            if len(fields) != 3 or fields[1] != key_type.encode("ascii"):
                continue
            try:
                key = base64.b64decode(fields[2], validate=True)
            except ValueError:
                continue
            digest = base64.b64encode(hashlib.sha256(key).digest()).decode("ascii").rstrip("=")
            if "SHA256:" + digest == self.host_key:
                self.known_hosts.write_bytes(
                    self.address.encode("ascii") + b" " + fields[1] + b" " + fields[2] + b"\n"
                )
                break
        else:
            raise InstallerError(t("Could not verify the Windows SSH host key for subsequent connections."))

        progress("Testing the Windows SSH connection without prompts.")
        try:
            self.run("true", timeout=WINDOWS_SSH_PROBE_TIMEOUT)
        except subprocess.TimeoutExpired as error:
            if DETAILS and error.stderr:
                print(error.stderr.decode(errors="replace").rstrip(), file=sys.stderr)
            raise InstallerError(t("The Windows SSH connection test timed out after {seconds} seconds.",
                                   seconds=WINDOWS_SSH_PROBE_TIMEOUT)) from error
        except subprocess.CalledProcessError as error:
            if DETAILS and error.stderr:
                print(error.stderr.decode(errors="replace").rstrip(), file=sys.stderr)
            raise InstallerError(t("Windows needs SSH access without repeated password prompts. "
                                   "Load an authorized key into Windows ssh-agent, then try again.")) from error
        if DETAILS:
            progress("Windows SSH connection test passed.")

    def close(self):
        # There is no persistent client process to stop.
        pass

    def command(self, command, *, reconnect=False):
        # Different NAC units can present the same factory SSH host key.
        # Check the adapter on the same session that runs the requested command.
        guarded = (
            f"if ! nac_adapter=$({HARDWARE_ADDRESS_COMMAND}) || [ -z \"$nac_adapter\" ]; then "
            f"printf '%s\\n' 'NAC_STATUS DEVICE_UNAVAILABLE' >&2; exit {DEVICE_UNAVAILABLE_STATUS}; fi; "
            f'if [ "$nac_adapter" != {shlex.quote(self.adapter_address)} ]; then '
            f"printf '%s\\n' 'NAC_STATUS DEVICE_CHANGED' >&2; exit {DEVICE_CHANGED_STATUS}; fi; "
            + command
        )
        pin = self.known_hosts.as_posix().replace("%", "%%")
        return [
            *self.options, "-o", "BatchMode=yes", "-o", "StrictHostKeyChecking=yes",
            "-o", "UpdateHostKeys=no", "-o", f"HostKeyAlias={self.address}",
            "-o", f'UserKnownHostsFile="{pin}"', "-o", f'GlobalKnownHostsFile="{pin}"',
            "-o", f"ConnectTimeout={3 if reconnect else 7}", self.host, guarded,
        ]


def show_summary(report, count):
    match = re.fullmatch(rb"(\d+) (\d+) (enabled|disabled)\n?", report)
    if not match:
        raise InstallerError(t("The NAC returned an invalid check summary."))
    installed, pending = map(int, match.groups()[:2])
    if installed + pending != count:
        raise InstallerError(t("The NAC returned an unexpected number of targets."))
    enabled = match[3] == b"enabled"
    progress("{installed} matching targets, {pending} pending.", installed=installed, pending=pending)
    progress("Touch switching is enabled at boot." if enabled else "Touch switching is disabled at boot.")
    return pending == 0 and enabled


def parse_backup(directory, targets, profile_data):
    if (directory / "profile.tsv").read_bytes() != profile_data:
        raise InstallerError(t("The backup manifest does not match this installer."))
    rows = (directory / "before.tsv").read_text().splitlines()
    records = dict(row.split() for row in rows)
    if len(rows) != len(targets) or set(records) != {item.path for item in targets}:
        raise InstallerError(t("The backup inventory does not match the targets."))
    if any(records[item.path] not in (*item.allowed, item.after) for item in targets):
        raise InstallerError(t("The backup inventory contains an unexpected target hash."))
    backups = {name: value for name, value in records.items() if value != "absent"}
    with tarfile.open(directory / "backup.tar", "r:") as archive:
        members = archive.getmembers()
        if len(members) != len(backups) or {item.name for item in members} != set(backups):
            raise InstallerError(t("The backup archive does not match its inventory."))
        for member in members:
            stream = archive.extractfile(member) if member.isfile() else None
            if stream is None or sha(stream.read()) != backups[member.name]:
                raise InstallerError(t("The backup failed SHA-256 verification."))
    if (directory / "before-link").read_text() not in {"enabled\n", "disabled\n"}:
        raise InstallerError(t("The backup contains an invalid service state."))
    if (directory / "before-dir").read_text() not in {"present\n", "absent\n"}:
        raise InstallerError(t("The backup contains an invalid service directory state."))
    return records


def restore_file_state(connection, targets, backup_records):
    state = target_hashes(connection, {item.path for item in targets})
    for item in targets:
        if state[item.path] not in (item.after, backup_records[item.path]):
            raise ProfileError(
                "The current file at {path} differs from both states recorded by this backup. "
                "Restore newer backups first if you installed another version.",
                item.path,
            )
    return state


def parse_hardware_address(data):
    address = data.decode(errors="replace").strip().lower()
    if not re.fullmatch(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", address):
        raise InstallerError(t("Could not read this NAC’s network adapter identity."))
    octets = bytes.fromhex(address.replace(":", ""))
    if octets == bytes(6) or octets[0] & 3:
        raise InstallerError(t("The NAC returned an invalid factory adapter identity."))
    return address


def hardware_identity(connection):
    address = parse_hardware_address(connection.run(HARDWARE_ADDRESS_COMMAND))
    return sha(b"NAC-unifi0\0" + bytes.fromhex(address.replace(":", "")))


def verify_backup_device(directory, connection):
    key_file = directory / "device-host-key"
    hardware_file = directory / "device-hardware-id"
    if not key_file.is_file() or not hardware_file.is_file():
        raise InstallerError(t("The backup is missing the device identity records."))
    saved_key = key_file.read_text().strip()
    saved_hardware = hardware_file.read_text().strip()
    if not re.fullmatch(HOST_KEY_PATTERN, saved_key) or not re.fullmatch(HARDWARE_ID_PATTERN, saved_hardware):
        raise InstallerError(t("The backup contains an invalid device identity."))
    if saved_key != connection.host_key:
        raise InstallerError(t("The SSH host key differs from the backup."))
    if saved_hardware != hardware_identity(connection):
        raise InstallerError(t("The network adapter identity differs from the backup."))


def transfer_inputs(connection, stage, backup_dir):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w", format=tarfile.GNU_FORMAT) as archive:
        for filename in ("backup.tar", "before.tsv", "before-link", "before-dir"):
            archive.add(backup_dir / filename, arcname=filename)
    connection.run(f"cd {stage} && tar -xf -", data=data.getvalue())


def wait_for_reboot(connection, previous, *, targets=(), firmware=None, root_was_writable=False):
    connection.close()
    status = (
        "export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket; "
        "cat /proc/sys/kernel/random/boot_id; "
        f"systemctl is-enabled {SERVICE}; "
        f"systemctl is-active {SERVICE} ovip-sys-conn-carplayapplication.service oip-pi-dipo.service"
    )
    expected = None
    if targets:
        status = (projection.DIRECTORY / "mounts.sh").read_text(encoding="utf-8") + "\n" + status
        services = [projection.AUTO_SERVICE]
        if firmware in projection.RIGHT_MARGIN_FIRMWARES:
            services.extend(("ovip-sys-connsrv-androidauto.service", "oip-pi-androidauto.service"))
        status += "".join(f" && systemctl is-active --quiet {service}" for service in services)
        root_access = "any" if root_was_writable else "ro"
        status += (
            f" && detect_root_mount {root_access} >/dev/null"
            " && verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip ro"
            " && sha256sum -c - >/dev/null"
        )
        expected = "".join(f"{item.after}  /{item.path}\n" for item in targets).encode()
    started = time.monotonic()
    deadline = started + 150
    next_report = started
    while time.monotonic() < deadline:
        try:
            result = subprocess.run(
                connection.command(status, reconnect=True),
                stdin=subprocess.DEVNULL if expected is None else None,
                input=expected,
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                timeout=12,
            )
        except subprocess.TimeoutExpired:
            result = subprocess.CompletedProcess([], 255, b"", b"")
        if result.returncode == DEVICE_CHANGED_STATUS and b"NAC_STATUS DEVICE_CHANGED" in result.stderr.splitlines():
            raise InstallerError(t(EVENTS["DEVICE_CHANGED"]))
        rows = result.stdout.decode(errors="replace").splitlines()
        if result.returncode == 0 and len(rows) == 5 and rows[0] != previous:
            if rows[1:] == ["enabled", "active", "active", "active"]:
                progress("Reboot confirmed. Touch switching, CarPlay UI and DIPO are active.")
                if targets:
                    progress("Projection files, Android Auto service and storage mounts verified after reboot.")
                return True
        now = time.monotonic()
        if now >= next_report:
            progress("Waiting for the NAC and its services ({seconds} s).", seconds=int(now - started))
            next_report = now + 10
        time.sleep(4)
    progress("Files were written. Reboot verification timed out. Check the current IPv4 and run --check.")
    return False


class Parser(argparse.ArgumentParser):
    def error(self, message):
        print(t("Invalid arguments. Run with --help for usage."), file=sys.stderr)
        self.exit(2, message + "\n")

    def format_help(self):
        return super().format_help().replace("usage:", t("Usage:"), 1)


def choose_language():
    print("1. English  2. Français  3. 繁體中文")
    while True:
        selection = input("Language / Langue / 語言 [1–3, Enter = 1] ").strip()
        if not selection or selection in {"1", "2", "3"}:
            return LANGUAGES[int(selection or "1") - 1]


def arguments(argv=None):
    global LANG
    argv = sys.argv[1:] if argv is None else argv
    chooser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    chooser.add_argument("--lang", choices=LANGUAGES)
    known, _ = chooser.parse_known_args(argv)
    if known.lang:
        LANG = known.lang
    elif (sys.stdin.isatty() and sys.stdout.isatty()
          and not {"--version", "--help", "-h"}.intersection(argv)):
        LANG = choose_language()

    parser = Parser(description=t("Fullscreen phone projection for NAC Wave 4 WHD."),
                    add_help=False, allow_abbrev=False)
    parser._positionals.title = t("Positional arguments")
    parser._optionals.title = t("Options")
    parser.add_argument("-h", "--help", action="help", help=t("Show this help."))
    parser.add_argument("--version", action="version", version=f"{t(TITLE)} {VERSION}",
                        help=t("Show the tool version."))
    parser.add_argument("--lang", choices=LANGUAGES, help=t("Select the tool language."))
    parser.add_argument("ip", nargs="?", help=t("Current NAC IPv4 address."))
    operations = parser.add_mutually_exclusive_group()
    operations.add_argument("--check", action="store_true", help=t("Check compatibility and installation status."))
    operations.add_argument("--install", action="store_true", help=t("Back up and install the component."))
    operations.add_argument("--restore", type=Path, metavar="BACKUP", help=t("Restore a backup from this NAC."))
    operations.add_argument("--validate-payload", action="store_true", help=t("Validate the offline recipe and helpers."))
    parser.add_argument("--right-margin", "--fix-carplay-offset", action="store_true",
                        help=t("Correct CarPlay screen offset with an 8 px right margin and the sidebar touch fix."))
    parser.add_argument("--stock-root", type=Path, metavar="DIRECTORY",
                        help=t("Also verify patched output against local stock files in this directory."))
    parser.add_argument("--no-reboot", action="store_true",
                        help=t("Install and leave the reboot to the operator."))
    parser.add_argument("--details", action="store_true", help=t("Show additional deployment diagnostics."))
    args = parser.parse_args(argv)
    if args.stock_root is not None and not args.validate_payload:
        parser.error("--stock-root requires --validate-payload")
    if args.no_reboot and not args.install:
        parser.error("--no-reboot requires --install")
    if args.right_margin and not (args.check or args.install):
        parser.error("--right-margin / --fix-carplay-offset requires --check or --install")
    if not (args.check or args.install or args.restore or args.validate_payload):
        parser.print_help()
        return None
    if args.validate_payload and args.ip:
        parser.error("--validate-payload does not take an IP address")
    return args


def main(argv=None, *, banner=True):
    global DETAILS
    argv = sys.argv[1:] if argv is None else argv
    args = arguments(argv)
    if args is None:
        return 0
    if banner:
        show_banner()
    DETAILS = args.details
    legacy_targets = load_targets()
    projection_profiles = [(label, projection.load_targets(label, layout="centered"))
                           for label in projection.FIRMWARES]
    margin_profiles = [(label, projection.load_targets(label, layout="right-margin"))
                       for label in projection.RIGHT_MARGIN_FIRMWARES]
    carplay_al = next(item for label, targets in projection_profiles if label == FIRMWARE
                      for item in targets if item.path == projection.CARPLAY_AL)
    carplay_targets = [carplay_al if item.path == projection.CARPLAY_AL else item for item in legacy_targets]
    if args.validate_payload:
        projection.load_v031_restore_targets()
        for _, targets in (*projection_profiles, *margin_profiles):
            progress("Validated recipe structure and bundled helper hashes for {count} targets.", count=len(targets))
        targets = carplay_targets
        progress("Validated recipe structure and bundled helper hashes for {count} targets.", count=len(targets))
        if args.stock_root is not None:
            def read_stock(path):
                data = (args.stock_root / path).read_bytes()
                item = next(target for target in targets if target.path == path)
                if sha(data) != item.before:
                    raise ProfileError("Unexpected firmware file at {path}.", path)
                return data

            build_payload(targets, read_stock)
            progress("Verified all generated payload hashes against local stock files.")
        return 0

    try:
        host = str(ipaddress.IPv4Address((args.ip or input(t("Current NAC IPv4 address: "))).strip()))
    except ipaddress.AddressValueError as error:
        raise InstallerError(t("Enter a valid NAC IPv4 address.")) from error

    backup_dir = args.restore.resolve() if args.restore else None
    windows = sys.platform == "win32"
    connection_type = WindowsConnection if windows else Connection
    with tempfile.TemporaryDirectory(prefix="nac-ssh.", dir=None if windows else "/tmp") as temporary:
        connection = connection_type(host, Path(temporary) / "ctl")
        stage = None
        keep_remote = False
        try:
            progress("Connecting to {host}.", host=connection.host)
            connection.open()
            firmware = check_firmware(connection.run("cat /etc/os-release").decode(errors="replace"))
            profiles = [*projection_profiles, (None, carplay_targets)]
            if backup_dir:
                recorded = (backup_dir / "profile.tsv").read_bytes()
                prior_centered = (FIRMWARE, projection.load_targets(FIRMWARE))
                previous_projection = [
                    (FIRMWARE, projection.load_targets(FIRMWARE, layout=layout, previous_carplay_size=True))
                    for layout in ("centered", "right-margin", None)
                ]
                previous_carplay_al = next(item for item in previous_projection[0][1]
                                           if item.path == projection.CARPLAY_AL)
                previous_carplay = [previous_carplay_al if item.path == projection.CARPLAY_AL else item
                                    for item in legacy_targets]
                projection_layouts = (*projection_profiles, *margin_profiles, prior_centered, *previous_projection)
                previous_startup = [
                    (label, projection.previous_carplay_startup_restore_targets(targets, digest))
                    for label, targets in projection_layouts if label == FIRMWARE
                    for digest in (projection.PREVIOUS_SIDEBAR_RULES, projection.V0314_SIDEBAR_RULES,
                                   projection.V0315_SIDEBAR_RULES)
                ]
                previous_sidebar = [
                    (label, projection.previous_sidebar_restore_targets(targets))
                    for label, targets in (*previous_startup, *projection_layouts)
                ]
                restore_profiles = (
                    *profiles, *margin_profiles, prior_centered, *previous_projection, *previous_startup,
                    *previous_sidebar,
                    (None, previous_carplay), (None, legacy_targets),
                )
                if firmware == FIRMWARE:
                    restore_profiles += ((FIRMWARE, projection.load_v031_restore_targets()),)
                profile = next((entry for entry in restore_profiles
                                if recorded == profile_manifest(entry[1])), None)
                if profile is None:
                    raise InstallerError(t("The backup manifest does not match this installer."))
                verify_backup_device(backup_dir, connection)
            else:
                profile = compatible_profile(connection, margin_profiles if args.right_margin else profiles)
            recipe, targets = profile
            full_projection = recipe is not None
            restore_state = None
            if backup_dir:
                records = parse_backup(backup_dir, targets, profile_manifest(targets))
                restore_state = restore_file_state(connection, targets, records)
            payload, manifest = build_payload(
                targets, lambda path: connection.run(f"cat {shlex.quote('/' + path)}"),
                full_projection=full_projection, restore_state=restore_state,
            )
            progress("Verified SHA-256 for {count} deployment targets.", count=len(targets))
            if DETAILS:
                progress("Staging archive size: {size:,} bytes.", size=len(payload))
            stage = connection.run("mktemp -d /tmp/nac-oneclick.XXXXXX").decode().strip()
            if not re.fullmatch(STAGE_PATTERN, stage):
                raise InstallerError(t("The NAC returned an invalid staging path."))
            connection.run(f"cd {stage} && tar -xf -", data=payload)

            if args.check:
                show_summary(connection.deploy(stage, "check"), len(targets))
                active = connection.run(f"systemctl is-active {SERVICE} || true").strip() == b"active"
                progress("Touch switching is running." if active else "Touch switching is stopped.")
                return 0

            if backup_dir:
                transfer_inputs(connection, stage, backup_dir)
                keep_remote = True
                connection.deploy(stage, "restore")
                keep_remote = False
                progress("Backup restored. Reboot the NAC, then run --check.")
                return 0

            if show_summary(connection.deploy(stage, "backup"), len(targets)):
                progress("Fullscreen CarPlay is already installed.")
                return 0

            backup_root = HERE / "nac-installer-backups"
            backup_root.mkdir(mode=0o700, exist_ok=True)
            backup_dir = Path(tempfile.mkdtemp(prefix=f"{host}-", dir=backup_root))
            for filename in ("backup.tar", "before.tsv", "before-link", "before-dir"):
                (backup_dir / filename).write_bytes(connection.run(f"cat {stage}/{filename}"))
            (backup_dir / "profile.tsv").write_bytes(manifest)
            (backup_dir / "device-host-key").write_text(connection.host_key + "\n", encoding="ascii")
            (backup_dir / "device-hardware-id").write_text(hardware_identity(connection) + "\n", encoding="ascii")
            parse_backup(backup_dir, targets, manifest)
            progress("Verified pre-install backup at {path}.", path=backup_dir)

            keep_remote = True
            if full_projection and not args.no_reboot:
                connection.run(f"touch {stage}/reboot-after-install")
            root_was_writable = connection.deploy(stage, "install").strip() == b"rw"
            keep_remote = False
            connection.run(f"rm -rf {stage}")
            stage = None
            if args.no_reboot:
                progress("Files were written. Reboot the NAC to load the complete change.")
                return 0
            previous = connection.run("cat /proc/sys/kernel/random/boot_id").decode().strip()
            progress("Rebooting the NAC.")
            try:
                connection.run("export DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket; sync; /sbin/reboot")
            except subprocess.CalledProcessError as error:
                # A successful reboot can close SSH before the exit status arrives.
                if error.returncode != 255:
                    raise
            return 0 if wait_for_reboot(
                connection, previous, targets=targets if full_projection else (), firmware=recipe,
                root_was_writable=root_was_writable,
            ) else 3
        finally:
            if stage and keep_remote:
                progress("Kept remote recovery files at {path}.", path=stage)
            if stage and not keep_remote and re.fullmatch(STAGE_PATTERN, stage):
                try:
                    connection.run(f"rm -rf {stage}")
                except subprocess.CalledProcessError:
                    pass
            connection.close()


def run_cli(argv=None, *, banner=True):
    try:
        return main(argv, banner=banner)
    except ProfileError as error:
        progress(str(error), path=error.path)
    except InstallerError as error:
        print(error, file=sys.stderr)
    except subprocess.CalledProcessError as error:
        progress("SSH operation failed (exit status {status}).", status=error.returncode)
        if DETAILS and error.stderr:
            print(error.stderr.decode(errors="replace").rstrip(), file=sys.stderr)
    except (ValueError, EOFError, OSError, KeyError, tarfile.TarError) as error:
        progress("Could not read or validate the required data.")
        if DETAILS:
            print(error, file=sys.stderr)
    except KeyboardInterrupt:
        progress("Operation cancelled.")
    return 1


if __name__ == "__main__":
    raise SystemExit(run_cli())
