"""Build the banner scenes: MIKE built from real pieces of the wooden VU photo, next to the VU.

The letters come from scripts/wood_letters.py (real log sections, moss and
debris cut from the photo). This script lays the sand, blends the VU photo in
on the same floor, adds shadows, and grades a night version.

Outputs (2x raster of a 1400x440 banner):
  assets/scene-day.webp, assets/scene-night.webp, assets/scene.json (positions for overlays)

Run: python scripts/make_scene.py path/to/vu-photo   (the 1254 px square original)
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

import wood_letters

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

K = 2                      # raster scale
W, H = 1400, 440           # banner, css px
FLOOR = 338                # css y where letters stand
CAP = 250                  # css cap height (same as the VU in the photo)
X0 = 76                    # css x where MIKE starts
RNG = np.random.default_rng(11)

# --------------------------------------------------------------------------- scene
def build(src_path: Path) -> None:
    src = Image.open(src_path).convert("RGB")
    RW, RH = W * K, H * K
    lrgb, lalpha, logs_alpha, meta = wood_letters.render(src, FLOOR * K, CAP * K, X0 * K, K, (RW, RH))

    # background: per-row median of the photo's left edge, stretched
    s_vu = CAP / 745                       # photo letter height -> cap height (css)
    edge = np.asarray(src.crop((0, 0, 50, src.height)), np.float32)
    rows = np.median(edge, axis=1)
    rows = gaussian_filter(rows, (28, 0))
    # map photo rows into banner rows: photo row 1000 sits on the floor
    ys = (np.arange(RH) / K - FLOOR) / s_vu + 1000
    ys = np.clip(ys, 0, src.height - 1)
    bgcol = np.stack([np.interp(ys, np.arange(src.height), rows[:, c]) for c in range(3)], 1)
    bg = np.repeat(bgcol[:, None, :], RW, 1).astype(np.float32) / 255

    # sand specks
    floor_px = int((FLOOR - 14) * K)
    n = 5200
    sx = RNG.uniform(0, RW, n); depth = RNG.random(n) ** .7
    sy = floor_px + depth * (RH - floor_px)
    shades = np.array([[120, 95, 70], [150, 125, 100], [95, 75, 55], [185, 170, 155]]) / 255
    sc = shades[RNG.integers(0, 4, n)]
    al = RNG.uniform(.10, .35, n) * (.4 + depth)
    for i in range(n):
        x0, y0 = int(sx[i]), int(sy[i])
        if y0 >= RH:
            continue
        bg[y0, x0] = bg[y0, x0] * (1 - al[i]) + sc[i] * al[i]
    bg = gaussian_filter(bg, (.6, .6, 0))

    # the VU photo, blended in on the same floor
    vu_left = meta["mickey_end"] + .26 * CAP           # css x of the V's left edge
    px = vu_left - 95 * s_vu
    py = FLOOR - 1000 * s_vu
    pw = round(src.width * s_vu * K)
    photo = np.asarray(src.resize((pw, pw), Image.LANCZOS), np.float32) / 255
    ox, oy = round(px * K), round(py * K)
    mask = np.ones((pw, pw), np.float32)
    f = int(26 * K)
    ramp = np.linspace(0, 1, f)
    mask[:, :f] *= ramp; mask[:, -f:] *= ramp[::-1]; mask[:f, :] *= ramp[:, None]
    x0, y0 = max(ox, 0), max(oy, 0)
    x1, y1 = min(ox + pw, RW), min(oy + pw, RH)
    sub = photo[y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    msk = mask[y0 - oy:y1 - oy, x0 - ox:x1 - ox, None]
    bg[y0:y1, x0:x1] = bg[y0:y1, x0:x1] * (1 - msk) + sub * msk
    # matte of the VU itself (its paper background is even, so distance from it works)
    vu_alpha = np.zeros((RH, RW), np.float32)
    ref = bgcol[y0:y1][:, None, :] / 255
    dist_bg = np.abs(sub - ref).max(2)
    dark = np.clip((.62 - sub.mean(2)) / .14, 0, 1)            # bark and moss, not sand or shadows
    vu_alpha[y0:y1, x0:x1] = np.clip((dist_bg - .07) / .14, 0, 1) * dark * msk[..., 0]
    vu_alpha = gaussian_filter(vu_alpha, .8)

    # soft ground shadow under MICKEY
    fy = int(FLOOR * K)
    contact = np.zeros_like(lalpha)
    band = logs_alpha[fy - int(CAP * K * .25):fy + 4].max(0)
    contact[fy - 6:fy + 10] = band
    shadow = gaussian_filter(contact, (10, 22)) * 1.6
    wgt = np.clip((np.arange(RH)[:, None] - (fy - 60 * K)) / (60 * K), 0, 1)
    ao = gaussian_filter(logs_alpha, 26) * .30 * wgt
    shade = np.clip(1 - .45 * shadow - ao, .35, 1)
    bg *= shade[..., None]

    day = bg * (1 - lalpha[..., None]) + lrgb * lalpha[..., None]
    day = np.clip(day + RNG.normal(0, .012, (RH, RW, 1)).astype(np.float32), 0, 1)

    # night: the bright paper becomes a deep sky, the wood keeps its texture; warm ember light
    key = 1 - np.maximum(lalpha, vu_alpha)[..., None]          # 0 wood .. 1 paper/sand
    yy = np.linspace(0, 1, RH, dtype=np.float32)[:, None, None]
    sky = np.array([.045, .060, .115], np.float32) * (1 - yy) + np.array([.11, .115, .15], np.float32) * yy
    floor_mix = np.clip((yy - FLOOR / H + .02) * 6, 0, 1)
    ground = day * np.array([.20, .21, .27], np.float32)
    back = sky * (1 - floor_mix) + ground * floor_mix
    wood = day * np.array([.50, .52, .66], np.float32)
    night = wood * (1 - key) + back * key
    ex, ey = px + 512 * s_vu, py + 972 * s_vu
    gy, gx = np.mgrid[0:RH, 0:RW]
    dist = np.hypot(gx - ex * K, gy - ey * K) / K
    warm = np.exp(-(dist / 110) ** 2)[..., None] * np.array([.60, .32, .10], np.float32)
    night = np.clip(night + warm * (.22 + .45 * (1 - key)), 0, 1)

    ASSETS.mkdir(exist_ok=True)
    for name, arr, q in (("scene-day.webp", day, 80), ("scene-night.webp", night, 78)):
        Image.fromarray((arr * 255).astype(np.uint8)).save(ASSETS / name, "WEBP", quality=q, method=6)
        print(name, (ASSETS / name).stat().st_size // 1024, "KB")

    def photo_xy(sx_, sy_):
        return [round(px + sx_ * s_vu, 1), round(py + sy_ * s_vu, 1)]

    meta.update({
        "W": W, "H": H, "floor": FLOOR, "cap": CAP,
        "ember": photo_xy(512, 972),
        "vu_sprouts": [photo_xy(380, 330), photo_xy(930, 285), photo_xy(1180, 290), photo_xy(60, 395)],
        "vu_drips": [photo_xy(45, 520), photo_xy(1197, 455), photo_xy(862, 440)],
        "vu_tops": [photo_xy(165, 272), photo_xy(770, 330), photo_xy(1048, 335), photo_xy(722, 545)],
        "vu_span": [round(vu_left, 1), round(px + 1215 * s_vu, 1)],
    })
    (ASSETS / "scene.json").write_text(json.dumps(meta, indent=1), encoding="utf-8")
    print("scene.json written")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
