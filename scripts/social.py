#!/usr/bin/env python3
"""Render a 1280x640 social preview image for every repo (Settings > Social preview).

Needs rsvg-convert and the JetBrains Mono font, so it runs locally rather than in CI.

    python3 scripts/social.py --background arch-kde-rice=path/to/desktop.jpg
"""

from __future__ import annotations

import argparse
import base64
import subprocess
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from build_assets import BG, BORDER, DIM, FG, GREEN, MUTED
from tools import LANG_COLORS, STAGES, TOOLS, USER

ROOT = Path(__file__).resolve().parent.parent
FONT = "JetBrains Mono, DejaVu Sans Mono, monospace"
W, H, X = 1280, 640, 88
MAX_BYTES = 1_000_000  # GitHub's limit for social preview images


def t(x, y, s, size, fill, weight="normal", anchor="start", opacity=1):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}" opacity="{opacity}">{escape(s)}</text>')


def image_svg(tool, background: Path | None) -> str:
    label, _, color = STAGES[tool["stage"]]
    out = [f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    if background:
        mime = "image/png" if background.suffix == ".png" else "image/jpeg"
        data = base64.b64encode(background.read_bytes()).decode()
        # screenshot on the right, fading into the background under the text
        ix = 560
        out.append(f'<image href="data:{mime};base64,{data}" x="{ix}" y="0" width="{W - ix}" height="{H}" '
                   'preserveAspectRatio="xMinYMid slice"/>')
        out.append(
            '<defs><linearGradient id="fade" x1="0" x2="1">'
            f'<stop offset="0" stop-color="{BG}" stop-opacity="1"/>'
            f'<stop offset="0.45" stop-color="{BG}" stop-opacity="0.35"/>'
            f'<stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient></defs>'
        )
        out.append(f'<rect x="{ix}" width="{W - ix}" height="{H}" fill="url(#fade)"/>')
    else:
        out.append(
            '<defs><pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse">'
            '<circle cx="2" cy="2" r="1.6" fill="#161b22"/></pattern>'
            f'<radialGradient id="glow" cx="0.85" cy="0.2" r="0.7">'
            f'<stop offset="0" stop-color="{color}" stop-opacity="0.16"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>'
        )
        out.append(f'<rect width="{W}" height="{H}" fill="url(#dots)"/>')
        out.append(f'<rect width="{W}" height="{H}" fill="url(#glow)"/>')
        # the port number, huge and faint, as a backdrop
        out.append(t(W - 60, H - 70, str(tool["port"]), 300, "none", "800", "end")
                   .replace('fill="none"', f'fill="none" stroke="{color}" stroke-opacity="0.18" stroke-width="2"'))
    out.append(f'<rect width="12" height="{H}" fill="{color}"/>')

    out.append(t(X, 112, f'{USER} / {tool["repo"]}', 30, MUTED))
    name = tool["name"]
    text_w = 600 if background else W - 2 * X
    size = min(124, int(text_w / (len(name) * 0.6)))
    out.append(t(X - 4, 120 + size + 18, name, size, FG, "800"))

    y = 120 + size + 18 + 74
    for line in textwrap.wrap(tool["desc"], 32 if background else 54, break_on_hyphens=False):
        out.append(t(X, y, line, 32, "#c9d1d9"))
        y += 46

    cx, cy = X, y + 34
    for tag in tool["tags"]:
        w = len(tag) * 24 * 0.6 + 36
        out.append(f'<rect x="{cx}" y="{cy}" width="{w:.0f}" height="48" rx="12" fill="{color}" '
                   f'fill-opacity="0.12" stroke="{color}" stroke-opacity="0.55" stroke-width="1.5"/>')
        out.append(t(cx + 18, cy + 32, tag, 24, FG))
        cx += w + 14

    by = H - 56
    port = f'{tool["port"]}/tcp'
    out.append(t(X, by, port, 26, DIM))
    out.append(t(X + (len(port) + 1) * 26 * 0.6, by, "open", 26, GREEN))
    out.append(t(X + (len(port) + 6) * 26 * 0.6, by, f"· {label}", 26, color, "700"))
    lang = tool["lang"]
    lx = W - 64 - len(lang) * 26 * 0.6
    out.append(f'<circle cx="{lx - 20:.0f}" cy="{by - 9}" r="10" fill="{LANG_COLORS[lang]}"/>')
    out.append(t(lx, by, lang, 26, MUTED))
    out.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" fill="none" stroke="{BORDER}"/>')

    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'font-family="{FONT}">\n' + "\n".join(out) + "\n</svg>\n")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=str(ROOT / "build" / "social"))
    ap.add_argument("--background", action="append", default=[], metavar="REPO=IMAGE",
                    help="use a screenshot as the background for one repo")
    args = ap.parse_args()
    backgrounds = dict(b.split("=", 1) for b in args.background)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for tool in TOOLS:
        bg = Path(backgrounds[tool["repo"]]) if tool["repo"] in backgrounds else None
        svg_path = out / f'{tool["repo"]}.svg'
        png_path = out / f'{tool["repo"]}.png'
        svg_path.write_text(image_svg(tool, bg))
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), str(svg_path), "-o", str(png_path)], check=True)
        final = png_path
        if png_path.stat().st_size > MAX_BYTES:
            from PIL import Image

            final = png_path.with_suffix(".jpg")
            Image.open(png_path).convert("RGB").save(final, quality=90, optimize=True)
            png_path.unlink()
        print(f"{final.name}: {final.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
