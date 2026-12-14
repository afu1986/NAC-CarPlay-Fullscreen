# Contributing

Start with the [compatibility notes](docs/compatibility.md) and the matching language README. Reports in English, French or Traditional Chinese are welcome.

- [Submit a compatibility report](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new?template=compatibility-report.md) for a specific head unit.
- [Report a bug](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new?template=bug-report.md) with a short, redacted log and reproduction steps.
- [Propose a feature](https://github.com/afu1986/NAC-Carplay-AndroidAuto-fullscreen/issues/new?template=feature-request.md) before implementing a new device profile.

Run `python3 -m unittest discover -s tests` and `python3 main.py --validate-payload` for local verification. For a documentation change, update the affected locales and distinguish offline validation, simulation and vehicle testing.

Keep original firmware, backups, VINs, MAC addresses, IP addresses, SSH keys, and private identifiers out of issues and commits. Project code is distributed under [GPL-2.0-only](LICENSE). Confirm permission and provenance before contributing code, assets or material from other projects.
