import json, os, urllib.request
from xml.sax.saxutils import escape

USER = "EinMensch002"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = "stats.svg"
TOP = 6  # wie viele Sprachen angezeigt werden

# Farben wie bei GitHub; unbekannte Sprachen werden lila
COLORS = {
    "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "CSS": "#663399",
    "HTML": "#e34c26", "Java": "#b07219", "Go": "#00ADD8",
    "Shell": "#89e051", "Python": "#3572A5", "C++": "#f34b7d",
    "C": "#aaaaaa", "PHP": "#4F5D95", "Kotlin": "#A97BFF",
    "Lua": "#6c8ee8", "Dockerfile": "#6c9fd6", "PowerShell": "#5391fe",
}


def api(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "readme-stats",
    })
    with urllib.request.urlopen(req) as r:
        return json.load(r)


# Eigene öffentliche Repos (Forks zählen nicht)
repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
repos = [r for r in repos if not r["fork"]]

# Bytes pro Sprache addieren
totals = {}
for r in repos:
    for lang, size in api(r["languages_url"]).items():
        totals[lang] = totals.get(lang, 0) + size
total = sum(totals.values()) or 1
top = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:TOP]

stars = sum(r["stargazers_count"] for r in repos)
followers = api(f"https://api.github.com/users/{USER}")["followers"]

# --- SVG zeichnen ---
W, PAD = 500, 24
LABEL_W = 100
BAR_X = PAD + LABEL_W
BAR_W = 260
ROW_H = 30
HEAD = 58
H = HEAD + len(top) * ROW_H + 44
FONT = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
    f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="12" fill="#0d1117" stroke="#30363d"/>',
    f'<text x="{PAD}" y="36" font-family="{FONT}" font-size="16" font-weight="600" fill="#e6edf3">Meistgenutzte Sprachen</text>',
]

for i, (name, size) in enumerate(top):
    pct = size / total * 100
    y = HEAD + i * ROW_H
    color = COLORS.get(name, "#7C3AED")
    fill_w = max(BAR_W * pct / 100, 6)  # sehr kleine Werte bleiben sichtbar
    svg += [
        f'<text x="{PAD}" y="{y+12}" font-family="{FONT}" font-size="13" fill="#e6edf3">{escape(name)}</text>',
        f'<rect x="{BAR_X}" y="{y+3}" width="{BAR_W}" height="10" rx="5" fill="#21262d"/>',
        f'<rect x="{BAR_X}" y="{y+3}" width="{fill_w:.1f}" height="10" rx="5" fill="{color}"/>',
        f'<text x="{W-PAD}" y="{y+12}" text-anchor="end" font-family="{FONT}" font-size="13" fill="#8b949e">{pct:.1f} %</text>',
    ]

fy = HEAD + len(top) * ROW_H + 22
svg.append(
    f'<text x="{PAD}" y="{fy}" font-family="{FONT}" font-size="13" fill="#8b949e">'
    f'📦 {len(repos)} Repos  ·  ⭐ {stars} Sterne  ·  👥 {followers} Follower</text>'
)
svg.append("</svg>")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(svg))
