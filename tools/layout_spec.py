#!/usr/bin/env python3
"""Parametric multi-resolution architectural layout engine for NeoRetro (muOS 2606.0 Andromeda+).

Single source of truth imported by:
  - tools/build-theme.py
  - tools/compose-catalogue.py
  - tools/build-collection-templates.py
  - tools/build-companion.py (serialized to metrics_<res>.json for on-device daemons)

Supported v1.0 resolutions:
  - 640x480  (4:3)       Anbernic RG40XX H/V, RG35XX+/H/SP/2024/Pro, RG28XX
  - 720x480  (3:2)       Anbernic RG SP, RG34XX SP, RG34XX
  - 720x720  (1:1)       Anbernic RG CubeXX
  - 1024x768 (4:3 HiDPI) TrimUI Brick
  - 1280x720 (16:9)      TrimUI Smart Pro, Mini-HDMI
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


BOXART_TARGET_SCALE = 47
BOXART_COMPANION_PADDING = 12
BOXART_STOCK_PADDING = 15


@dataclass(frozen=True)
class ResolutionSpec:
    name: str
    w: int
    h: int
    aspect_label: str
    hdr_h: int
    ftr_h: int
    margin: int
    gutter: int
    # Exact main-menu 4x2 grid parameters (must satisfy 2*margin + 4*cell_w + 3*gutter == w)
    banner_h: int
    cell_w: int
    cell_h: int
    grid_icon_px: int
    grid_radius: int
    # Exact dual-panel (Explore / Collection / History) & full-width (Config / Apps / Info)
    list_item_count: int
    full_item_count: int
    # Typography sizes (px)
    font_list: int
    font_header: int
    font_footer: int
    font_panel: int
    font_grid: int
    # Card corner radius & shadow offset
    card_radius: int
    shadow_off: int
    # Header/footer alignment padding
    date_pad_left: int
    status_pad_right: int
    nav_spacing: int
    # Device preview scale
    preview_w: int
    preview_h: int

    # ---- Derived exact integer geometry ----
    @property
    def y_hdr_div(self) -> int:
        return self.hdr_h

    @property
    def y_ftr_div(self) -> int:
        return self.h - self.ftr_h - 1

    @property
    def stage_x0(self) -> int:
        return self.margin

    @property
    def stage_x1(self) -> int:
        return self.w - 1 - self.margin

    @property
    def stage_w(self) -> int:
        return self.stage_x1 - self.stage_x0 + 1

    @property
    def stage_y0(self) -> int:
        return self.y_hdr_div + 1 + self.margin

    @property
    def stage_y1(self) -> int:
        return self.y_ftr_div - 1 - self.margin

    @property
    def stage_h(self) -> int:
        return self.stage_y1 - self.stage_y0 + 1

    @property
    def col_pitch(self) -> int:
        return self.cell_w + self.gutter

    @property
    def row_pitch(self) -> int:
        return self.cell_h + self.gutter

    @property
    def grid_loc_x(self) -> int:
        # LVGL centers CELL_WIDTH inside COLUMN_WIDTH -> left cell edge = loc_x + gutter // 2
        return self.margin - (self.gutter // 2)

    @property
    def grid_loc_y(self) -> int:
        # Row 0 top = stage_y0 + banner_h + gutter -> loc_y = row0_top - gutter // 2
        return self.stage_y0 + self.banner_h + self.gutter - (self.gutter // 2)

    def grid_cell_rect(self, col: int, row: int) -> tuple[int, int, int, int]:
        """Exact (x0, y0, x1, y1) inclusive bounding box of muxlaunch grid cell (col, row)."""
        x0 = self.margin + col * self.col_pitch
        y0 = self.stage_y0 + self.banner_h + self.gutter + row * self.row_pitch
        return (x0, y0, x0 + self.cell_w - 1, y0 + self.cell_h - 1)

    @property
    def dual_col_w(self) -> int:
        return (self.stage_w - self.gutter) // 2

    @property
    def left_box(self) -> tuple[int, int, int, int]:
        """(x0, y0, x1, y1) inclusive of left list container."""
        x0 = self.stage_x0
        x1 = x0 + self.dual_col_w - 1
        return (x0, self.stage_y0, x1, self.stage_y1)

    @property
    def right_box(self) -> tuple[int, int, int, int]:
        """(x0, y0, x1, y1) inclusive of right vitrine card container."""
        lx0, _ly0, lx1, _ly1 = self.left_box
        x0 = lx1 + 1 + self.gutter
        x1 = self.stage_x1
        return (x0, self.stage_y0, x1, self.stage_y1)

    @property
    def list_pad_inner(self) -> int:
        return max(6, round(8 * self.w / 640))

    @property
    def content_pad_left(self) -> int:
        return self.stage_x0 + self.list_pad_inner

    @property
    def content_pad_top(self) -> int:
        # LVGL CONTENT_PADDING_TOP is relative to header bottom (hdr_h)
        return self.margin + max(5, round(6 * self.h / 480))

    @property
    def dual_content_w(self) -> int:
        return self.dual_col_w - 2 * self.list_pad_inner

    @property
    def full_content_w(self) -> int:
        return self.stage_w - 2 * self.list_pad_inner

    @property
    def content_h(self) -> int:
        vpad = max(5, round(6 * self.h / 480))
        return self.stage_h - 2 * vpad

    @property
    def charger_y_pos(self) -> int:
        return round(self.h * 0.344)

    @property
    def verbose_y_pos(self) -> int:
        return round(self.h * 0.425)

    @property
    def scale_x(self) -> float:
        return self.w / 640.0

    @property
    def scale_y(self) -> float:
        return self.h / 480.0

    @property
    def scale_min(self) -> float:
        return min(self.scale_x, self.scale_y)

    # ---- Compact [bar] (Volume/Brightness overlay in Frontend menus) ----
    @property
    def bar_w(self) -> int:
        return round(320 * self.scale_min / 2) * 2

    @property
    def bar_h(self) -> int:
        return max(38, round(40 * self.scale_min / 2) * 2)

    @property
    def bar_prog_w(self) -> int:
        return round(self.bar_w * 0.74 / 2) * 2

    @property
    def bar_prog_h(self) -> int:
        return max(10, round(12 * self.scale_min / 2) * 2)

    @property
    def bar_y_pos(self) -> int:
        return self.hdr_h + max(8, round(10 * self.scale_min))

    # ---- Direction A v3 Horizontal Explore Carousel ([grid] ROW_COUNT=1, COLUMN_COUNT=3) ----
    def carousel_metrics(self) -> dict[str, Any]:
        label_zone_h = max(62, round(74 * self.scale_y))
        top_pad = max(6, round(8 * self.scale_y))
        max_col_w = ((self.w - max(10, round(10 * self.scale_x))) // 3 // 2) * 2
        avail_h = self.stage_h - label_zone_h - top_pad
        raw_cell_h = min(round(286 * self.scale_y / 2) * 2, (avail_h // 2) * 2)
        cell_h = min(raw_cell_h, (round(max_col_w * 1.48) // 2) * 2)
        row_h = cell_h + 2
        cap_col_w = (round(cell_h * 0.96) // 2) * 2
        col_w = min(max_col_w, cap_col_w) if self.w / self.h > 1.55 else max_col_w
        cell_w = col_w - max(2, round(2 * self.scale_min / 2) * 2)

        loc_x = (self.w - 3 * col_w) // 2
        loc_y = self.stage_y0 + top_pad + max(0, (avail_h - cell_h) // 2)

        # Pedestal card sits inside focused cell with safe shadow margin
        ped_margin = max(6, round(6 * self.scale_min))
        ped_w = cell_w - 2 * ped_margin
        ped_h = cell_h - 2 * ped_margin
        ped_r = max(14, round(18 * self.scale_min))

        # CURRENT_ITEM_LABEL centered cleanly below pedestal
        lbl_w = min(self.w - 2 * self.margin, round(560 * self.scale_x))
        lbl_h = max(36, round(42 * self.scale_y))
        # Offset from bottom of screen (LV_ALIGN_BOTTOM_MID = 5, negative Y moves UP above footer)
        lbl_y_center = loc_y + row_h + (self.y_ftr_div - (loc_y + row_h)) // 2
        lbl_bottom_offset = -(self.h - (lbl_y_center + lbl_h // 2))

        cm_card = self.card_metrics()
        st = cm_card["stage"]

        return {
            "res": self.name,
            "w": self.w,
            "h": self.h,
            "scale_min": round(self.scale_min, 4),
            "col_count": 3,
            "row_count": 1,
            "col_w": col_w,
            "row_h": row_h,
            "cell_w": cell_w,
            "cell_h": cell_h,
            "loc_x": loc_x,
            "loc_y": loc_y,
            "ped_margin": ped_margin,
            "ped_w": ped_w,
            "ped_h": ped_h,
            "ped_r": ped_r,
            "lbl_w": lbl_w,
            "lbl_h": lbl_h,
            "lbl_offset_y": lbl_bottom_offset,
            "accent_rule_y": loc_y + row_h + max(10, round(14 * self.scale_y)),
            "accent_rule_w": max(32, round(36 * self.scale_min)),
            "card_stage": [st[0], st[1], cm_card["stage_w"], cm_card["stage_h"]],
        }

    # ---- Right-Pane Self-Framed Card Canvas (`NRV_Card=v3`) ----
    @property
    def boxart_content_h(self) -> int:
        return self.h - self.hdr_h - self.ftr_h - 4

    @property
    def stock_boxart_pad(self) -> int:
        return (self.boxart_content_h * BOXART_STOCK_PADDING) // 400

    @property
    def card_w(self) -> int:
        return (self.w * BOXART_TARGET_SCALE) // 100

    @property
    def card_h(self) -> int:
        return self.boxart_content_h - 2 * self.stock_boxart_pad

    # ---- Right Vitrine Card Internal Geometry (Unified Variant B, local to card_w x card_h) ----
    def card_metrics(self) -> dict[str, Any]:
        cw = self.card_w
        ch = self.card_h
        sh_off = self.shadow_off
        x0, y0 = 0, 0
        x1 = cw - 1 - sh_off
        y1 = ch - 1 - sh_off
        pad = max(8, round(8 * self.scale_min))
        hdr_bar_h = max(24, round(26 * self.scale_y))
        folder_hdr_h = max(28, round(32 * self.scale_y))

        # Game & Collection Variant B share exact stage_y0..stage_y1 horizontal baseline!
        # Footer below stage holds clean 2-line telemetry + right counter pill (~19.5% of card height)
        footer_h = max(68, round(77 * self.scale_y))
        stage_x0 = x0 + pad
        stage_x1 = x1 - pad
        stage_y0 = y0 + pad + hdr_bar_h + max(5, round(6 * self.scale_y))
        stage_y1 = y1 - footer_h
        if stage_y1 - stage_y0 < 120:
            stage_y1 = y1 - 64

        # Folder card has slightly taller header + 4-line timeless hardware telemetry footer
        f_footer_h = max(106, round(118 * self.scale_y))
        f_stage_y0 = y0 + pad + folder_hdr_h + max(7, round(8 * self.scale_y))
        f_stage_y1 = y1 - f_footer_h

        return {
            "res": self.name,
            "w": self.w,
            "h": self.h,
            "scale_min": round(self.scale_min, 4),
            "screen_card": list(self.right_box),
            "card_canvas": [cw, ch],
            "card": [x0, y0, x1, y1],
            "card_w": cw,
            "card_h": ch,
            "radius": self.card_radius,
            "shadow_off": sh_off,
            "pad": pad,
            # Header strip (Game & Collection)
            "hdr_bar": [x0 + pad, y0 + pad, x1 - pad, y0 + pad + hdr_bar_h],
            "hdr_bar_r": max(5, round(5 * self.scale_min)),
            # Folder header strip
            "folder_hdr_bar": [x0 + pad, y0 + pad, x1 - pad, y0 + pad + folder_hdr_h],
            "folder_hdr_r": max(6, round(6 * self.scale_min)),
            # Unified Stage (Game & Collection Variant B)
            "stage": [stage_x0, stage_y0, stage_x1, stage_y1],
            "stage_w": stage_x1 - stage_x0,
            "stage_h": stage_y1 - stage_y0,
            "stage_r": max(7, round(7 * self.scale_min)),
            # Folder Stage
            "folder_stage": [stage_x0, f_stage_y0, stage_x1, f_stage_y1],
            "folder_stage_w": stage_x1 - stage_x0,
            "folder_stage_h": f_stage_y1 - f_stage_y0,
            # Variant B 2-line Collection / Game footer coordinates
            "line1_y": stage_y1 + max(10, round(12 * self.scale_y)),
            "line2_y": stage_y1 + max(34, round(38 * self.scale_y)),
            "text_x": x0 + pad + max(3, round(4 * self.scale_min)),
            "text_right_x": x1 - pad - max(3, round(4 * self.scale_min)),
            # Typography sizes inside cards
            "font_hdr": max(11, round(12 * self.scale_min)),
            "font_title": max(13, round(14 * self.scale_min)),
            "font_sub": max(10, round(11 * self.scale_min)),
            "font_mono": max(10, round(10 * self.scale_min)),
            "font_badge": max(9, round(10 * self.scale_min)),
        }

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d.update(
            {
                "stage_x0": self.stage_x0,
                "stage_x1": self.stage_x1,
                "stage_y0": self.stage_y0,
                "stage_y1": self.stage_y1,
                "left_box": list(self.left_box),
                "right_box": list(self.right_box),
                "card_metrics": self.card_metrics(),
                "carousel_metrics": self.carousel_metrics(),
            }
        )
        return d


SPECS: dict[str, ResolutionSpec] = {
    "640x480": ResolutionSpec(
        name="640x480",
        w=640,
        h=480,
        aspect_label="4:3",
        hdr_h=38,
        ftr_h=36,
        margin=12,
        gutter=8,
        banner_h=174,
        cell_w=148,
        cell_h=95,
        grid_icon_px=44,
        grid_radius=10,
        list_item_count=8,
        full_item_count=8,
        font_list=18,
        font_header=18,
        font_footer=15,
        font_panel=14,
        font_grid=16,
        card_radius=10,
        shadow_off=2,
        date_pad_left=12,
        status_pad_right=10,
        nav_spacing=5,
        preview_w=288,
        preview_h=216,
    ),
    "720x480": ResolutionSpec(
        name="720x480",
        w=720,
        h=480,
        aspect_label="3:2",
        hdr_h=38,
        ftr_h=36,
        margin=12,
        gutter=8,
        banner_h=174,
        cell_w=168,
        cell_h=95,
        grid_icon_px=44,
        grid_radius=10,
        list_item_count=8,
        full_item_count=8,
        font_list=18,
        font_header=18,
        font_footer=15,
        font_panel=14,
        font_grid=16,
        card_radius=10,
        shadow_off=2,
        date_pad_left=12,
        status_pad_right=10,
        nav_spacing=5,
        preview_w=324,
        preview_h=216,
    ),
    "720x720": ResolutionSpec(
        name="720x720",
        w=720,
        h=720,
        aspect_label="1:1",
        hdr_h=46,
        ftr_h=44,
        margin=12,
        gutter=8,
        banner_h=252,
        cell_w=168,
        cell_h=168,
        grid_icon_px=64,
        grid_radius=12,
        list_item_count=11,
        full_item_count=11,
        font_list=20,
        font_header=20,
        font_footer=16,
        font_panel=15,
        font_grid=18,
        card_radius=12,
        shadow_off=3,
        date_pad_left=12,
        status_pad_right=10,
        nav_spacing=5,
        preview_w=324,
        preview_h=324,
    ),
    "1024x768": ResolutionSpec(
        name="1024x768",
        w=1024,
        h=768,
        aspect_label="4:3",
        hdr_h=60,
        ftr_h=58,
        margin=14,
        gutter=12,
        banner_h=288,
        cell_w=240,
        cell_h=154,
        grid_icon_px=72,
        grid_radius=14,
        list_item_count=8,
        full_item_count=8,
        font_list=28,
        font_header=28,
        font_footer=24,
        font_panel=22,
        font_grid=25,
        card_radius=14,
        shadow_off=3,
        date_pad_left=14,
        status_pad_right=12,
        nav_spacing=8,
        preview_w=460,
        preview_h=346,
    ),
    "1280x720": ResolutionSpec(
        name="1280x720",
        w=1280,
        h=720,
        aspect_label="16:9",
        hdr_h=52,
        ftr_h=48,
        margin=14,
        gutter=12,
        banner_h=266,
        cell_w=304,
        cell_h=150,
        grid_icon_px=70,
        grid_radius=14,
        list_item_count=9,
        full_item_count=9,
        font_list=24,
        font_header=24,
        font_footer=19,
        font_panel=18,
        font_grid=21,
        card_radius=14,
        shadow_off=3,
        date_pad_left=14,
        status_pad_right=12,
        nav_spacing=7,
        preview_w=576,
        preview_h=324,
    ),
}

ALL_RESOLUTIONS: tuple[str, ...] = ("640x480", "720x480", "720x720", "1024x768", "1280x720")


def verify_all_specs() -> None:
    """Assert every resolution sums to the exact integer canvas width & height."""
    for name, s in SPECS.items():
        grid_w = 2 * s.margin + 4 * s.cell_w + 3 * s.gutter
        assert grid_w == s.w, f"{name}: grid width {grid_w} != {s.w}"
        grid_h = s.banner_h + s.gutter + 2 * s.cell_h + s.gutter
        assert grid_h == s.stage_h, f"{name}: grid height {grid_h} != stage_h {s.stage_h}"
        lx0, _, lx1, _ = s.left_box
        rx0, _, rx1, _ = s.right_box
        assert lx0 == s.margin and rx1 == s.w - 1 - s.margin, f"{name}: bad outer edges"
        assert rx0 - lx1 - 1 == s.gutter, f"{name}: center gutter mismatch"
        assert (lx1 - lx0) == (rx1 - rx0), f"{name}: asymmetric dual columns {(lx1-lx0)} vs {(rx1-rx0)}"
        assert s.card_w == (s.w * BOXART_TARGET_SCALE) // 100, f"{name}: bad card_w {s.card_w}"
        assert s.card_h <= s.boxart_content_h, f"{name}: card_h {s.card_h} > boxart_content_h {s.boxart_content_h}"
        stock_x0 = s.w - s.stock_boxart_pad - s.card_w
        assert stock_x0 > lx1, f"{name}: stock standalone card x0={stock_x0} overlaps left_box x1={lx1}"


verify_all_specs()

if __name__ == "__main__":
    import json
    for k in ALL_RESOLUTIONS:
        print(f"=== {k} ===")
        print(json.dumps(SPECS[k].card_metrics(), indent=2))
