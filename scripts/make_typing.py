"""Build assets/typing.svg: a terminal line that types and erases phrases.

Pure SVG + CSS, no external service. Run: python scripts/make_typing.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

from svgkit import BARK, EMBER, LINE, MOSS, font_css

PHRASES = [
    "building AI agents that do real work",
    "AI prepares · a person checks · a person decides",
    "drawings → quantities → estimates",
    "also: language learning, research, small games",
    "local-first · tested · honest about limits",
]
SLOT = 4.0           # seconds per phrase
CHAR_W = 10.8        # px per character at 18px (forced with textLength)
X0 = 52              # where each phrase starts
W, H = 760, 52
BG = "#f7f3ef"

TOTAL = SLOT * len(PHRASES)


def pct(seconds: float) -> str:
    return f"{max(0.0, min(seconds, TOTAL)) / TOTAL * 100:.3f}%"


css = [
    font_css("mono"),
    ".m{font-size:18px}",
    ".blink{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}",
]
body = [
    f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="26" fill="{BG}" stroke="{LINE}"/>',
    f'<text x="24" y="32" class="m f-mono" fill="{MOSS}">❯</text>',
]

for i, phrase in enumerate(PHRASES):
    n = len(phrase)
    width = n * CHAR_W
    s = i * SLOT
    typed, erase, gone, end = s + 1.8, s + SLOT - 0.6, s + SLOT - 0.15, s + SLOT

    # cover slides right to reveal the text (typing), then back (erasing)
    move = [f"0%{',' + pct(s) if s else ''}{{transform:translateX(0)}}",
            f"{pct(typed)},{pct(erase)}{{transform:translateX({width:.1f}px)}}",
            f"{pct(gone)},100%{{transform:translateX(0)}}"]
    css.append(f"@keyframes t{i}{{{''.join(move)}}}")
    css.append(f".c{i}{{animation:t{i} {TOTAL:.0f}s infinite steps({n})}}")

    # this phrase's cursor is visible only during its own slot
    vis = []
    if s:
        vis.append(f"0%,{pct(s - 0.01)}{{opacity:0}}")
    vis.append(f"{pct(s)},{pct(end - 0.01)}{{opacity:1}}")
    if end < TOTAL:
        vis.append(f"{pct(end)},100%{{opacity:0}}")
    css.append(f"@keyframes v{i}{{{''.join(vis)}}}")
    css.append(f".k{i}{{opacity:0;animation:v{i} {TOTAL:.0f}s infinite steps(1)}}")

    # one group per phrase, visible only in its own slot, so covers never hide other phrases
    body.append(f'<g class="k k{i}">'
                f'<text x="{X0}" y="32" class="m f-mono" fill="{BARK}" textLength="{width:.1f}" '
                f'lengthAdjust="spacingAndGlyphs">{escape(phrase)}</text>'
                f'<g class="cv c{i}"><rect x="{X0}" y="6" width="{W}" height="40" fill="{BG}"/>'
                f'<rect x="{X0 + 2}" y="16" width="10" height="21" fill="{EMBER}" class="blink"/></g></g>')

# Reduced motion: show the second phrase, still, no cursor.
w1 = len(PHRASES[1]) * CHAR_W
css.append("@media (prefers-reduced-motion:reduce){.cv,.k,.blink{animation:none}"
           f".k1{{opacity:1}}.c1{{transform:translateX({w1:.1f}px)}}.c1 .blink{{opacity:0}}}}")

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
       f'role="img" aria-label="{escape(" / ".join(PHRASES))}">\n<style>{"".join(css)}</style>\n'
       + f'<clipPath id="pill"><rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="25"/></clipPath>\n'
       + body[0] + "\n" + body[1] + '\n<g clip-path="url(#pill)">\n' + "\n".join(body[2:]) + "\n</g>\n"
       + f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="26" fill="none" stroke="{LINE}"/>\n</svg>\n')

target = Path(__file__).resolve().parent.parent / "assets" / "typing.svg"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(svg, encoding="utf-8")
print("wrote", target)
