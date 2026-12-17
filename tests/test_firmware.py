"""Check the firmware family gate independently of patch compatibility."""

import unittest
from types import SimpleNamespace
from unittest.mock import patch

import main
import windows_launcher


class FirmwareTests(unittest.TestCase):
    def test_vehicle_tested_firmware_passes_without_warning(self):
        with patch.object(main, "progress") as progress:
            for firmware in main.projection.FIRMWARES:
                self.assertEqual(
                    main.check_firmware(f'NAME="NAC\nWAVE_W4_NAC Linux"\nVERSION_ID="NAC_SOC_SYS_{firmware}_NAC"\n'),
                    firmware,
                )
        progress.assert_not_called()

    def test_other_wave4_releases_warn_and_continue(self):
        for version, quote in (("44.07.05.23", '"'), ("42.03.33.42", "'"), ("45.01.01.01", "")):
            with self.subTest(version=version), patch.object(main, "progress") as progress:
                release = f'NAME="NAC\nWAVE_W4_NAC Linux"\nVERSION_ID={quote}NAC_SOC_SYS_{version}_NAC{quote}\n'
                self.assertEqual(main.check_firmware(release), version)
                self.assertEqual(progress.call_args.kwargs["firmware"], version)

    def test_wrong_family_or_invalid_metadata_stops(self):
        for release in (
            'NAME="NAC\nWAVE_W3_NAC Linux"\nVERSION_ID="NAC_SOC_SYS_42.03.31.32_NAC"',
            'VERSION_ID="NAC_SOC_SYS_44.07.33.32_NAC"',
            'NAME="NAC\nWAVE_W4_NAC Linux"\nVERSION_ID="NAC_SOC_SYS_44.07.33.32_RCC"',
            'NAME="NAC\nWAVE_W4_NAC Linux"\nVERSION_ID="NAC_SOC_SYS_44.07.33_NAC"',
            'NAME="NAC\nWAVE_W4_NAC Linux"\nVERSION_ID="NAC_SOC_SYS_44.07.33.32_NAC',
            'PRETTY_NAME="NAC_SOC_SYS_44.07.33.32_NAC"',
            'VERSION_ID="NAC_SOC_SYS_44.07.33.32_NAC"\nVERSION_ID="NAC_SOC_SYS_42.03.33.42_NAC"',
        ):
            with self.subTest(release=release), self.assertRaises(main.InstallerError):
                main.check_firmware(release)

    def test_file_hashes_choose_combined_or_carplay_only(self):
        combined = main.projection.load_targets("44.07.33.32")
        carplay_paths = {item.path for item in main.load_targets()}
        combined_map = {item.path: item for item in combined}
        carplay = [combined_map[item.path] if item.path == main.projection.CARPLAY_AL else item
                   for item in main.load_targets()]
        profiles = [("44.07.33.32", combined), (None, carplay)]
        paths = sorted(set(combined_map) | carplay_paths)
        for profile in profiles:
            with self.subTest(profile=profile[0]):
                installed = {item.path: item.allowed[0] for item in profile[1]}
                reply = "".join(f"{path} {installed.get(path, 'absent')}\n" for path in paths).encode()
                self.assertEqual(main.compatible_profile(SimpleNamespace(run=lambda _: reply), profiles), profile)
        reply = "".join(f"{path} {'0' * 64}\n" for path in paths).encode()
        with self.assertRaises(main.ProfileError):
            main.compatible_profile(SimpleNamespace(run=lambda _: reply), profiles)

    def test_right_margin_and_centered_are_distinct_and_support_switching(self):
        for firmware in main.projection.RIGHT_MARGIN_FIRMWARES:
            with self.subTest(firmware=firmware):
                original = main.projection.load_targets(firmware)
                centered = main.projection.load_targets(firmware, layout="centered")
                margin = main.projection.load_targets(firmware, layout="right-margin")
                updated = [(old, new) for old, new in zip(centered, margin) if old.after != new.after]
                self.assertEqual({new.path for _, new in updated}, main.projection.RIGHT_MARGIN_PATHS)
                for old, new in updated:
                    self.assertIn(old.after, new.allowed)
                    self.assertIn(new.after, old.allowed)
                self.assertEqual(len(centered), len(margin))
                self.assertNotEqual(main.profile_manifest(original), main.profile_manifest(centered))
                self.assertNotEqual(main.profile_manifest(centered), main.profile_manifest(margin))
        with self.assertRaises(ValueError):
            main.projection.load_targets("42.03.31.32", layout="right-margin")

    def test_windows_check_and_install_pass_selected_layout(self):
        for inputs, expected in (
            (("1", "2", "192.168.1.100"), ("--check", "--fix-carplay-offset")),
            (("2", "", "192.168.1.100", "1"), ("--install",)),
            (("2", "2", "192.168.1.100", "1"), ("--install", "--fix-carplay-offset")),
        ):
            with self.subTest(inputs=inputs), patch.object(main, "choose_language", return_value="zh-TW"), patch.object(
                main, "LANG", "en"
            ), patch("builtins.input", side_effect=inputs), patch("builtins.print"):
                argv = windows_launcher.menu_arguments()
                self.assertEqual(argv, ["--lang", "zh-TW", "--details", *expected, "192.168.1.100"])
                self.assertEqual(main.arguments(argv).right_margin, "--fix-carplay-offset" in expected)

    def test_offset_flag_alias_retains_the_right_margin_operation_limits(self):
        for flag in ("--right-margin", "--fix-carplay-offset"):
            with self.subTest(flag=flag), patch.object(main, "LANG", "en"):
                for operation in ("--check", "--install"):
                    args = main.arguments(["--lang", "en", operation, flag, "192.168.1.100"])
                    self.assertTrue(args.right_margin)
                    self.assertEqual(args.ip, "192.168.1.100")
                with patch("sys.stderr"), self.assertRaises(SystemExit) as error:
                    main.arguments(["--lang", "en", "--restore", "backup", flag])
                self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
