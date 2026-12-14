"""Check the firmware family gate independently of patch compatibility."""

import unittest
from unittest.mock import patch

import main


class FirmwareTests(unittest.TestCase):
    def test_vehicle_tested_firmware_passes_without_warning(self):
        with patch.object(main, "progress") as progress:
            for firmware in main.projection.FIRMWARES:
                self.assertEqual(
                    main.check_firmware(f'NAME="NAC"\nVERSION_ID="NAC_SOC_SYS_{firmware}_NAC"\n'),
                    firmware,
                )
        progress.assert_not_called()

    def test_other_44_releases_warn_and_continue(self):
        for quote in ('"', "'", ""):
            with self.subTest(quote=quote), patch.object(main, "progress") as progress:
                main.check_firmware(f"VERSION_ID={quote}NAC_SOC_SYS_44.06.44.22_NAC{quote}\n")
                self.assertEqual(progress.call_args.kwargs, {"firmware": "44.06.44.22", "tested": "44.07.33.32"})

    def test_wrong_family_or_invalid_metadata_stops(self):
        for release in (
            'VERSION_ID="NAC_SOC_SYS_42.03.33.42_NAC"',
            'VERSION_ID="NAC_SOC_SYS_45.07.33.32_NAC"',
            'VERSION_ID="NAC_SOC_SYS_144.07.33.32_NAC"',
            'VERSION_ID="NAC_SOC_SYS_44.07.33.32_RCC"',
            'VERSION_ID="NAC_SOC_SYS_44.07.33_NAC"',
            'VERSION_ID="NAC_SOC_SYS_44.07.33.32_NAC',
            'PRETTY_NAME="NAC_SOC_SYS_44.07.33.32_NAC"',
            'VERSION_ID="NAC_SOC_SYS_44.07.33.32_NAC"\nVERSION_ID="NAC_SOC_SYS_42.03.33.42_NAC"',
        ):
            with self.subTest(release=release), self.assertRaises(main.InstallerError):
                main.check_firmware(release)


if __name__ == "__main__":
    unittest.main()
