# Security policy

**English** | [Русский](SECURITY.ru.md)

## Supported versions

Security fixes apply to the `v1.1.x` release series on the `main` branch.

## Reporting a vulnerability

Do not open a public GitHub issue for suspected security vulnerabilities.

Report privately through [GitHub Security Advisories](https://github.com/websanya/muos-neoretro/security/advisories/new). Include reproduction steps, the affected version, and the impact.

## Operational security notes

- **Verify release archives before installing.** Tagged releases ship `SHA256SUMS.txt`, a CycloneDX SBOM, and GitHub build provenance attestations (`gh attestation verify`) for `NeoRetro-Dark.muxthm`, `NeoRetro-Light.muxthm`, and `NeoRetro-Companion.muxzip`.
- **Standalone themes run no daemons.** `NeoRetro-Dark.muxthm` and `NeoRetro-Light.muxthm` contain only standard muOS scheme files, graphics, fonts, media loops, and `rgbconf.sh` LED scripts.
- **Companion runs as root on muOS.** `NeoRetro-Companion.muxzip` is optional. Pick the `Lite` profile if you want static device artwork with zero background services. Do not copy untrusted `config.env` or `nogrid_manifest.txt` files onto your SD card.
- **No network exposure on the handheld.** Neither the themes nor Companion open listening sockets or make outbound network requests on the device. `NeoRetro - Uninstall & Restore` stops background scripts and restores every backed-up file.
