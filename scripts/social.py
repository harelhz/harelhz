#!/usr/bin/env python3
"""Render a 1280x640 social preview image for every repo (Settings > Social preview).

Needs rsvg-convert and the Inter font, so it runs locally rather than in CI.

    python3 scripts/social.py --background arch-kde-rice=path/to/screenshot.png
"""

from __future__ import annotations

import argparse
import base64
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from build_assets import wrap
from tools import EXTRA, TOOLS, USER

ROOT = Path(__file__).resolve().parent.parent
FONT = "Inter, Noto Sans, Helvetica, Arial, sans-serif"
W, H, X = 1280, 640, 96
BG, BORDER, FG, TEXT, MUTED = "#0d1117", "#3d444d", "#f0f6fc", "#d1d7e0", "#9198a1"
MAX_BYTES = 1_000_000  # GitHub's limit for social preview images


def t(x, y, s, size, fill, weight=400, anchor="start", spacing=0):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" letter-spacing="{spacing}">{escape(s)}</text>')


def image_svg(tool: dict, background: Path | None) -> str:
    text_w = 620 if background else W - 2 * X
    out = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    if background:
        mime = "image/png" if background.suffix == ".png" else "image/jpeg"
        data = base64.b64encode(background.read_bytes()).decode()
        ix = 600
        out.append(f'<image href="data:{mime};base64,{data}" x="{ix}" y="0" width="{W - ix}" height="{H}" '
                   'preserveAspectRatio="xMinYMid slice"/>')
        out.append('<defs><linearGradient id="fade" x1="0" x2="1">'
                   f'<stop offset="0" stop-color="{BG}" stop-opacity="1"/>'
                   f'<stop offset="0.4" stop-color="{BG}" stop-opacity="0.3"/>'
                   f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient></defs>')
        out.append(f'<rect x="{ix}" width="{W - ix}" height="{H}" fill="url(#fade)"/>')

    out.append(t(X, 150, tool["area"].upper(), 22, MUTED, 600, spacing=2.5))
    size = 72 if background else (92 if len(tool["name"]) <= 14 else 76)
    out.append(t(X - 4, 150 + 24 + size, tool["name"], size, FG, 700, spacing=-2))

    y = 150 + 24 + size + 70
    for line in wrap(tool["desc"], 38, text_w):
        out.append(t(X, y, line, 38, TEXT, 500))
        y += 52
    y += 14
    for line in wrap(tool["detail"], 27, text_w):
        out.append(t(X, y, line, 27, MUTED))
        y += 40

    by = H - 72
    out.append(f'<path d="M{X} {by - 44} H{W - X}" stroke="{BORDER}"/>' if not background else "")
    out.append(t(X, by, f'github.com/{USER}/{tool["repo"]}', 24, MUTED))
    lang = f'{tool["lang"]}  ·  {tool["license"]}'
    if not background:
        out.append(t(W - X, by, lang, 24, MUTED, anchor="end"))

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}">\n' + "\n".join(o for o in out if o) + "\n</svg>\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(ROOT / "build" / "social"))
    ap.add_argument("--background", action="append", default=[], metavar="REPO=IMAGE",
                    help="use a screenshot on the right side for one repo")
    args = ap.parse_args()
    backgrounds = dict(b.split("=", 1) for b in args.background)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*"):
        old.unlink()
    for tool in [*TOOLS, EXTRA]:
        bg = Path(backgrounds[tool["repo"]]) if tool["repo"] in backgrounds else None
        svg_path, png_path = out / f'{tool["repo"]}.svg', out / f'{tool["repo"]}.png'
        svg_path.write_text(image_svg(tool, bg))
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path), "-o", str(png_path)], check=True)
        svg_path.unlink()
        final = png_path
        if png_path.stat().st_size > MAX_BYTES:
            from PIL import Image

            final = png_path.with_suffix(".jpg")
            Image.open(png_path).convert("RGB").save(final, quality=90, optimize=True)
            png_path.unlink()
        print(f"{final.name}: {final.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
