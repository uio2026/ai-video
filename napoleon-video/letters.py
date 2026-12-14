"""Lettering and paper. Text is drawn at twice its size on screen."""

from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HAND, DIDOT, BODONI, ITALIC, SERIF, HAN = (f"build/fonts/{n}.ttf" for n in (
    "MrsSaintDelafield-Regular", "GFSDidot-Regular", "BodoniModa", "BodoniModa-Italic", "SourceSerif4", "NotoSerifSC"))
SEPIA, CREAM, MADDER = (0.105, 0.052, 0.026), (0.97, 0.925, 0.83), (0.46, 0.060, 0.045)
GREY = (0.30, 0.28, 0.27)  # pencil
FACE = {"hand": HAND, "didot": DIDOT, "bodoni": BODONI, "italic": ITALIC, "serif": SERIF, "han": HAN}


@lru_cache(None)
def font(path, size, weight=None):
    f = ImageFont.truetype(path, round(size))
    if path in (BODONI, ITALIC, SERIF, HAN):
        axes = f.get_variation_axes()
        values = []
        for a in axes:
            name = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
            values.append(weight or 500 if "eight" in name else min(a["maximum"], max(a["minimum"], size / 7)))
        f.set_variation_by_axes(values)
    return f


def typo(s):
    """French spacing: thin no-break spaces before high punctuation and inside guillemets."""
    for a, b in ((" ;", " ;"), (" :", " :"), (" !", " !"), (" ?", " ?"), ("« ", "« "), (" »", " »")):
        s = s.replace(a, b)
    return s


def wide(d, text, f):
    """Width of a text whose narrow spaces may be missing from the face."""
    return d.textlength(text.replace(" ", " "), font=f)


def finish(im, shade=0.0, spread=10, drop=2):
    """Straight RGBA picture to premultiplied bytes, with a soft dark shadow beneath."""
    a = np.array(im).astype("f4") / 255
    alpha = a[..., 3]
    rgb = a[..., :3] * alpha[..., None]
    if shade:
        s = cv2.GaussianBlur(np.roll(alpha, drop, 0), (0, 0), spread) * 1.6 + cv2.GaussianBlur(np.roll(alpha, drop, 0), (0, 0), spread * 0.3) * 0.6
        s = np.clip(s, 0, 1) * shade
        alpha = alpha + s * (1 - alpha)
    return (np.dstack([rgb, alpha]).clip(0, 1) * 255 + 0.5).astype("u1")


def glyphs(text, face, size, gap=0):
    """Coverage of a line of writing, with a wide margin for the knife to slip into."""
    f = font(FACE[face], size * 2, 400 if face == "han" else 460)
    rows = text.split("\n")
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    long = max(probe.textlength(r, font=f) + gap * 2 * len(r) for r in rows)
    pad, step = round(size * 0.95), round(size * 2 * (1.12 if face == "hand" else 1.45))
    tall = round(size * 2 * 1.35) + step * (len(rows) - 1)
    im = Image.new("L", (round(long) + pad * 2, tall + pad * 2))
    d = ImageDraw.Draw(im)
    for i, r in enumerate(rows):
        y = pad + size * 1.35 + step * i
        if gap:
            x = im.width / 2 - long / 2
            for c in r:
                d.text((x, y), c, font=f, fill=255, anchor="lm")
                x += d.textlength(c, font=f) + gap * 2
        else:
            d.text((im.width / 2, y), r, font=f, fill=255, anchor="mm")
    return np.array(im)


@lru_cache(None)
def sheet(kind):
    """The desk's sheets of paper: plain, ruled with staves, blue-grey ledger, or pale stone."""
    from table.ground import paper

    w, h = 2880, 1800
    a = paper(w, h, {"plain": 3, "staves": 5, "ledger": 8, "stone": 11}[kind])
    r = np.random.default_rng(7)
    fibre = cv2.GaussianBlur(r.standard_normal((h, w)).astype("f4"), (0, 0), 7, sigmaY=0.7)
    fibre /= fibre.std()
    laid = 0.5 + 0.5 * np.sin(np.arange(h) * 2 * np.pi / 6.2)
    a *= 1 + fibre[..., None] * 0.012 + (laid[:, None, None] - 0.5) * 0.012
    for _ in range(26):  # foxing
        x, y, s = r.integers(0, w), r.integers(0, h), r.uniform(3, 26)
        yy, xx = np.ogrid[max(0, y - 80) : min(h, y + 80), max(0, x - 80) : min(w, x + 80)]
        spot = np.exp(-((yy - y) ** 2 + (xx - x) ** 2) / (2 * s * s)) * r.uniform(0.03, 0.15)
        a[max(0, y - 80) : min(h, y + 80), max(0, x - 80) : min(w, x + 80)] *= 1 - spot[..., None] * np.array([0.4, 0.8, 1.2])
    if kind == "staves":
        for top in range(150, h - 120, 205):
            for k in range(5):
                y = top + k * 17 + np.round(1.2 * np.sin(np.arange(w) / 420 + top)).astype(int)
                a[y, np.arange(w)] *= np.array([0.72, 0.60, 0.46])
                a[y + 1, np.arange(w)] *= np.array([0.80, 0.70, 0.58])
    if kind == "ledger":
        for y in range(120, h, 74):
            a[y : y + 2] *= np.array([0.82, 0.82, 0.84])
        for x in (420, 1500, 2060):
            a[:, x : x + 3] *= np.array([0.90, 0.60, 0.52])
    if kind == "stone":
        a = a.mean(2, keepdims=True) * np.array([0.98, 0.97, 0.94])
        a *= 1 + fibre[..., None] * 0.02
    return (np.clip(a, 0, 1) * 255).astype("u1")


def block(rows, align="l", shade=0.8, pad=24, spread=14):
    """Lines of (text, face, size, weight, colour, gap above), stacked."""
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    sized = []
    y = pad * 2
    for text, face, size, weight, color, above in rows:
        f = font(FACE[face], size * 2, weight)
        y += above * 2
        sized.append((text, f, color, y))
        y += size * 2 * 1.32
    w = max(wide(probe, t, f) for t, f, _, _ in sized) + pad * 4
    im = Image.new("RGBA", (round(w), round(y + pad * 2)), (255, 240, 214, 0))
    d = ImageDraw.Draw(im)
    for text, f, color, top in sized:
        x = {"l": pad * 2, "c": im.width / 2, "r": im.width - pad * 2}[align]
        d.text((x, top + f.size * 0.66), text.replace(" ", " "), font=f, fill=tuple(round(c * 255) for c in color) + (255,), anchor={"l": "lm", "c": "mm", "r": "rm"}[align])
    return finish(im, shade, spread, 4)


GOLD = (0.93, 0.80, 0.54)


def name(m):
    """Who this is: a name in Didot, a line in French, a line in Chinese."""
    rows = [(m["text"], "didot", m.get("size", 46), None, CREAM, 0)]
    if m.get("line"):
        rows.append((typo(m["line"]), "italic", 25, 450, CREAM, 2))
    if m.get("zh"):
        rows.append((m["zh"], "han", 23, 500, GOLD, 4))
    return block(rows, m.get("align", "l"))


def fact(m):
    """A large figure over a small line."""
    rows = [(m["text"], "didot", m.get("size", 128), None, CREAM, 0)]
    if m.get("line"):
        rows.append((typo(m["line"]), "italic", 30, 450, CREAM, 2))
    if m.get("zh"):
        rows.append((m["zh"], "han", 26, 500, GOLD, 4))
    return block(rows, m.get("align", "c"), 0.75, 30, 22)


def title(m):
    """A chapter's line under the signature."""
    ink = m.get("ink", SEPIA)
    rows = [(m["text"], "didot", m.get("size", 40), None, ink, 0)]
    if m.get("line"):
        rows.append((typo(m["line"]), "italic", m.get("small", 30), 450, ink, 6))
    if m.get("zh"):
        rows.append((m["zh"], "han", m.get("small", 30) * 0.92, 500, tuple(c * 1.5 for c in ink) if sum(ink) < 1 else GOLD, 8))
    return block(rows, "c", 0.0 if sum(ink) < 1 else 0.7)


MAKE = {"name": name, "fact": fact, "title": title}


def note(text):
    f = font(ITALIC, 40, 420)
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    im = Image.new("RGBA", (round(probe.textlength(text, font=f)) + 48, 92), (255, 244, 224, 0))
    ImageDraw.Draw(im).text((24, 46), text, font=f, fill=(246, 236, 216, 255), anchor="lm")
    return finish(im, 1.0, 12, 2)


def caption(fr, zh):
    """French over Chinese, each kept on one line."""
    fr = typo(fr)
    probe = ImageDraw.Draw(Image.new("L", (8, 8)))
    size = 36.0
    while True:
        f = font(SERIF, size * 2, 560)
        if wide(probe, fr, f) <= 1690 * 2 or size < 29:
            break
        size -= 0.5
    g = font(HAN, 32 * 2, 600)
    a, b = wide(probe, fr, f), probe.textlength(zh, font=g)
    w = round(max(a, b)) + 120
    im = Image.new("RGBA", (w, 216), (255, 247, 230, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 62), fr.replace(" ", " "), font=f, fill=(252, 246, 232, 255), anchor="mm")
    d.text((w / 2, 152), zh, font=g, fill=(240, 208, 142, 255), anchor="mm")
    return finish(im, 0.92, 9, 3)


def tag(text, style, medal=None):
    """Lettering that stands over the table: a place, a side, a number of men, or a portrait in an oval."""
    if style == "count":
        return block([(text, "didot", 92, None, CREAM, 0)], "c", 1.0, 44, 24)
    if style == "side":
        return block([(text, "didot", 50, None, CREAM, 0)], "c", 1.0, 34, 17)
    if style == "place":
        return block([(text, "italic", 42, 560, CREAM, 0)], "c", 1.0, 34, 16)
    picture, (fx, fy, half) = medal(text)
    who = {"joseph": "Joseph", "louis": "Louis", "jerome": "Jérôme", "caroline": "Caroline", "elisa": "Élisa"}[text]
    n, m = 360, 450
    h, w = picture.shape[:2]
    r = half * min(h, w)
    x, y = fx * w, fy * h
    warp = np.float32([[n / 2 / r, 0, n / 2 - x * n / 2 / r], [0, n / 2 / r, m / 2 - y * n / 2 / r]])
    face = cv2.warpAffine(np.ascontiguousarray(picture), warp, (n, m), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    pad = 60
    im = Image.new("RGBA", (n + pad * 2, m + pad * 2 + 110), (255, 240, 214, 0))
    yy, xx = np.mgrid[:m, :n].astype("f4")
    q = np.hypot((xx - n / 2) / (n / 2), (yy - m / 2) / (m / 2))
    rim = np.clip((q - 0.90) / 0.10, 0, 1)
    gold = np.array([214, 168, 84]) * (0.55 + 0.65 * np.sin(rim * np.pi))[..., None] * (1.10 - 0.35 * (xx + yy) / (n + m))[..., None]
    rgb = np.where((q > 0.90)[..., None], gold, face)
    oval = np.dstack([rgb, np.clip((1 - q) * 90, 0, 1) * 255]).clip(0, 255).astype("u1")
    im.paste(Image.fromarray(oval), (pad, pad))
    ImageDraw.Draw(im).text((im.width / 2, pad + m + 50), who, font=font(ITALIC, 66, 560), fill=(252, 240, 214, 255), anchor="mm")
    return finish(im, 0.95, 16, 6)
