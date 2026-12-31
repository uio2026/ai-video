"""Compose out/cover.jpg (1920x1080) and out/cover-vertical.jpg (1080x1920) from the processed plates.

Achilles held back by Athena stands for the Iliad, Odysseus stringing the bow for the Odyssey.
"""

import json
import os
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

META = json.loads(Path("build/plates/meta.json").read_text())
SERIF = os.getenv("FILM_SERIF", "C:/Windows/Fonts/NotoSerifSC-VF.ttf")
IVORY, GOLD = (244, 234, 214), (232, 192, 120)


def font(size, weight):
    f = ImageFont.truetype(SERIF, size)
    f.set_variation_by_name(weight)
    return f


def plate_view(key, cx, cy, w, out_w, out_h):
    """Render a window of a plate (page fractions) in the film's look, as float RGB."""
    m = META[key]
    tex = cv2.imread(f"build/plates/{key}.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    th, tw = tex.shape[:2]
    x0, y0, x1, y1 = m["crop"]
    aspect = m["page_aspect"]
    h = w * aspect * out_h / out_w
    # output pixel -> page -> texture pixel
    sx = w / out_w / (x1 - x0) * tw
    sy = h / out_h / (y1 - y0) * th
    ox = ((cx - w / 2) - x0) / (x1 - x0) * tw
    oy = ((cy - h / 2) - y0) / (y1 - y0) * th
    M = np.float32([[sx, 0, ox], [0, sy, oy]])
    t = cv2.warpAffine(tex, M, (out_w, out_h), flags=cv2.INTER_AREA | cv2.WARP_INVERSE_MAP,
                       borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    # BGRA from OpenCV: R line is channel 2, G glow 1, B haze 0
    line, glow, haze = t[..., 2], t[..., 1], t[..., 0]
    terra = np.array([0.55, 0.21, 0.08])
    ink = np.array([0.96, 0.90, 0.79])
    col = terra * (haze * haze * 0.42)[..., None] + ink * (line * 0.95)[..., None] \
        + np.array([1.0, 0.62, 0.30]) * (glow * 0.22)[..., None]
    return col


def ground(w, h):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    q = ((xx / w - 0.5) * 1.15) ** 2 + ((yy / h - 0.5) * 1.35) ** 2
    v = np.clip(1 - q * 1.6, 0.25, 1)
    rng = np.random.default_rng(2)
    g = cv2.GaussianBlur(rng.random((h, w)).astype(np.float32), (0, 0), 1.2)
    base = np.array([0.034, 0.026, 0.022]) + np.array([0.03, 0.012, 0.004]) * 0.6
    return base * (v * (0.92 + 0.12 * g))[..., None]


def finish(img):
    h, w = img.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx / w - 0.5)) ** 2 + ((yy / h - 0.5) * 1.25 * h / w * (16 / 9 if h > w else 1)) ** 2)
    vig = 1 - np.clip((r - 0.35) / 0.6, 0, 1) ** 1.5
    img = img * (0.55 + 0.45 * vig)[..., None]
    img = img / (1 + np.maximum(img - 0.82, 0) * 1.6)
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8))


def meander(d, x0, y, length, s, fill):
    x = x0
    while x + 4 * s <= x0 + length:
        d.line([(x, y + s), (x, y - s), (x + 3 * s, y - s), (x + 3 * s, y + 0.5 * s), (x + s, y + 0.5 * s),
                (x + s, y - 0.2 * s), (x + 2 * s, y - 0.2 * s)], fill=fill, width=3)
        d.line([(x, y + s), (x + 4 * s, y + s)], fill=fill, width=3)
        x += 4 * s


def title_layer(size, cx, cy, scale=1.0):
    w, h = size
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((cx, cy - 70 * scale), "荷马史诗", font=font(int(150 * scale), b"Bold"), fill=IVORY + (255,), anchor="mm")
    d.text((cx, cy + 70 * scale), "伊利亚特  ·  奥德赛", font=font(int(52 * scale), b"SemiBold"), fill=GOLD + (255,),
           anchor="mm")
    d.text((cx, cy + 150 * scale), "阿喀琉斯的愤怒，奥德修斯的归途", font=font(int(32 * scale), b"Medium"),
           fill=(214, 198, 170, 255), anchor="mm")
    L = 520 * scale
    meander(d, cx - L / 2, cy - 200 * scale, L, 12 * scale, GOLD + (220,))
    meander(d, cx - L / 2, cy + 215 * scale, L, 12 * scale, GOLD + (220,))
    glow = im.filter(ImageFilter.GaussianBlur(16))
    g = Image.new("RGBA", size, (255, 150, 60, 0))
    g.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.5)))
    dark = im.getchannel("A").filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(min(255, v * 1.6)))
    shade = Image.new("RGBA", size, (6, 4, 3, 0))
    shade.putalpha(dark)
    return Image.alpha_composite(Image.alpha_composite(shade, g), im)


def save(img, path):
    img.convert("RGB").save(path, quality=93, subsampling=0, optimize=True)
    print("wrote", path)


def horizontal():
    W, H = 1920, 1080
    img = ground(W, H)
    ach = plate_view("il10", 0.74, 0.40, 0.40, 820, H)
    ody = plate_view("n71", 0.25, 0.44, 0.34, 820, H)
    ramp = np.clip(np.linspace(1.6, -0.2, 820), 0, 1) ** 1.2
    img[:, :820] += ach * ramp[::-1][None, :, None] * 0 + ach * np.clip(np.linspace(1.4, -0.3, 820), 0, 1)[None, :, None]
    img[:, W - 820:] += ody * np.clip(np.linspace(-0.3, 1.4, 820), 0, 1)[None, :, None]
    base = finish(img).convert("RGBA")
    save(Image.alpha_composite(base, title_layer((W, H), W / 2, H / 2 + 10)), "out/cover.jpg")


def vertical():
    W, H = 1080, 1920
    img = ground(W, H)
    ach = plate_view("il10", 0.73, 0.33, 0.42, W, 820)
    ody = plate_view("n71", 0.27, 0.46, 0.42, W, 820)
    img[:820] += ach * np.clip(np.linspace(1.5, -0.25, 820), 0, 1)[:, None, None]
    img[H - 820:] += ody * np.clip(np.linspace(-0.25, 1.5, 820), 0, 1)[:, None, None]
    base = finish(img).convert("RGBA")
    save(Image.alpha_composite(base, title_layer((W, H), W / 2, H / 2, 1.0)), "out/cover-vertical.jpg")


if __name__ == "__main__":
    horizontal()
    vertical()
