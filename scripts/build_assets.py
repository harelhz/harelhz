#!/usr/bin/env python3
"""Draw the profile's static graphics (header scan, coverage map, tool cards) and write README.md.

Everything is plain SVG with CSS animation, so it renders inside GitHub's <img> sandbox.
Monospace text uses textLength, so columns line up whatever font the viewer's system has.

    python3 scripts/build_assets.py
"""

from __future__ import annotations

import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

from tools import LANG_COLORS, STAGES, TOOLS, USER

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FONT = (
    'ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"JetBrains Mono",'
    '"DejaVu Sans Mono","Liberation Mono",monospace'
)
CW = 0.6  # monospace advance, in em

BG = "#0b0f14"
BORDER = "#30363d"
FG = "#e6edf3"
TEXT = "#c9d1d9"
MUTED = "#8b949e"
DIM = "#6e7681"
GREEN = "#3fb950"
BLUE = "#58a6ff"

REDUCED_MOTION = """
@media (prefers-reduced-motion: reduce) {
  .r { opacity: 1 !important; animation: none !important; }
  .typer, .tcur { display: none; }
  .move { animation: none !important; opacity: 0 !important; }
}"""


def txt(x, y, s, size, fill, weight=None, anchor=None, cls=None, extra=""):
    """Monospace text whose width is pinned to len(s) * 0.6em."""
    attrs = [f'x="{x:g}"', f'y="{y:g}"', f'font-size="{size:g}"', f'fill="{fill}"']
    if s:
        attrs.append(f'textLength="{len(s) * size * CW:.1f}" lengthAdjust="spacingAndGlyphs"')
    if weight:
        attrs.append(f'font-weight="{weight}"')
    if anchor:
        attrs.append(f'text-anchor="{anchor}"')
    if cls:
        attrs.append(f'class="{cls}"')
    if extra:
        attrs.append(extra)
    return f'<text {" ".join(attrs)}>{escape(s)}</text>'


def svg(w, h, body, style="", label=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}" font-family=\'{FONT}\'>\n'
        f"<style>{style}</style>\n{body}\n</svg>\n"
    )


def stage_color(tool):
    return STAGES[tool["stage"]][2]


# ---------------------------------------------------------------- header: nmap scan
def header():
    W, pad, size, lh = 840, 26, 14, 23
    cw = size * CW
    top = 40 + 34
    out, css = [], []

    def at(col):
        return pad + col * cw

    # window chrome
    out.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="HEIGHT" rx="12" fill="{BG}" stroke="{BORDER}"/>')
    out.append(f'<path d="M1 40 H{W - 1}" stroke="{BORDER}"/>')
    for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
        out.append(f'<circle cx="{22 + i * 20}" cy="20.5" r="6" fill="{c}"/>')
    out.append(txt(W / 2, 25, "harel@127.0.0.1: ~", 12, DIM, anchor="middle"))

    def prompt(y, cls=""):
        return [
            txt(at(0), y, "harel@127.0.0.1", size, GREEN, weight="bold", cls=cls),
            txt(at(16), y, "~", size, BLUE, weight="bold", cls=cls),
            txt(at(18), y, "$", size, TEXT, cls=cls),
        ]

    # line 0: the typed command
    cmd = "nmap -sV --open harel"
    y = top
    out += prompt(y)
    out.append(txt(at(20), y, cmd, size, FG))
    t0, per = 0.5, 0.065
    typing = len(cmd) * per
    # a background-coloured cover slides right one character at a time, uncovering the command
    out.append(
        f'<rect class="typer" x="{at(20) - 1:.1f}" y="{y - size:.1f}" width="{len(cmd) * cw + 4:.1f}" '
        f'height="{lh}" fill="{BG}"/>'
    )
    out.append(f'<rect class="tcur" x="{at(20):.1f}" y="{y - size + 1:.1f}" width="{cw:.1f}" height="{size + 3}" fill="{TEXT}"/>')
    css.append(
        f".typer{{animation:type {typing:.2f}s steps({len(cmd)}) {t0}s forwards}}"
        f".tcur{{animation:type {typing:.2f}s steps({len(cmd)}) {t0}s forwards, gone 0s {t0 + typing + 0.25:.2f}s forwards}}"
        f"@keyframes type{{to{{transform:translateX({len(cmd) * cw:.1f}px)}}}}"
        "@keyframes gone{to{opacity:0}}"
    )

    t = t0 + typing + 0.45
    lines = []  # (delay, [segments]) ; segment = (col, text, color, weight)
    lines.append((t, [(0, "Starting Nmap 7.95 ( https://nmap.org )", DIM, None)]))
    lines.append((t + 0.5, [(0, "Nmap scan report for harel (127.0.0.1)", TEXT, None)]))
    lines.append((t + 0.6, [(0, "Host is up (0.00042s latency).", DIM, None)]))
    lines.append((t + 0.6, []))
    t += 0.95
    cols = (0, 11, 18, 33)
    lines.append((t, [(cols[0], "PORT", MUTED, "bold"), (cols[1], "STATE", MUTED, "bold"),
                      (cols[2], "SERVICE", MUTED, "bold"), (cols[3], "VERSION", MUTED, "bold")]))
    for i, tool in enumerate(sorted(TOOLS, key=lambda d: d["port"])):
        t += 0.22
        lines.append((t, [
            (cols[0], f'{tool["port"]}/tcp', TEXT, None),
            (cols[1], "open", GREEN, None),
            (cols[2], tool["name"], stage_color(tool), "bold"),
            (cols[3], tool["blurb"], MUTED, None),
        ]))
    t += 0.3
    lines.append((t, []))
    t += 0.35
    lines.append((t, [(0, f"Nmap done: 1 IP address (1 host up) scanned in {t:.2f} seconds", DIM, None)]))

    for n, (delay, segs) in enumerate(lines, start=1):
        y = top + n * lh
        cls = f"r d{n}"
        css.append(f".d{n}{{animation:show 0s {delay:.2f}s forwards}}")
        for col, s, color, weight in segs:
            out.append(txt(at(col), y, s, size, color, weight=weight, cls=cls))

    # final prompt + blinking cursor
    n = len(lines) + 1
    y = top + n * lh
    t += 0.4
    css.append(f".d{n}{{animation:show 0s {t:.2f}s forwards}}")
    css.append(f".cur{{animation:show 0s {t:.2f}s forwards, blink 1.06s steps(1) {t:.2f}s infinite}}")
    out += prompt(y, cls=f"r d{n}")
    out.append(f'<rect class="r cur" x="{at(20):.1f}" y="{y - size + 1:.1f}" width="{cw:.1f}" height="{size + 3}" fill="{TEXT}"/>')

    H = y + 26
    out[0] = out[0].replace("HEIGHT", str(H - 1))
    css.insert(0, ".r{opacity:0}@keyframes show{to{opacity:1}}@keyframes blink{50%{opacity:0}}")
    label = "Terminal running nmap against harel. Open ports: " + ", ".join(
        f'{d["port"]} {d["name"]} ({d["blurb"]})' for d in sorted(TOOLS, key=lambda d: d["port"])
    )
    return svg(W, H, "\n".join(out), "".join(css) + REDUCED_MOTION, label)


# ---------------------------------------------------------------- coverage map
def coverage_map():
    W, pad = 840, 26
    stages = [k for k in STAGES if k != "off"]
    colw = (W - 2 * pad) / len(stages)
    cx = [pad + colw * (i + 0.5) for i in range(len(stages))]
    track_y = 74
    out, css = [], []
    out.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="HEIGHT" rx="12" fill="{BG}" stroke="{BORDER}"/>')
    out.append(txt(pad, 32, "// coverage", 12, DIM))
    # offense -> defense scale, red to green, matching the stage colours
    sx1 = W - pad - 7 * 12 * CW
    sx0 = sx1 - 150
    out.append(
        '<defs><linearGradient id="od" x1="0" x2="1">'
        f'<stop offset="0" stop-color="{STAGES["exploit"][2]}"/>'
        f'<stop offset="0.5" stop-color="{STAGES["ai"][2]}"/>'
        f'<stop offset="1" stop-color="{STAGES["protect"][2]}"/></linearGradient></defs>'
    )
    out.append(txt(sx0 - 10, 32, "offense", 12, STAGES["exploit"][2], anchor="end"))
    out.append(f'<rect x="{sx0:.1f}" y="27" width="150" height="2" rx="1" fill="url(#od)" opacity="0.8"/>')
    out.append(txt(sx1 + 10, 32, "defense", 12, STAGES["protect"][2]))

    # track + arrows between stage nodes
    out.append(f'<path d="M{cx[0]:.1f} {track_y} H{cx[-1]:.1f}" stroke="{BORDER}" stroke-width="2"/>')
    for a, b in zip(cx, cx[1:]):
        m = (a + b) / 2
        out.append(f'<path d="M{m - 4:.1f} {track_y - 5} L{m + 3:.1f} {track_y} L{m - 4:.1f} {track_y + 5}" '
                   f'fill="none" stroke="{DIM}" stroke-width="1.6"/>')

    # a packet that travels the whole chain
    dist = cx[-1] - cx[0]
    out.append(
        f'<g class="move"><circle cx="{cx[0]:.1f}" cy="{track_y}" r="9" fill="{FG}" opacity="0.12"/>'
        f'<circle cx="{cx[0]:.1f}" cy="{track_y}" r="3.5" fill="{FG}"/></g>'
    )
    css.append(
        f".move{{animation:travel 4.8s cubic-bezier(.45,.05,.55,.95) 0.6s infinite;opacity:0}}"
        f"@keyframes travel{{0%{{transform:translateX(0);opacity:0}}6%{{opacity:1}}"
        f"94%{{opacity:1}}100%{{transform:translateX({dist:.1f}px);opacity:0}}}}"
    )

    bottom = 0
    for i, key in enumerate(stages):
        label, tagline, color = STAGES[key]
        x = cx[i]
        out.append(f'<circle cx="{x:.1f}" cy="{track_y}" r="11" fill="{color}" opacity="0.16"/>')
        out.append(f'<circle cx="{x:.1f}" cy="{track_y}" r="5.5" fill="{color}"/>')
        num = f"{i + 1:02d}"
        full = f"{num} {label}"
        w = len(full) * 13 * CW
        x0 = x - w / 2
        out.append(txt(x0, 116, num, 13, DIM, weight="bold"))
        out.append(txt(x0 + 3 * 13 * CW, 116, label, 13, color, weight="bold"))
        out.append(txt(x, 136, tagline, 11.5, MUTED, anchor="middle"))
        y = 154
        for tool in [d for d in TOOLS if d["stage"] == key]:
            name = tool["name"]
            cw_ = 12.5 * CW
            bw = len(name) * cw_ + 26
            out.append(
                f'<rect x="{x - bw / 2:.1f}" y="{y}" width="{bw:.1f}" height="28" rx="7" '
                f'fill="{color}" fill-opacity="0.10" stroke="{color}" stroke-opacity="0.45"/>'
            )
            out.append(txt(x, y + 18.5, name, 12.5, FG, anchor="middle"))
            y += 36
        bottom = max(bottom, y)

    H = bottom + 12
    out[0] = out[0].replace("HEIGHT", str(H - 1))
    label = "Coverage map. " + "; ".join(
        f'{STAGES[k][0]}: ' + ", ".join(d["name"] for d in TOOLS if d["stage"] == k) for k in stages
    )
    return svg(W, H, "\n".join(out), "".join(css) + REDUCED_MOTION, label)


# ---------------------------------------------------------------- tool cards
def card(tool):
    W, H, pad = 420, 168, 24
    label, _, color = STAGES[tool["stage"]]
    out = []
    out.append(f'<clipPath id="c"><rect x="0" y="0" width="{W}" height="{H}" rx="12"/></clipPath>')
    out.append(f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>'
               f'<rect width="4" height="{H}" fill="{color}"/></g>')
    out.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="none" stroke="{BORDER}"/>')

    port = f'{tool["port"]}/tcp'
    out.append(txt(pad, 32, port, 12, DIM))
    out.append(txt(pad + (len(port) + 1) * 12 * CW, 32, "open", 12, GREEN))
    out.append(txt(W - pad, 32, label, 11, color, weight="bold", anchor="end"))

    out.append(txt(pad, 66, tool["name"], 24, FG, weight="bold"))

    lines = textwrap.wrap(tool["desc"], 48, break_on_hyphens=False)
    if len(lines) > 2:
        raise SystemExit(f'{tool["name"]}: desc needs {len(lines)} lines at 48 chars, cards fit 2: {lines}')
    for i, line in enumerate(lines):
        out.append(txt(pad, 94 + i * 19, line, 12.5, MUTED))

    tags = " · ".join(tool["tags"])
    lang = tool["lang"]
    lx = W - pad - len(lang) * 11.5 * CW
    if pad + len(tags) * 11.5 * CW > lx - 28:
        raise SystemExit(f'{tool["name"]}: tags "{tags}" run into the language label')
    out.append(txt(pad, H - 22, tags, 11.5, DIM))
    out.append(f'<circle cx="{lx - 10:.1f}" cy="{H - 26}" r="5" fill="{LANG_COLORS[lang]}"/>')
    out.append(txt(lx, H - 22, lang, 11.5, MUTED))
    # 10px of transparent space under each card keeps the grid rows apart on GitHub
    return svg(W, H + 10, "\n".join(out), "", f'{tool["name"]}: {tool["desc"]}')


# ---------------------------------------------------------------- README
def readme():
    cards = [t for t in TOOLS if t["stage"] != "off"]
    off = [t for t in TOOLS if t["stage"] == "off"]
    ports = ", ".join(f'{t["port"]}/tcp {t["name"]}' for t in sorted(TOOLS, key=lambda t: t["port"]))
    stages = "; ".join(
        STAGES[k][0] + ": " + ", ".join(t["name"] for t in cards if t["stage"] == k) for k in STAGES if k != "off"
    )
    L = [
        '<p align="center">',
        f'  <img src="assets/header.svg" width="100%" alt="A terminal runs nmap against harel. '
        f'The open ports are the tools: {ports}.">',
        "</p>",
        "",
        '<p align="center">',
        f'  <img src="assets/map.svg" width="100%" alt="Coverage map from offense to defense. {stages}.">',
        "</p>",
        "",
        '<p align="center">',
    ]
    for t in cards:
        L.append(
            f'  <a href="https://github.com/{USER}/{t["repo"]}"><img src="assets/cards/{t["name"]}.svg" '
            f'width="49%" alt="{escape(t["name"] + ": " + t["desc"], {chr(34): "&quot;"})}"></a>'
        )
    L += [
        "</p>",
        "",
        '<p align="center">',
        f'  <img src="https://raw.githubusercontent.com/{USER}/{USER}/output/scan.svg" width="100%" '
        'alt="Contributions over the last 13 weeks, drawn as a port scan.">',
        "</p>",
    ]
    for t in off:
        L += [
            "",
            '<p align="center"><sub>',
            f'  <a href="https://github.com/{USER}/{t["repo"]}"><code>{t["port"]}/tcp open x11</code> '
            f"· my Arch + KDE Plasma 6 rice</a>",
            "</sub></p>",
        ]
    return "\n".join(L) + "\n"


def main():
    (ASSETS / "cards").mkdir(parents=True, exist_ok=True)
    (ASSETS / "header.svg").write_text(header())
    (ASSETS / "map.svg").write_text(coverage_map())
    for tool in TOOLS:
        if tool["stage"] != "off":
            (ASSETS / "cards" / f'{tool["name"]}.svg').write_text(card(tool))
    (ROOT / "README.md").write_text(readme())
    print("wrote README.md,", ", ".join(str(p.relative_to(ROOT)) for p in sorted(ASSETS.rglob("*.svg"))))


if __name__ == "__main__":
    main()
