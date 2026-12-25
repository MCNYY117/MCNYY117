# Profile artwork assets

Original, code-drawn artwork for **MCNYY117 (NYY)**'s GitHub Profile.
Everything here is self-contained: no external images, no web fonts, no upstream theme screenshots or assets, no copied templates.

## Files

| File | Dimensions | Purpose |
| --- | --- | --- |
| [`banner-dark.png`](banner-dark.png) | 1280 × 320 px | Dark-mode profile banner |
| [`banner-light.png`](banner-light.png) | 1280 × 320 px | Light-mode profile banner — same layout |
| [`theme-preview-dark.png`](theme-preview-dark.png) | 1280 × 520 px | Featured-project illustration for Initial Plus NYY (dark poster) |
| [`theme-preview-light.png`](theme-preview-light.png) | 1280 × 520 px | Featured-project illustration (light poster) — same layout |
| [`divider.svg`](divider.svg) | 1280 × 24 viewBox (vector, transparent) | Optional hairline divider between README sections |

All four PNGs are 8-bit truecolour RGB. They are drawn at 2× (2560 × 640 / 2560 × 1040) and Lanczos-downsampled, then given a very light deterministic film grain.

## Copy on the artwork

**Banner**

- `NYY.` — the full stop is a warm-gold block in the dark banner and a cyan block in the light one
- `IT manager · hands-on builder · AI-assisted prototyping`
- `Low-voltage · Networks · Desktops · Business systems`
- `GITHUB PROFILE` (overline)

**Theme preview**

- `Initial Plus NYY` (serif masthead), `FEATURED PROJECT · v3.7.6`
- `Typecho 1.3.0` · `PHP 8.4` · `Maintained continuation`
- `WEATHER · DYNAMIC BACKGROUND · CRAVATAR`
- `Original illustration — not a screenshot`
- Invented mock content inside the drawing: `FIELD NOTES`, `NOTES · 5 MIN READ`, `Small systems, kept alive.`, `Notes on maintenance, quiet tooling, and the long life of small software.`, `WEATHER / 18° / Light rain / Weather-linked background`, `FROM THE NOTEBOOK / Keep the lights on.`, `snippet.php` and the PHP snippet, plus the mock nav (`Home · Archives · Photos`) and pagination marks.

## Suggested README embed

Both pairs share identical geometry, so nothing shifts when GitHub switches theme. `<picture>` is the most portable form:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.png">
  <img src="assets/banner-light.png" width="100%" alt="NYY — IT manager, hands-on builder, AI-assisted prototyping. Low-voltage, networks, desktops, and business systems.">
</picture>
```

Use the same pattern for the project preview, placed just above the Initial Plus NYY project card:

```html
<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/theme-preview-dark.png">
  <source media="(prefers-color-scheme: light)" srcset="assets/theme-preview-light.png">
  <img src="assets/theme-preview-light.png" width="100%" alt="Original illustration for Initial Plus NYY, a maintained Typecho theme continuation (Typecho 1.3.0, PHP 8.4, v3.7.6); stylized page mockup, not a screenshot.">
</picture>
</p>
<p align="center"><sub>Original illustration — not a screenshot.</sub></p>
```

Optional divider:

```html
<img src="assets/divider.svg" width="100%" alt="">
```

## Design notes

- **Palette.** Ink navy `#0B1219`, cyan `#66C8EE`, warm gold `#F1B960`, matching the brief and the palette of the SteamCompanion icon. Dark backdrops use `#0C151E → #090F15`; light backdrops use `#FCFDFD → #F1F4F6`. Where a hue carries small text on the light variants it is deepened (`#0A87B2` / `#076C90` for cyan-dark ink, `#B1741F` / `#9C6316` for gold-dark ink); the brighter cyan stays on large marks and illustration fills.
- **Type.** Local Windows system fonts only, rasterised into the PNGs and never redistributed: **Bahnschrift** (NYY wordmark), **Segoe UI** (roles, chips, copy), **Georgia** (theme masthead, mock headlines, quote) and **Consolas** (micro labels, spec strip, code). No webfont links.
- **Banner.** Left: overline, large `NYY.` wordmark, role line and breadth line. Right: an original "instrument dial" built around a two-tone geometric **N** (ink stems, cyan diagonal), a fine tick ring, one cyan arc and a single gold node. A faint dot matrix fades out behind the type, and a whisper of grain adds texture. Dark and light are the same layout with re-mapped colours.
- **Theme preview.** Left: editorial masthead, two-line description, three meta chips, a quiet spec strip and the honesty caption. Right: an illustrated browser-like window (not a screenshot) holding a weather-and-sea artwork that nods to the theme's dynamic backgrounds, a masthead/nav/weather/toggle header, an article card, a weather widget and a pull quote. A floating PHP code card overlaps the window's lower-left corner. **The two blog skins are cross-swapped for contrast:** the dark poster shows the paper skin with a dark code card; the light poster shows the midnight skin with a paper code card. That also mirrors the theme's white/dark skin toggle. Every post title, quote, weather value and code line in the drawing is fictional illustration content; the composition is deliberately drawn rather than captured.
- **Divider.** A 1 px fading hairline with a small cyan diamond and a tiny warm-gold dot. Mid-tone colours so it reads on both GitHub themes. Transparent background.
- **Contrast spot checks (WCAG relative-luminance ratio).** Banner: ink on dark ≈ 17:1, muted copy on dark ≈ 7.8:1; ink on light ≈ 18:1, muted copy on light ≈ 6.1:1. Theme poster: body copy ≈ 10.9:1 (dark) / 8.8:1 (light), muted ≈ 7.7:1 / 6.1:1, footnote ≈ 7.4:1 / 5.3:1, accent chip text ≈ 7.6:1 / 5.2:1. Inside the illustrated window, informational copy is ≈ 6.4:1 (paper body), ≈ 5.0:1 (paper muted), ≈ 8.8:1 (midnight body) and ≈ 5.7:1 (midnight muted). Tiny middot separators, the cyan/gold wordmark blocks and hairlines are decorative accents rather than text.

## About the theme — accuracy note

`Initial Plus NYY` is the maintained continuation (a derivative work, **not** the official upstream theme) of Initial Plus for Typecho. On-image facts follow the project's public README: Typecho 1.3.0, PHP 8.4, v3.7.6, a maintained continuation, weather-linked dynamic background and Cravatar support. The words **"Original illustration"** refer only to the artwork in this folder — not to the theme's authorship. See the theme repository's own README, NOTICE and LICENSE for upstream credits and licensing: <https://github.com/MCNYY117/Initial-Plus-NYY-Typecho-theme>.

## Ownership / 原创与归属

The artwork in this folder (four PNGs, the SVG divider and the generator code under `_source/`) was created originally for MCNYY117 (NYY); copyright © MCNYY117. No third-party images, icons, templates, screenshots or upstream theme assets are used. System fonts remain subject to their own licences; only rasterised glyphs are embedded in the PNGs.

## Rebuild

From `ProfileReadme/assets/`:

```powershell
python _source/generate_assets.py
```

Requirements: Windows with the standard fonts listed above, Python 3.14, Pillow 12+, numpy 2+. No network access is needed. `_source/make_banner.py` builds the two banners, `_source/make_previews.py` the two illustrations, `_source/render_lib.py` holds the shared drawing toolkit, and `_source/generate_assets.py` rebuilds everything including `divider.svg`.
