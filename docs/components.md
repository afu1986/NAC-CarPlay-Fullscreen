# Component architecture for the NAC SSH tool

[Français](components.fr.md) · [繁體中文](components.zh-TW.md)

The CLI currently loads the EUR Wave 4 profile directly from `components/carplay_fullscreen/`. This component includes the patch recipe, touch helpers and a deployment script tied to the CarPlay services and storage layout. When adding a second feature, use both components to validate which responsibilities belong in the shared layer.

| Location | Responsibility |
| --- | --- |
| `main.py`, `languages.py` | Parse commands and language selection. Use `list` to show available components and offer `check`, `install` and `restore` for each component. |
| `core/` | Share SSH trust, device identification, backup verification, deployment locking and operation logs. Keep command execution, file generation and writes separate so they can be tested offline. |
| `components/<id>/` | Register the component ID, version, translations, compatible profiles, files, services and deployment steps. |
| `components/<id>/profiles/` | Record the stock and output hashes, paths, patches and vehicle test status for each firmware release, region and panel. |

## Component registration and compatibility

- Each component declares its writable paths, read-only prerequisites, affected services, dependencies and post-install checks. Keep an explicit registry of the components shipped with each release.
- Start with independent components such as `carplay-fullscreen`, `boot-logo` and `hmi-zh-tw`. The tool’s display language and the NAC HMI language can be selected independently. Navigation voice and Android Auto each need their own compatibility profiles and vehicle tests before installation is offered.
- Resolve the target profile and write plan before installation. Reject concurrent installation of components that manage the same file, service or shared display setting by default. Once compatibility is verified, define the combined output, its owner and the restore order. Check for conflicts when one component would also change another component’s read-only prerequisite.

## Installation and restore

1. Show compatibility, the files to be changed, the services to be stopped and whether a reboot is required. Start by applying one component per operation.
2. Use one device-wide lock for writes and restores. While holding it, recheck prerequisites and backup hashes, apply the changes, verify the saved files, restore read-only mounts and check service health.
3. Record the component ID, version, profile, device identity, pre-install and post-install SHA-256 hashes, and original state in the backup. Before restoring, check that the targets still match the installed output so later component changes are preserved.
4. Track offline verification, isolated deployment tests and vehicle acceptance separately for each profile. Ship the patch recipe and required helpers. Keep device backups and identifiers in private storage.
