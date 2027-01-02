#!/usr/bin/env python3
"""NeoRetro Hardware-Aware Device Personalizer (On-Device, Pure Stdlib + ImageMagick).

Reads real muOS hardware descriptors from /opt/muos/device/config/ and personalizes:
  1. Theme bootlogo (.png + .bmp), charge, wall/muxcharge, screensaver.png
  2. Transition splash footers (reboot, shutdown, load, reset, kiosk)
  3. Main menu top showcase cards (info / explore / config) hardware specs
  4. Custom PortMaster folder card (`PORTS.png` / `PortMaster.png` / `External - Ports.png`)
     featuring the user's exact handheld render & real SoC/screen specs!

Always backs up original generic theme files before modifying so Uninstall restores 100%.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

STORAGE = Path("/run/muos/storage")
DEV_CFG = Path("/opt/muos/device/config")
MUOS_VER_FILE = Path("/opt/muos/config/system/version")
THEME_ROOT = STORAGE / "theme"
CAT_ROOT = STORAGE / "info/catalogue"

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))
import nrv_state  # noqa: E402

BACKUP_ROOT = nrv_state.BK_DIR
DEVICES_DIR = SCRIPT_DIR / "devices"
TPL_ROOT = SCRIPT_DIR / "templates"
FONTS_DIR = SCRIPT_DIR / "fonts"
MAGICK = shutil.which("magick") or "/usr/bin/magick"

# Curated catalog of popular muOS handhelds (exact board IDs + substring aliases)
DEVICE_DB: dict[str, dict] = {
    "rg40xx-h": {
        "display": "ANBERNIC RG 40XX H",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '4.0" 640x480 4:3 IPS',
        "art": "rg40xx-h.png",
        "ports_art": "rg40xx-h_ports.png",
        "features": "Dual RGB • HDMI • Wi-Fi/BT",
    },
    "rg40xx-v": {
        "display": "ANBERNIC RG 40XX V",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '4.0" 640x480 4:3 IPS',
        "art": "rg40xx-v.png",
        "features": "RGB Stick • HDMI • Wi-Fi/BT",
    },
    "rg-sp": {
        "display": "ANBERNIC RG SP",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.4" 720x480 3:2 IPS',
        "art": "rg-sp.png",
        "features": "Hall Lid • HDMI • Wi-Fi/BT",
    },
    "rg34xx-sp": {
        "display": "ANBERNIC RG34XX SP",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.4" 720x480 3:2 IPS',
        "art": "rg34xx-sp.png",
        "features": "Hall Lid • Dual Sticks • HDMI",
    },
    "rg35xx-sp": {
        "display": "ANBERNIC RG35XX SP",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rg35xx-sp.png",
        "features": "Hall Lid • HDMI • Wi-Fi/BT",
    },
    "rg34xx": {
        "display": "ANBERNIC RG34XX",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.4" 720x480 3:2 IPS',
        "art": "rg34xx.png",
        "features": "3:2 GBA • HDMI • Wi-Fi/BT",
    },
    "rg-cubexx": {
        "display": "ANBERNIC RG CUBEXX",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.95" 720x720 1:1 IPS',
        "art": "rg-cubexx.png",
        "features": "1:1 Square • Dual RGB • HDMI",
    },
    "rg35xx-h": {
        "display": "ANBERNIC RG35XX H",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rg35xx-h.png",
        "features": "Dual Sticks • HDMI • Wi-Fi/BT",
    },
    "rg35xx-plus": {
        "display": "ANBERNIC RG35XX PLUS",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rg35xx-plus.png",
        "features": "Classic Vertical • HDMI • Wi-Fi",
    },
    "rg28xx": {
        "display": "ANBERNIC RG28XX",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '2.8" 640x480 4:3 IPS',
        "art": "rg28xx.png",
        "features": "Micro Pocket • HDMI • Offline",
    },
    "tui-brick": {
        "display": "TRIMUI BRICK",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '3.2" 1024x768 4:3 HiDPI',
        "art": "tui-brick.png",
        "features": "HiDPI 4:3 • RGB LED • Wi-Fi/BT",
    },
    "tui-spoon": {
        "display": "TRIMUI SMART PRO",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '4.96" 1280x720 16:9 IPS',
        "art": "tui-spoon.png",
        "features": "16:9 Wide • Dual RGB • Wi-Fi/BT",
    },
    "tui-smpro-s": {
        "display": "TRIMUI SMART PRO S",
        "soc": "ALLWINNER A523",
        "cpu": "Octa A55 2.0GHz • Mali-G57",
        "screen": '4.96" 1280x720 16:9 IPS',
        "art": "tui-spoon.png",
        "features": "16:9 Wide • Dual RGB • Wi-Fi/BT",
    },
    "tui-brick-pro": {
        "display": "TRIMUI BRICK PRO",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '3.95" 1024x768 4:3 HiDPI',
        "art": "tui-brick.png",
        "features": "HiDPI 4:3 • RGB LED • Wi-Fi/BT",
    },
    "rg35xx-2024": {
        "display": "ANBERNIC RG35XX 2024",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rg35xx-plus.png",
        "features": "Classic Vertical • HDMI",
    },
    "rg35xx-pro": {
        "display": "ANBERNIC RG35XX PRO",
        "soc": "ALLWINNER H700",
        "cpu": "Quad A53 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rg35xx-pro.png",
        "features": "Dual Sticks • HDMI • Wi-Fi/BT",
    },
    "rg35xx-og": {
        "display": "ANBERNIC RG35XX",
        "soc": "ACTIONS ATM7039S",
        "cpu": "Quad A9 1.6GHz • SGX544MP",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rg35xx-plus.png",
        "features": "Classic Vertical • HDMI",
    },
    "rg-arc-d": {
        "display": "ANBERNIC RG ARC-D",
        "soc": "ROCKCHIP RK3566",
        "cpu": "Quad A55 1.8GHz • Mali-G52",
        "screen": '4.0" 640x480 4:3 IPS',
        "art": "rg-arc-d.png",
        "features": "6-Button • HDMI • Wi-Fi/BT",
    },
    "rg-vita-pro": {
        "display": "ANBERNIC RG VITA PRO",
        "soc": "ROCKCHIP RK3576",
        "cpu": "Octa A72/A53 • Mali-G52",
        "screen": '5.5" 1920x1080 16:9 IPS',
        "art": "rg-vita-pro.png",
        "features": "1080p Touch • Wi-Fi/BT",
    },
    "rg300x": {
        "display": "ANBERNIC RG300X",
        "soc": "INGENIC JZ4770",
        "cpu": "Dual XBurst 1.0GHz • GC860",
        "screen": '3.0" 640x480 4:3 IPS',
        "art": "rg300x.png",
        "features": "Classic Pocket • HDMI",
    },
    "mgx-zero28": {
        "display": "MAGICX ZERO 28",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '2.8" 640x480 4:3 IPS',
        "art": "mgx-zero28.png",
        "features": "Compact • Dual Sticks • Wi-Fi",
    },
    "rk-xu-mini-m": {
        "display": "MAGICX XU MINI M",
        "soc": "ROCKCHIP RK3326",
        "cpu": "Quad A35 1.5GHz • Mali-G31",
        "screen": '2.8" 640x480 4:3 IPS',
        "art": "rk-xu-mini-m.png",
        "features": "Compact • Dual Sticks",
    },
    "pwk-rgb30": {
        "display": "POWKIDDY RGB30",
        "soc": "ROCKCHIP RK3566",
        "cpu": "Quad A55 1.8GHz • Mali-G52",
        "screen": '4.0" 720x720 1:1 IPS',
        "art": "pwk-rgb30.png",
        "features": "1:1 Square • HDMI • Wi-Fi/BT",
    },
    "pwk-rgb20pro": {
        "display": "POWKIDDY RGB20 PRO",
        "soc": "ROCKCHIP RK3566",
        "cpu": "Quad A55 1.8GHz • Mali-G52",
        "screen": '3.2" 1024x768 4:3 IPS',
        "art": "pwk-rgb20pro.png",
        "features": "HiDPI 4:3 • HDMI • Wi-Fi/BT",
    },
    "pwk-v10": {
        "display": "POWKIDDY V10",
        "soc": "ROCKCHIP RK3326",
        "cpu": "Quad A35 1.5GHz • Mali-G31",
        "screen": '3.5" 480x320 3:2 IPS',
        "art": "pwk-v10.png",
        "features": "3:2 GBA • Compact Vertical",
    },
    "pwk-v20": {
        "display": "POWKIDDY V20",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "pwk-v20.png",
        "features": "Dual Sticks • Vertical 4:3",
    },
    "pwk-v90s": {
        "display": "POWKIDDY V90S",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "pwk-v90s.png",
        "features": "Clamshell • 4:3 IPS",
    },
    "pwk-x55": {
        "display": "POWKIDDY X55",
        "soc": "ROCKCHIP RK3566",
        "cpu": "Quad A55 1.8GHz • Mali-G52",
        "screen": '5.5" 1280x720 16:9 IPS',
        "art": "pwk-x55.png",
        "features": "16:9 Wide • HDMI • Wi-Fi/BT",
    },
    "rk-g350-v": {
        "display": "BATLEXP G350",
        "soc": "ROCKCHIP RK3326",
        "cpu": "Quad A35 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rk-g350-v.png",
        "features": "Dual Sticks • Vertical 4:3",
    },
    "rk-l35": {
        "display": "GENERIC L35",
        "soc": "ROCKCHIP RK3326",
        "cpu": "Quad A35 1.5GHz • Mali-G31",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rk-l35.png",
        "features": "Dual Sticks • Vertical 4:3",
    },
    "rk-pixel-2": {
        "display": "GKD PIXEL 2",
        "soc": "ROCKCHIP RK3326S",
        "cpu": "Quad A35 1.5GHz • Mali-G31",
        "screen": '2.4" 640x480 4:3 IPS',
        "art": "rk-pixel-2.png",
        "features": "Metal Pocket • 4:3 IPS",
    },
    "rk-bubble": {
        "display": "GKD BUBBLE",
        "soc": "ROCKCHIP RK3566",
        "cpu": "Quad A55 1.8GHz • Mali-G52",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "rk-bubble.png",
        "features": "Horizontal • HDMI • Wi-Fi",
    },
    "gcs-h36s": {
        "display": "GCS H36S",
        "soc": "ALLWINNER A133P",
        "cpu": "Quad A53 1.8GHz • PowerVR",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "gcs-h36s.png",
        "features": "Horizontal • Dual Sticks",
    },
    "miyoo-a30": {
        "display": "MIYOO A30",
        "soc": "ALLWINNER A33",
        "cpu": "Quad A7 1.2GHz • Mali-400",
        "screen": '2.8" 640x480 4:3 IPS',
        "art": "miyoo-a30.png",
        "features": "Single Stick • Wi-Fi • Pocket",
    },
    "miyoo-flip": {
        "display": "MIYOO FLIP",
        "soc": "ROCKCHIP RK3566",
        "cpu": "Quad A55 1.8GHz • Mali-G52",
        "screen": '3.5" 640x480 4:3 IPS',
        "art": "miyoo-flip.png",
        "features": "Hall Lid • Dual Sticks • Wi-Fi/BT",
    },
}


def _read_txt(p: Path, default: str = "") -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore").strip()
    except OSError:
        return default


def _read_int(p: Path, default: int) -> int:
    val = _read_txt(p, str(default))
    try:
        return int(val)
    except ValueError:
        return default


def _read_flag(rel: str) -> int:
    return _read_int(DEV_CFG / rel, 0)


def detect_hardware() -> dict:
    board = _read_txt(DEV_CFG / "board/name", "").lower().strip()
    w = _read_int(DEV_CFG / "screen/width", 640)
    h = _read_int(DEV_CFG / "screen/height", 480)
    res = f"{w}x{h}"
    if res not in ("640x480", "720x480", "720x720", "1024x768", "1280x720"):
        res = "640x480"

    ver_raw = _read_txt(MUOS_VER_FILE, "MUOS")
    ver_clean = ver_raw.replace("_", " ").upper().strip()
    if not ver_clean:
        ver_clean = "MUOS"
    elif not ver_clean.startswith("MUOS"):
        ver_clean = f"MUOS {ver_clean}"

    has_rgb = _read_flag("led/rgb") == 1 or _read_flag("board/rgb") == 1
    has_net = _read_flag("board/network") == 1
    has_bt = _read_flag("board/bluetooth") == 1
    has_hdmi = _read_flag("board/hdmi") == 1
    has_lid = _read_flag("board/lid") == 1
    has_sd2 = Path("/mnt/sdcard/MUOS").is_dir() or Path("/mnt/sdcard/ROMS").is_dir()

    # Exact or fuzzy match against DEVICE_DB
    key = board
    if key not in DEVICE_DB:
        norm = re.sub(r"[^a-z0-9]+", "", board)
        for dk in DEVICE_DB:
            if re.sub(r"[^a-z0-9]+", "", dk) == norm:
                key = dk
                break
        else:
            if "rgsp" in norm and "34" not in norm and "35" not in norm:
                key = "rg-sp"
            elif "34xxsp" in norm:
                key = "rg34xx-sp"
            elif "35xx2024" in norm:
                key = "rg35xx-2024"
            elif "35xxpro" in norm:
                key = "rg35xx-pro"
            elif "35xxog" in norm:
                key = "rg35xx-og"
            elif "35xxsp" in norm:
                key = "rg35xx-sp"
            elif "cubexx" in norm:
                key = "rg-cubexx"
            elif "40xxh" in norm:
                key = "rg40xx-h"
            elif "40xxv" in norm:
                key = "rg40xx-v"
            elif "34xx" in norm:
                key = "rg34xx"
            elif "35xxh" in norm:
                key = "rg35xx-h"
            elif "35xx" in norm:
                key = "rg35xx-plus"
            elif "28xx" in norm:
                key = "rg28xx"
            elif "brickpro" in norm:
                key = "tui-brick-pro"
            elif "brick" in norm:
                key = "tui-brick"
            elif "smpros" in norm or "smartpros" in norm:
                key = "tui-smpro-s"
            elif "spoon" in norm or "smartpro" in norm:
                key = "tui-spoon"
            elif "rgb20pro" in norm:
                key = "pwk-rgb20pro"
            elif "rgb30" in norm:
                key = "pwk-rgb30"
            elif "zero28" in norm:
                key = "mgx-zero28"
            elif "xuminim" in norm:
                key = "rk-xu-mini-m"
            elif "miyooa30" in norm:
                key = "miyoo-a30"
            elif "miyooflip" in norm:
                key = "miyoo-flip"
            elif "arcd" in norm:
                key = "rg-arc-d"
            elif "vitapro" in norm:
                key = "rg-vita-pro"
            elif "rg300x" in norm:
                key = "rg300x"
            elif "g350" in norm and "rg350" not in norm:
                key = "rk-g350-v"
            elif norm in ("rkl35", "l35", "genericl35", "gameconsolel35"):
                key = "rk-l35"
            elif "pixel2" in norm:
                key = "rk-pixel-2"
            elif "bubble" in norm:
                key = "rk-bubble"
            elif "h36s" in norm:
                key = "gcs-h36s"
            elif norm in ("x55", "pwkx55", "powkiddyx55"):
                key = "pwk-x55"
            elif norm in ("v90s", "pwkv90s", "powkiddyv90s"):
                key = "pwk-v90s"
            elif norm in ("v20", "pwkv20", "powkiddyv20"):
                key = "pwk-v20"
            elif norm in ("v10", "pwkv10", "powkiddyv10"):
                key = "pwk-v10"

    entry = DEVICE_DB.get(key)
    info: dict[str, object]
    if entry:
        info = dict(entry)
    else:
        pretty = board.upper().replace("-", " ") if board else "MUOS HANDHELD"
        feats = []
        if has_lid:
            feats.append("Hall Lid")
        if has_rgb:
            feats.append("RGB LED")
        if has_hdmi:
            feats.append("HDMI")
        if has_net:
            feats.append("Wi-Fi")
        info = {
            "display": pretty,
            "soc": "ARM64 LINUX",
            "cpu": "ARM64 Quad-Core Linux",
            "screen": f"{w}x{h} IPS",
            "art": "neoretro_emblem.png",
            "features": " • ".join(feats) if feats else "Portable Linux",
        }

    info.update(
        {
            "board": board or "unknown",
            "res": res,
            "w": w,
            "h": h,
            "muos_ver": ver_clean,
            "has_rgb": has_rgb,
            "has_net": has_net,
            "has_bt": has_bt,
            "has_hdmi": has_hdmi,
            "has_lid": has_lid,
            "has_sd2": has_sd2,
            "storage_label": "SD1 + SD2" if has_sd2 else "SD1 Storage",
        }
    )
    return info


def backup_once(src: Path, rel_bucket: str) -> None:
    if not src.exists() or src.is_symlink():
        return
    dst = BACKUP_ROOT / rel_bucket / src.name
    if dst.exists() or dst.is_symlink():
        return  # Never overwrite original clean backup!
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def backup_banner(theme: Path, res: str, src: Path, bucket: str, *, refresh_only: bool = False) -> bool:
    """Keep the original for repeat renders, but start a new backup on theme upgrade."""
    dst = BACKUP_ROOT / bucket / src.name
    marker = theme / ".neoretro.json"
    for path, root in ((src, theme), (marker, theme), (dst, BACKUP_ROOT)):
        if root.is_symlink() or path.resolve() != root.resolve() / path.relative_to(root):
            raise OSError(f"Unsafe banner path: {path}")
    if not src.is_file():
        return False
    stamp = dst.parent / ".explore.sha256"
    if stamp.is_symlink():
        raise OSError("Unsafe banner stamp")
    try:
        meta = json.loads(marker.read_text(encoding="utf-8")) if marker.is_file() else {}
    except (ValueError, OSError):
        return False
    key = "explore_grid_sha256" if bucket.endswith("/grid_muxlaunch") else "explore_sha256"
    hashes = meta.get(key) if isinstance(meta, dict) else None
    expected = hashes.get(res) if isinstance(hashes, dict) else None
    clean = src.read_bytes()
    live = hashlib.sha256(clean).hexdigest()
    if refresh_only:
        if live != expected or not dst.is_file() or not stamp.is_file():
            return False
        previous = stamp.read_text(encoding="utf-8", errors="replace").strip()
        if previous == live or not re.fullmatch(r"[a-f0-9]{64}", previous):
            return False
        # Older installations used the original's digest to protect an unmarked edit.
        if previous == hashlib.sha256(dst.read_bytes()).hexdigest():
            return False
    if not dst.exists():
        if expected and live != expected:
            return False
        nrv_state.atomic_write_bytes(dst, clean, verify=True)
        return True
    old = dst.read_bytes()
    if old == clean and (not expected or live == expected):
        return True
    if not expected or live != expected:
        # An unmarked edit must also survive the shell uninstaller.
        if not stamp.exists():
            nrv_state.atomic_write_text(stamp, hashlib.sha256(old).hexdigest())
        return live == stamp.read_text().strip() and (not expected or hashlib.sha256(old).hexdigest() == expected)
    archive = BACKUP_ROOT / ".previous-banners" / (hashlib.sha256(old).hexdigest() + ".png")
    if not nrv_state.is_safe_target(archive):
        raise OSError(f"Unsafe banner archive: {archive}")
    if not archive.exists():
        nrv_state.atomic_write_bytes(archive, old, verify=True)
    if archive.read_bytes() != old:
        raise OSError("Previous banner backup differs")
    nrv_state.atomic_write_bytes(dst, clean, verify=True)
    return True


def resolve_font(kind: str) -> str:
    p = FONTS_DIR / ("IBMPlexSans-Bold.ttf" if kind == "sans" else "JetBrainsMono-Bold.ttf")
    return str(p) if p.is_file() else "DejaVu-Sans-Bold"


def esc(s: str) -> str:
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", s)
    if s.startswith("@"):
        s = " " + s
    return s.replace("\\", "\\\\").replace("'", "\\'").replace("%", "%%")


def shadow_sublayer(rx: int, ry: int, col: str, blur_sigma: float) -> tuple[list[str], int, int]:
    """Build a genuine Gaussian-blurred elliptical ground shadow sub-layer (zero hard edges!)."""
    bw = max(8, int(rx * 2 + blur_sigma * 6 + 6))
    bh = max(8, int(ry * 2 + blur_sigma * 6 + 6))
    args = [
        "(", "-size", f"{bw}x{bh}", "xc:none",
        "-fill", col, "-stroke", "none",
        "-draw", f"ellipse {bw // 2},{bh // 2} {rx},{ry} 0,360",
        "-blur", f"0x{blur_sigma:.1f}", ")",
    ]
    return args, bw, bh


def atomic_magick(cmd: list[str], out_path: Path, out_prefix: str = "") -> bool:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".nrvp_", suffix=out_path.suffix, dir=str(out_path.parent))
    os.close(fd)
    tmp_p = Path(tmp)
    try:
        subprocess.run(cmd + [f"{out_prefix}{tmp_p}"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        os.replace(tmp_p, out_path)
        return True
    except subprocess.CalledProcessError as e:
        print(f"magick error on {out_path.name}: {e.stderr.decode(errors='ignore').strip()}", file=sys.stderr)
        tmp_p.unlink(missing_ok=True)
        return False


def find_neoretro_themes() -> list[tuple[Path, str]]:
    out: list[tuple[Path, str]] = []
    if not THEME_ROOT.is_dir():
        return out
    for d in sorted(THEME_ROOT.iterdir()):
        if d.is_symlink() or not d.is_dir():
            continue
        mk = d / ".neoretro.json"
        if mk.is_file() and not mk.is_symlink():
            try:
                data = json.loads(mk.read_text(encoding="utf-8"))
                v = data.get("variant", "dark") if isinstance(data, dict) else "dark"
                if v in ("dark", "light"):
                    out.append((d, v))
            except (OSError, ValueError, json.JSONDecodeError) as exc:
                print(f"Skipping unreadable theme marker {mk}: {exc}", file=sys.stderr)
    return out


def personalize_theme(theme_dir: Path, variant: str, hw: dict, *, refresh_only: bool = False) -> bool:
    res = hw["res"]
    img_dir = theme_dir / res / "image"
    if not img_dir.is_dir():
        return False

    w, h = (int(v) for v in res.split("x"))
    sc = min(w / 640.0, h / 480.0)
    is_dark = variant == "dark"
    bg_hex = "#141122" if is_dark else "#F8F4EC"
    panel_hex = "#201B36" if is_dark else "#FFFFFF"
    recess_hex = "#17132B" if is_dark else "#F2ECE0"
    ink_hex = "#F6F1E6" if is_dark else "#241D2E"
    muted_hex = "#ACA3CE" if is_dark else "#6C6076"
    acc_hex = "#E27996" if is_dark else "#8F3B33"

    art_p = DEVICES_DIR / hw["art"]
    if not art_p.is_file():
        art_p = DEVICES_DIR / "neoretro_emblem.png"

    sans_f = resolve_font("sans")
    mono_f = resolve_font("mono")
    bkt = f"themes/{theme_dir.name}/{res}"

    sh_col = "rgba(0,0,0,0.44)" if is_dark else "rgba(92,76,56,0.18)"
    if refresh_only:
        return _render_home(theme_dir, res, art_p, is_dark, sc, acc_hex, sh_col, refresh_only=True)

    # 1. Bootlogo (.png + .bmp) — full crisp personalized boot screen with user's exact console!
    boot_png = img_dir / "bootlogo.png"
    if boot_png.is_file():
        backup_once(boot_png, bkt)
        boot_bmp = img_dir / "bootlogo.bmp"
        if boot_bmp.is_file():
            backup_once(boot_bmp, bkt)

        art_w, art_h = round(w * 0.42), round(h * 0.44)
        cy_art = round(h * 0.38)
        f_big = max(22, round(28 * sc))
        f_sub = max(11, round(12 * sc))
        f_tag = max(9, round(10 * sc))
        m_off = round(26 * sc)
        bl = round(20 * sc)
        cx = w // 2
        cy_div = round(h * 0.812)
        half = max(4, round(5 * sc))
        gap = round(10 * sc)
        span = round(180 * sc)
        divider_col = "rgba(172,163,206,0.43)" if is_dark else "rgba(108,96,118,0.43)"

        cmd = [
            MAGICK, "-size", f"{w}x{h}", f"gradient:{bg_hex}-{'#0F0D1B' if is_dark else '#EFE8DC'}",
            # Corner brackets
            "-fill", "none", "-stroke", acc_hex, "-strokewidth", "2",
            "-draw", f"polyline {m_off},{m_off+bl} {m_off},{m_off} {m_off+bl},{m_off}",
            "-draw", f"polyline {w-m_off-bl},{m_off} {w-m_off},{m_off} {w-m_off},{m_off+bl}",
            "-draw", f"polyline {m_off},{h-m_off-bl} {m_off},{h-m_off} {m_off+bl},{h-m_off}",
            "-draw", f"polyline {w-m_off-bl},{h-m_off} {w-m_off},{h-m_off} {w-m_off},{h-m_off-bl}",
            "-stroke", "none",
            # Top eyebrow
            "-font", mono_f, "-pointsize", str(f_tag), "-fill", muted_hex,
            "-gravity", "North", "-annotate", f"+0+{round(h * 0.065)}",
            esc(f"NEORETRO STUDIO  •  {hw['soc']}"),
            # Soft Gaussian-blurred ground contact shadow under handheld
            *shadow_sublayer(round(art_w * 0.34), max(6, round(8 * sc)), "rgba(0,0,0,0.44)" if is_dark else "rgba(92,76,56,0.20)", 5.5 * sc)[0],
            "-gravity", "North", "-geometry", f"+0+{min(round(h * 0.56), cy_art + art_h // 2 - round(10 * sc)) - shadow_sublayer(round(art_w * 0.34), max(6, round(8 * sc)), 'black', 5.5 * sc)[2] // 2}", "-composite",
            # Handheld studio illustration
            "(", str(art_p), "-filter", "Triangle", "-resize", f"{art_w}x{art_h}", ")",
            "-gravity", "North", "-geometry", f"+0+{max(round(h*0.14), cy_art - art_h//2)}", "-composite",
            # Headline & Device Model
            "-font", sans_f, "-pointsize", str(f_big), "-fill", ink_hex,
            "-gravity", "North", "-annotate", f"+0+{round(h * 0.64)}", "NEORETRO",
            "-font", mono_f, "-pointsize", str(f_sub), "-fill", acc_hex,
            "-gravity", "North", "-annotate", f"+0+{round(h * 0.725)}",
            esc(f"{hw['display']}  •  {hw['muos_ver']}"),
            # Static divider: centered accent diamond flanked by muted rules
            "-stroke", divider_col, "-strokewidth", "2",
            "-draw", f"line {cx - span // 2},{cy_div} {cx - half - gap},{cy_div}",
            "-draw", f"line {cx + half + gap},{cy_div} {cx + span // 2},{cy_div}",
            "-fill", acc_hex, "-stroke", "none",
            "-draw", f"polygon {cx},{cy_div - half} {cx + half},{cy_div} {cx},{cy_div + half} {cx - half},{cy_div}",
            # Bottom spec line
            "-font", mono_f, "-pointsize", str(f_tag), "-fill", muted_hex,
            "-gravity", "North", "-annotate", f"+0+{round(h * 0.865)}",
            esc(f"BOOTING FRONTEND  •  {hw['screen']}"),
        ]
        if atomic_magick(cmd, boot_png) and res in ("640x480", "720x480", "720x720"):
            atomic_magick([MAGICK, str(boot_png)], boot_bmp, out_prefix="BMP3:")

    # 2. Stamp real device footer onto transition splashes (reboot / shutdown / load / reset / kiosk / charge)
    f_tag = max(9, round(10 * sc))
    footer_txt = f"{hw['display']}  •  {hw['muos_ver']}"
    card_h = min(h - round(64 * sc), round(396 * sc))
    y_bot = (h + card_h) // 2 - round(24 * sc)
    band_h = round(20 * sc)
    band_w = min(w - round(110 * sc), round(430 * sc))
    bx0 = (w - band_w) // 2

    for role in ("reboot", "shutdown", "load", "kiosk"):
        sp = img_dir / f"{role}.png"
        if not sp.is_file():
            continue
        backup_once(sp, bkt)
        src_clean = BACKUP_ROOT / bkt / sp.name
        cmd = [
            MAGICK, str(src_clean if src_clean.is_file() else sp),
            "-fill", panel_hex, "-stroke", "none",
            "-draw", f"rectangle {bx0},{y_bot - band_h//2} {bx0 + band_w},{y_bot + band_h//2}",
            "-font", mono_f, "-pointsize", str(f_tag), "-fill", muted_hex,
            "-gravity", "North", "-annotate", f"+0+{y_bot - f_tag//2 - 2}", esc(footer_txt),
        ]
        atomic_magick(cmd, sp)

    # 3. Screensaver icon -> user's exact console!
    ss_png = img_dir / "screensaver.png"
    if ss_png.is_file():
        backup_once(ss_png, bkt)
        ss_sz = max(128, round(128 * sc))
        atomic_magick(
            [
                MAGICK, "-size", f"{ss_sz}x{ss_sz}", "xc:none",
                "(", str(art_p), "-filter", "Triangle", "-resize", f"{int(ss_sz*0.9)}x{int(ss_sz*0.9)}", ")",
                "-gravity", "Center", "-composite",
            ],
            ss_png,
        )

    # 4. Personalize image/charge.png & wall/muxcharge.png (unified 472x396 card, NO hard circle, soft Gaussian shadow!)
    card_w = min(w - round(84 * sc), round(472 * sc))
    pad_c = round(16 * sc)
    hdr_h_c = round(32 * sc)
    y0_c = (h - card_h) // 2
    x0_c = (w - card_w) // 2
    recess_line = "#3A3163" if is_dark else "#D9CCBA"

    chg = img_dir / "charge.png"
    if chg.is_file():
        backup_once(chg, bkt)
        src_clean = BACKUP_ROOT / bkt / chg.name
        st_top = y0_c + pad_c + hdr_h_c + round(12 * sc)
        st_h = round(card_h * 0.415)
        st_bot = st_top + st_h
        scy = st_top + st_h // 2
        aw_c, ah_c = int((card_w - 2 * pad_c) * 0.56), int(st_h * 0.80)
        sh_args, _sbw, sbh = shadow_sublayer(int(card_w * 0.15), max(5, round(6 * sc)), sh_col, 5.0 * sc)
        atomic_magick(
            [
                MAGICK, str(src_clean if src_clean.is_file() else chg),
                # Clean recessed stage refill + Gaussian contact shadow + user's console (ZERO hard circle!)
                "-fill", recess_hex, "-stroke", recess_line, "-strokewidth", "2",
                "-draw", f"roundrectangle {x0_c + pad_c},{st_top} {x0_c + card_w - pad_c},{st_bot} 9,9",
                "-stroke", "none",
                *sh_args,
                "-gravity", "North", "-geometry", f"+0+{st_bot - round(16 * sc) - sbh // 2}", "-composite",
                "(", str(art_p), "-filter", "Triangle", "-resize", f"{aw_c}x{ah_c}", ")",
                "-gravity", "North", "-geometry", f"+0+{scy - round(4 * sc) - ah_c // 2}", "-composite",
                # Personalized footer stamp
                "-fill", panel_hex,
                "-draw", f"rectangle {bx0},{y_bot - band_h//2} {bx0 + band_w},{y_bot + band_h//2}",
                "-font", mono_f, "-pointsize", str(f_tag), "-fill", muted_hex,
                "-gravity", "North", "-annotate", f"+0+{y_bot - f_tag//2 - 2}", esc(footer_txt),
            ],
            chg,
        )

    mc = img_dir / "wall/muxcharge.png"
    if mc.is_file():
        backup_once(mc, f"{bkt}/wall")
        src_clean = BACKUP_ROOT / f"{bkt}/wall" / mc.name
        bay_top = y0_c + pad_c + hdr_h_c + round(12 * sc)
        bay_bot = max(round(h * 0.344) + round(44 * sc), bay_top + round(88 * sc))
        cy_art = (bay_bot + (y0_c + card_h - round(34 * sc))) // 2 - round(4 * sc)
        fy = y0_c + card_h - round(24 * sc)
        aw, ah = round(176 * sc), round(120 * sc)
        sh_args, _sbw, sbh = shadow_sublayer(round(68 * sc), max(5, round(6 * sc)), sh_col, 5.5 * sc)
        atomic_magick(
            [
                MAGICK, str(src_clean if src_clean.is_file() else mc),
                "-fill", panel_hex, "-stroke", "none",
                "-draw", f"rectangle {x0_c + pad_c},{bay_bot + 3} {x0_c + card_w - pad_c},{y0_c + card_h - round(10 * sc)}",
                *sh_args,
                "-gravity", "North", "-geometry", f"+0+{cy_art + round(54 * sc) - sbh // 2}", "-composite",
                "(", str(art_p), "-filter", "Triangle", "-resize", f"{aw}x{ah}", ")",
                "-gravity", "North", "-geometry", f"+0+{cy_art - ah // 2}", "-composite",
                "-font", mono_f, "-pointsize", str(f_tag), "-fill", muted_hex,
                "-gravity", "North", "-annotate", f"+0+{fy - f_tag // 2 - 2}", esc(footer_txt),
            ],
            mc,
        )

    return _render_home(theme_dir, res, art_p, is_dark, sc, acc_hex, sh_col)


def _render_home(theme_dir: Path, res: str, art_p: Path, is_dark: bool, sc: float,
                 acc_hex: str, sh_col: str, *, refresh_only: bool = False) -> bool:
    img_dir = theme_dir / res / "image"
    bkt = f"themes/{theme_dir.name}/{res}"
    changed = False

    def render(cmd: list[str], live: Path, kind: str) -> bool:
        stamp = BACKUP_ROOT / bkt / kind / ".explore.sha256"
        if not refresh_only:
            if not atomic_magick(cmd, live):
                return False
            nrv_state.atomic_write_text(stamp, hashlib.sha256(live.read_bytes()).hexdigest())
            return True

        # Publish the stamp first. If interrupted, the stock image still qualifies for a retry.
        with tempfile.TemporaryDirectory(dir=live.parent, prefix=".nrv_home_") as tmp:
            staged = Path(tmp) / live.name
            if not atomic_magick(cmd, staged):
                raise OSError("Could not render Home artwork")
            if live.is_symlink() or live.read_bytes() != (stamp.parent / live.name).read_bytes():
                return False
            nrv_state.atomic_write_text(stamp, hashlib.sha256(staged.read_bytes()).hexdigest())
            os.replace(staged, live)
            return True

    metrics_p = TPL_ROOT / res / "metrics.json"
    if metrics_p.is_file():
        cm = json.loads(metrics_p.read_text(encoding="utf-8"))
        bay = cm.get("banner_bay")
        g_px = int(cm.get("grid_icon_px", 44))

        # 5a. Upper showcase banner Icon Bay (`static/muxlaunch/explore.png`)
        exp_ov = img_dir / "static/muxlaunch/explore.png"
        if bay and backup_banner(theme_dir, res, exp_ov, f"{bkt}/static_muxlaunch", refresh_only=refresh_only):
            src_clean = BACKUP_ROOT / f"{bkt}/static_muxlaunch" / exp_ov.name
            bx0, by0, bay_s, bay_r = [int(v) for v in bay]
            bay_bg = "#120E20" if is_dark else "#F2ECE0"
            dot_col = "rgba(255,255,255,0.043)" if is_dark else "rgba(92,76,56,0.047)"
            bk = max(6, round(7 * sc))
            aw = int(bay_s * 0.78)
            sh_bay, sbw_b, sbh_b = shadow_sublayer(int(bay_s * 0.28), max(4, round(5 * sc)), sh_col, 4.5 * sc)
            step = max(10, round(10 * sc))
            dot_draws = []
            for dy in range(step // 2, bay_s - 6, step):
                off = ((dy // step) % 2) * (step // 2)
                for dx in range(step // 2 + off, bay_s - 6, step):
                    dot_draws.append(f"rectangle {bx0 + dx},{by0 + dy} {bx0 + dx + 1},{by0 + dy + 1}")
            if render(
                [
                    MAGICK, str(src_clean if src_clean.is_file() else exp_ov),
                    # Refill recessed Icon Bay identically to Explore/Collection stage (#120E20 / #FAF4E8 + dot-grid)
                    "-fill", bay_bg, "-stroke", acc_hex, "-strokewidth", "2",
                    "-draw", f"roundrectangle {bx0},{by0} {bx0 + bay_s - 1},{by0 + bay_s - 1} {bay_r},{bay_r}",
                    "-fill", dot_col, "-stroke", "none",
                    "-draw", " ".join(dot_draws),
                    "-fill", "none", "-stroke", acc_hex, "-strokewidth", "2",
                    "-draw", f"polyline {bx0+bk},{by0+bk+bk} {bx0+bk},{by0+bk} {bx0+bk+bk},{by0+bk}",
                    "-draw", f"polyline {bx0+bay_s-1-bk-bk},{by0+bk} {bx0+bay_s-1-bk},{by0+bk} {bx0+bay_s-1-bk},{by0+bk+bk}",
                    "-draw", f"polyline {bx0+bk},{by0+bay_s-1-bk-bk} {bx0+bk},{by0+bay_s-1-bk} {bx0+bk+bk},{by0+bay_s-1-bk}",
                    "-draw", f"polyline {bx0+bay_s-1-bk-bk},{by0+bay_s-1-bk} {bx0+bay_s-1-bk},{by0+bay_s-1-bk} {bx0+bay_s-1-bk},{by0+bay_s-1-bk-bk}",
                    "-stroke", "none",
                    *sh_bay,
                    "-gravity", "NorthWest",
                    "-geometry", f"+{bx0 + bay_s // 2 - sbw_b // 2}+{by0 + int(bay_s * 0.80) - sbh_b // 2}",
                    "-composite",
                    "(", "-size", f"{bay_s}x{bay_s}", "xc:none",
                    "(", str(art_p), "-trim", "+repage", "-filter", "Triangle", "-resize", f"{aw}x{aw}" , ")",
                    "-gravity", "Center", "-geometry", f"+0-{round(2 * sc)}", "-composite", ")",
                    "-gravity", "NorthWest", "-geometry", f"+{bx0}+{by0}", "-composite",
                ],
                exp_ov, "static_muxlaunch",
            ):
                changed = True

        # 5b. Matching 4x2 grid icon #1 (`grid/muxlaunch/explore.png`)
        exp_grid = img_dir / "grid/muxlaunch/explore.png"
        if backup_banner(theme_dir, res, exp_grid, f"{bkt}/grid_muxlaunch", refresh_only=refresh_only):
            if render(
                [
                    MAGICK, "-size", f"{g_px}x{g_px}", "xc:none",
                    "(", str(art_p), "-filter", "Triangle", "-resize", f"{g_px}x{g_px}", ")",
                    "-gravity", "Center", "-composite",
                ],
                exp_grid, "grid_muxlaunch",
            ):
                changed = True
    return changed


def refresh_home(hw: dict) -> bool:
    """Restore only previously personalized Home art replaced by a theme archive."""
    if not nrv_state.is_neoretro_theme(nrv_state.read_active_theme_name()):
        return False
    if nrv_state.parse_env(nrv_state.CONFIG_FILE).get("ENABLE_PERSONALIZE") != "1":
        return False
    changed = False
    for theme, variant in find_neoretro_themes():
        if nrv_state.neoretro_theme_mode(theme.name) == variant:
            if personalize_theme(theme, variant, hw, refresh_only=True):
                changed = True
    return changed


def personalize_portmaster_cards(hw: dict, themes: list[tuple[Path, str]] | None = None) -> None:
    """Generate custom PortMaster folder card (`PORTS.png` / `PortMaster.png` / `External - Ports.png`)
    featuring the user's exact console illustration & real SoC/display hardware specs!"""
    res = hw["res"]
    tdir = TPL_ROOT / res
    metrics_p = tdir / "metrics.json"
    if not metrics_p.is_file():
        return
    cm = json.loads(metrics_p.read_text(encoding="utf-8"))
    sc = float(cm["scale_min"])
    art_name = hw.get("ports_art") or hw["art"]
    art_p = DEVICES_DIR / art_name
    if not art_p.is_file():
        art_p = DEVICES_DIR / hw["art"]
    if not art_p.is_file():
        art_p = DEVICES_DIR / "portmaster_generic.png"

    mono_f = resolve_font("mono")
    hb = cm["folder_hdr_bar"]
    st = cm["folder_stage"]
    sw, sh = cm["folder_stage_w"], cm["folder_stage_h"]
    tx = cm["text_x"]

    with tempfile.TemporaryDirectory(prefix="nrv_ports_") as td:
        td_path = Path(td)
        for mode, box_sub in (("dark", "box_dark"), ("light", "box_light")):
            shell_p = tdir / f"shell_{mode}.png"
            if not shell_p.is_file():
                continue
            card_ver = str(cm.get("card_version") or ("v3" if "card_h" in cm else "v2"))
            exp_cw = int(cm.get("card_w") or cm.get("w") or 0)
            exp_ch = int(cm.get("card_h") or cm.get("h") or 0)
            shell_dim = nrv_state.read_png_dimensions(shell_p)
            if exp_cw > 0 and exp_ch > 0 and shell_dim is not None and shell_dim != (exp_cw, exp_ch):
                print(
                    f"Skipping PortMaster card ({mode}): shell {shell_dim} != expected {(exp_cw, exp_ch)}",
                    file=sys.stderr,
                )
                continue
            th = cm["themes"][mode]
            hdr_bg = th.get("hdr_bg", "#2D264C" if mode == "dark" else "#EAE2D3")
            hdr_fg = th.get("hdr_fg", "#F6F1E6" if mode == "dark" else "#241D2E")
            stripe_acc = th.get("accent", "#E27996" if mode == "dark" else "#8F3B33")
            stage_bd = th.get("stage_bd_hex", "#6E63A6" if mode == "dark" else "#8C7D68")
            stripe_w = max(4, round(4 * sc))
            hdr_mid_dy = ((hb[1] + hb[3]) // 2) - (int(cm["card_h"] if "card_h" in cm else cm["h"]) // 2)

            # Compose onto clean folder shell dimensions using unified monolithic palette
            card_out_tmp = td_path / f"nrv_ports_{mode}.png"
            aw, ah = int(sw * 0.88), int(sh * 0.86)
            dot_col = "rgba(255,255,255,0.043)" if mode == "dark" else "rgba(92,76,56,0.047)"
            sh_col_pm = "rgba(0,0,0,0.44)" if mode == "dark" else "rgba(92,76,56,0.18)"
            step_pm = max(10, round(10 * sc))
            pm_dots = []
            for dy in range(step_pm // 2, sh - 6, step_pm):
                off = ((dy // step_pm) % 2) * (step_pm // 2)
                for dx in range(step_pm // 2 + off, sw - 6, step_pm):
                    pm_dots.append(f"rectangle {st[0] + dx},{st[1] + dy} {st[0] + dx + 1},{st[1] + dy + 1}")
            sh_pm, sbw_pm, sbh_pm = shadow_sublayer(int(sw * 0.30), max(5, round(6 * sc)), sh_col_pm, 5.0 * sc)
            cmd = [
                MAGICK, str(shell_p),
                # Clear Variant B stage rect area & draw Folder stage
                "-fill", "#181428" if mode == "dark" else "#FFFFFF", "-stroke", "none",
                "-draw", f"rectangle {cm['card'][0]+6},{cm['card'][1]+6} {cm['card'][2]-6},{cm['card'][3]-6}",
                # Unified Monolithic Header bar + exact 0.0px vertically centered title via -gravity West
                "-fill", hdr_bg,
                "-draw", f"roundrectangle {hb[0]},{hb[1]} {hb[2]},{hb[3]} {cm['folder_hdr_r']},{cm['folder_hdr_r']}",
                "-fill", stripe_acc,
                "-draw", f"roundrectangle {hb[0]},{hb[1]} {hb[0] + stripe_w},{hb[3]} 3,3",
                "-font", mono_f, "-pointsize", str(cm["font_hdr"]), "-fill", hdr_fg,
                "-gravity", "West",
                "-annotate", f"+{hb[0] + stripe_w + max(8, round(9 * sc))}{hdr_mid_dy:+d}",
                "PORTMASTER PORTS",
                # Calm architectural Stage bay matching Explore system cards (#120E20 / #FAF4E8 + dot-grid)
                "-gravity", "NorthWest",
                "-fill", "#120E20" if mode == "dark" else "#F2ECE0",
                "-stroke", stage_bd, "-strokewidth", "2",
                "-draw", f"roundrectangle {st[0]},{st[1]} {st[2]},{st[3]} {cm['stage_r']},{cm['stage_r']}",
                "-fill", dot_col, "-stroke", "none",
                "-draw", " ".join(pm_dots),
                # Soft Gaussian contact shadow + dead-center trimmed handheld render (zero empty right/bottom void!)
                *sh_pm,
                "-gravity", "NorthWest",
                "-geometry", f"+{st[0] + sw // 2 - sbw_pm // 2}+{st[3] - round(22 * sc) - sbh_pm // 2}",
                "-composite",
                "(", "-size", f"{sw}x{sh}", "xc:none",
                "(", str(art_p), "-trim", "+repage", "-filter", "Triangle", "-resize", f"{aw}x{ah}", ")",
                "-gravity", "Center", "-geometry", f"+0-{round(3 * sc)}", "-composite", ")",
                "-gravity", "NorthWest", "-geometry", f"+{st[0]}+{st[1]}", "-composite",
                # Clean 2-tone device telemetry footer (zero 4-color rainbow!)
                "-font", mono_f, "-pointsize", str(cm["font_sub"]), "-fill", stripe_acc,
                "-annotate", f"+{tx}+{st[3] + round(10 * sc)}", esc(f"{hw['display'][:28]}"),
                "-font", mono_f, "-pointsize", str(cm["font_mono"]), "-fill", th["ink"],
                "-annotate", f"+{tx}+{st[3] + round(30 * sc)}", esc(f"CPU: {hw['cpu'][:30]}"),
                "-fill", th["muted"],
                "-annotate", f"+{tx}+{st[3] + round(49 * sc)}", esc(f"VID: {hw['screen'][:30]}"),
                "-fill", th["muted"],
                "-annotate", f"+{tx}+{st[3] + round(68 * sc)}", esc(f"API: GL4ES / SDL2 • {hw['storage_label']}"),
                "-set", "NRV_Card", f"{card_ver};stage={st[0]},{st[1]},{sw},{sh}",
            ]
            if not atomic_magick(cmd, card_out_tmp):
                continue

            # Write to Folder/box* for all standard PortMaster folder names (backing up originals first!)
            active_is_light = "light" in _read_txt(Path("/opt/muos/config/theme/active")).lower()

            targets = [CAT_ROOT / "Folder" / box_sub]
            if (mode == "light" and active_is_light) or (mode == "dark" and not active_is_light):
                targets.append(CAT_ROOT / "Folder/box")

            for t_box in targets:
                for fname in ("PORTS.png", "PortMaster.png", "External - Ports.png", "Ports.png"):
                    dst = t_box / fname
                    if dst.is_symlink():
                        continue
                    nrv_state.install_generated_art(card_out_tmp, dst, CAT_ROOT, BACKUP_ROOT)

            # Shadowing guard (catalogue.c checks cat_theme before cat_info): keep any still-present
            # `catalogue/Folder/box/<res>/ports.png` *and* `portmaster.png` inside installed NeoRetro
            # themes in sync with the device-personalized PortMaster card (when ENABLE_FOLDERS=0 leaves
            # built-in aliases in place). Symlinked theme files stay untouched.
            for theme_dir, var in themes or []:
                t_mode = nrv_state.neoretro_theme_mode(theme_dir.name) or str(var).strip().lower()
                if t_mode != mode:
                    continue
                for alias_file in ("ports.png", "portmaster.png"):
                    theme_ports = theme_dir / "catalogue" / "Folder" / "box" / res / alias_file
                    if theme_ports.is_file() and not theme_ports.is_symlink():
                        backup_once(theme_ports, f"themes/{theme_dir.name}/catalogue/Folder/box/{res}")
                        tmp_dst = theme_ports.with_name(f".{alias_file}.tmp")
                        try:
                            shutil.copy2(card_out_tmp, tmp_dst)
                            os.replace(tmp_dst, theme_ports)
                        except OSError:
                            tmp_dst.unlink(missing_ok=True)
                            raise


def main() -> None:
    nrv_state.cleanup_legacy_tasks()
    ap = argparse.ArgumentParser(description="NeoRetro Hardware-Aware Device Personalizer")
    ap.add_argument("--refresh-upgrade", action="store_true", help="Restore Home and Explore after an upgrade")
    ap.add_argument("--probe", action="store_true", help="Print detected hardware JSON and exit")
    ap.add_argument("--apply", action="store_true", help="Personalize installed NeoRetro themes + PortMaster card")
    args = ap.parse_args()

    hw = detect_hardware()
    if args.refresh_upgrade:
        from carousel_grid_builder import refresh_explore_layout

        with nrv_state.companion_lock() as locked:
            if not locked:
                raise OSError("Could not lock the Companion profile")
            layout = refresh_explore_layout(find_neoretro_themes(), hw["res"])
            home = refresh_home(hw)
        if layout or home:
            print("refreshed")
        return
    if args.probe:
        print(json.dumps(hw, indent=2))
        return
    if args.apply:
        if not Path(MAGICK).exists() and not shutil.which("magick"):
            print("ImageMagick not found — skipping personalization.", file=sys.stderr)
            sys.exit(1)
        themes = find_neoretro_themes()
        for tdir, var in themes:
            print(f"Personalizing {tdir.name} ({var}) for {hw['display']} ({hw['res']})...")
            personalize_theme(tdir, var, hw)
        personalize_portmaster_cards(hw, themes=themes)
        print(f"Done! Personalized {len(themes)} theme(s) + PortMaster card for {hw['display']}.")


if __name__ == "__main__":
    main()
