#!/usr/bin/env python3
"""Write README.md as a plain list of the projects in tools.py.

    python3 scripts/build_assets.py
"""

from __future__ import annotations

from pathlib import Path

from tools import HEADLINE, INTRO, SUBTITLE, TOOLS, USER

ROOT = Path(__file__).resolve().parent.parent

# Rough advance widths (in em) for a Helvetica-like sans. social.py uses wrap() to break lines.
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


def readme() -> str:
    L = [INTRO, "", f"### {HEADLINE}", "", SUBTITLE, ""]
    for tool in TOOLS:
        L.append(f'- **[{tool["name"]}](https://github.com/{USER}/{tool["repo"]})**: {tool["short"]}')
    return "\n".join(L) + "\n"


def main() -> None:
    (ROOT / "README.md").write_text(readme())
    print(f"wrote README.md with {len(TOOLS)} projects")


if __name__ == "__main__":
    main()
