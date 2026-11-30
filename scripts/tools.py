"""The projects shown on the profile. Edit here, then run build_assets.py."""

USER = "harelhz"

HEADLINE = "Open-source security tools"
FOCUS = "AI agent security · exploit research · phishing triage · OSINT · browser privacy"

LANG_COLORS = {"Python": "#3572A5", "TypeScript": "#3178c6", "HTML": "#e34c26", "GLSL": "#5686a5"}

# desc: what it is (<= 2 short lines). detail: the concrete, checkable facts (<= 2 lines).
TOOLS = [
    dict(name="deputy", repo="deputy", area="AI security", lang="Python", license="MIT",
         desc="Security scanner for MCP servers and the AI agents that load them.",
         detail="Finds tool poisoning, cross-server attack paths and rug pulls. Findings map to OWASP LLM Top 10 and MITRE ATLAS."),
    dict(name="sploitscout", repo="sploitscout", area="Offensive", lang="Python", license="MIT",
         desc="Turns an nmap scan into ranked, version-matched public exploits.",
         detail="Searches Exploit-DB, Metasploit and GitHub PoCs, and resolves version ranges like < 5.13 or 5.12.x."),
    dict(name="dayag", repo="dayag", area="Detection", lang="Python", license="MIT",
         desc="Phishing email analyzer for SOC triage.",
         detail="70 detection rules mapped to MITRE ATT&CK. Catches forged auth headers and lookalike domains."),
    dict(name="webprobe", repo="webprobe", area="Offensive", lang="Python", license="MIT",
         desc="Non-destructive web application security scanner.",
         detail="Async engine with soft-404 fingerprinting and baseline diffing to keep false positives down."),
    dict(name="avatartrace", repo="avatartrace", area="OSINT", lang="Python", license="MIT",
         desc="Finds the accounts that reuse a profile picture.",
         detail="Reverse-image discovery, then local hash and face verification. Checks usernames across 68 platforms."),
    dict(name="echoscope", repo="echoscope", area="OSINT", lang="Python", license="Apache-2.0",
         desc="Detects coordinated influence campaigns on Telegram.",
         detail="Near-duplicate text and image matching, burst detection and network analysis."),
    dict(name="shomer", repo="shomer", area="Privacy", lang="TypeScript", license="GPL-3.0",
         desc="Privacy extension for Chrome and Firefox.",
         detail="Compiles about 156,000 filters into native Manifest V3 rules. Learns trackers, blocks fingerprinting."),
    dict(name="sock-puppet generator", repo="israeli-sock-puppet-generator", area="OSINT", lang="HTML", license="MIT",
         desc="Consistent Israeli research personas for OSINT investigations.",
         detail="Names, service history, education and calendar that fit together. Runs offline in a single HTML file."),
]

EXTRA = dict(name="arch-kde-rice", repo="arch-kde-rice", area="Desktop", lang="GLSL", license="MIT",
             desc="My Arch Linux + KDE Plasma 6 desktop.",
             detail="Ghostty, Starship, kinetic KWin effects and a one-command installer.")
