"""Build assets/banner-day.svg and assets/banner-night.svg over the MICKEY VU scenes.

GitHub shows the night banner to viewers with a dark theme (<picture> in the
README). The season is picked from today's date (Langley, BC) and the daily
workflow rebuilds both banners, so the scene changes through the year:
  winter: snowfall, snow caps on the logs, snow on the ground
  spring: drifting petals and blossoms on the sprouts
  summer: butterflies by day, extra fireflies at night
  autumn: falling orange leaves
Always: sprouts swaying on the logs, water drops, the ember with sparks,
drifting needles, and a dimension under VU that AI proposes and a person checks.
Night adds stars, a moon and fireflies.

Run: python scripts/make_banner.py            (SEASON=winter|spring|summer|autumn to force one)
"""
import base64
import datetime as dt
import json
import math
import os
import random

from svgkit import EMBER, OK, ROOT, font_css

A = ROOT / "assets"
META = json.loads((A / "scene.json").read_text(encoding="utf-8"))
W, H, FLOOR, CAP = META["W"], META["H"], META["floor"], META["cap"]
R = CAP * .115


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


def sprout(x, y, lean, rnd, blossom=False):
    """A small twig with three leaves, base at (x, y)."""
    h = rnd.uniform(16, 22)
    tipx, tipy = x + lean * h * .6, y - h
    leaves = []
    for k, (t, side) in enumerate(((.55, -1), (.8, 1), (1.0, -.3))):
        lx = x + (tipx - x) * t
        ly = y + (tipy - y) * t
        ang = -60 * side + lean * 20 - 10
        leaves.append(f'<path d="M0 0 C3 -4 10 -4 13 0 C10 4 3 4 0 0Z" transform="translate({lx:.1f} {ly:.1f}) rotate({ang:.0f}) scale({.8 + .2 * k:.2f})" '
                      f'fill="{["#8fb04a", "#a6c45a", "#7c9c3c"][k]}"/>')
    bloom = ""
    if blossom:
        bloom = "".join(f'<circle cx="{tipx + 4 * math.cos(a):.1f}" cy="{tipy + 4 * math.sin(a):.1f}" r="2.6" fill="#f6c6d4"/>'
                        for a in [i * 2 * math.pi / 5 for i in range(5)]) + f'<circle cx="{tipx:.1f}" cy="{tipy:.1f}" r="1.8" fill="#f2b33d"/>'
    return (f'<g class="sway" style="animation-duration:{rnd.uniform(3.8, 5.6):.1f}s;animation-delay:-{rnd.uniform(0, 4):.1f}s">'
            f'<path d="M{x:.1f} {y:.1f} Q{x + lean * 3:.1f} {y - h * .5:.1f} {tipx:.1f} {tipy:.1f}" stroke="#6b4e2e" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
            + "".join(leaves) + bloom + "</g>")


def build(mode: str) -> str:
    night = mode == "night"
    rnd = random.Random(42)
    scene = base64.b64encode((A / f"scene-{mode}.webp").read_bytes()).decode()
    ink, ink2, muted = ("#f1e7dc", "#b7cf86", "#9aa0b5") if night else ("#2a1c12", "#556b2f", "#8a7563")
    parts = []

    # ---- night sky
    if night:
        for _ in range(55):
            x, y = rnd.uniform(10, W - 10), rnd.uniform(8, 118)
            parts.append(f'<circle class="tw" style="animation-duration:{rnd.uniform(2, 5):.1f}s;animation-delay:-{rnd.uniform(0, 5):.1f}s" '
                         f'cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(.5, 1.4):.1f}" fill="#fff8e6"/>')
        mx, my = W - 60, 58
        parts.append(f'<circle cx="{mx}" cy="{my}" r="60" fill="url(#moonglow)"/>'
                     f'<mask id="crescent"><circle cx="{mx}" cy="{my}" r="17" fill="#fff"/><circle cx="{mx + 8}" cy="{my - 5}" r="15" fill="#000"/></mask>'
                     f'<circle cx="{mx}" cy="{my}" r="17" fill="#fff4d6" mask="url(#crescent)"/>')

    # ---- ember and sparks
    ex, ey = META["ember"]
    parts.append(f'<circle class="glow" cx="{ex}" cy="{ey}" r="{26 if night else 15}" fill="url(#glow)"/>')
    for _ in range(9 if night else 6):
        dur = rnd.uniform(2.4, 3.8)
        parts.append(f'<circle class="spark" style="--dx:{rnd.uniform(-12, 16):.0f}px;animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s" '
                     f'cx="{ex + rnd.uniform(-3, 3):.1f}" cy="{ey - 4:.1f}" r="{rnd.uniform(.9, 1.7):.1f}" fill="#ffb347"/>')

    # ---- sprouts on the MICKEY logs (outer top ends)
    tops = sorted(META["tops"], key=lambda p: p[0])
    chosen, last = [], -999
    for x, y in tops:
        if x - last > 70:
            chosen.append((x, y)); last = x
    for i, (x, y) in enumerate(chosen):
        if i % 2 == 0 or i == len(chosen) - 1:
            parts.append(sprout(x + rnd.uniform(-4, 4), y + 4, rnd.choice([-1, 1]) * rnd.uniform(.3, .9), rnd,
                                blossom=SEASON == "spring"))

    # ---- snow caps and snowy ground
    if SEASON == "winter":
        snow = "#eef3fb" if night else "#ffffff"
        for x, y in META["tops"] + META["vu_tops"]:
            parts.append(f'<path d="M{x - R * .9:.1f} {y + 7:.1f} C{x - R * .9:.1f} {y - 3:.1f} {x + R * .9:.1f} {y - 3:.1f} {x + R * .9:.1f} {y + 7:.1f} '
                         f'C{x + R * .5:.1f} {y + 4:.1f} {x - R * .3:.1f} {y + 9:.1f} {x - R * .9:.1f} {y + 7:.1f}Z" fill="{snow}" opacity=".95"/>')
        e = next(l for l in META["letters"] if l["name"] == "E")
        y_e = FLOOR - CAP + 5
        parts.append(f'<path d="M{e["x"] + 6:.1f} {y_e + 3:.1f} Q{e["x"] + e["w"] / 2:.1f} {y_e - 9:.1f} {e["x"] + e["w"] - 8:.1f} {y_e + 2:.1f} '
                     f'Q{e["x"] + e["w"] / 2:.1f} {y_e:.1f} {e["x"] + 6:.1f} {y_e + 3:.1f}Z" fill="{snow}"/>')
        parts.append(f'<rect x="0" y="{FLOOR - 12}" width="{W}" height="{H - FLOOR + 12}" fill="url(#snowground)"/>')

    # ---- water drops from the VU sprouts (not when it's freezing)
    if SEASON != "winter":
        for i, ((x, y), land) in enumerate(zip(META["vu_drips"], [FLOOR - 14, FLOOR - 6, FLOOR - 72])):
            dur = 4.2 + i * 1.1
            parts.append(f'<g style="--fall:{land - y:.0f}px">'
                         f'<ellipse class="drop" style="animation-duration:{dur}s;animation-delay:{.8 + i * 1.6}s" cx="{x}" cy="{y}" rx="2.4" ry="3.2" fill="url(#dropfill)" stroke="#9fb4c4" stroke-width=".6"/>'
                         f'<ellipse class="splash" style="animation-duration:{dur}s;animation-delay:{.8 + i * 1.6}s" cx="{x}" cy="{land}" rx="8" ry="2" fill="none" stroke="#a9bccb"/></g>')

    # ---- things in the air
    def faller(shape, n, dur_rng, dx_rng, dy_rng, rot_rng, x_rng, y_rng, sw=(4, 14), op=1):
        for _ in range(n):
            dur = rnd.uniform(*dur_rng)
            parts.append(f'<g transform="translate({rnd.uniform(*x_rng):.0f} {rnd.uniform(*y_rng):.0f})">'
                         f'<g class="fall" style="--dx:{rnd.uniform(*dx_rng):.0f}px;--dy:{rnd.uniform(*dy_rng):.0f}px;--rot:{rnd.uniform(*rot_rng):.0f}deg;'
                         f'--sw:{rnd.choice([-1, 1]) * rnd.uniform(*sw):.0f}px;--o:{op};animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s">'
                         f'{shape(rnd)}</g></g>')

    needle = lambda r: f'<path d="M0 0 L{r.uniform(11, 17):.0f} -3" stroke="{r.choice(["#6f7f3c", "#8a6a48"])}" stroke-width="1.3" stroke-linecap="round"/>'
    faller(needle, 6, (14, 22), (-520, -300), (120, 240), (-400, 400), (W - 380, W - 60), (90, 200))

    if SEASON == "winter":
        flake = lambda r: f'<circle r="{r.uniform(1, 2.6):.1f}" fill="#ffffff" opacity="{r.uniform(.6, 1):.2f}"/>'
        faller(flake, 70, (9, 17), (-60, 40), (H + 20, H + 60), (0, 0), (0, W), (-60, -10), sw=(6, 18))
    elif SEASON == "spring":
        petal = lambda r: f'<path d="M0 0 C2 -3 6 -3 7 0 C6 3 2 3 0 0Z" fill="{r.choice(["#f6c6d4", "#f9dbe4", "#efb3c6"])}"/>'
        faller(petal, 26, (10, 18), (-420, -120), (200, 360), (-300, 300), (W - 520, W), (40, 200))
    elif SEASON == "autumn":
        leaf = lambda r: f'<path d="M0 0 C3 -5 11 -5 14 0 C11 5 3 5 0 0Z" fill="{r.choice(["#d9731a", "#b5481f", "#e0a030", "#9c5a2a"])}"/>'
        faller(leaf, 24, (11, 19), (-480, -140), (220, 380), (-500, 500), (60, W), (-30, 120))

    if SEASON == "summer" and not night:
        for _ in range(3):
            x, y = rnd.uniform(200, W - 200), rnd.uniform(60, 220)
            dur = rnd.uniform(16, 24)
            c = rnd.choice(["#e8590c", "#f2b33d", "#7aa0c8"])
            parts.append(f'<g transform="translate({x:.0f} {y:.0f})"><g class="fly" style="--ax:{rnd.uniform(-160, 160):.0f}px;--ay:{rnd.uniform(-50, 60):.0f}px;'
                         f'--bx:{rnd.uniform(-220, 220):.0f}px;--by:{rnd.uniform(-40, 80):.0f}px;--cx:{rnd.uniform(-160, 160):.0f}px;--cy:{rnd.uniform(-60, 40):.0f}px;animation-duration:{dur:.0f}s">'
                         f'<g class="flap"><path d="M0 0 C-9 -10 -12 2 0 2 C12 2 9 -10 0 0Z" fill="{c}"/><path d="M0 1 C-6 8 -3 10 0 3 C3 10 6 8 0 1Z" fill="{c}" opacity=".85"/></g>'
                         f'<path d="M0 -3 V5" stroke="#2a1c12" stroke-width="1.2"/></g></g>')

    if night:
        n_ff = 16 if SEASON == "summer" else (4 if SEASON == "winter" else 10)
        for _ in range(n_ff):
            x, y = rnd.uniform(60, W - 60), rnd.uniform(150, FLOOR + 30)
            dur = rnd.uniform(14, 26)
            parts.append(f'<g transform="translate({x:.0f} {y:.0f})"><g class="fly" style="--ax:{rnd.uniform(-60, 60):.0f}px;--ay:{rnd.uniform(-40, 30):.0f}px;'
                         f'--bx:{rnd.uniform(-90, 90):.0f}px;--by:{rnd.uniform(-30, 40):.0f}px;--cx:{rnd.uniform(-60, 60):.0f}px;--cy:{rnd.uniform(-50, 20):.0f}px;animation-duration:{dur:.0f}s">'
                         f'<g class="blink" style="animation-duration:{rnd.uniform(1.6, 3.2):.1f}s;animation-delay:-{rnd.uniform(0, 3):.1f}s">'
                         f'<circle r="9" fill="url(#firefly)"/><circle r="1.7" fill="#f7ffb0"/></g></g></g>')

    # ---- a ladybug walking along the top log of the E (warm seasons, daytime)
    if SEASON in ("spring", "summer") and not night:
        e = next(l for l in META["letters"] if l["name"] == "E")
        y_e = FLOOR - CAP + 1
        parts.append(f'<g transform="translate({e["x"] + 12:.1f} {y_e:.1f})"><g class="crawl" style="--len:{e["w"] - 40:.0f}px">'
                     f'<ellipse cx="0" cy="0" rx="6" ry="4.6" fill="#c92a2a"/><path d="M0 -4.6 V4.6" stroke="#2a1c12" stroke-width=".8"/>'
                     f'<circle cx="5.5" cy="-.5" r="2.6" fill="#2a1c12"/><circle cx="-2.5" cy="-1.6" r="1.1" fill="#2a1c12"/><circle cx="-2" cy="1.8" r="1.1" fill="#2a1c12"/>'
                     f'<circle cx="2" cy="-2" r=".9" fill="#2a1c12"/></g></g>')

    # ---- takeoff markup under VU
    x1, x2 = META["vu_span"][0] + 20, META["vu_span"][1] - 14
    dy, mid = FLOOR + 50, (META["vu_span"][0] + META["vu_span"][1]) / 2 + 3
    ai_t, ok_t = "AI proposal · W = 3.40 m", "✓ 3.40 m · checked by a person"
    ai_w, ok_w = len(ai_t) * 6.9 + 28, len(ok_t) * 6.9 + 28
    em = "#ff8c42" if night else EMBER
    okc, okbg = ("#8fd19e", "#173022") if night else (OK, "#eaf5e6")
    aibg, aitx = ("#3a1f10", "#ffb27a") if night else ("#fff1e6", "#b3420a")
    parts.append(f'''<g class="ext" stroke="{em}" stroke-width="1" stroke-dasharray="3 3" opacity=".8"><path d="M{x1:.1f} {FLOOR + 4} V{dy + 6}"/><path d="M{x2:.1f} {FLOOR + 2} V{dy + 6}"/></g>
<path class="dim" pathLength="100" d="M{x1:.1f} {dy} H{x2:.1f}" stroke="{em}" stroke-width="1.6" fill="none"/>
<g class="ext" fill="{em}"><path d="M{x1:.1f} {dy} l8 -3.5 v7z"/><path d="M{x2:.1f} {dy} l-8 -3.5 v7z"/></g>
<g class="ai"><rect x="{mid - ai_w / 2:.1f}" y="{dy - 12}" width="{ai_w:.0f}" height="24" rx="12" fill="{aibg}" stroke="{em}"/>
<text x="{mid:.1f}" y="{dy + 4}" text-anchor="middle" class="f-mono" font-size="11.5" fill="{aitx}">{ai_t}</text></g>
<g class="ok"><rect x="{mid - ok_w / 2:.1f}" y="{dy - 12}" width="{ok_w:.0f}" height="24" rx="12" fill="{okbg}" stroke="{okc}"/>
<text x="{mid:.1f}" y="{dy + 4}" text-anchor="middle" class="f-mono" font-size="11.5" fill="{okc}">{ok_t}</text></g>''')

    # ---- type
    parts.append(f'''<text x="72" y="64" class="f-mono rise" font-size="12.5" letter-spacing="3" fill="{muted}">AI ENGINEERING · AGENTS · AUTOMATION</text>
<text x="{W - (110 if night else 40)}" y="64" text-anchor="end" class="f-mono rise" font-size="12.5" letter-spacing="2" fill="{muted}">{LABEL.upper()} IN LANGLEY, BC</text>
<text x="72" y="{FLOOR + 56}" class="rise" style="animation-delay:.3s" font-size="20"><tspan class="f-sans-strong" fill="{ink}">AI tools for the work I actually do</tspan><tspan class="f-sans" fill="{ink2}"> · estimating, learning, research, games</tspan></text>''')

    title = "Mickey Vu — AI tools for the work I actually do"
    desc = (f"MICKEY spelled in mossy logs next to a wooden VU, {'at night under the moon and stars' if night else 'in daylight'}, in {SEASON}. "
            "An ember glows at the base, and a dimension under VU is proposed by AI and then checked by a person.")
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">{title}</title><desc id="d">{desc}</desc>
<defs>
<clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
<radialGradient id="dropfill" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#dfe9f0" stop-opacity=".8"/><stop offset="1" stop-color="#b8cad6" stop-opacity=".6"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffd08a" stop-opacity=".95"/><stop offset=".35" stop-color="#ff8a1e" stop-opacity=".5"/><stop offset="1" stop-color="#ff6a00" stop-opacity="0"/></radialGradient>
<radialGradient id="firefly"><stop offset="0" stop-color="#f4ff9a" stop-opacity=".9"/><stop offset=".4" stop-color="#d8f05a" stop-opacity=".35"/><stop offset="1" stop-color="#c8e040" stop-opacity="0"/></radialGradient>
<radialGradient id="moonglow"><stop offset="0" stop-color="#fff4d6" stop-opacity=".35"/><stop offset="1" stop-color="#fff4d6" stop-opacity="0"/></radialGradient>
<linearGradient id="snowground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="{'#c9d3e6' if night else '#ffffff'}" stop-opacity="{'.10' if night else '.7'}"/><stop offset="1" stop-color="{'#c9d3e6' if night else '#f7f9fc'}" stop-opacity="{'.16' if night else '.6'}"/></linearGradient>
<style>{font_css("sans", "sans-strong", "mono")}{css_common()}</style>
</defs>
<g clip-path="url(#card)">
<image width="{W}" height="{H}" href="data:image/webp;base64,{scene}"/>
{chr(10).join(parts)}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="{'#2a3040' if night else '#d8ccbf'}"/>
</svg>
'''


if __name__ == "__main__":
    for mode in ("day", "night"):
        out = A / f"banner-{mode}.svg"
        out.write_text(build(mode), encoding="utf-8")
        print(out.name, SEASON, out.stat().st_size // 1024, "KB")
