"""Build assets/scene.webp: the wooden VU photo extended into a wide banner scene.

The photo sits on the right; to its left the same paper-and-floor background
continues (per-row median colour of the photo's left edge, fine grain, and a
few mirrored strips of the real floor so the ground keeps its texture).

Run: python scripts/make_scene.py path/to/source-image
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "scene.webp"

W, H = 2560, 840            # 2x of the 1280x420 banner
CROP_TOP = 170              # source rows above this are empty paper
PHOTO_RIGHT_PAD = 10        # raster px between photo and right edge
FEATHER = 90                # raster px of left-edge blend


def main(src: Path) -> None:
    im = Image.open(src).convert("RGB")
    sw, sh = im.size
    crop = im.crop((0, CROP_TOP, sw, sh))
    scale = H / crop.height
    photo = crop.resize((round(crop.width * scale), H), Image.LANCZOS)
    pw = photo.width
    px = W - pw - PHOTO_RIGHT_PAD

    # 1) background: per-row median colour of the photo's left 60 px
    edge = photo.crop((0, 0, 60, H))
    rows = []
    for y in range(H):
        px_row = sorted(edge.getpixel((x, y)) for x in range(60))
        rows.append(px_row[30])
    bg = Image.new("RGB", (W, H))
    col = Image.new("RGB", (1, H))
    for y, c in enumerate(rows):
        col.putpixel((0, y), c)
    col = col.filter(ImageFilter.GaussianBlur(28))
    bg = col.resize((W, H), Image.BILINEAR)

    # 2) sand: random specks on the floor, denser towards the front
    floor_top = round((880 - CROP_TOP) * scale)
    rnd = random.Random(13)
    draw = ImageDraw.Draw(bg, "RGBA")
    for _ in range(1700):
        x = rnd.uniform(0, px + FEATHER)
        depth = rnd.random() ** 0.7
        y = floor_top + depth * (H - floor_top)
        r = rnd.uniform(0.6, 1.6) * (0.6 + depth)
        shade = rnd.choice([(120, 95, 70), (150, 125, 100), (95, 75, 55), (185, 170, 155)])
        a = int(rnd.uniform(25, 90) * (0.4 + depth))
        draw.ellipse((x - r, y - r * 0.6, x + r, y + r * 0.6), fill=(*shade, a))
    sand = bg.crop((0, floor_top, W, H)).filter(ImageFilter.GaussianBlur(0.6))
    bg.paste(sand, (0, floor_top))

    # 3) photo with a feathered left edge
    m = Image.new("L", (pw, H), 255)
    grad = Image.linear_gradient("L").rotate(90, expand=True).resize((FEATHER, H))  # left dark -> right light
    m.paste(grad, (0, 0))
    bg.paste(photo, (px, 0), m)

    # 4) a little grain everywhere so the join disappears
    noise = Image.effect_noise((W, H), 3).convert("RGB")
    bg = ImageChops.add(bg, noise, scale=1.0, offset=-128)

    OUT.parent.mkdir(exist_ok=True)
    bg.save(OUT, "WEBP", quality=80, method=6)
    print("wrote", OUT, OUT.stat().st_size // 1024, "KB; photo x =", px, "scale =", round(scale, 4))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
