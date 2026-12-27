"""Lettering and paper: captions, vertical brush text, title slips, seals and picture notes.

Every function returns premultiplied RGBA drawn at twice its size on the page.
"""

import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

os.chdir(Path(__file__).resolve().parent)
BRUSH = "build/fonts/YujiBoku-Regular.ttf"
MINCHO = "build/fonts/ShipporiMinchoB1-Bold.ttf"
MINCHO_M = "build/fonts/ShipporiMinchoB1-Medium.ttf"
HAN = "build/fonts/NotoSerifSC.ttf"
CREAM, GOLD, INK, RED = (250, 243, 226), (232, 200, 126), (28, 24, 22), (176, 44, 30)
S = 2


@lru_cache(None)
def font(path, size, weight=600):
    f = ImageFont.truetype(path, round(size * S))
    if path == HAN:
        f.set_variation_by_axes([weight])
    return f


def finish(im):
    a = np.asarray(im).astype("f4")
    a[..., :3] *= a[..., 3:] / 255
    return np.round(a).astype("u1")


def shaded(mask, color, blur=7, dark=0.8, spread=3):
    """Coloured lettering over a soft shadow."""
    glow = mask.filter(ImageFilter.MaxFilter(spread * S + 1)).filter(ImageFilter.GaussianBlur(blur * S))
    glow = glow.point(lambda v: min(255, int(v * dark * 1.7)))
    out = Image.new("RGBA", mask.size, (12, 10, 14, 0))
    out.putalpha(glow)
    top = Image.new("RGBA", mask.size, (*color, 0))
    top.putalpha(mask)
    out.alpha_composite(top)
    return out


TURN = "ー—―…〜（）「」『』・：-"
DROP = "、。"
SMALL = "ぁぃぅぇぉっゃゅょァィゥェォッャュョ"


def column(text, path, size, pitch=1.06, weight=600):
    """One vertical line of text as a mask; punctuation is turned or moved as in print."""
    f, em = font(path, size, weight), round(size * S)
    step = round(em * pitch)
    out = Image.new("L", (round(em * 1.5), step * len(text) + em // 2), 0)
    y = em // 4
    for ch in text:
        cell = Image.new("L", (em * 2, em * 2), 0)
        ImageDraw.Draw(cell).text((em, em), ch, font=f, fill=255, anchor="mm")
        if ch in TURN and ch != "・":
            cell = cell.rotate(-90)
        dx = dy = 0
        if ch in DROP:
            dx, dy = round(em * 0.62), round(-em * 0.60)
        elif ch in SMALL:
            dx, dy = round(em * 0.07), round(-em * 0.07)
        if ch != " ":
            at = (out.width // 2 - em + dx, y + em // 2 - em + dy)
            layer = Image.new("L", out.size, 0)
            layer.paste(cell, at)
            out = ImageChops.lighter(out, layer)
        y += step if ch != " " else step // 2
    return out


def upright(text, path, size, color=CREAM, pitch=1.06, gap=1.5, steps=None, blur=8, dark=0.8):
    """Vertical text, columns from right to left. Lines may step down the page like a poem card."""
    cols = [column(t, path, size, pitch) for t in text.split("\n")]
    em = round(size * S)
    steps = steps or [0] * len(cols)
    pad = round(26 * S)
    w = round(em * gap * (len(cols) - 1)) + round(em * 1.5) + pad * 2
    h = max(c.height + round(s * em) for c, s in zip(cols, steps)) + pad * 2
    mask = Image.new("L", (w, h), 0)
    for k, (c, s) in enumerate(zip(cols, steps)):
        x = w - pad - round(em * 1.5) - round(em * gap * k)
        layer = Image.new("L", mask.size, 0)
        layer.paste(c, (x, pad + round(s * em)))
        mask = ImageChops.lighter(mask, layer)
    return finish(shaded(mask, color, blur, dark))


def flat(text, path, size, color=CREAM, weight=600, blur=5, dark=0.85, spacing=0):
    f = font(path, size, weight)
    wide = sum(f.getlength(c) for c in text) + spacing * S * (len(text) - 1) if spacing else f.getlength(text)
    pad = round(22 * S)
    mask = Image.new("L", (round(wide) + pad * 2, round(size * S * 1.5) + pad * 2), 0)
    d, y = ImageDraw.Draw(mask), mask.height // 2
    if spacing:
        x = pad
        for c in text:
            d.text((x, y), c, font=f, fill=255, anchor="lm")
            x += f.getlength(c) + spacing * S
    else:
        d.text((pad, y), text, font=f, fill=255, anchor="lm")
    return finish(shaded(mask, color, blur, dark))


def caption(ja, zh):
    """Japanese in warm white above Chinese in soft gold."""
    top = Image.fromarray(flat(ja, MINCHO, 38 if len(ja) <= 40 else 35, (255, 249, 234), blur=6, dark=0.95))
    low = Image.fromarray(flat(zh, HAN, 36, (240, 214, 150), 620, 6, 0.95))
    out = Image.new("RGBA", (max(top.width, low.width), top.height + 50 * S), (0, 0, 0, 0))
    out.alpha_composite(low, ((out.width - low.width) // 2, out.height - low.height))
    out.alpha_composite(top, ((out.width - top.width) // 2, 0))
    return np.asarray(out)


def note(text):
    return flat(text, MINCHO, 22, (250, 243, 226), blur=4, dark=1.6)


@lru_cache(None)
def paper(w, h, seed=1, tone=(240, 228, 198)):
    rng = np.random.default_rng(seed)
    base = np.ones((h, w, 3), "f4") * tone
    for scale, amp in ((3, 3.0), (11, 4.0), (60, 6.0)):
        n = rng.normal(size=(h // scale + 2, w // scale + 2)).astype("f4")
        n = np.asarray(Image.fromarray(n).resize((w, h), Image.BICUBIC))
        base += n[..., None] * amp
    fibres = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(fibres)
    for _ in range(w * h // 5200):
        x, y, a, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(0, 6.3), rng.uniform(10, 34)
        d.line((x, y, x + r * np.cos(a), y + r * np.sin(a)), fill=60)
    base -= np.asarray(fibres.filter(ImageFilter.GaussianBlur(0.8)), "f4")[..., None] * 0.16
    return Image.fromarray(np.clip(base, 0, 255).astype("u1"))


def slip(ja, zh="", size=40, small=25, tone=(240, 228, 198)):
    """A paper title slip with the Japanese in one column and the Chinese beside it."""
    a = column(ja, MINCHO, size, 1.10)
    b = column(zh, HAN, small, 1.12, 560) if zh else None
    em = round(size * S)
    w = round(em * 1.65) + (round(small * S * 1.35) if b else 0)
    h = max(a.height, b.height if b else 0) + round(em * 0.55)
    margin = 16 * S
    out = Image.new("RGBA", (w + margin * 2, h + margin * 2), (0, 0, 0, 0))
    shade = Image.new("L", out.size, 0)
    ImageDraw.Draw(shade).rectangle((margin + 3, margin + 8, margin + w + 3, margin + h + 8), fill=170)
    out.putalpha(shade.filter(ImageFilter.GaussianBlur(7 * S / 2)))
    out.paste(paper(w, h, 1, tone), (margin, margin))
    d = ImageDraw.Draw(out)
    d.rectangle((margin + 7, margin + 7, margin + w - 8, margin + h - 8), outline=(*RED, 130), width=2)
    x = margin + w - round(em * 0.82) - a.width // 2
    ink = Image.new("RGBA", a.size, (*INK, 255))
    out.paste(ink, (x, margin + (h - a.height) // 2 + em // 16), a)
    if b:
        ink = Image.new("RGBA", b.size, (*RED, 255))
        out.paste(ink, (margin + round(small * S * 0.82) - b.width // 2 + 10, margin + (h - b.height) // 2), b)
    return finish(out)


def seal(ja, zh, color=RED):
    """A vermilion seal saying what kind of statement this is."""
    n, em = 150 * S, 58 * S
    face = Image.new("L", (n, n), 0)
    d = ImageDraw.Draw(face)
    d.rounded_rectangle((8, 8, n - 9, n - 9), 12 * S, fill=255)
    d.rounded_rectangle((20, 20, n - 21, n - 21), 8 * S, outline=0, width=5)
    for k, ch in enumerate(ja):
        d.text((n // 2, n // 2 + (k - 0.5) * em * 1.06), ch, font=font(BRUSH, 58), fill=0, anchor="mm")
    rng = np.random.default_rng(len(ja) + ord(ja[0]))
    wear = np.asarray(Image.fromarray(rng.normal(size=(n // 5, n // 5)).astype("f4")).resize((n, n), Image.BICUBIC))
    a = np.asarray(face, "f4") * np.clip(1.28 + wear * 0.22, 0.55, 1)
    out = Image.new("RGBA", (n + 60, n + 60 + 44 * S), (0, 0, 0, 0))
    glow = Image.new("L", out.size, 0)
    ImageDraw.Draw(glow).rounded_rectangle((30, 34, 30 + n, 34 + n), 12 * S, fill=150)
    out.putalpha(glow.filter(ImageFilter.GaussianBlur(12)))
    back = Image.new("RGBA", (n, n), (244, 232, 206, 255))
    body = Image.new("L", (n, n), 0)
    ImageDraw.Draw(body).rounded_rectangle((8, 8, n - 9, n - 9), 12 * S, fill=255)
    out.paste(back, (30, 30), body)
    ink = Image.new("RGBA", (n, n), (*color, 255))
    out.paste(ink, (30, 30), Image.fromarray(a.astype("u1")))
    word = Image.fromarray(flat(zh, HAN, 25, CREAM, 640, 4, 0.95))
    out = Image.fromarray(finish(out))
    out.alpha_composite(word, ((out.width - word.width) // 2, n + 34 - 22 * S // 2 - 10))
    return np.asarray(out)


def plate(name, years, zh, color=CREAM):
    """The name of a ruler: large brush letters, with the years and the Chinese name beside them."""
    big = Image.fromarray(upright(name, BRUSH, 132, color, 1.02, blur=14, dark=0.75))
    small = Image.fromarray(upright(years, MINCHO, 34, CREAM, 1.14))
    han = Image.fromarray(upright(zh, HAN, 34, GOLD, 1.16))
    w = big.width + small.width + han.width - 112 * S
    out = Image.new("RGBA", (w, max(big.height, small.height + 40 * S, han.height + 40 * S)), (0, 0, 0, 0))
    out.alpha_composite(han, (0, 46 * S))
    out.alpha_composite(small, (han.width - 46 * S, 46 * S))
    out.alpha_composite(big, (w - big.width, 0))
    return np.asarray(out)


if __name__ == "__main__":
    sheet = Image.new("RGBA", (3840, 2160), (70, 66, 74, 255))
    x = 20
    for a in (upright("鳴かぬなら、\n殺してしまえ、\nほととぎす。", BRUSH, 84, steps=(0, 1.2, 2.4)), slip("一五六〇年　桶狭間", "1560年 桶狭间"),
              seal("伝承", "传说"), seal("史料", "史料", (38, 62, 110)), plate("織田信長", "一五三四―一五八二", "织田信长")):
        im = Image.fromarray(a)
        sheet.alpha_composite(im, (x, 20))
        x += im.width + 30
    sheet.alpha_composite(Image.fromarray(caption("駿河の大名、今川義元が、大軍で尾張に攻め入ります。", "骏河大名今川义元率大军攻入尾张，")), (300, 1850))
    sheet.alpha_composite(Image.fromarray(note("狩野宗秀《織田信長像》1583年　長興寺蔵")), (40, 2020))
    sheet.convert("RGB").resize((1920, 1080), Image.LANCZOS).save("build/letters.jpg", quality=90)
