# CarPlay / Android Auto Fullscreen

English · [Français](README.fr.md) · [繁體中文](README.zh-TW.md)

**CarPlay / Android Auto Fullscreen** for NAC Wave 4 with a **WHD 1920×720** panel.
The installer identifies NAC Wave 4 and uses verified file hashes to choose the compatible projection profile. The CarPlay / Android Auto Fullscreen configuration includes wired Android Auto auto-entry and has been tested on **`42.03.31.32`, `44.06.44.22` and `44.07.33.32`**. Where only the CarPlay files match, the installer offers the CarPlay-only profile.
CarPlay uses the factory panel type to advertise `291×109 mm` on 12.3-inch screens and `243×91 mm` on 10.25-inch screens. Video remains `1920×720` on both.

**v0.3.16** improves DLT log rotation and foreground permission updates on WHD 44.07.33.32. A temporary installation on a vehicle passed menu, edge-touch and reverse handoff checks.

**v0.3.15** recognizes an additional factory foreground record associated with the CarPlay startup sidebar overlay on WHD `44.07.33.32`. A temporary vehicle install passed the reverse-camera handoff. Cold-start, wake-up and edge-touch verification are pending. Reinstall your current projection layout to update.

Independent project. Check the head unit, firmware and panel before installing.

[Compatibility evidence](docs/compatibility.md) · [Installation](#install) · [Known limits](#known-limits) · [Restore](#restore)

> [!WARNING]
> **Read before modifying your NAC.**
>
> - **Local requirements.** Check the laws and regulations where you use the vehicle,
>   including rules on vehicle modifications and in-car displays. Review any applicable
>   warranty and insurance terms. Modify only a unit you are authorized to change.
> - **Risk of failure.** The installer writes to system storage. A power loss, interrupted
>   write or incompatible configuration can cause crashes, a loss of display or touch functions,
>   a boot loop, or leave the NAC permanently unusable.
> - **Avoid combining modifications from different authors.** They can interfere with one another.
>   Only try another author’s modifications if you can assess the risks and handle problems.
>   [Restore](#restore) your previous setup first.
> - **Recovery.** Work with the vehicle parked and power stable, and keep the verified backup.
>   If the NAC cannot boot or accept SSH connections, the installer cannot restore it.
>   Professional repair or replacement may be necessary.

## Bench photos

| Apple CarPlay | Android Auto |
| --- | --- |
| ![Fullscreen Apple CarPlay on a WHD bench display](docs/images/carplay-fullscreen.jpg) | ![Fullscreen Android Auto on a WHD bench display](docs/images/android-auto-fullscreen.jpg) |

## CarPlay screen offset correction

CarPlay is centered by default. Some physical panels clip the right edge of the fullscreen image, which can hide content or buttons. Offset correction fits the image into a `1912×720` area, leaving the rightmost 8 px clear while keeping the CarPlay video at `1920×720`. Touches pass through the transparent sidebars while CarPlay is in the foreground. The sidebar controls regain touch when the factory interface returns.

The option supports verified WHD projection files on `44.06.44.22`, `44.07.05.22` and `44.07.33.32`. Both layouts passed on-device compatibility checks on `44.07.05.22`.

In the **Windows EXE**, choose **2. CarPlay screen offset correction** under **Check** or **Install**. On **macOS or Linux**, run the following commands with the NAC’s current IPv4 address. Install only after the check passes.

```sh
python3 main.py --lang en --check --fix-carplay-offset 192.168.1.100
python3 main.py --lang en --install --fix-carplay-offset 192.168.1.100
```

The `--right-margin` flag still works. To switch back, run the standard `--install` or [restore](#restore) the pre-install backup.

## Install

**Windows x64 EXE.** Download `NAC-Carplay-AndroidAuto-fullscreen.exe` from [GitHub Releases](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/releases) to a writable folder and double-click it. Choose your language and start with **Check**. Python and WSL are unnecessary. The EXE uses the Windows OpenSSH Client and stores backups next to the executable.

The Python entry point requires Python 3.9+ and OpenSSH on macOS, Linux or Windows.
Both entry points require existing authorized `root` SSH access to the NAC.
Verify the SSH host key on first connection.

On Windows, use PowerShell with the **OpenSSH Client**. Native Windows uses direct SSH on port 22 and
needs authentication that works without repeated prompts, such as an authorized key loaded in Windows `ssh-agent`.
Start with `--check`. Native Windows installation and restore are in preview pending vehicle testing.
If PowerShell uses the Python launcher, replace `python3` with `py -3`.

From the repository root, replace `192.168.1.100` with the NAC’s current IPv4.

```sh
python3 main.py --lang en --validate-payload
python3 main.py --lang en --check 192.168.1.100
python3 main.py --lang en --install 192.168.1.100
```

- `--validate-payload` checks the local recipe and helpers. Add `--stock-root DIRECTORY`
  to verify generated files for the legacy CarPlay profile against matching stock files under their original NAC paths.
- `--check` checks compatibility and installation status. `--install` verifies a backup,
  writes and checks the files, then reboots the NAC. Use `--no-reboot` for a manual reboot.
- Omit `--lang` for the language menu in an interactive terminal, or choose `en`, `fr` or `zh-TW`.
  Omit the IPv4 to enter it when prompted.

In an existing NAC terminal, use `ip -4 addr show scope global` to find the address without its prefix length.
Use `ip route show default` if several interfaces are listed.
After reboot, run `--check` at the current address and test CarPlay touch, the factory menu and the reversing camera while parked.
Use `--details` for extra diagnostics.

### Execution preview

Simulated installation using the actual CLI.

![English terminal preview](docs/images/terminal-en.png)

## Troubleshooting

- **Can my car run this?** Identify the NAC firmware family and panel, then run `--check --details`. Passing the check confirms the conditions the installer checks. It does not establish vehicle test coverage.
- **A hash or mount does not match.** Stop and report the device configuration. A matching firmware number alone cannot identify the exact files installed on the unit.
- **SSH fails.** Confirm the NAC IP and your existing authorized SSH access before retrying. On Windows, check that both `ssh.exe` and `ssh-keyscan.exe` are available.
- **The tool reports a service or reboot failure.** Keep the complete backup, confirm the current IP, and run `--check --details` before retrying installation.

### Root filesystem is writable

An SSH setup tool can leave the root filesystem mounted as `rw` during the current boot.
The installer accepts NAND/UBIFS (`ubi0_51` or `/dev/ubi0_51`) and eMMC/ext4 (`/dev/mmcblk1p6`) in either `ro` or `rw` mode.
It preserves the initial root mount mode. `/mnt/mmc_ovip` must still start as `ro`.

If `--check` still reports **Unexpected system mount source or access mode** or another mount error, run the following in the NAC terminal. Include both lines, your firmware version and your connection method in the report.

```sh
awk '$2 == "/" || $2 == "/mnt/mmc_ovip"' /proc/mounts
```

## Known limits

- Wired Android Auto auto-entry checks the USB session when a phone is plugged in and waits up to 15 seconds. It requires a confirmed safe foreground and gear state. Use the factory icon if it does not open.
- The CarPlay / Android Auto Fullscreen configuration was tested on a `42.03.31.32` bench unit and on `44.06.44.22` and `44.07.33.32` vehicles.
- Compatibility checks cover the firmware family, panel mode, file hashes and storage mounts.
  Incompatible files or temporary mounts over targets stop installation.
- The CarPlay / Android Auto Fullscreen configuration checks 40 targets. The `44.07.33.32` profile requires the factory `ScreenAreas.ini`.
- On one vehicle, fullscreen persisted after a power cycle and the reversing image kept its normal proportions.
  Factory sidebars may disappear when opening the factory menu or shifting directly into reverse from CarPlay.
- The DS icon may linger after a cold start. The physical right edge can be slightly cropped even if screenshots show
  the full area. Touch targets close to the edges still need full testing.

## Restore

Keep the complete backup folder printed under `nac-installer-backups/` in private storage.
Use the installer version that created the backup and the same physical NAC.

```sh
python3 main.py --lang en --restore "/path/to/your/backup" 192.168.1.100
```

After restoring, reboot and run `--check` with the current IPv4.

## Project and contributions

Report a configuration, a reproducible problem or a feature request through [Issues](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new/choose). See the [contribution guidelines](CONTRIBUTING.md), [security reporting instructions](SECURITY.md), [changelog](CHANGELOG.md) and [architecture notes](docs/components.md).

Maintained by Justin Tsai (`afu1986`).

## Related projects

- [Omelnyk55/nac_unchained](https://github.com/Omelnyk55/nac_unchained)
- [MightyNoa/NAC-CarPlay-Fullscreen-44.06](https://github.com/MightyNoa/NAC-CarPlay-Fullscreen-44.06)
- [smeukinou/AugmentedNacWave4](https://github.com/smeukinou/AugmentedNacWave4)

## Credits and license

[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) covers the preliminary NAC SSH setup. CarPlay / Android Auto Fullscreen starts with existing authorized `root` SSH access and handles projection updates and restore.

**License** · [GPL-2.0-only](LICENSE). Third-party materials and factory firmware remain subject to their respective terms.
