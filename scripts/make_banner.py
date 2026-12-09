"""Build assets/banner-day.svg and assets/banner-night.svg over the MIKE VU image.

Drawn in the image's own pixel coordinates (2000x667, see scene.json).
GitHub shows the night banner to viewers with a dark theme (<picture> in the
README). The season comes from today's date (Langley, BC) and the daily
workflow rebuilds both banners, so the scene changes through the year:
  winter: snowfall, snow caps on the log tops and the E's arms, snow on the ground
  spring: drifting petals, a ladybug walking along the E
  summer: butterflies by day, extra fireflies at night
  autumn: falling orange leaves
Always: the ember breathing with sparks, drifting leaves, the water drop on the
floor shimmering, drops falling from the sprouts (not in winter), and a dimension
under VU that AI proposes and a person checks. Night adds stars, a moon and fireflies.

Run: python scripts/make_banner.py            (SEASON=winter|spring|summer|autumn to force one)
"""
import base64
import datetime as dt
import json
import os
import random

from svgkit import EMBER, OK, ROOT, font_css

A = ROOT / "assets"
META = json.loads((A / "scene.json").read_text(encoding="utf-8"))
W, H, FLOOR = META["W"], META["H"], META["floor"]


def season_for(today: dt.date) -> str:
    return {12: "winter", 1: "winter", 2: "winter", 3: "spring", 4: "spring", 5: "spring",
            6: "summer", 7: "summer", 8: "summer"}.get(today.month, "autumn")


SEASON = os.environ.get("SEASON") or season_for(dt.date.today())
LABEL = {"winter": "❄ winter", "spring": "✿ spring", "summer": "☀ summer", "autumn": "🍂 autumn"}[SEASON]


def css_common():
    return """
.rise{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}@keyframes rise{from{opacity:0;transform:translateY(10px)}}
.sway{transform-box:fill-box;transform-origin:50% 100%;animation:sway 4.5s ease-in-out infinite}
@keyframes sway{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(6deg)}}
.drop{animation:drop 5s cubic-bezier(.55,0,1,.45) infinite;transform-box:fill-box;transform-origin:center top}
@keyframes drop{0%{opacity:0;transform:translateY(0) scale(.4)}12%{opacity:1;transform:translateY(0) scale(1)}
20%{transform:translateY(0) scale(.9,1.25)}38%{opacity:1;transform:translateY(var(--fall)) scale(.8,1.3)}39%,100%{opacity:0;transform:translateY(var(--fall))}}
.splash{animation:splash 5s ease-out infinite;opacity:0;transform-box:fill-box;transform-origin:center}
@keyframes splash{0%,37%{opacity:0;transform:scale(.2)}40%{opacity:.9}55%,100%{opacity:0;transform:scale(1.7)}}
.glow{animation:breathe 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}
@keyframes breathe{0%,100%{opacity:.55;transform:scale(.85)}50%{opacity:1;transform:scale(1.2)}}
.spark{animation:spark 3s ease-out infinite;opacity:0}
@keyframes spark{0%{opacity:0;transform:translate(0,0)}15%{opacity:1}100%{opacity:0;transform:translate(var(--dx),-52px)}}
.fall{animation:fall linear infinite;opacity:0}
@keyframes fall{0%{opacity:0;transform:translate(0,0) rotate(0)}6%{opacity:var(--o,1)}
25%{transform:translate(calc(var(--dx)*.25 + var(--sw)),calc(var(--dy)*.25)) rotate(calc(var(--rot)*.25))}
50%{transform:translate(calc(var(--dx)*.5 - var(--sw)),calc(var(--dy)*.5)) rotate(calc(var(--rot)*.5))}
75%{transform:translate(calc(var(--dx)*.75 + var(--sw)),calc(var(--dy)*.75)) rotate(calc(var(--rot)*.75))}
92%{opacity:var(--o,1)}100%{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(var(--rot))}}
.dim{stroke-dasharray:100;animation:draw 1.1s ease-out 1.3s both}@keyframes draw{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}
.ext{animation:fadein .5s ease-out 1.2s both}@keyframes fadein{from{opacity:0}}
.ai{animation:ai 9s ease-in-out 2.1s both}@keyframes ai{0%{opacity:0}6%,40%{opacity:1}48%,100%{opacity:0}}
.ok{animation:okk 9s ease-in-out 2.1s both}@keyframes okk{0%,44%{opacity:0;transform:translateY(3px)}52%,100%{opacity:1;transform:none}}
.tw{animation:tw 3s ease-in-out infinite}@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}
.fly{animation:fly linear infinite}
@keyframes fly{0%{transform:translate(0,0)}25%{transform:translate(var(--ax),var(--ay))}50%{transform:translate(var(--bx),var(--by))}
75%{transform:translate(var(--cx),var(--cy))}100%{transform:translate(0,0)}}
.blink{animation:blink 2.2s ease-in-out infinite}@keyframes blink{0%,100%{opacity:.15}45%,60%{opacity:1}}
.flap{transform-box:fill-box;transform-origin:center;animation:flap .35s ease-in-out infinite alternate}
@keyframes flap{to{transform:scaleX(.25)}}
.crawl{animation:crawl 26s ease-in-out infinite}
@keyframes crawl{0%,8%{transform:translateX(0) scaleX(1)}45%,52%{transform:translateX(var(--len)) scaleX(1)}53%{transform:translateX(var(--len)) scaleX(-1)}92%{transform:translateX(0) scaleX(-1)}93%,100%{transform:translateX(0) scaleX(1)}}
@media (prefers-reduced-motion:reduce){
 .rise,.sway,.glow,.dim,.ext,.ok,.tw,.fly,.blink,.flap,.crawl{animation:none}.ai{animation:none;opacity:0}.ok{opacity:1}
 .drop,.splash,.spark,.fall{animation:none;opacity:0}.blink{opacity:.8}
}"""


def build(mode: str) -> str:
    night = mode == "night"
    rnd = random.Random(42)
    scene = base64.b64encode((A / f"scene-{mode}.webp").read_bytes()).decode()
    ink, ink2, muted = ("#f1e7dc", "#b7cf86", "#a3a9bd") if night else ("#2a1c12", "#556b2f", "#8a7563")
    parts = []

    # ---- night sky
    if night:
        for _ in range(70):
            x, y = rnd.uniform(10, W - 10), rnd.uniform(8, 125)
            parts.append(f'<circle class="tw" style="animation-duration:{rnd.uniform(2, 5):.1f}s;animation-delay:-{rnd.uniform(0, 5):.1f}s" '
                         f'cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.7, 2):.1f}" fill="#fff8e6"/>')
        mx, my = META["moon"]
        parts.append(f'<circle cx="{mx}" cy="{my}" r="85" fill="url(#moonglow)"/>'
                     f'<mask id="crescent"><circle cx="{mx}" cy="{my}" r="24" fill="#fff"/><circle cx="{mx + 11}" cy="{my - 7}" r="21" fill="#000"/></mask>'
                     f'<circle cx="{mx}" cy="{my}" r="24" fill="#fff4d6" mask="url(#crescent)"/>')

    # ---- ember and sparks
    ex, ey = META["ember"]
    parts.append(f'<circle class="glow" cx="{ex}" cy="{ey}" r="{44 if night else 26}" fill="url(#glow)"/>')
    for _ in range(12 if night else 8):
        dur = rnd.uniform(2.4, 3.8)
        parts.append(f'<circle class="spark" style="--dx:{rnd.uniform(-18, 24):.0f}px;animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s" '
                     f'cx="{ex + rnd.uniform(-5, 5):.1f}" cy="{ey - 8:.1f}" r="{rnd.uniform(1.3, 2.4):.1f}" fill="#ffb347"/>')

    # ---- the water drop on the floor catches the light
    fx, fy = META["floor_drop"]
    parts.append(f'<ellipse class="tw" style="animation-duration:3.2s" cx="{fx + 8}" cy="{fy - 7}" rx="7" ry="3" fill="#ffffff" opacity=".9"/>')

    # ---- snow
    if SEASON == "winter":
        snow = "#eef3fb" if night else "#ffffff"
        for x, y, hw in META["tops"]:
            parts.append(f'<path d="M{x - hw:.0f} {y + 9} C{x - hw:.0f} {y - 7} {x + hw:.0f} {y - 7} {x + hw:.0f} {y + 9} '
                         f'C{x + hw * .5:.0f} {y + 4} {x - hw * .3:.0f} {y + 12} {x - hw:.0f} {y + 9}Z" fill="{snow}" opacity=".96"/>')
        for x0, x1, y in META["e_arms"]:
            mid = (x0 + x1) / 2
            parts.append(f'<path d="M{x0} {y + 4} Q{mid:.0f} {y - 13} {x1} {y + 3} Q{mid:.0f} {y + 2} {x0} {y + 4}Z" fill="{snow}" opacity=".96"/>')
        parts.append(f'<rect x="0" y="{FLOOR - 10}" width="{W}" height="{H - FLOOR + 10}" fill="url(#snowground)"/>')

    # ---- drops falling from the sprouts (not when it's freezing)
    if SEASON != "winter":
        for i, (x, y, land) in enumerate(META["drips"]):
            dur = 4.4 + i * 1.2
            parts.append(f'<g style="--fall:{land - y:.0f}px">'
                         f'<ellipse class="drop" style="animation-duration:{dur}s;animation-delay:{.8 + i * 1.7}s" cx="{x}" cy="{y}" rx="3.6" ry="4.8" fill="url(#dropfill)" stroke="#9fb4c4" stroke-width=".8"/>'
                         f'<ellipse class="splash" style="animation-duration:{dur}s;animation-delay:{.8 + i * 1.7}s" cx="{x}" cy="{land}" rx="12" ry="3" fill="none" stroke="#a9bccb" stroke-width="1.2"/></g>')

    # ---- things in the air
    def faller(shape, n, dur_rng, dx_rng, dy_rng, rot_rng, x_rng, y_rng, sw=(6, 20), op=1, starts=None):
        for _ in range(n):
            dur = rnd.uniform(*dur_rng)
            if starts:
                sx, sy = rnd.choice(starts)
                sx += rnd.uniform(-20, 20); sy += rnd.uniform(-10, 10)
            else:
                sx, sy = rnd.uniform(*x_rng), rnd.uniform(*y_rng)
            parts.append(f'<g transform="translate({sx:.0f} {sy:.0f})">'
                         f'<g class="fall" style="--dx:{rnd.uniform(*dx_rng):.0f}px;--dy:{rnd.uniform(*dy_rng):.0f}px;--rot:{rnd.uniform(*rot_rng):.0f}deg;'
                         f'--sw:{rnd.choice([-1, 1]) * rnd.uniform(*sw):.0f}px;--o:{op};animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s">'
                         f'{shape(rnd)}</g></g>')

    leaf_green = lambda r: f'<path d="M0 0 C5 -8 17 -8 22 0 C17 8 5 8 0 0Z" fill="{r.choice(["#7fa23a", "#93b54a", "#6c8f2e"])}"/>'
    faller(leaf_green, 7, (14, 22), (-700, -380), (220, 420), (-420, 420), None, None, starts=META["sprouts"])

    if SEASON == "winter":
        flake = lambda r: f'<circle r="{r.uniform(1.6, 3.8):.1f}" fill="#ffffff" opacity="{r.uniform(.6, 1):.2f}"/>'
        faller(flake, 95, (9, 17), (-90, 60), (H + 30, H + 90), (0, 0), (0, W), (-90, -15), sw=(8, 26))
    elif SEASON == "spring":
        petal = lambda r: f'<path d="M0 0 C3 -4 9 -4 10 0 C9 4 3 4 0 0Z" fill="{r.choice(["#f6c6d4", "#f9dbe4", "#efb3c6"])}"/>'
        faller(petal, 34, (10, 18), (-620, -180), (300, 520), (-300, 300), (W - 760, W), (50, 280))
    elif SEASON == "autumn":
        leaf = lambda r: f'<path d="M0 0 C5 -8 17 -8 22 0 C17 8 5 8 0 0Z" fill="{r.choice(["#d9731a", "#b5481f", "#e0a030", "#9c5a2a"])}"/>'
        faller(leaf, 30, (11, 19), (-680, -200), (320, 560), (-500, 500), (80, W), (-40, 170))

    if SEASON == "summer" and not night:
        for _ in range(4):
            x, y = rnd.uniform(250, W - 250), rnd.uniform(70, 300)
            dur = rnd.uniform(16, 24)
            c = rnd.choice(["#e8590c", "#f2b33d", "#7aa0c8"])
            parts.append(f'<g transform="translate({x:.0f} {y:.0f}) scale(1.4)"><g class="fly" style="--ax:{rnd.uniform(-200, 200):.0f}px;--ay:{rnd.uniform(-60, 70):.0f}px;'
                         f'--bx:{rnd.uniform(-280, 280):.0f}px;--by:{rnd.uniform(-50, 90):.0f}px;--cx:{rnd.uniform(-200, 200):.0f}px;--cy:{rnd.uniform(-70, 50):.0f}px;animation-duration:{dur:.0f}s">'
                         f'<g class="flap"><path d="M0 0 C-9 -10 -12 2 0 2 C12 2 9 -10 0 0Z" fill="{c}"/><path d="M0 1 C-6 8 -3 10 0 3 C3 10 6 8 0 1Z" fill="{c}" opacity=".85"/></g>'
                         f'<path d="M0 -3 V5" stroke="#2a1c12" stroke-width="1.2"/></g></g>')

    if night:
        n_ff = 18 if SEASON == "summer" else (5 if SEASON == "winter" else 11)
        for _ in range(n_ff):
            x, y = rnd.uniform(80, W - 80), rnd.uniform(180, FLOOR + 40)
            dur = rnd.uniform(14, 26)
            parts.append(f'<g transform="translate({x:.0f} {y:.0f})"><g class="fly" style="--ax:{rnd.uniform(-80, 80):.0f}px;--ay:{rnd.uniform(-60, 40):.0f}px;'
                         f'--bx:{rnd.uniform(-120, 120):.0f}px;--by:{rnd.uniform(-40, 50):.0f}px;--cx:{rnd.uniform(-80, 80):.0f}px;--cy:{rnd.uniform(-60, 30):.0f}px;animation-duration:{dur:.0f}s">'
                         f'<g class="blink" style="animation-duration:{rnd.uniform(1.6, 3.2):.1f}s;animation-delay:-{rnd.uniform(0, 3):.1f}s">'
                         f'<circle r="13" fill="url(#firefly)"/><circle r="2.4" fill="#f7ffb0"/></g></g></g>')

    # ---- a ladybug walking along the E's top arm (spring and summer days)
    if SEASON in ("spring", "summer") and not night:
        x0, x1, y = META["e_arms"][0]
        parts.append(f'<g transform="translate({x0 + 20} {y + 2}) scale(1.4)"><g class="crawl" style="--len:{(x1 - x0 - 50) / 1.4:.0f}px">'
                     f'<ellipse cx="0" cy="0" rx="6" ry="4.6" fill="#c92a2a"/><path d="M0 -4.6 V4.6" stroke="#2a1c12" stroke-width=".8"/>'
                     f'<circle cx="5.5" cy="-.5" r="2.6" fill="#2a1c12"/><circle cx="-2.5" cy="-1.6" r="1.1" fill="#2a1c12"/><circle cx="-2" cy="1.8" r="1.1" fill="#2a1c12"/>'
                     f'<circle cx="2" cy="-2" r=".9" fill="#2a1c12"/></g></g>')

    # ---- takeoff markup under VU
    x1, x2 = META["vu_span"]
    dy, mid = FLOOR + 62, (x1 + x2) / 2
    ai_t, ok_t = "AI proposal · W = 3.40 m", "✓ 3.40 m · checked by a person"
    ai_w, ok_w = len(ai_t) * 9.9 + 40, len(ok_t) * 9.9 + 40
    em = "#ff8c42" if night else EMBER
    okc, okbg = ("#8fd19e", "#173022") if night else (OK, "#eaf5e6")
    aibg, aitx = ("#3a1f10", "#ffb27a") if night else ("#fff1e6", "#b3420a")
    parts.append(f"""<g class="ext" stroke="{em}" stroke-width="1.4" stroke-dasharray="4 4" opacity=".8"><path d="M{x1} {FLOOR + 8} V{dy + 8}"/><path d="M{x2} {FLOOR + 8} V{dy + 8}"/></g>
<path class="dim" pathLength="100" d="M{x1} {dy} H{x2}" stroke="{em}" stroke-width="2.2" fill="none"/>
<g class="ext" fill="{em}"><path d="M{x1} {dy} l11 -5 v10z"/><path d="M{x2} {dy} l-11 -5 v10z"/></g>
<g class="ai"><rect x="{mid - ai_w / 2:.1f}" y="{dy - 17}" width="{ai_w:.0f}" height="34" rx="17" fill="{aibg}" stroke="{em}" stroke-width="1.4"/>
<text x="{mid:.1f}" y="{dy + 6}" text-anchor="middle" class="f-mono" font-size="16.5" fill="{aitx}">{ai_t}</text></g>
<g class="ok"><rect x="{mid - ok_w / 2:.1f}" y="{dy - 17}" width="{ok_w:.0f}" height="34" rx="17" fill="{okbg}" stroke="{okc}" stroke-width="1.4"/>
<text x="{mid:.1f}" y="{dy + 6}" text-anchor="middle" class="f-mono" font-size="16.5" fill="{okc}">{ok_t}</text></g>""")

    # ---- type
    parts.append(f"""<text x="60" y="44" class="f-mono rise" font-size="18" letter-spacing="4" fill="{muted}">AI ENGINEERING · AGENTS · AUTOMATION</text>
<text x="{W - 50}" y="44" text-anchor="end" class="f-mono rise" font-size="18" letter-spacing="3" fill="{muted}">{LABEL.upper()} IN LANGLEY, BC</text>
<text x="60" y="{H - 30}" class="rise" style="animation-delay:.3s" font-size="29"><tspan class="f-sans-strong" fill="{ink}">AI tools for the work I actually do</tspan><tspan class="f-sans" fill="{ink2}"> · estimating, learning, research, games</tspan></text>""")

    title = "Mike Vu — AI tools for the work I actually do"
    desc = (f"MIKE VU spelled in mossy logs with sprouts, {'at night under the moon and stars' if night else 'in daylight'}, in {SEASON}. "
            "An ember glows at the base of the V, and a dimension under VU is proposed by AI and then checked by a person.")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{title}</title><desc id="d">{desc}</desc>
<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="24"/></clipPath>
<radialGradient id="dropfill" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#dfe9f0" stop-opacity=".8"/><stop offset="1" stop-color="#b8cad6" stop-opacity=".6"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffd08a" stop-opacity=".95"/><stop offset=".35" stop-color="#ff8a1e" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a00" stop-opacity="0"/></radialGradient>
<radialGradient id="firefly"><stop offset="0" stop-color="#f4ff9a" stop-opacity=".9"/><stop offset=".4" stop-color="#d8f05a" stop-opacity=".35"/><stop offset="1" stop-color="#c8e040" stop-opacity="0"/></radialGradient>
<radialGradient id="moonglow"><stop offset="0" stop-color="#fff4d6" stop-opacity=".35"/><stop offset="1" stop-color="#fff4d6" stop-opacity="0"/></radialGradient>
<linearGradient id="snowground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="{'#c9d3e6' if night else '#ffffff'}" stop-opacity="{'.10' if night else '.6'}"/><stop offset="1" stop-color="{'#c9d3e6' if night else '#f7f9fc'}" stop-opacity="{'.16' if night else '.5'}"/></linearGradient>
<style>{font_css("sans", "sans-strong", "mono")}{css_common()}</style>
</defs>
<g clip-path="url(#card)">
<image width="{W}" height="{H}" href="data:image/webp;base64,{scene}"/>
{chr(10).join(parts)}
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="24" fill="none" stroke="{'#2a3040' if night else '#d8ccbf'}" stroke-width="2"/>
</svg>
"""


if __name__ == "__main__":
    for mode in ("day", "night"):
        out = A / f"banner-{mode}.svg"
        out.write_text(build(mode), encoding="utf-8")
        print(out.name, SEASON, out.stat().st_size // 1024, "KB")
