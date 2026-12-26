"""The projects shown on the profile. Edit here, then run build_assets.py."""

USER = "harelhz"

INTRO = "Building open-source security tools for both red and blue."
HEADLINE = "Open-source security tools"
SUBTITLE = "AI agent security · exploit research · phishing triage · OSINT · browser privacy"

# short: the one line on the profile card.
# area, desc, detail, lang, license: used by social.py for each repo's social preview image.
TOOLS = [
    dict(name="adpath", repo="adpath", area="Offensive", lang="Python", license="MIT",
         short="AD attack paths and the fewest fixes to close them",
         desc="Active Directory attack path analyzer with min-cut remediation.",
         detail="Imports SharpHound, ranks routes to Domain Admin by ATT&CK technique, and computes the fewest fixes that close them all."),
    dict(name="deputy", repo="deputy", area="AI security", lang="Python", license="MIT",
         short="Security scanner for MCP servers and AI agents",
         desc="Security scanner for MCP servers and the AI agents that load them.",
         detail="Finds tool poisoning, cross-server attack paths and rug pulls. Maps to OWASP LLM Top 10 and MITRE ATLAS."),
    dict(name="pwnradar", repo="pwnradar", area="Offensive", lang="Rust", license="MIT",
         short="Finds every open port, what runs on it and the exploits that fit",
         desc="Every open port, what runs on it, and the best way in.",
         detail="Scans all 65,535 TCP ports and ranks matching exploits from Exploit-DB, Metasploit and GitHub."),
    dict(name="claude-red-team", repo="claude-red-team", area="AI security", lang="Markdown", license="MIT",
         short="Scope-gated Claude Code skills for authorized pentesting",
         desc="Scope-gated Claude Code skills for authorized pentesting.",
         detail="Checks a written scope before touching a target, logs every command and turns the notes into a report."),
    dict(name="dayag", repo="dayag", area="Detection", lang="Python", license="MIT",
         short="Phishing email analyzer for SOC triage",
         desc="Phishing email analyzer for SOC triage.",
         detail="70 detection rules mapped to MITRE ATT&CK. Catches forged auth headers and lookalike domains."),
    dict(name="pulsehunt", repo="pulsehunt", area="Detection", lang="Python", license="MIT",
         short="Finds malware beacons in network captures by their timing",
         desc="Finds malware by its heartbeat.",
         detail="Explainable C2 beacon detection in pcap files, tested on real botnet traffic."),
    dict(name="webprobe", repo="webprobe", area="Offensive", lang="Python", license="MIT",
         short="Non-destructive web app security scanner",
         desc="Non-destructive web application security scanner.",
         detail="Async engine with soft-404 fingerprinting and baseline diffing to keep false positives down."),
    dict(name="avatartrace", repo="avatartrace", area="OSINT", lang="Python", license="MIT",
         short="Finds accounts reusing a profile picture",
         desc="Finds the accounts that reuse a profile picture.",
         detail="Reverse-image discovery, then local hash and face verification. Checks usernames across 68 platforms."),
    dict(name="echoscope", repo="echoscope", area="OSINT", lang="Python", license="Apache-2.0",
         short="Detects coordinated campaigns on Telegram",
         desc="Detects coordinated influence campaigns on Telegram.",
         detail="Near-duplicate text and image matching, burst detection and network analysis."),
    dict(name="shomer", repo="shomer", area="Privacy", lang="TypeScript", license="GPL-3.0",
         short="Privacy extension for Chrome and Firefox",
         desc="Privacy extension for Chrome and Firefox.",
         detail="Compiles about 156,000 filters into native Manifest V3 rules. Learns trackers, blocks fingerprinting."),
    dict(name="sock-puppet generator", repo="israeli-sock-puppet-generator", area="OSINT", lang="HTML", license="MIT",
         short="Consistent research personas for OSINT",
         desc="Consistent Israeli research personas for OSINT investigations.",
         detail="Names, service history, education and calendar that fit together. Runs offline in a single HTML file."),
]

EXTRA = dict(name="arch-kde-rice", repo="arch-kde-rice", area="Desktop", lang="GLSL", license="MIT",
             desc="My Arch Linux + KDE Plasma 6 desktop.",
             detail="Ghostty, Starship, kinetic KWin effects and a one-command installer.")
