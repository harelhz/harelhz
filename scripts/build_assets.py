#!/usr/bin/env python3
"""Draw the project cards (a light and a dark version of each) and write README.md.

    python3 scripts/build_assets.py
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

from tools import EXTRA, FOCUS, HEADLINE, LANG_COLORS, TOOLS, USER

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT = '-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'

# GitHub's own colours, so the cards sit on the page like native UI.
THEMES = {
    "light": dict(bg="#ffffff", border="#d1d9e0", fg="#1f2328", text="#31363c", muted="#59636e"),
    "dark": dict(bg="#0d1117", border="#3d444d", fg="#f0f6fc", text="#d1d7e0", muted="#9198a1"),
}

W, PAD = 420, 22
NAME, DESC, DETAIL, META = 18, 14, 12.5, 12
DESC_LH, DETAIL_LH = 20, 18
MAX_DESC, MAX_DETAIL = 2, 2

# Rough advance widths (in em) for a Helvetica-like sans, used only to wrap lines safely.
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


def t(x, y, s, size, fill, weight=400, anchor="start"):
    return (f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}">{escape(s)}</text>')


def card(tool: dict, theme: str) -> str:
    c = THEMES[theme]
    inner = W - 2 * PAD
    desc = wrap(tool["desc"], DESC, inner)
    detail = wrap(tool["detail"], DETAIL, inner)
    if len(desc) > MAX_DESC or len(detail) > MAX_DETAIL:
        raise SystemExit(f'{tool["name"]}: text too long (desc {len(desc)} lines, detail {len(detail)} lines)')

    # text flows top-down; the language line sits at the bottom, so every card has the same height
    y_name = PAD + NAME
    y_desc = y_name + 30
    y_detail = y_desc + (len(desc) - 1) * DESC_LH + 26
    y_meta = y_name + 30 + (MAX_DESC - 1) * DESC_LH + 26 + (MAX_DETAIL - 1) * DETAIL_LH + 34
    H = y_meta + PAD - 4

    out = [f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{c["bg"]}" stroke="{c["border"]}"/>']
    out.append(t(PAD, y_name, tool["name"], NAME, c["fg"], 600))
    out.append(t(W - PAD, y_name - 2, tool["area"], META, c["muted"], 400, "end"))
    for i, line in enumerate(desc):
        out.append(t(PAD, y_desc + i * DESC_LH, line, DESC, c["text"]))
    for i, line in enumerate(detail):
        out.append(t(PAD, y_detail + i * DETAIL_LH, line, DETAIL, c["muted"]))
    out.append(f'<circle cx="{PAD + 5}" cy="{y_meta - 4}" r="5" fill="{LANG_COLORS[tool["lang"]]}"/>')
    out.append(t(PAD + 16, y_meta, f'{tool["lang"]}   ·   {tool["license"]}', META, c["muted"]))

    # 12px of transparent space under each card keeps the grid rows apart
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H + 12}" viewBox="0 0 {W} {H + 12}" '
        f'role="img" aria-label="{escape(tool["name"])}: {escape(tool["desc"])}" font-family=\'{FONT}\'>\n'
        + "\n".join(out) + "\n</svg>\n"
    )


def picture(name: str, alt: str, width: str) -> str:
    return (
        f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/cards/{name}-dark.svg">'
        f'<img src="assets/cards/{name}-light.svg" width="{width}" alt="{escape(alt, {chr(34): "&quot;"})}"></picture>'
    )


def readme() -> str:
    L = [f"### {HEADLINE}", "", FOCUS, "", "<p>"]
    for tool in TOOLS:
        alt = f'{tool["name"]}: {tool["desc"]} {tool["detail"]}'
        L.append(f'  <a href="https://github.com/{USER}/{tool["repo"]}">{picture(tool["repo"], alt, "49%")}</a>')
    L += [
        "</p>",
        "",
        f'<sub>Also: <a href="https://github.com/{USER}/{EXTRA["repo"]}">{EXTRA["name"]}</a>, '
        f'{EXTRA["desc"][0].lower()}{EXTRA["desc"][1:]}</sub>',
    ]
    return "\n".join(L) + "\n"


def main() -> None:
    cards = ASSETS / "cards"
    cards.mkdir(parents=True, exist_ok=True)
    for old in cards.glob("*.svg"):
        old.unlink()
    for tool in TOOLS:
        for theme in THEMES:
            (cards / f'{tool["repo"]}-{theme}.svg').write_text(card(tool, theme))
    (ROOT / "README.md").write_text(readme())
    print(f"wrote README.md and {len(TOOLS) * len(THEMES)} cards")


if __name__ == "__main__":
    main()
