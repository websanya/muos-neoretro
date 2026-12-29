#!/usr/bin/env python3
"""Shared pure-stdlib state, locking, atomic I/O, theme checks, and PNG metadata for NeoRetro Companion."""

from __future__ import annotations

import contextlib
import errno
import fcntl
import hashlib
import json
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import time
import zlib
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Iterator

STORAGE = Path("/run/muos/storage")
# Both locations are on the card, outside the installed payload.
HOOK_INSTALL = Path(__file__).resolve().parent.parts[-3:] == ("hook", "startup", "neoretro-companion")
BK_DIR = STORAGE / ("hook/neoretro-companion-backup" if HOOK_INSTALL else "init/neoretro-companion-backup")
THEME_ACTIVE_DEFAULT = Path("/opt/muos/config/theme/active")
MUOS_VERSION_DEFAULT = Path("/opt/muos/config/system/version")
POWER_SETTINGS_DIR = Path("/opt/muos/config/settings/power")
LOCK_NAME = ".companion.lock"
VALID_EXPLORE_MODES = ("list", "hybrid", "carousel")
EXPLORE_FOLDER_OPTIONS = {"folderempty": 0, "folderitemcount": 1}
ALL_VISUAL_KEYS = (
    "boxart", "boxartalign", "boxartscale", "boxartpadding", "boxarthide",
    "boxartplaceholder", "gridmodecontent", "boxarttransition", "savescreenshot",
    *EXPLORE_FOLDER_OPTIONS,
)
ENV_LINE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$")
CONFIG_FILE = Path(__file__).resolve().with_name("config.env")
STATE_NAME = "state.json"
SLEEP_BACKUP_NAME = "power_sleep_backup.json"
SLEEP_KEYS = ("idle_display", "idle_sleep", "shutdown")
ABSENT_SENTINEL = "__ABSENT__"
COMPANION_VERSION = "1.4.0-rc.1"

LEGACY_TASK_FILENAMES: tuple[str, ...] = (
    "NeoRetro - Setup & Personalize.sh",
    "NeoRetro - Explore View Mode.sh",
    "NeoRetro - Frame System Boxart.sh",
    "NeoRetro - RetroArch Theme.sh",
    "NeoRetro - Customize Collection.sh",
    "NeoRetro - Status & Repair.sh",
    "NeoRetro - Toggle Dark & Light.sh",
    "NeoRetro - Uninstall & Restore.sh",
)
DEFAULT_TASK_ROOTS: tuple[Path, ...] = (
    Path("/opt/muos/share/task"),
    Path("/run/muos/storage/task"),
    Path("/mnt/mmc/MUOS/task"),
    Path("/mnt/sdcard/MUOS/task"),
    Path("/mnt/usb/MUOS/task"),
)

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

# Fullscreen legacy card canvases (v1/v2) and right-pane card canvases (v3) in pixels.
# Must match {(s.card_w, s.card_h): name for name, s in SPECS.items()} in tools/layout_spec.py.
LEGACY_CANVASES: frozenset[tuple[int, int]] = frozenset({
    (640, 480),
    (720, 480),
    (720, 720),
    (1024, 768),
    (1280, 720),
})
KNOWN_CARD_CANVASES: dict[tuple[int, int], str] = {
    (300, 372): "640x480",
    (338, 372): "720x480",
    (338, 580): "720x720",
    (481, 598): "1024x768",
    (601, 570): "1280x720",
}


def cleanup_legacy_tasks(
    extra_dirs: Sequence[Path | str] | None = None,
    task_roots: Sequence[Path | str] | None = None,
) -> int:
    """Silently remove obsolete task scripts without touching the numbered Hub scripts."""
    roots: list[Path] = []
    if task_roots is not None:
        roots.extend(Path(root) for root in task_roots)
    else:
        env_roots = os.environ.get("NRV_TASK_ROOTS", "")
        if env_roots:
            roots.extend(Path(root) for root in env_roots.split(":") if root)
        else:
            for key in ("MUOS_SHARE_DIR", "MUOS_STORE_DIR"):
                if base := os.environ.get(key):
                    roots.append(Path(base) / "task")
            roots.extend(DEFAULT_TASK_ROOTS)

    subdirs: list[Path] = []
    for item in extra_dirs or ():
        path = Path(item)
        if path.name == "NeoRetro Tasks":
            subdirs.append(path)
            roots.append(path.parent)
        else:
            roots.append(path)

    def _unlink_regular(path: Path) -> int:
        try:
            # Recheck each candidate, so aliases of a previously removed file are not counted.
            if not path.is_symlink() and path.is_file():
                path.unlink()
                return 1
        except OSError:
            pass
        return 0

    cleaned = 0
    for root in dict.fromkeys(roots):
        try:
            if not root.is_dir():
                continue
        except OSError:
            continue
        subdirs.append(root / "NeoRetro Tasks")
        cleaned += sum(_unlink_regular(root / name) for name in LEGACY_TASK_FILENAMES)

    for sub in dict.fromkeys(subdirs):
        try:
            if sub.is_symlink() or not sub.is_dir():
                continue
            cleaned += sum(_unlink_regular(sub / name) for name in LEGACY_TASK_FILENAMES)
            old_setup = sub / "1. NeoRetro Setup & Menu.sh"
            replacement = sub / "1. NeoRetro - Setup & Menu.sh"
            if (not old_setup.is_symlink() and old_setup.is_file()
                    and not replacement.is_symlink() and replacement.is_file()):
                try:
                    with replacement.open("rb") as fp:
                        content = fp.read(262145)
                    valid_header = (len(content) <= 262144 and content.startswith(b"#!/bin/sh\n")
                                    and b"# HELP: NeoRetro Setup," in content
                                    and b"# PROTOCOL_VERSION: 1" in content
                                    and b"nrv_prepare_config" in content)
                    if valid_header and subprocess.run(
                        ["sh", "-n", str(replacement)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                        timeout=5, check=False,
                    ).returncode == 0:
                        cleaned += _unlink_regular(old_setup)
                except (OSError, subprocess.SubprocessError):
                    pass
            for path in sub.glob("NeoRetro - *.sh"):
                if path.name not in LEGACY_TASK_FILENAMES:
                    cleaned += _unlink_regular(path)
        except OSError:
            continue
    return cleaned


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


def atomic_write_bytes(dest: Path, data: bytes, mode: int = 0o644, *, verify: bool = False) -> None:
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
        if verify and Path(tmp_path).read_bytes() != data:
            raise OSError("Backup verification failed")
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


def _legacy_root(storage: Path, mounts: Path) -> Path:
    """Follow only the card selected by muOS for hook. Never search the other card."""
    bindmap = storage / "bindmap"
    ready = storage / "mount_ready"
    if not ready.is_file() or ready.is_symlink() or not is_safe_target(bindmap) or not bindmap.is_file():
        raise OSError("Storage is not ready")
    entries = [line for line in bindmap.read_text(encoding="utf-8").splitlines() if line.startswith("hook|")]
    for backend, mount in (("ROM", "mmc"), ("SDCARD", "sdcard")):
        card = mounts / mount / "MUOS"
        if entries == [f"hook|{backend}|{card}/hook"]:
            if (not (card / "hook").is_dir() or card.is_symlink() or card.parent.is_symlink()
                    or (card / "hook").is_symlink()):
                raise OSError("Unsafe hook mount")
            return card
    raise OSError("Cannot identify the active hook mount")


def _copy_backup_contents(source: Path, target: Path) -> None:
    """Let exFAT itself reject aliases. Never open an existing staged file for writing."""
    for entry in source.iterdir():
        out = target / entry.name
        if entry.is_symlink():
            raise OSError("Unsafe legacy backup link")
        if entry.is_dir():
            out.mkdir()
            _copy_backup_contents(entry, out)
        elif entry.is_file():
            with os.fdopen(os.open(entry, os.O_RDONLY | os.O_NOFOLLOW), "rb") as src, out.open("xb") as dst:
                shutil.copyfileobj(src, dst)
                dst.flush()
                os.fsync(dst.fileno())
        else:
            raise OSError("Unsupported backup entry")


def _quarantine_legacy_os_settings(data: Path) -> None:
    """Keep old OS rollback snapshots for reference, outside active rollback."""
    snapshots = {f"{key}.{suffix}" for key in ALL_VISUAL_KEYS for suffix in ("orig", "absent")}
    snapshots.update({"user_init.orig", "rgb-settings", "retroarch_orig.json", "retroarch.cfg.orig",
                      "ozone_omarchy.cfg.orig", SLEEP_BACKUP_NAME})
    entries: dict[str, Path] = {}
    for entry in data.iterdir():
        name = entry.name.casefold()
        if name in entries:
            raise OSError("Colliding legacy backup names")
        entries[name] = entry
    if ".legacy-settings" in entries:
        raise OSError("Legacy settings archive already exists")
    state_path = entries.get(STATE_NAME.casefold())
    payload = None
    if state_path is not None:
        try:
            if not state_path.is_file():
                raise ValueError("Invalid state file")
            payload = json.loads(state_path.read_text(encoding="utf-8"))
            if (not isinstance(payload, dict)
                    or ("visual_overrides" in payload and not isinstance(payload["visual_overrides"], dict))
                    or ("scan_cache" in payload and not isinstance(payload["scan_cache"], dict))):
                raise ValueError("Invalid state fields")
        except ValueError as exc:
            raise OSError("Invalid legacy state") from exc
    archive = data / ".legacy-settings"
    archive.mkdir()
    for name in {key.casefold() for key in snapshots} & entries.keys():
        entry = entries[name]
        if (name == "rgb-settings" and not entry.is_dir()) or (name != "rgb-settings" and not entry.is_file()):
            raise OSError("Invalid legacy OS snapshot")
        entry.rename(archive / entry.name)
    if state_path is not None and payload is not None:
        state_path.rename(archive / STATE_NAME)
        payload.pop("visual_overrides", None)
        payload.pop("scan_cache", None)
        atomic_write_text(data / STATE_NAME, json.dumps(payload, indent=2, sort_keys=True) + "\n")


def migrate_backups(storage: Path = STORAGE, mounts: Path = Path("/mnt"), *, hook_install: bool = HOOK_INSTALL) -> None:
    """Import old backups once without deleting or overwriting the source."""
    parent = storage / ("hook" if hook_install else "init")
    dest = parent / "neoretro-companion-backup"
    marker = parent / ".neoretro-companion-backup-imported"
    if not parent.is_dir() or any(p.is_symlink() for p in (storage, parent, dest, marker)):
        raise OSError("Unsafe backup location")
    with companion_lock(storage / ".neoretro-backup-migration.lock") as locked:
        if not locked:
            raise OSError("Cannot lock backup migration")
        if marker.is_file():
            return
        if marker.exists() or dest.is_symlink() or (dest.exists() and not dest.is_dir()):
            raise OSError("Unsafe backup destination")
        source = (_legacy_root(storage, mounts) / "init/neoretro-companion-backup"
                  if hook_install and not dest.exists() else storage / "backup/neoretro-companion")
        if any(path.is_symlink() for path in (source, source.parent)):
            raise OSError("Unsafe backup source")
        if source.exists() and not source.is_dir():
            raise OSError("Invalid backup source")
        # Never overwrite existing data. Preserve volatile legacy data separately.
        copy_source = source.is_dir() and (not dest.exists() or not hook_install)
        if copy_source:
            stage = Path(tempfile.mkdtemp(prefix=".neoretro-backup-stage-", dir=parent))
            try:
                (stage / "data").mkdir()
                _copy_backup_contents(source, stage / "data")
                if hook_install and not dest.exists():
                    _quarantine_legacy_os_settings(stage / "data")
                if not dest.exists():
                    os.rename(stage / "data", dest)
                elif not hook_install:
                    archive = Path(tempfile.mkdtemp(prefix="neoretro-companion-backup.legacy-", dir=parent))
                    os.rename(stage / "data", archive / "data")
                # Persist the renamed tree before the one-time import marker.
                os.sync()
            finally:
                shutil.rmtree(stage, ignore_errors=True)
        atomic_write_text(marker, "1\n")



GENERATED_ART_NAME = ".generated-art"


def _generated_art_path(root: Path, name: str) -> Path:
    parts = name.split("/")
    if (len(parts) != 3 or any(not part or part in (".", "..") or "\\" in part for part in parts)
            or parts[1] not in ("box", "box_dark", "box_light")
            or not parts[2].lower().endswith(".png")):
        raise OSError("Invalid generated artwork path")
    return root.joinpath(*parts)


def _generated_art_entry_path(bk_dir: Path, name: str) -> Path:
    digest = hashlib.sha256(name.casefold().encode("utf-8")).hexdigest()
    return bk_dir / GENERATED_ART_NAME / (digest + ".json")


def _generated_art_entry(bk_dir: Path, name: str) -> dict[str, Any] | None:
    folder = bk_dir / GENERATED_ART_NAME
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise OSError("Unsafe generated artwork journal")
    path = _generated_art_entry_path(bk_dir, name)
    if path.is_symlink():
        raise OSError("Unsafe generated artwork entry")
    if not path.exists():
        return None
    try:
        item = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(item, dict) or not isinstance(item.get("name"), str):
            raise ValueError("Invalid journal entry")
        stored_name = item["name"]
        _generated_art_path(Path("/"), stored_name)
        if (stored_name.casefold() != name.casefold()
                or _generated_art_entry_path(bk_dir, stored_name) != path
                or not isinstance(item.get("created"), bool)
                or not isinstance(item.get("hashes"), list) or not item["hashes"]
                or any(not isinstance(h, str) or re.fullmatch(r"[0-9a-f]{64}", h) is None
                       for h in item["hashes"])):
            raise ValueError("Invalid journal entry")
        if item["created"] and stored_name.split("/")[0] != "Folder" and stored_name.split("/")[1] == "box":
            raise ValueError("Invalid created game artwork")
        return item
    except (ValueError, UnicodeError) as exc:
        raise OSError("Invalid generated artwork journal") from exc


def _generated_art_journal(bk_dir: Path) -> dict[str, Any]:
    folder = bk_dir / GENERATED_ART_NAME
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        raise OSError("Unsafe generated artwork journal")
    if not folder.exists():
        return {}
    result: dict[str, Any] = {}
    for path in folder.iterdir():
        # A power loss can leave mkstemp's uncommitted sibling behind.
        if (not path.is_symlink() and path.is_file()
                and re.fullmatch(r"\.[0-9a-f]{64}\.json\.[a-z0-9_]{8}", path.name)):
            continue
        if path.is_symlink() or not path.is_file() or re.fullmatch(r"[0-9a-f]{64}\.json", path.name) is None:
            raise OSError("Invalid generated artwork journal file")
        try:
            entry = json.loads(path.read_text(encoding="utf-8"))
            name = entry["name"]
            if not isinstance(name, str) or _generated_art_entry_path(bk_dir, name) != path:
                raise ValueError("Invalid journal filename")
            validated = _generated_art_entry(bk_dir, name)
            if validated is None or name.casefold() in result:
                raise ValueError("Duplicate journal entry")
            result[name.casefold()] = validated
        except (ValueError, UnicodeError, KeyError, TypeError) as exc:
            raise OSError("Invalid generated artwork journal") from exc
    return result


def _safe_art_path(root: Path, path: Path, *, create_parent: bool = False) -> None:
    if root.is_symlink() or root.parent.is_symlink():
        raise OSError("Unsafe artwork root")
    try:
        parts = path.relative_to(root).parts
    except ValueError as exc:
        raise OSError("Artwork outside root") from exc
    if any(part in ("", ".", "..") for part in parts):
        raise OSError("Unsafe artwork path")
    if create_parent:
        root.mkdir(parents=True, exist_ok=True)
    current = root
    for part in parts[:-1]:
        current = current / part
        if current.is_symlink() or (current.exists() and not current.is_dir()):
            raise OSError("Unsafe artwork directory")
        if create_parent:
            current.mkdir(exist_ok=True)
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise OSError("Unsafe artwork target")


def _art_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as fp:
        for chunk in iter(lambda: fp.read(131072), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _generated_art_backup(bk_dir: Path, name: str) -> Path:
    system, sub, filename = name.split("/")
    if system == "Folder":
        return bk_dir / "Folder" / sub / filename
    root = bk_dir / "game-box" / system
    return root / filename if sub == "box" else root / sub / filename


def install_generated_art(source: Path, dest: Path, cat_root: Path, bk_dir: Path) -> bool:
    """Install generated artwork; preserve originals and track only confirmed writes."""
    try:
        name = dest.relative_to(cat_root).as_posix()
    except ValueError as exc:
        raise OSError("Artwork outside catalogue") from exc
    if _generated_art_path(cat_root, name) != dest or source.is_symlink() or not source.is_file():
        raise OSError("Unsafe generated artwork")
    if bk_dir.is_symlink() or bk_dir.parent.is_symlink():
        raise OSError("Unsafe backup directory")
    bk_dir.mkdir(parents=True, exist_ok=True)
    with companion_lock(bk_dir / ".generated-art.lock") as locked:
        if not locked:
            raise OSError("Cannot lock generated artwork journal")
        item = _generated_art_entry(bk_dir, name)
        _safe_art_path(cat_root, dest)
        if item is not None:
            name = item["name"]
            canonical = _generated_art_path(cat_root, name)
            if dest != canonical and not dest.exists():
                # Optional PortMaster spelling on case-sensitive storage.
                return False
            if dest != canonical and (not canonical.exists() or not os.path.samefile(dest, canonical)):
                raise OSError("Conflicting artwork names")
            dest = canonical
        _safe_art_path(cat_root, dest, create_parent=True)
        if item and dest.exists() and _art_hash(dest) not in item["hashes"]:
            system, subdir, _ = name.split("/")
            siblings = ((_generated_art_entry(bk_dir, f"{system}/{sub}/{dest.name}") or {}).get("hashes", [])
                        for sub in ("box_dark", "box_light")) if subdir == "box" else ()
            if not any(_art_hash(dest) in hashes for hashes in siblings):
                return False
        if item and dest.exists():
            digest = _art_hash(dest)
            if digest in item["hashes"] and digest == _art_hash(source):
                return True
        previous = json.dumps(item, sort_keys=True) + "\n" if item is not None else None
        if item is None:
            created = not dest.exists()
            system, sub, filename = name.split("/")
            if created and system != "Folder" and sub == "box":
                raise OSError("Cannot create a game original")
            if not created:
                backup = _generated_art_backup(bk_dir, name)
                _safe_art_path(bk_dir, backup, create_parent=True)
                if not backup.exists():
                    with os.fdopen(os.open(dest, os.O_RDONLY | os.O_NOFOLLOW), "rb") as src:
                        atomic_write_bytes(backup, src.read(), verify=True)
            item = {"name": name, "created": created, "hashes": []}
        fd, tmp = tempfile.mkstemp(prefix=".nrv-art-", dir=str(dest.parent))
        try:
            with os.fdopen(fd, "wb") as out, os.fdopen(os.open(source, os.O_RDONLY | os.O_NOFOLLOW), "rb") as src:
                shutil.copyfileobj(src, out)
                out.flush()
                os.fsync(out.fileno())
            digest = _art_hash(Path(tmp))
            if digest not in item["hashes"]:
                item["hashes"].append(digest)
            # Record before replacement, so a failed write cannot leave an untracked file.
            journal_dir = bk_dir / GENERATED_ART_NAME
            journal_dir.mkdir(exist_ok=True)
            entry = _generated_art_entry_path(bk_dir, name)
            atomic_write_text(entry, json.dumps(item, sort_keys=True) + "\n")
            try:
                os.replace(tmp, dest)
            except OSError:
                # Keep the original eligible for another attempt after a failed rename.
                if previous is None:
                    entry.unlink()
                else:
                    atomic_write_text(entry, previous)
                raise
        finally:
            Path(tmp).unlink(missing_ok=True)
        return True


def cleanup_generated_art(cat_root: Path, bk_dir: Path) -> None:
    """Remove unchanged created files; keep edits, originals and unsafe paths."""
    if not bk_dir.exists():
        return
    if bk_dir.is_symlink() or bk_dir.parent.is_symlink() or not bk_dir.is_dir():
        raise OSError("Unsafe backup directory")
    with companion_lock(bk_dir / ".generated-art.lock") as locked:
        if not locked:
            raise OSError("Cannot lock generated artwork journal")
        journal = _generated_art_journal(bk_dir)
        for item in journal.values():
            name = item["name"]
            path = _generated_art_path(cat_root, name)
            system, sub, _ = name.split("/")
            hashes = list(item["hashes"])
            if sub == "box":
                for variant in ("box_dark", "box_light"):
                    hashes.extend(journal.get(f"{system}/{variant}/{path.name}".casefold(), {}).get("hashes", []))
            try:
                _safe_art_path(cat_root, path)
                changed = path.exists() and _art_hash(path) not in hashes
            except OSError:
                changed = True
            if item["created"]:
                if not changed and path.is_file():
                    path.unlink()
            elif changed:
                # Keep the original in the retired backup without overwriting a user's edit.
                backup = _generated_art_backup(bk_dir, name)
                _safe_art_path(bk_dir, backup)
                if backup.exists():
                    preserve_legacy_backup(bk_dir, backup)


def is_untagged_png(path: Path) -> bool:
    """Protect complete images even when their dimensions resemble a legacy card."""
    if path.is_symlink() or not path.is_file():
        return False
    if read_png_text(path, "NRV_Card") is not None:
        return False
    try:
        if path.stat().st_size > 64 * 1024 * 1024:
            return False
        data = path.read_bytes()
        if not data.startswith(PNG_SIG):
            return False
        offset = len(PNG_SIG)
        seen_header = seen_idat = False
        decoder = zlib.decompressobj()
        expanded = 0
        while offset + 12 <= len(data):
            length, kind = struct.unpack(">I4s", data[offset:offset + 8])
            end = offset + length + 12
            if end > len(data):
                return False
            payload = data[offset + 8:end - 4]
            crc, = struct.unpack(">I", data[end - 4:end])
            if zlib.crc32(kind + payload) & 0xFFFFFFFF != crc:
                return False
            if not seen_header:
                if kind != b"IHDR" or length != 13:
                    return False
                seen_header = True
            elif kind == b"IHDR":
                return False
            if kind == b"IDAT":
                seen_idat = True
                pending = payload
                while pending:
                    expanded += len(decoder.decompress(pending, 65536))
                    if expanded > 128 * 1024 * 1024:
                        return False
                    pending = decoder.unconsumed_tail
            if kind == b"IEND":
                return length == 0 and seen_idat and decoder.eof and end == len(data)
            offset = end
    except (OSError, ValueError, struct.error, zlib.error):
        return False
    return False


def preserve_legacy_backup(bk_dir: Path, backup: Path) -> None:
    """Move an old backup aside without replacing a previous preserved original."""
    _safe_art_path(bk_dir, backup)
    if not backup.exists():
        return
    saved = bk_dir / ".preserved-originals" / backup.relative_to(bk_dir)
    _safe_art_path(bk_dir, saved, create_parent=True)
    if saved.exists():
        digest = _art_hash(backup)
        if _art_hash(saved) == digest:
            backup.unlink()
            return
        saved = saved.parent / ".versions" / (digest + ".png")
        _safe_art_path(bk_dir, saved, create_parent=True)
        if saved.exists():
            if _art_hash(saved) != digest:
                raise OSError("Conflicting preserved artwork")
            backup.unlink()
            return
    backup.rename(saved)


def protect_legacy_art(cat_root: Path, bk_dir: Path) -> None:
    """Keep newly scraped originals instead of restoring an older legacy backup."""
    backup_root = bk_dir / "game-box"
    if backup_root.is_symlink() or not backup_root.is_dir():
        if backup_root.is_symlink():
            raise OSError("Unsafe game backup directory")
        return
    for system in backup_root.iterdir():
        if system.is_symlink() or not system.is_dir():
            continue
        for backup in system.iterdir():
            if backup.is_symlink() or not backup.is_file() or not backup.name.lower().endswith(".png"):
                continue
            name = f"{system.name}/box/{backup.name}"
            cover = _generated_art_path(cat_root, name)
            _safe_art_path(cat_root, cover)
            if _generated_art_entry(bk_dir, name) is not None:
                continue
            if is_untagged_png(cover) and _art_hash(cover) != _art_hash(backup):
                preserve_legacy_backup(bk_dir, backup)


def sync_generated_art(cat_root: Path, bk_dir: Path, mode: str) -> None:
    """Switch paired artwork without overwriting edits to journalled files."""
    if mode not in ("dark", "light"):
        raise ValueError("Invalid artwork mode")
    if cat_root.is_symlink() or cat_root.parent.is_symlink():
        raise OSError("Unsafe catalogue")
    if not cat_root.is_dir():
        return
    target = "box_light" if mode == "light" else "box_dark"
    legacy = "box_daylight" if mode == "light" else "box_midnight"
    alternate = "box_dark" if mode == "light" else "box_light"
    alternate_legacy = "box_midnight" if mode == "light" else "box_daylight"

    def recorded(path: Path) -> dict[str, Any] | None:
        parts = path.relative_to(cat_root).parts
        if len(parts) != 3 or parts[1] not in ("box", "box_dark", "box_light") or not parts[2].lower().endswith(".png"):
            return None
        item = _generated_art_entry(bk_dir, path.relative_to(cat_root).as_posix())
        if item:
            canonical = _generated_art_path(cat_root, item["name"])
            if path != canonical and (not canonical.exists() or not os.path.samefile(path, canonical)):
                raise OSError("Conflicting artwork names")
        return item

    def copy_tree(source: Path, destination: Path) -> None:
        for directory, subdirs, files in os.walk(source, followlinks=False):
            directory_path = Path(directory)
            subdirs[:] = [name for name in subdirs if not (directory_path / name).is_symlink()]
            for filename in files:
                src = directory_path / filename
                dst = destination / src.relative_to(source)
                if src.is_symlink() or not src.is_file() or dst.is_symlink():
                    continue
                _safe_art_path(cat_root, src)
                _safe_art_path(cat_root, dst)
                source_item = recorded(src)
                dest_item = recorded(dst)
                if source_item:
                    hashes = list(source_item["hashes"])
                    parts = src.relative_to(cat_root).parts
                    if parts[1] == "box":
                        for variant in ("box_dark", "box_light"):
                            sibling = _generated_art_entry(bk_dir, f"{parts[0]}/{variant}/{parts[2]}")
                            if sibling:
                                hashes.extend(sibling["hashes"])
                    if _art_hash(src) not in hashes:
                        continue
                    if not dest_item and (dst.exists() or (dst.parent.name == "box" and dst.parent.parent.name != "Folder")):
                        continue
                    install_generated_art(src, dst, cat_root, bk_dir)
                elif not dest_item:
                    src_parts = src.relative_to(cat_root).parts
                    dst_parts = dst.relative_to(cat_root).parts
                    if len(src_parts) == 3 and src_parts[1] == "box" and is_untagged_png(src):
                        continue
                    if len(dst_parts) == 3 and dst_parts[1] == "box" and is_untagged_png(dst):
                        existing = _art_hash(dst)
                        paired = any(
                            (candidate := dst.parent.parent / variant / dst.name).is_file()
                            and not candidate.is_symlink() and _art_hash(candidate) == existing
                            for variant in ("box_dark", "box_light", "box_midnight", "box_daylight")
                        )
                        if not paired:
                            continue
                    _safe_art_path(cat_root, dst, create_parent=True)
                    with os.fdopen(os.open(src, os.O_RDONLY | os.O_NOFOLLOW), "rb") as fp:
                        atomic_write_bytes(dst, fp.read(), verify=True)

    for system in cat_root.iterdir():
        if system.is_symlink() or not system.is_dir():
            continue
        source = system / target
        if source.is_symlink() or not source.is_dir():
            source = system / legacy
        if source.is_symlink() or not source.is_dir():
            continue
        box = system / "box"
        alt = system / alternate
        alt_legacy = system / alternate_legacy
        if box.is_dir() and not box.is_symlink() and not alt.exists() and not alt.is_symlink() and not alt_legacy.exists():
            copy_tree(box, alt)
        if not box.is_symlink():
            copy_tree(source, box)


def migrate_startup_config(storage: Path = STORAGE, mounts: Path = Path("/mnt")) -> None:
    """Copy the old settings once. Leave the old installation and user edits intact."""
    dest = storage / "hook/startup/neoretro-companion/config.env"
    if any(p.is_symlink() for p in (storage, *dest.parents[:3], dest)):
        raise OSError("Unsafe startup path")
    if dest.is_file():
        return
    root = _legacy_root(storage, mounts)
    source = root / "init/neoretro-companion/config.env"
    if not is_safe_target(source) or (root / "init").is_symlink():
        raise OSError("Unsafe legacy configuration")
    if not source.exists():
        return
    if not source.is_file() or source.stat().st_size > 65536:
        raise OSError("Invalid legacy configuration")
    with companion_lock(dest.parent / LOCK_NAME) as locked:
        if not locked or not is_safe_target(dest):
            raise OSError("Cannot lock startup configuration")
        if not dest.exists():
            atomic_write_bytes(dest, source.read_bytes(), mode=0o600)


def read_active_theme_name(theme_active_path: Path = THEME_ACTIVE_DEFAULT) -> str | None:
    """Read the exact active muOS theme name, or None if missing/symlink/unreadable."""
    if theme_active_path.is_symlink() or not theme_active_path.is_file():
        return None
    try:
        raw = theme_active_path.read_text(encoding="utf-8", errors="ignore").strip()
        return raw if raw else None
    except OSError:
        return None


def read_muos_version_code(version_file: Path = MUOS_VERSION_DEFAULT) -> int | None:
    """Read the leading 4-digit muOS release code (e.g. 2601, 2606, 2612), or None."""
    if version_file.is_symlink() or not version_file.is_file():
        return None
    try:
        raw = version_file.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return None
    m = re.search(r"(?<!\d)(\d{4})(?!\d)", raw)
    if not m:
        return None
    return int(m.group(1))


def explore_layout_warning(storage: Path, version_file: Path | None = None) -> str | None:
    """muOS 2612 applies a global Explore style after reading the theme."""
    if (read_muos_version_code(version_file or MUOS_VERSION_DEFAULT) or 0) < 2612:
        return None
    layout = storage / "info/layout/global.json"
    try:
        if not is_safe_target(layout):
            raise ValueError
        data = json.loads(layout.read_text(encoding="utf-8"))
        style = data.get("explore", {}).get("style", 0)
        if type(style) is not int:
            raise ValueError
    except FileNotFoundError:
        return None
    except (AttributeError, OSError, ValueError, RecursionError):
        return "Cannot read the muOS Explore layout. Check info/layout/global.json."
    if style > 0:
        return "Set Explore Layout Style to Theme Default in muOS before changing it in NeoRetro."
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


def _theme_dir_neoretro_mode(tdir: Path) -> str | None:
    """Detect whether a named theme directory holds NeoRetro Dark or Light.

    Skips muOS system directories (`active`, `override`) so cross-theme state
    is never retired or restored into them.
    """
    if tdir.name.lower() in ("active", "override"):
        return None
    mode = neoretro_theme_mode(tdir.name)
    if mode is not None:
        return mode
    marker = tdir / ".neoretro.json"
    if marker.is_file() and not marker.is_symlink():
        try:
            data = json.loads(marker.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                brand = str(data.get("brand", "")).strip().lower()
                v = str(data.get("variant", "")).strip().lower()
                if brand == "neoretro" and v in ("dark", "light"):
                    return v
        except (OSError, ValueError, json.JSONDecodeError):
            pass
    return None


def iter_installed_neoretro_themes(theme_root: Path | None = None) -> list[tuple[Path, str]]:
    """Return `(theme_dir, mode)` for installed NeoRetro themes (excluding `active`/`override`)."""
    root = theme_root or (STORAGE / "theme")
    out: list[tuple[Path, str]] = []
    if root.is_symlink() or not root.is_dir():
        return out
    for tdir in sorted(root.iterdir()):
        if tdir.is_symlink() or not tdir.is_dir():
            continue
        mode = _theme_dir_neoretro_mode(tdir)
        if mode is not None:
            out.append((tdir, mode))
    return out


def folder_box_has_art(cat_root: Path) -> bool:
    """Return True when `cat_root/Folder/box` holds at least one real image file."""
    fbox = cat_root / "Folder" / "box"
    if fbox.is_symlink() or not fbox.is_dir():
        return False
    try:
        for p in fbox.iterdir():
            if (
                not p.name.startswith(".")
                and not p.is_symlink()
                and p.is_file()
                and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".svg")
            ):
                return True
    except OSError:
        return False
    return False


def retire_theme_folder_aliases(theme_root: Path | None = None, bk_dir: Path | None = None) -> int:
    """Back up once and unlink built-in `<theme>/catalogue/Folder/box/<res>/*.png` aliases.

    In muOS 2606.0, `catalogue.c` checks `cat_theme` before `cat_info`. Removing NeoRetro's
    built-in standalone aliases once Companion manages `MUOS/info/catalogue/Folder/box/`
    prevents shadowing personalized `ports.png`, Smart Folder Matcher cards, and user packs.
    Uninstall restores these backed-up PNGs cleanly.
    """
    troot = theme_root or (STORAGE / "theme")
    broot = bk_dir or BK_DIR
    if broot.is_symlink():
        return 0
    retired = 0
    for tdir, _mode in iter_installed_neoretro_themes(troot):
        cat_box = tdir / "catalogue" / "Folder" / "box"
        if cat_box.is_symlink() or not cat_box.is_dir():
            continue
        for rdir in sorted(cat_box.iterdir()):
            if rdir.is_symlink() or not rdir.is_dir():
                continue
            for png in sorted(rdir.glob("*.png")):
                if png.is_symlink() or not png.is_file() or png.name.startswith("."):
                    continue
                bk_dst = broot / "themes" / tdir.name / "catalogue" / "Folder" / "box" / rdir.name / png.name
                try:
                    if not is_safe_target(bk_dst):
                        continue
                    if not bk_dst.exists():
                        bk_dst.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(png, bk_dst)
                    png.unlink()
                    retired += 1
                except OSError:
                    continue
    return retired


def _strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
        inner = val[1:-1]
        if val[0] == '"':
            inner = inner.replace('\\"', '"').replace("\\\\", "\\")
        return inner
    return val


def parse_env(path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not path.is_file() or path.is_symlink():
        return out
    try:
        for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            m = ENV_LINE_RE.match(stripped)
            if m:
                out[m.group(1)] = _strip_quotes(m.group(2))
    except OSError:
        return out
    return out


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
    loaded = None
    if not state_path.is_symlink() and state_path.is_file():
        try:
            loaded = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
    if isinstance(loaded, dict):
        base.update(loaded)
        if not isinstance(base.get("visual_overrides"), dict):
            base["visual_overrides"] = {}
    # A first catalogue scan may save state before the next explicit mode switch.
    if not isinstance(loaded, dict) or loaded.get("explore_mode") not in VALID_EXPLORE_MODES:
        mode = parse_env(CONFIG_FILE).get("EXPLORE_MODE")
        base["explore_mode"] = mode if mode in VALID_EXPLORE_MODES else "list"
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


def write_folder_option(visual_dir: Path, key: str, value: int) -> None:
    """Keep Supernova's variable cache and on-disk folder settings in sync."""
    target = visual_dir / key
    if key not in EXPLORE_FOLDER_OPTIONS or value not in (0, 1):
        raise ValueError(f"Invalid folder setting: {key}")
    if not is_safe_target(target) or not target.is_file():
        raise OSError(f"Unavailable folder setting: {key}")
    if visual_dir != Path("/opt/muos/config/visual"):
        atomic_write_text(target, str(value))
        return
    try:
        subprocess.run(
            ["/opt/muos/frontend/tool/muvarctl", "set", "global", f"visual/{key}", str(value)],
            capture_output=True, check=True, timeout=5,
        )
    except subprocess.SubprocessError as exc:
        raise OSError(f"muvarctl failed for {key}") from exc


def record_visual_override(
    bk_dir: Path,
    key: str,
    orig: int | str,
    applied: int,
    *,
    pending: bool = False,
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
    if pending:
        overrides[key]["pending"] = True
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


def png_corners_transparent(path: Path, max_alpha: int = 16) -> bool:
    """Pure-stdlib check whether top-left (0,0) and top-right (w-1,0) pixels are transparent.

    Handles non-interlaced 8-bit RGBA (`color_type == 6`) and indexed PNG with `tRNS`
    (`color_type == 3`). Decompresses only enough IDAT data for row 0 (capped at 64 KiB).
    """
    if path.is_symlink() or not path.is_file():
        return False
    try:
        with path.open("rb") as fp:
            hdr = fp.read(29)
            if len(hdr) < 29 or hdr[:8] != PNG_SIG:
                return False
            ihdr_len, ihdr_type = struct.unpack(">I4s", hdr[8:16])
            if ihdr_type != b"IHDR" or ihdr_len < 13:
                return False
            w, h, bit_depth, color_type, _comp, _filt, interlace = struct.unpack(">IIBBBBB", hdr[16:29])
            if w <= 0 or h <= 0 or w > 8192 or interlace != 0:
                return False
            if color_type == 6 and bit_depth == 8:
                row_len = 1 + w * 4
                bpp = 4
            elif color_type == 3 and bit_depth == 8:
                row_len = 1 + w
                bpp = 1
            else:
                return False
            if row_len > 65536:
                return False
            fp.seek(8 + 12 + ihdr_len)
            trns: bytes | None = None
            decomp = zlib.decompressobj()
            row = bytearray()
            while len(row) < row_len:
                ch = fp.read(8)
                if len(ch) < 8:
                    break
                clen, ctype = struct.unpack(">I4s", ch)
                if ctype == b"tRNS" and clen <= 256:
                    trns = fp.read(clen)
                    fp.read(4)
                elif ctype == b"IDAT" and clen <= 16 * 1024 * 1024:
                    remaining = clen
                    while remaining > 0 and len(row) < row_len:
                        chunk = fp.read(min(remaining, 8192))
                        if not chunk:
                            break
                        remaining -= len(chunk)
                        row.extend(decomp.decompress(chunk, row_len - len(row)))
                    if remaining > 0:
                        fp.seek(remaining + 4, os.SEEK_CUR)
                    else:
                        fp.read(4)
                elif ctype == b"IEND":
                    break
                else:
                    fp.seek(clen + 4, os.SEEK_CUR)
            if len(row) < row_len:
                return False
            filt = row[0]
            if filt not in (0, 1, 2, 3, 4):
                return False
            unf = bytearray(row_len - 1)
            for i in range(row_len - 1):
                raw_b = row[1 + i]
                left = unf[i - bpp] if i >= bpp else 0
                if filt in (0, 2):
                    unf[i] = raw_b
                elif filt in (1, 4):
                    # On row 0 prior row bytes b=c=0, so Paeth predictor Pr == left.
                    unf[i] = (raw_b + left) & 0xFF
                else:
                    unf[i] = (raw_b + (left >> 1)) & 0xFF
            if color_type == 6:
                a_left = unf[3]
                a_right = unf[(w - 1) * bpp + 3]
                return a_left <= max_alpha and a_right <= max_alpha
            if color_type == 3 and trns is not None:
                il = unf[0]
                ir = unf[w - 1]
                al = trns[il] if il < len(trns) else 255
                ar = trns[ir] if ir < len(trns) else 255
                return al <= max_alpha and ar <= max_alpha
            return False
    except (OSError, struct.error, zlib.error):
        return False


def _is_raw_backup_png(backup_path: Path) -> bool:
    """Return True only when `backup_path` is a real, non-symlink, unframed PNG."""
    if backup_path.is_symlink() or not backup_path.is_file():
        return False
    bdim = read_png_dimensions(backup_path)
    if bdim is None:
        return False
    if read_png_text(backup_path, "NRV_Card") is not None:
        return False
    if bdim in KNOWN_CARD_CANVASES and png_has_alpha(backup_path) and png_corners_transparent(backup_path):
        return False
    return True


def classify_png_card(path: Path, backup_path: Path | None = None) -> str:
    """Unified pure-stdlib card classifier shared across reconcile, framer, and daemon.

    Returns one of: `"v3"`, `"legacy_migratable"`, `"legacy_unbacked"`, `"raw"`, `"invalid"`.
    """
    dim = read_png_dimensions(path)
    if dim is None:
        return "invalid"
    tag = read_png_text(path, "NRV_Card")
    if tag is not None:
        if tag.startswith("v3;") or tag == "v3":
            return "v3"
        if tag.startswith("v1;") or tag.startswith("v2;") or tag in ("v1", "v2"):
            has_bk = (backup_path is None) or _is_raw_backup_png(backup_path)
            return "legacy_migratable" if has_bk else "legacy_unbacked"
    if dim in KNOWN_CARD_CANVASES and png_has_alpha(path) and png_corners_transparent(path):
        return "v3"
    if (
        dim in LEGACY_CANVASES
        and backup_path is not None
        and _is_raw_backup_png(backup_path)
        and png_has_alpha(path)
        and png_corners_transparent(path)
    ):
        return "legacy_migratable"
    return "raw"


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


if __name__ == "__main__":
    if sys.argv[1:] not in (["migrate-config"], ["migrate-backups"], ["cleanup-generated"], ["protect-legacy-art"],
                            ["sync-generated-art", "dark"], ["sync-generated-art", "light"]):
        raise SystemExit(1)
    try:
        if sys.argv[1] == "sync-generated-art":
            sync_generated_art(STORAGE / "info/catalogue", BK_DIR, sys.argv[2])
        elif sys.argv[1] == "protect-legacy-art":
            protect_legacy_art(STORAGE / "info/catalogue", BK_DIR)
        elif sys.argv[1] == "cleanup-generated":
            cleanup_generated_art(STORAGE / "info/catalogue", BK_DIR)
        elif sys.argv[1] == "migrate-backups":
            migrate_backups()
        elif HOOK_INSTALL and is_neoretro_theme(read_active_theme_name()):
            migrate_startup_config()
        else:
            raise SystemExit(1)
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Cannot import NeoRetro data: {exc}") from exc
