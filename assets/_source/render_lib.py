"""Small drawing toolkit for the NYY profile artwork.

Everything is drawn from scratch with Pillow + numpy at 2x and then
downsampled, so the output is crisp and completely original.
No external images, fonts or network resources are used.
"""
from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # supersampling factor
FONTDIR = Path(r"C:\Windows\Fonts")
FONT_FILES = {
    "bahn": "bahnschrift.ttf",
    "seg": "segoeui.ttf",
    "seg_sb": "seguisb.ttf",
    "seg_b": "segoeuib.ttf",
    "seg_l": "segoeuil.ttf",
    "seg_sl": "segoeuisl.ttf",
    "consola": "consola.ttf",
    "consolab": "consolab.ttf",
    "georgia": "georgia.ttf",
    "georgia_b": "georgiab.ttf",
    "georgia_i": "georgiai.ttf",
    "georgia_bi": "georgiaz.ttf",
}


# --------------------------------------------------------------------------
# Colour helpers
# --------------------------------------------------------------------------
def hx(value: str) -> tuple[int, int, int]:
    v = value.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


def rgba(color, alpha: float = 255) -> tuple[int, int, int, int]:
    if isinstance(color, str):
        return (*hx(color), int(round(alpha)))
    if len(color) == 4:
        return color
    return (*color[:3], int(round(alpha)))


def mix(a: str, b: str, t: float) -> tuple[int, int, int]:
    ca, cb = hx(a), hx(b)
    return tuple(int(round(ca[i] + (cb[i] - ca[i]) * t)) for i in range(3))


def lighten(color: str, t: float) -> str:
    r, g, b = mix(color, "#FFFFFF", t)
    return f"#{r:02X}{g:02X}{b:02X}"


# --------------------------------------------------------------------------
# Typography
# --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def _font(key: str, px: int, axes: tuple[float, ...] | None = None):
    f = ImageFont.truetype(str(FONTDIR / FONT_FILES[key]), px)
    if axes:
        f.set_variation_by_axes(list(axes))
    return f


def bahn(size: float, weight: float = 700, width: float = 100):
    """Bahnschrift (DIN-like variable system face). size is in logical px."""
    return _font("bahn", int(round(size * S)), (float(weight), float(width)))


def seg(size: float, weight: str = "regular"):
    key = {"regular": "seg", "semibold": "seg_sb", "bold": "seg_b",
           "light": "seg_l", "semilight": "seg_sl"}[weight]
    return _font(key, int(round(size * S)))


def georgia(size: float, style: str = "regular"):
    key = {"regular": "georgia", "bold": "georgia_b",
           "italic": "georgia_i", "bolditalic": "georgia_bi"}[style]
    return _font(key, int(round(size * S)))


def mono(size: float, bold: bool = False):
    return _font("consolab" if bold else "consola", int(round(size * S)))


# --------------------------------------------------------------------------
# Painter
# --------------------------------------------------------------------------
class Canvas:
    def __init__(self, width: int, height: int, bg: str):
        self.w, self.h = width, height
        self.img = Image.new("RGBA", (width * S, height * S), rgba(bg))
        self.d = ImageDraw.Draw(self.img)

    # -- primitives --------------------------------------------------------
    def layer(self):
        layer = Image.new("RGBA", self.img.size, (0, 0, 0, 0))
        return layer, ImageDraw.Draw(layer)

    def add(self, layer: Image.Image):
        self.img.alpha_composite(layer)

    def _box(self, box):
        return tuple(int(round(v * S)) for v in box)

    def rrect(self, box, radius, fill=None, outline=None, width=1.0,
              alpha=255, fill_alpha=None, outline_alpha=None):
        layer, d = self.layer()
        f = rgba(fill, alpha if fill_alpha is None else fill_alpha) if fill else None
        o = rgba(outline, alpha if outline_alpha is None else outline_alpha) if outline else None
        d.rounded_rectangle(self._box(box), radius=int(round(radius * S)), fill=f,
                            outline=o, width=max(1, int(round(width * S))))
        self.img.alpha_composite(layer)

    def rect(self, box, fill=None, outline=None, width=1.0, alpha=255):
        layer, d = self.layer()
        f = rgba(fill, alpha) if fill else None
        o = rgba(outline, alpha) if outline else None
        d.rectangle(self._box(box), fill=f, outline=o,
                    width=max(1, int(round(width * S))))
        self.img.alpha_composite(layer)

    def ellipse(self, box, fill=None, outline=None, width=1.0, alpha=255):
        layer, d = self.layer()
        f = rgba(fill, alpha) if fill else None
        o = rgba(outline, alpha) if outline else None
        d.ellipse(self._box(box), fill=f, outline=o,
                  width=max(1, int(round(width * S))))
        self.img.alpha_composite(layer)

    def arc(self, box, start, end, fill, width=1.0, alpha=255, round_caps=False):
        layer, d = self.layer()
        col = rgba(fill, alpha)
        b = self._box(box)
        d.arc(b, start=start, end=end, fill=col, width=max(1, int(round(width * S))))
        if round_caps:
            r = ((box[2] - box[0]) * S) / 2.0
            cx = (box[0] + box[2]) * S / 2.0
            cy = (box[1] + box[3]) * S / 2.0
            w = width * S / 2.0
            for ang in (start, end):
                rad = math.radians(ang)
                px, py = cx + r * math.cos(rad), cy + r * math.sin(rad)
                d.ellipse((px - w, py - w, px + w, py + w), fill=col)
        self.img.alpha_composite(layer)

    def line(self, points, fill, width=1.0, alpha=255, cap=False, joint="curve"):
        layer, d = self.layer()
        col = rgba(fill, alpha)
        pts = [(p[0] * S, p[1] * S) for p in points]
        w = max(1, int(round(width * S)))
        d.line(pts, fill=col, width=w, joint=joint)
        if cap:
            r = w / 2.0
            for (px, py) in (pts[0], pts[-1]):
                d.ellipse((px - r, py - r, px + r, py + r), fill=col)
        self.img.alpha_composite(layer)

    def polygon(self, points, fill, alpha=255):
        layer, d = self.layer()
        d.polygon([(p[0] * S, p[1] * S) for p in points], fill=rgba(fill, alpha))
        self.img.alpha_composite(layer)

    # -- text --------------------------------------------------------------
    def text(self, x, y, s, font, fill, anchor="ls", alpha=255, tracking=0.0,
             ink_left=False):
        """Draw text. x/y are logical px; y is the baseline for *s anchors.

        tracking adds logical px after every glyph (kerning is skipped when
        tracking is used, which is fine for the spaced caps it is used for).
        ink_left aligns the left edge of the ink (not the advance origin).
        """
        col = rgba(fill, alpha) if isinstance(fill, str) else fill
        if tracking == 0.0:
            if ink_left:
                bb = font.getbbox(s, anchor="ls")
                x -= bb[0] / S
            self.d.text((round(x * S), round(y * S)), s, font=font, fill=col, anchor=anchor)
            return font.getlength(s) / S
        advs = [font.getlength(ch) / S for ch in s]
        total = sum(advs) + tracking * (len(s) - 1)
        if anchor == "ls":
            sx = x
        elif anchor == "ms":
            sx = x - total / 2.0
        elif anchor == "rs":
            sx = x - total
        else:
            raise ValueError("tracked text supports ls/ms/rs only")
        if ink_left:
            bb = font.getbbox(s[0], anchor="ls")
            sx -= bb[0] / S
        cx = sx
        for ch, adv in zip(s, advs):
            if ch != " ":
                self.d.text((round(cx * S), round(y * S)), ch, font=font, fill=col,
                            anchor="ls")
            cx += adv + tracking
        return total

    def measure(self, s, font, tracking=0.0):
        if tracking == 0.0:
            return font.getlength(s) / S
        return sum(font.getlength(ch) / S for ch in s) + tracking * (len(s) - 1)

    def wrap(self, s, font, max_width, tracking=0.0):
        words = s.split()
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if cur and self.measure(trial, font, tracking) > max_width:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, font, fill, max_width, line_height,
                  tracking=0.0, ink_left=True, alpha=255):
        lines = self.wrap(s, font, max_width, tracking)
        for i, line in enumerate(lines):
            self.text(x, y + i * line_height, line, font, fill,
                      tracking=tracking, ink_left=ink_left, alpha=alpha)
        return len(lines), y + len(lines) * line_height


# --------------------------------------------------------------------------
# Gradients / texture
# --------------------------------------------------------------------------
def linear_gradient_layer(w: int, h: int, c0: str, c1: str, horizontal=False,
                          alpha: int = 255) -> Image.Image:
    """Opaque gradient RGBA image (device pixels)."""
    a = np.array(hx(c0), dtype=np.float32)
    b = np.array(hx(c1), dtype=np.float32)
    if horizontal:
        t = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :, None]
        arr = np.broadcast_to(a + (b - a) * t, (h, w, 3)).astype(np.uint8).copy()
    else:
        t = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None, None]
        arr = np.broadcast_to(a + (b - a) * t, (h, w, 3)).astype(np.uint8).copy()
    rgba_arr = np.dstack([arr, np.full((h, w, 1), alpha, dtype=np.uint8)])
    return Image.fromarray(rgba_arr, "RGBA")


def fill_gradient(canvas: Canvas, box, c0: str, c1: str, horizontal=False,
                  radius: float | None = None, alpha: int = 255):
    """Composite a linear gradient clipped to a (rounded) box."""
    x0, y0, x1, y1 = canvas._box(box)
    w, h = x1 - x0, y1 - y0
    layer = linear_gradient_layer(w, h, c0, c1, horizontal, alpha)
    if radius:
        mask = Image.new("L", (w, h), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1),
                                               radius=int(round(radius * S)), fill=255)
        layer.putalpha(mask.point(lambda v: int(v * alpha / 255)))
    canvas.img.alpha_composite(layer, (x0, y0))


def radial_glow(canvas: Canvas, cx: float, cy: float, radius: float, color: str,
                strength: float, power: float = 2.0):
    """Soft radial light. strength is peak alpha (0..1)."""
    w, h = canvas.img.size
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt((xs - cx * S) ** 2 + (ys - cy * S) ** 2) / (radius * S)
    a = np.clip(1.0 - dist, 0.0, 1.0) ** power * strength
    layer = np.zeros((h, w, 4), dtype=np.uint8)
    layer[..., 0:3] = hx(color)
    layer[..., 3] = (a * 255).astype(np.uint8)
    canvas.img.alpha_composite(Image.fromarray(layer, "RGBA"))


def dot_grid(canvas: Canvas, spacing: float, radius: float, color: str,
             alpha: float, fade=None, offset=(0.0, 0.0)):
    """A quiet dot matrix. fade(x, y) -> multiplier in [0, 1]."""
    layer, d = canvas.layer()
    y = offset[1]
    while y <= canvas.h + 1:
        x = offset[0]
        while x <= canvas.w + 1:
            k = 1.0 if fade is None else max(0.0, min(1.0, fade(x, y)))
            if k > 0.02:
                r = radius * S
                px, py = x * S, y * S
                d.ellipse((px - r, py - r, px + r, py + r),
                          fill=rgba(color, alpha * k))
            x += spacing
        y += spacing
    canvas.img.alpha_composite(layer)


def soft_shadow(canvas: Canvas, box, radius: float, blur: float, dx: float = 0,
                dy: float = 10, opacity: float = 0.35, spread: float = 0,
                color: str = "#000000"):
    w, h = canvas.img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    x0, y0, x1, y1 = box
    md.rounded_rectangle(
        ((x0 + dx - spread) * S, (y0 + dy - spread) * S,
         (x1 + dx + spread) * S, (y1 + dy + spread) * S),
        radius=int(round((radius + spread) * S)), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(blur * S))
    mask = mask.point(lambda v: int(v * opacity))
    sh = Image.new("RGBA", (w, h), (*hx(color), 0))
    sh.putalpha(mask)
    canvas.img.alpha_composite(sh)


def grain(img: Image.Image, amount: float = 1.5, seed: int = 117) -> Image.Image:
    """Very light deterministic film grain on the final RGB image."""
    arr = np.asarray(img.convert("RGB"), dtype=np.int16).copy()
    rng = np.random.default_rng(seed)
    n = rng.normal(0.0, 1.0, arr.shape[:2]).astype(np.float32)
    n = n[..., None] * amount
    out = np.clip(arr + n, 0, 255).astype(np.uint8)
    return Image.fromarray(out, "RGB")


def finish(canvas: Canvas, grain_amount: float = 1.3, seed: int = 117) -> Image.Image:
    out = canvas.img.convert("RGB").resize((canvas.w, canvas.h), Image.Resampling.LANCZOS)
    if grain_amount > 0:
        out = grain(out, grain_amount, seed)
    return out
