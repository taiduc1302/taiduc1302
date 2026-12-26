"""Extra profile cards, rebuilt daily by stats.py.

trophy_shelf(): achievements as log slices (growth rings) standing on a plank.
git_log():      the latest commits from public repos, typed out line by line.
"""
from __future__ import annotations

import datetime as dt
from xml.sax.saxutils import escape

from svgkit import BARK, DUST, EMBER, LINE, PAPER, font_css


def trophy_shelf(items: list[tuple[str, str]]) -> str:
    """items: (big number, label) pairs, up to 5."""
    W, H = 760, 232
    n = len(items)
    slot = (W - 40) / n
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="Trophy shelf: ' + escape("; ".join(f"{v} {l}" for v, l in items)) + '">',
         '<style>' + font_css("number", "sans", "mono") +
         f'.v{{font-size:27px;fill:{BARK}}}.l{{font-size:12px;fill:{DUST}}}.h{{font-size:11px;letter-spacing:2px;fill:{DUST}}}'
         '.slice{transform-box:fill-box;transform-origin:50% 100%;animation:drop .9s cubic-bezier(.3,1.5,.5,1) both}'
         '@keyframes drop{from{opacity:0;transform:translateY(-40px) rotate(-8deg)}}'
         '.shine{animation:shine 6s ease-in-out infinite}'
         '@keyframes shine{0%,70%{transform:translateX(-140px)}100%{transform:translateX(140px)}}'
         '@media (prefers-reduced-motion:reduce){.slice,.shine{animation:none}.shine{opacity:0}}</style>',
         '<defs>'
         '<radialGradient id="wood" cx=".45" cy=".42" r=".6"><stop offset="0" stop-color="#e6c08a"/>'
         '<stop offset=".7" stop-color="#d1a36a"/><stop offset="1" stop-color="#b98652"/></radialGradient>'
         '<linearGradient id="plank" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9a6a3e"/>'
         '<stop offset="1" stop-color="#6e4826"/></linearGradient>'
         '<linearGradient id="gloss" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
         '</defs>',
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="{PAPER}" stroke="{LINE}"/>',
         f'<text x="26" y="32" class="f-mono h">TROPHY SHELF · UPDATED DAILY</text>']
    shelf_y = 178
    for i, (val, label) in enumerate(items):
        cx = 20 + slot * (i + .5)
        r = 48
        cy = shelf_y - r - 6
        rings = "".join(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rr:.1f}" fill="none" stroke="#a8743f" stroke-opacity="{.25 + .1 * (k % 2):.2f}" stroke-width="1.2"/>'
                        for k, rr in enumerate([10, 17, 23, 29, 34, 39, 43]))
        crack = f'<path d="M{cx + 6:.1f} {cy - 2:.1f} l18 -9" stroke="#8a5a2e" stroke-opacity=".5" stroke-width="1.3"/>'
        s.append(f'<g class="slice" style="animation-delay:{.15 + i * .12:.2f}s">'
                 f'<ellipse cx="{cx:.1f}" cy="{shelf_y - 2}" rx="{r * .9:.0f}" ry="5" fill="#000" opacity=".12"/>'
                 f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r + 5}" fill="#5b3c22"/>'
                 f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="url(#wood)"/>{rings}{crack}'
                 f'<clipPath id="c{i}"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}"/></clipPath>'
                 f'<g clip-path="url(#c{i})"><rect class="shine" style="animation-delay:{i * .6:.1f}s" x="{cx - 30:.1f}" y="{cy - r}" width="60" height="{2 * r}" fill="url(#gloss)" transform="skewX(-20)"/></g>'
                 f'<text x="{cx:.1f}" y="{cy + 9:.1f}" text-anchor="middle" class="f-number v">{escape(val)}</text>'
                 f'<text x="{cx:.1f}" y="{shelf_y + 34}" text-anchor="middle" class="f-sans l">{escape(label)}</text></g>')
    s.append(f'<rect x="18" y="{shelf_y}" width="{W - 36}" height="12" rx="3" fill="url(#plank)"/>'
             f'<path d="M30 {shelf_y + 4} H{W - 60} M90 {shelf_y + 8} H{W - 140}" stroke="#5b3c22" stroke-opacity=".35"/>')
    s.append("</svg>\n")
    return "".join(s)


def git_log(commits: list[dict]) -> str:
    """commits: dicts with repo, message, date (ISO). Newest first, up to 7."""
    W = 760
    lines = commits[:7]
    H = 74 + 26 * len(lines) + 46
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         'aria-label="Latest commits across my public repositories: ' + escape("; ".join(f'{c["repo"]}: {c["message"]}' for c in lines), {'"': "&quot;"}) + '">',
         '<style>' + font_css("mono") +
         '.m{font-size:13.5px}.ln{opacity:0;animation:show .01s linear both}@keyframes show{to{opacity:1}}'
         '.wipe{animation:wipe .9s steps(40) both;transform-box:fill-box;transform-origin:right}'
         '@keyframes wipe{to{transform:scaleX(0)}}'
         '.cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}'
         '@media (prefers-reduced-motion:reduce){.ln{animation:none;opacity:1}.wipe{animation:none;opacity:0}}</style>',
         f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="#1f1610" stroke="#3a2a1d"/>',
         '<circle cx="26" cy="24" r="6" fill="#e8590c"/><circle cx="46" cy="24" r="6" fill="#e0a030"/><circle cx="66" cy="24" r="6" fill="#7f9a44"/>',
         '<text x="380" y="29" text-anchor="middle" class="f-mono m" fill="#8d7a68">~/workshop</text>',
         '<text x="24" y="62" class="f-mono m"><tspan fill="#8aa356">mike@langley</tspan><tspan fill="#8d7a68">:~$ </tspan>'
         '<tspan fill="#efe6dc">git log --all-repos --oneline</tspan></text>']
    today = dt.date.today()
    for i, c in enumerate(lines):
        y = 92 + 26 * i
        d = dt.date.fromisoformat(c["date"][:10])
        ago = (today - d).days
        when = "today" if ago <= 0 else f"{ago}d ago"
        msg = c["message"].strip()
        if len(msg) > 44:
            msg = msg[:43] + "…"
        delay = .6 + i * .45
        s.append(f'<g class="ln" style="animation-delay:{delay:.2f}s"><text x="24" y="{y}" class="f-mono m">'
                 f'<tspan fill="#e0a030">{escape(c["sha"])}</tspan> '
                 f'<tspan fill="#8aa356">{escape(c["repo"] if len(c["repo"]) <= 22 else c["repo"][:21] + "…")}</tspan> '
                 f'<tspan fill="#efe6dc">{escape(msg)}</tspan> '
                 f'<tspan fill="#8d7a68">· {when}</tspan></text>'
                 f'<rect class="wipe" style="animation-delay:{delay:.2f}s" x="20" y="{y - 16}" width="{W - 40}" height="22" fill="#1f1610"/></g>')
    y = 92 + 26 * len(lines)
    s.append(f'<g class="ln" style="animation-delay:{.6 + len(lines) * .45:.2f}s"><text x="24" y="{y}" class="f-mono m">'
             f'<tspan fill="#8aa356">mike@langley</tspan><tspan fill="#8d7a68">:~$ </tspan></text>'
             f'<rect class="cur" x="160" y="{y - 13}" width="9" height="16" fill="{EMBER}"/></g>')
    s.append("</svg>\n")
    return "".join(s)
