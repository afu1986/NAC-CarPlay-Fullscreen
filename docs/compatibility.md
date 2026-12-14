# Compatibility and validation

The installer targets PSA NAC Wave 4 head units with a WHD 1920×720 panel. Match the head unit configuration rather than the make, model, or model year alone.

| Configuration | Firmware gate | Vehicle evidence |
| --- | --- | --- |
| NAC Wave 4, `42.03.31.32`, WHD 1920×720 | Combined CarPlay and Android Auto profile. | Fullscreen and wired Android Auto auto-entry tested on a bench unit. |
| NAC Wave 4, `44.07.33.32`, WHD 1920×720 | Combined CarPlay and Android Auto profile. | Fullscreen and wired Android Auto auto-entry tested on one vehicle. |
| Other NAC `44.x.x.x`, WHD 1920×720 | Legacy CarPlay-only profile with matching file hashes and mounts. | No vehicle result established for this group. |
| Other `42.x.x.x` releases, non-WHD panels, RCC and IVI | Outside this installer’s scope. | No support claim. |

Vehicle model and year are omitted because the published evidence establishes the head unit and panel. [Submit a compatibility report](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new?template=compatibility-report.md).

## What has been observed

- The changes expand the CarPlay video declaration from **1200×720** to **1920×720**. The combined profile checks 37 targets, including the screen-area configuration. Wired Android Auto auto-entry waits for a confirmed safe foreground and gear state.
- The vehicle report covers fullscreen after power cycling and reversing image proportions. Factory sidebars may disappear when opening the factory menu or shifting directly from CarPlay into reverse. A DS icon may linger after a cold start. A captured composite and the physical right edge can differ. Edge touch targets still need full validation.
- Native Windows has been exercised with simulated deployment and OpenSSH transport tests. The Windows-to-vehicle installation and restore path is pending validation. The terminal images in the READMEs show a simulation.

## How to interpret a check

`--validate-payload` checks bundled assets offline. `--check` uses temporary space on an authorized NAC to confirm firmware metadata, panel mode, file hashes, mount layout and installation state. Neither test establishes how the interface will behave on an untested car. Store only anonymized report details in public issues.

The [projection profiles](../components/projection/) and [firmware tests](../tests/test_firmware.py) describe the conditions the program enforces.
