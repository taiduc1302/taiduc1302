"""Shared bits for the profile SVGs: embedded fonts and the palette.

Fonts: Inter (the design-reference-library token font), Fraunces for display
and numbers, JetBrains Mono for labels. All SIL OFL; see assets/fonts/LICENSES.
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"

# palette sampled from the wooden VU photo
PAPER = "#f2ede9"
PAPER_DEEP = "#e9e1d8"
CARD = "#f7f3ef"
LINE = "#ddd1c5"
BARK = "#2a1c12"
BARK_SOFT = "#5b4636"
DUST = "#8a7563"
MOSS = "#556b2f"
MOSS_LIGHT = "#8aa356"
EMBER = "#e8590c"
EMBER_SOFT = "#fff1e6"
OK = "#2f7d3b"
OK_SOFT = "#eaf5e6"

# earthy series colours for charts, in rank order
SERIES = ["#556b2f", "#8a5a33", "#d9731a", "#c8a96e", "#5d7285", "#a8553a"]

FAMILIES = {
    "display": "fraunces-display",
    "number": "fraunces-number",
    "sans": "inter-500",
    "sans-strong": "inter-650",
    "mono": "jbmono-500",
}


def font_css(*roles: str) -> str:
    """@font-face rules (base64 woff2) and a .f-<role> class for each role."""
    out = []
    for role in roles:
        data = base64.b64encode((FONTS / f"{FAMILIES[role]}.woff2").read_bytes()).decode()
        fam = f"pf-{role}"
        out.append(f"@font-face{{font-family:'{fam}';src:url(data:font/woff2;base64,{data}) format('woff2')}}")
        fallback = {"display": "Georgia,serif", "number": "Georgia,serif",
                    "mono": "Consolas,'SF Mono',Menlo,monospace"}.get(role, "'Segoe UI',Helvetica,Arial,sans-serif")
        out.append(f".f-{role}{{font-family:'{fam}',{fallback}}}")
    return "".join(out)
