"""The little cuckoo (hototogisu) and its pine branch, painted in code."""

import math
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

os.chdir(Path(__file__).resolve().parent)
from letters import finish

S = 4


def curve(points, n=14, closed=True):
    """A smooth line through the points."""
    p = [np.array(q, "f8") for q in points]
    out, m = [], len(p)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] if closed else p[min(m - 1, max(0, i + k))] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t**3)))
    return out if closed else [*out, tuple(p[-1])]


class Sheet:
    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def mask(self, pts, blur=0.0, smooth=True, closed=True):
        m = Image.new("L", self.im.size, 0)
        q = curve(pts) if smooth else pts
        ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in q], fill=255)
        return m.filter(ImageFilter.GaussianBlur(blur * S)) if blur else m

    def fill(self, mask, color, alpha=1.0):
        layer = Image.new("RGBA", self.im.size, (*color, 0))
        layer.putalpha(mask.point(lambda v: int(v * alpha)))
        self.im.alpha_composite(layer)

    def stroke(self, pts, width, color, alpha=1.0, within=None, taper=False):
        m = Image.new("L", self.im.size, 0)
        d = ImageDraw.Draw(m)
        q = curve(pts, closed=False) if len(pts) > 2 else pts
        for i, (x, y) in enumerate(q):
            r = width * S / 2 * (math.sin(math.pi * min(1, (i + 1) / (len(q) + 1))) ** 0.6 if taper else 1)
            d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=255)
            if i and not taper:
                x0, y0 = q[i - 1]
                d.line((x0 * S, y0 * S, x * S, y * S), fill=255, width=max(1, round(2 * r)))
        if within is not None:
            m = ImageChops.multiply(m, within)
        self.fill(m, color, alpha)

    def done(self):
        w, h = self.im.size
        return finish(self.im.resize((w // 2, h // 2), Image.LANCZOS))


SLATE, DEEP, PALE, BAR = (84, 98, 124), (38, 46, 68), (222, 222, 212), (48, 54, 70)


@lru_cache(None)
def perched(beak=0.0, lift=0.0, puff=0.0):
    """Facing left on a branch at y = 300. beak 0..1 opens, lift raises the head, puff fills the throat."""
    s = Sheet(460, 400)
    a = math.radians(-26 * lift)
    hub = (196, 168)

    def turn(p):
        x, y = p[0] - hub[0], p[1] - hub[1]
        return hub[0] + x * math.cos(a) + y * math.sin(a), hub[1] - x * math.sin(a) + y * math.cos(a)

    tail = s.mask([(282, 236), (330, 262), (392, 316), (424, 352), (410, 364), (376, 346), (318, 300), (272, 266)])
    s.fill(tail, DEEP)
    for k in range(5):
        x, y = 318 + k * 20, 272 + k * 18
        s.fill(s.mask([(x, y + 8), (x + 8, y + 2), (x + 11, y + 10), (x + 3, y + 16)]), PALE, 0.75)
    body = s.mask([(166, 190), (186, 150), (222, 148), (262, 182), (298, 232), (300, 262), (262, 282),
                   (216, 284), (178, 262), (160, 226)])
    s.fill(body, PALE)
    shade = s.mask([(190, 290), (310, 290), (316, 230), (262, 250), (210, 262)], 9)
    s.fill(ImageChops.multiply(shade, body), (120, 128, 146), 0.6)
    for k in range(6):  # barred breast
        y = 206 + k * 13.5
        s.stroke([(150, y + 2), (180, y + 9), (214, y + 10), (250, y + 2)], 3.6, BAR, 0.85, body)
    s.fill(s.mask([(204, 142), (236, 150), (272, 188), (304, 236), (276, 236), (226, 180)]), SLATE)
    head = s.mask([turn(p) for p in [(150, 152), (156, 124), (182, 108), (210, 114), (228, 138), (232, 170),
                                     (222, 198 + 4 * puff), (190, 206 + 10 * puff), (162 - 8 * puff, 190 + 4 * puff)]])
    s.fill(head, (112, 124, 146))
    cap = s.mask([turn(p) for p in [(150, 146), (160, 120), (184, 107), (212, 114), (232, 142), (234, 172), (214, 152), (182, 138)]], 2.5)
    s.fill(ImageChops.multiply(cap, head), SLATE)
    wing = s.mask([(214, 162), (246, 172), (286, 214), (330, 268), (352, 296), (322, 290), (276, 272), (236, 244), (212, 206)])
    s.fill(wing, SLATE)
    for k in range(6):
        s.stroke([(232 + k * 7, 196 + k * 11), (272 + k * 8, 232 + k * 9), (312 + k * 6, 272 + k * 4)], 2.2, DEEP, 0.75, wing)
    rim = s.mask([(212, 160), (246, 170), (290, 214), (284, 216), (244, 180), (214, 168)], 1.4)
    s.fill(rim, (176, 188, 206), 0.75)
    gape = 15 * beak
    root, low = (156, 146), (158, 158)
    s.fill(s.mask([turn(p) for p in [(158, 141), (136, 143 - gape * 0.55), (116, 150 - gape), (134, 151 - gape * 0.45), (158, 151)]]), (36, 36, 42))
    if beak > 0.05:
        s.fill(s.mask([turn(p) for p in [(158, 148), (136, 151 - gape * 0.4), (134, 156 + gape * 0.5), (158, 157)]]), (196, 62, 44))
    s.fill(s.mask([turn(p) for p in [(158, 152), (136, 154 + gape * 0.5), (121, 155 + gape), (137, 160 + gape * 0.55), (160, 162)]]), (52, 50, 54))
    x, y = turn((176, 142))
    d = ImageDraw.Draw(s.im)
    for r, c in ((9.5, (214, 170, 62)), (6.6, (20, 18, 24))):
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(*c, 255))
    d.ellipse(((x - 4.4) * S, (y - 4.6) * S, (x - 1) * S, (y - 1.2) * S), fill=(255, 250, 236, 255))
    for x in (208, 238):
        s.stroke([(x, 276), (x - 3, 296)], 5, (168, 128, 60))
        for dx in (-13, -4, 6):
            s.stroke([(x - 3, 295), (x + dx - 2, 303)], 4.2, (168, 128, 60))
    return s.done()


@lru_cache(None)
def flying(phase):
    """Seen from the side, flying left; phase 0..15 steps through one wingbeat."""
    s = Sheet(460, 400)
    k = math.sin(phase / 16 * 2 * math.pi)
    far, near = -k * 0.9 + 0.12, -k
    c = (240, 208)

    def wing(v, tone, dx):
        tip = (c[0] + 66 + dx, c[1] + v * 158)
        mid = (c[0] - 34 + dx, c[1] + v * 78)
        m = s.mask([(c[0] - 40 + dx, c[1] + 2), mid, (tip[0] - 34, tip[1] - v * 18), tip,
                    (c[0] + 62 + dx, c[1] + v * 84), (c[0] + 46 + dx, c[1] + v * 26), (c[0] + 40 + dx, c[1] + 4)])
        s.fill(m, tone)
        for j in range(6):
            u = j / 6
            a = (c[0] - 22 + dx + 56 * u, c[1] + v * 20)
            b = (c[0] - 22 + dx + 86 * u, c[1] + v * (64 + 60 * u))
            s.stroke([a, b], 2.0, DEEP if tone != DEEP else BAR, 0.7, m)

    wing(far, DEEP, 10)
    s.fill(s.mask([(280, 204), (330, 202), (392, 196), (420, 204), (394, 220), (330, 226), (282, 220)]), DEEP)
    body = s.mask([(132, 196), (156, 180), (196, 178), (248, 186), (296, 200), (290, 222), (244, 238), (196, 238), (156, 222)])
    s.fill(body, PALE)
    for j in range(7):
        x = 176 + j * 17
        s.stroke([(x, 214), (x + 3, 226), (x + 1, 242)], 3.4, BAR, 0.8, body)
    s.fill(ImageChops.multiply(s.mask([(120, 168), (210, 164), (310, 190), (310, 206), (220, 208), (150, 204)], 3), body), SLATE)
    s.fill(s.mask([(138, 197), (116, 201), (104, 206), (120, 208), (140, 208)]), (36, 36, 42))
    d = ImageDraw.Draw(s.im)
    for r, t in ((6.6, (214, 170, 62)), (4.4, (20, 18, 24))):
        d.ellipse(((156 - r) * S, (197 - r) * S, (156 + r) * S, (197 + r) * S), fill=(*t, 255))
    wing(near, SLATE, 0)
    return s.done()


@lru_cache(None)
def branch():
    """A pine bough reaching in from the right."""
    s = Sheet(1240, 620)
    rng = np.random.default_rng(7)
    limbs = [([(1250, 250), (1060, 268), (880, 300), (700, 296), (520, 318), (360, 308), (230, 326)], 30),
             ([(900, 300), (800, 360), (700, 420), (610, 446)], 14), ([(1080, 268), (1000, 200), (930, 150), (850, 128)], 15),
             ([(520, 318), (440, 366), (380, 388)], 9), ([(1120, 264), (1040, 360), (970, 440), (900, 486)], 13)]
    ends = []
    for pts, wide in limbs:
        q = curve(pts, 150, closed=False)
        for i, (x, y) in enumerate(q):
            r = wide * (1 - 0.72 * i / len(q)) / 2 * (1 + 0.10 * math.sin(x * 0.11) * math.sin(x * 0.043 + y * 0.1))
            d = ImageDraw.Draw(s.im)
            d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=(26, 24, 34, 255))
            d.ellipse(((x - r) * S, (y - r) * S, (x + r * 0.4) * S, (y - r * 0.35) * S), fill=(74, 80, 100, 255))
        ends += [q[j] for j in range(len(q) // 2, len(q), 98)] + [q[-1]]
    for x, y in ends:  # fans of needles
        if 400 < x < 700 and 296 < y < 326:
            continue
        tone = rng.integers(0, 3)
        for _ in range(64):
            a = rng.uniform(math.pi * 1.02, math.pi * 1.98)
            r = rng.uniform(38, 66)
            c = [(34, 52, 62), (46, 68, 74), (26, 38, 52)][(tone + rng.integers(0, 2)) % 3]
            s.stroke([(x, y), (x + r * math.cos(a) * 1.15, y + r * math.sin(a) * 0.72 + 5)], 1.7, c)
    return s.done()


if __name__ == "__main__":
    page = Image.new("RGBA", (1920, 1080), (70, 84, 110, 255))
    b = Image.fromarray(branch())
    page.alpha_composite(b.resize((1240, 620)), (700, 350))
    for k, a in enumerate((perched(), perched(1.0, 1.0, 1.0), flying(4), flying(0), flying(12))):
        im = Image.fromarray(a).resize((460, 400))
        page.alpha_composite(im, (20 + (k % 4) * 470, 20 if k < 4 else 600))
    page.alpha_composite(Image.fromarray(perched()).resize((460, 400)), (1000, 362))
    page.convert("RGB").save("build/bird.jpg", quality=92)
