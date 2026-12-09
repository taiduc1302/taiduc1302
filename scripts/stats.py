"""Daily profile refresh: assets/stats.svg and the "recently pushed" list in README.md.

Uses only the standard library and the GitHub GraphQL API.
Needs GITHUB_TOKEN in the environment. Run: python scripts/stats.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = os.environ.get("PROFILE_USER", "taiduc1302")
ROOT = Path(__file__).resolve().parent.parent

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name description url pushedAt stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""


def gql(query: str, variables: dict) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "Content-Type": "application/json", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def streaks(days: list[dict]) -> tuple[int, int]:
    """Current and longest streak of days with at least one contribution."""
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    # today may have no contributions yet: do not break the streak for it
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"]:
            current += 1
        elif i == 0:
            continue
        else:
            break
    return current, longest


def card(u: dict) -> str:
    cc = u["contributionsCollection"]
    cal = cc["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, best = streaks(days)
    repos = u["repositories"]["nodes"]
    stars = sum(r["stargazerCount"] for r in repos)

    langs: dict[str, list] = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#8b949e"])[0] += e["size"]
    all_bytes = sum(v[0] for v in langs.values()) or 1
    top = [kv for kv in sorted(langs.items(), key=lambda kv: -kv[1][0])
           if kv[1][0] / all_bytes >= 0.01][:6]
    total = sum(v[0] for _, v in top) or 1

    W, H = 760, 230
    tiles = [
        (f"{cal['totalContributions']:,}", "contributions, last year"),
        (f"{cur}", "day streak now"),
        (f"{best}", "longest streak"),
        (f"{stars}", "stars on own repos"),
    ]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="GitHub stats for {USER}: {cal["totalContributions"]} contributions in the last year, '
         f'current streak {cur} days, longest {best} days, {stars} stars.">',
         '<style>.s{font-family:"Segoe UI",-apple-system,Helvetica,Arial,sans-serif}'
         '.n{font-size:30px;font-weight:700;fill:#f0f6fc}.l{font-size:13px;fill:#8b949e}'
         '.h{font-size:13px;fill:#c9d1d9}'
         '.up{animation:up .8s ease-out both}@keyframes up{from{opacity:0;transform:translateY(8px)}}'
         '.bar{animation:grow 1.2s ease-out both;transform-origin:left;transform-box:fill-box}'
         '@keyframes grow{from{transform:scaleX(0)}}'
         '@media (prefers-reduced-motion:reduce){.up,.bar{animation:none}}</style>',
         f'<rect width="{W}" height="{H}" rx="12" fill="#0d1117" stroke="#30363d"/>']
    tw = (W - 40) / 4
    for i, (num, label) in enumerate(tiles):
        x = 20 + i * tw
        s.append(f'<g class="up" style="animation-delay:{i * 0.12:.2f}s">'
                 f'<rect x="{x + 4:.0f}" y="20" width="{tw - 8:.0f}" height="86" rx="8" fill="#161b22" stroke="#21262d"/>'
                 f'<text x="{x + tw / 2:.0f}" y="62" text-anchor="middle" class="s n">{escape(num)}</text>'
                 f'<text x="{x + tw / 2:.0f}" y="88" text-anchor="middle" class="s l">{escape(label)}</text></g>')

    # language bar
    s.append('<text x="24" y="138" class="s h">Languages across my public repos</text>')
    x, bw = 24.0, W - 48
    s.append(f'<clipPath id="r"><rect x="24" y="150" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#r)">')
    for i, (name, (size, color)) in enumerate(top):
        w = bw * size / total
        s.append(f'<rect class="bar" style="animation-delay:{0.3 + i * 0.08:.2f}s" x="{x:.1f}" y="150" '
                 f'width="{w + 0.5:.1f}" height="10" fill="{color}"/>')
        x += w
    s.append("</g>")
    for i, (name, (size, color)) in enumerate(top):
        lx, ly = 24 + (i % 3) * 240, 186 + (i // 3) * 24
        s.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{color}"/>'
                 f'<text x="{lx + 16}" y="{ly}" class="s l">{escape(name)} {size / total * 100:.0f}%</text>')
    s.append("</svg>\n")
    return "".join(s)


def recent(u: dict) -> str:
    lines = []
    for r in u["repositories"]["nodes"][:5]:
        if r["name"] == USER:
            continue
        when = dt.date.fromisoformat(r["pushedAt"][:10]).strftime("%b %d, %Y")
        desc = (r["description"] or "").strip()
        desc = f" — {desc}" if desc else ""
        lines.append(f"- [`{r['name']}`]({r['url']}){desc} <sub>· pushed {when}</sub>")
    return "\n".join(lines[:4])


def main() -> None:
    u = gql(QUERY, {"login": USER})
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "stats.svg").write_text(card(u), encoding="utf-8")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(r"<!--RECENT:START-->.*?<!--RECENT:END-->",
                 lambda m: "<!--RECENT:START-->\n" + recent(u) + "\n<!--RECENT:END-->", text, flags=re.S)
    readme.write_text(new, encoding="utf-8")
    print("stats.svg and README recent list updated")


if __name__ == "__main__":
    main()
