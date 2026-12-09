"""Build the banner scenes: MICKEY carved from logs next to the real wooden VU photo.

Each letter of MICKEY is a few bent logs. A log is rendered as a lit cylinder
whose bark is sampled from the VU photo (grain running along the log), with moss
on the upward-facing parts, contact shadows where logs meet and soft shadows
on the sand. The VU photo is blended in on the same floor.

Outputs (2x raster of a 1400x440 banner):
  assets/scene-day.webp, assets/scene-night.webp, assets/scene.json (positions for overlays)

Run: python scripts/make_scene.py path/to/vu-photo   (the 1254 px square original)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

K = 2                      # raster scale
W, H = 1400, 440           # banner, css px
FLOOR = 338                # css y where letters stand
CAP = 205                  # css cap height
X0 = 70                    # css x where MICKEY starts
THICK = 0.23               # log diameter / cap height
GAP = 0.10                 # gap between letters / cap height
RNG = np.random.default_rng(11)

# --------------------------------------------------------------------------- letters
# Strokes in letter units: x in [0, width], y 0 (top) .. 1 (baseline). (p0, p1, bend)
R = THICK / 2


def letters():
    t, b = R, 1 - R
    return [
        ("M", 0.92, [((R + .01, b), (R + .03, t), -.02), ((.92 - R - .02, b), (.92 - R - .03, t), .02),
                     ((R + .07, t + .02), (.46, .70), .03), ((.46, .70), (.92 - R - .07, t + .02), .03)]),
        ("I", 0.24, [((.12, b), (.13, t), .015)]),
        ("C", 0.74, "arc"),
        ("K", 0.64, [((R + .01, b), (R, t), -.015), ((R + .06, .58), (.64 - R, t), -.03),
                     ((R + .13, .47), (.64 - R + .01, b), .03)]),
        ("E", 0.58, [((R, b), (R, t), .01), ((R + .02, t), (.58 - R, t + .01), -.01),
                     ((R + .02, .5), (.58 - R - .06, .5), .01), ((R + .02, b), (.58 - R + .01, b), 0)]),
        ("Y", 0.70, [((R, t), (.35, .56), .03), ((.70 - R, t), (.35, .56), -.03), ((.35, .53), (.355, b), .01)]),
    ]


def quad(p0, p1, bend, n):
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    cx, cy = (x0 + x1) / 2 - dy / L * bend * L, (y0 + y1) / 2 + dx / L * bend * L
    s = np.linspace(0, 1, n)[:, None]
    return (1 - s) ** 2 * np.array([x0, y0]) + 2 * (1 - s) * s * np.array([cx, cy]) + s ** 2 * np.array([x1, y1])


def c_arc(n):
    cx, rx, ry = .405, .29, .5 - R
    a = np.radians(np.linspace(318, 42, n))
    return np.stack([cx + rx * np.cos(a), .5 + ry * np.sin(a)], 1)


# --------------------------------------------------------------------------- bark
def bark_texture(src: Image.Image) -> np.ndarray:
    """Tileable bark detail (float RGB 0..1) with the photo's own shading removed."""
    crop = np.asarray(src.crop((965, 380, 1085, 790)).convert("RGB"), dtype=np.float32) / 255
    low = gaussian_filter(crop, (22, 22, 0))
    detail = crop / np.maximum(low, 1e-3) * crop.reshape(-1, 3).mean(0)
    scale = CAP * K / 745 * 1.45             # photo letter height 745 px -> our cap height, a bit coarser
    img = Image.fromarray((np.clip(detail, 0, 1) * 255).astype(np.uint8))
    img = img.resize((max(8, round(img.width * scale)), max(8, round(img.height * scale))), Image.LANCZOS)
    a = np.asarray(img, dtype=np.float32) / 255
    # make it periodic along the grain by cross-fading the ends (no mirror seams)
    f = a.shape[0] // 5
    ramp = np.linspace(0, 1, f, dtype=np.float32)[:, None, None]
    body = a[:-f].copy()
    body[:f] = a[:f] * ramp + a[-f:] * (1 - ramp)
    return body


def render_letters(tex: np.ndarray):
    RW, RH = W * K, H * K
    rgb = np.zeros((RH, RW, 3), np.float32)
    alpha = np.zeros((RH, RW), np.float32)
    cap = CAP * K
    rad = R * cap
    light = np.array([-.45, -.75, .55]); light /= np.linalg.norm(light)
    half = light + np.array([0, 0, 1.0]); half /= np.linalg.norm(half)
    moss_field = gaussian_filter(RNG.random((RH, RW)).astype(np.float32), 9)
    moss_field = (moss_field - moss_field.min()) / (np.ptp(moss_field) + 1e-6)
    moss_fine = gaussian_filter(RNG.random((RH, RW)).astype(np.float32), 1.5)
    moss_fine = (moss_fine - moss_fine.min()) / (np.ptp(moss_fine) + 1e-6)
    th, tw = tex.shape[:2]
    lum_mean = float(tex.mean())
    meta = {"letters": [], "tops": []}
    x = X0 * K
    top_y = (FLOOR - CAP) * K
    for li, (name, width, strokes) in enumerate(letters()):
        if strokes == "arc":
            polys = [c_arc(400)]
        else:
            polys = [quad(p0, p1, bend * 1.9, 300) for p0, p1, bend in strokes]
        for si, poly in enumerate(polys):
            pts = poly * cap + np.array([x, top_y])
            seg = np.diff(pts, axis=0)
            seglen = np.hypot(seg[:, 0], seg[:, 1])
            ulen = np.concatenate([[0], np.cumsum(seglen)])
            tang = np.vstack([seg, seg[-1:]]); tang /= np.linalg.norm(tang, axis=1, keepdims=True)
            # slightly uneven thickness along the log
            phase = RNG.uniform(0, 6.28)
            rloc = rad * (1 + .08 * np.sin(ulen / (cap * .33) + phase) + .045 * np.sin(ulen / (cap * .09) + phase * 2))
            x0, y0 = (pts.min(0) - rad * 1.2).astype(int)
            x1, y1 = (pts.max(0) + rad * 1.2).astype(int)
            x0, y0 = max(x0, 0), max(y0, 0)
            yy, xx = np.mgrid[y0:y1, x0:x1]
            q = np.stack([xx.ravel() + .5, yy.ravel() + .5], 1)
            d, idx = cKDTree(pts).query(q, distance_upper_bound=rad * 1.15)
            ok = np.isfinite(d)
            q, d, idx = q[ok], d[ok], idx[ok]
            r = rloc[idx]
            inside = d < r + 1
            q, d, idx, r = q[inside], d[inside], idx[inside], r[inside]
            vec = q - pts[idx]
            nxy = vec / r[:, None]
            nxy *= np.minimum(1, .999 / np.maximum(np.linalg.norm(nxy, axis=1), 1e-6))[:, None]
            nz = np.sqrt(np.clip(1 - (nxy ** 2).sum(1), 0, 1))
            n = np.column_stack([nxy, nz])
            diff = np.clip(n @ light, 0, 1)
            spec = np.clip(n @ half, 0, 1) ** 24
            shade = .40 + 1.10 * diff + .22 * spec
            shade *= .55 + .45 * np.sqrt(nz)          # darker towards the silhouette
            # texture coordinates: along the log (continuing over the rounded ends), and around it
            along = (vec * tang[idx]).sum(1)
            perp = tang[idx, 0] * vec[:, 1] - tang[idx, 1] * vec[:, 0]
            theta = np.arcsin(np.clip(perp / r, -1, 1))
            tu = (ulen[idx] + along + li * 211 + si * 97).astype(int) % th
            tv = np.clip(theta * r * .68 + tw / 2, 0, tw - 1).astype(int)
            texel = tex[tu, tv]
            lum = texel.mean(1)
            shade *= .72 + .75 * (lum - lum_mean)       # relief: dark furrows, raised plates
            col = texel * shade[:, None] * np.array([1.22, 1.10, .98])
            # moss on upward-facing bark
            px_, py_ = q[:, 0].astype(int), q[:, 1].astype(int)
            up = np.clip(-n[:, 1] * 1.1 + .35, 0, 1)
            m = np.clip((moss_field[py_, px_] - .44) * 5, 0, 1) * up
            m *= np.clip((moss_fine[py_, px_] - .45) * 8, 0, 1) * .85 + .15
            moss_col = np.array([.34, .46, .15]) + (moss_fine[py_, px_][:, None] - .5) * np.array([.25, .3, .12])
            col = col * (1 - m[:, None]) + moss_col * shade[:, None] * m[:, None] * 1.1
            a = np.clip(r - d + .5, 0, 1)
            # contact shadow on logs already drawn under this one
            sm = np.zeros((y1 - y0, x1 - x0), np.float32)
            sm[py_ - y0, px_ - x0] = a
            soft = gaussian_filter(sm, rad * .18)
            region = (slice(y0, y1), slice(x0, x1))
            rgb[region] *= (1 - .55 * soft * (1 - sm))[..., None]
            prev = alpha[py_, px_]
            rgb[py_, px_] = col * a[:, None] + rgb[py_, px_] * (1 - a[:, None])
            alpha[py_, px_] = np.maximum(prev, a)
            # remember the upward ends of logs for sprouts and snow
            for end in (pts[0], pts[-1]):
                if end[1] < top_y + cap * .2:
                    meta["tops"].append([round(end[0] / K, 1), round((end[1] - rad * .9) / K, 1)])
        meta["letters"].append({"name": name, "x": round(x / K, 1), "w": round(width * CAP, 1)})
        x += (width + GAP) * cap
    meta["mickey_end"] = round(x / K - GAP * CAP, 1)
    return rgb, alpha, meta


# --------------------------------------------------------------------------- scene
def build(src_path: Path) -> None:
    src = Image.open(src_path).convert("RGB")
    tex = bark_texture(src)
    lrgb, lalpha, meta = render_letters(tex)
    RW, RH = W * K, H * K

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
    vu_left = meta["mickey_end"] + .30 * CAP           # css x of the V's left edge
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
    band = lalpha[fy - int(CAP * K * .25):fy + 4].max(0)
    contact[fy - 6:fy + 10] = band
    shadow = gaussian_filter(contact, (10, 22)) * 1.6
    wgt = np.clip((np.arange(RH)[:, None] - (fy - 60 * K)) / (60 * K), 0, 1)
    ao = gaussian_filter(lalpha, 26) * .30 * wgt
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
