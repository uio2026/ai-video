"""One function per kind of shot. Each receives the stage S and the moment n, draws crisp overlays
through S, and returns the parts (point targets) for the particles."""

import math

import numpy as np

from engine import (AMBER, CYAN, GOLD_ZH, GREEN, GREY, H, IVORY, ROSE, VIOLET, W, F, P, clamp, disc_points, ease, ease_arr, globe, join,
                    latlon_on_globe, mix, mnist, photo_points, picture_box, polyline_points, protein, rect_points, ring_points,
                    split_counts, text_points, window)
from timeline import when, word

CX, CY = 960, 450  # the middle of the picture area above the captions


class Now:
    def __init__(self, t, a, b):
        self.t, self.a, self.b = t, a, b
        self.x, self.d = t - a, b - a

    def since(self, spot, shift=0.0):
        return self.t - when(spot, shift)

    def on(self, spot, rise=0.7, shift=0.0):
        return ease(self.since(spot, shift) / rise)

    def at(self, spot, shift=0.0):
        return when(spot, shift)

    def w(self, key, text, nth=0, shift=0.0):
        return word(key, text, nth, shift)

    def won(self, key, text, nth=0, rise=0.6, shift=0.0):
        return ease((self.t - word(key, text, nth, shift)) / rise)

    @property
    def fade_in(self):
        return ease((self.x - 0.6) / 0.9)


def label(S, x, y, en, zh=None, size=34, color=IVORY, alpha=1.0, anchor="m", face="sans", zface="zh"):
    S.text(x, y, en, size, face, color, alpha, anchor, shadow=2)
    if zh:
        S.text(x, y + size * 1.25, zh, int(size * 0.86), zface, GOLD_ZH, alpha, anchor, shadow=2)


def source(S, text, alpha=1.0):
    """A small source note in the corner."""
    S.text(1860, 60, text, 19, "sans", GREY, 0.85 * alpha, "r")


def photo(S, n, name, cx, cy, h, count, crop=None, mode="light", ghost=0.32, gamma=1.3, edge=0.35, tone=0.55, at=None, oval=0.0):
    start = at if at is not None else n.a
    S.ghost(name, cx, cy, h, ghost * ease((n.t - start - 1.4) / 1.6), crop)
    return P(photo_points(name, cx, cy, h, count, crop, mode, gamma, edge, tone, 0.02, oval), at=at)


def type_part(text, size, cx, cy, count, color=IVORY, face="serifb", at=None, anchor="m", spacing=0.0, gain=1.0):
    return P(text_points(text, face, size, cx, cy, count, color, anchor, spacing), at=at, gain=gain)


# ------------------------------------------------------------------ chapter cards


def heading(S, n, num, en, zh):
    parts = [type_part(en, 118, CX, 480, 22000, IVORY, "serif", gain=0.42)]
    a = n.fade_in * ease((n.b - n.t) / 0.5)
    if num:
        S.text(CX, 300, num, 40, "serif", AMBER, a, spacing=6)
        S.line([(CX - 60, 330), (CX + 60, 330)], AMBER, 1.5, a * 0.6)
    S.text(CX, 580, zh, 46, "zhserif", GOLD_ZH, ease((n.x - 1.2) / 1.0) * ease((n.b - n.t) / 0.5), spacing=6)
    return parts


# ------------------------------------------------------------------ cold open


def greet_globe(S, n):
    spin = n.t * 9.0
    parts = [F(lambda t: globe(CX, 440, 330, 38000, t * 9.0, color=CYAN))]
    hello = [("Hello", 0.0, 32), ("你好", 0.55, -18), ("Hola", 1.1, 66), ("Bonjour", 1.6, 140), ("नमस्ते", 2.1, -80), ("Olá", 2.6, 200),
             ("こんにちは", 3.0, 100), ("Привет", 3.4, -140), ("Habari", 3.8, 10), ("안녕하세요", 4.2, 170)]
    t0 = n.at("o_week|1")
    for i, (word_, delay, lon) in enumerate(hello):
        x, y, z = latlon_on_globe([40, 35, 40, 48, 22, -15, 36, 56, -2, 37][i], lon, CX, 440, 330, spin)
        a = window(n.t, t0 + delay - 1.2, n.b, 0.5, 0.6) * clamp(z * 3 + 0.4)
        face = "zh" if any(ord(c) > 0x2E7F for c in word_) else "sans"
        if any(0x900 <= ord(c) < 0x980 for c in word_):
            continue  # no Devanagari face in this film's fonts
        S.circle(x, y, 4, AMBER, alpha=a, fill=True)
        S.text(x + 10, y - 10, word_, 30, face, IVORY, a, "l", shadow=2)
    return parts


def four_uses(S, n):
    k = "o_does"
    xs = [330, 760, 1170, 1590]
    y = 420
    code = text_points("def reply(q):", "mono", 40, xs[0], y - 40, 3000, CYAN)
    code2 = text_points("    return think(q)", "mono", 40, xs[0] + 20, y + 20, 3600, CYAN)
    letter = join(polyline_points([(xs[1] - 140, y - 110), (xs[1] + 140, y - 110), (xs[1] + 140, y + 90), (xs[1] - 140, y + 90), (xs[1] - 140, y - 110)], 2600, IVORY),
                  polyline_points([(xs[1] - 140, y - 110), (xs[1], y), (xs[1] + 140, y - 110)], 1800, IVORY))
    ribs = [polyline_points([(xs[2] + s * (12 + 10 * j), y - 110 + 34 * j + 8 * (1 if s > 0 else 1)) for j in (0,)] +
                            [(xs[2] + s * (40 + 70 * math.sin(a)), y - 110 + 34 * i + 40 * math.sin(a) ** 2) for a in np.linspace(0.2, 2.2, 9)],
                            450, (0.8, 0.9, 1.0), seed=i * 7 + (s > 0)) for i in range(6) for s in (-1, 1)]
    spine = polyline_points([(xs[2], y - 140), (xs[2], y + 110)], 900, (0.8, 0.9, 1.0))
    scan = join(*ribs, spine)
    sun = disc_points(xs[3] + 70, y - 70, 38, 1500, AMBER)
    hills = polyline_points([(xs[3] - 150, y + 90), (xs[3] - 60, y - 20), (xs[3], y + 40), (xs[3] + 70, y - 40), (xs[3] + 150, y + 90)], 2200, GREEN)
    frame_ = polyline_points([(xs[3] - 160, y - 130), (xs[3] + 160, y - 130), (xs[3] + 160, y + 110), (xs[3] - 160, y + 110), (xs[3] - 160, y - 130)], 2200, IVORY)
    pic = join(sun, hills, frame_)
    ats = [n.w(k, "code", shift=-0.3), n.w(k, "drafts", shift=-0.3), n.w(k, "reads", shift=-0.2), n.w(k, "paints", shift=-0.2)]
    names = [("code", "代码"), ("letters", "信件"), ("medical scans", "医学影像"), ("pictures", "图画")]
    gone = ease((n.t - n.at("o_does|1", 0.3)) / 1.2)
    for x, at, (en, zh) in zip(xs, ats, names):
        label(S, x, y + 190, en, zh, 30, IVORY, ease((n.t - at - 0.6) / 0.6) * (1 - gone))
    if gone > 0:
        S.text(CX, 760, "2011", 64, "serif", AMBER, ease((n.t - n.at("o_does|1", 0.6)) / 0.8) * ease((n.b - n.t) / 0.5))
    parts = [P(join(code, code2), at=ats[0]), P(letter, at=ats[1]), P(scan, at=ats[2]), P(pic, at=ats[3])]
    if gone > 0:  # fifteen years ago: the pictures fall apart into noise
        r = np.random.default_rng(3)
        for p in parts:
            pts, cols = p.eval(n.t)
            jit = r.normal(0, 1, pts.shape).astype("f4") * 90 * gone
            p.pts, p.cols = pts + jit, cols * (1 - 0.7 * gone)
    return parts


def three_times(S, n):
    k = "o_ask"
    y = 440
    xs = [380, 960, 1540]
    parts = [P(polyline_points([(200, y), (960, y)], 5000, IVORY), at=n.at(k)),
             P(disc_points(xs[0], y, 26, 2500, AMBER), at=n.at(k)),
             P(disc_points(xs[1], y, 34, 3500, CYAN), at=n.at(k + "|1")),
             P(polyline_points([(960, y), (1720, y - 150)], 2200, ROSE, 2.5), at=n.at(k + "|2")),
             P(polyline_points([(960, y), (1720, y)], 2200, CYAN, 2.5), at=n.at(k + "|2", 0.2)),
             P(polyline_points([(960, y), (1720, y + 150)], 2200, AMBER, 2.5), at=n.at(k + "|2", 0.4))]
    label(S, xs[0], y + 90, "How did we get here?", "我们是怎么走到这一步的？", 32, IVORY, n.on(k, 0.8, 0.5))
    label(S, xs[1], y + 100, "What is happening now?", "眼下正在发生什么？", 32, IVORY, n.on(k + "|1", 0.8, 0.5))
    label(S, xs[2], y + 240, "What might it mean?", "它可能意味着什么？", 32, IVORY, n.on(k + "|2", 0.8, 0.8))
    return parts


def title(S, n):
    a = ease((n.x - 1.6) / 1.2)
    S.text(CX, 560, "智能时代", 64, "zhserif", GOLD_ZH, a, spacing=14)
    subs = [("seventy years of ideas", "t_name|1"), ("four years of boom", "t_name|2"), ("and the questions they leave us", "t_name|3")]
    for i, (s, spot) in enumerate(subs):
        S.text(CX, 680 + 44 * i, s, 30, "italic", IVORY, n.on(spot, 0.8) * 0.9)
    return [type_part("The Age of AI", 150, CX, 450, 26000, IVORY, "serif", gain=0.45)]


# ------------------------------------------------------------------ part one


def lovelace(S, n):
    parts = [photo(S, n, "lovelace", 600, 430, 720, 26000, crop=(0.08, 0.04, 0.92, 0.80), oval=0.25)]
    at = n.w("h_loom", "Analytical", shift=-0.4)
    parts.append(photo(S, n, "engine", 1320, 420, 520, 22000, at=at, gamma=1.6))
    label(S, 600, 860, "Ada Lovelace", "阿达·洛芙莱斯", 30, IVORY, n.fade_in)
    label(S, 1320, 740, "Babbage's Analytical Engine (trial piece)", "巴贝奇分析机（试制部件）", 26, IVORY, ease((n.t - at - 1.0) / 0.8))
    return parts


def loom(S, n):
    parts = [photo(S, n, "loom", 640, 440, 780, 26000, crop=(0.05, 0.05, 0.95, 0.95), gamma=1.5)]
    # the pattern a loom weaves: a stem with leaves, and a flower
    stem = [(1350 + 40 * math.sin(u * 3), 760 - 460 * u) for u in np.linspace(0, 1, 40)]
    pts = [polyline_points(stem, 2500, GREEN)]
    for j, u in enumerate((0.25, 0.45, 0.65)):
        bx, by = stem[int(u * 39)]
        s = 1 if j % 2 else -1
        leaf = [(bx + s * 110 * v, by - 60 * math.sin(math.pi * v) - 30 * v) for v in np.linspace(0, 1, 20)]
        leaf += [(bx + s * 110 * v, by + 20 * math.sin(math.pi * v) - 30 * v) for v in np.linspace(1, 0, 20)]
        pts.append(polyline_points(leaf, 1800, GREEN, seed=j))
    fx, fy = stem[-1]
    for k in range(7):
        a = k * 2 * math.pi / 7
        petal = [(fx + 70 * v * math.cos(a + 0.4 * math.sin(math.pi * v)), fy + 70 * v * math.sin(a + 0.4 * math.sin(math.pi * v))) for v in np.linspace(0, 1, 12)]
        petal += [(fx + 70 * v * math.cos(a - 0.4 * math.sin(math.pi * v)), fy + 70 * v * math.sin(a - 0.4 * math.sin(math.pi * v))) for v in np.linspace(1, 0, 12)]
        pts.append(polyline_points(petal, 1000, ROSE, seed=20 + k))
    pts.append(disc_points(fx, fy, 16, 800, AMBER))
    parts.append(P(join(*pts), at=n.at("h_loom|1", 0.2)))
    label(S, 640, 880, "A Jacquard loom reads its pattern from punched cards", "提花织机从穿孔卡片上读取图案", 26, IVORY, n.fade_in)
    return parts


def order(S, n):
    """Punched-card holes and Lovelace's sentence."""
    r = np.random.default_rng(4)
    holes = []
    for row in range(8):
        for col in range(36):
            if r.random() < 0.42:
                holes.append(disc_points(300 + col * 37, 170 + row * 34, 7, 60, AMBER, seed=row * 50 + col))
    a = ease((n.x - 0.5) / 1.0)
    S.text(CX, 560, "“It can do whatever we know how to order it to perform.”", 46, "italic", IVORY, a)
    S.text(CX, 620, "“它能做我们知道如何命令它去做的任何事情。”", 34, "zhserif", GOLD_ZH, a)
    S.text(CX, 690, "Ada Lovelace, Note G, 1843", 24, "sans", GREY, a)
    return [P(join(*holes))]


def turing(S, n):
    parts = [photo(S, n, "turing", 560, 440, 700, 30000, crop=(0.0, 0.0, 1.0, 0.92), oval=0.2)]
    a = ease((n.x - 1.0) / 1.0)
    S.text(1260, 360, "“Lady Lovelace's Objection”", 46, "italic", IVORY, a)
    S.text(1260, 420, "“洛芙莱斯夫人的异议”", 34, "zhserif", GOLD_ZH, a)
    q = n.on("h_turing|1", 0.8)
    S.text(1260, 560, "Can machines think?", 64, "serif", AMBER, q)
    S.text(1260, 630, "机器能思考吗？", 40, "zhserif", GOLD_ZH, q)
    S.text(1260, 700, "Computing Machinery and Intelligence, 1950", 24, "sans", GREY, q)
    label(S, 560, 860, "Alan Turing, aged 16", "十六岁的艾伦·图灵", 26, IVORY, n.fade_in)
    return parts


def net_layout(sizes, x0, x1, y0, y1):
    nodes = []
    for i, k in enumerate(sizes):
        x = mix(x0, x1, i / max(1, len(sizes) - 1))
        for j in range(k):
            y = (y0 + y1) / 2 + (j - (k - 1) / 2) * min(80, (y1 - y0) / max(1, k - 1))
            nodes.append((i, x, y))
    edges = [(a, b) for a in range(len(nodes)) for b in range(len(nodes)) if nodes[b][0] == nodes[a][0] + 1]
    return nodes, edges


def network(nodes, edges, n_node=220, n_edge=70, node_col=CYAN, edge_col=(0.35, 0.55, 0.75), r=10, seed=0):
    parts = [disc_points(x, y, r, n_node, node_col, seed=seed + i) for i, (_, x, y) in enumerate(nodes)]
    parts += [polyline_points([nodes[a][1:], nodes[b][1:]], n_edge, edge_col, 0.8, seed=seed + 1000 + j) for j, (a, b) in enumerate(edges)]
    return join(*parts)


def child(S, n):
    """A seed of a mind that grows connections."""
    r = np.random.default_rng(8)
    pts = r.normal(0, 1, (60, 2)) * (190, 150) + (CX, 420)
    edges = [(i, j) for i in range(60) for j in range(i + 1, 60) if np.hypot(*(pts[i] - pts[j])) < 105]
    rank = np.empty(len(edges), int)
    rank[r.permutation(len(edges))] = np.arange(len(edges))
    nodes = join(*[disc_points(x, y, 5, 60, CYAN, seed=i) for i, (x, y) in enumerate(pts)])
    on_pts = [polyline_points([pts[a], pts[b]], 40, (0.45, 0.70, 0.95), 0.6, seed=e) for e, (a, b) in enumerate(edges)]
    off_pts = [np.repeat(pts[a][None], 40, 0).astype("f4") + np.random.default_rng(e).normal(0, 3, (40, 2)).astype("f4") for e, (a, b) in enumerate(edges)]

    def grow(t):
        g = clamp((t - n.a - 0.8) / (n.d - 1.5))
        live = rank < len(edges) * (0.1 + 0.9 * g)
        segs = [on_pts[e] if live[e] else (off_pts[e], on_pts[e][1] * 0.15) for e in range(len(edges))]
        return join(nodes, *segs)

    a = n.fade_in
    label(S, CX, 760, "a child machine, taught", "一台被教导的“孩子机器”", 32, IVORY, a)
    return [F(grow)]


def two_ideas(S, n, start=None):
    """Rules on the left, learning on the right."""
    k = "h_two"
    at_rules = n.at(k + "|1", -0.3) if start is None else start
    at_learn = n.at(k + "|2", -0.3) if start is None else start
    # a rigid tree of rule boxes
    boxes = []
    lines = []
    lvl = [(560, 220, 1), (560, 400, 2), (560, 580, 4)]
    for li, (cx, y, k2) in enumerate(lvl):
        for j in range(k2):
            x = cx + (j - (k2 - 1) / 2) * (420 / k2 + 40)
            boxes.append(rect_points(x - 46, y - 26, x + 46, y + 26, 500, AMBER, seed=li * 9 + j, outline=True, jitter=0.7))
            if li:
                px = cx + (j // 2 - (lvl[li - 1][2] - 1) / 2) * (420 / lvl[li - 1][2] + 40)
                lines.append(polyline_points([(px, lvl[li - 1][1] + 26), (x, y - 26)], 300, AMBER, 0.6, seed=li * 31 + j))
    rules = join(*boxes, *lines)
    r = np.random.default_rng(2)
    cloud = r.normal(0, 1, (90, 2)) * (170, 150) + (1360, 400)
    edges = [(i, j) for i in range(90) for j in range(i + 1, 90) if np.hypot(*(cloud[i] - cloud[j])) < 80]
    learn = join(*[disc_points(x, y, 4, 40, CYAN, seed=i) for i, (x, y) in enumerate(cloud)],
                 *[polyline_points([cloud[a], cloud[b]], 26, (0.4, 0.65, 0.95), 0.6, seed=99 + e) for e, (a, b) in enumerate(edges)])
    label(S, 560, 720, "Rules", "规则", 40, AMBER, ease((n.t - at_rules - 0.6) / 0.7), face="serif", zface="zhserif")
    label(S, 1360, 720, "Learning", "学习", 40, CYAN, ease((n.t - at_learn - 0.6) / 0.7), face="serif", zface="zhserif")
    return [P(rules, at=at_rules), P(learn, at=at_learn)]


def dartmouth(S, n):
    k = "r_dart"
    lines = ["A PROPOSAL FOR THE", "DARTMOUTH SUMMER RESEARCH PROJECT", "ON ARTIFICIAL INTELLIGENCE"]
    parts = []
    for i, s in enumerate(lines):
        col = AMBER if i == 2 else IVORY
        parts.append(type_part(s, 46, CX, 230 + 70 * i, 5200 if i else 3200, col, "monob"))
    names = "J. McCarthy · M. L. Minsky · N. Rochester · C. E. Shannon"
    parts.append(type_part(names, 32, CX, 520, 5000, IVORY, "mono", at=n.at(k + "|1", 0.2)))
    S.text(CX, 590, "August 31, 1955", 28, "mono", GREY, n.on(k + "|1", 0.8, 1.0))
    big = n.on(k + "|3", 0.8, -0.2)
    S.text(CX, 720, "artificial intelligence", 58, "serif", AMBER, big)
    S.text(CX, 790, "人工智能", 44, "zhserif", GOLD_ZH, big)
    return parts


def symbols(S, n):
    k = "r_symbols"
    # a logic proof as a tree of statements
    rows = [("Human(Socrates)", 640, 240), ("∀x Human(x) → Mortal(x)", 1280, 240), ("Mortal(Socrates)", 960, 520)]
    parts = []
    for i, (s, x, y) in enumerate(rows):
        parts.append(type_part(s, 44, x, y, 4200, AMBER if i < 2 else IVORY, "mono", at=n.at(k, 0.4 * i)))
    parts.append(P(join(polyline_points([(640, 270), (940, 470)], 900, AMBER), polyline_points([(1280, 270), (980, 470)], 900, AMBER)), at=n.at(k + "|1")))
    S.text(CX, 380, "rule", 26, "sans", GREY, n.on(k + "|2", 0.7))
    label(S, CX, 700, "symbols + rules = reasoning?", "符号 + 规则 = 推理？", 34, IVORY, n.on(k + "|2", 0.7, 0.4))
    return parts


def promise(S, n):
    k = "r_promise"
    # three small demos: a proof, a checkerboard, an equation
    proof = join(type_part("p → q", 40, 330, 300, 1400, IVORY, "mono").eval(0), type_part("p", 40, 330, 360, 400, IVORY, "mono").eval(0),
                 polyline_points([(270, 385), (390, 385)], 300, IVORY), type_part("∴ q", 40, 330, 440, 900, AMBER, "mono").eval(0))
    board = []
    for i in range(8):
        for j in range(8):
            if (i + j) % 2:
                board.append(rect_points(760 + j * 30, 250 + i * 30, 790 + j * 30, 280 + i * 30, 60, (0.5, 0.45, 0.4), seed=i * 8 + j))
    for i, j, c in [(0, 1, ROSE), (1, 2, ROSE), (2, 1, ROSE), (5, 0, IVORY), (6, 3, IVORY), (5, 4, IVORY), (7, 2, IVORY)]:
        board.append(ring_points(775 + j * 30, 265 + i * 30, 10, 120, c, 0.8, seed=i * 13 + j))
    algebra = join(type_part("x² + 3x = 10", 44, 1500, 340, 2600, IVORY, "mono").eval(0), type_part("x = 2", 44, 1500, 410, 1000, AMBER, "mono").eval(0))
    a = 1 - n.on(k + "|1", 0.8, -0.3)
    parts = [P(proof, at=n.w(k, "proved", shift=-0.3)), P(join(*board), at=n.w(k, "played", shift=-0.3)), P(algebra, at=n.w(k, "solved", shift=-0.3))]
    for x, en, zh, w_ in ((330, "logic", "逻辑", "proved"), (880, "checkers", "跳棋", "played"), (1500, "algebra", "代数", "solved")):
        label(S, x, 560, en, zh, 28, IVORY, n.won(k, w_, rise=0.6, shift=0.4) * a)
    if a < 1:
        parts = [photo(S, n, "simon", 520, 450, 640, 26000, at=n.at(k + "|1", -0.3), oval=0.25)]
        q = n.on(k + "|1", 0.8, 0.5)
        S.text(1230, 360, "“Machines will be capable,", 44, "italic", IVORY, q)
        S.text(1230, 420, "within twenty years,", 44, "italic", IVORY, q)
        S.text(1230, 480, "of doing any work a man can do.”", 44, "italic", IVORY, q)
        S.text(1230, 560, "“二十年内，机器将能做人能做的任何工作。”", 32, "zhserif", GOLD_ZH, q)
        S.text(1230, 630, "Herbert Simon, 1965", 24, "sans", GREY, q)
    return parts


def winter(S, n, label_en="the first AI winter", label_zh="第一次 AI 寒冬", heavy=1.0):
    """Points fall like snow and gather on the ground."""
    r = np.random.default_rng(12)
    m = 36000
    bx = r.random(m) * W
    sp = 30 + 50 * r.random(m)
    ph = r.random(m) * H
    sway = r.random(m) * 6.28
    settle = r.random(m)

    def snow(t):
        x = t - n.a
        y = (ph + sp * x) % (H + 40) - 20
        pile = 900 - 50 * settle * clamp(x / 8) - 8 * np.sin(bx / 90)
        landed = (settle < 0.35 * clamp(x / 8)) & True
        y = np.where(landed, pile, y)
        xx = bx + 14 * np.sin(x * 0.6 + sway)
        b = np.where(landed, 0.55, 0.35 + 0.4 * settle)
        return np.stack([xx, y], 1), (np.array((0.78, 0.88, 1.0), "f4") * b[:, None] * heavy)

    label(S, CX, 300, label_en, label_zh, 44, (0.8, 0.9, 1.0), ease((n.x - 1.5) / 1.0) * ease((n.b - n.t) / 0.5), face="serif", zface="zhserif")
    return [F(snow)]


def winter1(S, n):
    a = ease((n.t - n.at("r_winter|2")) / 0.8)
    S.text(CX, 420, "1970s · funding cut in Britain and the United States", 28, "sans", IVORY, a * 0.9)
    S.text(CX, 462, "20世纪70年代 · 英美削减经费", 26, "zh", GOLD_ZH, a * 0.9)
    return winter(S, n)


def experts(S, n):
    k = "r_expert"
    rules = ["IF  the order has a CPU", "AND no memory is listed", "THEN add memory boards", "",
             "IF  the cabinet is full", "THEN add an expansion box"]
    parts = []
    for i, s in enumerate(rules):
        if s:
            parts.append(type_part(s, 34, 380, 240 + 52 * i, 2600, AMBER if s.startswith("THEN") else IVORY, "mono", at=n.at(k, 0.25 * i), anchor="l"))
    # a wall of rules: many tiny boxes filling up
    cells = []
    for i in range(14):
        for j in range(18):
            x, y = 1180 + j * 34, 200 + i * 34
            cells.append(rect_points(x, y, x + 26, y + 26, 34, AMBER, seed=i * 40 + j, outline=True, jitter=0.4))
    parts.append(P(join(*cells), at=n.at(k + "|1")))
    a = n.on(k + "|2", 0.8)
    label(S, 1480, 720, "XCON / R1, Digital Equipment Corporation", "XCON（R1），数字设备公司", 28, IVORY, a)
    S.text(CX, 820, "rules in the style of XCON, not quoted from it", 20, "sans", GREY, n.fade_in * 0.8)
    return parts


def broken(S, n):
    k = "r_break"
    parts = experts(S, Now(n.t, n.a - 20, n.b))  # reuse the wall, then shake it apart
    S.over = []
    g = ease((n.x - 0.8) / 2.5)
    r = np.random.default_rng(2)
    for p in parts:
        pts, cols = p.eval(n.t)
        drop = r.random(len(pts)) < g * 0.7
        fall = (np.maximum(0, n.x - 1.0) ** 2) * 60 * r.random(len(pts))
        p.pts = pts + np.stack([r.normal(0, 4, len(pts)), np.where(drop, fall, 0)], 1).astype("f4")
        p.cols = cols * np.where(drop, 0.5, 1.0)[:, None]
        p.at = None
    if n.t > n.at(k + "|1", -0.3):
        at = n.at(k + "|1", -0.3)
        parts = parts[:3] + [photo(S, n, "lisp", 1400, 430, 680, 24000, at=at, gamma=1.4)]
        label(S, 1400, 830, "A Lisp machine, MIT Museum", "Lisp 机，麻省理工学院博物馆", 26, IVORY, ease((n.t - at - 1) / 0.8))
        S.text(560, 600, "1987", 120, "serif", (0.8, 0.9, 1.0), ease((n.t - at - 0.4) / 0.8))
        S.text(560, 680, "the market for AI machines collapses", 28, "sans", IVORY, ease((n.t - at - 0.8) / 0.8))
        S.text(560, 722, "AI 专用计算机市场崩溃", 26, "zh", GOLD_ZH, ease((n.t - at - 0.8) / 0.8))
    return parts


def winter2(S, n):
    return winter(S, n, "the second AI winter", "第二次 AI 寒冬", 0.9)


def perceptron(S, n):
    k = "l_percept"
    parts = [photo(S, n, "perceptron", 560, 430, 600, 26000, mode="dark", ghost=0.0, gamma=1.0, edge=0.2)]
    label(S, 560, 790, "Mark I Perceptron, 1958–60", "Mark I 感知机，1958—1960年", 26, IVORY, n.fade_in)
    # one artificial neuron whose connection strengths change
    at = n.at(k + "|1", -0.3)
    out = (1520, 430)
    ins = [(1180, 250 + 90 * i) for i in range(5)]

    def neuron(t):
        x = t - at
        pts = [disc_points(*out, 30, 1600, AMBER)]
        for i, p in enumerate(ins):
            wgt = 0.5 + 0.5 * math.sin(x * 1.4 + i * 1.7)
            pts.append(disc_points(*p, 12, 400, CYAN, seed=i))
            seg = polyline_points([p, out], 700, (0.4 + 0.6 * wgt, 0.6 + 0.3 * wgt, 1.0), 0.5 + 2.5 * wgt, seed=i + 9)
            pts.append((seg[0], seg[1] * (0.3 + 0.9 * wgt)))
        return join(*pts)

    label(S, 1400, 720, "weights change as it learns", "学习时，连接的权重不断变化", 28, IVORY, ease((n.t - at - 0.8) / 0.7))
    return parts + [F(neuron, at=at)]


def backprop(S, n):
    k = "l_backprop"
    nodes, edges = net_layout([4, 6, 6, 3], 520, 1400, 220, 640)
    base = network(nodes, edges, 200, 60)
    back = n.at(k + "|1", -0.2)
    nudge = n.at(k + "|2", -0.2)

    def live(t):
        pts, cols = base
        cols = cols.copy()
        xs = pts[:, 0]
        if t < back:  # a signal sweeps forward
            front = 520 + ((t - n.a) * 420) % 1100 - 100
            cols *= (1 + 2.5 * np.exp(-((xs - front) / 50) ** 2))[:, None]
        else:  # the error sweeps backward, in amber
            front = 1500 - ((t - back) * 420) % 1100
            glow = np.exp(-((xs - front) / 50) ** 2)[:, None]
            cols = cols * (1 - glow * 0.6) + glow * np.array(AMBER, "f4") * 2.2
        if t > nudge:
            r = np.random.default_rng(int(t * 3))
            cols = cols * (0.8 + 0.4 * r.random((len(cols), 1))).astype("f4")
        return pts, cols

    label(S, CX, 760, "1986 · backpropagation", "1986年 · 反向传播", 32, IVORY, n.fade_in)
    S.text(520, 680, "input", 22, "sans", GREY, n.fade_in)
    S.text(1400, 680, "output", 22, "sans", GREY, n.fade_in)
    S.text(CX, 170, "error  ← ← ←", 26, "mono", AMBER, n.on(k + "|1", 0.6))
    return [F(live)]


def cheque(S, n):
    """Handwritten digits on a cheque, read by a network."""
    x0, y0, x1, y1 = 360, 230, 1560, 620
    frame = rect_points(x0, y0, x1, y1, 4000, IVORY, outline=True, jitter=0.8)
    lines_ = join(polyline_points([(x0 + 60, 520), (x0 + 700, 520)], 1500, GREY), polyline_points([(1180, 340), (1500, 340)], 900, GREY))
    digits = []
    ids = [3, 2, 1, 18, 4]  # MNIST test images showing 0 2 1 3 4 (as the data has them)
    for j, i in enumerate([7, 2, 1, 0, 4]):
        img = mnist(i)
        from engine import sample_mask
        pts = sample_mask(img ** 1.5, 1300, seed=j) * 4.2 + (1190 + j * 62 - 14, 228)
        digits.append((pts.astype("f4"), np.tile(np.array(CYAN, "f4"), (1300, 1))))
    parts = [P(join(frame, lines_)), P(join(*digits), at=n.a + 0.8)]
    a = n.fade_in
    S.text(x0 + 60, y0 + 70, "PAY TO THE ORDER OF", 24, "mono", GREY, a, "l")
    S.text(1180, 300, "$", 40, "mono", IVORY, a, "l")
    S.text(CX, 720, "handwritten digits from the MNIST data set", 24, "sans", GREY, a)
    label(S, CX, 790, "late 1990s · networks read cheques", "20世纪90年代末 · 神经网络读支票", 30, IVORY, ease((n.x - 1.5) / 0.8))
    return parts


def missing(S, n):
    k = "l_missing"
    r = np.random.default_rng(6)
    tiles = []
    for i in range(10):
        for j in range(12):
            tiles.append(rect_points(330 + j * 36, 220 + i * 36, 358 + j * 36, 248 + i * 36, 50, tuple(r.uniform(0.3, 1.0, 3)), seed=i * 20 + j))
    chip = [rect_points(1220, 220, 1580, 580, 2400, CYAN, outline=True)]
    for i in range(8):
        for j in range(8):
            chip.append(rect_points(1250 + j * 40, 250 + i * 40, 1280 + j * 40, 280 + i * 40, 50, CYAN, seed=500 + i * 8 + j))
    for i in range(9):
        chip.append(polyline_points([(1200, 240 + i * 40), (1220, 240 + i * 40)], 40, CYAN, seed=700 + i))
        chip.append(polyline_points([(1580, 240 + i * 40), (1600, 240 + i * 40)], 40, CYAN, seed=800 + i))
    label(S, 545, 700, "data", "数据", 40, IVORY, n.on(k, 0.7, 0.6), face="serif", zface="zhserif")
    label(S, 1400, 700, "computing power", "算力", 40, IVORY, n.on(k + "|1", 0.7, 0.6), face="serif", zface="zhserif")
    return [P(join(*tiles), at=n.at(k)), P(join(*chip), at=n.at(k + "|1", -0.2))]


def imagenet(S, n):
    k = "l_imagenet"
    r = np.random.default_rng(9)
    m = 40000
    # a vast mosaic of tiny labelled pictures, shown as coloured tiles
    gx, gy = r.integers(0, 120, m), r.integers(0, 52, m)
    hue = r.random(120 * 52)
    pal = np.stack([0.5 + 0.5 * np.cos(6.28 * (hue + s)) for s in (0, 0.33, 0.66)], 1) * 0.8 + 0.2
    pts = np.stack([240 + gx * 12 + r.random(m) * 10, 160 + gy * 12 + r.random(m) * 10], 1)
    cols = pal[gy * 120 + gx] * 0.8
    mosaic = (pts.astype("f4"), cols.astype("f4"))
    a = n.fade_in * (1 - n.on(k + "|1", 0.6))
    S.text(CX, 820, "14,000,000+ labelled images", 40, "serif", IVORY, a)
    S.text(CX, 868, "一千四百多万张标注图像", 30, "zh", GOLD_ZH, a)
    if n.t < n.at(k + "|1", -0.3):
        return [P(mosaic)]
    # the 2012 result: top-5 error, lower is better
    at = n.at(k + "|2", -0.4)
    bars = []
    for i, (name, err, col) in enumerate((("AlexNet", 15.3, CYAN), ("runner-up", 26.2, GREY))):
        x = 1120 + i * 300
        hgt = err * 15
        bars.append(rect_points(x - 80, 720 - hgt, x + 80, 720, 8000, col, seed=i))
        S.text(x, 760, name, 30, "sans", IVORY, ease((n.t - at - 0.8) / 0.6))
        S.text(x, 704 - hgt, f"{err}%", 36, "sansb", col, ease((n.t - at - 1.0) / 0.6))
    gpus = join(rect_points(330, 260, 750, 380, 4000, IVORY, outline=True), rect_points(330, 430, 750, 550, 4000, IVORY, outline=True),
                *[ring_points(440, 320 + 170 * i, 40, 800, IVORY, seed=i) for i in range(2)],
                *[rect_points(540, 300 + 170 * i, 720, 340 + 170 * i, 600, (0.5, 0.55, 0.6), seed=5 + i) for i in range(2)])
    S.text(540, 620, "2012 · trained on two graphics cards", 28, "sans", IVORY, n.on(k + "|1", 0.7, 0.5))
    S.text(540, 660, "2012年 · 在两块显卡上训练", 24, "zh", GOLD_ZH, n.on(k + "|1", 0.7, 0.5))
    S.text(1270, 820, "ImageNet challenge 2012, top-5 error (lower is better)", 24, "sans", GREY, ease((n.t - at - 1.2) / 0.6))
    S.text(1270, 856, "2012年 ImageNet 挑战赛前五错误率（越低越好）", 22, "zh", GOLD_ZH, ease((n.t - at - 1.2) / 0.6))
    return [P(gpus, at=n.at(k + "|1", -0.3)), P(join(*bars), at=at)]


def deep(S, n):
    k = "l_deep"
    wave = [(260 + i * 2.2, 380 + 60 * math.sin(i * 0.21) * math.sin(i * 0.031) ** 2) for i in range(160)]
    speech = polyline_points(wave, 3000, CYAN, 0.8)
    trans = join(type_part("hello", 50, 960, 360, 1800, IVORY, "sans").eval(0), type_part("你好", 50, 960, 440, 2200, AMBER, "zhb").eval(0))
    eye = join(polyline_points([(1460 + 140 * math.cos(a), 380 + 70 * math.sin(a) * (1 if a < math.pi else 1)) for a in np.linspace(0, 6.3, 60)], 2200, IVORY),
               disc_points(1460, 380, 38, 1500, CYAN))
    a = 1 - n.on(k + "|1", 0.6, -0.3)
    for x, en, zh in ((440, "speech", "语音"), (960, "translation", "翻译"), (1460, "vision", "视觉")):
        label(S, x, 560, en, zh, 28, IVORY, n.fade_in * a)
    if a > 0:
        return [P(speech, at=n.w(k, "speech", shift=-0.8)), P(trans, at=n.w(k, "translation", shift=-0.8)), P(eye, at=n.w(k, "vision", shift=-1.0))]
    # a Go board
    at = n.at(k + "|1", -0.3)
    g, x0, y0 = 30, 690, 170
    grid = []
    for i in range(19):
        grid.append(polyline_points([(x0, y0 + i * g), (x0 + 18 * g, y0 + i * g)], 220, (0.75, 0.62, 0.40), 0.5, seed=i))
        grid.append(polyline_points([(x0 + i * g, y0), (x0 + i * g, y0 + 18 * g)], 220, (0.75, 0.62, 0.40), 0.5, seed=40 + i))
    r = np.random.default_rng(37)
    stones = []
    for s in range(60):
        i, j = r.integers(1, 18, 2)
        col = IVORY if s % 2 else (0.25, 0.32, 0.45)
        stones.append(disc_points(x0 + i * g, y0 + j * g, 12, 160, col, seed=s))
    S.text(CX, 760, "2016 · AlphaGo 4 – 1 Lee Sedol", 34, "sans", IVORY, ease((n.t - at - 0.8) / 0.7))
    S.text(CX, 806, "2016年 · AlphaGo 以 4 比 1 战胜李世石", 28, "zh", GOLD_ZH, ease((n.t - at - 0.8) / 0.7))
    S.text(CX, 850, "stones arranged for illustration", 20, "sans", GREY, ease((n.t - at - 0.8) / 0.7) * 0.8)
    return [P(join(*grid), at=at), P(join(*stones), at=at + 0.6)]


SENT = ["The", "animal", "didn't", "cross", "the", "street", "because", "it", "was", "too", "tired"]


def attention(S, n):
    k = "l_attention"
    y = 560
    widths = [len(s) * 22 + 34 for s in SENT]
    total = sum(widths)
    xs, x = [], CX - total / 2
    for wdt in widths:
        xs.append(x + wdt / 2)
        x += wdt
    words = [type_part(s, 40, xs[i], y, 900, IVORY, "mono") for i, s in enumerate(SENT)]
    allp = n.at(k + "|1", -0.2)
    par = n.at(k + "|2", -0.2)

    src = 7  # "it"
    curves = []
    for i in range(len(SENT)):
        for j in range(len(SENT)):
            if i != j:
                a, b = xs[i], xs[j]
                hgt = 40 + abs(b - a) * 0.35
                curve = [(mix(a, b, u), y - 50 - hgt * math.sin(math.pi * u)) for u in np.linspace(0, 1, 24)]
                m = 90 if i == src else 24
                p, c = polyline_points(curve, m, AMBER if i == src else CYAN, 0.7, seed=i * 20 + j)
                wgt = ({1: 3.2, 5: 1.4}.get(j, 0.6) if i == src else 0.55)
                curves.append((i, p, c * wgt))

    def arcs(t):
        show_all = ease((t - allp) / 1.0)
        out = [(p, c * (1.0 if i == src else show_all)) for i, p, c in curves]
        return join(*out)

    S.text(CX, 160, "Attention Is All You Need", 50, "serif", IVORY, n.fade_in)
    S.text(CX, 214, "Vaswani et al., Google, 2017", 26, "sans", GREY, n.fade_in)
    label(S, CX, 700, "“it” looks at every word, and mostly at “animal”", "“it”关注每一个词，最多的是“animal”", 28, IVORY, n.on(k + "|1", 0.7, -1.5) * (1 - n.on(k + "|2", 0.6)))
    parts = words + [F(arcs, at=n.a + 0.8)]
    if n.t > par:
        r = np.random.default_rng(1)
        m = 14000
        lanes = r.integers(0, 14, m)
        off = r.random(m) * 1920

        def stream(t):
            x = (off + (t - par) * 260 * (0.8 + 0.05 * lanes)) % 2000 - 40
            return np.stack([x, 760 + lanes * 9], 1), np.tile(np.array(CYAN, "f4") * 0.5, (m, 1))

        parts.append(F(stream, at=par))
    return parts


def scaling(S, n):
    k = "l_scale"
    x0, y0, x1, y1 = 520, 200, 1400, 680
    axes = join(polyline_points([(x0, y0), (x0, y1), (x1, y1)], 3000, GREY, 0.6))
    a = n.fade_in
    S.text((x0 + x1) / 2, y1 + 60, "compute, data and model size  →  (log scale)", 26, "sans", IVORY, a)
    S.text(x0 - 30, y0 - 20, "error ↓", 26, "sans", IVORY, a, "l")
    S.text((x0 + x1) / 2, y1 + 100, "算力、数据与模型规模（对数刻度）", 24, "zh", GOLD_ZH, a)

    def curve(t):
        g = clamp((t - n.at(k + "|1", -0.3)) / 6)
        u = np.linspace(0, 1, 30)
        pts = [disc_points(mix(x0 + 40, x1 - 40, v), mix(y0 + 50, y1 - 60, 1 - v) + 10 * math.sin(v * 37), 7, 150, CYAN if v <= g else (0.1, 0.15, 0.2), seed=int(v * 99))
               for v in u]
        line_ = polyline_points([(x0 + 40, y0 + 40), (x1 - 40, y1 - 70)], 2000, AMBER, 0.6)
        return join(*pts, (line_[0], line_[1] * g))

    S.text(1280, 300, "power law", 28, "italic", AMBER, n.on(k + "|1", 0.7, 2))
    S.text(CX, 820, "pattern after Kaplan et al., 2020, schematic", 20, "sans", GREY, a * 0.8)
    return [P(axes), F(curve)]


# ------------------------------------------------------------------ part two


def gpt3(S, n):
    k = "b_gpt3"
    r = np.random.default_rng(3)
    m = 30000
    block = np.stack([r.integers(0, 150, m) * 6 + 220, r.integers(0, 80, m) * 6 + 210], 1) + r.random((m, 2)) * 3
    cols = np.array(CYAN, "f4") * (0.3 + 0.7 * r.random((m, 1))).astype("f4")
    a = n.fade_in * (1 - n.on(k + "|1", 0.5, -0.3))
    S.text(CX, 760, "175,000,000,000 parameters", 46, "serif", IVORY, a)
    S.text(CX, 816, "1750 亿个参数 · GPT-3, 2020", 30, "zh", GOLD_ZH, a)
    if n.t < n.at(k + "|1", -0.3):
        return [P((block.astype("f4"), cols))]
    at = n.at(k + "|1", -0.3)
    rows = [("Translate English to French:", IVORY), ("sea otter => loutre de mer", IVORY), ("peppermint => menthe poivrée", IVORY),
            ("plush girafe => girafe peluche", IVORY), ("cheese =>", AMBER)]
    parts = [type_part(s, 40, 520, 260 + 70 * i, 3000, c, "mono", at=at + 0.3 * i, anchor="l") for i, (s, c) in enumerate(rows)]
    ans = ease((n.t - at - 2.5) / 0.6)
    S.text(820, 540, "fromage", 40, "monob", CYAN, ans, "l")
    S.text(CX, 680, "the few-shot example from the GPT-3 paper", 24, "sans", GREY, ease((n.t - at - 0.8) / 0.6))
    dim = n.on(k + "|2", 0.8)
    for p in parts:
        p.gain = 1 - 0.6 * dim
    return parts


def chatgpt(S, n):
    k = "b_chat"
    win = rect_points(560, 160, 1360, 640, 5000, IVORY, outline=True)
    bubble1 = rect_points(900, 220, 1320, 300, 2400, CYAN, outline=True)
    bubble2 = rect_points(600, 340, 1200, 520, 3600, IVORY, outline=True)
    S.text(CX, 720, "30 November 2022", 44, "serif", IVORY, n.fade_in * (1 - n.on(k + "|1", 0.5)))
    S.text(CX, 772, "2022年11月30日 · ChatGPT", 30, "zh", GOLD_ZH, n.fade_in * (1 - n.on(k + "|1", 0.5)))
    typed = "Sure! Here is a short poem about the sea..."
    m = int(clamp((n.x - 1.5) / 3) * len(typed))
    S.text(630, 400, typed[:m], 28, "sans", IVORY, n.fade_in * (1 - n.on(k + "|1", 0.5)), "l")
    S.text(930, 270, "Write me a poem", 28, "sans", IVORY, n.fade_in * (1 - n.on(k + "|1", 0.5)), "l")
    if n.t < n.at(k + "|1", -0.3):
        return [P(join(win, bubble1, bubble2))]
    at = n.at(k + "|1", -0.3)
    x0, y0, x1, y1 = 520, 200, 1400, 640
    axes = polyline_points([(x0, y0), (x0, y1), (x1, y1)], 2500, GREY, 0.6)

    def grow(t):
        g = clamp((t - at - 0.5) / 4.0)
        u = np.linspace(0, g, 2500)
        curve = [(mix(x0, x1, v), y1 - (y1 - y0) * (v ** 1.6)) for v in np.linspace(0, 1, 60)]
        p, c = polyline_points(curve, 4000, CYAN, 1.0)
        reveal = (p[:, 0] - x0) / (x1 - x0) <= g
        c = c * reveal[:, None]
        p = np.where(reveal[:, None], p, np.array([[x0, y1]], "f4"))
        return p, c

    g = clamp((n.t - at - 0.5) / 4.0)
    S.text(1380, 190, f"{int(100 * g ** 1.6):,} million users", 40, "sansb", CYAN, ease((n.t - at - 0.6) / 0.5), "r")
    S.text(x0, y1 + 40, "Dec 2022", 22, "sans", GREY, ease((n.t - at) / 0.5))
    S.text(x1, y1 + 40, "Jan 2023", 22, "sans", GREY, ease((n.t - at) / 0.5), "r")
    S.text(CX, 760, "about two months to an estimated 100 million users (UBS estimate)", 26, "sans", IVORY, ease((n.t - at - 1) / 0.6))
    S.text(CX, 800, "约两个月，估计用户达一亿（瑞银估算）", 26, "zh", GOLD_ZH, ease((n.t - at - 1) / 0.6))
    S.text(CX, 850, "curve drawn for illustration", 20, "sans", GREY, ease((n.t - at - 1) / 0.6) * 0.8)
    return [P(axes, at=at), F(grow, at=at)]


def weekly(S, n):
    k = "b_weekly"
    if n.t < n.at(k + "|1", -0.3):
        r = np.random.default_rng(0)
        m = 40000
        # 800 million, one point for every 20,000 people
        gx, gy = r.integers(0, 200, m), r.integers(0, 200, m)
        pts = np.stack([CX - 400 + gx * 4 + r.random(m) * 2, 60 + gy * 3.2 + r.random(m) * 2], 1)
        a = n.fade_in
        S.text(CX, 760, "800 million weekly users · October 2025", 40, "serif", IVORY, a)
        S.text(CX, 810, "每周八亿用户 · 2025年10月", 30, "zh", GOLD_ZH, a)
        S.text(CX, 855, "one point = 20,000 people · reported by OpenAI", 20, "sans", GREY, a * 0.8)
        return [P((pts.astype("f4"), np.tile(np.array(CYAN, "f4") * 0.8, (m, 1))))]
    names = [("Gemini", "Google", "b_weekly|2"), ("Claude", "Anthropic", "b_weekly|2"), ("Llama", "Meta", "b_weekly|2"),
             ("DeepSeek", "DeepSeek", "b_weekly|3"), ("Qwen 通义千问", "Alibaba", "b_weekly|3"), ("ChatGPT", "OpenAI", "b_weekly|1")]
    parts = []
    for i, (nm, org, spot) in enumerate(names):
        a = i * 2 * math.pi / 6 - math.pi / 2
        x, y = CX + 420 * math.cos(a), 430 + 260 * math.sin(a)
        at = n.at(spot, -0.3 + 0.35 * (i % 3))
        parts.append(P(disc_points(x, y, 40, 2400, [CYAN, VIOLET, AMBER, GREEN, ROSE, IVORY][i], seed=i, falloff=0.6), at=at))
        label(S, x, y + 80, nm, org, 30, IVORY, ease((n.t - at - 0.6) / 0.6), zface="sans")
    S.text(CX, 440, "2023 – 2026", 34, "serif", GREY, n.fade_in)
    return parts


def compute_chart(S, n):
    k = "s_compute"
    x0, y0, x1, y1 = 460, 170, 1460, 680
    axes = polyline_points([(x0, y0), (x0, y1), (x1, y1)], 3000, GREY, 0.6)

    def X(year):
        return x0 + (year - 2010) / 16 * (x1 - x0)

    def Y(flop):
        return y1 - (math.log10(flop) - 16) / 11 * (y1 - y0)

    # training compute, FLOP, as estimated by Epoch AI (rounded)
    models = [("AlexNet", 2012.4, 4.7e17), ("GPT-3", 2020.4, 3.1e23), ("PaLM", 2022.3, 2.5e24), ("GPT-4", 2023.2, 2.1e25),
              ("Llama 3.1 405B", 2024.6, 3.8e25), ("Grok 3", 2025.1, 4.6e26)]
    dots = []
    for i, (nm, yr, fl) in enumerate(models):
        at = n.at(k, 0.4 + 0.45 * i)
        dots.append(P(disc_points(X(yr), Y(fl), 11, 900, AMBER, seed=i), at=at))
        S.text(X(yr) + 18, Y(fl) + 8, nm, 24, "sans", IVORY, ease((n.t - at - 0.5) / 0.5), "l")
    trend = polyline_points([(X(2010), Y(4.7e17 / 4.5 ** 2.4)), (X(2026), Y(4.7e17 * 4.5 ** 13.6))], 3000, CYAN, 0.8)
    a = n.fade_in
    for e in (18, 20, 22, 24, 26):
        S.text(x0 - 14, Y(10 ** e) + 8, f"10^{e}", 20, "mono", GREY, a, "r")
    for yr in (2010, 2014, 2018, 2022, 2026):
        S.text(X(yr), y1 + 34, str(yr), 22, "sans", GREY, a)
    S.text(x0, y0 - 30, "training computation (FLOP, log scale)", 24, "sans", IVORY, a, "l")
    S.text(x0, y0 - 64, "训练计算量（浮点运算次数，对数刻度）", 22, "zh", GOLD_ZH, a, "l")
    t = n.on(k + "|1", 0.8)
    S.text(1180, 560, "×4–5 a year", 40, "sansb", CYAN, t)
    S.text(1180, 606, "每年 4–5 倍", 28, "zh", GOLD_ZH, t)
    S.text(CX, 790, "≈ ×10,000 in six years", 42, "serif", AMBER, n.on(k + "|2", 0.8))
    S.text(CX, 850, "estimates from Epoch AI, rounded", 20, "sans", GREY, a * 0.8)
    return [P(axes), P(trend, at=n.at(k + "|1", -0.2))] + dots


def cost(S, n):
    k = "s_cost"
    x0, y0, x1, y1 = 520, 200, 1400, 640
    axes = polyline_points([(x0, y0), (x0, y1), (x1, y1)], 2500, GREY, 0.6)
    at = n.at(k + "|1", -0.4)

    def fall(t):
        g = clamp((t - at) / 3.5)
        curve = [(mix(x0, x1, v), y1 - (y1 - y0) * (1 - math.log(1 + 279 * v) / math.log(280))) for v in np.linspace(0, 1, 80)]
        p, c = polyline_points(curve, 5000, AMBER, 1.0)
        reveal = (p[:, 0] - x0) / (x1 - x0) <= g
        return np.where(reveal[:, None], p, np.array([[x0, y0]], "f4")), c * reveal[:, None]

    a = ease((n.t - at) / 0.6)
    S.text(x0 + 10, y0 - 20, "$20", 34, "sansb", AMBER, a, "l")
    S.text(x1, y1 - 30, "$0.07", 34, "sansb", AMBER, ease((n.t - at - 3.3) / 0.5), "r")
    S.text(x0 + 10, y0 + 20, "per million tokens", 22, "sans", GREY, a, "l")
    S.text(x0, y1 + 40, "Nov 2022", 22, "sans", GREY, a)
    S.text(x1, y1 + 40, "Oct 2024", 22, "sans", GREY, a, "r")
    S.text(CX, 760, "÷ 280 for the same quality (GPT-3.5 level)", 36, "serif", IVORY, ease((n.t - at - 3.5) / 0.7))
    S.text(CX, 810, "同等质量（GPT-3.5 水平），价格降至约 1/280", 28, "zh", GOLD_ZH, ease((n.t - at - 3.5) / 0.7))
    S.text(CX, 855, "Stanford AI Index 2025; curve shape schematic", 20, "sans", GREY, a * 0.8)
    big = 1 - n.on(k + "|1", 0.5, -0.4)
    S.text(CX, 470, "cheaper", 90, "serif", IVORY, n.fade_in * big)
    return [P(axes, at=at), F(fall, at=at)]


def deepseek(S, n):
    k = "s_deepseek"
    r = np.random.default_rng(5)
    m = 16000
    gx, gy = r.integers(0, 80, m), r.integers(0, 50, m)

    def weights(t):
        g = clamp((t - n.a - 1.5) / 3)
        pts = np.stack([560 + gx * 10, 180 + gy * 9], 1).astype("f4")
        # the box of weights opens: a lid swings away
        lid = gy < 6
        pts[lid, 1] -= g * 120 * (gx[lid] / 80)
        return pts, np.tile(np.array(CYAN, "f4") * 0.75, (m, 1))

    a = n.fade_in * (1 - n.on(k + "|2", 0.5, -0.3))
    S.text(CX, 720, "DeepSeek-R1 · January 2025 · open weights", 36, "sans", IVORY, a)
    S.text(CX, 770, "2025年1月 · 开放权重的推理模型", 28, "zh", GOLD_ZH, a)
    if n.t < n.at(k + "|2", -0.3):
        return [F(weights)]
    at = n.at(k + "|2", -0.3)
    bar = rect_points(760, 260, 1160, 600, 12000, IVORY, seed=1)

    def drop(t):
        g = ease((t - at - 0.6) / 1.4)
        p, c = bar
        cut = p[:, 1] < 260 + 340 * 0.17 * g
        return p, c * np.where(cut, 0.12, 0.8)[:, None]

    S.text(CX, 220, "Nvidia market value, 27 January 2025", 30, "sans", IVORY, ease((n.t - at) / 0.6))
    S.text(CX, 700, "− about $590 billion in one day (−17%)", 40, "sansb", ROSE, ease((n.t - at - 1.6) / 0.6))
    S.text(CX, 750, "一天之内市值蒸发约 5900 亿美元（−17%）", 28, "zh", GOLD_ZH, ease((n.t - at - 1.6) / 0.6))
    return [F(drop, at=at)]


def reasoning(S, n):
    k = "s_reason"
    steps = ["1  restate the problem", "2  try a small case", "3  spot the pattern", "4  check it", "5  answer"]
    parts = [type_part(s, 34, 560, 220 + 80 * i, 2600, IVORY if i < 4 else AMBER, "mono", at=n.at(k + "|1", -0.4 + 0.5 * i), anchor="l") for i, s in enumerate(steps)]
    parts.append(P(polyline_points([(530, 205), (530, 540)], 1200, CYAN), at=n.at(k + "|1", -0.4)))
    big = 1 - n.on(k + "|1", 0.5, -0.4)
    S.text(CX, 470, "think, then answer", 80, "serif", IVORY, n.fade_in * big)
    if n.t > n.at(k + "|2", -0.3):
        at = n.at(k + "|2", -0.3)
        medal = join(ring_points(1420, 380, 110, 3500, AMBER), disc_points(1420, 380, 80, 4500, AMBER, falloff=0.4),
                     polyline_points([(1360, 150), (1420, 270), (1480, 150)], 1200, ROSE))
        parts.append(P(medal, at=at))
        a = ease((n.t - at - 0.8) / 0.6)
        S.text(1420, 560, "IMO 2025 · gold-medal level", 32, "sansb", AMBER, a)
        S.text(1420, 604, "国际数学奥林匹克 · 金牌水平", 26, "zh", GOLD_ZH, a)
        S.text(1420, 640, "35 of 42 points", 24, "sans", IVORY, a)
    return parts


def diffusion(S, n):
    k = "w_noise"
    at = n.at(k + "|1", -0.4)
    pts, cols = photo_points("wave", CX, 430, 560, 46000, None, "light", 1.2, 0.45, 0.25)
    r = np.random.default_rng(1)
    noise = (r.random((len(pts), 2)) * (1400, 600) + (260, 130)).astype("f4")

    def denoise(t):
        g = ease((t - at - 0.3) / 6.0)
        return mix(noise, pts, g), cols * (0.5 + 0.5 * g)

    a = ease((n.t - at - 0.3) / 0.6)
    g = clamp((n.t - at - 0.3) / 6.0)
    S.text(1640, 760, f"step {int(50 * (1 - g)):02d}", 30, "mono", GREY, a * (1 - n.on(k + "|2", 0.6)), "r")
    S.text(260, 760, "noise → image", 30, "mono", GREY, a * (1 - n.on(k + "|2", 0.6)), "l")
    S.text(CX, 820, "Hokusai, The Great Wave off Kanagawa (about 1831), drawn in points", 22, "sans", GREY, ease((n.t - at - 5) / 1))
    big = 1 - n.on(k + "|1", 0.5, -0.4)
    label(S, CX, 440, "pictures · sound · video", "图像 · 声音 · 视频", 56, IVORY, n.fade_in * big, face="serif", zface="zhserif")
    if n.t < at:
        return []
    return [F(denoise, at=at)]


def video(S, n):
    k = "w_video"
    frames = []
    for i in range(6):
        x = 300 + i * 225
        frames.append(rect_points(x, 250, x + 200, 400, 1400, IVORY, outline=True, seed=i))
        # a ball crossing the frames
        bx = x + 30 + i * 28
        by = 380 - 110 * math.sin(i / 5 * math.pi)
        frames.append(disc_points(bx, by, 14, 400, AMBER, seed=i + 10))
    strip = join(*frames, polyline_points([(290, 240), (1650, 240)], 1200, GREY), polyline_points([(290, 410), (1650, 410)], 1200, GREY))
    at = n.at(k + "|1", -0.3)

    def sound(t):
        u = np.linspace(0, 1, 6000)
        x = 300 + 1350 * u
        amp = 50 * np.abs(np.sin(u * 40 + t * 4)) * (0.4 + 0.6 * np.abs(np.sin(u * 7)))
        y = 560 + amp * np.sin(u * 900)
        return np.stack([x, y], 1), np.tile(np.array(CYAN, "f4"), (6000, 1))

    label(S, CX, 160, "2024 · a minute of video from a sentence", "2024年 · 一句话生成一分钟视频", 30, IVORY, n.fade_in)
    label(S, CX, 700, "2025 · Veo 3: picture with dialogue and sound", "2025年 · Veo 3：画面带有对白和声音", 30, IVORY, ease((n.t - at - 0.6) / 0.6))
    return [P(strip), F(sound, at=at)]


def agent(S, n):
    k = "a_tools"
    hub = (CX, 430)
    tools = [("search", "搜索", -145, "search"), ("run code", "运行代码", -35, "run"), ("use a computer", "操作电脑", 35, "operate"), ("goal", "目标", 145, "keep")]
    parts = [P(disc_points(*hub, 56, 5000, IVORY, falloff=0.5))]
    S.text(hub[0], hub[1] + 10, "model", 28, "sansb", (0.05, 0.05, 0.08), n.fade_in)
    for i, (en, zh, ang, w_) in enumerate(tools):
        a = math.radians(ang)
        x, y = hub[0] + 360 * math.cos(a), hub[1] + 260 * math.sin(a)
        at = n.w(k, w_, shift=-0.3) if i < 3 else n.at(k + "|3", -0.3)
        parts.append(P(join(ring_points(x, y, 44, 1600, [CYAN, GREEN, VIOLET, AMBER][i], seed=i), polyline_points([hub, (x, y)], 800, (0.35, 0.45, 0.6), seed=i + 5)), at=at))
        label(S, x, y + 82, en, zh, 28, IVORY, ease((n.t - at - 0.5) / 0.5))

    def orbit(t):
        m = 2000
        u = (np.arange(m) / m + t * 0.15) % 1.0
        a = u * 2 * math.pi
        return np.stack([hub[0] + 470 * np.cos(a), hub[1] + 330 * np.sin(a)], 1), np.tile(np.array(AMBER, "f4") * 0.6, (m, 1))

    return parts + [F(orbit, at=n.at(k + "|3", 0.2))]


def coding(S, n):
    k = "a_code"
    term = rect_points(300, 150, 1100, 650, 4500, GREY, outline=True)
    lines_ = ["$ run tests", "  12 passed, 1 failed", "> reading test_parse.py", "> fixing parse_date()", "$ run tests", "  13 passed"]
    a = n.fade_in
    for i, s in enumerate(lines_):
        S.text(340, 220 + 64 * i, s, 30, "mono", GREEN if "passed" in s and "failed" not in s else (ROSE if "failed" in s else IVORY),
               ease((n.t - n.a - 0.8 - 0.8 * i) / 0.4), "l")
    at = n.at(k + "|2", -0.3)
    # 84 of 100 developers
    cells = []
    for i in range(100):
        x, y = 1260 + (i % 10) * 40, 220 + (i // 10) * 40
        cells.append(disc_points(x, y, 12, 110, CYAN if i < 84 else (0.25, 0.28, 0.34), seed=i))
    S.text(1440, 680, "84%", 60, "sansb", CYAN, ease((n.t - at - 0.8) / 0.6))
    S.text(CX, 770, "developers using or planning to use AI tools, Stack Overflow survey 2025", 26, "sans", IVORY, ease((n.t - at - 0.8) / 0.6))
    S.text(CX, 810, "正在或打算使用 AI 工具的开发者，Stack Overflow 2025年调查", 26, "zh", GOLD_ZH, ease((n.t - at - 0.8) / 0.6))
    S.text(700, 700, "an agent fixing a failing test (illustration)", 20, "sans", GREY, a * 0.8)
    return [P(term), P(join(*cells), at=at)]


def metr(S, n):
    k = "a_metr"
    x0, y0, x1, y1 = 460, 180, 1460, 660
    axes = polyline_points([(x0, y0), (x0, y1), (x1, y1)], 3000, GREY, 0.6)

    def X(year):
        return x0 + (year - 2019) / 7 * (x1 - x0)

    def Y(sec):
        return y1 - (math.log2(sec) - 1) / 17 * (y1 - y0)

    # METR (March 2025): doubling about every 7 months, from seconds (2019) to about an hour (early 2025)
    start, end = (2019.1, 2.0), (2025.15, 3600.0)
    trend = polyline_points([(X(start[0]), Y(start[1])), (X(end[0]), Y(end[1]))], 3500, CYAN, 0.8)
    recent = polyline_points([(X(end[0]), Y(end[1])), (X(2026.0), Y(3600 * 2 ** (0.85 * 12 / 4)))], 1200, AMBER, 1.5)
    a = n.fade_in
    for sec, txt in ((2, "seconds"), (60, "1 min"), (3600, "1 hour"), (8 * 3600, "8 hours")):
        S.text(x0 - 14, Y(sec) + 8, txt, 22, "sans", GREY, a, "r")
    for yr in (2019, 2021, 2023, 2025):
        S.text(X(yr), y1 + 34, str(yr), 22, "sans", GREY, a)
    S.text(x0, y0 - 30, "length of task (in human time) an agent finishes half the time", 24, "sans", IVORY, a, "l")
    S.text(x0, y0 - 64, "智能体有一半把握完成的任务长度（以人类用时计）", 22, "zh", GOLD_ZH, a, "l")
    t1 = n.on(k + "|1", 0.8)
    S.text(1040, 520, "doubling every ~7 months", 30, "sansb", CYAN, t1)
    S.text(1040, 560, "约每 7 个月翻一番", 24, "zh", GOLD_ZH, t1)
    S.text(X(2025.4), Y(3600 * 6) - 10, "faster lately", 24, "italic", AMBER, n.on(k + "|1", 0.8, 3.0), "l")
    S.text(CX, 760, "METR 2025; endpoints and slope from its paper, line schematic", 20, "sans", GREY, a * 0.8)
    parts = [P(axes), P(trend, at=n.at(k + "|1", -0.4)), P(recent, at=n.at(k + "|1", 2.6))]
    err = n.on(k + "|2", 0.5)
    if err > 0:
        S.text(CX, 840, "×  still makes mistakes a careful person would not", 30, "sans", ROSE, err)
    return parts


def invest(S, n):
    k = "m_invest"
    base_y = 680
    scale = 1.25
    a1 = n.at(k + "|1", -0.3)
    bars = [P(rect_points(620, base_y - 151.5 * scale, 860, base_y, 8000, GREY), at=a1),
            P(rect_points(1060, base_y - 344.7 * scale, 1300, base_y, 14000, CYAN), at=a1 + 0.5)]
    S.text(740, 720, "2024", 30, "sans", IVORY, ease((n.t - a1) / 0.6))
    S.text(1180, 720, "2025", 30, "sans", IVORY, ease((n.t - a1 - 0.5) / 0.6))
    S.text(740, base_y - 151.5 * scale - 20, "≈ $152 B", 32, "sansb", IVORY, ease((n.t - a1 - 0.8) / 0.6))
    S.text(1180, base_y - 344.7 * scale - 20, "$345 B", 40, "sansb", CYAN, ease((n.t - a1 - 1.2) / 0.6))
    us = n.on(k + "|3", 0.8, -0.2)
    if us > 0:
        S.box(1060, base_y - 285.9 * scale, 1300, base_y, AMBER, 3, us)
        S.text(1330, base_y - 150, "United States 83%", 30, "sansb", AMBER, us, "l")
        S.text(1330, base_y - 110, "美国占 83%", 26, "zh", GOLD_ZH, us, "l")
    S.text(CX, 160, "private investment in AI, worldwide", 32, "sans", IVORY, n.fade_in)
    S.text(CX, 202, "全球 AI 私人投资", 28, "zh", GOLD_ZH, n.fade_in)
    S.text(CX, 790, "Stanford AI Index 2026; 2024 value derived from its +127.5% growth", 20, "sans", GREY, n.fade_in * 0.8)
    return bars


def capex(S, n):
    k = "m_capex"
    parts = [photo(S, n, "servers", 760, 420, 560, 34000, gamma=1.2, tone=0.3)]
    at = n.at(k + "|1", -0.2)
    a = ease((n.t - at - 0.3) / 0.6) * (1 - n.on(k + "|3", 0.5, -0.4))
    S.text(1480, 330, "$39.4 B", 70, "sansb", CYAN, a)
    S.text(1480, 385, "Microsoft, July–September 2026", 26, "sans", IVORY, a)
    S.text(1480, 425, "spent on property and equipment", 26, "sans", IVORY, a)
    S.text(1480, 465, "微软 2026年7—9月资本支出", 24, "zh", GOLD_ZH, a)
    S.text(1480, 530, "×2 on a year earlier", 32, "sansb", AMBER, ease((n.t - n.at(k + "|2")) / 0.6) * (1 - n.on(k + "|3", 0.5, -0.4)))
    S.text(760, 760, "server racks in a data centre", 22, "sans", GREY, n.fade_in * 0.8)
    if n.t > n.at(k + "|3", -0.4):
        at3 = n.at(k + "|3", -0.4)
        parts = [type_part("$5,000,000,000,000", 110, CX, 470, 24000, AMBER, "sansb", at=at3, gain=0.5)]
        label(S, CX, 610, "Nvidia, the first company worth five trillion dollars · October 2025", "英伟达：首家市值五万亿美元的公司 · 2025年10月", 30, IVORY, ease((n.t - at3 - 1) / 0.6))
    return parts


def energy(S, n):
    k = "m_energy"
    cx, cy, r = 600, 420, 230
    world = disc_points(cx, cy, r, 16000, (0.35, 0.40, 0.48))

    def wedge(t):
        m = 3000
        rr = np.random.default_rng(3)
        ang = -math.pi / 2 + rr.random(m) * 2 * math.pi * 0.015 * 4  # drawn four times wider so it can be seen
        rad = r * np.sqrt(rr.random(m))
        return np.stack([cx + rad * np.cos(ang) * 1.04, cy + rad * np.sin(ang) * 1.04], 1), np.tile(np.array(AMBER, "f4") * 1.5, (m, 1))

    a = n.fade_in
    S.text(cx, cy + r + 60, "data centres: ~1.5% of world electricity, 2024", 26, "sans", IVORY, a)
    S.text(cx, cy + r + 98, "数据中心：约占 2024 年全球用电的 1.5%", 24, "zh", GOLD_ZH, a)
    S.text(cx, cy + r + 132, "wedge widened ×4 to be visible", 18, "sans", GREY, a * 0.8)
    at = n.at(k + "|1", -0.3)
    s = 0.42
    bars = [P(rect_points(1180, 640 - 415 * s, 1330, 640, 5000, AMBER), at=at), P(rect_points(1430, 640 - 945 * s, 1580, 640, 9000, AMBER), at=at + 0.6)]
    b = ease((n.t - at - 0.6) / 0.6)
    S.text(1255, 680, "2024", 26, "sans", IVORY, b)
    S.text(1505, 680, "2030", 26, "sans", IVORY, b)
    S.text(1255, 640 - 415 * s - 18, "415 TWh", 28, "sansb", AMBER, b)
    S.text(1505, 640 - 945 * s - 18, "≈ 945 TWh", 28, "sansb", AMBER, b)
    S.text(1505, 640 - 945 * s - 60, "projection", 22, "italic", IVORY, b)
    S.text(1380, 740, "IEA, Energy and AI (2025), base case", 20, "sans", GREY, b * 0.8)
    return [P(world), F(wedge, at=n.a + 1.0)] + bars


def bubble(S, n):
    k = "m_bubble"
    x0, x1, y = 340, 1580, 600

    def boom(xa, xb, hgt):
        return [(mix(xa, xb, u), y - hgt * math.exp(-((u - 0.55) / 0.18) ** 2) * (1 if u < 0.55 else 1) - (0 if u < 0.7 else hgt * 0.15)) for u in np.linspace(0, 1, 50)]

    rail = polyline_points(boom(340, 700, 260), 3000, GREY, 1.0)
    dot = polyline_points(boom(760, 1120, 300), 3000, GREY, 1.0, seed=2)
    ai = polyline_points([(mix(1180, 1560, u), y - 330 * u ** 2) for u in np.linspace(0, 1, 40)], 3000, CYAN, 1.0, seed=3)
    a = n.fade_in
    label(S, 520, 680, "railway mania, 1840s", "19世纪40年代铁路狂热", 26, IVORY, n.won(k, "railway", shift=0.2))
    label(S, 940, 680, "dot-com, around 2000", "2000年前后互联网泡沫", 26, IVORY, n.won(k, "dot", shift=0.2))
    label(S, 1370, 680, "AI, now", "AI，现在", 26, CYAN, n.on(k + "|1", 0.7))
    S.text(1570, 250, "?", 80, "serif", AMBER, n.on(k + "|2", 0.7))
    S.text(CX, 800, "shapes are schematic", 20, "sans", GREY, a * 0.8)
    return [P(rail, at=n.w(k, "railway", shift=-0.3)), P(dot, at=n.w(k, "dot", shift=-0.3)), P(ai, at=n.at(k + "|1", -0.3))]


def adoption(S, n):
    k = "d_use"
    cells = []
    at = n.a + 0.8
    t88 = n.at(k + "|1", -0.2)

    def waffle(t):
        lit = 88 if t < t88 else int(round(mix(88, 55, ease((t - t88) / 1.2))))
        out = []
        for i in range(100):
            x, y = 660 + (i % 10) * 60, 160 + (i // 10) * 56
            out.append(disc_points(x, y, 18, 200, CYAN if i < lit else (0.22, 0.25, 0.30), seed=i))
        return join(*out)

    showing55 = ease((n.t - t88 - 1.2) / 0.4)
    S.text(1380, 400, "88%" if n.t < t88 + 0.6 else "55%", 90, "sansb", CYAN, n.fade_in)
    S.text(1380, 450, "2025" if n.t < t88 + 0.6 else "2023", 34, "sans", IVORY, n.fade_in)
    S.text(CX, 760, "organisations using AI in at least one business function", 28, "sans", IVORY, n.fade_in)
    S.text(CX, 800, "至少在一项业务中使用 AI 的机构", 26, "zh", GOLD_ZH, n.fade_in)
    S.text(CX, 845, "survey data reported in Stanford AI Index 2026", 20, "sans", GREY, n.fade_in * 0.8)
    return [F(waffle, at=at)]


def uneven(S, n):
    k = "d_uneven"
    cells = []
    r = np.random.default_rng(4)
    deep = r.random(100) < 0.3
    for i in range(100):
        x, y = 660 + (i % 10) * 60, 160 + (i // 10) * 56
        lit = i < 88
        col = CYAN if lit and deep[i] else ((0.20, 0.38, 0.50) if lit else (0.22, 0.25, 0.30))
        cells.append(disc_points(x, y, 18, 200, col, seed=i))
    a = n.on(k + "|1", 0.7)
    S.text(1380, 300, "using AI", 34, "sans", IVORY, n.fade_in, "l")
    S.text(1380, 350, "≠ using it deeply", 34, "sans", CYAN, a, "l")
    S.text(1380, 400, "≠ getting a return", 34, "sans", AMBER, n.on(k + "|2", 0.7), "l")
    S.text(1380, 450, "使用 ≠ 深度使用 ≠ 获得回报", 28, "zh", GOLD_ZH, n.on(k + "|2", 0.7), "l")
    S.text(CX, 800, "illustration, not data", 20, "sans", GREY, n.fade_in * 0.8)
    return [P(join(*cells))]


def strange(S, n):
    k = "d_strange"
    word_ = "strawberry"
    parts = []
    xs = [CX - 270 + i * 60 for i in range(len(word_))]
    at1 = n.at(k + "|1", -0.3)
    for i, c in enumerate(word_):
        col = AMBER if c == "r" and n.t > at1 + 1.0 else IVORY
        parts.append(type_part(c, 90, xs[i], 360, 1200, col, "mono", at=n.a + 0.6 + 0.05 * i))
    S.text(CX, 520, "How many r's?", 40, "sans", IVORY, ease((n.t - at1) / 0.5))
    wrong = ease((n.t - at1 - 1.6) / 0.5)
    S.text(CX, 600, "“There are 2 r's.” ×", 40, "mono", ROSE, wrong * (1 - n.on(k + "|2", 0.5)))
    S.text(CX, 600, "sounds certain, can be wrong", 40, "italic", ROSE, n.on(k + "|2", 0.6, 0.2))
    S.text(CX, 650, "一本正经，却可能出错", 30, "zh", GOLD_ZH, n.on(k + "|2", 0.6, 0.2))
    S.text(CX, 720, "a classic failure of earlier chatbots", 20, "sans", GREY, wrong * 0.8)
    return parts


# ------------------------------------------------------------------ part three


def mark(S, n):
    k = "n_mark"
    solid = disc_points(620, 400, 150, 9000, IVORY)

    def flicker(t):
        m = 9000
        r = np.random.default_rng(int(t * 6))
        p, c = disc_points(1300, 400, 150, m, AMBER, seed=1)
        p = p + r.normal(0, 6, p.shape).astype("f4")
        return p, c * (0.3 + 0.7 * r.random((m, 1))).astype("f4")

    label(S, 620, 640, "measured", "已测量", 34, IVORY, n.on(k + "|1", 0.7))
    label(S, 1300, 640, "forecast", "预测", 34, AMBER, n.on(k + "|1", 0.7, 0.6))
    if n.t > n.at(k + "|2", -0.2):
        S.tag(CX, 790, "SPECULATION", "推测", AMBER, n.on(k + "|2", 0.6, 0.2))
    return [P(solid, at=n.at(k + "|1", -0.4)), F(flicker, at=n.at(k + "|1", 0.2))]


def people(S, n, lit, col, x0=560, y0=160, step=60, other=(0.22, 0.25, 0.30), split=None):
    out = []
    for i in range(100):
        x, y = x0 + (i % 10) * step, y0 + (i // 10) * step
        c = col if i < lit else other
        if split is not None and i < lit:
            c = GREEN if i < split else AMBER
        out.append(join(disc_points(x, y - 12, 8, 50, c, seed=i), disc_points(x, y + 10, 14, 80, c, seed=200 + i)))
    return join(*out)


def exposure(S, n):
    k = "j_exposed"
    t60 = n.at(k + "|2", -0.2)
    t_split = n.at(k + "|4", -0.2)

    def crowd(t):
        lit = 40 if t < t60 else 60
        split = 30 if t > t_split else None
        return people(S, n, lit, CYAN, split=split)

    a = n.on(k + "|1", 0.7)
    S.text(1300, 300, "40%" if n.t < t60 + 0.3 else "60%", 90, "sansb", CYAN, a, "l")
    S.text(1300, 350, "of jobs worldwide" if n.t < t60 + 0.3 else "in advanced economies", 30, "sans", IVORY, a, "l")
    S.text(1300, 390, "全球的工作岗位" if n.t < t60 + 0.3 else "发达经济体", 26, "zh", GOLD_ZH, a, "l")
    S.text(1300, 430, "exposed to AI · IMF, 2024", 24, "sans", GREY, a, "l")
    s = n.on(k + "|4", 0.7)
    S.text(1300, 520, "● helped", 30, "sans", GREEN, s, "l")
    S.text(1300, 562, "● partly automated", 30, "sans", AMBER, s, "l")
    S.text(1300, 604, "受助 · 部分自动化（示意）", 24, "zh", GOLD_ZH, s, "l")
    S.text(CX, 800, "each figure = 1% of jobs; the split is illustrative", 20, "sans", GREY, n.fade_in * 0.8)
    return [F(crowd, at=n.at(k + "|1", -0.4))]


def evidence(S, n):
    k = "j_evidence"
    at = n.at(k + "|1", -0.3)
    s = 12
    bars = [P(rect_points(560, 600 - 100 * 2.2, 700, 600, 5000, GREY), at=at), P(rect_points(760, 600 - 114 * 2.2, 900, 600, 6000, CYAN), at=at + 0.5)]
    a = ease((n.t - at - 0.6) / 0.6) * (1 - n.on(k + "|2", 0.5, -0.3))
    S.text(630, 640, "without", 24, "sans", IVORY, a)
    S.text(830, 640, "with AI", 24, "sans", IVORY, a)
    S.text(830, 330, "+14%", 44, "sansb", CYAN, a)
    S.text(730, 700, "issues resolved per hour, customer support", 22, "sans", GREY, a)
    S.text(730, 736, "客服人员每小时解决的问题数", 22, "zh", GOLD_ZH, a)
    S.text(730, 772, "Brynjolfsson, Li & Raymond", 20, "sans", GREY, a * 0.8)
    if n.t < n.at(k + "|2", -0.3):
        return bars
    at2 = n.at(k + "|2", -0.3)
    x0, y0, x1, y1 = 1020, 220, 1700, 600
    axes = polyline_points([(x0, y0), (x0, y1), (x1, y1)], 2000, GREY, 0.6)

    def lines_(t):
        g = clamp((t - at2 - 0.3) / 4)
        other = [(mix(x0, x1, u), 400 - 30 * u) for u in np.linspace(0, 1, 40)]
        young = [(mix(x0, x1, u), 400 - 30 * u + (0 if u < 0.25 else 80 * ((u - 0.25) / 0.75) ** 1.2)) for u in np.linspace(0, 1, 40)]
        p1, c1 = polyline_points(other, 2500, IVORY, 1.0)
        p2, c2 = polyline_points(young, 2500, ROSE, 1.0, seed=2)
        p, c = join((p1, c1), (p2, c2))
        reveal = (p[:, 0] - x0) / (x1 - x0) <= g
        return np.where(reveal[:, None], p, np.array([[x0, 400]], "f4")), c * reveal[:, None]

    b = ease((n.t - at2) / 0.6)
    S.text(x0, y1 + 34, "late 2022", 22, "sans", GREY, b)
    S.text(x1, y1 + 34, "mid-2026", 22, "sans", GREY, b, "r")
    S.text(x1 + 10, 368, "others", 22, "sans", IVORY, b, "l")
    S.text(x1 - 120, 470, "ages 22–25, most exposed", 22, "sans", ROSE, ease((n.t - at2 - 3) / 0.6), "r")
    S.text(x1 - 20, 430, "−19%", 40, "sansb", ROSE, ease((n.t - at2 - 4) / 0.6), "r")
    S.text((x0 + x1) / 2, 180, "employment, relative to expected path", 24, "sans", IVORY, b)
    S.text((x0 + x1) / 2, 690, "Brynjolfsson, Chandar & Chen, revised August 2026; lines schematic", 20, "sans", GREY, b * 0.8)
    S.text((x0 + x1) / 2, 726, "22—25岁、受影响最大职业的就业落后 19%", 22, "zh", GOLD_ZH, b)
    return [P(axes, at=at2), F(lines_, at=at2)]


def two_speeds(S, n):
    k = "j_future"
    x0, y0, x1, y1 = 460, 200, 1460, 640
    axes = polyline_points([(x0, y0), (x0, y1), (x1, y1)], 2500, GREY, 0.6)
    slow = polyline_points([(mix(x0, x1, u), y1 - (y1 - y0) / (1 + math.exp(-10 * (u - 0.7)))) for u in np.linspace(0, 1, 60)], 4000, AMBER, 1.0)
    fast = polyline_points([(mix(x0, x1, u), y1 - (y1 - y0) / (1 + math.exp(-18 * (u - 0.25)))) for u in np.linspace(0, 1, 60)], 4000, CYAN, 1.0, seed=3)
    label(S, 1260, 560, "slow, like electricity", "缓慢，如同电力", 28, AMBER, n.on(k + "|1", 0.7, 0.3))
    label(S, 760, 300, "fast: within years", "迅速：几年之内", 28, CYAN, n.on(k + "|2", 0.7, 0.3))
    S.text(x1, y1 + 40, "time →", 24, "sans", GREY, n.fade_in, "r")
    S.text(x0 - 10, y0 - 20, "change at work", 24, "sans", GREY, n.fade_in, "l")
    return [P(axes), P(slow, at=n.at(k + "|1", -0.3)), P(fast, at=n.at(k + "|2", -0.3))]


def fold(S, n):
    k = "x_fold"
    xyz, conf, seq = protein()
    # a smooth backbone through the C-alpha atoms
    m = 30000
    u = np.linspace(0, len(xyz) - 1, m)
    i = np.clip(u.astype(int), 0, len(xyz) - 2)
    f = (u - i)[:, None]
    p0, p1 = xyz[np.maximum(i - 1, 0)], xyz[i]
    p2, p3 = xyz[i + 1], xyz[np.minimum(i + 2, len(xyz) - 1)]
    path = 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)
    r = np.random.default_rng(2)
    path = path + r.normal(0, 0.55, path.shape)
    c = conf[i]
    # AlphaFold's colours for confidence
    col = np.where(c[:, None] > 90, [[0.05, 0.33, 0.85]], np.where(c[:, None] > 70, [[0.40, 0.80, 0.95]], np.where(c[:, None] > 50, [[1.0, 0.86, 0.07]], [[1.0, 0.49, 0.27]])))
    col = (col * 1.2).astype("f4")
    cx, cy = 700, 430

    def turn(t):
        a = (t - n.a) * 0.35
        ca, sa = math.cos(a), math.sin(a)
        x = path[:, 0] * ca + path[:, 2] * sa
        z = -path[:, 0] * sa + path[:, 2] * ca
        y = path[:, 1]
        s = 13.0
        depth = np.clip(0.55 + z / 50, 0.25, 1.1)
        return np.stack([cx + x * s, cy + y * s], 1), col * depth[:, None]

    a = n.fade_in
    S.text(700, 790, "green fluorescent protein, predicted by AlphaFold (AF-P42212-F1)", 22, "sans", GREY, a * 0.85)
    for j in range(6):
        S.text(1220, 230 + 36 * j, seq[j * 40:(j + 1) * 40], 22, "mono", IVORY, ease((n.x - 0.5 - 0.15 * j) / 0.5) * 0.75, "l")
    S.text(1220, 190, "sequence", 22, "sans", GREY, a, "l")
    b = n.on(k + "|2", 0.7)
    S.text(1450, 540, "200,000,000+", 58, "sansb", CYAN, b)
    S.text(1450, 590, "predicted structures, free to all", 26, "sans", IVORY, b)
    S.text(1450, 630, "两亿多个预测结构，免费开放", 24, "zh", GOLD_ZH, b)
    for j, (cc, txt) in enumerate((((0.05, 0.33, 0.85), ">90"), ((0.40, 0.80, 0.95), "70–90"), ((1.0, 0.86, 0.07), "50–70"), ((1.0, 0.49, 0.27), "<50"))):
        S.circle(1230 + 110 * j, 720, 8, cc, fill=True, alpha=a)
        S.text(1246 + 110 * j, 728, txt, 20, "sans", GREY, a, "l")
    S.text(1230, 690, "confidence (pLDDT)", 20, "sans", GREY, a, "l")
    return [F(turn)]


def nobel(S, n):
    k = "x_nobel"
    parts = [photo(S, n, "hassabis", 560, 420, 620, 24000, oval=0.25)]
    a = n.fade_in
    S.text(560, 790, "Demis Hassabis", 28, "sans", IVORY, a)
    S.text(560, 830, "Nobel Prize in Chemistry 2024, with John Jumper and David Baker", 22, "sans", GREY, a)
    S.text(560, 866, "2024年诺贝尔化学奖", 22, "zh", GOLD_ZH, a)
    at = n.at(k + "|1", -0.3)
    parts.append(photo(S, n, "hinton", 1360, 420, 620, 24000, at=at, oval=0.25))
    b = ease((n.t - at - 1.0) / 0.6)
    S.text(1360, 790, "Geoffrey Hinton", 28, "sans", IVORY, b)
    S.text(1360, 830, "Nobel Prize in Physics 2024, with John Hopfield", 22, "sans", GREY, b)
    S.text(1360, 866, "2024年诺贝尔物理学奖", 22, "zh", GOLD_ZH, b)
    return parts


def medicine(S, n):
    k = "x_med"
    cx, cy = 700, 430
    body = [polyline_points([(cx + s * (60 + 150 * math.sin(a) ** 0.8), cy - 200 + 380 * a / math.pi) for a in np.linspace(0.05, math.pi - 0.05, 30)], 1500, (0.7, 0.8, 0.95), seed=s > 0)
            for s in (-1, 1)]
    ribs = [polyline_points([(cx + s * (20 + 140 * math.sin(a)), cy - 150 + 40 * i + 30 * math.sin(a) ** 2) for a in np.linspace(0.2, 1.9, 12)], 500, (0.75, 0.85, 1.0), seed=i * 3 + (s > 0))
            for i in range(7) for s in (-1, 1)]
    spine = polyline_points([(cx, cy - 210), (cx, cy + 190)], 1200, (0.75, 0.85, 1.0))
    parts = [P(join(*body, *ribs, spine))]
    a = n.on(k, 0.6, 1.5)
    S.box(cx + 50, cy - 60, cx + 150, cy + 30, AMBER, 2.5, a)
    S.text(cx + 100, cy - 80, "flagged for review", 22, "sans", AMBER, a)
    S.text(cx, 720, "a chest scan, drawn", 20, "sans", GREY, n.fade_in * 0.8)
    b = n.fade_in
    S.text(1380, 400, "1,000+", 90, "sansb", CYAN, b)
    S.text(1380, 460, "AI-enabled medical devices authorised by the US FDA", 24, "sans", IVORY, b)
    S.text(1380, 500, "美国 FDA 批准的 AI 医疗器械", 24, "zh", GOLD_ZH, b)
    S.text(1380, 560, "most of them read medical images", 26, "italic", IVORY, n.on(k + "|1", 0.7))
    return parts


def hope(S, n):
    k = "x_hope"
    r = np.random.default_rng(7)
    atoms = r.normal(0, 1, (26, 2)) * (120, 90) + (620, 400)
    bonds = [(i, j) for i in range(26) for j in range(i + 1, 26) if np.hypot(*(atoms[i] - atoms[j])) < 70]
    mol = join(*[disc_points(x, y, 10, 160, [CYAN, ROSE, IVORY, AMBER][i % 4], seed=i) for i, (x, y) in enumerate(atoms)],
               *[polyline_points([atoms[a], atoms[b]], 80, GREY, 0.6, seed=99 + e) for e, (a, b) in enumerate(bonds)])
    flask = polyline_points([(1260, 240), (1260, 360), (1180, 560), (1420, 560), (1340, 360), (1340, 240)], 3000, IVORY, 1.0)
    liquid = rect_points(1200, 480, 1400, 556, 2000, GREEN)
    S.text(1300, 650, "decades → years ?", 40, "serif", AMBER, n.on(k, 0.7, 2.0))
    S.text(CX, 760, "a hope, not yet a result", 34, "italic", IVORY, n.on(k + "|1", 0.7))
    S.text(CX, 806, "这是希望，还不是成果", 28, "zh", GOLD_ZH, n.on(k + "|1", 0.7))
    return [P(mol), P(join(flask, liquid), at=n.w(k, "runs", shift=-0.3))]


def tutor(S, n):
    k = "e_tutor"
    phone = rect_points(820, 140, 1100, 660, 4000, IVORY, outline=True)
    b1 = rect_points(850, 200, 1060, 260, 1500, CYAN, outline=True)
    b2 = rect_points(860, 290, 1070, 400, 2000, IVORY, outline=True)
    b3 = rect_points(850, 430, 1060, 490, 1500, CYAN, outline=True)
    if n.t < n.at(k + "|1", -0.3):
        S.text(955, 238, "why is the sky blue?", 18, "sans", IVORY, n.fade_in)
        return [P(join(phone, b1, b2, b3))]
    at = n.at(k + "|1", -0.3)
    spin = -8.0
    parts = [F(lambda t: globe(560, 430, 300, 30000, spin, tilt=-0.1, color=(0.3, 0.55, 0.75)), at=at)]
    x, y, z = latlon_on_globe(9.1, 8.7, 560, 430, 300, spin, tilt=-0.1)
    a = ease((n.t - at - 1.2) / 0.6)
    S.circle(x, y, 10, AMBER, alpha=a, fill=True)
    S.circle(x, y, 22, AMBER, alpha=a, width=2)
    S.text(x + 30, y + 8, "Nigeria", 26, "sans", IVORY, a, "l")
    b = ease((n.t - n.at(k + "|2", -0.3)) / 0.6)
    S.text(1360, 330, "6 weeks", 60, "sansb", CYAN, a)
    S.text(1360, 380, "of after-school AI tutoring", 26, "sans", IVORY, a)
    S.text(1360, 470, "≈ up to 2 years", 52, "sansb", AMBER, b)
    S.text(1360, 516, "of typical learning, by the researchers' comparison", 24, "sans", IVORY, b)
    S.text(1360, 556, "六周 AI 辅导 ≈ 最多两年常规学习", 24, "zh", GOLD_ZH, b)
    S.text(1360, 610, "World Bank pilot, Benin City, 2024", 20, "sans", GREY, b * 0.8)
    return parts


def thinking(S, n):
    k = "e_risk"
    r = np.random.default_rng(8)
    pts = r.normal(0, 1, (70, 2)) * (200, 150) + (CX, 400)
    edges = [(i, j) for i in range(70) for j in range(i + 1, 70) if np.hypot(*(pts[i] - pts[j])) < 95]

    def fadeout(t):
        g = ease((t - n.at(k + "|1")) / 4)
        cols = []
        out = [disc_points(x, y, 5, 50, CYAN, seed=i) for i, (x, y) in enumerate(pts)]
        for e, (a, b) in enumerate(edges):
            p, c = polyline_points([pts[a], pts[b]], 30, (0.45, 0.7, 0.95), 0.6, seed=e)
            keep = 1.0 if (e * 7919) % 100 > 60 * g else 0.12
            out.append((p, c * keep))
        return join(*out)

    label(S, CX, 720, "critical thinking", "批判性思维", 34, IVORY, n.on(k + "|1", 0.7, 0.5))
    S.text(CX, 820, "International AI Safety Report 2026: early evidence", 20, "sans", GREY, n.on(k + "|1", 0.7) * 0.8)
    return [F(fadeout)]


def artists(S, n):
    k = "c_tools"
    keys = []
    for i in range(14):
        keys.append(rect_points(320 + i * 38, 420, 352 + i * 38, 600, 260, IVORY, outline=True, seed=i, jitter=0.5))
    for i in (0, 1, 3, 4, 5, 7, 8, 10, 11, 12):
        keys.append(rect_points(344 + i * 38, 420, 366 + i * 38, 520, 220, (0.3, 0.32, 0.38), seed=50 + i))
    brush = polyline_points([(1120 + 400 * u, 520 - 160 * math.sin(u * 3.0) + 30 * u) for u in np.linspace(0, 1, 50)], 4000, AMBER, 6.0)
    a = 1 - n.on(k + "|1", 0.5, -0.3)
    label(S, CX, 220, "instrument · competitor", "乐器 · 对手", 40, IVORY, n.fade_in * a, face="serif", zface="zhserif")
    if n.t < n.at(k + "|1", -0.3):
        return [P(join(*keys)), P(brush, at=n.a + 0.8)]
    at = n.at(k + "|1", -0.3)
    code = ["def shot(S, n):", "    parts = [photo(S, n, 'turing', ...)]", "    S.text(CX, 560, 'Can machines think?')", "    return parts",
            "", "score: pads, plucks and breath", "voice: neural text-to-speech"]
    for i, s in enumerate(code):
        S.text(520, 240 + 52 * i, s, 30, "mono", IVORY if i < 4 else GREY, ease((n.t - at - 0.3 - 0.25 * i) / 0.4), "l")
    S.text(CX, 720, "this film, written as code", 30, "italic", CYAN, ease((n.t - at - 1.0) / 0.6))
    S.text(CX, 800, "directed by Uio", 34, "serif", AMBER, n.on(k + "|2", 0.7))
    term = rect_points(480, 180, 1440, 640, 4000, GREY, outline=True)
    return [P(term, at=at)]


def court(S, n):
    k = "c_rights"
    cx, cy = CX, 420
    beam = polyline_points([(cx - 260, cy - 120), (cx + 260, cy - 120)], 2000, AMBER, 1.0)
    post = polyline_points([(cx, cy - 180), (cx, cy + 200)], 1500, AMBER, 1.0)
    base_ = polyline_points([(cx - 120, cy + 200), (cx + 120, cy + 200)], 900, AMBER, 1.0)

    def pans(t):
        tilt = 30 * math.sin((t - n.a) * 0.8)
        out = []
        for s in (-1, 1):
            x = cx + s * 260
            y = cy - 120 + s * tilt * 0.3
            out.append(polyline_points([(x, y), (x - 70, y + 140)], 400, AMBER, seed=s + 3))
            out.append(polyline_points([(x, y), (x + 70, y + 140)], 400, AMBER, seed=s + 5))
            out.append(polyline_points([(mix(x - 90, x + 90, u), y + 140 + 30 * math.sin(math.pi * u)) for u in np.linspace(0, 1, 20)], 900, AMBER, seed=s + 7))
        return join(*out)

    label(S, CX - 260, 640, "creators' rights", "创作者的权利", 28, IVORY, n.fade_in)
    label(S, CX + 260, 640, "learning from data", "从数据中学习", 28, IVORY, n.fade_in)
    S.text(CX, 790, "lawsuits and court decisions in several countries, still unsettled", 22, "sans", GREY, n.on(k + "|1", 0.7) * 0.85)
    return [P(join(beam, post, base_)), F(pans)]


def harms(S, n):
    k = "k_now"
    at1 = n.at(k + "|1", -0.3)

    def faces(t):
        # an abstract face that splits into a copy: a voice and an image cloned
        g = ease((t - at1 - 0.6) / 1.5)
        out = []
        for s, col in ((-1, IVORY), (1, ROSE)):
            dx = s * 220 * g
            oval = [(CX + dx + 150 * math.cos(a), 420 + 190 * math.sin(a)) for a in np.linspace(0, 6.3, 60)]
            out.append(polyline_points(oval, 2500, col, seed=s + 2))
            out.append(disc_points(CX + dx - 55, 380, 14, 300, col, seed=s + 4))
            out.append(disc_points(CX + dx + 55, 380, 14, 300, col, seed=s + 6))
            out.append(polyline_points([(CX + dx - 60, 500), (CX + dx, 520), (CX + dx + 60, 500)], 500, col, seed=s + 8))
        return join(*out)

    a = ease((n.t - at1 - 1.5) / 0.6) * (1 - n.on(k + "|2", 0.5, -0.3))
    label(S, CX - 220, 690, "real", "真实", 28, IVORY, a)
    label(S, CX + 220, 690, "fake", "伪造", 28, ROSE, a)
    parts = [F(faces)]
    if n.t > n.at(k + "|2", -0.3):
        at2 = n.at(k + "|2", -0.3)
        b = ease((n.t - at2 - 0.5) / 0.6)
        S.text(CX, 760, "biased data in, biased answers out", 30, "sans", IVORY, b)
        S.text(CX, 800, "数据有偏，答案也会有偏", 26, "zh", GOLD_ZH, b)
    return parts


def misuse(S, n):
    k = "k_misuse"
    shield = polyline_points([(560, 260), (700, 220), (840, 260), (830, 420), (700, 540), (570, 420), (560, 260)], 3000, CYAN, 1.0)
    crack = polyline_points([(700, 230), (680, 320), (720, 380), (690, 470)], 1000, ROSE, 1.5)
    helix = []
    for s in (0, math.pi):
        helix.append(polyline_points([(1180 + 70 * math.sin(u * 3 + s), 230 + 300 * u / 4) for u in np.linspace(0, 4, 80)], 2000, GREEN, 1.0, seed=int(s)))
    for j in range(12):
        u = j / 3
        helix.append(polyline_points([(1180 + 70 * math.sin(u * 3), 230 + 75 * u), (1180 + 70 * math.sin(u * 3 + math.pi), 230 + 75 * u)], 150, GREEN, seed=10 + j))
    label(S, 700, 640, "cyberattacks", "网络攻击", 28, IVORY, n.fade_in)
    label(S, 1180, 640, "biological weapons", "生物武器", 28, IVORY, n.on(k + "|1", 0.7))
    b = n.on(k + "|2", 0.7)
    S.text(1500, 300, "how much has risk grown?", 26, "italic", AMBER, b, "l")
    for j in range(5):
        x = 1530 + j * 40
        h = 40 + 30 * ((j * 37) % 5)
        S.line([(x, 420 - h), (x, 420 + h)], AMBER, 2, b)
        S.circle(x, 420, 5, AMBER, alpha=b, fill=True)
    S.text(1620, 560, "wide uncertainty", 24, "sans", GREY, b)
    S.text(CX, 790, "International AI Safety Report 2026", 22, "sans", GREY, n.fade_in * 0.85)
    return [P(join(shield, crack)), P(join(*helix), at=n.at(k + "|1", -0.3))]


def concentration(S, n):
    k = "k_power"
    r = np.random.default_rng(3)
    m = 20000
    start = r.random((m, 2)) * (1400, 600) + (260, 150)
    hubs = np.array([[760, 420], [1160, 420], [960, 300]])
    which = r.integers(0, 3, m)
    target = hubs[which] + r.normal(0, 1, (m, 2)) * 40

    def pull(t):
        g = ease((t - n.at(k + "|1", -0.2)) / 3)
        return mix(start, target, g).astype("f4"), np.tile(np.array(AMBER, "f4") * 0.8, (m, 1))

    label(S, CX, 700, "power and wealth in a few hands", "权力和财富集中于少数人手中", 30, IVORY, n.on(k + "|1", 0.7, 1.0) * (1 - n.on(k + "|2", 0.5)))
    b = n.on(k + "|2", 0.7)
    S.text(CX, 700, "energy · water", 34, "sans", CYAN, b)
    S.text(CX, 744, "能源 · 水", 28, "zh", GOLD_ZH, b)
    return [F(pull)]


def control(S, n):
    k = "k_control"
    r = np.random.default_rng(9)
    m = 26000
    rad = np.sqrt(r.random(m))
    ang = r.random(m) * 6.283

    def grow(t):
        g = 0.35 + 0.65 * ease((t - n.a - 0.5) / 8)
        x = 1150 + rad * 330 * g * np.cos(ang)
        y = 420 + rad * 300 * g * np.sin(ang)
        return np.stack([x, y], 1), np.tile(np.array(VIOLET, "f4") * (0.4 + 0.6 * (1 - rad))[:, None], 1)

    person = join(disc_points(520, 400, 26, 900, IVORY), polyline_points([(520, 430), (520, 540)], 500, IVORY),
                  polyline_points([(470, 470), (570, 470)], 400, IVORY), polyline_points([(520, 540), (485, 620)], 300, IVORY),
                  polyline_points([(520, 540), (555, 620)], 300, IVORY))
    S.text(800, 430, "?", 90, "serif", AMBER, n.on(k + "|1", 0.7))
    label(S, CX, 780, "understand · control", "理解 · 控制", 32, IVORY, n.on(k + "|1", 0.7, 1.0))
    return [P(person), F(grow)]


def safety(S, n):
    k = "g_safety"
    nodes, edges = net_layout([4, 6, 6, 4], 420, 1100, 220, 620)
    net = network(nodes, edges, 160, 40)
    lens = (900, 420)
    a = n.on(k + "|2", 0.7)

    def look(t):
        p, c = net
        g = ease((t - n.at(k + "|2")) / 0.8)
        d = np.hypot(p[:, 0] - lens[0], p[:, 1] - lens[1])
        inside = d < 130
        q = p.copy()
        q[inside] = lens + (p[inside] - lens) * (1 + 0.5 * g)
        return q, c * np.where(inside, 1 + 1.2 * g, 1)[:, None]

    S.circle(*lens, 130, AMBER, 3, a)
    S.line([(lens[0] + 92, lens[1] + 92), (lens[0] + 180, lens[1] + 180)], AMBER, 6, a)
    checks = [("tests for dangerous abilities", "危险能力测试", "g_safety|1"), ("looking inside the network", "深入网络内部", "g_safety|2"),
              ("training to clear principles", "按清晰原则训练", "g_safety|3")]
    for i, (en, zh, spot) in enumerate(checks):
        b = n.on(spot, 0.6)
        S.text(1240, 330 + 90 * i, "✓ " + en, 30, "sans", GREEN, b, "l")
        S.text(1276, 368 + 90 * i, zh, 24, "zh", GOLD_ZH, b, "l")
    return [F(look)]


def eu(S, n):
    k = "g_eu"
    stars = []
    for i in range(12):
        a = i * math.pi / 6
        x, y = 520 + 150 * math.cos(a), 400 + 150 * math.sin(a)
        stars.append(disc_points(x, y, 13, 450, (1.0, 0.85, 0.2), seed=i, falloff=0.5))
    x0, x1, y = 820, 1680, 420

    def X(year):
        return x0 + (year - 2024) / 4 * (x1 - x0)

    line_ = polyline_points([(x0, y), (x1, y)], 2500, GREY)
    marks = [(2024.58, "Aug 2024", "in force", "生效"), (2025.09, "Feb 2025", "some uses banned", "部分用途禁止"), (2025.58, "Aug 2025", "duties for general-purpose models", "通用模型义务"),
             (2027.92, "Dec 2027", "high-risk rules (moved from Aug 2026)", "高风险规则（由2026年8月推迟）")]
    for j, (yr, d, en, zh) in enumerate(marks):
        spot = "g_eu|1" if j < 3 else "g_eu|2"
        b = n.on(spot, 0.6, 0.3 + 0.4 * (j % 3))
        col = AMBER if j < 3 else ROSE
        S.circle(X(yr), y, 8, col, alpha=b, fill=True)
        y1 = (y - 180, y + 50, y - 96, y + 50)[j]
        S.text(X(yr), y1, d, 24, "sansb", col, b)
        S.text(X(yr), y1 + 32, en, 20, "sans", IVORY, b)
        S.text(X(yr), y1 + 62, zh, 20, "zh", GOLD_ZH, b)
    if n.t > n.at(k + "|2"):
        b = n.on(k + "|2", 0.8, 0.4)
        S.line([(X(2026.58), y + 160), (X(2027.85), y + 160)], ROSE, 2, b, dash=10)
        S.circle(X(2026.58), y + 160, 5, GREY, alpha=b, fill=True)
        S.text(X(2026.58), y + 196, "was Aug 2026", 20, "sans", GREY, b)
    label(S, 520, 640, "EU AI Act", "欧盟《人工智能法》", 30, IVORY, n.fade_in)
    S.text(1250, 720, "Digital Omnibus on AI, in force July 2026, as summarised by Orrick", 20, "sans", GREY, n.on(k + "|2", 0.7) * 0.8)
    return [P(join(*stars)), P(line_, at=n.at(k + "|1", -0.4))]


def world_rules(S, n):
    k = "g_world"
    spin = -100 + (n.t - n.a) * 6
    parts = [F(lambda t: globe(560, 430, 300, 32000, -100 + (t - n.a) * 6, tilt=0.45, color=(0.35, 0.55, 0.75)))]
    for lat, lon, en, zh, spot in ((35, 104, "China: label AI content · Sept 2025", "中国：AI 内容须标识", "g_world"),
                                   (39, -98, "United States: federal speed, state laws", "美国：联邦求快，各州立法", "g_world|1")):
        x, y, z = latlon_on_globe(lat, lon, 560, 430, 300, spin, tilt=0.45)
        a = n.on(spot, 0.6, 0.6) * clamp(z * 4 + 0.5)
        S.circle(x, y, 9, AMBER, alpha=a, fill=True)
    a0 = n.on(k, 0.6, 0.6) * (1 - n.on(k + "|2", 0.5, -0.4))
    S.text(1300, 330, "China · labelling of AI content, since Sept 2025", 26, "sans", IVORY, a0, "l")
    S.text(1300, 368, "中国 · 自2025年9月起要求标识 AI 内容", 22, "zh", GOLD_ZH, a0, "l")
    a1 = n.on(k + "|1", 0.6, 0.3) * (1 - n.on(k + "|2", 0.5, -0.4))
    S.text(1300, 450, "United States · federal speed, state laws", 26, "sans", IVORY, a1, "l")
    S.text(1300, 488, "美国 · 联邦重速度，各州自行立法", 22, "zh", GOLD_ZH, a1, "l")
    if n.t > n.at(k + "|2", -0.4):
        at = n.at(k + "|2", -0.4)
        parts = [photo(S, n, "bletchley", 760, 380, 420, 26000, at=at, gamma=1.3)]
        summits = [("2023", "Bletchley Park"), ("2024", "Seoul"), ("2025", "Paris"), ("2026", "New Delhi")]
        for j, (yr, place) in enumerate(summits):
            b = ease((n.t - at - 0.8 - 0.5 * j) / 0.5)
            S.text(1360, 280 + 80 * j, yr, 30, "sansb", AMBER, b, "l")
            S.text(1460, 280 + 80 * j, place, 30, "sans", IVORY, b, "l")
        c = n.on(k + "|3", 0.7)
        S.text(1360, 640, "no global agreement", 32, "italic", ROSE, c, "l")
        S.text(1360, 680, "尚无全球性协议", 26, "zh", GOLD_ZH, c, "l")
        S.text(760, 640, "Bletchley Park, site of the first AI Safety Summit", 22, "sans", GREY, ease((n.t - at - 1.2) / 0.6) * 0.85)
    return parts


def paths(S, n):
    k = "f_paths"
    o = (420, 560)

    def path(kind, u):
        x = mix(o[0], 1560, u)
        if kind == 0:
            y = o[1] - 220 * (1 - math.exp(-3 * u))
        elif kind == 1:
            y = o[1] - 60 * u - 320 * u ** 3
        else:
            y = o[1] - 140 * min(u, 0.45) / 0.45 if u < 0.55 else o[1] - 140 + 40 * (u - 0.55)
        return x, y

    stem = polyline_points([(140, o[1]), o], 1500, IVORY)
    trails = []
    for kind, col, spot in ((0, AMBER, "f_paths|2"), (1, CYAN, "f_paths|3"), (2, ROSE, "f_paths|4")):
        pts = [path(kind, u) for u in np.linspace(0, 1, 60)]
        trails.append(P(polyline_points(pts, 5000, col, 1.4, seed=kind), at=n.at(spot, -0.3)))
    tags = [(0, "steady and useful", "平稳而有用", AMBER, "f_paths|2"), (1, "accelerating", "持续加速", CYAN, "f_paths|3"), (2, "pause", "被迫暂停", ROSE, "f_paths|4")]
    for kind, en, zh, col, spot in tags:
        x, y = path(kind, 1.0)
        label(S, x - 10, y - 50 if kind != 2 else y + 50, en, zh, 28, col, n.on(spot, 0.6, 0.6), anchor="r")
    S.text(o[0], o[1] + 60, "now", 26, "sans", IVORY, n.on(k + "|1", 0.6), "m")
    return [P(stem, at=n.at(k + "|1", -0.4))] + trails


def choices(S, n):
    k = "f_choice"
    o = (420, 500)
    r = np.random.default_rng(4)
    m = 30000
    lane = r.random(m)
    u = r.random(m)

    def fan(t):
        g = ease((t - n.a) / 3)
        x = o[0] + u * 1200
        spread = (lane - 0.5) * 2 * 330 * u ** 1.2 * (0.4 + 0.6 * g)
        y = o[1] - 60 * u + spread
        col = np.where(lane[:, None] < 0.33, [AMBER], np.where(lane[:, None] < 0.66, [CYAN], [ROSE])) * (0.25 + 0.5 * (1 - u))[:, None]
        return np.stack([x, y], 1), col.astype("f4")

    words = [("what we build", "我们造什么", "f_choice|2", 0), ("how we test it", "怎样检验它", "f_choice|2", 1), ("who benefits", "谁受益", "f_choice|3", 0),
             ("who gets a say", "谁有发言权", "f_choice|3", 1)]
    for j, (en, zh, spot, sub) in enumerate(words):
        a = n.on(spot, 0.6, 0.9 * sub)
        y = 250 + j * 110
        S.text(1680, y, en, 36, "serif", IVORY, a, "r")
        S.text(1680, y + 40, zh, 26, "zhserif", GOLD_ZH, a, "r")
    S.text(700, 830, "forecasts are wide", 26, "italic", GREY, n.fade_in)
    return [F(fan)]


def finale(S, n):
    k = "z_turing"
    parts = [photo(S, n, "turing", CX, 380, 560, 30000, crop=(0.0, 0.0, 1.0, 0.92), oval=0.2, ghost=0.25)]
    return parts


def credit(S, n):
    k = "z_credit"
    a = ease((n.x - 0.4) / 0.8) * ease((n.b - n.t - 0.8) / 1.5)
    S.text(CX, 600, "Uio · Claude Code", 44, "serif", AMBER, a)
    S.text(CX, 660, "Thanks for watching · 感谢观看", 30, "sans", IVORY, ease((n.t - n.at(k + "|1")) / 0.6) * ease((n.b - n.t - 0.8) / 1.5))
    return [type_part("The Age of AI", 110, CX, 470, 18000, IVORY, "serif", gain=0.45)]
