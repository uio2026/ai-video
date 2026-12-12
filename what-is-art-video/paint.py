"""Draw a miniature city as independent, high resolution theatre flats."""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw

os.chdir(Path(__file__).resolve().parent)
Path("build").mkdir(exist_ok=True)
R = random.Random(47)
rand = R.randint
pick = R.choice


def start(name, scale=2, w=3120, h=1020, offset=600):
    global im, d, s, off, layer
    s = scale
    off = offset
    layer = name
    im = Image.new("RGBA", (w * s, h * s))
    d = ImageDraw.Draw(im)


def xy(x, y):
    return (round((x + off) * s), round(y * s))


def box(x, y, w, h, c):
    d.rectangle((xy(x, y), xy(x + w, y + h)), fill=c)


def oval(x, y, w, h, c):
    d.ellipse((xy(x - w, y - h), xy(x + w, y + h)), fill=c)


def line(x, y, X, Y, c, w=1):
    d.line((xy(x, y), xy(X, Y)), fill=c, width=max(1, round(s * w)))


def poly(points, c):
    d.polygon([xy(x, y) for x, y in points], fill=c)


def save():
    im.save("build/" + layer + ".png", compress_level=2)


def cable(x, y, X, Y, a, c, w):
    p = [
        xy(x + (X - x) * j / 80, y + (Y - y) * j / 80 + a * math.sin(math.pi * j / 80))
        for j in range(81)
    ]
    d.line(p, fill=c, width=max(1, round(w * s)))


def chimney(x, y, h, c):
    box(x, y - h, 12, h, c)
    box(x - 2, y - h, 16, 4, c)


def antenna(x, y, c):
    line(x, y, x, y - 47, c, 1.5)
    for j in range(3):
        line(x - 11, y - 44 + 5 * j, x + 9, y - 44 + 5 * j, c, 0.83)


def town(n):
    start("town" + str(n))
    dark, side, lit, pale, glass = [
        ("#406081", "#476c8b", "#89a7ba", "#9dbac5", "#547897"),
        ("#243d5e", "#305274", "#52809d", "#a6c8d8", "#182f50"),
        ("#11253f", "#1a3554", "#33516c", "#88b3ce", "#091a33"),
    ][n]
    x = -600
    while x < 2500:
        w = rand(38, 83) + n * 24
        y = rand(333, 490) + n * 83 + round(54 * math.sin(0.006 * x + n))
        if n == 2 and 840 < x < 1480:
            y += 107
        box(x, y, w, 900 - y, dark)
        box(x, y, w * 0.23, 900 - y, side)
        if R.random() < 0.58:
            poly([(x - 4, y), (x + w * 0.2, y - 24), (x + w * 0.78, y - 24), (x + w + 5, y)], dark)
            line(x, y, x + w * 0.2, y - 24, lit, 2)
        if R.random() < 0.62:
            chimney(x + 9, y, rand(21, 46), dark)
        if R.random() < 0.41:
            antenna(x + w * 0.59, y, dark)
        box(x - 2, y, w + 4, 2, lit)
        box(x - 2, y + 4, w + 4, 4, dark)
        step = 10 + 5 * n
        for b in range(y + 14, 865, step + 6):
            if n == 2:
                line(x, b - 4, x + w, b - 4, side)
            for a in range(x + 6, x + w - step + 4, step):
                g = pick([glass, dark, side, glass, lit, glass, pale if rand(0, 3) == 0 else glass])
                box(a, b, step * 0.49, step * 0.67, g)
                if n > 0:
                    line(a, b + step * 0.36, a + step * 0.49, b + step * 0.36, dark)
                    box(a - 1, b + step * 0.72, step * 0.58, 1, lit)
        x += w + rand(-4, 6)
    save()


def tower():
    start("tower")
    c = "#253c5e"
    l = "#426786"
    for x, h, r in [(485, 356, 76), (605, 387, 32), (1715, 393, 63)]:
        oval(x, h, r, 1.12 * r, c)
        for j in range(1, 6):
            a = j * 0.21
            pts = [
                xy(x - r * a * math.sin(k * math.pi / 34), h - r * 1.12 * math.cos(k * math.pi / 34))
                for k in range(18)
            ]
            d.line(pts, fill=l, width=3)
        box(x - r, h, 2 * r, 390, c)
        box(x - r - 5, h, 2 * r + 10, 6, l)
        for a in range(x - r + 4, x + r, 12):
            box(a, h + 10, 4, 52, l)
        box(x - 6, h - r * 1.17 - 13, 12, 27, c)
        poly([(x - 10, h - r * 1.17 - 10), (x, h - r * 1.17 - 37), (x + 10, h - r * 1.17 - 10)], c)
        line(x, h - r * 1.17, x, h - r * 1.17 - 57, c, 2)
    x = 340
    box(x - 41, 293, 82, 470, c)
    box(x - 43, 278, 86, 21, c)
    poly([(x - 48, 277), (x - 18, 236), (x, 151), (x + 18, 236), (x + 48, 277)], c)
    for y in (275, 294, 386, 399, 481):
        box(x - 46, y, 92, 4, l)
    for a in (x - 40, x + 36):
        box(a, 300, 4, 307, l)
    oval(x, 343, 32, 32, l)
    oval(x, 343, 28, 28, "#9fbfcd")
    for i in range(12):
        a = i * math.pi / 6
        line(
            x + 22 * math.sin(a),
            343 + 22 * math.cos(a),
            x + 26 * math.sin(a),
            343 + 26 * math.cos(a),
            c,
            2,
        )
    line(x, 343, x - 10, 327, c, 3)
    line(x, 343, x - 9, 321, c, 2)
    for i in range(4):
        box(x - 29 + i * 16, 420, 8, 49, "#112b4b")
    save()


def house():
    start("house", 4, 830, 930, -762)
    c = "#0a162b"
    wall = "#1a2a43"
    trim = "#37516b"
    for x, y, w in [(797, 526, 191), (1350, 485, 206), (983, 369, 369)]:
        box(x, y, w, 860 - y, wall)
        box(x + w * 0.82, y, 0.18 * w, 860 - y, "#102139")
        for _ in range(1650):
            a = rand(x, x + w - 5)
            b = rand(y, 820)
            box(a, b, rand(1, 6), 0.61, pick(["#223652", "#13253e"]))
        chimney(x + w * 0.21, y, 105, c)
        chimney(x + w * 0.21 + 17, y, 103, c)
        antenna(x + w * 0.73, y - 49, c)
        poly([(x - 13, y), (x + 22, y - 74), (x + w - 28, y - 74), (x + w + 12, y)], c)
        for j in range(12):
            a = x + 23 + j * (w - 50) / 12
            line(a, y - 74, a + (j - 6) * 5, y, wall, 1.2)
        box(x + 21, y - 74, w - 48, 3, trim)
        for a in [x + w * 0.29, x + w * 0.7]:
            box(a - 15, y - 41, 30, 34, wall)
            box(a - 10, y - 37, 20, 26, "#35516d")
            line(a, y - 37, a, y - 8, c, 2)
            poly([(a - 21, y - 42), (a, y - 56), (a + 21, y - 42)], trim)
        box(x - 11, y, w + 22, 7, trim)
        box(x - 6, y + 8, w + 12, 13, c)
        for j in range(3):
            b = y + 55 + 123 * j
            box(x, b + 85, w, 4, trim)
            box(x, b + 89, w, 7, c)
            for k in range(3 if w > 300 else 2):
                a = x + (k + 0.5) * w / (3 if w > 300 else 2)
                if w > 300 and k == 1 and j == 0:
                    continue
                box(a - 24, b - 4, 48, 68, c)
                box(a - 26, b - 7, 52, 4, trim)
                box(a - 19, b, 38, 58, pick(["#101d2f", "#112038", "#2b4563"]))
                box(a - 1, b, 2, 58, c)
                box(a - 20, b + 16, 40, 2, c)
                box(a - 25, b + 58, 50, 4, trim)
                if k == 0 or j % 2 == 0:
                    for p in range(-30, 31, 5):
                        box(a + p, b + 42, 1.4, 23, c)
                    box(a - 34, b + 40, 68, 2, c)
                    box(a - 36, b + 64, 72, 4, c)
        for a in (x + 5, x + w - 12):
            box(a, y + 18, 6, 437, c)
            box(a + 1, y + 18, 1, 437, trim)
    # Hero window. Clear opening is drawn in the shader.
    box(1112, 397, 112, 109, c)
    box(1110, 393, 116, 5, trim)
    box(1116, 400, 104, 104, "#4d5966")
    box(1119, 403, 98, 101, c)
    box(1107, 504, 122, 5, "#53657b")
    box(1102, 509, 132, 6, c)
    for x in range(1109, 1231, 7):
        box(x, 483, 1.3, 32, c)
        oval(x, 492, 1.52, 1.52, c)
    box(1107, 480, 125, 2.6, c)
    save()
    start("still", 4, 220, 210, -1060)
    # window foreground in local height coordinates, y offset 340
    box(1166, 64, 3.8, 100, c)
    box(1121, 89, 95, 3, c)
    # lampshade
    line(1189, 63, 1189, 100, c, 1)
    poly([(1181, 99), (1197, 99), (1203, 111), (1175, 111)], "#503734")
    box(1175, 110, 28, 1.8, "#97603d")
    # rubber plant and books
    box(1137, 151, 14, 13, c)
    box(1135, 150, 18, 3, c)
    for j in range(11):
        a = 1144 + rand(-13, 14)
        b = rand(115, 145)
        line(1144, 150, a, b, c, 0.84)
        oval(a, b, rand(2, 5), 2.36, c)
    for j in range(4):
        box(1194 + j * 4, 163 - 9 - j % 3 * 3, 3, 11 + j % 3 * 3, c)
    for x in range(1109, 1231, 7):
        box(x, 143, 1.3, 22, c)
        oval(x, 152, 1.52, 1.52, c)
    box(1107, 140, 125, 2.6, c)
    save()


def bridge():
    start("bridge")
    c = "#071329"
    l = "#243c59"
    for x in range(-600, 2600, 259):
        box(x, 753, 32, 140, c)
        for j in range(113):
            a = j / 112 * math.pi
            line(
                x + 15 + 129 * (1 - math.cos(a)),
                866 - 98 * math.sin(a),
                x + 15 + 129 * (1 - math.cos(a)),
                749,
                c,
                5,
            )
        box(x - 6, 778, 44, 7, l)
        box(x - 8, 837, 48, 9, c)
        line(x + 14, 743, x + 14, 615, c, 4)
        line(x - 3, 619, x + 39, 619, c, 3)
        cable(x + 14, 615, x + 273, 615, 18, c, 1.35)
        line(x + 14, 625, x + 273, 625, c, 1)
        for j in range(26):
            box(x + j * 10, 724, 1.5, 24, c)
    box(-600, 723, 3120, 2, c)
    box(-600, 739, 3120, 19, c)
    box(-600, 752, 3120, 2, l)
    save()
    start("train", 2, 1800, 140, 0)
    for j in range(6):
        x = 7 + j * 298
        box(x + 7, 33, 268, 77, "#101c36")
        box(x, 42, 289, 64, "#172a43")
        box(x + 13, 29, 260, 5, "#374860")
        box(x + 50, 25, 70, 5, "#0c1c32")
        box(x, 85, 289, 3, "#527d8f")
        for a in (x + 30, x + 249):
            oval(a, 110, 13, 13, "#080e20")
        for k in range(10):
            a = x + 10 + 27 * k
            box(a, 51, 23, 26, "#7298ad")
            box(a, 51, 23, 5, "#a4c7d2")
            if rand(0, 2):
                b = a + rand(5, 17)
                oval(b, 65, 4, 5, "#213248")
                oval(b, 77, 6, 8, "#213248")
            box(a, 51, 1, 26, "#263f57")
        box(x + 286, 86, 11, 12, "#13243e")
    save()
    start("wires")
    for x, y in [(-450, 170), (188, 270), (1820, 158)]:
        box(x, y, 13, 813, "#061126")
        for j in range(3):
            box(x - 28, y + 16 + j * 17, 75, 5, "#071428")
            for k in [-22, 34]:
                box(x + k, y + 7 + j * 17, 7, 12, "#071428")
    for j in range(3):
        cable(188, 286 + j * 17, 1820, 174 + j * 17, 48 + 12 * j, "#081529", 1.75)
        cable(-450, 186 + j * 17, 188, 286 + j * 17, 32, "#081529", 2)
    save()


if __name__ == "__main__":
    for n in range(3):
        town(n)
    tower()
    house()
    bridge()
