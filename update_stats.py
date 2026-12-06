import json, os, re, urllib.request

USER = "EinMensch002"
TOKEN = os.environ.get("GITHUB_TOKEN", "")
README = "README.md"
START, END = "<!--LANGS:START-->", "<!--LANGS:END-->"
TOP = 6        # wie viele Sprachen angezeigt werden
BAR_LEN = 20   # Länge eines Balkens in Zeichen


def api(url):
    req = urllib.request.Request(url, headers={
        "Authorization": f"Bearer {TOKEN}",
        "Accept": "application/vnd.github+json",
        "User-Agent": "readme-stats",
    })
    with urllib.request.urlopen(req) as r:
        return json.load(r)


# Eigene öffentliche Repos holen (Forks zählen nicht mit)
repos = api(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
repos = [r for r in repos if not r["fork"]]

# Bytes pro Sprache über alle Repos addieren
totals = {}
for r in repos:
    for lang, size in api(r["languages_url"]).items():
        totals[lang] = totals.get(lang, 0) + size
total = sum(totals.values()) or 1

top = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:TOP]
width = max((len(n) for n, _ in top), default=0)

lines = []
for name, size in top:
    pct = size / total * 100
    fill = round(pct / 100 * BAR_LEN)
    bar = "█" * fill + "░" * (BAR_LEN - fill)
    lines.append(f"{name:<{width}}  {bar}  {pct:5.1f} %")

stars = sum(r["stargazers_count"] for r in repos)
followers = api(f"https://api.github.com/users/{USER}")["followers"]

block = (
    "```\n" + "\n".join(lines) + "\n```\n\n"
    f"📦 {len(repos)} Repos · ⭐ {stars} Sterne · 👥 {followers} Follower"
)

# Nur den Bereich zwischen den Markern ersetzen
text = open(README, encoding="utf-8").read()
pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
new = pattern.sub(f"{START}\n{block}\n{END}", text)
open(README, "w", encoding="utf-8").write(new)
