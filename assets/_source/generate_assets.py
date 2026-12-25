"""Rebuild every visual asset in ProfileReadme/assets from scratch.

Usage (from anywhere):
    python ProfileReadme/assets/_source/generate_assets.py

Requires: Python 3.14, Pillow, numpy, and the Windows system fonts that ship
with Windows 11 (Bahnschrift, Segoe UI, Georgia, Consolas). No network access
and no third-party images or fonts are used.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from make_banner import build_all as build_banners  # noqa: E402
from make_previews import build_all as build_previews  # noqa: E402

ROOT = HERE.parent

DIVIDER_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="24" viewBox="0 0 1280 24" fill="none" role="img" aria-label="Decorative hairline divider">
  <defs>
    <linearGradient id="nyy-fade-left" x1="0" y1="12" x2="616" y2="12" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#7B93A5" stop-opacity="0"/>
      <stop offset="0.6" stop-color="#7B93A5" stop-opacity="0.38"/>
      <stop offset="1" stop-color="#7B93A5" stop-opacity="0.72"/>
    </linearGradient>
    <linearGradient id="nyy-fade-right" x1="664" y1="12" x2="1280" y2="12" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#7B93A5" stop-opacity="0.72"/>
      <stop offset="0.4" stop-color="#7B93A5" stop-opacity="0.38"/>
      <stop offset="1" stop-color="#7B93A5" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0" y="11.5" width="616" height="1" fill="url(#nyy-fade-left)"/>
  <rect x="664" y="11.5" width="616" height="1" fill="url(#nyy-fade-right)"/>
  <path d="M640 6.2 646 12 640 17.8 634 12Z" fill="#2B9FC7"/>
  <circle cx="616" cy="12" r="1.25" fill="#7B93A5" fill-opacity="0.75"/>
  <circle cx="664" cy="12" r="1.25" fill="#7B93A5" fill-opacity="0.75"/>
  <circle cx="655" cy="12" r="1.05" fill="#B38333"/>
</svg>
"""


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    build_banners(ROOT)
    build_previews(ROOT)
    divider = ROOT / "divider.svg"
    divider.write_text(DIVIDER_SVG, encoding="utf-8", newline="\n")
    print("wrote", divider)
    for name in ("banner-dark.png", "banner-light.png",
                 "theme-preview-dark.png", "theme-preview-light.png"):
        p = ROOT / name
        print(f"  {p.name}: {p.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
