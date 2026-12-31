"""Compose the two covers: a page torn where the name was, and the man looking through it."""

import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

os.chdir(Path(__file__).resolve().parent)
import letters
from assets import view_path


def cloud(w, h, cell, seed):
    r = np.random.default_rng(seed).random((int(h / cell) + 4, int(w / cell) + 4)).astype("f4")
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)


def text_layer(w, h, rows):
    im = Image.new("L", (w, h))
    d = ImageDraw.Draw(im)
    for text, face, size, x, y, gap in rows:
        f = letters.font(letters.FACE[face], size, 460)
        if gap:
            long = sum(d.textlength(c, font=f) + gap for c in text) - gap
            x -= long / 2
            for c in text:
                d.text((x, y), c, font=f, fill=255, anchor="lm")
                x += d.textlength(c, font=f) + gap
        else:
            d.text((x, y), text, font=f, fill=255, anchor="mm")
    return np.array(im).astype("f4") / 255


def compose(w, h, hole, face, rows, out):
    """hole: centre, half width, half height; face: picture, centre of the gaze in it, scale."""
    k = 2
    W, H = w * k, h * k
    sheet = cv2.resize(letters.sheet("staves")[:, :, :], (max(W, round(H * 1.6)), max(H, round(W / 1.6))), interpolation=cv2.INTER_CUBIC)[:H, :W].astype("f4") / 255
    sheet = sheet * np.array([1.03, 0.97, 0.88])
    yy, xx = np.mgrid[:H, :W].astype("f4")
    cx, cy, rx, ry = (v * k for v in hole)
    rip = cloud(W, H, 150 * k, 5) - 0.5 + 0.45 * (cloud(W, H, 46 * k, 6) - 0.5)
    f = np.hypot((xx - cx) / rx, (yy - cy) / ry) + rip * 0.62 + (cloud(W, H, 9 * k, 7) - 0.5) * 0.045 + (cloud(W, H, 2.5 * k, 8) - 0.5) * 0.014
    gap = np.clip((1.0 - f) / 0.008, 0, 1)
    lip = np.clip(1 - (f - 1.0) / 0.075, 0, 1) * (1 - gap)
    # writing on the sheet, scraped away near the hole
    ink = text_layer(W, H, [(t, face_, s * k, x * k, y * k, g * k) for t, face_, s, x, y, g in rows])
    scratch = cv2.GaussianBlur(np.random.default_rng(4).random((H, W)).astype("f4"), (0, 0), 34 * k, sigmaY=0.9 * k)
    scratch = (scratch - scratch.mean()) / scratch.std()
    worn = np.clip((1.42 - f) * 2.2 + scratch * 0.30, 0, 1)
    ink *= 1 - worn * 0.9
    page = sheet * (1 - ink[..., None] * 0.93) + np.array(letters.SEPIA) * ink[..., None] * 0.9
    page = page * (1 - worn[..., None] * 0.25) + np.array([0.95, 0.88, 0.74]) * worn[..., None] * 0.25
    s = np.exp(-(((xx / W - 0.5) * 1.25) ** 2 + (yy / H - 0.48) ** 2) * 2.3)[..., None]
    page *= 0.30 + 0.78 * s
    # the portrait beneath
    name, gx, gy, span = face
    im = cv2.imdecode(np.fromfile(view_path(name), "u1"), cv2.IMREAD_COLOR)[..., ::-1]
    z = span * k * 2 / im.shape[1]
    m = np.float32([[z, 0, cx - gx * im.shape[1] * z], [0, z, cy - gy * im.shape[0] * z]])
    under = cv2.warpAffine(im, m, (W, H), flags=cv2.INTER_AREA if z < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype("f4") / 255
    edge = cv2.GaussianBlur(np.roll(gap, (26 * k, 18 * k), (0, 1)), (0, 0), 15 * k)
    under = under * (0.22 + 0.86 * edge[..., None])
    cast = cv2.GaussianBlur(gap, (0, 0), 5 * k)
    page = page * (1 - 0.18 * cast[..., None])
    page = page * (1 - lip[..., None] * 0.85) + np.array([1.0, 0.95, 0.83]) * (0.55 + 0.5 * s) * lip[..., None] * 0.85
    art = page * (1 - gap[..., None]) + under * gap[..., None]
    art = cv2.resize(np.clip(art, 0, 1), (w, h), interpolation=cv2.INTER_AREA)
    Image.fromarray((art * 255 + 0.5).astype("u1")).save(out, quality=93, subsampling=0)
    print(out, (w, h), flush=True)


if __name__ == "__main__":
    compose(1920, 1080, (960, 610, 620, 225), ("cabinet", 0.505, 0.165, 1640),
            [("Le Nom effacé", "hand", 262, 960, 196, 0), ("NAPOLÉON", "didot", 74, 960, 938, 26), ("une vie et ses traces", "italic", 44, 960, 1014, 0)], "out/cover.jpg")
    compose(1080, 1920, (540, 1050, 465, 320), ("cabinet", 0.505, 0.165, 1830),
            [("Le Nom", "hand", 330, 560, 270, 0), ("effacé", "hand", 330, 590, 505, 0), ("NAPOLÉON", "didot", 92, 540, 1580, 26), ("une vie et ses traces", "italic", 58, 540, 1690, 0)], "out/cover-vertical.jpg")
