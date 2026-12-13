"""Enamel plaques, captions and map labels, drawn with Pillow as premultiplied RGBA."""

from functools import lru_cache

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

LATIN = "build/fonts/Bricolage.ttf"
HAN = "C:/Windows/Fonts/NotoSansSC-VF.ttf"
CREAM, GOLD = "#fffaf0", "#ffdf9f"


def use_han(path):
    global HAN
    HAN = path


@lru_cache(None)
def latin(size, weight=800, width=100):
    f = ImageFont.truetype(LATIN, size)
    f.set_variation_by_axes([min(96, max(12, size * 0.6)), weight, width])
    return f


@lru_cache(None)
def han(size, weight=500):
    f = ImageFont.truetype(HAN, size)
    f.set_variation_by_axes([weight])
    return f


def spaced(draw, x, y, text, f, fill, track):
    """Centred text with letterspacing."""
    wide = sum(f.getlength(c) for c in text) + track * (len(text) - 1)
    x -= wide / 2
    for c in text:
        draw.text((x, y), c, font=f, fill=fill, anchor="lm")
        x += f.getlength(c) + track


def width_of(text, f, track=0):
    return sum(f.getlength(c) for c in text) + track * (len(text) - 1)


def premultiply(im):
    a = np.asarray(im).astype("f4")
    a[..., :3] *= a[..., 3:] / 255
    return a.astype("u1")


@lru_cache(None)
def plaque(top, main, zh, scale=1.0):
    """A Paris street sign: blue enamel, green frame, white lettering. Drawn at 2x."""
    k = 2 * scale
    rows = main.split("\n")
    f1, f2, f3 = latin(round(25 * k), 600), latin(round(66 * k), 800, 84), han(round(31 * k), 600)
    track = 3.4 * k
    inner = max(width_of(top, f1, track), *(width_of(r, f2, k) for r in rows), width_of(zh, f3, 2 * k), 190 * k)
    frame, pad, margin = round(11 * k), round(34 * k), round(40 * k)
    w = round(inner + 2 * (pad + frame))
    line = 68 * k
    h = round(2 * frame + 106 * k + line * len(rows))
    body = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(body)
    r = round(9 * k)
    d.rounded_rectangle((0, 0, w - 1, h - 1), r, "#1c5c46")
    d.rounded_rectangle((k, k, w - 1 - k, h - 1 - k), r, outline="#4f9676", width=round(1.6 * k))
    e = round(6.5 * k)
    d.rectangle((e, e, w - 1 - e, h - 1 - e), "#0c2d25")
    y, x = np.mgrid[0 : h - 2 * frame, 0 : w - 2 * frame].astype("f4")
    v, u = y / h, x / w
    glow = np.exp(-(((u - 0.30) / 0.55) ** 2) - ((v - 0.16) / 0.5) ** 2)
    blue = np.array([17, 52, 128]) + glow[..., None] * np.array([26, 42, 58]) - v[..., None] * np.array([4, 12, 24])
    blue += np.random.default_rng(3).normal(0, 1.1, blue.shape[:2])[..., None]
    body.paste(Image.fromarray(np.clip(blue, 0, 255).astype("u1")), (frame, frame))
    d.rectangle((frame, frame, w - 1 - frame, h - 1 - frame), outline="#f4f1e4", width=round(1.8 * k))
    # Letters sit in the enamel, with a faint dark lip below them.
    for shift, tone in ((1.6 * k, (6, 24, 70, 150)), (0, "#fbf8ee")):
        spaced(d, w / 2, frame + 30 * k + shift, top, f1, tone, track)
        for i, text in enumerate(rows):
            spaced(d, w / 2, frame + 46 * k + line * (i + 0.5) + shift * 1.3, text, f2, tone, k)
        spaced(d, w / 2, h - frame - 29 * k + shift, zh, f3, tone, 2 * k)
    for cx in (frame + 13 * k, w - frame - 13 * k):
        for cy in (frame + 13 * k, h - frame - 13 * k):
            q = 4.2 * k
            d.ellipse((cx - q, cy - q + k, cx + q, cy + q + k), "#0a2358")
            d.ellipse((cx - q, cy - q, cx + q, cy + q), "#c9ccc6")
            d.ellipse((cx - q * 0.6, cy - q * 0.7, cx + q * 0.2, cy + q * 0.1), "#f6f7f2")
    out = Image.new("RGBA", (w + 2 * margin, h + 2 * margin))
    cast = Image.new("L", out.size)
    ImageDraw.Draw(cast).rounded_rectangle(
        (margin, margin + 9 * k, margin + w, margin + h + 9 * k), r, 165
    )
    out.putalpha(cast.filter(ImageFilter.GaussianBlur(12 * k)))
    out.alpha_composite(body, (margin, margin))
    return premultiply(out), margin / 2


@lru_cache(None)
def caption(en, zh):
    im = Image.new("RGBA", (1920, 150))
    ink = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(ink)
    size = 37
    while latin(size, 600).getlength(en) > 1640:
        size -= 1
    small = 32
    while han(small).getlength(zh) > 1640:
        small -= 1
    assert size >= 31 and small >= 28, (en, zh)
    d.text((960, 46), en, font=latin(size, 600), fill=CREAM, anchor="mm")
    d.text((960, 99), zh, font=han(small), fill=GOLD, anchor="mm")
    mask = ink.getchannel("A")
    soft = mask.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.5)))
    tight = mask.filter(ImageFilter.GaussianBlur(2)).point(lambda v: min(255, int(v * 1.1)))
    shadow = ImageChops.lighter(soft, ImageChops.offset(tight, 0, 2)).point(lambda v: int(v * 0.72))
    im.paste((6, 10, 18), (0, 0, *im.size))
    im.putalpha(shadow)
    im.alpha_composite(ink)
    return premultiply(im)


@lru_cache(None)
def label(name, zh, days):
    """Small plaque for a stop on the map, drawn at 2x."""
    return plaque(days, name, zh, 0.58)


@lru_cache(None)
def pin():
    im = Image.new("RGBA", (128, 128))
    d = ImageDraw.Draw(im)
    cast = Image.new("L", im.size)
    ImageDraw.Draw(cast).ellipse((34, 40, 94, 100), 150)
    im.putalpha(cast.filter(ImageFilter.GaussianBlur(7)))
    d.ellipse((34, 32, 94, 92), "#ffffff")
    d.ellipse((46, 44, 82, 80), "#d7263d")
    return premultiply(im)
