#!/usr/bin/env python3
"""Draw recent GitHub contributions as a port scan readout: one port per day. A beam sweeps
across, and every day with activity spikes up like a signal hit; quiet days stay a flat tick.

Standard library only. Runs daily in .github/workflows/scan.yml.

    GITHUB_TOKEN=... python3 scripts/scan.py --out dist/scan.svg
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

from build_assets import BG, BORDER, CW, DIM, GREEN, MUTED, REDUCED_MOTION, svg, txt
from tools import USER

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""

TICK = "#21262d"
LEVELS = {
    "FIRST_QUARTILE": "#26a641",
    "SECOND_QUARTILE": "#2ea043",
    "THIRD_QUARTILE": "#3fb950",
    "FOURTH_QUARTILE": "#56d364",
}
FLASH = "#aff5b4"


def fetch(login: str, token: str) -> list[dict]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "profile-scan"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [day for w in weeks for day in w["contributionDays"]]


def render(days: list[dict], ndays: int) -> str:
    days = days[-ndays:]
    W, pad = 840, 26
    step = max(4, int((W - 2 * pad - 40) // len(days)))
    gap = max(1, step // 4)
    bar = step - gap
    gw = len(days) * step - gap
    gx = (W - gw) / 2
    base = 150  # baseline y
    tall = 96  # tallest spike
    peak = max((d["contributionCount"] for d in days), default=0) or 1
    out, css = [], []
    out.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="HEIGHT" rx="12" fill="{BG}" stroke="{BORDER}"/>')

    out.append(txt(pad, 34, "$", 12.5, MUTED))
    out.append(txt(pad + 2 * 12.5 * CW, 34, f"nmap --scan-delay 24h -p 1-{len(days)} harel", 12.5, "#e6edf3"))
    out.append(txt(W - pad, 34, "port = day   spike = commits", 11.5, DIM, anchor="end"))

    # faint grid lines behind the spikes
    for frac in (0.25, 0.5, 0.75, 1.0):
        y = base - tall * frac
        out.append(f'<path d="M{gx:.1f} {y:.1f} H{gx + gw:.1f}" stroke="{TICK}" stroke-dasharray="2 4"/>')

    # the sweep: beam crosses in `sweep` seconds, every `cycle` seconds
    start, sweep, cycle = 0.6, 3.4, 10.0
    span = gw + 80
    last_month = None
    for i, day in enumerate(days):
        x = gx + i * step
        date = dt.date.fromisoformat(day["date"])
        if date.day == 1 or (last_month is None and date.day <= 3):
            out.append(f'<path d="M{x + 1:.1f} {base + 6} v5" stroke="{DIM}"/>')
            out.append(txt(x, base + 26, date.strftime("%b"), 10.5, DIM))
            last_month = date.month
        count = day["contributionCount"]
        if not count:
            out.append(f'<rect x="{x:.1f}" y="{base - 2}" width="{bar}" height="2" fill="{TICK}"/>')
            continue
        h = 10 + (tall - 10) * math.log1p(count) / math.log1p(peak)
        lit = start + (x + bar - (gx - 40)) / span * sweep
        color = LEVELS.get(day["contributionLevel"], GREEN)
        out.append(
            f'<rect class="s" style="animation-delay:{lit:.2f}s" x="{x:.1f}" y="{base - h:.1f}" '
            f'width="{bar}" height="{h:.1f}" rx="1" fill="{color}"/>'
        )
        out.append(f'<rect class="s" style="animation-delay:{lit:.2f}s" x="{x - 1:.1f}" y="{base - h - 3:.1f}" '
                   f'width="{bar + 2}" height="2" rx="1" fill="{FLASH}" opacity="0.85"/>')

    # baseline and "now" cursor
    out.append(f'<path d="M{gx:.1f} {base + 1} H{gx + gw:.1f}" stroke="{BORDER}"/>')
    nx = gx + gw + 6
    out.append(f'<rect class="now" x="{nx:.1f}" y="{base - 12}" width="6" height="12" fill="{GREEN}"/>')

    out.append(
        '<defs><linearGradient id="beam" x1="0" x2="1">'
        f'<stop offset="0" stop-color="{GREEN}" stop-opacity="0"/>'
        f'<stop offset="0.9" stop-color="{GREEN}" stop-opacity="0.18"/>'
        f'<stop offset="1" stop-color="{FLASH}" stop-opacity="0.9"/></linearGradient></defs>'
    )
    out.append(f'<rect class="beam" x="{gx - 40:.1f}" y="{base - tall - 8}" width="40" height="{tall + 10}" fill="url(#beam)"/>')
    move = sweep / cycle * 100
    css.append(
        f".beam{{opacity:0;animation:sweep {cycle}s linear {start}s infinite}}"
        f"@keyframes sweep{{0%{{transform:translateX(0);opacity:1}}"
        f"{move:.1f}%{{transform:translateX({span:.0f}px);opacity:1}}"
        f"{move + 0.1:.1f}%,100%{{transform:translateX({span:.0f}px);opacity:0}}}}"
        ".s{transform-box:fill-box;transform-origin:50% 100%;transform:scaleY(0);"
        "animation:rise .7s cubic-bezier(.2,.9,.3,1.25) forwards}"
        "@keyframes rise{to{transform:scaleY(1)}}"
        ".now{animation:blink 1.06s steps(1) infinite}@keyframes blink{50%{opacity:0}}"
        "@media (prefers-reduced-motion: reduce){.s,.now,.beam{animation:none!important}"
        ".s{transform:none}.beam{display:none}}"
    )

    fy = base + 58
    out.append(txt(pad, fy, f"Nmap done: 1 IP address (1 host up) scanned in {len(days)} days", 11.5, DIM))
    H = fy + 22
    out[0] = out[0].replace("HEIGHT", str(H - 1))
    label = f"Contributions over the last {len(days)} days, drawn as a port scan: each spike is a day with commits."
    return svg(W, H, "\n".join(out), "".join(css) + REDUCED_MOTION, label)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--login", default=os.environ.get("PROFILE_LOGIN", USER))
    ap.add_argument("--days", type=int, default=91, help="how many recent days to show (default: 13 weeks)")
    ap.add_argument("--out", default="dist/scan.svg")
    args = ap.parse_args()
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN (any token works: the data is public).")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(fetch(args.login, token), args.days))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
