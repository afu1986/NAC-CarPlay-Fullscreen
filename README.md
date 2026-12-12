# NAC CarPlay Fullscreen

English · [Français](README.fr.md) · [繁體中文](README.zh-TW.md)

An SSH installer for 1920×720 fullscreen **Apple CarPlay** on **NAC EUR Wave 4 44.07.33.32 with a WHD 1920×720 panel**. The component includes CarPlay layout, sidebar visibility and touch switching. **Android Auto is outside the supported scope.**

## Compatibility and known limitations

- The installer requires the exact firmware release, file SHA-256 fingerprints, WHD display mode and expected read-only storage layout. It stops on temporary mounts over target files or incompatible prior modifications. Other firmware releases, the unidentified bench NAC, RCC, CN configurations and other panels are unsupported.
- The installer checks 12 targets. It can write 11 and checks the factory SHA-256 of the shared `ScreenAreas.ini`. The repository contains a patch recipe and touch helpers. The installer reads the matching files from your NAC and verifies the generated output before staging it.
- On one vehicle, the same payload remained installed after a power cycle and the reversing camera image kept its normal proportions. The OEM sidebars can disappear when opening the OEM menu or shifting into reverse directly from CarPlay. On some cold starts, the DS icon can remain over the upper-left corner. The physical display can show a small right-edge crop even when the screenshot includes that area. The cause remains open, along with complete testing of the edge touch targets.

## Requirements and installation

Use macOS or Linux with Python 3.9+ and OpenSSH. The tool requires pre-existing, authorized SSH access to the NAC as `root`. Park the vehicle and maintain stable power during the write and reboot. On the first connection, verify the SSH host key fingerprint before accepting it.

To find the current IPv4, run `ip -4 addr show scope global` in your existing NAC terminal. Enter the address without the prefix length. If several interfaces are listed, use `ip route show default` to identify the interface in use.

Run these commands from the repository root. The tool asks for the NAC IPv4 when you omit it.

```sh
python3 main.py --lang en --validate-payload
python3 main.py --lang en --check
python3 main.py --lang en --install
```

To pass the address directly, replace the example `192.168.1.100` with your NAC’s current IPv4 address.

```sh
python3 main.py --lang en --check 192.168.1.100
python3 main.py --lang en --install 192.168.1.100
```

- On an interactive terminal, omitting `--lang` opens a language menu. Use `--lang en`, `--lang fr` or `--lang zh-TW` to select a language directly. The choice applies to the tool interface. OpenSSH and system diagnostics may retain their own language.
- `--validate-payload` checks the local recipe structure and the bundled helper hashes offline. Add `--stock-root DIRECTORY` to verify all generated file hashes against matching stock files arranged under the directory in their original NAC paths, such as `DIRECTORY/usr/lib/ovip/…`.
- `--check` stages and checks files temporarily. `--install` verifies a local backup before writing, verifies the written targets, and reboots the NAC. Use `--no-reboot` to reboot manually. After reboot, use `--check` with the current IPv4 and test CarPlay touch and the OEM menu and camera while parked.
- Use `--details` for extra diagnostics. If reboot verification times out, get the current IPv4 and run `--check` before retrying.

## Restore

Keep the full folder printed after backup under `nac-installer-backups/`. It contains original files and device identifiers and belongs in private storage. Use the same installer version and the backup from the same physical NAC. The restore checks the manifest, archive hashes, SSH host key and factory network adapter identity.

```sh
python3 main.py --lang en --restore "/path/to/your/backup" 192.168.1.100
```

Reboot the NAC after restore, then run `--check` and verify the interface. Restore returns the managed files to their pre-install state. Use the installer that created the backup for earlier project releases.

## Project structure

The installer currently ships one component. See the [component design notes](docs/components.md) for the proposed multi-component architecture.
