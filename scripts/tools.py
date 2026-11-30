"""The one list every profile graphic is drawn from. Edit here, then run build_assets.py."""

USER = "harelhz"

# Stage -> (label, tagline, color). Order is the order on the coverage map.
STAGES = {
    "osint": ("OSINT", "find the people", "#d2a8ff"),
    "exploit": ("EXPLOIT", "find the way in", "#ff7b72"),
    "ai": ("AI AGENTS", "hijack the agent", "#e3b341"),
    "detect": ("DETECT", "catch the phish", "#79c0ff"),
    "protect": ("PROTECT", "block the tracker", "#56d364"),
    "off": ("OFF-DUTY", "", "#8b949e"),
}

LANG_COLORS = {"Python": "#3572A5", "TypeScript": "#3178c6", "HTML": "#e34c26", "GLSL": "#5686a5"}

# port: the "open port" the tool listens on in the header scan (each one is a small joke).
# blurb: header VERSION column (<= 48 chars). desc: card text. tags: card footer.
TOOLS = [
    dict(name="deputy", repo="deputy", port=6274, stage="ai", lang="Python",
         blurb="MCP tool poisoning & agent attack paths",
         desc="Maps confused-deputy attack paths, tool poisoning and rug pulls across MCP servers.",
         tags=["SARIF", "OWASP LLM", "MITRE ATLAS"]),
    dict(name="sploitscout", repo="sploitscout", port=31337, stage="exploit", lang="Python",
         blurb="nmap -> exploits -> ranked",
         desc="Scans a target, then finds and ranks the public exploits for each exact service version.",
         tags=["Exploit-DB", "Metasploit", "GitHub PoCs"]),
    dict(name="dayag", repo="dayag", port=25, stage="detect", lang="Python",
         blurb="phishing triage: SPF/DKIM/DMARC, ATT&CK",
         desc="Phishing email analyzer for SOC triage: a verdict, the evidence behind it, and the IOCs.",
         tags=["70 rules", "ATT&CK", "STIX"]),
    dict(name="webprobe", repo="webprobe", port=443, stage="exploit", lang="Python",
         blurb="non-destructive web app scanner",
         desc="Async, non-destructive web application scanner, with a vulnerable practice lab built in.",
         tags=["TLS & headers", "XSS / SQLi", "reports"]),
    dict(name="avatartrace", repo="avatartrace", port=8080, stage="osint", lang="Python",
         blurb="who else uses this profile picture?",
         desc="One profile picture in, every account using it out. For catfish and impersonator hunting.",
         tags=["reverse image", "hash match", "face match"]),
    dict(name="echoscope", repo="echoscope", port=1984, stage="osint", lang="Python",
         blurb="coordinated influence campaigns on Telegram",
         desc="Detects coordinated influence campaigns: the same message, pushed by many channels at once.",
         tags=["near-duplicates", "bursts", "networks"]),
    dict(name="shomer", repo="shomer", port=80, stage="protect", lang="TypeScript",
         blurb="ads, trackers, fingerprinting: blocked",
         desc="Blocks ads, learns new trackers, defeats fingerprinting and rejects cookie banners.",
         tags=["Chrome", "Firefox", "Manifest V3"]),
    dict(name="sock-puppet", repo="israeli-sock-puppet-generator", port=2600, stage="osint", lang="HTML",
         blurb="consistent Israeli OSINT personas",
         desc="Generates consistent Israeli research personas for OSINT. Runs offline, in one HTML file.",
         tags=["Hebrew + English", "timeline", "live demo"]),
    dict(name="arch-kde-rice", repo="arch-kde-rice", port=6000, stage="off", lang="GLSL",
         blurb="Arch + KDE Plasma 6 desktop rice",
         desc="My Arch + KDE Plasma 6 desktop: Ghostty, Starship and kinetic KWin effects.",
         tags=["dotfiles", "KDE Plasma 6", "KWin effects"]),
]
