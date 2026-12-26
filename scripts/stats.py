"""Daily profile refresh: stats.svg, forest.svg, trophies.svg and gitlog.svg in assets/.

Uses only the standard library and the GitHub GraphQL API.
Needs GITHUB_TOKEN in the environment. Run: python scripts/stats.py
"""
from __future__ import annotations

import datetime as dt
import math
import json
import os
import re
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

import extras
from svgkit import (BARK, BARK_SOFT, CARD, DUST, LINE, MOSS, MOSS_LIGHT, PAPER, PAPER_DEEP, SERIES,
                    font_css)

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
        defaultBranchRef { target { ... on Commit { history(first: 5) { nodes { oid messageHeadline committedDate } } } } }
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

    W, H = 760, 262
    tiles = [
        (f"{cal['totalContributions']:,}", "contributions, last year"),
        (f"{cur}", "day streak now"),
        (f"{best}", "longest streak"),
        (f"{stars}", "stars on own repos"),
    ]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="GitHub stats for {USER}: {cal["totalContributions"]} contributions in the last year, '
         f'current streak {cur} days, longest {best} days, {stars} stars.">',
         '<style>' + font_css("number", "sans", "sans-strong", "mono") +
         f'.n{{font-size:36px;fill:{BARK}}}.l{{font-size:12.5px;fill:{DUST}}}'
         f'.h{{font-size:11px;letter-spacing:2px;fill:{DUST}}}'
         '.up{animation:up .8s ease-out both}@keyframes up{from{opacity:0;transform:translateY(8px)}}'
         '.bar{animation:grow 1.2s ease-out both;transform-origin:left;transform-box:fill-box}'
         '@keyframes grow{from{transform:scaleX(0)}}'
         '.cell{animation:pop .4s ease-out both;transform-box:fill-box;transform-origin:center}'
         '@keyframes pop{from{opacity:0;transform:scale(.3)}}'
         '@media (prefers-reduced-motion:reduce){.up,.bar,.cell{animation:none}}</style>',
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="{PAPER}" stroke="{LINE}"/>']
    tw = (W - 40) / 4
    for i, (num, label) in enumerate(tiles):
        x = 20 + i * tw
        s.append(f'<g class="up" style="animation-delay:{i * 0.12:.2f}s">'
                 f'<rect x="{x + 4:.0f}" y="20" width="{tw - 8:.0f}" height="92" rx="12" fill="{CARD}" stroke="{LINE}"/>'
                 f'<text x="{x + tw / 2:.0f}" y="68" text-anchor="middle" class="f-number n">{escape(num)}</text>'
                 f'<text x="{x + tw / 2:.0f}" y="93" text-anchor="middle" class="f-sans l">{escape(label)}</text></g>')

    # languages, in earthy colours by rank
    s.append('<text x="26" y="146" class="f-mono h">LANGUAGES · PUBLIC REPOS</text>')
    x, bw = 26.0, 452
    s.append(f'<clipPath id="r"><rect x="26" y="158" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#r)">'
             f'<rect x="26" y="158" width="{bw}" height="10" fill="{PAPER_DEEP}"/>')
    for i, (name, (size, _)) in enumerate(top):
        w = bw * size / total
        s.append(f'<rect class="bar" style="animation-delay:{0.3 + i * 0.08:.2f}s" x="{x:.1f}" y="158" '
                 f'width="{w + 0.5:.1f}" height="10" fill="{SERIES[i % len(SERIES)]}"/>')
        x += w
    s.append("</g>")
    for i, (name, (size, _)) in enumerate(top):
        lx, ly = 26 + (i % 2) * 230, 196 + (i // 2) * 22
        s.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{SERIES[i % len(SERIES)]}"/>'
                 f'<text x="{lx + 16}" y="{ly}" class="f-sans l">{escape(name)} '
                 f'<tspan fill="{BARK_SOFT}">{size / total * 100:.0f}%</tspan></text>')

    # last 18 weeks as a small moss heatmap
    weeks = cal["weeks"][-18:]
    counts = sorted(d["contributionCount"] for w in weeks for d in w["contributionDays"] if d["contributionCount"])
    def level(c):
        if not c or not counts:
            return 0
        q = [counts[int(len(counts) * f)] for f in (0.25, 0.5, 0.75)]
        return 1 + sum(c > v for v in q)
    shades = [PAPER_DEEP, "#d5dcb9", "#a9bd7c", "#7f9a44", MOSS]
    hx0 = W - 26 - 18 * 13 + 3
    s.append(f'<text x="{hx0}" y="146" class="f-mono h">LAST 18 WEEKS</text>')
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            dow = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            s.append(f'<rect class="cell" style="animation-delay:{0.4 + wi * 0.03:.2f}s" x="{hx0 + wi * 13}" y="{158 + dow * 13}" '
                     f'width="10" height="10" rx="2.5" fill="{shades[level(d["contributionCount"])]}"/>')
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


def forest(u: dict) -> str:
    """One pine per week of the last year; its height follows that week's contributions."""
    weeks = u["contributionsCollection"]["contributionCalendar"]["weeks"][-52:]
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    top = max(totals) or 1
    month = dt.date.today().month
    winter = month in (12, 1, 2)
    autumn = month in (9, 10, 11)
    W, H, G = 760, 250, 196             # width, height, ground line
    x0, step = 30, (760 - 60) / 52
    crowns = ["#8aa356", "#6f8f3f", MOSS, "#45592a"] if not autumn else ["#d9a03a", "#c7742a", "#a8553a", MOSS]
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Contribution forest: one tree per week for the last 52 weeks, height by contributions. '
         f'Busiest week: {top} contributions.">',
         '<style>' + font_css("sans", "mono") +
         f'.h{{font-size:11px;letter-spacing:2px;fill:{DUST}}}.l{{font-size:10px;fill:{DUST}}}'
         '.tree{transform-box:fill-box;transform-origin:50% 100%;animation:grow 1.1s cubic-bezier(.2,.8,.2,1.15) both}'
         '@keyframes grow{from{transform:scaleY(0)}}'
         '.wind{transform-box:fill-box;transform-origin:50% 100%;animation:wind 5s ease-in-out infinite}'
         '@keyframes wind{0%,100%{transform:rotate(-1.2deg)}50%{transform:rotate(1.4deg)}}'
         '@media (prefers-reduced-motion:reduce){.tree,.wind{animation:none}}</style>',
         f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PAPER}"/>'
         f'<stop offset="1" stop-color="{CARD}"/></linearGradient></defs>',
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="url(#sky)" stroke="{LINE}"/>',
         f'<text x="26" y="32" class="f-mono h">CONTRIBUTION FOREST · ONE TREE PER WEEK</text>',
         f'<text x="{W - 26}" y="32" text-anchor="end" class="f-mono h">BUSIEST WEEK: {top}</text>',
         f'<path d="M20 {G} H{W - 20}" stroke="{LINE}" stroke-width="2"/>',
         f'<rect x="20" y="{G + 1}" width="{W - 40}" height="10" fill="{PAPER_DEEP}" opacity=".6"/>']
    for i, c in enumerate(totals):
        cx = x0 + step * (i + .5)
        delay = .2 + i * .025
        if c == 0:
            s.append(f'<path d="M{cx - 3:.1f} {G} q3 -7 6 0" fill="none" stroke="{MOSS_LIGHT}" stroke-width="1.4"/>')
            continue
        h = 14 + 128 * math.sqrt(c / top)
        w = 6 + 9 * math.sqrt(c / top)
        col = crowns[min(3, int(4 * c / (top + 1)))]
        trunk = max(4, h * .14)
        tiers = []
        for k in range(3):
            tb = G - trunk - (h - trunk) * k * .28
            tt = tb - (h - trunk) * .52
            tw = w * (1 - k * .22)
            tiers.append(f'<path d="M{cx - tw:.1f} {tb:.1f} L{cx:.1f} {tt:.1f} L{cx + tw:.1f} {tb:.1f}Z" fill="{col}"/>')
            if winter:
                tiers.append(f'<path d="M{cx - tw * .35:.1f} {tt + (tb - tt) * .35:.1f} L{cx:.1f} {tt:.1f} L{cx + tw * .35:.1f} {tt + (tb - tt) * .35:.1f}Z" fill="#ffffff" opacity=".9"/>')
        s.append(f'<g class="tree" style="animation-delay:{delay:.2f}s"><g class="wind" style="animation-delay:-{i * .37 % 5:.2f}s">'
                 f'<rect x="{cx - 1.3:.1f}" y="{G - trunk:.1f}" width="2.6" height="{trunk:.1f}" fill="#7a5232"/>'
                 + "".join(tiers) + '</g></g>')
    # month labels under the ground
    last = None
    for i, w in enumerate(weeks):
        m = dt.date.fromisoformat(w["contributionDays"][0]["date"]).strftime("%b")
        if m != last and i < 51:
            s.append(f'<text x="{x0 + step * i:.1f}" y="{G + 30}" class="f-sans l">{m}</text>')
            last = m
    if winter:
        s.append(f'<rect x="20" y="{G - 3}" width="{W - 40}" height="6" rx="3" fill="#ffffff" opacity=".85"/>')
    s.append("</svg>\n")
    return "".join(s)


def main() -> None:
    u = gql(QUERY, {"login": USER})
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "stats.svg").write_text(card(u), encoding="utf-8")
    (ROOT / "assets" / "forest.svg").write_text(forest(u), encoding="utf-8")

    # trophy shelf
    cal = u["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    cur, best = streaks(days)
    trees = sum(1 for w in cal["weeks"][-52:] if any(d["contributionCount"] for d in w["contributionDays"]))
    total = cal["totalContributions"]
    shelf = [(f"{total / 1000:.1f}k" if total >= 1000 else str(total), "contributions / year"),
             (str(best), "longest streak, days"), (str(cur), "current streak"),
             (str(u["repositories"]["totalCount"]), "public repos"), (str(trees), "trees in the forest")]
    (ROOT / "assets" / "trophies.svg").write_text(extras.trophy_shelf(shelf), encoding="utf-8")

    # latest commits across public repos (not this profile repo, not bot chores)
    commits = []
    for r in u["repositories"]["nodes"]:
        if r["name"] == USER or not r.get("defaultBranchRef"):
            continue
        for c in r["defaultBranchRef"]["target"]["history"]["nodes"]:
            if c["messageHeadline"].lower().startswith(("chore:", "merge ")):
                continue
            commits.append({"repo": r["name"], "message": c["messageHeadline"], "date": c["committedDate"], "sha": c["oid"][:7]})
    commits.sort(key=lambda c: c["date"], reverse=True)
    (ROOT / "assets" / "gitlog.svg").write_text(extras.git_log(commits), encoding="utf-8")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(r"<!--RECENT:START-->.*?<!--RECENT:END-->",
                 lambda m: "<!--RECENT:START-->\n" + recent(u) + "\n<!--RECENT:END-->", text, flags=re.S)
    readme.write_text(new, encoding="utf-8")
    print("stats.svg, forest.svg, trophies.svg and gitlog.svg updated")


if __name__ == "__main__":
    main()
