"""Day and night scenes from the MIKE VU banner image, plus the overlay points.

Input:  assets/src/mikevu-banner.webp (2000x667)
Output: assets/scene-day.webp, assets/scene-night.webp, assets/scene.json

The overlay points (log tops, ember, drops, sprouts) are measured on the image
in its own pixel coordinates; make_banner.py draws in the same coordinates.

Run: python scripts/make_scene.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SRC = ASSETS / "src" / "mikevu-banner.webp"

META = {
    "W": 2000, "H": 667, "floor": 530,
    # flat or broken log tops: [centre x, top y, half width]
    "tops": [[160, 140, 52], [440, 146, 40], [565, 190, 47], [708, 152, 46],
             [1355, 146, 48], [1608, 138, 52], [1697, 203, 42], [1850, 157, 45]],
    # top surfaces of the E's arms: [x from, x to, y]
    "e_arms": [[975, 1175, 166], [1005, 1165, 292], [1005, 1205, 432]],
    "ember": [1490, 500],
    # drips: [x, y, landing y]
    "drips": [[935, 228, 520], [1928, 230, 528], [92, 190, 520]],
    "floor_drop": [605, 567],
    "sprouts": [[175, 75], [690, 100], [960, 130], [1370, 100], [1700, 130], [1880, 105]],
    "vu_span": [1310, 1905],
    "moon": [1160, 78],
}


def main() -> None:
    day = np.asarray(Image.open(SRC).convert("RGB"), np.float32) / 255
    H, W = day.shape[:2]

    # wood, sprouts and debris are much darker than the paper and the sand
    L = day.mean(2)
    wood = np.clip((.66 - L) / .22, 0, 1)
    wood = gaussian_filter(wood, .8)[..., None]

    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    floor = META["floor"] / H
    sky = np.array([.040, .055, .110], np.float32) * (1 - yy / floor) + np.array([.085, .095, .14], np.float32) * (yy / floor)
    ground = day * np.array([.17, .18, .24], np.float32)
    fmix = np.clip((yy - floor + .015) * 14, 0, 1)
    back = sky * (1 - fmix) + ground * fmix
    lit = day * np.array([.52, .52, .66], np.float32)
    night = lit * wood + back * (1 - wood)

    # warm light from the ember
    ex, ey = META["ember"]
    gy, gx = np.mgrid[0:H, 0:W]
    d = np.hypot(gx - ex, gy - ey)
    warm = np.exp(-(d / 170) ** 2)[..., None] * np.array([.62, .32, .10], np.float32)
    night = np.clip(night + warm * (.18 + .55 * wood), 0, 1)

    ASSETS.mkdir(exist_ok=True)
    Image.fromarray((day * 255).astype(np.uint8)).save(ASSETS / "scene-day.webp", "WEBP", quality=84, method=6)
    Image.fromarray((night * 255).astype(np.uint8)).save(ASSETS / "scene-night.webp", "WEBP", quality=82, method=6)
    (ASSETS / "scene.json").write_text(json.dumps(META, indent=1), encoding="utf-8")
    for n in ("scene-day.webp", "scene-night.webp"):
        print(n, (ASSETS / n).stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
