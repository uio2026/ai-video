"""Burned-in bilingual captions of The Seventeen: English above, Chinese below.

Following docs/production/subtitles.md: compact, centred lower thirds; warm
white English and soft gold Chinese in medium weight, a soft dark shadow and
no panel; about 34 px English and 31 px Chinese at 1080p, within 1640 px,
at least 40 px clear below the last line.  A caption wraps to at most two
lines per language, and shrinks a little only if it would leave the bottom
band (style.SAFE_BOTTOM) that the pictures keep free for it.

    draw(img, t)        burn the caption of time t into img (H x W x 3, in place)
    layout(en, zh)      lines, sizes and the block's top edge, for tests
"""
import bisect
import functools

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import timeline
from style import FONT_EN, FONT_ZH, SAFE_BOTTOM

W, H = 1920, 1080
EN_SIZE, ZH_SIZE = 34, 31
MAX_W = 1640
BOTTOM = 40              # clear pixels below the last line
GAP = 8                  # between the English and the Chinese block
FADE = 0.12              # seconds
EN_COL = (246, 239, 226)
ZH_COL = (236, 204, 138)
_ZH_BREAK_AFTER = "，。；：、！？）》」』—"


@functools.lru_cache(maxsize=None)
def _font(lang, size):
    return ImageFont.truetype(FONT_ZH if lang == "zh" else FONT_EN, size)


def _width(text, lang, size):
    return _font(lang, size).getlength(text)


def wrap(text, lang, size, max_w=MAX_W):
    """One line if it fits, else the most even split in two at a word
    (English) or after punctuation, else between characters (Chinese)."""
    text = text.strip()
    if _width(text, lang, size) <= max_w:
        return [text]
    if lang == "zh":
        cuts = [i + 1 for i, c in enumerate(text[:-1]) if c in _ZH_BREAK_AFTER] or list(range(1, len(text)))
        pairs = [(text[:i].strip(), text[i:].strip()) for i in cuts]
    else:
        words = text.split()
        pairs = [(" ".join(words[:i]), " ".join(words[i:])) for i in range(1, len(words))]
    best = min(pairs, key=lambda p: max(_width(p[0], lang, size), _width(p[1], lang, size)))
    return list(best)


def _line_h(lang, size):
    return round(size * (1.32 if lang == "en" else 1.42))


def layout(en, zh, w=W, h=H):
    """{'en': lines, 'zh': lines, 'en_size', 'zh_size', 'top', 'bottom', 'width'}."""
    scale = 1.0
    while True:
        es, zs = round(EN_SIZE * scale), round(ZH_SIZE * scale)
        le, lz = wrap(en, "en", es), wrap(zh, "zh", zs)
        height = len(le) * _line_h("en", es) + (GAP if zh else 0) + len(lz) * _line_h("zh", zs)
        bottom = h - BOTTOM
        top = bottom - height
        width = max([_width(x, "en", es) for x in le] + [_width(x, "zh", zs) for x in lz])
        if (top >= h * (1 - SAFE_BOTTOM) and width <= MAX_W) or scale < 0.7:
            return dict(en=le, zh=lz, en_size=es, zh_size=zs, top=top, bottom=bottom, width=width)
        scale -= 0.04


@functools.lru_cache(maxsize=64)
def render(en, zh):
    """The caption as a float32 RGBA patch (alpha 0..1) and its top-left corner."""
    L = layout(en, zh)
    pad = 24
    bw = int(min(W, L["width"] + 2 * pad))
    bh = int(L["bottom"] - L["top"] + 2 * pad)
    mask = {"en": Image.new("L", (bw, bh), 0), "zh": Image.new("L", (bw, bh), 0)}
    y = pad
    for lang in ("en", "zh"):
        size = L[lang + "_size"]
        f = _font(lang, size)
        d = ImageDraw.Draw(mask[lang])
        for line in L[lang]:
            # the line box of this size, baseline-aligned (anchor "ms": middle, baseline)
            d.text((bw / 2, y + round(size * (1.0 if lang == "en" else 1.04))), line, font=f, fill=255, anchor="ms")
            y += _line_h(lang, size)
        y += GAP
    a_en = np.asarray(mask["en"], np.float32) / 255
    a_zh = np.asarray(mask["zh"], np.float32) / 255
    a = np.maximum(a_en, a_zh)
    both = Image.fromarray((a * 255).astype(np.uint8))
    sh = np.asarray(both.filter(ImageFilter.GaussianBlur(3.2)), np.float32) / 255
    sh = np.clip(sh * 1.7, 0, 1) * 0.85
    # a second, tight shadow hugging the strokes, so gold Chinese and warm-white English stay clear
    # over the brightest gold motifs of chapter IV; it is soft, not a hard outline
    tight = both.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2.0))
    tight = np.clip(np.asarray(tight, np.float32) / 255 * 1.8, 0, 1) * 0.95
    sh = np.maximum(sh, tight)
    col = (np.array(EN_COL, np.float32) * a_en[..., None] + np.array(ZH_COL, np.float32) * a_zh[..., None]) \
        / np.maximum(a[..., None], 1e-6)
    alpha = a + sh * (1 - a)
    rgb = col * (a / np.maximum(alpha, 1e-6))[..., None] + np.array([4, 5, 12], np.float32) * \
        ((sh * (1 - a)) / np.maximum(alpha, 1e-6))[..., None]
    x0 = int((W - bw) / 2)
    y0 = int(L["top"] - pad)
    return np.dstack([rgb, alpha]).astype(np.float32), x0, y0


_STARTS = [a for a, *_ in timeline.CAPTIONS]


def active(t):
    """(en, zh, opacity) of the caption at time t, or None."""
    i = bisect.bisect_right(_STARTS, t) - 1
    if i < 0:
        return None
    a, b, en, zh = timeline.CAPTIONS[i]
    if t >= b:
        return None
    o = min(1.0, (t - a) / FADE, (b - t) / FADE)
    return en, zh, max(0.0, o)


def draw(img, t):
    """Burn the caption of time t into img (uint8 or float32, H x W x 3), in place."""
    c = active(t)
    if c is None or c[2] <= 0:
        return img
    en, zh, o = c
    patch, x0, y0 = render(en, zh)
    h, w = patch.shape[:2]
    reg = img[y0:y0 + h, x0:x0 + w]
    a = patch[..., 3:4] * o
    if reg.dtype == np.uint8:
        reg[:] = np.clip(reg * (1 - a) + patch[..., :3] * a + 0.5, 0, 255).astype(np.uint8)
    else:
        reg *= 1 - a
        reg += patch[..., :3] * a
    return img
