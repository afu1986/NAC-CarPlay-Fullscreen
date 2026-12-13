# NAC CarPlay Fullscreen

English · [Français](README.fr.md) · [繁體中文](README.zh-TW.md)

An independent SSH installer for **fullscreen Apple CarPlay on PSA NAC Wave 4** head units with a **WHD 1920×720** display. It expands CarPlay from a 1200×720 video area to 1920×720, adjusts sidebar visibility and touch switching, and checks compatibility before backing up and writing files.

Peugeot, Citroën and DS drivers should identify the head unit and screen before using this tool. A model name such as Peugeot 508 does not establish compatibility. The project is independent of Apple and the vehicle manufacturers.

[Compatibility evidence](docs/compatibility.md) · [Installation](#install) · [Known limits](#known-limits) · [Restore](#restore)

| Configuration | Status |
| --- | --- |
| EUR Wave 4 `44.07.33.32`, WHD 1920×720 | Fullscreen patch tested on one vehicle. |
| Other NAC `44.x.x.x`, WHD 1920×720 | Can be checked. Matching SHA-256 and storage layout are required. Vehicle behavior is unverified. |
| NAC `42.x`, non-WHD panels, RCC, IVI or Android Auto | Outside the installer’s scope. |

> [!WARNING]
> **Read before modifying your NAC.**
>
> - **Local requirements.** Check the laws and regulations where you use the vehicle,
>   including rules on vehicle modifications and in-car displays. Review any applicable
>   warranty and insurance terms. Modify only a unit you are authorized to change.
> - **Risk of failure.** The installer writes to system storage. A power loss, interrupted
>   write or incompatible configuration can cause crashes, a loss of display or touch functions,
>   a boot loop, or leave the NAC permanently unusable.
> - **Recovery.** Work with the vehicle parked and power stable, and keep the verified backup.
>   If the NAC cannot boot or accept SSH connections, the installer cannot restore it.
>   Professional repair or replacement may be necessary.

## Install

**Windows x64 EXE.** Download `NAC-CarPlay-Fullscreen.exe` from [GitHub Releases](https://github.com/afu1986/NAC-CarPlay-Fullscreen/releases) to a writable folder and double-click it. Choose your language and start with **Check**. Python and WSL are unnecessary. The EXE uses the Windows OpenSSH Client and stores backups next to the executable.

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
  to verify generated files against matching stock files under their original NAC paths.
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

## Known limits

- Compatibility checks cover the firmware family, panel mode, file hashes and storage mounts.
  Incompatible files or temporary mounts over targets stop installation.
- The tool checks 12 targets and can write 11. The shared `ScreenAreas.ini` must match the factory hash.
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

Report a configuration, a reproducible problem or a feature request through [Issues](https://github.com/afu1986/NAC-CarPlay-Fullscreen/issues/new/choose). See the [contribution guidelines](CONTRIBUTING.md), [security reporting instructions](SECURITY.md), [changelog](CHANGELOG.md) and [architecture notes](docs/components.md).

Maintained by Justin Tsai (`afu1986`).

## Credits and license

[ludwig-v/open-my-nac](https://github.com/ludwig-v/open-my-nac) covers the preliminary NAC SSH setup. NAC CarPlay Fullscreen starts with existing authorized `root` SSH access and handles the CarPlay patch and restore.

**License** · [GPL-2.0-only](LICENSE). Third-party materials and factory firmware remain subject to their respective terms.
