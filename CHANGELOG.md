# Changelog

## 0.3.16

- On the WHD 44.07.33.32 projection profile, the sidebar service follows the next DLT log immediately after normal rotation. It still backs off if the converter fails or the log is temporarily unavailable.
- Writes the Android Auto foreground denial only when the state changes. Positive permissions retain their per-second refresh and expiry checks.
- A temporary vehicle install passed the three-finger menu, CarPlay edge touch and reverse-camera handoff checks. Edge touch was confirmed through vehicle operation. End-to-end input latency was not timed.

## 0.3.15

- Recognizes the factory `AAPP` zone 7 `INTERNET_6003` foreground record on the WHD `44.07.33.32` projection profile. Replay of a vehicle startup capture now hides the factory sidebars for that fullscreen CarPlay view.
- A temporary vehicle install passed the reverse-camera handoff and returned to CarPlay with the sidebars hidden. Full cold-start and wake-up verification is pending. Reinstall your current projection layout to update.

## 0.3.14

- Addresses an intermittent overlay of the factory sidebars at CarPlay startup on the WHD `44.07.33.32` projection profile. When a CarPlay visibility event is missed, the installer’s sidebar service can use the factory foreground record and a valid non-reverse gear signal. The factory menu and parking views retain priority.
- Applies to centered CarPlay and CarPlay screen offset correction. Existing installations can reinstall their current layout to update. Offline event replay passed. Vehicle checks for cold starts, wake-up, edge touch and the reverse-camera handoff are pending.

## 0.3.13

- Makes **CarPlay screen offset correction** easy to find on Windows, macOS and Linux. On panels that clip the right edge, the existing layout leaves an 8 px margin and corrects sidebar touch behavior. Use option 2 in the Windows layout menu or `--fix-carplay-offset` with `--check` and `--install` on the command line. The `--right-margin` flag remains available.

## 0.3.12

- Addresses a Windows hang at “Connecting” by giving non-interactive SSH commands an empty standard input while continuing to stream archive uploads through SSH.
- Shows progress during Windows SSH setup and reports a timeout if the non-interactive connection test takes longer than 20 seconds. If you saw the hang in v0.3.11, start with **Check** and look for “Windows SSH connection test passed.”

## 0.3.11

- Keeps the left and right climate sidebars hidden when the factory volume popup appears over fullscreen Android Auto. The volume popup remains visible and other factory overlays retain priority. Both CarPlay layouts receive the same Android Auto update.
- Accepts the previous fullscreen projection files for a direct upgrade and recognizes backups made before this update. The four firmware recipes passed ARM simulation. In-car volume controls and reverse handoff still need verification.

## 0.3.10

- Restores v0.3.1 backups for the `44.07.33.32` projection profile. Restore verifies the backup and live file state before writing, and accepts targets already at their backed-up state. [Issue #6](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/6)
- Verifies that supported root filesystems that were initially writable remain writable after installation and restore. The installer still checks the root device and filesystem and requires the factory data partition to be read-only before writing. [PR #3](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/pull/3)

## 0.3.9

- Adds WHD `44.07.05.22` recipes for centered and 8 px right-margin CarPlay, fullscreen Android Auto and wired auto-entry. Both layouts passed on-device preflight.

## 0.3.8

- Supports the eMMC/ext4 root filesystem alongside NAND/UBIFS, preserving the initial mount mode during installation and restore. Thanks to VLud for the report and foblas for [PR #3](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/pull/3).
- Uses the factory WHD profiles to declare `243×91 mm` on 10.25-inch displays and `291×109 mm` on 12.3-inch displays with firmware `44.07.33.32`. Thanks to foblas for [PR #5](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/pull/5). The 10.25-inch profile has been tested in a vehicle. The 12.3-inch profile still needs a vehicle test.
- For the [Peugeot 208 report in issue #4](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/4), start with **Check** and use the default centered layout when comparing the proportions of album art and icons.

## 0.3.7

- Adds verified WHD `44.06.44.22` recipes for centered CarPlay, the optional 8 px right margin, and Android Auto fullscreen with wired auto-entry.
- Retries stalled SSH status requests while waiting for the NAC to reboot.

## 0.3.6

- Uses consistent English, French and Traditional Chinese names across the Windows installer, documentation and project website.

## 0.3.5

- Adds an optional CarPlay layout with an 8 px right margin and a sidebar touch fix for head units that match the verified `44.07.33.32` projection recipe. The Windows menu and `--right-margin` expose the same option.
- Centered CarPlay stays the default. Switching layouts preserves CarPlay display declarations and USB event-driven Android Auto auto-entry.

## 0.3.4

- Recognizes NAC Wave 4 from the head unit’s system identity and chooses the projection profile using verified file hashes. Other Wave 4 firmware revisions can use the combined CarPlay and Android Auto profile when all required files match.
- Fullscreen projection still requires a WHD 1920×720 panel. Installations retain the CarPlay panel-size declaration rules and USB event-driven Android Auto auto-entry from 0.3.3.

## 0.3.3

- CarPlay uses the factory panel type to advertise `288×109 mm` for 12.3-inch screens and `243×91 mm` for 10.25-inch screens. Both retain `1920×720` video.
- The full projection and compatible CarPlay-only profiles can upgrade from the previous physical-width override.
- This preview includes USB event-driven Android Auto auto-entry. The idle USB poller is gone, and each insertion opens a check window of up to 15 seconds.

## 0.3.2

- Wired Android Auto auto-entry starts from a USB insertion event. The USB status check runs only during the insertion window, for up to 15 seconds.
- Recognizes the factory Connectivity page and retains the foreground, gear, reversing, camera and overlay checks. Verified on a `42.03.31.32` bench with an Android phone.

## 0.3.1

- Accepts the expected NAC root filesystem (`ubi0_51` mounted on `/`) in either `ro` or `rw` mode for compatibility checks, installation and restore. An already writable root filesystem keeps its mount mode. `/mnt/mmc_ovip` must still start in `ro`.
- Simulated checks, installation, restore and rollback passed for both root mount modes. The change has yet to be validated on a real NAC.

## 0.3.0

- Adds the GPL-2.0-only license and credits open-my-nac for preliminary NAC SSH setup.
- Prepared multilingual project documentation, contribution and compatibility reports, and a static project website.
- Combines CarPlay fullscreen, Android Auto fullscreen and wired Android Auto auto-entry on WHD `42.03.31.32` and `44.07.33.32`.
- Renames the project to NAC Carplay AndroidAuto fullscreen.

## 0.2.1

- Adds a standalone Windows x64 EXE build and multilingual launcher using existing OpenSSH access. Tagged previews are distributed through [GitHub Releases](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/releases). [Build source](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/commit/a2f5ab0)
- Allows NAC firmware IDs in the `44.x.x.x` series to reach the compatibility checks.
- Preserves SHA-256, WHD 1920×720 and mount checks. Vehicle testing covers EUR `44.07.33.32`. [Source change](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/commit/fca0106)

## 0.2.0

- Adds a native Windows OpenSSH transport with host-key and device identity checks on reconnect.
- Windows installation and restore remain a preview pending tests on a vehicle. [Source change](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/commit/ed6e5a5)

## 0.1.0

- Initial Python installer for CarPlay fullscreen, sidebar/touch switching, verified backup and same-unit restore.
- Includes English, French and Traditional Chinese interfaces and documentation. [Initial commit](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/commit/dec4a55)
