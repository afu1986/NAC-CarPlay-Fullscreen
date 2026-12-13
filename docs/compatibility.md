# Compatibility and validation

The installer targets PSA NAC Wave 4 head units with a WHD 1920×720 panel. Match the head unit configuration rather than the make, model, or model year alone.

| Configuration | Firmware gate | Vehicle evidence |
| --- | --- | --- |
| EUR NAC Wave 4, `44.07.33.32`, WHD 1920×720 | Eligible. All preflight checks still apply. | One vehicle. Fullscreen persisted after a power cycle. The reversing image kept its normal proportions. |
| Other NAC `44.x.x.x`, WHD 1920×720 | Eligible for checks. Verified file hashes and mount layout must match. | No vehicle result established. `44.06.44.22` was used as a simulated firmware label. |
| `42.x.x.x` (including some Wave 4 releases), non-WHD panels, RCC and IVI | Outside this installer’s scope. | No support claim. |
| Android Auto | Outside this installer’s scope. | Apple CarPlay only. |

Vehicle model and year are omitted because the published evidence establishes the head unit and panel, without a verified vehicle-model record. No community vehicle results are published in this table yet. [Submit a compatibility report](https://github.com/afu1986/NAC-CarPlay-Fullscreen/issues/new?template=compatibility-report.md).

## What has been observed

- The changes expand the CarPlay video declaration from **1200×720** to **1920×720**. The shared factory `ScreenAreas.ini` remains a hash-checked prerequisite. The installer checks 12 targets and can write 11.
- The vehicle report covers fullscreen after power cycling and reversing image proportions. Factory sidebars may disappear when opening the factory menu or shifting directly from CarPlay into reverse. A DS icon may linger after a cold start. A captured composite and the physical right edge can differ. Edge touch targets still need full validation.
- Native Windows has been exercised with simulated deployment and OpenSSH transport tests. The Windows-to-vehicle installation and restore path is pending validation. The terminal images in the READMEs show a simulation.

## How to interpret a check

`--validate-payload` checks bundled assets offline. `--check` uses temporary space on an authorized NAC to confirm firmware metadata, panel mode, file hashes, mount layout and installation state. Neither test establishes how the interface will behave on an untested car. Store only anonymized report details in public issues.

The [patch profile](../components/carplay_fullscreen/44.07.33.32.json) and [firmware tests](../tests/test_firmware.py) describe the conditions the program enforces.
