# Changelog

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
