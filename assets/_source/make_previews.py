"""Original illustration for the Initial Plus NYY project card.

1280×520 poster, two theme variants.  This is deliberately an illustrated
editorial composition (a drawn 'paper' mock, code card, weather card) — not
a screenshot and not built from any upstream theme asset.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from render_lib import (Canvas, S, bahn, seg, mono, georgia, finish, fill_gradient,
                        radial_glow, dot_grid, soft_shadow, hx, rgba)

W, H = 1280, 520

POSTER = {
    "dark": {
        "bg_top": "#0C151E", "bg_bottom": "#090F15",
        "ink": "#F2F6F8", "body": "#B7C7D2", "muted": "#93A9B8",
        "overline": "#93A9B8", "accent": "#66C8EE", "accent_text": "#66C8EE",
        "gold": "#F1B960", "gold_ink": "#F1B960", "footnote": "#8FA5B5",
        "chip_fill": "#0E1B26", "chip_border": "#2F4557",
        "chip_accent_fill": "#102C3B", "chip_accent_border": "#2D6279",
        "grid": "#A7CADB", "grid_alpha": 25.0,
        "glow": "#2B8DB9", "glow_strength": 0.19,
        "skin": "paper", "shadow_op": 0.62,
    },
    "light": {
        "bg_top": "#FCFDFD", "bg_bottom": "#F1F4F6",
        "ink": "#0B1219", "body": "#344856", "muted": "#4B5F6E",
        "overline": "#4B5F6E", "accent": "#0A87B2", "accent_text": "#076C90",
        "gold": "#B1741F", "gold_ink": "#9C6316", "footnote": "#556876",
        "chip_fill": "#FFFFFF", "chip_border": "#C8D4DC",
        "chip_accent_fill": "#E4F3F9", "chip_accent_border": "#9FD3E7",
        "grid": "#567386", "grid_alpha": 17.0,
        "glow": "#9BD9EF", "glow_strength": 0.34,
        "skin": "midnight", "shadow_op": 0.20,
    },
}

# The two blog skins get crossed over for contrast:
#   dark poster  -> warm paper skin  + dark code card
#   light poster -> midnight skin    + paper code card
SKINS = {
    "paper": {
        "bg": "#F5F2EC", "ink": "#111A22", "body": "#4C5A64", "muted": "#5F6A73",
        "line": "#DCD5C8", "alt": "#EBE5DA", "accent": "#0A87B2",
        "accent_text": "#08759A", "accent_soft": "#DDEBF0", "gold": "#9C6316",
        "gold_bright": "#E0A54B",
        "weather_bg": "#E2EEF2", "weather_line": "#C5DBE4",
        "toggle": "#6F7F89",
        "code": {
            "top": "#101E2C", "bottom": "#09121B", "border": "#2C475A",
            "ink": "#DCE8EF", "dim": "#8398A8", "kw": "#66C8EE",
            "str": "#F1B960", "punct": "#9FB5C4", "dots": ["#F1B960", "#66C8EE", "#486174"],
        },
    },
    "midnight": {
        "bg": "#0F1A24", "ink": "#F2F6F8", "body": "#A9BAC7", "muted": "#8196A6",
        "line": "#233746", "alt": "#142431", "accent": "#66C8EE",
        "accent_text": "#66C8EE", "accent_soft": "#132B3A", "gold": "#F1B960",
        "gold_bright": "#F1B960",
        "weather_bg": "#132A3A", "weather_line": "#214255",
        "toggle": "#8DA3B2",
        "code": {
            "top": "#FCFAF5", "bottom": "#F1EDE5", "border": "#D9D1C3",
            "ink": "#17232E", "dim": "#6E7A83", "kw": "#097CA4",
            "str": "#956017", "punct": "#52636F", "dots": ["#0A87B2", "#C38B35", "#CFC6B7"],
        },
    },
}


def draw_runs(c: Canvas, x: float, y: float, runs, font, tracking: float = 0.0,
              ink_left: bool = False):
    if ink_left and runs:
        bb = font.getbbox(runs[0][0][0], anchor="ls")
        x -= bb[0] / S
    cx = x
    for text, color in runs:
        c.text(cx, y, text, font, color, tracking=tracking, anchor="ls")
        cx += c.measure(text, font, tracking)
    return cx - x


# --------------------------------------------------------------------------
# Small vector icons (all drawn from primitives)
# --------------------------------------------------------------------------
def draw_weather_icon(c: Canvas, x: float, y: float, s: float, cloud: str,
                      sun: str, rain: bool = True):
    """Sun-behind-cloud with a few raindrops. Bounding box ~ (34*s, 35*s)."""
    def e(cx, cy, r):
        c.ellipse((x + (cx - r) * s, y + (cy - r) * s, x + (cx + r) * s,
                   y + (cy + r) * s), fill=cloud)
    # sun, upper left
    c.ellipse((x + 0.5 * s, y + 1.0 * s, x + 13.5 * s, y + 14.0 * s), fill=sun)
    # cloud body
    e(14, 19, 7.0)
    e(21, 15, 8.6)
    e(29, 19.5, 6.4)
    c.rrect((x + 9 * s, y + 19 * s, x + 33 * s, y + 27 * s), 4.0 * s, fill=cloud)
    if rain:
        for dx in (13.0, 20.0, 27.0):
            c.line([(x + dx * s, y + 29.5 * s), (x + (dx - 2.0) * s, y + 33.6 * s)],
                   fill=cloud, width=1.35 * s, alpha=220, cap=True)


def draw_theme_toggle(c: Canvas, cx: float, cy: float, r: float, color: str,
                      fill: str):
    layer, d = c.layer()
    bb = ((cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S)
    d.ellipse(bb, outline=rgba(color, 230), width=max(1, int(round(1.25 * S))))
    pad = 2.3
    bb2 = ((cx - r + pad) * S, (cy - r + pad) * S,
           (cx + r - pad) * S, (cy + r - pad) * S)
    d.pieslice(bb2, start=-90, end=90, fill=rgba(fill, 235))
    c.add(layer)


# --------------------------------------------------------------------------
# The abstract weather artwork in the featured card
# --------------------------------------------------------------------------
def draw_weather_art(c: Canvas, box=(698, 116, 1006, 240), radius=12.0):
    x0, y0, x1, y1 = box
    aw, ah = x1 - x0, y1 - y0
    art = Canvas(int(aw), int(ah), "#081C2D")

    fill_gradient(art, (0, 0, aw, ah), "#071A29", "#1B7F9F")
    radial_glow(art, 222, 70, 100, "#F1B960", 0.42, power=2.2)
    radial_glow(art, 40, 10, 130, "#66C8EE", 0.12, power=2.0)

    # soft cloud bands
    layer, d = art.layer()
    for cx, cy, rx, ry, a in [(44, 26, 38, 6.5, 34), (112, 39, 46, 5.5, 25),
                              (266, 24, 31, 4.6, 22), (26, 56, 27, 3.8, 20)]:
        d.ellipse(((cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S),
                  fill=rgba("#D7F0FA", a))
    layer = layer.filter(ImageFilter.GaussianBlur(3.4 * S))
    art.img.alpha_composite(layer)

    # sparse rain, upper left
    for rx, ry, ln in [(24, 30, 9), (40, 22, 8), (58, 44, 9), (76, 30, 8),
                       (94, 50, 9), (36, 58, 8), (66, 66, 8), (120, 24, 8),
                       (142, 34, 8), (270, 40, 8), (288, 52, 8), (254, 48, 7)]:
        art.line([(rx, ry), (rx - 3.2, ry + ln)], fill="#D4EDF7", width=0.9, alpha=52)

    horizon = 82.0
    scx, scy, sr = 221.0, 72.0, 18.5
    art.ellipse((scx - sr, scy - sr, scx + sr, scy + sr), fill="#F4C577")
    art.ellipse((scx - 11.0, scy - 11.5, scx + 4.5, scy + 4.0), fill="#FAD99E", alpha=95)

    # sea, then horizon light and reflections
    fill_gradient(art, (0, horizon, aw, ah), "#0F4A63", "#071C2B")
    art.line([(0, horizon), (aw, horizon)], fill="#9EDDF2", width=1.0, alpha=90)
    for ry, half, a in [(86, 14, 150), (90, 9, 110), (95, 12, 82), (100, 6, 62),
                        (106, 8, 42)]:
        art.line([(scx - half, ry), (scx + half, ry)], fill="#F1B960", width=1.4,
                 alpha=a, cap=True)
    for wx0, wy, ln, a in [(22, 93, 42, 38), (118, 92, 30, 32), (258, 90, 35, 36),
                           (44, 107, 56, 26), (152, 112, 52, 24), (244, 115, 38, 26),
                           (268, 100, 26, 30), (14, 118, 30, 20)]:
        art.line([(wx0, wy), (wx0 + ln, wy)], fill="#A9E3F3", width=1.0, alpha=a,
                 cap=True)

    # clip to rounded rectangle and composite in place
    mask = Image.new("L", art.img.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, int(aw * S) - 1, int(ah * S) - 1),
                                           radius=int(radius * S), fill=255)
    art.img.putalpha(ImageChops.multiply(art.img.getchannel("A"), mask))
    c.img.alpha_composite(art.img, (int(round(x0 * S)), int(round(y0 * S))))

    # category pill, top-left of the artwork
    label = "FIELD NOTES"
    lf = mono(9.4)
    tw = c.measure(label, lf, tracking=1.55)
    px0, py0 = x0 + 14.0, y0 + 13.0
    px1, py1 = px0 + 12.0 * 2 + tw, py0 + 22.0
    c.rrect((px0, py0, px1, py1), 11.0, fill="#06141F", alpha=160)
    c.text(px0 + 12.0, py0 + 15.6, label, lf, "#EAF4F8", tracking=1.55)


# --------------------------------------------------------------------------
# The browser-like editorial mock (an illustration, not a screenshot)
# --------------------------------------------------------------------------
def draw_window(c: Canvas, pal: dict, skin: dict):
    x0, y0, x1, y1 = 676.0, 54.0, 1218.0, 408.0
    r = 17.0

    soft_shadow(c, (x0, y0, x1, y1), r, blur=24.0, dy=16.0, opacity=pal["shadow_op"])
    c.rrect((x0, y0, x1, y1), r, fill=skin["bg"], outline=skin["line"], width=1.0)

    # ---- header ---------------------------------------------------------
    brand_f = georgia(18.5, "bold")
    brand_w = c.text(x0 + 22.0, y0 + 29.5, "Initial Plus", brand_f, skin["ink"],
                     ink_left=True)

    nav_f = seg(12.3, "regular")
    nav_fs = seg(12.3, "semibold")
    nx = x0 + 22.0 + brand_w + 27.0
    nav = [("Home", True), ("Archives", False), ("Photos", False)]
    for label, active in nav:
        f = nav_fs if active else nav_f
        col = skin["ink"] if active else skin["muted"]
        wlab = c.text(nx, y0 + 28.8, label, f, col, ink_left=True)
        if active:
            c.rrect((nx, y0 + 35.3, nx + wlab, y0 + 37.3), 1.0, fill=skin["accent"])
        nx += wlab + 16.5

    # weather chip on the right
    draw_weather_icon(c, 1118.0, y0 + 9.2, 0.62, skin["accent"], skin["gold"])
    c.text(1170.0, y0 + 29.0, "18°", seg(12.8, "semibold"), skin["ink"], anchor="rs")
    draw_theme_toggle(c, 1187.5, y0 + 23.4, 6.2, skin["toggle"], skin["accent"])

    c.line([(x0 + 22.0, y0 + 46.0), (x1 - 22.0, y0 + 46.0)], fill=skin["line"],
           width=1.0)

    # ---- featured story, left column ------------------------------------
    draw_weather_art(c, box=(698, 116, 1006, 240), radius=12.0)

    c.text(698.0, 262.0, "NOTES  ·  5 MIN READ", mono(10.3), skin["muted"],
           tracking=1.45)
    hl = georgia(25.5, "bold")
    c.text(698.0, 291.0, "Small systems,", hl, skin["ink"], ink_left=True)
    c.text(698.0, 320.0, "kept alive.", hl, skin["ink"], ink_left=True)

    body_f = seg(12.8, "regular")
    c.paragraph(698.0, 346.0, "Notes on maintenance, quiet tooling, and the long "
                "life of small software.", body_f, skin["body"], 308.0, 18.2,
                ink_left=True)

    # ---- right sidebar: weather card + pull quote ------------------------
    wx0, wy0, wx1, wy1 = 1022.0, 116.0, 1196.0, 230.0
    c.rrect((wx0, wy0, wx1, wy1), 12.0, fill=skin["weather_bg"],
            outline=skin["weather_line"], width=1.0)
    c.text(wx0 + 18.0, wy0 + 21.0, "WEATHER", mono(9.2), skin["muted"], tracking=1.65)
    draw_weather_icon(c, wx0 + 17.0, wy0 + 30.0, 0.96, skin["accent"], skin["gold"])
    c.text(wx0 + 69.0, wy0 + 52.0, "18°", seg(29.0, "semibold"), skin["ink"],
           ink_left=True)
    c.text(wx0 + 70.0, wy0 + 68.0, "Light rain", seg(11.8, "regular"), skin["body"],
           ink_left=True)
    c.line([(wx0 + 18.0, wy0 + 80.0), (wx1 - 18.0, wy0 + 80.0)], fill=skin["line"],
           width=1.0)
    c.text(wx0 + 18.0, wy0 + 98.0, "Weather-linked background", seg(10.2, "regular"),
           skin["muted"], ink_left=True)

    # pull quote
    qx = 1024.0
    c.rrect((qx, 253.0, qx + 2.4, 330.0), 1.2, fill=skin["accent"])
    c.text(qx + 18.0, 263.0, "FROM THE NOTEBOOK", mono(9.2), skin["muted"],
           tracking=1.65)
    qf = georgia(20.8, "italic")
    c.text(qx + 17.0, 294.0, "Keep the lights", qf, skin["ink"], ink_left=True)
    c.text(qx + 17.0, 322.0, "on.", qf, skin["ink"], ink_left=True)

    # restrained pagination marks, bottom-right of the window
    py = y1 - 17.0
    c.rrect((x1 - 58.0, py - 2.0, x1 - 44.0, py + 2.0), 2.0, fill=skin["accent"])
    c.ellipse((x1 - 34.0, py - 2.0, x1 - 30.0, py + 2.0), fill=skin["muted"], alpha=120)
    c.ellipse((x1 - 26.0, py - 2.0, x1 - 22.0, py + 2.0), fill=skin["muted"], alpha=120)


# --------------------------------------------------------------------------
# Floating code card (opposite skin to the window)
# --------------------------------------------------------------------------
def draw_code_card(c: Canvas, pal: dict, skin: dict):
    x0, y0, x1, y1 = 620.0, 378.0, 932.0, 494.0
    r = 14.0
    cp = skin["code"]

    soft_shadow(c, (x0, y0, x1, y1), r, blur=16.0, dy=11.0,
                opacity=0.62 if pal["skin"] == "paper" else 0.24)
    fill_gradient(c, (x0, y0, x1, y1), cp["top"], cp["bottom"], radius=r)
    c.rrect((x0, y0, x1, y1), r, outline=cp["border"], width=1.0)

    for i, col in enumerate(cp["dots"]):
        cx = x0 + 18.0 + i * 10.0
        c.ellipse((cx - 2.4, y0 + 14.2, cx + 2.4, y0 + 19.0), fill=col)
    c.text(x1 - 18.0, y0 + 19.7, "snippet.php", mono(10.2), cp["dim"], anchor="rs")

    cf = mono(14.5)
    x = x0 + 18.0
    baselines = (y0 + 47.0, y0 + 69.0, y0 + 91.0)
    lines = [
        [("<?php", cp["kw"])],
        [("declare", cp["kw"]), ("(", cp["punct"]), ("strict_types", cp["ink"]),
         ("=", cp["punct"]), ("1", cp["str"]), (");", cp["punct"])],
        [("$theme", cp["ink"]), (" = ", cp["punct"]),
         ("'Initial Plus NYY'", cp["str"]), (";", cp["punct"])],
    ]
    for by, runs in zip(baselines, lines):
        draw_runs(c, x, by, runs, cf)


# --------------------------------------------------------------------------
# Poster
# --------------------------------------------------------------------------
def draw_poster_text(c: Canvas, pal: dict):
    left = 80.0

    # overline (same signature as the banner) + release tag
    c.rrect((left, 48.0, left + 8.0, 56.0), 1.6, fill=pal["accent"])
    draw_runs(c, left + 22.0, 56.0,
              [("FEATURED PROJECT", pal["overline"]), ("  ·  ", pal["accent"]),
               ("v3.7.6", pal["accent_text"])],
              mono(14.5), tracking=3.1)

    # serif masthead: "Initial Plus" / "NYY"
    m1 = georgia(78.0, "bold")
    m2 = georgia(94.0, "bolditalic")
    w1 = c.text(left, 145.0, "Initial Plus", m1, pal["ink"], ink_left=True)
    w2 = c.text(left, 233.0, "NYY", m2, pal["ink"], ink_left=True)
    bb2 = m2.getbbox("NYY", anchor="ls")
    ink_right = left + bb2[2] / S
    sq = 15.0
    c.rrect((ink_right + 13.0, 233.0 - sq + 1.0, ink_right + 13.0 + sq, 234.0),
            2.2, fill=pal["accent"])

    # two-line description
    desc = ("An editorial Typecho theme, carried forward — two skins, "
            "weather-aware backgrounds, and steady upkeep.")
    df = seg(20.0, "regular")
    c.paragraph(left, 281.0, desc, df, pal["body"], 500.0, 28.0, ink_left=True)

    # meta chips: Typecho 1.3.0 / PHP 8.4 / Maintained continuation
    chips_top, ch = 348.0, 37.0
    cf = seg(17.5, "semibold")
    cx = left
    for label in ("Typecho 1.3.0", "PHP 8.4"):
        tw = c.measure(label, cf)
        wchip = tw + 30.0
        c.rrect((cx, chips_top, cx + wchip, chips_top + ch), ch / 2.0,
                fill=pal["chip_fill"], outline=pal["chip_border"], width=1.0)
        c.text(cx + 15.0, chips_top + ch / 2.0 + 6.1, label, cf, pal["ink"],
               ink_left=True)
        cx += wchip + 10.0

    label = "Maintained continuation"
    tw = c.measure(label, cf)
    wchip = 15.0 + 5.4 + 8.0 + tw + 15.0
    c.rrect((cx, chips_top, cx + wchip, chips_top + ch), ch / 2.0,
            fill=pal["chip_accent_fill"], outline=pal["chip_accent_border"], width=1.0)
    c.ellipse((cx + 15.0, chips_top + ch / 2.0 - 2.9, cx + 15.0 + 5.8,
               chips_top + ch / 2.0 + 2.9), fill=pal["accent"])
    c.text(cx + 15.0 + 5.4 + 8.0, chips_top + ch / 2.0 + 6.1, label, cf,
           pal["accent_text"], ink_left=True)

    # quiet spec strip: what the fork brings beyond the version bumps
    spec_runs = [("WEATHER", pal["muted"]), ("  ·  ", pal["accent"]),
                 ("DYNAMIC BACKGROUND", pal["muted"]), ("  ·  ", pal["accent"]),
                 ("CRAVATAR", pal["muted"])]
    draw_runs(c, left, 421.0, spec_runs, mono(11.7), tracking=1.75)

    # honest little caption
    c.ellipse((left + 1.0, 476.0, left + 6.6, 481.6), fill=pal["accent"])
    c.text(left + 15.0, 483.0, "Original illustration — not a screenshot",
           seg(15.2, "regular"), pal["footnote"], ink_left=True)


def build_poster(mode: str) -> Image.Image:
    pal = POSTER[mode]
    skin = SKINS[pal["skin"]]
    c = Canvas(W, H, pal["bg_bottom"])
    fill_gradient(c, (0, 0, W, H), pal["bg_top"], pal["bg_bottom"])
    radial_glow(c, 1085, 215, 480, pal["glow"], pal["glow_strength"], power=2.0)
    radial_glow(c, 180, 560, 480, pal["glow"], pal["glow_strength"] * 0.30, power=2.3)

    def fade(x, y):
        t = max(0.0, min(1.0, (x - 380.0) / 600.0))
        return 0.28 + 0.72 * t

    dot_grid(c, 28.0, 1.05, pal["grid"], pal["grid_alpha"], fade=fade,
             offset=(24.0, 20.0))

    draw_poster_text(c, pal)
    draw_window(c, pal, skin)
    draw_code_card(c, pal, skin)
    return finish(c, grain_amount=1.2, seed=301 if mode == "dark" else 419)


def build_all(outdir: Path):
    outdir.mkdir(parents=True, exist_ok=True)
    for mode in ("dark", "light"):
        img = build_poster(mode)
        path = outdir / f"theme-preview-{mode}.png"
        img.save(path, "PNG", optimize=True)
        print("wrote", path, img.size)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    build_all(out)
