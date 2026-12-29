"""Cut small static woff2 fonts for the profile SVGs from the OFL variable fonts.

Source fonts (SIL Open Font License, from github.com/google/fonts):
  Inter[opsz,wght].ttf, Fraunces[SOFT,WONK,opsz,wght].ttf, JetBrainsMono[wght].ttf
Save them as Inter.ttf, Fraunces.ttf and JetBrainsMono.ttf, and their licences as OFL-<font>.txt.
Run: python scripts/make_fonts.py <folder with the three .ttf files>
Output: assets/fonts/*.woff2 (Latin subset), licences in assets/fonts/LICENSES/.
"""
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "fonts"

UNICODES = (list(range(0x20, 0x7F)) + list(range(0xA0, 0x100))
            + [0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026,
               0x2190, 0x2192, 0x2713, 0x276F, 0x00B7])

FONTS = {
    "fraunces-display": ("Fraunces.ttf", {"wght": 640, "opsz": 144, "SOFT": 100, "WONK": 0}),
    "fraunces-number": ("Fraunces.ttf", {"wght": 560, "opsz": 72, "SOFT": 100, "WONK": 0}),
    "inter-500": ("Inter.ttf", {"wght": 500, "opsz": 24}),
    "inter-650": ("Inter.ttf", {"wght": 650, "opsz": 24}),
    "jbmono-500": ("JetBrainsMono.ttf", {"wght": 500}),
}


def main(src: Path) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, (file, axes) in FONTS.items():
        font = TTFont(src / file)
        static = instancer.instantiateVariableFont(font, axes)
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = ["kern", "liga", "calt", "ss01", "tnum", "lnum", "pnum", "case"]
        opts.name_IDs = ["*"]
        opts.notdef_outline = True
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=UNICODES)
        sub.subset(static)
        target = OUT / f"{name}.woff2"
        static.flavor = "woff2"
        static.save(target)
        print(f"{target.name}: {target.stat().st_size // 1024} KB")
    lic = OUT / "LICENSES"
    lic.mkdir(exist_ok=True)
    for f in src.glob("OFL-*.txt"):
        (lic / f.name).write_bytes(f.read_bytes())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
