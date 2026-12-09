"""Build assets/banner.svg: the wooden VU scene with type, motion and one takeoff markup.

Needs assets/scene.webp (scripts/make_scene.py) and assets/fonts (scripts/make_fonts.py).
Motion: falling water drops with splashes, a breathing ember with sparks, drifting
needles and leaves, and a Bluebeam-style dimension that an AI proposes and a
person checks. Everything still renders as a clean frame with reduced motion.

Run: python scripts/make_banner.py
"""
import base64
import random

from svgkit import (BARK, BARK_SOFT, DUST, EMBER, EMBER_SOFT, LINE, MOSS, OK, OK_SOFT, ROOT,
                    font_css)

W, H = 1280, 420
SCENE = ROOT / "assets" / "scene.webp"
OUT = ROOT / "assets" / "banner.svg"

# photo placement used by make_scene.py (raster x 1578 at 2x, scale 0.7749 at 2x, crop top 170)
PX, SC, TOP = 789.0, 0.38745, 170


def p(sx, sy):
    """Source photo pixel -> banner coordinate."""
    return PX + sx * SC, (sy - TOP) * SC


scene64 = base64.b64encode(SCENE.read_bytes()).decode()
rnd = random.Random(7)

# ---- water drops: (drip point, landing y)
drops = []
for i, ((sx, sy), land) in enumerate([((45, 520), 322), ((1197, 455), 333), ((862, 440), 256)]):
    x, y = p(sx, sy)
    dur = 4.2 + i * 1.1
    delay = 0.8 + i * 1.6
    fall = land - y
    drops.append(f'''
  <g style="--fall:{fall:.0f}px">
    <ellipse class="drop" style="animation-duration:{dur}s;animation-delay:{delay}s" cx="{x:.1f}" cy="{y:.1f}" rx="2.6" ry="3.4" fill="url(#dropfill)" stroke="#9fb4c4" stroke-width=".6"/>
    <ellipse class="splash" style="animation-duration:{dur}s;animation-delay:{delay}s" cx="{x:.1f}" cy="{land}" rx="9" ry="2.2" fill="none" stroke="#a9bccb" stroke-width="1"/>
  </g>''')

# ---- ember and sparks
ex, ey = p(512, 972)
sparks = []
for i in range(6):
    dx = rnd.uniform(-10, 14)
    dur = rnd.uniform(2.4, 3.6)
    delay = -rnd.uniform(0, dur)
    sparks.append(f'<circle class="spark" style="--dx:{dx:.0f}px;animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s" '
                  f'cx="{ex + rnd.uniform(-3, 3):.1f}" cy="{ey - 4:.1f}" r="{rnd.uniform(0.9, 1.6):.1f}" fill="#ffb347"/>')

# ---- drifting needles and leaves (start near the logo, drift left over the empty paper)
drift = []
leaf_path = "M0 0 C3 -4 9 -4 12 0 C9 4 3 4 0 0Z"
sprouts = [p(380, 330), p(930, 285), p(1180, 290), p(60, 395)]
for i in range(9):
    sx, sy = sprouts[i % 4]
    dur = rnd.uniform(13, 20)
    delay = -rnd.uniform(0, dur)
    dx = -rnd.uniform(320, 520)
    dy = rnd.uniform(140, 260)
    rot = rnd.choice([-1, 1]) * rnd.uniform(240, 520)
    if i % 3 == 0:
        shape = f'<path d="{leaf_path}" fill="{"#7f9a44" if i % 2 else "#94ad55"}"/>'
    else:
        shape = f'<path d="M0 0 L16 -3" stroke="{"#6f7f3c" if i % 2 else "#8a6a48"}" stroke-width="1.3" stroke-linecap="round"/>'
    drift.append(f'<g transform="translate({sx:.0f} {sy:.0f})"><g class="drift" style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;--rot:{rot:.0f}deg;'
                 f'animation-duration:{dur:.1f}s;animation-delay:{delay:.1f}s">{shape}</g></g>')

# ---- dimension across the logo base
x1, _ = p(300, 1010)
x2, _ = p(1100, 1000)
DY = 386
mid = (x1 + x2) / 2
AI_TXT, OK_TXT = "AI proposal · W = 3.40 m", "✓ 3.40 m · checked by a person"
ai_w, ok_w = len(AI_TXT) * 6.9 + 28, len(OK_TXT) * 6.9 + 28   # JetBrains Mono: 0.6 em advance

chips = ["takeoff", "estimate QA", "MCP agents", "human-in-the-loop"]
chip_svg, cx = [], 62
for i, c in enumerate(chips):
    w = len(c) * 7.2 + 24
    chip_svg.append(f'<g class="rise" style="animation-delay:{0.45 + i * 0.08:.2f}s">'
                    f'<rect x="{cx}" y="262" width="{w:.0f}" height="26" rx="13" fill="#fbf8f5" fill-opacity=".85" stroke="{LINE}"/>'
                    f'<text x="{cx + w / 2:.1f}" y="279.5" text-anchor="middle" class="f-mono" font-size="12" fill="{BARK_SOFT}">{c}</text></g>')
    cx += w + 8

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Mickey Vu — AI workflows for heavy-civil estimating</title>
<desc id="d">A wooden VU made of bark and moss stands on sand. Water drips from its sprouts, an ember glows at its base, needles drift past, and a dimension line under it is proposed by AI and then checked by a person.</desc>
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="18"/></clipPath>
  <radialGradient id="dropfill" cx=".35" cy=".3" r=".8">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#dfe9f0" stop-opacity=".8"/><stop offset="1" stop-color="#b8cad6" stop-opacity=".6"/>
  </radialGradient>
  <radialGradient id="glow">
    <stop offset="0" stop-color="#ffd08a" stop-opacity=".95"/><stop offset=".35" stop-color="#ff8a1e" stop-opacity=".5"/>
    <stop offset="1" stop-color="#ff6a00" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="textwash" x1="0" x2="1">
    <stop offset="0" stop-color="#f2ede9" stop-opacity=".75"/><stop offset=".45" stop-color="#f2ede9" stop-opacity=".35"/><stop offset=".62" stop-color="#f2ede9" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="vignette" cx=".62" cy=".45" r=".85">
    <stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#3b2a1e" stop-opacity=".10"/>
  </radialGradient>
  <style>
    {font_css("display", "sans", "sans-strong", "mono")}
    .rise{{animation:rise 1s cubic-bezier(.2,.7,.2,1) both}}
    @keyframes rise{{from{{opacity:0;transform:translateY(12px)}}}}
    .drop{{animation:drop 5s cubic-bezier(.55,0,1,.45) infinite;transform-box:fill-box;transform-origin:center top}}
    @keyframes drop{{0%{{opacity:0;transform:translateY(0) scale(.4)}}12%{{opacity:1;transform:translateY(0) scale(1,1)}}
      20%{{transform:translateY(0) scale(.9,1.25)}}38%{{opacity:1;transform:translateY(var(--fall)) scale(.8,1.3)}}39%,100%{{opacity:0;transform:translateY(var(--fall))}}}}
    .splash{{animation:splash 5s ease-out infinite;opacity:0;transform-box:fill-box;transform-origin:center}}
    @keyframes splash{{0%,37%{{opacity:0;transform:scale(.2)}}40%{{opacity:.9}}55%,100%{{opacity:0;transform:scale(1.6)}}}}
    .glow{{animation:breathe 2.6s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
    @keyframes breathe{{0%,100%{{opacity:.55;transform:scale(.85)}}50%{{opacity:1;transform:scale(1.2)}}}}
    .spark{{animation:spark 3s ease-out infinite;opacity:0}}
    @keyframes spark{{0%{{opacity:0;transform:translate(0,0)}}15%{{opacity:1}}100%{{opacity:0;transform:translate(var(--dx),-46px)}}}}
    .drift{{animation:drift 16s linear infinite;opacity:0}}
    @keyframes drift{{0%{{opacity:0;transform:translate(0,0) rotate(0)}}8%{{opacity:.9}}
      50%{{transform:translate(calc(var(--dx)*.5),calc(var(--dy)*.35)) rotate(calc(var(--rot)*.5))}}
      85%{{opacity:.7}}100%{{opacity:0;transform:translate(var(--dx),var(--dy)) rotate(var(--rot))}}}}
    .dim{{stroke-dasharray:100;animation:draw 1.1s ease-out 1.3s both}}
    @keyframes draw{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
    .ext{{animation:fadein .5s ease-out 1.2s both}}
    @keyframes fadein{{from{{opacity:0}}}}
    .ai{{animation:ai 9s ease-in-out 2.1s both}}
    @keyframes ai{{0%{{opacity:0}}6%,40%{{opacity:1}}48%,100%{{opacity:0}}}}
    .ok{{animation:okk 9s ease-in-out 2.1s both}}
    @keyframes okk{{0%,44%{{opacity:0;transform:translateY(3px)}}52%,100%{{opacity:1;transform:none}}}}
    @media (prefers-reduced-motion:reduce){{
      .rise,.dim,.ext,.glow,.ok{{animation:none}}.ai{{animation:none;opacity:0}}.ok{{opacity:1}}
      .drop,.splash,.spark{{animation:none;opacity:0}}.drift{{animation:none;opacity:0}}
    }}
  </style>
</defs>
<g clip-path="url(#card)">
  <image width="{W}" height="{H}" href="data:image/webp;base64,{scene64}" preserveAspectRatio="xMidYMid slice"/>
  <rect width="{W}" height="{H}" fill="url(#textwash)"/>
  <rect width="{W}" height="{H}" fill="url(#vignette)"/>

  <!-- ember -->
  <circle class="glow" cx="{ex:.1f}" cy="{ey:.1f}" r="15" fill="url(#glow)"/>
  {''.join(sparks)}

  <!-- drops and drifting needles -->
  {''.join(drops)}
  {''.join(drift)}

  <!-- takeoff markup: dimension across the logo base -->
  <g class="ext" stroke="{EMBER}" stroke-width="1" stroke-dasharray="3 3" opacity=".8">
    <path d="M{x1:.1f} 340 V{DY + 6}"/><path d="M{x2:.1f} 334 V{DY + 6}"/>
  </g>
  <path class="dim" pathLength="100" d="M{x1:.1f} {DY} H{x2:.1f}" stroke="{EMBER}" stroke-width="1.6" fill="none"/>
  <g class="ext" fill="{EMBER}">
    <path d="M{x1:.1f} {DY} l8 -3.5 v7z"/><path d="M{x2:.1f} {DY} l-8 -3.5 v7z"/>
  </g>
  <g class="ai">
    <rect x="{mid - ai_w / 2:.1f}" y="{DY - 12}" width="{ai_w:.0f}" height="24" rx="12" fill="{EMBER_SOFT}" stroke="{EMBER}"/>
    <text x="{mid:.1f}" y="{DY + 4}" text-anchor="middle" class="f-mono" font-size="11.5" fill="#b3420a">{AI_TXT}</text>
  </g>
  <g class="ok">
    <rect x="{mid - ok_w / 2:.1f}" y="{DY - 12}" width="{ok_w:.0f}" height="24" rx="12" fill="{OK_SOFT}" stroke="{OK}"/>
    <text x="{mid:.1f}" y="{DY + 4}" text-anchor="middle" class="f-mono" font-size="11.5" fill="{OK}">{OK_TXT}</text>
  </g>

  <!-- type -->
  <text x="62" y="98" class="f-mono rise" font-size="12.5" letter-spacing="3" fill="{DUST}">HEAVY CIVIL · AI · BRITISH COLUMBIA</text>
  <text x="56" y="192" class="f-display rise" style="animation-delay:.1s" font-size="96" letter-spacing="-1.5" fill="{BARK}">Mickey Vu</text>
  <text x="62" y="236" class="f-sans rise" style="animation-delay:.25s" font-size="24" fill="{MOSS}">AI workflows for heavy-civil estimating</text>
  {''.join(chip_svg)}
  <text x="62" y="336" class="f-sans rise" style="animation-delay:.8s" font-size="14" fill="{DUST}">Langley, BC · Canada</text>
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="18" fill="none" stroke="#d8ccbf"/>
</svg>
'''

OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT, f"{len(svg) // 1024} KB")
