# Compatibility and validation

The installer targets PSA NAC Wave 4 head units with a WHD 1920×720 panel. Match the head unit configuration rather than the make, model, or model year alone.

| Configuration | Compatible profile | Vehicle evidence |
| --- | --- | --- |
| NAC Wave 4, `42.03.31.32`, WHD 1920×720 | CarPlay / Android Auto Fullscreen profile. | Fullscreen and wired Android Auto auto-entry tested on a bench unit. |
| NAC Wave 4, `44.06.44.22`, WHD 1920×720 | CarPlay / Android Auto Fullscreen with centered or 8 px right-margin CarPlay. | Centered projection confirmed on one vehicle. The right-margin update persisted after reboot and the projection services started. |
| NAC Wave 4, `44.07.05.22`, WHD 1920×720 | CarPlay / Android Auto Fullscreen with centered or 8 px right-margin CarPlay. | Both layouts passed 40-target preflight on an eMMC NAC. ARM simulation covered CarPlay geometry and Android Auto foreground handling. In-car projection, touch and reverse handoff remain to be tested. |
| NAC Wave 4, `44.07.33.32`, WHD 1920×720 | CarPlay / Android Auto Fullscreen profile. | Fullscreen and wired Android Auto auto-entry tested on one vehicle. |
| Other NAC Wave 4 firmware, WHD 1920×720 | CarPlay / Android Auto Fullscreen or CarPlay-only profile based on matching file hashes. The storage layout must also pass. | No vehicle result established for this group. |
| Non-WHD panels, other NAC generations, RCC and IVI | Outside this installer’s scope. | No support claim. |

Vehicle model and year are omitted because the published evidence establishes the head unit and panel. [Submit a compatibility report](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new?template=compatibility-report.md).

## CarPlay display size on 44.07.33.32

The patch from [foblas](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/pull/5) uses the factory WHD profile to advertise `243×91 mm` on 10.25-inch displays and `291×109 mm` on 12.3-inch displays. Both profiles advertise `1920×720` video. The full projection and CarPlay-only modes use the same patched library.

The contributor confirmed correct icon proportions and fullscreen output on a 10.25-inch NAC Wave 4. The updated 12.3-inch profile still needs vehicle validation.

## What has been observed

- The changes expand the CarPlay video declaration from **1200×720** to **1920×720**. The CarPlay / Android Auto Fullscreen profile checks 40 targets, including the screen-area configuration. USB insertion triggers wired Android Auto auto-entry, which waits for a confirmed safe foreground and gear state.
- The vehicle report covers fullscreen after power cycling and reversing image proportions. Factory sidebars may disappear when opening the factory menu or shifting directly from CarPlay into reverse. A DS icon may linger after a cold start. A captured composite and the physical right edge can differ. Edge touch targets still need full validation.
- Native Windows has been exercised with simulated deployment and OpenSSH transport tests. The Windows-to-vehicle installation and restore path is pending validation. The terminal images in the READMEs show a simulation.

## How to interpret a check

`--validate-payload` checks bundled assets offline. `--check` uses temporary space on an authorized NAC to confirm firmware metadata, panel mode, file hashes, mount layout and installation state. Neither test establishes how the interface will behave on an untested car. Store only anonymized report details in public issues.

The [projection profiles](../components/projection/) and [firmware tests](../tests/test_firmware.py) describe the conditions the program enforces.
