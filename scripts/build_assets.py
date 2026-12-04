#!/usr/bin/env python3
"""Draw the header and the project cards (dark) and write README.md.

    python3 scripts/build_assets.py
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from tools import HEADLINE, SUBTITLE, TOOLS, USER

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT = '-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'

# GitHub's dark colours
BG, BORDER, FG, MUTED = "#0d1117", "#3d444d", "#f0f6fc", "#9198a1"

# Every image carries GAP units of empty space on its right and bottom, so two cards at 50% sit
# side by side with a gap between them and the header box lines up with the card grid.
CW, CH, GAP = 420, 84, 12          # card box
HW, HH = 2 * CW + GAP, 104         # header box spans both columns
PAD = 22

# Rough advance widths (in em) for a Helvetica-like sans, used only to check that text fits.
_NARROW = set("ijlt.,:;'|!()[]/ ")
_WIDE = set("mwMW@%")


def text_width(s: str, size: float) -> float:
    em = 0.0
    for ch in s:
        if ch in _NARROW:
            em += 0.30
        elif ch in _WIDE:
            em += 0.85
        elif ch.isupper() or ch.isdigit():
            em += 0.64
        else:
            em += 0.54
    return em * size


def wrap(s: str, size: float, width: float) -> list[str]:
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if text_width(trial, size) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fits(s: str, size: float, width: float, what: str) -> None:
    # the estimate runs narrow for some fonts, so keep 10% in reserve
    if text_width(s, size) > width * 0.9:
        raise SystemExit(f"{what}: {s!r} is too long for one line")


def text(x, y, s, size, fill, weight=400):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" font-weight="{weight}" fill="{fill}">{escape(s)}</text>'


def svg(w, h, label, body) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w + GAP}" height="{h + GAP}" '
            f'viewBox="0 0 {w + GAP} {h + GAP}" role="img" aria-label="{escape(label)}" font-family=\'{FONT}\'>\n'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="8" fill="{BG}" stroke="{BORDER}"/>\n'
            + "\n".join(body) + "\n</svg>\n")


def header() -> str:
    x = PAD  # same left edge as the card text
    fits(HEADLINE, 26, HW - 2 * x, "headline")
    fits(SUBTITLE, 15, HW - 2 * x, "subtitle")
    return svg(HW, HH, f"{HEADLINE}. {SUBTITLE}", [
        text(x, 50, HEADLINE, 26, FG, 600),
        text(x, 78, SUBTITLE, 15, MUTED),
    ])


def card(tool: dict) -> str:
    fits(tool["name"], 16, CW - 2 * PAD, tool["name"])
    fits(tool["short"], 14, CW - 2 * PAD, tool["name"])
    return svg(CW, CH, f'{tool["name"]}: {tool["short"]}', [
        text(PAD, 36, tool["name"], 16, FG, 600),
        text(PAD, 61, tool["short"], 14, MUTED),
    ])


def readme() -> str:
    def img(src, width, alt):
        return f'<img src="{src}" width="{width}" alt="{escape(alt, {chr(34): "&quot;"})}"'

    # No whitespace between the images: every line break falls inside a tag, so the cards pair up
    # exactly at 50% and line up under the header.
    L = ["<p", "  >" + img("assets/header.svg", "100%", f"{HEADLINE}. {SUBTITLE}")]
    for tool in TOOLS:
        alt = f'{tool["name"]}: {tool["short"]}'
        L.append(f'  ><a href="https://github.com/{USER}/{tool["repo"]}">'
                 f'{img("assets/cards/" + tool["repo"] + ".svg", "50%", alt)}></a')
    L.append("></p>")
    return "\n".join(L) + "\n"


def main() -> None:
    cards = ASSETS / "cards"
    cards.mkdir(parents=True, exist_ok=True)
    for old in [*cards.glob("*.svg"), *ASSETS.glob("header*.svg")]:
        old.unlink()
    (ASSETS / "header.svg").write_text(header())
    for tool in TOOLS:
        (cards / f'{tool["repo"]}.svg').write_text(card(tool))
    (ROOT / "README.md").write_text(readme())
    print(f"wrote README.md, the header and {len(TOOLS)} cards")


if __name__ == "__main__":
    main()
