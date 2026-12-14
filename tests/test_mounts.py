"""Regression tests for the shared mount checks used by both profiles."""

from itertools import product
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import main


MOUNTS = main.projection.DIRECTORY / "mounts.sh"
ROOTS = (("ubi0_51", "ubifs"), ("/dev/ubi0_51", "ubifs"), ("/dev/mmcblk1p6", "ext4"))
MEDIA = "/dev/mmcblk1p2 /mnt/mmc_ovip ext4 ro,noatime 0 0\n"
INITIAL = "rootfs / rootfs rw 0 0\n"


@unittest.skipUnless(shutil.which("sh"), "POSIX shell required")
class MountTests(unittest.TestCase):
    def shell(self, body, mount_table):
        with tempfile.TemporaryDirectory() as temporary:
            fixture = Path(temporary) / "mounts"
            fixture.write_text(mount_table, encoding="ascii")
            return subprocess.run(
                ["sh", "-ec", '. "$1"; shift; ' + body, "nac-test",
                 MOUNTS.as_posix(), fixture.as_posix()],
                capture_output=True, text=True,
            )

    def test_detects_nand_and_emmc_in_both_modes(self):
        for (device, filesystem), access in product(ROOTS, ("ro", "rw")):
            with self.subTest(device=device, access=access):
                table = INITIAL + f"{device} / {filesystem} {access},relatime 0 0\n" + MEDIA
                result = self.shell('detect_root_mount any "$1"', table)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.strip(), f"{device} {filesystem} {access}")
                result = self.shell('detect_root_mount ro "$1"', table)
                self.assertEqual(result.returncode == 0, access == "ro", result.stderr)

    def test_remount_uses_the_detected_device_and_filesystem(self):
        for device, filesystem in ROOTS:
            with self.subTest(device=device):
                result = self.shell(
                    'mount() { printf "%s\\n" "$*"; }; '
                    'root=$(detect_root_mount any "$1"); set -- $root; '
                    'root_device=$1; root_fs=$2; remount_root rw; remount_root ro',
                    INITIAL + f"{device} / {filesystem} ro 0 0\n" + MEDIA,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(result.stdout.splitlines(), [
                    f"-t {filesystem} -o remount,rw {device} /",
                    f"-t {filesystem} -o remount,ro {device} /",
                ])

    def test_rejects_wrong_partition_type_mode_and_hidden_root(self):
        for rows in (
            "/dev/mmcblk1p5 / ext4 ro 0 0\n",
            "/dev/mmcblk1p6 / ubifs ro 0 0\n",
            "/dev/mmcblk1p6 / ext4 noatime 0 0\n",
            "/dev/mmcblk1p6 / ext4 ro 0 0\noverlay / overlay ro 0 0\n",
            "",
        ):
            with self.subTest(rows=rows):
                result = self.shell('detect_root_mount any "$1"', INITIAL + rows + MEDIA)
                self.assertNotEqual(result.returncode, 0)

    def test_media_requires_the_read_only_partition(self):
        for table in (MEDIA, MEDIA.replace("mmcblk1p2", "mmcblk1p3"), MEDIA.replace(" ro,", " rw,")):
            with self.subTest(table=table):
                result = self.shell('verify_mount /dev/mmcblk1p2 /mnt/mmc_ovip ro "" "$1"', table)
                self.assertEqual(result.returncode == 0, table == MEDIA, result.stderr)
