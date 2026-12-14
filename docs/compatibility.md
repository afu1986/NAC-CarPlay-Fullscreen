# Compatibility and validation

The installer targets PSA NAC Wave 4 head units with a WHD 1920×720 panel. Match the head unit configuration rather than the make, model, or model year alone.

| Configuration | Firmware gate | Vehicle evidence |
| --- | --- | --- |
| NAC Wave 4, `42.03.31.32`, WHD 1920×720 | Combined CarPlay and Android Auto profile. | Fullscreen and wired Android Auto auto-entry tested on a bench unit. |
| NAC Wave 4, `44.07.33.32`, WHD 1920×720 | Combined CarPlay and Android Auto profile. | Fullscreen and wired Android Auto auto-entry tested on one vehicle. |
| Other NAC `44.x.x.x`, WHD 1920×720 | Legacy CarPlay-only profile with matching file hashes and mounts. | No vehicle result established for this group. |
| Other `42.x.x.x` releases, non-WHD panels, RCC and IVI | Outside this installer’s scope. | No support claim. |

Vehicle model and year are omitted because the published evidence establishes the head unit and panel. [Submit a compatibility report](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new?template=compatibility-report.md).

## CarPlay display size on 44.07.33.32

The same CarPlay library is installed for both WHD screens. The NAC selects a display profile at runtime from its configured display timing, vehicle brand, and model line (carline). Both profiles advertise a `1920×720` video stream. The patch sets the physical width in each profile's existing firmware branch, alongside its stock physical height.

| Firmware display profile | WHD screen | Advertised physical size |
| --- | --- | --- |
| 4 | 10.25-inch | 243 × 91 mm |
| 5 | 12.3-inch | 291 × 109 mm |

- A separate test using 243 × 91 mm on a 10.25-inch NAC Wave 4 running `44.07.33.32` corrected horizontal compression while keeping CarPlay fullscreen.
- The new profile-dependent patch was verified offline against the matching stock `libCarPlayAL.so.1.0.0`. Both installer recipes produced the same expected SHA-256.
- The 12.3-inch profile retains the previously advertised 291 × 109 mm.

## What has been observed

- The changes expand the CarPlay video declaration from **1200×720** to **1920×720**. The combined profile checks 37 targets, including the screen-area configuration. Wired Android Auto auto-entry waits for a confirmed safe foreground and gear state.
- The vehicle report covers fullscreen after power cycling and reversing image proportions. Factory sidebars may disappear when opening the factory menu or shifting directly from CarPlay into reverse. A DS icon may linger after a cold start. A captured composite and the physical right edge can differ. Edge touch targets still need full validation.
- Native Windows has been exercised with simulated deployment and OpenSSH transport tests. The Windows-to-vehicle installation and restore path is pending validation. The terminal images in the READMEs show a simulation.

## How to interpret a check

`--validate-payload` checks bundled assets offline. `--check` uses temporary space on an authorized NAC to confirm firmware metadata, panel mode, file hashes, mount layout and installation state. Neither test establishes how the interface will behave on an untested car. Store only anonymized report details in public issues.

The [projection profiles](../components/projection/) and [firmware tests](../tests/test_firmware.py) describe the conditions the program enforces.
