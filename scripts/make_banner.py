"""Build assets/banner.svg around the wooden "VU" avatar.

The avatar's roots grow into the ground and turn into a storm pipe in profile
(manholes, a proposed length that a person then checks). Leaves are
contribution-graph squares drifting off the sprouts. Pure SVG + CSS; the avatar
is embedded as base64 so GitHub can show it inside an <img>.

Run: python scripts/make_banner.py
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AVATAR = ROOT / "assets" / "avatar.jpg"
OUT = ROOT / "assets" / "banner.svg"

W, H = 1200, 360
BG = "#f0ebe7"          # sampled from the avatar's background
GROUND = 292

# avatar placement: 460 px source scaled to the banner height
AV_SIZE = 372
AV_X, AV_Y = 790, -8
S = AV_SIZE / 460


def av(x, y):
    """Avatar pixel -> banner coordinate."""
    return AV_X + x * S, AV_Y + y * S


def pipe_y(x):
    return 326 + (x - 160) * 16 / 740


img64 = base64.b64encode(AVATAR.read_bytes()).decode()

# sprout tips on the avatar (source pixels), where leaves start
SPROUTS = [av(140, 128), av(332, 108), av(425, 108), av(22, 150)]
GREENS = ["#9be9a8", "#40c463", "#30a14e", "#216e39", "#7fb069"]

leaves = []
for i in range(14):
    sx, sy = SPROUTS[i % len(SPROUTS)]
    sx += (i * 7) % 13 - 6
    sy += (i * 5) % 11 - 5
    size = 8 + (i % 3) * 2
    color = GREENS[i % len(GREENS)]
    path = i % 3
    dur = 9 + (i % 4) * 1.7
    delay = -(i * 1.37) % dur          # negative: the scene is already in motion
    leaves.append(
        f'<rect class="leaf f{path}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.2f}s" '
        f'x="{sx:.0f}" y="{sy:.0f}" width="{size}" height="{size}" rx="2" fill="{color}"/>')

needles = []
for i in range(6):
    sx, sy = SPROUTS[(i + 1) % len(SPROUTS)]
    dur = 11 + i * 1.3
    delay = -(i * 2.1) % dur
    needles.append(
        f'<line class="leaf f{(i + 1) % 3}" style="animation-duration:{dur:.1f}s;animation-delay:{delay:.2f}s" '
        f'x1="{sx:.0f}" y1="{sy + 10:.0f}" x2="{sx + 14:.0f}" y2="{sy + 6:.0f}" stroke="#7d8f5a" stroke-width="1.6" stroke-linecap="round"/>')

mh = []
for n, x in enumerate([220, 520, 820], start=1):
    yb = pipe_y(x) + 5
    mh.append(f'<g class="mh" style="animation-delay:{2.3 + n * 0.15:.2f}s">'
              f'<rect x="{x - 8}" y="{GROUND}" width="16" height="{yb - GROUND:.0f}" fill="#f7f3ef" stroke="#3c4a5a" stroke-width="1.6"/>'
              f'<text x="{x}" y="{GROUND - 7}" text-anchor="middle" class="mono" font-size="11" fill="#6b7b8c">MH-{n}</text></g>')

ember = av(186, 356)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="t d">
<title id="t">Mickey Vu — AI workflows for heavy-civil estimating</title>
<desc id="d">The wooden VU logo. Its roots grow into the ground and become a storm pipe in profile; an AI proposes the pipe length and a person checks it. Green contribution squares drift off the sprouts like leaves.</desc>
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
  <radialGradient id="avfade" cx="0.5" cy="0.47" r="0.5">
    <stop offset="0.72" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <linearGradient id="avbottom" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0.76" stop-color="#fff"/><stop offset="0.86" stop-color="#000"/>
  </linearGradient>
  <mask id="avmask" maskContentUnits="objectBoundingBox">
    <rect width="1" height="1" fill="url(#avfade)"/>
  </mask>
  <mask id="avmask2" maskContentUnits="objectBoundingBox">
    <rect width="1" height="1" fill="url(#avbottom)"/>
  </mask>
  <linearGradient id="rootfade" gradientUnits="userSpaceOnUse" x1="1060" y1="0" x2="800" y2="0">
    <stop offset="0" stop-color="#4a3524"/><stop offset="0.55" stop-color="#5d4a3a"/><stop offset="1" stop-color="#3c4a5a"/>
  </linearGradient>
  <linearGradient id="soil" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#e2d6ca"/><stop offset="1" stop-color="#d8c8b8"/>
  </linearGradient>
  <linearGradient id="soilfade" x1="0" x2="1">
    <stop offset="0" stop-color="{BG}" stop-opacity="0.85"/><stop offset="0.35" stop-color="{BG}" stop-opacity="0"/>
  </linearGradient>
  <pattern id="hatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="10" stroke="#b9a48f" stroke-width="1" opacity="0.55"/>
  </pattern>
  <radialGradient id="glow">
    <stop offset="0" stop-color="#ffb347" stop-opacity="0.95"/><stop offset="0.4" stop-color="#ff8a00" stop-opacity="0.45"/>
    <stop offset="1" stop-color="#ff8a00" stop-opacity="0"/>
  </radialGradient>
  <filter id="paper" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>
    <feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.38  0 0 0 0 0.3  0 0 0 0.06 0"/>
  </filter>
  <style>
    .sans{{font-family:"Segoe UI",-apple-system,Helvetica,Arial,sans-serif}}
    .mono{{font-family:"Cascadia Code",Consolas,"SF Mono",Menlo,monospace}}
    .draw{{stroke-dasharray:100;animation:draw 2.2s ease-out both}}
    @keyframes draw{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
    .r1{{animation-delay:.3s}}.r2{{animation-delay:.55s}}.r3{{animation-delay:.8s}}.r4{{animation-delay:1s}}
    .pipe{{animation-delay:1.4s;animation-duration:2s}}
    .mh{{animation:pop .5s ease-out both}}
    @keyframes pop{{from{{opacity:0;transform:translateY(-6px)}}}}
    .dim{{animation:pop .6s ease-out 3.2s both}}
    .ai{{animation:ai 7s ease-in-out 3.4s both}}
    @keyframes ai{{0%{{opacity:0}}8%,55%{{opacity:1}}65%,100%{{opacity:0}}}}
    .ok{{animation:okk 7s ease-in-out 3.4s both}}
    @keyframes okk{{0%,58%{{opacity:0;transform:translateY(4px)}}68%,100%{{opacity:1;transform:none}}}}
    .hero{{animation:rise .9s ease-out both}}
    @keyframes rise{{from{{opacity:0;transform:translateY(10px)}}}}
    .h2{{animation-delay:.15s}}.h3{{animation-delay:.3s}}.h4{{animation-delay:.45s}}
    .ember{{animation:ember 2.4s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
    @keyframes ember{{0%,100%{{opacity:.55;transform:scale(.85)}}50%{{opacity:1;transform:scale(1.15)}}}}
    .leaf{{transform-box:fill-box;transform-origin:center;animation:f0 10s linear infinite;opacity:0}}
    .f1{{animation-name:f1}}.f2{{animation-name:f2}}
    @keyframes f0{{0%{{opacity:0;transform:translate(0,0) rotate(0)}}8%{{opacity:1}}
      30%{{transform:translate(-90px,40px) rotate(70deg)}}55%{{transform:translate(-170px,30px) rotate(-20deg)}}
      80%{{opacity:.9;transform:translate(-270px,95px) rotate(110deg)}}100%{{opacity:0;transform:translate(-330px,150px) rotate(160deg)}}}}
    @keyframes f1{{0%{{opacity:0;transform:translate(0,0) rotate(0)}}10%{{opacity:1}}
      35%{{transform:translate(-60px,70px) rotate(-60deg)}}60%{{transform:translate(-150px,90px) rotate(30deg)}}
      85%{{opacity:.8;transform:translate(-210px,160px) rotate(-90deg)}}100%{{opacity:0;transform:translate(-240px,190px) rotate(-120deg)}}}}
    @keyframes f2{{0%{{opacity:0;transform:translate(0,0) rotate(0)}}10%{{opacity:1}}
      40%{{transform:translate(-120px,-10px) rotate(90deg)}}70%{{opacity:.9;transform:translate(-260px,40px) rotate(20deg)}}
      100%{{opacity:0;transform:translate(-420px,90px) rotate(200deg)}}}}
    @media (prefers-reduced-motion:reduce){{
      .draw,.mh,.dim,.hero,.ember,.ai{{animation:none}}
      .ai{{opacity:0}}.ok{{animation:none;opacity:1}}.leaf{{animation:none;opacity:.9}}
    }}
  </style>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{BG}"/>
  <rect width="{W}" height="{H}" filter="url(#paper)"/>

  <!-- soil in section -->
  <rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#soil)"/>
  <rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#hatch)"/>
  <rect x="0" y="{GROUND}" width="{W}" height="{H - GROUND}" fill="url(#soilfade)"/>
  <path d="M0 {GROUND} H{W}" stroke="#8b7560" stroke-width="1.5"/>
  <text x="28" y="{H - 12}" class="mono" font-size="10" fill="#9c8670" letter-spacing="1">PROFILE · NTS · SYNTHETIC</text>

  <!-- the wooden VU -->
  <g mask="url(#avmask2)"><g mask="url(#avmask)">
    <image x="{AV_X}" y="{AV_Y}" width="{AV_SIZE}" height="{AV_SIZE}" href="data:image/jpeg;base64,{img64}"/>
  </g></g>
  <circle class="ember" cx="{ember[0]:.0f}" cy="{ember[1]:.0f}" r="16" fill="url(#glow)"/>

  <!-- roots that turn into a pipe -->
  <g fill="none" stroke="url(#rootfade)" stroke-linecap="round">
    <path class="draw r1" pathLength="100" stroke-width="5" d="M{av(160, 372)[0]:.0f} {GROUND} C{av(150, 395)[0]:.0f} 312 870 322 842 328 S800 {pipe_y(800):.0f} 770 {pipe_y(770) - 1:.0f}"/>
    <path class="draw r2" pathLength="100" stroke-width="4" d="M{av(330, 368)[0]:.0f} {GROUND - 2} C{av(320, 400)[0]:.0f} 316 960 330 900 {pipe_y(900):.0f}"/>
    <path class="draw r3" pathLength="100" stroke-width="2" d="M{av(190, 372)[0]:.0f} {GROUND} C{av(215, 392)[0]:.0f} 310 990 318 1010 334"/>
    <path class="draw r3" pathLength="100" stroke-width="2" d="M{av(360, 366)[0]:.0f} {GROUND - 2} C{av(400, 380)[0]:.0f} 304 1120 316 1150 328"/>
    <path class="draw r4" pathLength="100" stroke-width="1.5" d="M{av(120, 372)[0]:.0f} {GROUND} C870 304 850 300 830 312"/>
    <path class="draw r4" pathLength="100" stroke-width="1.5" d="M{av(300, 366)[0]:.0f} {GROUND - 2} C980 300 950 304 940 318"/>
  </g>

  <!-- storm pipe in profile -->
  <g fill="none" stroke-linecap="round">
    <path class="draw pipe" pathLength="100" d="M900 {pipe_y(900):.1f} L160 {pipe_y(160):.1f}" stroke="#3c4a5a" stroke-width="10"/>
    <path class="draw pipe" pathLength="100" d="M900 {pipe_y(900):.1f} L160 {pipe_y(160):.1f}" stroke="#a9b8c6" stroke-width="5"/>
  </g>
  {''.join(mh)}
  <text x="670" y="{H - 8}" text-anchor="middle" class="mono dim" font-size="10" fill="#6b7b8c">Ø450 STM</text>

  <!-- proposed length, then a person checks it -->
  <g class="dim">
    <path d="M220 308 H520 M220 302 V314 M520 302 V314" stroke="#d97706" stroke-width="1.6" fill="none"/>
  </g>
  <g class="ai">
    <rect x="262" y="297" width="216" height="22" rx="6" fill="#fff7ed" stroke="#f59e0b"/>
    <text x="370" y="312" text-anchor="middle" class="mono" font-size="12" fill="#b45309">AI proposal · L = 128.4 m</text>
  </g>
  <g class="ok">
    <rect x="252" y="297" width="236" height="22" rx="6" fill="#ecfdf5" stroke="#10b981"/>
    <text x="370" y="312" text-anchor="middle" class="mono" font-size="12" fill="#047857">✓ 128.4 m · checked by a person</text>
  </g>

  <!-- leaves: contribution squares and needles -->
  {''.join(needles)}
  {''.join(leaves)}

  <!-- name -->
  <text x="56" y="118" class="sans hero" font-size="62" font-weight="700" fill="#2b2119">Mickey Vu</text>
  <text x="59" y="162" class="sans hero h2" font-size="24" fill="#4f6b2c">AI workflows for heavy-civil estimating</text>
  <text x="59" y="204" class="mono hero h3" font-size="15" fill="#86684b">takeoff · estimate QA · MCP agents · human-in-the-loop</text>
  <text x="59" y="238" class="mono hero h4" font-size="13" fill="#a08c7a">Langley, BC · Canada</text>
</g>
<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="none" stroke="#d9cfc5"/>
</svg>
'''

OUT.write_text(svg, encoding="utf-8")
print("wrote", OUT, f"{len(svg) // 1024} KB")
