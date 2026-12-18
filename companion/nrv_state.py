#!/usr/bin/env python3
"""Shared pure-stdlib state, locking, atomic I/O, theme checks, and PNG metadata for NeoRetro Companion."""

from __future__ import annotations

import contextlib
import errno
import fcntl
import json
import os
import signal
import struct
import tempfile
import time
import zlib
from pathlib import Path
from typing import Any, Iterator

STORAGE = Path("/run/muos/storage")
BK_DIR = STORAGE / "backup/neoretro-companion"
THEME_ACTIVE_DEFAULT = Path("/opt/muos/config/theme/active")
POWER_SETTINGS_DIR = Path("/opt/muos/config/settings/power")
LOCK_NAME = ".companion.lock"
STATE_NAME = "state.json"
SLEEP_BACKUP_NAME = "power_sleep_backup.json"
SLEEP_KEYS = ("idle_display", "idle_sleep", "shutdown")
ABSENT_SENTINEL = "__ABSENT__"
COMPANION_VERSION = "1.2.1"

PNG_SIG = b"\x89PNG\r\n\x1a\n"

NEORETRO_THEME_NAMES: dict[str, tuple[str, ...]] = {
    "dark": ("NeoRetro Dark", "NeoRetro-Dark"),
    "light": ("NeoRetro Light", "NeoRetro-Light"),
}

ALL_NEORETRO_THEME_DIRS: tuple[str, ...] = (
    "NeoRetro Dark",
    "NeoRetro-Dark",
    "NeoRetro Light",
    "NeoRetro-Light",
)

NEORETRO_THEMES_LOWER: dict[str, str] = {
    "neoretro dark": "dark",
    "neoretro-dark": "dark",
    "neoretro light": "light",
    "neoretro-light": "light",
}


def is_safe_target(path: Path) -> bool:
    """Return False if `path` or its immediate parent directory is a symlink."""
    try:
        if path.is_symlink():
            return False
        if path.parent.is_symlink():
            return False
        return True
    except OSError:
        return False


def atomic_write_bytes(dest: Path, data: bytes, mode: int = 0o644) -> None:
    """Write `data` to `dest` atomically with symlink refusal, fsync, chmod, and temp cleanup."""
    if not is_safe_target(dest):
        raise OSError(f"Refusing to write through symlink: {dest}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.parent.is_symlink():
        raise OSError(f"Refusing to write into symlinked directory: {dest.parent}")
    fd, tmp_path = tempfile.mkstemp(prefix=f".{dest.name}.", dir=str(dest.parent))
    try:
        with os.fdopen(fd, "wb") as fp:
            fp.write(data)
            fp.flush()
            os.fsync(fp.fileno())
        os.chmod(tmp_path, mode)
        os.replace(tmp_path, dest)
    except BaseException:
        Path(tmp_path).unlink(missing_ok=True)
        raise


def atomic_write_text(
    dest: Path,
    text: str,
    mode: int = 0o644,
    encoding: str = "utf-8",
    errors: str = "strict",
) -> None:
    """Write `text` to `dest` atomically with symlink refusal, fsync, chmod, and temp cleanup."""
    atomic_write_bytes(dest, text.encode(encoding, errors=errors), mode=mode)


@contextlib.contextmanager
def companion_lock(lock_path: Path | None = None, timeout: float = 10.0) -> Iterator[bool]:
    """Acquire an advisory flock preventing concurrent Companion operations from racing.

    Yields True when the lock is held, or False if the underlying filesystem does not
    support flock (clean fallback). Raises TimeoutError if another process holds the
    lock past `timeout` seconds.
    """
    lp = lock_path or (BK_DIR / LOCK_NAME)
    if not is_safe_target(lp):
        raise OSError(f"Refusing to lock through symlink: {lp}")
    lp.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_CREAT | os.O_RDWR
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(str(lp), flags, 0o644)
    locked = False
    try:
        deadline = time.monotonic() + max(0.0, timeout)
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                locked = True
                break
            except OSError as exc:
                if exc.errno in (errno.ENOSYS, errno.ENOLCK, errno.EOPNOTSUPP, errno.EINVAL):
                    locked = False
                    break
                if exc.errno not in (errno.EACCES, errno.EAGAIN, errno.EWOULDBLOCK):
                    raise
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out waiting for companion lock: {lp}") from exc
                time.sleep(0.05)
        yield locked
    finally:
        if locked:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            except OSError:
                pass
        try:
            os.close(fd)
        except OSError:
            pass


def read_active_theme_name(theme_active_path: Path = THEME_ACTIVE_DEFAULT) -> str | None:
    """Read the exact active muOS theme name, or None if missing/symlink/unreadable."""
    if theme_active_path.is_symlink() or not theme_active_path.is_file():
        return None
    try:
        raw = theme_active_path.read_text(encoding="utf-8", errors="ignore").strip()
        return raw if raw else None
    except OSError:
        return None


def neoretro_theme_mode(name: str | None) -> str | None:
    """Return 'dark' or 'light' ONLY for exact NeoRetro Dark / NeoRetro Light names, else None."""
    if not name:
        return None
    return NEORETRO_THEMES_LOWER.get(name.strip().lower())


def is_neoretro_theme(name: str | None) -> bool:
    """Return True only when `name` matches NeoRetro Dark or NeoRetro Light exactly."""
    return neoretro_theme_mode(name) is not None


def active_is_light(theme_active_path: Path = THEME_ACTIVE_DEFAULT) -> bool:
    """Return True only when the active muOS theme is NeoRetro Light (or NeoRetro-Light)."""
    return neoretro_theme_mode(read_active_theme_name(theme_active_path)) == "light"


def _default_state() -> dict[str, Any]:
    return {
        "version": 1,
        "explore_mode": "list",
        "theme_version": "",
        "companion_version": COMPANION_VERSION,
        "visual_overrides": {},
    }


def load_state(bk_dir: Path = BK_DIR) -> dict[str, Any]:
    """Load unified Companion state from `bk_dir / state.json`."""
    state_path = bk_dir / STATE_NAME
    base = _default_state()
    if state_path.is_symlink() or not state_path.is_file():
        return base
    try:
        loaded = json.loads(state_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            base.update(loaded)
            if not isinstance(base.get("visual_overrides"), dict):
                base["visual_overrides"] = {}
    except (OSError, ValueError, json.JSONDecodeError):
        return _default_state()
    return base


def save_state(state: dict[str, Any], bk_dir: Path = BK_DIR) -> None:
    """Atomically persist unified Companion state to `bk_dir / state.json`."""
    state_path = bk_dir / STATE_NAME
    payload = _default_state()
    payload.update(state)
    payload["version"] = 1
    payload["companion_version"] = payload.get("companion_version") or COMPANION_VERSION
    if not isinstance(payload.get("visual_overrides"), dict):
        payload["visual_overrides"] = {}
    atomic_write_text(state_path, json.dumps(payload, indent=2, sort_keys=True) + "\n")


def record_visual_override(
    bk_dir: Path,
    key: str,
    orig: int | str,
    applied: int,
) -> dict[str, Any]:
    """Record a 3-way visual override preserving the first-seen `orig` value."""
    state = load_state(bk_dir)
    overrides = state.setdefault("visual_overrides", {})
    existing = overrides.get(key)
    if isinstance(existing, dict) and "orig" in existing:
        kept_orig = existing["orig"]
    else:
        kept_orig = orig
    overrides[key] = {"orig": kept_orig, "applied": int(applied)}
    save_state(state, bk_dir)
    return overrides[key]


def get_visual_override(bk_dir: Path, key: str) -> dict[str, Any] | None:
    state = load_state(bk_dir)
    entry = state.get("visual_overrides", {}).get(key)
    if isinstance(entry, dict) and "orig" in entry and "applied" in entry:
        return entry
    return None


def clear_visual_override(bk_dir: Path, key: str) -> None:
    state = load_state(bk_dir)
    overrides = state.get("visual_overrides", {})
    if key in overrides:
        del overrides[key]
        save_state(state, bk_dir)


def update_state_fields(bk_dir: Path, **fields: Any) -> dict[str, Any]:
    state = load_state(bk_dir)
    state.update(fields)
    save_state(state, bk_dir)
    return state


def read_png_dimensions(path: Path) -> tuple[int, int] | None:
    """Read (width, height) from PNG IHDR in pure stdlib, or None if invalid/symlink."""
    if path.is_symlink() or not path.is_file():
        return None
    try:
        with path.open("rb") as fp:
            hdr = fp.read(24)
        if len(hdr) < 24 or hdr[:8] != PNG_SIG:
            return None
        length, ctype = struct.unpack(">I4s", hdr[8:16])
        if ctype != b"IHDR" or length < 13:
            return None
        w, h = struct.unpack(">II", hdr[16:24])
        if w <= 0 or h <= 0:
            return None
        return (w, h)
    except (OSError, struct.error):
        return None


def png_has_alpha(path: Path) -> bool:
    """Return True if `path` is a PNG with an alpha channel (color type 4/6) or tRNS chunk."""
    if path.is_symlink() or not path.is_file():
        return False
    try:
        with path.open("rb") as fp:
            hdr = fp.read(29)
            if len(hdr) < 29 or hdr[:8] != PNG_SIG:
                return False
            length, ctype = struct.unpack(">I4s", hdr[8:16])
            if ctype != b"IHDR" or length < 13:
                return False
            color_type = hdr[25]
            if color_type in (4, 6):
                return True
            if color_type not in (0, 2, 3):
                return False
            fp.seek(8 + 12 + length)
            while True:
                ch = fp.read(8)
                if len(ch) < 8:
                    break
                clen, ctyp = struct.unpack(">I4s", ch)
                if ctyp == b"tRNS":
                    return True
                if ctyp in (b"IDAT", b"IEND"):
                    break
                fp.seek(clen + 4, os.SEEK_CUR)
    except (OSError, struct.error):
        return False
    return False


def read_png_text_chunks(path: Path) -> dict[str, str]:
    """Read all PNG `tEXt` and `zTXt` chunks from `path`, scanning up to IEND.

    Text chunks may legally appear AFTER IDAT (ImageMagick `-set` writes them there),
    so the scan must not stop at the image data — only at IEND. `zTXt` payloads are
    zlib-decompressed with the decompressed output capped at 65536 bytes.
    """
    out: dict[str, str] = {}
    if path.is_symlink() or not path.is_file():
        return out
    try:
        with path.open("rb") as fp:
            if fp.read(8) != PNG_SIG:
                return out
            while True:
                hdr = fp.read(8)
                if len(hdr) < 8:
                    break
                length, ctype = struct.unpack(">I4s", hdr)
                if ctype == b"tEXt" and length <= 8192:
                    data = fp.read(length)
                    crc_bytes = fp.read(4)
                    if len(data) != length or len(crc_bytes) != 4:
                        break
                    if b"\x00" in data:
                        k_raw, v_raw = data.split(b"\x00", 1)
                        key = k_raw.decode("latin-1", errors="ignore")
                        val = v_raw.decode("utf-8", errors="ignore")
                        if key:
                            out[key] = val
                elif ctype == b"zTXt" and length <= 65536:
                    data = fp.read(length)
                    crc_bytes = fp.read(4)
                    if len(data) != length or len(crc_bytes) != 4:
                        break
                    if b"\x00" in data:
                        k_raw, rest = data.split(b"\x00", 1)
                        # PNG-spec zTXt: keyword, NUL, compression method (0=deflate),
                        # then the zlib stream. Decompress with a hard cap — ask for
                        # 65537 bytes so an oversized stream is detectable — and drop
                        # anything longer than 65536 or corrupt without failing.
                        if rest[:1] == b"\x00":
                            try:
                                decomp = zlib.decompressobj()
                                val_raw = decomp.decompress(rest[1:], 65537)
                                if not decomp.eof or decomp.unconsumed_tail:
                                    val_raw = None
                            except zlib.error:
                                val_raw = None
                            if val_raw is not None and len(val_raw) <= 65536:
                                key = k_raw.decode("latin-1", errors="ignore")
                                val = val_raw.decode("utf-8", errors="ignore")
                                if key:
                                    out[key] = val
                elif ctype == b"IEND":
                    break
                else:
                    fp.seek(length + 4, os.SEEK_CUR)
    except (OSError, struct.error, ValueError):
        return out
    return out


def read_png_text(path: Path, keyword: str) -> str | None:
    return read_png_text_chunks(path).get(keyword)


def has_png_text(path: Path, keyword: str) -> bool:
    return read_png_text(path, keyword) is not None


def _make_png_chunk(ctype: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(ctype)
    crc = zlib.crc32(data, crc) & 0xFFFFFFFF
    return struct.pack(">I4s", len(data), ctype) + data + struct.pack(">I", crc)


def inject_png_text(path: Path, keyword: str, value: str) -> None:
    """Insert or replace a PNG `tEXt` chunk right after IHDR using pure stdlib."""
    if not is_safe_target(path) or not path.is_file():
        raise OSError(f"Cannot inject PNG metadata into unsafe or missing file: {path}")
    raw = path.read_bytes()
    if len(raw) < 33 or raw[:8] != PNG_SIG:
        raise ValueError(f"Not a valid PNG file: {path}")

    key_bytes = keyword.encode("latin-1")
    val_bytes = value.encode("latin-1", errors="replace")
    new_chunk = _make_png_chunk(b"tEXt", key_bytes + b"\x00" + val_bytes)

    parts: list[bytes] = [PNG_SIG]
    pos = 8
    inserted = False
    while pos + 8 <= len(raw):
        length, ctype = struct.unpack(">I4s", raw[pos : pos + 8])
        end = pos + 12 + length
        if end > len(raw):
            raise ValueError(f"Truncated PNG chunk {ctype!r} in {path}")
        chunk_bytes = raw[pos:end]
        payload = raw[pos + 8 : pos + 8 + length]
        pos = end

        if ctype in (b"tEXt", b"zTXt") and payload.startswith(key_bytes + b"\x00"):
            continue

        parts.append(chunk_bytes)
        if ctype == b"IHDR" and not inserted:
            parts.append(new_chunk)
            inserted = True
        if ctype == b"IEND":
            break

    if not inserted:
        raise ValueError(f"PNG missing IHDR chunk: {path}")
    atomic_write_bytes(path, b"".join(parts))


def restore_idle_sleep(
    power_dir: Path | None = None,
    backup_path: Path | None = None,
) -> bool:
    """Restore muOS power sleep timers from `power_sleep_backup.json` if present."""
    pdir = power_dir or POWER_SETTINGS_DIR
    bp = backup_path or (BK_DIR / SLEEP_BACKUP_NAME)
    if bp.is_symlink() or not bp.is_file():
        return False
    try:
        saved = json.loads(bp.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        bp.unlink(missing_ok=True)
        return False
    if not isinstance(saved, dict):
        bp.unlink(missing_ok=True)
        return False
    restored = False
    if pdir.is_dir() and not pdir.is_symlink():
        for key in SLEEP_KEYS:
            val = saved.get(key)
            if val is None:
                continue
            sval = str(val).strip()
            if not sval.isdigit():
                continue
            target = pdir / key
            if not is_safe_target(target):
                continue
            try:
                atomic_write_text(target, sval)
                restored = True
            except OSError:
                pass
    bp.unlink(missing_ok=True)
    return restored


@contextlib.contextmanager
def inhibit_idle_sleep(
    power_dir: Path | None = None,
    backup_path: Path | None = None,
) -> Iterator[bool]:
    """Temporarily disable muOS idle sleep/display/shutdown timers during long renders.

    Persists original timer values to `power_sleep_backup.json` before zeroing them so
    that normal exit, SIGINT/SIGTERM cancellation, or a hard power-off recovery on next
    boot/status run all restore the user's original power settings.
    """
    pdir = power_dir or POWER_SETTINGS_DIR
    bp = backup_path or (BK_DIR / SLEEP_BACKUP_NAME)
    if pdir.is_symlink() or not pdir.is_dir():
        yield False
        return

    saved: dict[str, str] = {}
    if bp.is_file() and not bp.is_symlink():
        try:
            existing = json.loads(bp.read_text(encoding="utf-8"))
            if isinstance(existing, dict):
                for key in SLEEP_KEYS:
                    if key in existing and str(existing[key]).strip().isdigit():
                        saved[key] = str(existing[key]).strip()
        except (OSError, ValueError):
            saved = {}

    if not saved:
        for key in SLEEP_KEYS:
            fp = pdir / key
            if fp.is_symlink() or not fp.is_file():
                continue
            try:
                raw = fp.read_text(encoding="utf-8").strip()
            except OSError:
                continue
            if raw.isdigit():
                saved[key] = raw
        if not saved or all(v == "0" for v in saved.values()):
            yield False
            return
        try:
            atomic_write_text(bp, json.dumps(saved, indent=2, sort_keys=True) + "\n")
        except OSError:
            yield False
            return

    for key in saved:
        target = pdir / key
        if is_safe_target(target):
            try:
                atomic_write_text(target, "0")
            except OSError:
                pass

    prev_handlers: dict[int, Any] = {}

    def _handle_signal(signum: int, _frame: Any) -> None:
        raise SystemExit(128 + signum)

    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            prev_handlers[sig] = signal.getsignal(sig)
            signal.signal(sig, _handle_signal)
        except (ValueError, OSError):
            pass

    try:
        yield True
    finally:
        for sig, handler in prev_handlers.items():
            try:
                signal.signal(sig, handler)
            except (ValueError, OSError):
                pass
        restore_idle_sleep(pdir, bp)
