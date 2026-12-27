"""Lift Flaxman's engraved lines off the scanned paper.

Each plate becomes build/plates/<key>.png, an RGBA texture of the area inside the engraved border:
  R  the line itself (0 = paper, 255 = full ink)
  G  a narrow blur of the lines, for their glow
  B  a wide blur, for the warm terracotta haze that gathers around the figures
  A  reveal order (255 everywhere on plates; used by the maps)
"""

import json
import sys
from pathlib import Path

import cv2
import numpy as np

from story import PLATES

RAW = Path("assets/raw")
OUT = Path("build/plates")
TARGET_W = 3000  # working width of every plate texture


def source(key):
    if key.startswith("n"):
        return RAW / "bnf" / f"{int(key[1:]):02d}.jpg"
    return RAW / "reveil" / f"{key}.jpeg"


def extract(img, crop):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = crop
    img = img[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    # Ink is dark in every channel; foxing and stains are brown, so the brightest channel ignores them.
    g = img.max(axis=2).astype(np.float32)
    scale = TARGET_W / g.shape[1]
    g = cv2.resize(g, (TARGET_W, round(g.shape[0] * scale)), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    H, W = g.shape
    paper = cv2.morphologyEx(g, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    paper = cv2.GaussianBlur(paper, (0, 0), W / 300)
    n = np.clip(g / np.maximum(paper, 1), 0, 1.2)
    a = np.clip((0.91 - n) / 0.38, 0, 1) ** 0.85
    # Drop isolated specks: dust, foxing and the paper's grain.
    num, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.2).astype(np.uint8), connectivity=8)
    area = st[:, cv2.CC_STAT_AREA]
    extent = np.maximum(st[:, cv2.CC_STAT_WIDTH], st[:, cv2.CC_STAT_HEIGHT])
    small = (area < 40) & (extent < 14)
    small[0] = False
    a[small[lab]] = 0
    # Fade the margins, where the border rule, plate numbers and the library stamp sit.
    yy = np.linspace(0, 1, H)[:, None]
    xx = np.linspace(0, 1, W)[None, :]
    ramp = lambda d, w0, w1: np.clip((d - w0) / (w1 - w0), 0, 1)
    edge = ramp(yy, 0.040, 0.060) * ramp(1 - yy, 0.030, 0.045) * ramp(xx, 0.016, 0.028) * ramp(1 - xx, 0.016, 0.028)
    a *= edge
    glow = cv2.GaussianBlur(a, (0, 0), W / 700)
    haze = cv2.GaussianBlur(a, (0, 0), W / 70)
    haze = np.clip(haze / max(np.percentile(haze, 99.5), 1e-3), 0, 1)
    rgba = np.dstack([a, np.clip(glow * 2.2, 0, 1), haze, np.ones_like(a)])
    return (rgba * 255 + 0.5).astype(np.uint8)


def main(keys):
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for key in keys:
        img = cv2.imread(str(source(key)))
        if img is None:
            raise SystemExit(f"missing source for {key}: {source(key)} (run fetch.py)")
        rgba = extract(img, PLATES[key])
        h, w = img.shape[:2]
        cv2.imwrite(str(OUT / f"{key}.png"), cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))
        meta[key] = {"page_aspect": w / h, "crop": PLATES[key], "size": [rgba.shape[1], rgba.shape[0]]}
        print(key, rgba.shape[1], rgba.shape[0], flush=True)
    old = json.loads((OUT / "meta.json").read_text()) if (OUT / "meta.json").exists() else {}
    old.update(meta)
    (OUT / "meta.json").write_text(json.dumps(old, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:] or list(PLATES))
