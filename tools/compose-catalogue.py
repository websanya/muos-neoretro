#!/usr/bin/env python3
"""NeoRetro v1.0 Multi-Resolution Catalogue Composer (Folder Cards + Game Cards + Splashes).

Generates crisp, timeless, device-agnostic platform Folder cards (`Folder/box/*.png` &
`Folder/grid/*.png`) and optional framed Game Vitrine cards across all 5 muOS resolutions.

Key v1.0 improvements:
  - Timeless real console hardware telemetry (CPU, Video/Res, Audio, Release Year) —
    ZERO personal overlay or shader names.
  - Soft editorial NeoRetro Light card chassis (#B3A38B warm stone border + muted
    journal-print headers) matching NeoRetro Light seamlessly.
  - Embeds PNG `tEXt` metadata (`NRV_Card=v1;stage=x,y,w,h`) in every card for instant
    <0.1ms deterministic cropping inside `neoretro_coll_daemon.py`.
"""

from __future__ import annotations

import argparse
import colorsys
import re
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont, PngImagePlugin

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent
sys.path.insert(0, str(TOOLS_DIR))

from layout_spec import ALL_RESOLUTIONS, SPECS, ResolutionSpec

FONTS_DIR = REPO_ROOT / "fonts"
CONSOLES_DIR = REPO_ROOT / "assets/consoles"
ICONS_DIR = REPO_ROOT / "assets/icons"

FONT_SANS_BOLD = FONTS_DIR / "IBMPlexSans-Bold.ttf"
FONT_MONO_BOLD = FONTS_DIR / "JetBrainsMono-Bold.ttf"

# Timeless real console hardware specifications (art_id, official, model_code, year, accent, cpu, vid, snd, box_style, canonical_names)
PLATFORMS = [
    ("fc", "NINTENDO FAMICOM", "HVC-001", "1983", "B42B3C", "6502 Ricoh 2A03 @ 1.79 MHz", "256x240 PPU • 54 Colors", "5-ch APU Mono + Exp Audio", "cart", ["FC", "NES", "Nintendo NES - Famicom"]),
    ("fds", "FAMICOM DISK SYSTEM", "HVC-022", "1986", "C23040", "Ricoh 2A03 + RP2C33 Disk", "256x240 PPU • Quick Disk", "5-ch APU + Wavetable Synth", "cart", ["FDS", "Nintendo Famicom Disk System"]),
    ("sfc", "SUPER FAMICOM", "SHVC-001", "1990", "C8404B", "65C816 Ricoh 5A22 @ 3.58 MHz", "256x224 Mode 7 • 32K Colors", "Sony SPC700 8-ch ADPCM", "cart", ["SFC", "SNES", "Nintendo SNES - SFC"]),
    ("gb", "GAME BOY", "DMG-01", "1989", "598229", "Sharp SM83 @ 4.19 MHz", "160x144 Reflective 4-Shade", "4-ch Stereo PSG Chiptune", "cart", ["GB", "Nintendo Game Boy"]),
    ("gbc", "GAME BOY COLOR", "CGB-001", "1998", "824CD6", "Sharp SM83 @ 8.38 MHz", "160x144 TFT • 32K Palette", "4-ch Stereo PSG Chiptune", "cart", ["GBC", "Nintendo Game Boy Color"]),
    ("gba", "GAME BOY ADVANCE", "AGB-001", "2001", "684ED8", "32-bit ARM7TDMI @ 16.8 MHz", "240x160 3:2 TFT • 32K Colors", "Dual 8-bit DAC + GB Stereo", "cart", ["GBA", "Nintendo Game Boy Advance"]),
    ("n64", "NINTENDO 64", "NUS-001", "1996", "3276B8", "64-bit VR4300 @ 93.75 MHz", "RCP 62.5 MHz • 320x240 3D", "16-bit ADPCM Stereo DSP", "cart", ["N64", "Nintendo N64"]),
    ("nds", "NINTENDO DS", "NTR-001", "2004", "4B72B8", "ARM946E-S 67 MHz + ARM7", "Dual 256x192 TFT + Touch", "16-ch PCM / ADPCM Stereo", "cart", ["NDS", "Nintendo DS"]),
    ("vb", "VIRTUAL BOY", "VUE-001", "1995", "B82834", "32-bit NEC V810 @ 20 MHz", "Dual 384x224 Red LED 3D", "6-ch Stereo Wavetable", "cart", ["VB", "Nintendo Virtual Boy"]),
    ("gw", "GAME & WATCH", "WIDE SCREEN", "1980", "B58A28", "Sharp SM5xx 4-bit MCU", "Segmented Reflective LCD", "Piezo Beeper Mono Tone", "cart", ["GW", "Nintendo Game & Watch"]),
    ("pokemini", "POKEMON MINI", "MIN-001", "2001", "2B8FA3", "Epson S1C88 8-bit @ 4 MHz", "96x64 Monochrome LCD", "Single-Channel Piezo PWM", "cart", ["POKEMINI", "POKE", "Nintendo Pokemon Mini"]),
    ("sg1000", "SEGA SG-1000", "SG-1000", "1983", "B83B3B", "Zilog Z80A @ 3.58 MHz", "TMS9918A 256x192 • 16 Colors", "SN76489 4-ch PSG Mono", "cart", ["SG1000", "SEGA SG-1000"]),
    ("md", "SEGA MEGA DRIVE", "HAA-2510", "1988", "2E66CC", "Motorola 68000 @ 7.67 MHz", "320x224 VDP • 512 Palette", "YM2612 6-ch FM + SN76489", "cart", ["MD", "GENESIS", "Sega Mega Drive - Genesis"]),
    ("sms", "SEGA MASTER SYSTEM", "MK-2000", "1985", "C43A40", "Zilog Z80A @ 3.58 MHz", "256x192 VDP • 64 Colors", "SN76489 PSG + YM2413 FM", "cart", ["SMS", "MS", "Sega Master System"]),
    ("gg", "SEGA GAME GEAR", "HGG-3210", "1990", "3B6DC4", "Zilog Z80 @ 3.58 MHz", "160x144 Backlit 4096 Colors", "Stereo SN76489 PSG", "cart", ["GG", "Sega Game Gear"]),
    ("mdcd", "SEGA MEGA CD", "HAA-2910", "1991", "3A62B8", "Dual 68000 (12.5 + 7.6 MHz)", "ASIC Scaling + 320x224", "8-ch Ricoh PCM + CD-DA", "jewel", ["MDCD", "SEGACD", "Sega Mega CD - Sega CD"]),
    ("sega32x", "SEGA 32X", "MK-84000", "1994", "C44E32", "Dual Hitachi SH-2 @ 23 MHz", "320x224 • 32K Colors + 3D", "10-bit Stereo PWM + YM2612", "cart", ["SEGA32X", "32X", "Sega 32X"]),
    ("saturn", "SEGA SATURN", "HST-3200", "1994", "406EB5", "Dual SH-2 @ 28.6 MHz", "VDP1 + VDP2 • 320x224/704", "Yamaha SCSP 32-ch FM/PCM", "jewel", ["SATURN", "Sega Saturn"]),
    ("dc", "SEGA DREAMCAST", "HKT-3000", "1998", "CC6224", "Hitachi SH-4 @ 200 MHz", "PowerVR2 CLX2 • 640x480", "Yamaha AICA 64-ch ARM7", "jewel", ["DC", "Sega Dreamcast"]),
    ("naomi", "SEGA NAOMI", "ARCADE PCB", "1998", "3470C4", "Hitachi SH-4 @ 200 MHz", "PowerVR2 • 640x480 60Hz", "Yamaha AICA 64-ch Stereo", "cart", ["NAOMI", "SEGA Naomi"]),
    ("atomiswave", "SAMMY ATOMISWAVE", "AW-01", "2003", "4E9E3B", "Hitachi SH-4 @ 200 MHz", "PowerVR2 • 640x480 Arcade", "Yamaha AICA 64-ch Stereo", "cart", ["ATOMISWAVE", "Atomiswave"]),
    ("ps", "SONY PLAYSTATION", "SCPH-1000", "1994", "2D7FA3", "MIPS R3000A @ 33.9 MHz", "GTE 3D • 320x240 / 640x480", "24-ch ADPCM SPU + CD-DA", "jewel", ["PS", "PSX", "Sony PlayStation"]),
    ("psp", "PLAYSTATION PORTABLE", "PSP-1000", "2004", "3A6AA8", "MIPS R4000 @ 333 MHz", "480x272 16:9 TFT • 3D GPU", "Media Engine Stereo + ATRAC", "jewel", ["PSP", "Sony PlayStation Portable"]),
    ("3do", "PANASONIC 3DO", "FZ-1", "1993", "C44E32", "32-bit ARM60 @ 12.5 MHz", "Dual Cel Engines • 320x240", "16-bit 20-ch DSP + CD-DA", "jewel", ["3DO", "Panasonic 3DO"]),
    ("arcade", "ARCADE CABINETS", "JAMMA", "1980s", "B84B6E", "Multi-Board 68K / Z80 / SH", "240p RGB CRT Raster", "Yamaha FM + ADPCM Stereo", "cart", ["ARCADE", "MAME", "Arcade"]),
    ("fbneo", "FINALBURN NEO", "CPS / MVS", "1990s", "C25042", "Capcom CPS-1/2/3 & Cave", "384x224 Arcade 60Hz", "QSound / YM2151 Stereo", "cart", ["FBNEO", "FinalBurn Neo"]),
    ("neogeo", "SNK NEO GEO", "MVS / AES", "1990", "B57D1E", "Motorola 68000 @ 12 MHz", "320x224 • 4096 On-Screen", "YM2610 15-ch FM + ADPCM", "cart", ["NEOGEO", "SNK Neo Geo"]),
    ("neocd", "SNK NEO GEO CD", "CD-T01", "1994", "B57D1E", "Motorola 68000 @ 12 MHz", "320x224 • 4096 On-Screen", "YM2610 15-ch FM + CD-DA", "jewel", ["NEOCD", "NEO CD", "NEOGEOCD", "SNK Neo Geo CD"]),
    ("ngp", "NEO GEO POCKET COLOR", "NEOP-A1", "1999", "2E7DA3", "Toshiba TLCS-900H @ 6.14 MHz", "160x152 TFT • 146 Colors", "T6W28 Stereo PSG + DAC", "cart", ["NGP", "NGPC", "SNK Neo Geo Pocket - Color"]),
    ("pce", "NEC PC ENGINE", "PI-TG001", "1987", "C46528", "Hudson HuC6280 @ 7.16 MHz", "HuC6270 • 256-512px • 482c", "6-ch Stereo Wavetable PSG", "cart", ["PCE", "TG16", "NEC PC Engine", "TurboGrafx-16"]),
    ("pcecd", "PC ENGINE CD-ROM2", "IFU-30", "1988", "B35334", "HuC6280 7.16 MHz + SuperCD", "512-Color Arcade Sprites", "6-ch PSG + ADPCM + CD-DA", "jewel", ["PCECD", "TGCD", "NEC PC Engine CD", "TurboGrafx CD"]),
    ("wsc", "WONDERSWAN COLOR", "WSC-001", "2000", "2A7D74", "NEC V30MZ 16-bit @ 3.07 MHz", "224x144 • TATE Portrait", "4-ch Stereo Wavetable", "cart", ["WSC", "WS", "Bandai WonderSwan - Color"]),
    ("atari2600", "ATARI 2600", "CX2600", "1977", "AD5428", "MOS 6507 @ 1.19 MHz", "TIA Racing-the-Beam 128c", "2-ch TIA Synth Audio", "cart", ["ATARI2600", "A2600", "ATARI", "Atari 2600"]),
    ("a5200", "ATARI 5200 / 8-BIT", "CX5200", "1982", "B55828", "MOS 6502C @ 1.79 MHz", "ANTIC + GTIA • 256 Colors", "4-ch POKEY Synth Audio", "cart", ["A5200", "A800", "Atari 5200", "Atari 8-bit Family"]),
    ("a7800", "ATARI 7800", "CX7800", "1986", "BD4B3C", "6502C SALLY @ 1.79 MHz", "MARIA GPU • 320x240 25c", "2-ch TIA + Optional POKEY", "cart", ["A7800", "Atari 7800"]),
    ("lynx", "ATARI LYNX", "PAG-0201", "1989", "3D709E", "Mikey 65SC02 + Suzy 16 MHz", "160x102 Backlit + Scaling", "4-ch Stereo 8-bit DAC", "cart", ["LYNX", "Atari Lynx"]),
    ("intv", "MATTEL INTELLIVISION", "MODEL 2609", "1979", "9C6B32", "16-bit CP1610 @ 895 kHz", "STIC 159x96 • 16 Colors", "AY-3-8914 3-ch PSG Audio", "cart", ["INTV", "Mattel Intellivision"]),
    ("coleco", "COLECOVISION", "MODEL 2400", "1982", "B84B32", "Zilog Z80A @ 3.58 MHz", "TMS9928A 256x192 • 16c", "SN76489A 4-ch PSG Audio", "cart", ["COLECO", "ColecoVision"]),
    ("vectrex", "GCE VECTREX", "HP-3000", "1982", "3C7EA6", "Motorola 68A09 @ 1.5 MHz", "9-inch Portrait Vector CRT", "AY-3-8912 3-ch PSG Mono", "cart", ["VECTREX", "GCE Vectrex"]),
    ("amiga", "COMMODORE AMIGA", "A500 / A1200", "1985", "4564AD", "Motorola 68000 / 68EC020", "OCS/AGA • 320x256 HAM", "Paula 4-ch 8-bit Stereo DMA", "cart", ["AMIGA", "Commodore Amiga"]),
    ("c64", "COMMODORE 64", "C64", "1982", "755A44", "MOS 6510 @ 1.02 MHz", "VIC-II 320x200 • 16 Colors", "SID 6581/8580 3-Voice Synth", "cart", ["C64", "Commodore C64"]),
    ("msx", "MSX / MSX2", "MSX2", "1985", "3A62A8", "Zilog Z80A @ 3.58 MHz", "V9938 • 256x212 • 512c", "AY-3-8910 PSG + YM2413 FM", "cart", ["MSX", "MSX2", "MSX Computer", "MSX2 Computer"]),
    ("spectrum", "ZX SPECTRUM", "48K / 128K", "1982", "B83B48", "Zilog Z80A @ 3.50 MHz", "256x192 • 15-Color Attr", "1-bit Beeper + AY-3-8912", "cart", ["SPECTRUM", "ZX Spectrum"]),
    ("cpc", "AMSTRAD CPC", "CPC 464", "1984", "3D8252", "Zilog Z80A @ 4.00 MHz", "6845 CRTC • 27-Color RGB", "AY-3-8912 3-ch Stereo PSG", "cart", ["CPC", "Amstrad CPC"]),
    ("x68000", "SHARP X68000", "CZ-600C", "1987", "59688A", "Motorola 68000 @ 10 MHz", "512x512 • 65536 Colors", "YM2151 8-ch FM + OKI ADPCM", "cart", ["X68000", "X68K", "Sharp X68000"]),
    ("doom", "ID SOFTWARE DOOM", "ID TECH 1", "1993", "B53028", "Binary Space Partition 3D", "320x200 256-Color VGA", "OPL2 FM / General MIDI", "cart", ["DOOM"]),
    ("dos", "MS-DOS PC", "x86 / VGA", "1980s", "59687A", "Intel 386 / 486 / Pentium", "320x200 Mode 13h VGA", "Sound Blaster 16 + AdLib", "cart", ["DOS"]),
    ("scummvm", "SCUMMVM ADVENTURES", "SCUMM", "1990s", "6E50A6", "Point-and-Click Virtual VM", "320x200 / 640x480 Classic", "MT-32 / AdLib / Digital SFX", "cart", ["SCUMMVM", "ScummVM"]),
    ("pico8", "PICO-8 FANTASY", "LEXALOFFLE", "2015", "B8426A", "Lua Fantasy Console VM", "128x128 • Iconic 16 Colors", "4-ch Chiptune Tracker", "cart", ["PICO8", "PICO-8"]),
    ("tic80", "TIC-80 FANTASY", "TIC-80", "2017", "3B7A9E", "Multi-Lang Fantasy VM", "240x136 • 16-Color Palette", "4-ch Waveform Chiptune", "cart", ["TIC80", "TIC-80 Tiny Computer"]),
    ("j2me", "JAVA J2ME MOBILE", "MIDP 2.0", "2000s", "466EA8", "ARM9 / CLDC 1.1 Java VM", "176x220 / 240x320 TFT LCD", "Polyphonic MIDI + AMR Audio", "cart", ["J2ME", "JAVA", "Java J2ME-Platform"]),
    ("openbor", "OPENBOR ENGINE", "BEATS OF RAGE", "2004", "B83B48", "2D Side-Scroller C Engine", "320x240 / 480x272 Sprites", "Ogg Vorbis + Stereo SFX", "cart", ["OPENBOR", "OpenBOR"]),
    ("easyrpg", "EASYRPG PLAYER", "RPG MAKER", "2000s", "3B825A", "Open RPG2000/2003 Engine", "320x240 • 16-bit Tilemaps", "MIDI / Ogg / Stereo BGM", "cart", ["EASYRPG", "EasyRPG"]),
    ("jaguar", "ATARI JAGUAR", "JAG-64", "1993", "B83B48", "Tom & Jerry 64-bit + 68K", "64-bit Object Processor", "16-bit Stereo CD-Quality", "cart", ["JAGUAR", "Atari Jaguar"]),
    ("cdi", "PHILIPS CD-I", "CD-I 450", "1994", "4A6AA8", "Philips SCC68070 @ 15.5 MHz", "384x280 • Full-Motion CD", "8-ch ADPCM + CD-DA Stereo", "jewel", ["CDI", "Philips CD-i"]),
    ("channelf", "FAIRCHILD CHANNEL F", "VES", "1976", "B57330", "Fairchild F8 @ 1.79 MHz", "128x64 • 8-Color Framebuf", "1-bit Square Wave Speaker", "cart", ["CHANNELF", "Fairchild ChannelF"]),
    ("odyssey2", "MAGNAVOX ODYSSEY 2", "G7000", "1978", "5B7094", "Intel 8048 @ 1.79 MHz", "Intel 8244 • 160x200 16c", "1-ch Pulse + Shift Noise", "cart", ["ODYSSEY2", "Magnavox Odyssey - Videopac"]),
    ("scv", "SUPER CASSETTE VISION", "EPOCH SCV", "1984", "C45428", "NEC uPD7801G @ 4.0 MHz", "EPOCH TV-1 • 309x246 16c", "1-ch Square + Noise + PCM", "cart", ["SCV", "Epoch Super Cassette Vision"]),
    ("supervision", "WATARA SUPERVISION", "SV-100", "1992", "5A7288", "WDC 65SC02 @ 4.0 MHz", "160x160 4-Shade Tilt LCD", "2-ch Pulse + Noise + DMA", "cart", ["SUPERVISION", "Watara Supervision"]),
    ("megaduck", "MEGA DUCK", "COUGAR BOY", "1993", "2E8A8C", "Sharp LR35902 @ 4.19 MHz", "160x144 4-Shade Mono LCD", "4-ch Stereo PSG Audio", "cart", ["MEGADUCK", "Mega Duck / Cougar Boy"]),
    ("tiger", "TIGER HANDHELD", "LCD-90", "1990", "C23A3A", "Sharp SM510 4-bit MCU", "Segmented Reflective LCD", "Piezo Beeper Mono Tone", "cart", ["TIGER", "Tiger Electronics Handheld"]),
    ("gc", "NINTENDO GAMECUBE", "DOL-001", "2001", "5A48B8", "IBM Gekko PowerPC 486 MHz", "ATI Flipper • 640x480 60Hz", "64-ch ADPCM Stereo DSP", "jewel", ["GC", "Nintendo Gamecube"]),
    ("wii", "NINTENDO WII", "RVL-001", "2006", "3B8CB8", "IBM Broadway PPC 729 MHz", "ATI Hollywood • 480p 16:9", "64-ch ADPCM + Pro Logic II", "jewel", ["WII", "Nintendo Wii"]),
    ("macintosh", "APPLE MACINTOSH", "M0001", "1984", "6E6A82", "Motorola 68000 @ 7.83 MHz", "512x342 Crisp 1-bit CRT", "8-bit 22 kHz Mono PCM", "cart", ["MACINTOSH", "MINIVMAC", "Apple Macintosh"]),
    ("plus4", "COMMODORE PLUS/4", "C264", "1984", "685A52", "MOS 7501 @ 1.76 MHz", "TED 320x200 • 121 Colors", "2-ch Square + White Noise", "cart", ["PLUS4", "Commodore Plus/4"]),
    ("bk", "ELEKTRONIKA BK", "BK-0010", "1985", "3C78A8", "K1801VM1 PDP-11 @ 3.0 MHz", "512x256 Mono / 256x256 4c", "1-bit DAC + AY-3-8910 Mod", "cart", ["BK", "Elektronika BK"]),
    ("enterprise", "ENTERPRISE 128", "EP-128", "1985", "428258", "Zilog Z80A @ 4.0 MHz", "NICK Custom • 256 Colors", "DAVE 3-ch Stereo + Noise", "cart", ["ENTERPRISE", "EP128", "Enterprise 128"]),
    ("x1", "SHARP X1", "CZ-800C", "1982", "BD3A3A", "Sharp Z80A @ 4.0 MHz", "640x200 • 8-Color RGB CRT", "AY-3-8910 PSG + Optional FM", "cart", ["X1", "Sharp X1"]),
    ("thomson", "THOMSON MO/TO", "MO5 / TO7", "1984", "3A66A8", "Motorola 6809E @ 1.0 MHz", "320x200 • 16-Color RGB", "6-bit DAC Mono Audio", "cart", ["THOMSON", "THEODORE", "Thomson MO/TO"]),
    ("palm", "PALM OS", "PALM III", "1998", "3B7A72", "Motorola DragonBall 16 MHz", "160x160 Backlit Touch LCD", "Piezo Synth + PCM Audio", "cart", ["PALM", "PALMOS", "Palm OS"]),
    ("2048", "2048 PUZZLE", "SLIDING 4X4", "2014", "C48A32", "Native Libretro C Core", "Clean Grid Tile Graphics", "Minimalist Puzzle SFX", "cart", ["2048"]),
    ("cannonball", "CANNONBALL OUTRUN", "SEGA X-BOARD", "1986", "C43434", "Enhanced OutRun C++ Engine", "60fps Widescreen Super-Scaler", "YM2151 FM + Sega PCM", "cart", ["CANNONBALL", "OUTRUN", "Cannonball"]),
    ("gamemusic", "GAME MUSIC PLAYER", "GME CHIPTUNE", "1980s", "3B74B8", "Multi-Chip Sound Emulation", "SPC / NSF / VGM / SID / GBS", "Cycle-Accurate FM & PSG", "cart", ["GAMEMUSIC", "CHIPTUNE", "GME", "Game Music"]),
    ("iptv", "INTERNET TV / RADIO", "LIVE STREAM", "muOS", "5B688A", "Network Media Streamer", "HLS / HTTP Video & Audio", "Stereo Stream Playback", "cart", ["IPTV", "Internet TV/Radio"]),
    ("lowresnx", "LOWRES NX", "FANTASY 16", "2018", "3284B5", "BASIC Fantasy Console VM", "160x128 • 4 Layers • Sprites", "4-ch Retro Synth Audio", "cart", ["LOWRESNX", "LowRes NX"]),
    ("microw8", "MICROW8 FANTASY", "UW8 WASM", "2021", "3C9458", "Compact WebAssembly VM", "320x240 • 256-Color Palette", "Procedural Stereo Synth", "cart", ["MICROW8", "UW8", "MicroW8"]),
    ("openlara", "OPENLARA ENGINE", "TOMB RAIDER", "1996", "2E8278", "Open-Source 3D C++ Engine", "60fps Hardware 3D Lighting", "CD-DA Soundtrack + 3D SFX", "jewel", ["OPENLARA", "TOMBRAIDER", "OpenLara"]),
    ("puzzlescript", "PUZZLESCRIPT", "SOKOBAN VM", "2013", "C46A42", "Rule-Based Puzzle Engine", "5x5 Crisp Pixel Tile Sprites", "Bfxr Procedural Retro SFX", "cart", ["PUZZLESCRIPT", "PuzzleScript"]),
    ("supermariowar", "SUPER MARIO WAR", "4P ARENA", "2004", "C24242", "Native SDL Multiplayer C++", "640x480 60fps 16-bit Arena", "Chiptune BGM + Retro SFX", "cart", ["SUPERMARIOWAR", "SUPERBROSWAR", "Super Mario War"]),
    ("wasm4", "WASM-4 FANTASY", "WASM-4 VM", "2021", "6854B8", "WebAssembly 64KB Console", "160x160 • 4-Color Palette", "4-ch Pulse / Triangle / Noise", "cart", ["WASM4", "WASM-4"]),
    ("zeldaclassic", "ZELDA CLASSIC", "QUEST ENGINE", "1999", "B88A24", "Custom 8/16-bit Quest VM", "256x224 Classic Top-Down", "NSF / MIDI / Ogg Stereo", "cart", ["ZELDACLASSIC", "ZELDAC", "Zelda Classic"]),
    ("ports", "PORTMASTER PORTS", "NATIVE ARM64", "LINUX", "24756A", "Native ARM64 Linux / GL4ES", "Hardware SDL2 / OpenGLES", "Native Stereo PCM Audio", "cart", ["PORTS", "PortMaster", "External - Ports"]),
]

GENERIC_FALLBACK = (
    "generic",
    "RETRO ARCHIVE",
    "CUSTOM SYSTEM",
    "muOS",
    "6852A8",
    "Multi-Core Emulation",
    "Native Aspect Scaling",
    "Stereo Digital Audio",
    "cart",
    [],
)

CARD_THEMES = {
    "dark": {
        "chassis": (24, 20, 40, 250),
        "border": (10, 8, 20, 255),
        "hi": (110, 99, 166, 175),
        "shadow": (0, 0, 0, 128),
        "hdr_bg": (45, 38, 76, 255),          # Unified Monolithic Plum (#2D264C)
        "hdr_fg": (246, 241, 230, 255),       # Crisp Warm Cream (#F6F1E6)
        "accent": (226, 121, 150, 255),       # Primary Rose (#E27996)
        "stage_bd": (110, 99, 166, 235),      # Calm Architectural Rim (#6E63A6)
        "stage_bg": (18, 14, 32),
        "stage_dot": (255, 255, 255, 11),
        "shot_veil": (14, 11, 24, 170),
        "glow_max": 16,
        "ground_sh": (0, 0, 0, 130),
        "ink": (246, 241, 230, 255),
        "muted": (172, 163, 206, 255),
        "gold": (226, 121, 150, 255),         # Unified Primary Rose eyebrow (zero 4-color rainbow!)
        "accent2": (172, 163, 206, 255),      # Unified Muted telemetry
        "mute_sat": 1.0,
    },
    "light": {
        "chassis": (255, 255, 255, 252),
        "border": (140, 125, 104, 255),       # Warm stone-taupe (#8C7D68)
        "hi": (255, 253, 249, 230),
        "shadow": (92, 76, 56, 36),           # Gentle warm sepia shadow
        "hdr_bg": (234, 226, 211, 255),       # Unified Monolithic Linen (#EAE2D3, matches focused list row!)
        "hdr_fg": (36, 29, 46, 255),          # Crisp Espresso Ink (#241D2E)
        "accent": (143, 59, 51, 255),         # Primary Editorial Terracotta (#8F3B33)
        "stage_bd": (140, 125, 104, 255),     # Calm Warm Stone Rim (#8C7D68)
        "stage_bg": (242, 236, 224),
        "stage_dot": (92, 76, 56, 12),
        "shot_veil": (248, 244, 236, 175),
        "glow_max": 10,
        "ground_sh": (92, 76, 56, 42),
        "ink": (36, 29, 46, 255),
        "muted": (108, 96, 118, 255),
        "gold": (143, 59, 51, 255),           # Unified Primary Terracotta eyebrow
        "accent2": (108, 96, 118, 255),       # Unified Muted telemetry
        "mute_sat": 0.78,
    },
}


def h2rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _srgb_lum(rgb: tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        x = c / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def header_fill_for_white(acc_hex: str, sat_mult: float = 1.0, min_cr: float = 5.05) -> tuple[int, int, int, int]:
    r, g, b = h2rgb(acc_hex)
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    s = min(1.0, s * sat_mult)

    def _hls_rgb(lv: float) -> tuple[int, int, int]:
        rr, gg, bb = colorsys.hls_to_rgb(h, lv, s)
        return (int(round(rr * 255)), int(round(gg * 255)), int(round(bb * 255)))

    def cr_of(lv: float) -> float:
        return 1.05 / (_srgb_lum(_hls_rgb(lv)) + 0.05)

    if cr_of(l) >= min_cr:
        rr, gg, bb = _hls_rgb(l)
        return (rr, gg, bb, 255)
    lo, hi = 0.05, l
    for _ in range(18):
        mid = (lo + hi) / 2.0
        if cr_of(mid) >= min_cr:
            lo = mid
        else:
            hi = mid
    rr, gg, bb = _hls_rgb(lo)
    return (rr, gg, bb, 255)


def load_font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size=max(8, int(round(size))))


def save_with_nrv_tag(
    img: Image.Image,
    out_path: Path,
    stage_rect: tuple[int, int, int, int],
    colors: int = 256,
) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    meta = PngImagePlugin.PngInfo()
    x0, y0, x1, y1 = stage_rect
    meta.add_text("NRV_Card", f"v3;stage={x0},{y0},{x1 - x0},{y1 - y0}")
    # LIBIMAGEQUANT preserves exact warm ivory (#FAF4E8) & chassis (#FFFDF7) without FASTOCTREE octree tint drift,
    # while keeping all 330 multi-res cards lean!
    try:
        q = img.convert("RGBA").quantize(colors=colors, method=Image.Quantize.LIBIMAGEQUANT, dither=Image.Dither.FLOYDSTEINBERG)
    except Exception:
        q = img.convert("RGBA").quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    q.save(out_path, optimize=True, pnginfo=meta)


def draw_card_shell(canvas: Image.Image, cm: dict, th: dict) -> None:
    x0, y0, x1, y1 = cm["card"]
    r = cm["radius"]
    sh_off = int(cm.get("shadow_off", 2))
    # Draw the card's own 1x contact shadow inside the (card_w, card_h) canvas
    # (the dual-vitrine wallpaper no longer draws a rigid right-hand card border/shadow).
    body = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(body, "RGBA")
    if sh_off > 0:
        bd.rounded_rectangle(
            [x0 + sh_off, y0 + sh_off, x1 + sh_off, y1 + sh_off],
            radius=r,
            fill=th["shadow"],
        )
    bd.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=th["chassis"], outline=th["border"], width=2)
    bd.rounded_rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 2], radius=max(4, r - 2), outline=th["hi"], width=1)
    canvas.alpha_composite(body)


def render_folder_card(
    plat: tuple,
    spec: ResolutionSpec,
    mode: str = "dark",
    custom_art_path: Path | None = None,
    custom_telemetry: tuple[str, str, str, str] | None = None,
) -> Image.Image:
    aid, official, code, year, acc_hex, cpu, vid, snd, _style, _aliases = plat
    if custom_telemetry:
        code, cpu, vid, snd = custom_telemetry
    th = CARD_THEMES[mode]
    cm = spec.card_metrics()
    sc = spec.scale_min

    # Disciplined monolithic header & architectural stage border — only the console art pops with color!
    hdr_col = th["hdr_bg"]
    acc_rgb = th["accent"][:3]
    outline_col = th["stage_bd"]

    canvas = Image.new("RGBA", (cm["card_w"], cm["card_h"]), (0, 0, 0, 0))
    draw_card_shell(canvas, cm, th)
    d = ImageDraw.Draw(canvas, "RGBA")

    f_hdr = load_font(FONT_MONO_BOLD, cm["font_hdr"])
    f_sub = load_font(FONT_MONO_BOLD, cm["font_sub"])
    f_mono = load_font(FONT_MONO_BOLD, cm["font_mono"])

    hb = cm["folder_hdr_bar"]
    stripe_w = max(4, round(4 * sc))
    d.rounded_rectangle(hb, radius=cm["folder_hdr_r"], fill=hdr_col)
    d.rounded_rectangle([hb[0], hb[1], hb[0] + stripe_w, hb[3]], radius=3, fill=th["accent"])
    title_txt = official
    max_tw = (hb[2] - hb[0]) - round(24 * sc)
    while d.textbbox((0, 0), title_txt, font=f_hdr)[2] > max_tw and len(title_txt) > 10:
        title_txt = title_txt[:-1]
    d.text((hb[0] + stripe_w + round(9 * sc), (hb[1] + hb[3]) // 2), title_txt, font=f_hdr, fill=th["hdr_fg"], anchor="lm")

    sx0, sy0, sx1, sy1 = cm["folder_stage"]
    sw, sh = sx1 - sx0, sy1 - sy0
    stage_rgb = Image.new("RGB", (sw, sh), th["stage_bg"])
    sd = ImageDraw.Draw(stage_rgb, "RGBA")
    step = max(10, round(10 * sc))
    for dy in range(step // 2, sh, step):
        off = ((dy // step) % 2) * (step // 2)
        for dx in range(step // 2 + off, sw, step):
            sd.rectangle([dx, dy, dx + 1, dy + 1], fill=th["stage_dot"])
    cx, cy = sw // 2, sh // 2
    ar, ag, ab = acc_rgb
    hr = int(min(sw, sh) * 0.48)
    for rad in range(hr, 12, -max(10, hr // 8)):
        al = int((1.0 - rad / (hr + 6)) * th["glow_max"])
        sd.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(ar, ag, ab, al))

    stage = stage_rgb.convert("RGBA")
    art_p = custom_art_path if custom_art_path else (CONSOLES_DIR / f"console_{aid}.png")
    if art_p.is_file():
        con = Image.open(art_p).convert("RGBA")
        bb = con.getbbox()
        if bb:
            con = con.crop(bb)
        fsc = min((sw * 0.85) / con.width, (sh * 0.84) / con.height)
        nw, nh = max(1, round(con.width * fsc)), max(1, round(con.height * fsc))
        con_r = con.resize((nw, nh), Image.Resampling.LANCZOS)
        py = cy - nh // 2 - round(3 * sc)
        # Soft ground shadow
        sh_im = Image.new("RGBA", stage.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh_im, "RGBA").ellipse(
            [cx - int(nw * 0.38), min(sh - 12, py + nh - 2) - 6, cx + int(nw * 0.38), min(sh - 12, py + nh - 2) + 6],
            fill=th["ground_sh"],
        )
        stage.alpha_composite(sh_im.filter(ImageFilter.GaussianBlur(5.0 * sc)))
        stage.alpha_composite(con_r, (cx - nw // 2, py))

    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=cm["stage_r"], fill=255)
    stage.putalpha(mask)
    canvas.alpha_composite(stage, (sx0, sy0))
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rounded_rectangle([sx0, sy0, sx1, sy1], radius=cm["stage_r"], outline=outline_col, width=2)

    tx = cm["text_x"]
    d.text((tx, sy1 + round(11 * spec.scale_y)), f"{code}  •  {year}", font=f_sub, fill=th["gold"])
    d.text((tx, sy1 + round(32 * spec.scale_y)), f"CPU: {cpu[:32]}", font=f_mono, fill=th["ink"])
    d.text((tx, sy1 + round(51 * spec.scale_y)), f"VID: {vid[:32]}", font=f_mono, fill=th["muted"])
    d.text((tx, sy1 + round(70 * spec.scale_y)), f"SND: {snd[:32]}", font=f_mono, fill=th["accent2"])
    return canvas


STANDALONE_FOLDER_ALIASES: dict[str, str] = {
    # All 82 platform aids, self-mapped (identity keys).
    "fc": "fc",
    "fds": "fds",
    "sfc": "sfc",
    "gb": "gb",
    "gbc": "gbc",
    "gba": "gba",
    "n64": "n64",
    "nds": "nds",
    "vb": "vb",
    "gw": "gw",
    "pokemini": "pokemini",
    "sg1000": "sg1000",
    "md": "md",
    "sms": "sms",
    "gg": "gg",
    "mdcd": "mdcd",
    "sega32x": "sega32x",
    "saturn": "saturn",
    "dc": "dc",
    "naomi": "naomi",
    "atomiswave": "atomiswave",
    "ps": "ps",
    "psp": "psp",
    "3do": "3do",
    "arcade": "arcade",
    "fbneo": "fbneo",
    "neogeo": "neogeo",
    "neocd": "neocd",
    "ngp": "ngp",
    "pce": "pce",
    "pcecd": "pcecd",
    "wsc": "wsc",
    "atari2600": "atari2600",
    "a5200": "a5200",
    "a7800": "a7800",
    "lynx": "lynx",
    "intv": "intv",
    "coleco": "coleco",
    "vectrex": "vectrex",
    "amiga": "amiga",
    "c64": "c64",
    "msx": "msx",
    "spectrum": "spectrum",
    "cpc": "cpc",
    "x68000": "x68000",
    "doom": "doom",
    "dos": "dos",
    "scummvm": "scummvm",
    "pico8": "pico8",
    "tic80": "tic80",
    "j2me": "j2me",
    "openbor": "openbor",
    "easyrpg": "easyrpg",
    "jaguar": "jaguar",
    "cdi": "cdi",
    "channelf": "channelf",
    "odyssey2": "odyssey2",
    "scv": "scv",
    "supervision": "supervision",
    "megaduck": "megaduck",
    "tiger": "tiger",
    "gc": "gc",
    "wii": "wii",
    "macintosh": "macintosh",
    "plus4": "plus4",
    "bk": "bk",
    "enterprise": "enterprise",
    "x1": "x1",
    "thomson": "thomson",
    "palm": "palm",
    "2048": "2048",
    "cannonball": "cannonball",
    "gamemusic": "gamemusic",
    "iptv": "iptv",
    "lowresnx": "lowresnx",
    "microw8": "microw8",
    "openlara": "openlara",
    "puzzlescript": "puzzlescript",
    "supermariowar": "supermariowar",
    "wasm4": "wasm4",
    "zeldaclassic": "zeldaclassic",
    "ports": "ports",
    # 37 common short muOS ROM folder aliases (no spaces, no slashes, no multi-word names).
    "nes": "fc",
    "snes": "sfc",
    "ds": "nds",
    "poke": "pokemini",
    "genesis": "md",
    "ms": "sms",
    "segacd": "mdcd",
    "32x": "sega32x",
    "dreamcast": "dc",
    "psx": "ps",
    "ps1": "ps",
    "mame": "arcade",
    "fba": "fbneo",
    "ngpc": "ngp",
    "tg16": "pce",
    "turbografx": "pce",
    "tgcd": "pcecd",
    "ws": "wsc",
    "a2600": "atari2600",
    "atari": "atari2600",
    "a800": "a5200",
    "msx2": "msx",
    "x68k": "x68000",
    "pico-8": "pico8",
    "java": "j2me",
    "minivmac": "macintosh",
    "ep128": "enterprise",
    "theodore": "thomson",
    "palmos": "palm",
    "outrun": "cannonball",
    "chiptune": "gamemusic",
    "gme": "gamemusic",
    "uw8": "microw8",
    "tombraider": "openlara",
    "superbroswar": "supermariowar",
    "zeldac": "zeldaclassic",
    "portmaster": "ports",
}


def build_standalone_folder_pack(
    out_root: Path,
    resolutions: tuple[str, ...] = ALL_RESOLUTIONS,
    modes: tuple[str, ...] = ("dark", "light"),
) -> None:
    """Write lean 128-color universal short ROM folder aliases for standalone `.muxthm`.

    Every one of the 82 `PLATFORMS` aids is self-mapped, plus 37 short muOS ROM folder
    aliases (`nes` -> `fc`, `psx` -> `ps`, `portmaster` -> `ports`, ...), so 119 lowercase
    alias PNGs are rendered per resolution/mode from one cached card per `aid`.

    Intentionally omits `default.png`: in muOS 2606.0 `catalogue.c` checks extensions on the
    outer loop (`png` before `jpg`), so a theme `default.png` would shadow user `.jpg` Folder
    packs. Unrecognized folders fall back cleanly to `<theme>/<res>/image/none_box.png`.
    """
    plat_by_aid = {p[0]: p for p in PLATFORMS}
    for mode in modes:
        for rname in resolutions:
            spec = SPECS[rname]
            cm = spec.card_metrics()
            st = tuple(cm["folder_stage"])
            bdir = out_root / mode / rname
            bdir.mkdir(parents=True, exist_ok=True)
            # Cache quantized PNG bytes per aid so duplicate aliases (nes/fc, snes/sfc, md/genesis) stay identical & fast
            rendered_cache: dict[str, bytes] = {}
            for alias, aid in STANDALONE_FOLDER_ALIASES.items():
                dst = bdir / f"{alias}.png"
                if aid not in rendered_cache:
                    card = render_folder_card(plat_by_aid[aid], spec, mode=mode)
                    save_with_nrv_tag(card, dst, st, colors=128)
                    rendered_cache[aid] = dst.read_bytes()
                else:
                    dst.write_bytes(rendered_cache[aid])
    print(
        f"Composed standalone Folder pack ({len(STANDALONE_FOLDER_ALIASES)} aliases, no default.png) "
        f"x {len(resolutions)} res x {len(modes)} modes -> {out_root}"
    )


def build_folder_pack(out_root: Path, resolutions: tuple[str, ...] = ALL_RESOLUTIONS, modes: tuple[str, ...] = ("dark", "light")) -> None:
    """Build complete multi-resolution Folder card pack keyed by `aid` (mapped to user folders on-device by Smart Folder Matcher!)."""
    for rname in resolutions:
        spec = SPECS[rname]
        cm = spec.card_metrics()
        st = tuple(cm["folder_stage"])
        for mode in modes:
            bdir = out_root / rname / mode
            bdir.mkdir(parents=True, exist_ok=True)
            for plat in PLATFORMS:
                aid = plat[0]
                card = render_folder_card(plat, spec, mode=mode)
                save_with_nrv_tag(card, bdir / f"{aid}.png", st)
            emblem = REPO_ROOT / "assets/devices/neoretro_emblem.png"
            fb_card = render_folder_card(GENERIC_FALLBACK, spec, mode=mode, custom_art_path=emblem if emblem.is_file() else None)
            save_with_nrv_tag(fb_card, bdir / "generic.png", st)
    print(f"Composed {len(PLATFORMS)} timeless platform cards + generic fallback x {len(resolutions)} res x {len(modes)} modes -> {out_root}")


def main() -> None:
    ap = argparse.ArgumentParser(description="NeoRetro Multi-Resolution Folder Catalogue Composer")
    ap.add_argument("--out-dir", type=Path, default=REPO_ROOT / "build/folder-cards")
    ap.add_argument("--res", default="all")
    ap.add_argument("--mode", choices=["both", "dark", "light"], default="both")
    args = ap.parse_args()
    res_list = ALL_RESOLUTIONS if args.res == "all" else tuple(r.strip() for r in args.res.split(",") if r.strip())
    mode_list = ("dark", "light") if args.mode == "both" else (args.mode,)
    build_folder_pack(args.out_dir, res_list, mode_list)


if __name__ == "__main__":
    main()
