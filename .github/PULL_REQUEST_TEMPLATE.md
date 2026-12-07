## Summary

Describe what this pull request changes and link any related issue.

## Testing

List the checks you ran locally and any handheld model or muOS build you tested.

## Checklist

- [ ] `python3 tools/build-release.py --no-mp4` succeeds and `./tools/control-muos-theme validate --strict-rgb` passes for both `NeoRetro Dark` and `NeoRetro Light`.
- [ ] All embedded Companion shell scripts and `rgbconf.sh` files stay BusyBox POSIX `#!/bin/sh` compatible and pass `sh -n` and `shellcheck -S warning`.
- [ ] On-device Python in `companion/` and `tools/neoretro_coll_daemon.py` uses only Python 3.11 stdlib + `/usr/bin/magick` and passes `bandit -r companion tools tools/control-muos-theme -ll`.
- [ ] Landing changes pass `node --check site/app.js` and `node --check site/theme-init.js`, use zero `innerHTML`, pass CSP with no console errors, and keep design tokens aligned with `muos-observer`.
- [ ] No copyrighted scraped box art, personal RetroArch/device configs, or generated `.muxthm`/`.muxzip` artifacts appear in the diff.
