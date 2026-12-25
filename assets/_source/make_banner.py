"""NYY profile banner — 1280×320, dark and light variants.

Original artwork drawn entirely in code. No external images or web fonts.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import ImageDraw

from render_lib import (Canvas, S, bahn, seg, mono, finish, fill_gradient,
                        radial_glow, dot_grid, hx, rgba)

W, H = 1280, 320

PALETTES = {
    "dark": {
        "bg_top": "#0C151E",
        "bg_bottom": "#090F15",
        "ink": "#F2F6F8",
        "muted": "#93A9B8",
        "overline": "#93A9B8",
        "accent": "#66C8EE",
        "dot_period": "#F1B960",
        "gold": "#F1B960",
        "ring": "#3A586E",
        "tick": "#5B7A90",
        "n_stem": "#F2F6F8",
        "n_diag": "#66C8EE",
        "glow": "#2B8DB9",
        "glow_strength": 0.20,
        "grid_color": "#A7CADB",
        "grid_alpha": 26.0,
        "dial_fill": "#66C8EE",
        "dial_fill_alpha": 10,
        "tick_alpha": 130,
        "ring_alpha": 215,
        "shadow": "#000000",
    },
    "light": {
        "bg_top": "#FCFDFD",
        "bg_bottom": "#F1F4F6",
        "ink": "#0B1219",
        "muted": "#4B5F6E",
        "overline": "#4B5F6E",
        "accent": "#0A87B2",
        "dot_period": "#169BC7",
        "gold": "#B1741F",
        "ring": "#B4C6D2",
        "tick": "#9DB2C0",
        "n_stem": "#0B1219",
        "n_diag": "#0B8FBB",
        "glow": "#9BD9EF",
        "glow_strength": 0.36,
        "grid_color": "#567386",
        "grid_alpha": 18.0,
        "dial_fill": "#66C8EE",
        "dial_fill_alpha": 20,
        "tick_alpha": 170,
        "ring_alpha": 255,
        "shadow": "#000000",
    },
}


def draw_emblem(c: Canvas, pal: dict, cx: float = 1066.0, cy: float = 160.0):
    """A quiet 'instrument dial' with a two-tone geometric N as its core."""
    r_ring = 100.0

    # inner tinted disc + soft inner ring for depth
    c.ellipse((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring),
              fill=pal["dial_fill"], alpha=pal["dial_fill_alpha"])
    c.ellipse((cx - r_ring + 12, cy - r_ring + 12, cx + r_ring - 12, cy + r_ring - 12),
              outline=pal["ring"], width=1.0, alpha=95)

    # tick ring (60 ticks, majors every 30 degrees, longer at the cardinal points)
    layer, d = c.layer()
    for i in range(60):
        ang = math.radians(i * 6)
        major = i % 5 == 0
        r0 = 106.0
        r1 = 116.0 if major else 111.0
        if i % 15 == 0:
            r1 = 120.0
        x0, y0 = (cx + r0 * math.cos(ang)) * S, (cy + r0 * math.sin(ang)) * S
        x1, y1 = (cx + r1 * math.cos(ang)) * S, (cy + r1 * math.sin(ang)) * S
        d.line((x0, y0, x1, y1), fill=rgba(pal["tick"], pal["tick_alpha"]),
               width=int((1.7 if major else 1.05) * S))
    c.add(layer)

    # main ring
    c.ellipse((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring),
              outline=pal["ring"], width=1.25, alpha=pal["ring_alpha"])

    # bright arc, upper right
    c.arc((cx - r_ring, cy - r_ring, cx + r_ring, cy + r_ring),
          start=-64, end=24, fill=pal["accent"], width=3.2, round_caps=True)

    # one warm node on the ring, lower left
    ang = math.radians(146)
    gx, gy = cx + r_ring * math.cos(ang), cy + r_ring * math.sin(ang)
    c.ellipse((gx - 4.4, gy - 4.4, gx + 4.4, gy + 4.4), fill=pal["gold"])
    c.ellipse((gx - 9.0, gy - 9.0, gx + 9.0, gy + 9.0), outline=pal["gold"],
              width=1.0, alpha=70)

    # geometric N: stems in ink, diagonal in accent (round caps)
    sx, sy = 33.0, 34.0
    c.line([(cx - sx, cy - sy), (cx + sx, cy + sy)], fill=pal["n_diag"],
           width=14.5, cap=True)
    c.line([(cx - sx, cy + sy), (cx - sx, cy - sy)], fill=pal["n_stem"],
           width=14.5, cap=True)
    c.line([(cx + sx, cy + sy), (cx + sx, cy - sy)], fill=pal["n_stem"],
           width=14.5, cap=True)

    # two tiny registration crosses on the vertical axis (outside the ticks)
    for yy in (cy - 139, cy + 139):
        c.line([(cx - 4, yy), (cx + 4, yy)], fill=pal["tick"], width=1.0, alpha=120)
        c.line([(cx, yy - 4), (cx, yy + 4)], fill=pal["tick"], width=1.0, alpha=120)


def rich_line(c: Canvas, x: float, y: float, runs, font, tracking: float = 0.0,
              ink_left: bool = False):
    """Draw coloured runs on one line; returns the advance width."""
    if ink_left and runs:
        bb = font.getbbox(runs[0][0][0], anchor="ls")
        x -= bb[0] / S
    cx = x
    for text, color in runs:
        c.text(cx, y, text, font, color, tracking=tracking, anchor="ls")
        cx += c.measure(text, font, tracking)
    return cx - x


def build_banner(mode: str) -> "Image.Image":
    pal = PALETTES[mode]
    c = Canvas(W, H, pal["bg_bottom"])
    fill_gradient(c, (0, 0, W, H), pal["bg_top"], pal["bg_bottom"])
    radial_glow(c, 1075, 122, 355, pal["glow"], pal["glow_strength"], power=2.1)
    radial_glow(c, 190, 330, 430, pal["glow"], pal["glow_strength"] * 0.32, power=2.4)

    # quiet dot matrix, fading towards the wordmark so the type stays clean
    def fade(x, y):
        t = max(0.0, min(1.0, (x - 360.0) / 560.0))
        return 0.30 + 0.70 * t

    dot_grid(c, 28.0, 1.05, pal["grid_color"], pal["grid_alpha"], fade=fade,
             offset=(24.0, 20.0))

    left = 80.0

    # overline
    c.rrect((left, 52.0, left + 8.0, 60.0), 1.6, fill=pal["accent"])
    c.text(left + 22.0, 60.0, "GITHUB PROFILE", mono(14.5), pal["overline"],
           tracking=3.1, anchor="ls")

    # wordmark
    hero = bahn(172, weight=700, width=100)
    w_hero = c.text(left, 194.0, "NYY", hero, pal["ink"], ink_left=True)
    dot_font = bahn(172, weight=700, width=100)
    dot_w = c.measure(".", dot_font)
    # place the full stop so its ink sits a comfortable 4 px after the Y
    bb = dot_font.getbbox(".", anchor="ls")
    dot_x = left + w_hero + 5.0 - bb[0] / S
    c.text(dot_x, 194.0, ".", dot_font, pal["dot_period"])

    # positioning line (full copy per the brief: role, hands-on building, AI)
    tag_font = seg(28, "semibold")
    tag_runs = [("IT manager", pal["ink"]), ("  ·  ", pal["accent"]),
                ("hands-on builder", pal["ink"]), ("  ·  ", pal["accent"]),
                ("AI-assisted prototyping", pal["ink"])]
    rich_line(c, left, 238.0, tag_runs, tag_font, tracking=0.15, ink_left=True)

    # breadth line
    dom_font = seg(19.5, "regular")
    dom_runs = [("Low-voltage", pal["muted"]), ("  ·  ", pal["accent"]),
                ("Networks", pal["muted"]), ("  ·  ", pal["accent"]),
                ("Desktops", pal["muted"]), ("  ·  ", pal["accent"]),
                ("Business systems", pal["muted"])]
    rich_line(c, left, 276.0, dom_runs, dom_font, tracking=0.15, ink_left=True)

    draw_emblem(c, pal)
    return finish(c, grain_amount=1.2, seed=117 if mode == "dark" else 211)


def build_all(outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        img = build_banner(mode)
        path = outdir / f"banner-{mode}.png"
        img.save(path, "PNG", optimize=True)
        print("wrote", path, img.size)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    build_all(out)
