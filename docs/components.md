# Component architecture

English · [Français](components.fr.md) · [繁體中文](components.zh-TW.md)

The CLI selects the combined CarPlay and Android Auto profile in `components/projection/`
or the legacy CarPlay profile in `components/carplay_fullscreen/` based on the NAC firmware.

| Layer | Responsibility |
| --- | --- |
| CLI | List components and route compatibility checks, installation and restore. |
| Shared core | Verify SSH host keys and device identity, manage backups and logs, and lock writes per device. |
| Component | Declare dependencies, files, services and post-install checks. |
| Profile | Record supported firmware and panels, stock and output hashes, patches and vehicle test results. |

## Adding a component

1. Give each feature its own component, such as a boot logo or Traditional Chinese for the NAC interface.
   Each projection feature needs its own compatibility and vehicle tests.
2. Preview the affected files, services and reboot requirement. Start with one component per operation.
   Reject conflicts over files, services or read-only prerequisites until coexistence is verified.
3. Under the device lock, recheck the prerequisites and backup, write and verify the files,
   restore mount modes changed by the operation and check services.
4. Bind backups to the component version, device, profile and before/after hashes.
   Restore only while targets still match the installed output.

Record offline, simulated and vehicle tests separately. Keep device backups and identifiers private.
