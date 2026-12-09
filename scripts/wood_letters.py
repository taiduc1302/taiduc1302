"""MIKE built from real pieces of the wooden VU photo.

The photo has an even paper background, so logs, moss and floor debris can be
cut out with a simple matte. Straight sections of the U's arms and the V's left
arm become "log blanks" (rounded top end kept, base cut straight); letters are
assembled from them, with real moss at the joints and real pine needles and a
cone at the bases.

render(src, floor_y, cap, x0, k) -> (rgb, alpha, shadow_alpha, meta), raster coordinates.
"""
import math

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def _matte(src: Image.Image) -> Image.Image:
    a = np.asarray(src.convert("RGB"), np.float32) / 255
    bg = np.median(a[:, :40], axis=1)
    d = np.abs(a - bg[:, None, :]).max(2)
    alpha = np.clip((d - .06) / .12, 0, 1)
    return Image.fromarray((np.dstack([a, alpha]) * 255).astype(np.uint8), "RGBA")


def _clear(img: Image.Image, boxes) -> Image.Image:
    arr = np.asarray(img).copy()
    for x0, y0, x1, y1 in boxes:
        arr[y0:y1, x0:x1, 3] = 0
    return Image.fromarray(arr, "RGBA")


def blanks(src: Image.Image) -> dict:
    """Upright log blanks (cap at the top), at source resolution: (image, trunk x-range)."""
    full = _matte(src)
    # A: right arm of the U (cap and a moss strip)
    A = _clear(full.crop((905, 300, 1118, 800)), [(0, 0, 40, 45)])
    # C: left arm of the V, stood upright (both sprouts and the water drop)
    c = full.crop((60, 230, 520, 780)).rotate(-25, resample=Image.BICUBIC, expand=True)
    c = _clear(c, [(415, 420, 650, 694), (0, 0, 175, 140), (0, 240, 175, 694), (425, 0, 650, 190), (425, 275, 650, 694)])
    C = c.crop((125, 60, 515, 575))
    Cs = _clear(C, [(0, 0, 52, 515), (292, 0, 390, 515)])     # same log, sprouts trimmed
    return {"A": (A, (0, 213)), "C": (C, (50, 290)), "Cs": (Cs, (50, 290))}


def cutouts(src: Image.Image) -> dict:
    full = _matte(src)
    arr = np.asarray(full).astype(np.float32) / 255
    rgb, al = arr[..., :3], arr[..., 3]
    lum = rgb.mean(2)
    # floor debris: keep needles, cone, twigs; drop the grey sand
    deb = al * np.clip((.55 - lum) / .12, 0, 1)
    green = rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2])
    moss = np.clip((green + .005) / .035, 0, 1) * np.clip((.72 - lum) / .2, 0, 1) * al

    # moss on bark from the V's crotch, with a soft oval edge
    oy, ox = np.mgrid[0:rgb.shape[0], 0:rgb.shape[1]]
    oval = np.clip(1.6 - np.hypot((ox - 450) / 55, (oy - 715) / 95) * 1.6, 0, 1)

    def take(mask, box, clear=()):
        x0, y0, x1, y1 = box
        piece = np.dstack([rgb[y0:y1, x0:x1], mask[y0:y1, x0:x1]]).copy()
        for cx0, cy0, cx1, cy1 in clear:
            piece[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0, 3] = 0
        return Image.fromarray((piece * 255).astype(np.uint8), "RGBA")

    nc = take(deb, (140, 940, 384, 1080))
    arr2 = np.asarray(nc).copy()
    yy, xx = np.mgrid[940:1080, 140:384]
    cone = (xx - 343) ** 2 + (yy - 1007) ** 2 < 39 ** 2
    arr2[..., 3][(xx > 292) & (yy < 1052) & ~cone] = 0      # bark of the V around the cone
    return {
        "needles_cone": Image.fromarray(arr2, "RGBA"),
        "needles": take(deb, (800, 1022, 1245, 1080), clear=[(800, 1022, 1005, 1034)]),
        "moss": take(al * oval * np.clip((.62 - lum) / .15, 0, 1), (395, 615, 505, 805)),
    }


def make_log(blank, length, width, stretch_max=1.45):
    """Upright log image `length` px tall and about `width` px wide (trunk), cap at the top."""
    img, (tx0, tx1) = blank
    s = width / (tx1 - tx0)
    img = img.resize((max(1, round(img.width * s)), max(1, round(img.height * s))), Image.LANCZOS)
    h = img.height
    if length <= h:
        return img.crop((0, 0, img.width, length))
    st = min(length / h, stretch_max)
    img = img.resize((img.width, round(h * st)), Image.LANCZOS)
    if img.height >= length:
        return img.crop((0, 0, img.width, length))
    # extend the base with the lower part mirrored (the base sits in debris and shadow)
    need = length - img.height
    tail = img.crop((0, img.height - need - 30, img.width, img.height)).transpose(Image.FLIP_TOP_BOTTOM)
    out = Image.new("RGBA", (img.width, length))
    out.alpha_composite(img, (0, 0))
    t = np.asarray(tail).astype(np.float32)
    ramp = np.clip(np.arange(t.shape[0]) / 30, 0, 1)[:, None]
    t[..., 3] *= ramp
    out.alpha_composite(Image.fromarray(t.astype(np.uint8), "RGBA"), (0, img.height - 30))
    return out


class Canvas:
    def __init__(self, w, h):
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        self.logs = np.zeros((h, w), np.float32)

    ground = None          # (y where logs start fading, y where they are gone)

    def paste(self, img: Image.Image, x, y, shadow=0.0, is_log=True, on_wood=False):
        arr = np.asarray(img).astype(np.float32) / 255
        h, w = arr.shape[:2]
        H, W = self.a.shape
        x, y = int(round(x)), int(round(y))
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
        if x0 >= x1 or y0 >= y1:
            return
        sub = arr[y0 - y:y1 - y, x0 - x:x1 - x]
        al = sub[..., 3]
        if is_log and self.ground:
            g0, g1 = self.ground
            rows = np.arange(y0, y1, dtype=np.float32)[:, None]
            al = al * np.clip((g1 - rows) / (g1 - g0), 0, 1)
        reg = (slice(y0, y1), slice(x0, x1))
        if on_wood:
            al = al * gaussian_filter(self.logs[reg], 2) ** 1.5
        if shadow:
            soft = gaussian_filter(al, 7)
            self.rgb[reg] *= (1 - shadow * soft * (1 - al))[..., None]
        self.rgb[reg] = sub[..., :3] * al[..., None] + self.rgb[reg] * (1 - al[..., None])
        self.a[reg] = al + self.a[reg] * (1 - al)
        if is_log:
            self.logs[reg] = np.maximum(self.logs[reg], al)

    def log(self, img: Image.Image, base, cap, shadow=.5):
        """Place an upright log so its base centre lands on `base` and it points at `cap`."""
        dx, dy = cap[0] - base[0], cap[1] - base[1]
        theta = math.degrees(math.atan2(-dx, -dy))
        rot = img.rotate(theta, resample=Image.BICUBIC, expand=True)
        h = img.height
        t = math.radians(theta)
        vx, vy = (h / 2) * math.sin(t), (h / 2) * math.cos(t)
        cx, cy = base[0] - vx, base[1] - vy
        self.paste(rot, cx - rot.width / 2, cy - rot.height / 2, shadow=shadow)


def render(src: Image.Image, floor_y: float, cap: float, x0: float, k: int, size):
    W, H = size
    bl = blanks(src)
    cut = cutouts(src)
    f = cap / 745                      # source px -> raster px (VU letter height = cap)
    lw = 213 * f                       # log width, as the U's arm
    cv = Canvas(W, H)
    cv.ground = (floor_y - 4, floor_y + 12)
    top = floor_y - cap
    sink = 14                          # logs stand a little into the sand
    meta = {"letters": [], "tops": [], "e_top": None}
    rnd = np.random.default_rng(5)

    def stem(blank, x, mirror=False):
        L = floor_y + sink - top
        img = make_log(bl[blank], int(L), lw)
        if mirror:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        cv.log(img, (x, floor_y + sink), (x, top))
        meta["tops"].append([x / k, (top + lw * .12) / k])

    def arm(blank, base, capp, mirror=False, width=lw * .92):
        L = math.hypot(capp[0] - base[0], capp[1] - base[1])
        img = make_log(bl[blank], int(L), width)
        if mirror:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        cv.log(img, base, capp)

    def moss(x, y, scale=1.0, flip=False):
        m = cut["moss"]
        m = m.resize((max(1, int(m.width * f * scale)), max(1, int(m.height * f * scale))), Image.LANCZOS)
        if flip:
            m = m.transpose(Image.FLIP_LEFT_RIGHT)
        cv.paste(m, x - m.width / 2, y - m.height * .55, is_log=False, on_wood=True)

    def debris(x, which, scale=1.0, flip=False):
        d = cut[which]
        d = d.resize((max(1, int(d.width * f * scale)), max(1, int(d.height * f * scale))), Image.LANCZOS)
        if flip:
            d = d.transpose(Image.FLIP_LEFT_RIGHT)
        cv.paste(d, x - d.width / 2, floor_y - d.height * .45, is_log=False)

    gap = cap * .18
    x = x0
    r = lw / 2
    # M
    wM = cap * .95
    vx, vy = x + wM / 2, top + cap * .80
    arm("Cs", (x + r * 1.35, top + r * .75), (vx - r * .30, vy), width=lw * .84)
    arm("A", (x + wM - r * 1.35, top + r * .75), (vx + r * .30, vy), mirror=True, width=lw * .84)
    stem("A", x + r)
    stem("A", x + wM - r, mirror=True)
    moss(vx, vy - r * .5, 1.2)
    meta["letters"].append({"name": "M", "x": x / k, "w": wM / k}); x += wM + gap
    # I
    wI = lw * 1.05
    stem("C", x + wI / 2)
    meta["letters"].append({"name": "I", "x": x / k, "w": wI / k}); x += wI + gap
    # K: arms first, the stem covers their inner ends
    wK = cap * .72
    jx, jy = x + r * 1.1, top + cap * .56
    arm("A", (jx, jy + r * .2), (x + wK - r * .9, top + r * .9), width=lw * .9)
    arm("Cs", (x + wK - r * .8, floor_y + sink), (jx + r * .2, jy - r * .4), width=lw * .9)
    stem("A", x + r)
    moss(jx + r * .55, jy + r * .1, .85, flip=True)
    meta["tops"].append([(x + wK - r * .9) / k, (top + r * .2) / k])
    meta["letters"].append({"name": "K", "x": x / k, "w": wK / k}); x += wK + gap
    # E: arms first (caps pointing right), then the stem
    wE = cap * .64
    for yy, length, blank in ((top + r, wE, "A"), (top + cap * .5, wE * .84, "Cs"), (floor_y - r * .95, wE * 1.02, "A")):
        arm(blank, (x + r * .6, yy), (x + length - r * .2, yy), width=lw * .9)
    meta["e_top"] = [(x + r * 1.2) / k, (x + wE - r * .4) / k, (top + r * .15) / k]
    stem("A", x + r, mirror=True)
    moss(x + r * 1.45, top + cap * .5, .6)
    meta["letters"].append({"name": "E", "x": x / k, "w": wE / k}); x += wE
    meta["mickey_end"] = x / k

    # debris at the bases
    xs = [l["x"] * k for l in meta["letters"]]
    debris(xs[0] + r * 1.2, "needles_cone", 1.0)
    debris(xs[0] + cap * .95 - r, "needles", .7, flip=True)
    debris(xs[1] + r, "needles", .75)
    debris(xs[2] + r * .8, "needles_cone", .8, flip=True)
    debris(xs[2] + cap * .72 - r * .6, "needles", .65)
    debris(xs[3] + r * 1.4, "needles", .8, flip=True)
    return cv.rgb, cv.a, cv.logs, meta
