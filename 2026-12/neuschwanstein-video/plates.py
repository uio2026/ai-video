"""Layered illustrations in elevation. Coordinates are graphic, not measured."""

from PIL import Image, ImageDraw, ImageFont
import random, math, os
from functools import lru_cache
import numpy as np

ink = "#263e43"
rust = "#99462f"
cream = "#fcf5df"
slate = "#446675"
gold = "#d9a254"


@lru_cache(None)
def font(s, face="SERIF"):
    return ImageFont.truetype(
        os.getenv(face, dict(SERIF="georgia.ttf", ENGLISH="segoeuib.ttf", CHINESE="msyh.ttc")[face]),
        s,
    )


def txt(x, y, s, size=28, c=ink, a="mm", f="ENGLISH"):
    d.text((x, y), s, font=font(size, f), fill=c, anchor=a)


def line(*p, c=ink, w=2):
    d.line(p, fill=c, width=w, joint="curve")


def poly(p, c, b=ink, w=2):
    d.polygon(p, c, b, width=w)


def box(x, y, r, b, c, edge=ink, w=2):
    d.rectangle((x, y, r, b), c, edge, width=w)


def dot(x, y, r, c):
    d.ellipse((x - r, y - r, x + r, y + r), c, ink, width=2)


def arch(x, y, r, b, c):
    d.pieslice((x - r, y - r, x + r, y + r), 180, 360, c, ink, width=2)
    box(x - r, y, x + r, b, c)
    line(x - r + 2, y, x + r - 2, y, c=c, w=4)


def beam(x, y, u, v, c="#b68050", w=10):
    line(x, y, u, v, w=w + 4)
    line(x, y, u, v, c=c, w=w)
    line(x, y, u, v, c="#f1cd91", w=1)


def wall(x, y, r, b, h, colors):
    for j, t in enumerate(range(b, y, -h)):
        for k in range(x - (j % 2) * h, r, 2 * h):
            box(max(x, k), max(y, t - h), min(k + h * 2, r), t, R.choice(colors), "#736052", 1)
            line(max(x, k) + 1, t - h + 2, min(k + h * 2, r) - 1, t - h + 2, c="#f2d7b1", w=1)
            for a in range(4):
                u = R.randint(max(x, k), min(k + h * 2, r) - 1)
                v = t - R.randint(3, h - 2)
                line(u, v, min(r, u + R.randint(2, 10)), v, c="#97816a", w=1)


stone = ["#f6ebd3", "#ece1cb", "#fff8e8", "#e0d6bd"]
red = ["#bc593d", "#c97049", "#ac5036", "#b76647", "#d87a56"]


def roof(x, y, r, h):
    poly([(x - 9, y), (x + 24, y - h), (r - 24, y - h), (r + 10, y)], slate)
    for i in range(6, h, 7):
        line(x - 6 + 33 * i / h, y - i, r + 7 - 33 * i / h, y - i, c="#86a1a0", w=1)
    line(x + 20, y - h, r - 20, y - h, w=5)
    for u in [x + 23, r - 23]:
        line(u, y - h, u, y - h - 21)
        dot(u, y - h - 18, 4, gold)


def tower(x, y, b, r, h):
    wall(x - r, y, x + r, b, 12, stone)
    box(x + r * 0.4, y, x + r, b, "#b8b4a4")
    for a in (y + 6, y + 16, b - 16):
        box(x - r - 4, a, x + r + 4, a + 5, cream)
    for u in [x - r * 0.55, x, x + r * 0.55]:
        arch(u, y + 38, r * 0.13, y + 62, ink)
    for t in range(y + 102, b - 24, 60):
        box(x - 3, t, x + 3, t + 15, ink)
    poly([(x - r - 9, y + 2), (x, y - h), (x + r + 9, y + 2)], slate)
    for k in [-0.75, -0.4, 0, 0.4, 0.75]:
        line(x, y - h, x + k * r, y, c="#bec9b9", w=1)
    line(x, y - h, x, y - h - 34)
    dot(x, y - h - 10, 5, gold)


def house(x, y, r, b, n, gate=False):
    wall(x, y, r, b, 12, red if gate else stone)
    roof(x, y, r, 65 if gate else 92)
    for t in range(y + 17, b - 24, 66):
        box(x - 4, t - 12, r + 4, t - 6, cream)
        for u in range(x + 28, r - 12, (r - x) // n):
            if gate and abs(u - (x + r) / 2) < 58 and t > b - 125:
                continue
            arch(u, t + 14, 12, t + 42, cream)
            arch(u, t + 15, 8, t + 40, ink)
            line(u, t + 10, u, t + 40, c="#d6b47a")
            box(u - 14, t + 41, u + 14, t + 45, cream)
    if gate:
        u = (x + r) // 2
        arch(u, b - 60, 50, b, cream)
        arch(u, b - 60, 38, b, ink)
        for a in range(0, 181, 15):
            p = math.radians(a)
            line(
                u + 39 * math.cos(p),
                b - 60 - 39 * math.sin(p),
                u + 50 * math.cos(p),
                b - 60 - 50 * math.sin(p),
            )


def ridge():
    for i, c in enumerate(["#d8d4bf", "#bfcbc0", "#98afa9"]):
        a = [
            (u, 490 + i * 90 + 65 * math.sin(0.008 * u + 3 * i) + R.randint(-18, 18))
            for u in range(-20, 1951, 16)
        ]
        poly(a + [(1960, 1080), (0, 1080)], c, None)
    for x in range(0, 1920, 9):
        b = 830 + int(math.cos(x * 0.01) * 48)
        for h in range(R.randint(60, 160), 15, -18):
            poly(
                [(x, b - h - 37), (x - h * 0.105 - 7, b - h + 20), (x + h * 0.105 + 7, b - h + 20)],
                "#527572",
                None,
            )
    box(0, 880, 1920, 1080, "#527572", None)
    poly(
        [
            (0, 1080),
            (0, 987),
            (180, 899),
            (280, 740),
            (1030, 740),
            (1100, 794),
            (1610, 794),
            (1720, 934),
            (1920, 1030),
            (1920, 1080),
        ],
        "#b3a48b",
    )
    for i in range(600):
        x = R.randrange(205, 1660)
        y = R.randrange(745 + (x > 1020) * 55 + max(0, 285 - x) * 2 + max(0, x - 1600) * 2, 1080)
        line(
            x,
            y,
            x - R.randint(3, 36),
            y + R.randint(7, 60),
            c=R.choice(["#807465", "#decfb1", "#746f62"]),
            w=1,
        )


def caption(x, y, s, x1, y1):
    txt(x, y, s, 25, rust)
    line(x, y + 24, x, y + 52, x1, y1, c=rust)
    dot(x1, y1, 6, gold)


@lru_cache(14)
def layer(k):
    global d, R
    R = random.Random(1200)
    im = Image.new("RGBA", (1920, 1080))
    d = ImageDraw.Draw(im)
    if k == "paper":
        arr = np.random.default_rng(2).normal(0, 3, (1080, 1920, 1)) + [240, 232, 210]
        im = Image.fromarray(arr.astype("uint8")).convert("RGBA")
        d = ImageDraw.Draw(im)
        for u in range(0, 1920, 48):
            line(u, 0, u, 1080, c="#e1dbc6", w=1)
        for v in range(0, 1080, 48):
            line(0, v, 1920, v, c="#e1dbc6", w=1)
        for u in range(76, 1856, 20):
            line(u, 858, u, 858 + (13 if (u - 76) % 100 == 0 else 6), w=1)
    elif k == "ridge":
        ridge()
    elif k == "rock":
        p = [
            (280, 740),
            (350, 630),
            (460, 580),
            (543, 563),
            (605, 523),
            (755, 523),
            (792, 576),
            (930, 625),
            (1030, 740),
        ]
        poly(p, "#a58f75")
        for x in range(363, 973, 6):
            y = np.interp(x, *zip(*p))
            line(x, y + 1, x - 38, 740, c=R.choice(["#dcc7a0", "#746553"]), w=1)
    elif k == "gate":
        house(1280, 530, 1550, 794, 5, True)
        for x in [1280, 1550]:
            tower(x, 490, 794, 31, 79)
        caption(1470, 262, "GATEHOUSE", 1435, 456)
    elif k == "palace":
        house(368, 332, 787, 740, 8)
        house(740, 440, 1000, 740, 5)
        tower(392, 323, 740, 34, 102)
        tower(735, 248, 740, 44, 128)
        tower(989, 388, 740, 28, 72)
        for u in [485, 565, 645]:
            tower(u, 304, 339, 16, 40)
        caption(1034, 180, "MAIN PALACE", 814, 388)
    elif k == "base":
        wall(286, 686, 1610, 824, 46, ["#acaba1", "#bdbcae", "#c9c4b2"])
        box(280, 671, 1616, 691, cream)
        for x in range(300, 1610, 7):
            line(x, 690, x + 8, 674, w=1)
        txt(952, 758, "C E M E N T E D    F O U N D A T I O N S", 25)
    elif k == "block":
        poly([(605, 475), (762, 370), (1358, 370), (1201, 475)], cream)
        poly([(1201, 475), (1358, 370), (1358, 565), (1201, 670)], "#b6aa91")
        box(605, 475, 1201, 670, "#ddc9a6")
        poly([(765, 449), (849, 393), (1199, 393), (1115, 449)], ink)
        txt(905, 569, "5  ·  IX  ·  1869", 52, ink, "mm", "SERIF")
        for i in range(70):
            x = R.randint(612, 1190)
            y = R.choice([R.randrange(481, 521), R.randrange(616, 661)])
            line(x, y, x + 6, y - 2, c="#a38968", w=1)
    elif k == "items":
        box(772, 300, 907, 389, cream)
        box(791, 315, 882, 365, None)
        for x in range(810, 874, 20):
            line(x, 315, x, 365)
        line(791, 341, 882, 341)
        for x in [947, 990, 1033]:
            dot(x, 362, 24, gold)
            dot(x, 362, 18, "#edc981")
            txt(x, 360, "I", 18)
        box(1078, 270, 1162, 386, cream)
        dot(1120, 314, 22, slate)
        poly([(1085, 373), (1095, 348), (1120, 337), (1146, 348), (1155, 373)], slate)
    elif k == "lid":
        poly([(605, 415), (762, 310), (1358, 310), (1201, 415)], "#f3e4c6")
        poly([(1201, 415), (1358, 310), (1358, 370), (1201, 475)], "#b6aa91")
        box(605, 415, 1201, 475, "#ddc9a6")
    elif k == "hoist":
        wall(180, 540, 853, 852, 24, red)
        for x in range(210, 900, 164):
            beam(x, 262, x, 860)
            if x < 850:
                for y in (345, 515, 685):
                    beam(x, y, x + 164, y + 170, w=7)
                    beam(x + 164, y, x, y + 170, w=7)
        for y in [345, 515, 685, 855]:
            beam(156, y, 943, y, w=16)
        beam(760, 845, 760, 131, w=24)
        beam(760, 380, 1106, 190, w=20)
        beam(745, 186, 1336, 186, w=21)
        line(761, 125, 1302, 174, w=4)
        for x in (760, 1302):
            dot(x, 174, 28, ink)
            dot(x, 174, 21, gold)
            dot(x, 174, 8, ink)
        line(760, 146, 1302, 146, w=4)
        line(732, 174, 732, 795, w=4)
        caption(1576, 255, "HOIST LINE", 1304, 390)
    elif k == "load":
        wall(1182, 666, 1422, 768, 25, red)
        beam(1150, 778, 1454, 778, w=18)
        line(1160, 776, 1302, 568, 1444, 776, w=5)
        dot(1302, 568, 10, gold)
    elif k in ("brick", "skin"):
        skin = k == "skin"
        wall(423, 185, 1497, 845, 55 if skin else 30, stone if skin else red)
        x, y = 960, 490
        for j in range(19):

            def pt(j, r):
                a = j * math.pi / 19
                return x + r * math.cos(a), y - r * math.sin(a)

            poly(
                [pt(j, 160), pt(j, 225), pt(j + 1, 225), pt(j + 1, 160)],
                R.choice(stone if skin else red),
            )
        if skin:
            for u in [735, 1120]:
                wall(u, 490, u + 65, 845, 59, stone)
            for u in [724, 1109]:
                box(u, 483, u + 87, 504, cream)
            box(413, 166, 1507, 185, cream)
            box(410, 145, 1510, 166, cream)
        arch(960, 490, 160, 845, ink)
        for j in range(3):
            arch(856 + j * 104, 514, 47, 807, slate)
            for y in range(540, 806, 38):
                line(811 + j * 104, y, 901 + j * 104, y, c="#94a899", w=1)
        for u in [908, 1012]:
            box(u - 8, 527, u + 8, 804, cream)
            box(u - 15, 507, u + 15, 527, "#c9b494")
            box(u - 13, 790, u + 13, 805, cream)
        box(776, 806, 1144, 843, cream)
    elif k == "hall":
        for x in [370, 1370]:
            wall(x, 305, x + 180, 835, 24, stone)
        wall(370, 758, 1550, 846, 22, stone)
        roof(346, 306, 1574, 180)
        for x in [430, 1430]:
            for y in [401, 631]:
                arch(x + 30, y, 32, y + 78, ink)
        for y, n in [(405, "IV"), (641, "III")]:
            txt(279, y, n, 39, ink, "mm", "SERIF")
            line(315, y, 369, y)
    elif k == "steel":
        for x in [552, 1316]:
            box(x, 313, x + 52, 758, slate)
            for i in range(316, 752, 20):
                dot(x + 26, i, 4, gold)
            for u in [x + 10, x + 42]:
                line(u, 316, u, 756, c=cream)
        for y in [308, 385]:
            beam(554, y, 1366, y, slate, 19)
        for u in range(570, 1340, 96):
            beam(u, 314, u + 48, 380, slate)
            beam(u + 48, 380, u + 96, 314, slate)
            dot(u, 312, 6, gold)
        txt(960, 543, "Throne Hall", 59, ink, "mm", "SERIF")
        txt(960, 617, "T W O    S T O R E Y S", 23, rust)
    return im
