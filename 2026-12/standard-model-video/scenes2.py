"""Shots, second half: three generations, the Higgs field, the whole theory and what it leaves out."""

import math
from functools import lru_cache

import numpy as np

from parts import CELL, arrow, card, chamber, particle, plate, ringline, table, tag, tint
from physics import LIT, NOTE_STEP, PARTICLES, SINGING, dimuons, four_leptons
from scenes1 import sphere
from stage import AMBER, AQUA, CORAL, GREY, IVORY, ROSE, clamp, ease, mix, out, pulse
from timeline import when

# ------------------------------------------------------------------ 4 generations


def cosmic(S, c):
    """A cosmic ray breaks up high in the air. Muons are what reaches the ground."""
    r = np.random.default_rng(1936)
    a = ease(c.u / 0.6)
    top = np.array([560.0, 70.0])
    S.lines([np.array([[440, -420], top])], IVORY, 4, a, bub=0.4, cell=9, shown=ease(c.u / 0.6))
    if c.u > 0.5:
        S.beads(top[None], 90, (1, 0.9, 0.7), 2.2 * math.exp(-(c.u - 0.5) * 2.5) + 0.12)
    paths, tones, start, bright = [], [], [], []
    for i in range(90):
        ang = r.normal(0.10, 0.30)
        born = top + np.array([math.sin(ang), math.cos(ang)]) * r.uniform(0, 260)
        muon = i % 9 == 0
        length = 1100 if muon else r.uniform(120, 430)
        aim = ang + r.normal(0, 0.10)
        s = np.linspace(0, 1, 30)
        wob = np.cumsum(r.normal(0, 0 if muon else 3.2, 30))
        paths.append(born + np.c_[np.sin(aim) * s * length + wob, np.cos(aim) * s * length])
        tones.append(AQUA if muon else (AMBER if i % 2 else GREY))
        start.append(0.5 + np.linalg.norm(born - top) / 620)
        bright.append(1.2 if muon else 0.45)
    S.lines(paths, np.array(tones), 2.8, np.array(bright), bub=0.7, cell=8, shown=[out((c.u - t) / 1.6, 2) for t in start])
    x = np.linspace(0, 1100, 160)
    ridge = 850 + 26 * np.sin(x * 0.011) + 13 * np.sin(x * 0.031 + 1) + 5 * np.sin(x * 0.09)
    S.lines([np.c_[x, ridge]], GREY, 2.6, 0.9 * a * np.array([1.0]), bub=0.6, cell=8, shown=ease(c.u / 1.2))
    tag(S, 90, 120, "COSMIC RAY", "宇宙射线", a)
    plate(S, c, "hess", (1180, 120, 560, 620), "VICTOR HESS, WHO FOUND COSMIC RAYS, 1912", "发现宇宙射线的赫斯，1912年", (0.45, 0.40, 1.05), (0.45, 0.34, 1.2),
          ease((c.u - 0.4) / 0.8) * (1 - ease(c.q("c_muon|1", -0.6) / 0.6)), u=clamp(c.u / 5))
    card(S, c, "mu", 1190, 350, 150, c.q("c_muon|1"))
    n = c.q("c_muon|2", 0.2)
    if n > 0:  # as heavy as 207 electrons
        k = int(207 * clamp(n / 1.9))
        i = np.arange(207)
        p = np.c_[1180 + (i % 30) * 19, 690 + (i // 30) * 19]
        S.beads(p[:k], 6.0, AQUA, 0.9)
        tag(S, 1180, 862, "207 electrons = 1 muon", "207个电子 = 1个缪子", ease(n / 0.6), size=21)


def ordered(S, c):
    chamber(S, c, 23, c.u + 1.2, 0.30, n=16)
    q = c.q("c_rabi|1")
    particle(S, c, "mu", 960, 235, 100, ease(c.u / 0.6))
    S.text(960, 470, "“Who ordered that?”", 130, "italic", IVORY, ease(q / 0.4), "m", out(q / 1.0), gain=1.1)
    S.text(960, 570, "“这是谁点的？”", 50, "han", AMBER, ease((q - 0.4) / 0.5), "m")
    S.text(960, 652, "Isidor Rabi 拉比", 25, "mono", GREY, ease((q - 0.8) / 0.5), "m")


def more(S, c):
    for i, name in enumerate(("s", "c", "tau", "b")):
        x, q = 420 + 360 * i, c.q(*LIT[name])
        a = ease(q / 0.35)
        particle(S, c, name, x, 350, 125 * mix(0.8, 1, out(q / 0.7)), a, 1.0, q)
        _, en, zh, _, _, mass, _, _, year, *_ = PARTICLES[name]
        S.text(x, 550, en, 42, "serif", IVORY, a, "m")
        S.text(x, 596, zh, 27, "hansans", tint(name), a * 0.8, "m")
        S.text(x, 662, mass, 24, "mono", IVORY, ease((q - 0.4) / 0.4) * 0.9, "m")
        S.text(x, 700, year, 24, "mono", GREY, ease((q - 0.55) / 0.4), "m")


@lru_cache(None)
def bins(n=360, lo=2.0, hi=112.0):
    edges = np.geomspace(lo, hi, n + 1)
    counts, _ = np.histogram(dimuons(), edges)
    return edges, counts / np.diff(edges)  # muon pairs per GeV


@lru_cache(None)
def grains(n=26000):
    """A share of the events, with the height at which each comes to rest and the moment it lands."""
    r = np.random.default_rng(8)
    edges, level = bins()
    m = r.permutation(dimuons())[:n]
    tops = np.interp(m, np.sqrt(edges[1:] * edges[:-1]), level)
    return m, tops, r.uniform(0, 1, n), r.uniform(0, 1, n)


X0, X1, FLOOR, CEIL = 190, 1760, 780, 170


def across(m):
    return X0 + (X1 - X0) * np.log(np.asarray(m) / 2.0) / math.log(112 / 2.0)


def height(v):
    return FLOOR - (FLOOR - CEIL) * np.clip(np.log10(np.maximum(v, 1e-9) / 2) / math.log10(1.2e5 / 2), 0, 1)


def mountain(S, c):
    """A hundred thousand real muon pairs fall onto a scale of mass."""
    a = ease(c.u / 0.8)
    go = clamp((c.q("c_data|1", -0.2)) / 7.5)
    edges, level = bins()
    mid = np.sqrt(edges[1:] * edges[:-1])
    arrow(S, (X0 - 10, FLOOR), (X1 + 60, FLOOR), GREY, 2, a, ease(c.u / 1.0))
    for m in (2, 5, 10, 20, 50, 100):
        S.lines([np.array([[across(m), FLOOR], [across(m), FLOOR + 10]])], GREY, 2, a)
        S.text(across(m), FLOOR + 38, str(m), 21, "mono", GREY, a, "m")
    S.text(X1 + 60, FLOOR + 76, "combined mass of the two muons, GeV   两个缪子的总质量", 21, "sans", GREY, a, "r")
    S.text(X0 - 10, 66, "muon pairs (logarithmic)   缪子对的数目", 21, "sans", GREY, a, "l")
    m, tops, rise, land = grains()
    age = go * 7.5 - land * 6.0
    here = age > 0
    floor = height(tops)
    rest = FLOOR - (FLOOR - floor) * np.sqrt(rise)
    y = np.where(age < 1.1, mix(-60.0, rest, np.clip(age / 1.1, 0, 1) ** 2), rest)
    tone = np.array(AQUA) * np.ones((len(m), 1))
    for lo, hi, hue_, spot in ((2.9, 3.3, CORAL, "c_charm"), (3.55, 3.8, CORAL, "c_charm"), (9.1, 10.7, CORAL, "c_bottom"), (76, 106, AMBER, "c_bottom|1")):
        k = ease(c.q(spot, 0.1) / 0.6)
        pick = (m > lo) & (m < hi)
        tone[pick] = mix(tone[pick], np.array(hue_), k)
    S.beads(np.c_[across(m), y][here], 2.6, tone[here], 0.62 * np.where(age < 1.1, 0.7, 1.0)[here])
    S.lines([np.c_[across(mid), height(level * max(go, 0.001))]], IVORY, 2.2, 0.75 * ease((go - 0.05) * 6))
    total = int(100000 * go)
    S.text(X1 + 60, 128, f"{total:,}", 58, "title", IVORY, ease((go - 0.01) * 20), "r")
    S.text(X1 + 60, 168, "CMS open data, 2010", 21, "mono", GREY, ease((go - 0.01) * 20), "r")
    marks = ((r"J/\psi", "charm + anticharm 粲偶素", 3.097, "c_charm", 0.6, CORAL, 36), (r"\psi(2S)", "", 3.686, "c_charm", 1.2, CORAL, 25),
             (r"\Upsilon", "bottom + antibottom 底偶素", 9.46, "c_bottom", 0.5, CORAL, 36), ("Z", "91.2 GeV", 91.2, "c_bottom|1", 0.6, AMBER, 40))
    for name, note, mass, spot, late, hue_, size in marks:
        k = ease(c.q(spot, late) / 0.5)
        top = float(height(np.interp(mass, mid, level)))
        S.math(across(mass) + (20 if not note else 0), top - 72 if note else top - 30, name, size, hue_, k, "m" if note else "l", gain=1.2)
        if note:
            S.text(across(mass) - (0 if mass > 5 else 30), top - 24, note, 23, "sans", IVORY, k * 0.9, "m" if mass > 5 else "l", shade=6)


def top(S, c):
    S.photo("fermilab", (0, 0, S.w, S.h), (0.5, 0.45, 1.0), (0.48, 0.5, 1.2), c.k, ease(c.u / 0.8), mono=0.6, gain=0.27, time=c.t)
    tag(S, 96, 110, "FERMILAB, ILLINOIS", "美国费米实验室", ease((c.u - 0.4) / 0.6) * (1 - ease(c.q("c_top|1") / 0.6)))
    card(S, c, "t", 420, 520, 190)


def tungsten(S, c):
    """One quark in the balance with an atom of 74 protons, 110 neutrons and 74 electrons."""
    a = ease(c.u / 0.7)
    tilt = 0.10 * math.exp(-c.u * 0.8) * math.cos(c.u * 2.6)
    p, q = np.array([960 - 480 * math.cos(tilt), 300 - 480 * math.sin(tilt)]), np.array([960 + 480 * math.cos(tilt), 300 + 480 * math.sin(tilt)])
    S.lines([np.array([p, q]), np.array([[960, 300], [960, 800]]), np.array([[840, 800], [1080, 800]])], IVORY, 3, 0.8 * a, bub=0.2, cell=8, shown=ease(c.u / 0.9))
    for end in (p, q):
        S.lines([np.array([end, end + (-115, 210)]), np.array([end, end + (115, 210)]), np.array([end + (-135, 210), end + (135, 210)])], GREY, 2, 0.8 * a)
    gone = ease(c.q("c_top|2", 0.4) / 0.5)
    particle(S, c, "t", *(p + (0, 135)), 68, a * (1 - gone), 1.0)
    if c.q("c_top|2", 0.4) > 0:  # it falls apart into a W and a bottom quark
        g = out(c.q("c_top|2", 0.4) / 1.6)
        home = p + (0, 135)
        S.beads(home[None], 80, (1, 0.9, 0.7), 1.8 * math.exp(-c.q("c_top|2", 0.4) * 3))
        for d, name in (((-250, -70), "W"), ((250, 130), "b")):
            end = home + np.array(d) * g
            S.lines([np.array([home, end])], tint(name), 3, 0.8, bub=0.7, cell=8)
            particle(S, c, name, *end, 46, ease(g * 3))
    at = q + (0, 128)
    core = np.random.default_rng(74)
    pts = sphere(184, 7) * (core.uniform(0, 1, 184) ** 0.33)[:, None] * 46
    S.beads(pts[:, :2] + at, 7.5, np.array([CORAL if i < 74 else (0.75, 0.8, 0.86) for i in range(184)]), 0.8 * a)
    for k, n in enumerate((2, 8, 18, 32, 12, 2)):
        rad = 58 + 14 * k
        th = np.arange(n) / n * 2 * math.pi + c.t * (1.2 - 0.15 * k)
        S.beads(np.c_[np.cos(th) * rad, np.sin(th) * rad * 0.9] + at, 3.4, AQUA, 0.8 * a)
    tag(S, p[0], 590, "one top quark", "一个顶夸克", a * (1 - gone), "m", size=24, color=CORAL)
    tag(S, q[0], 590, "one atom of tungsten", "一个钨原子", a, "m", size=24)
    tag(S, 960, 130, "172.6 GeV ≈ 171 GeV", "", ease((c.u - 0.8) / 0.6), "m", size=28)
    tag(S, p[0], 760, "gone in 0.000 000 000 000 000 000 000 000 5 s", "约两亿亿亿分之一秒后衰变", ease(c.q("c_top|2", 1.0) / 0.6), "m", size=18, color=GREY)


def complete(S, c):
    lit = {n: 1.0 for n in PARTICLES if PARTICLES[n][3] in ("quark", "lepton")} | {"ne": 1.0, "g": 0.5, "y": 0.5, "W": 0.5, "Z": 0.5}
    age = {}
    for n in ("nt", "nm"):
        age[n] = c.q(*LIT[n])
        lit[n] = ease(age[n] / 0.5)
    a = ease(c.u / 0.6)
    table(S, c, lit, a, age, strong=None)
    g = c.q("c_tau|1", 0.1)
    for i, x in enumerate((CELL[0], CELL[1], CELL[2])):
        k = ease((g - 0.35 * i) / 0.5)
        S.lines([np.array([[x - 95, 92], [x + 95, 92], [x + 95, 872], [x - 95, 872], [x - 95, 92]])], IVORY, 2, 0.6 * k, bub=0.7, cell=8, shown=k)
        S.text(x, 72, ("I", "II", "III")[i], 30, "serif", IVORY, k, "m")


def counting(S, c):
    """The number of kinds of light neutrino, as the Z sees it."""
    a = ease(c.u / 0.8)
    # the machine: beams meet, a Z appears, and falls apart
    th = np.linspace(0, 2 * math.pi, 200)
    S.lines([np.c_[960 + np.cos(th) * 720, 285 + np.sin(th) * 120]], GREY, 2.6, 0.8 * a, bub=0.3, cell=9, shown=ease(c.u / 1.4))
    for k in range(5):
        for s in (1, -1):
            w = s * (c.t * 2.2) + k * 1.2566
            S.beads(np.array([[960 + math.cos(w) * 720, 285 + math.sin(w) * 120]]), 7, AQUA if s > 0 else CORAL, a)
    beat = (c.u * 1.6) % 1.0
    n = int(c.u * 1.6)
    rr = np.random.default_rng(n)
    d = rr.uniform(0, 2 * math.pi)
    tone = (AQUA, CORAL, IVORY, AMBER)[rr.integers(0, 4)]
    S.beads(np.array([[960, 405]]), 46, AMBER, 1.6 * math.exp(-beat * 4) * a)
    S.lines([np.array([[960, 405], [960 + s * math.cos(d) * 230, 405 + s * math.sin(d) * 90]]) for s in (1, -1)], tone, 3, a * (1 - beat), bub=0.7, cell=8, shown=out(beat * 1.6))
    k = ease(c.q("c_fourth|1", 0.3) / 0.6)
    S.text(960, 270, f"{int(17e6 * out(c.q('c_fourth|1', 0.8) / 3.2, 2)):,}".replace(",", " "), 66, "title", IVORY, k, "m")
    tag(S, 960, 312, "Z particles, LEP collider", "LEP对撞机产生的Z粒子", k, "m", size=20, color=GREY)
    # the answer, on a line
    x = lambda v: 420 + (v - 1.8) * 450
    y = 660
    g = c.q("c_fourth|2", 0.2)
    S.lines([np.array([[x(1.8), y], [x(4.2), y]])], GREY, 2.4, ease(g / 0.6), shown=ease(g / 1.0))
    for v in (2, 3, 4):
        hot = ease(c.q("c_fourth|3", 1.6) / 0.6) if v == 3 else 0
        S.lines([np.array([[x(v), y - 14], [x(v), y + 14]])], GREY, 2.4, ease(g / 0.6))
        S.text(x(v), y + 76, str(v), 56, "title", IVORY if hot > 0.5 else GREY, ease((g - 0.3) / 0.5), "m")
    b = c.q("c_fourth|3", 1.7)
    if b > 0:
        drop = mix(y - 170, y, ease(b / 0.8))
        S.lines([np.array([[x(2.996 - 0.007), drop], [x(2.996 + 0.007), drop]])], AQUA, 12, 1.2)
        S.beads(np.array([[x(2.996), drop]]), 18, AQUA, 1.0)
        S.text(x(2.996), y - 62, "2.996 ± 0.007", 46, "title", AQUA, ease((b - 0.5) / 0.6), "m")
    tag(S, x(4.2), y + 142, "kinds of light neutrino", "轻中微子的种类", ease((g - 0.4) / 0.6), "r", size=21, color=GREY)


def mixing(S, c):
    """How strongly each up-type quark turns into each down-type quark."""
    plate(S, c, "maskawa", (130, 120, 520, 680), "TOSHIHIDE MASKAWA", "益川敏英", (0.45, 0.35, 1.25), (0.42, 0.28, 1.6), ease(c.q("c_ckm|1", -0.4) / 0.8), u=clamp(c.q("c_ckm|1") / 8))
    v = ((0.974, 0.225, 0.004), (0.225, 0.973, 0.042), (0.009, 0.041, 0.999))
    x0, y0, step = 1010, 270, 190
    a = ease((c.u - 0.6) / 0.8)
    for i, n in enumerate("uct"):
        particle(S, c, n, x0 - 180, y0 + step * i, 46, a)
    for j, n in enumerate("dsb"):
        particle(S, c, n, x0 + step * j, y0 - 150, 46, a)
    for i in range(3):
        for j in range(3):
            k = ease((c.u - 1.0 - 0.12 * (i + j)) / 0.5)
            x, y, r = x0 + step * j, y0 + step * i, 70 * math.sqrt(v[i][j])
            S.lines([ringline() * 70 + (x, y)], GREY, 1.4, 0.4 * k)
            S.beads(sphere(260, i * 3 + j)[:, :2] * r + (x, y), max(2.2, r * 0.05), AMBER, 0.42 * k)
            S.text(x, y + 7, f"{v[i][j]:.3f}", 26, "mono", IVORY, k, "m", shade=7)
    d = ease(c.q("c_ckm|2", 0.2) / 0.7)
    if d > 0:  # the phase that only a third generation makes room for
        x, y = 1660, 460
        S.lines([ringline() * 92 + (x, y)], ROSE, 2.6, d, shown=d)
        for s, sym, tone in ((1, "q", CORAL), (-1, r"\bar{q}", AQUA)):
            ang = -s * 1.14 * ease(c.q("c_ckm|3", -0.2) / 1.2)
            S.lines([np.array([[x, y], [x + math.cos(ang) * 92, y + math.sin(ang) * 92]])], tone, 4, d)
            S.math(x + math.cos(ang) * 130, y + math.sin(ang) * 130, sym, 44, tone, d * ease(c.q("c_ckm|3", -0.1) / 0.6))
        tag(S, x, y + 180, "one phase, 65°", "一个相位，约65°", d, "m", size=23, color=ROSE)


# ------------------------------------------------------------------ 5 Higgs


def theorists(S, c):
    plate(S, c, "sakurai", (110, 130, 1200, 660), "KIBBLE, GURALNIK, HAGEN, ENGLERT, BROUT, 2010", "基布尔、古拉尔尼克、哈根、恩格勒、布劳特，摄于2010年", (0.5, 0.42, 1.0), (0.5, 0.40, 1.08),
          ease(c.u / 0.8), mono=0.7, gain=0.85)
    plate(S, c, "higgs", (1370, 130, 440, 660), "PETER HIGGS", "彼得·希格斯", (0.5, 0.45, 1.05), (0.5, 0.42, 1.15), ease((c.u - 1.2) / 0.8), mono=0.7, u=c.k)


def hat(S, c):
    """A ball leaves the top of a round hill and has to choose a direction."""
    turn = 0.5 + 0.05 * c.u
    rise = mix(2.5, 1.9, ease(c.u / 9))
    S.camera((5.4 * math.sin(turn), rise, 5.4 * math.cos(turn)), (0, -0.35, 0), 40, 5.4, 0.0015, shift=(0, 0.14))
    S.sheet(2.5, 300, time=c.t, shape=1.0, low=(0.05, 0.10, 0.16), high=(0.30, 0.62, 0.85), dot_px=0.010, alpha=ease(c.u / 1.0), extent=2.5)
    shape = lambda r: (lambda r2: (r2 * r2 - 2 * r2) * 0.85)(r * r * 0.42)
    q = c.q("h_hill|2", 0.4)
    bottom = 1 / math.sqrt(0.42)
    way = 1.9  # the direction it happens to take
    if q < 0:
        x, z = 0.035 * math.sin(c.t * 2.3), 0.035 * math.cos(c.t * 1.9)
        r = math.hypot(x, z)
    else:
        s = clamp(q / 1.9)
        r = bottom * (1 - math.cos(min(math.pi, s * math.pi)) * 1) / 2 if q < 1.9 else bottom * (1 + 0.22 * math.exp(-(q - 1.9) * 0.9) * math.sin((q - 1.9) * 5.0))
        x, z = r * math.cos(way), r * math.sin(way)
    at = np.array([x, shape(r) + 0.11, z])
    S.beads(sphere(500, 4) * 0.11 + at, 0.013, ROSE, 1.2)
    S.beads(at[None], 0.15, ROSE, 1.3)
    if q > 0:
        rr = np.linspace(0, min(r, bottom * 1.2), 40)
        S.lines([np.c_[rr * math.cos(way), [shape(v) + 0.05 for v in rr], rr * math.sin(way)]], ROSE, 0.022, 0.7, bub=0.8, cell=0.06)
    k = ease(c.q("h_hill|1", 0.1) / 0.6) * (1 - ease(c.q("h_hill|2", 0.2) / 0.6))
    for i in range(8):
        b = i * math.pi / 4 + 0.3
        p = np.array([math.cos(b), 0, math.sin(b)])
        S.lines([np.array([p * 0.28 + (0, 0.12, 0), p * 0.68 + (0, 0.02, 0)])], IVORY, 0.016, 0.8 * k)
    S.flat()


def vacuum(S, c, ripple=False):
    """The Higgs field: the same value everywhere, once it has been switched on."""
    turn = 0.8 + 0.04 * c.u
    S.camera((4.7 * math.sin(turn), 1.7, 4.7 * math.cos(turn)), (0, 0.15, 0), 40, 4.7, 0.003, shift=(-0.28 if ripple else 0, 0.03))
    n = 17
    g = np.linspace(-2.6, 2.6, n)
    at = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
    far = np.linalg.norm(at, axis=1)
    keep = far < 2.75
    at, far = at[keep], far[keep]
    r = np.random.default_rng(4)
    loose = r.normal(size=(len(at), 3))
    if ripple:
        on = np.ones(len(at))
        q = c.q("h_left|1", 0.2)
        wave = 0.42 * np.cos(far * 5.5 - q * 5.0) * np.exp(-((far - 0.9 * (q - 0.3)) ** 2) * 0.9) * ease(q / 0.6) * math.exp(-max(0, q - 4) * 0.3)
        high = 1 + wave
    else:
        front = 1.5 * c.q("h_fill", 1.0)
        on = np.array([ease((front - f) / 0.8) for f in far])
        high = on * (1 + 0.5 * np.exp(-((front - 0.9 - far) ** 2) * 6)) + (1 - on) * 0.12
    wob = np.c_[np.sin(c.t * 5 * (1 + 0.2 * loose[:, 0]) + loose[:, 1] * 6), np.cos(c.t * 4.4 + loose[:, 2] * 6)] * 0.10
    tip = np.c_[at[:, 0] + wob[:, 0] * (1 - on), -0.4 + high * 0.85, at[:, 1] + wob[:, 1] * (1 - on)]
    root = np.c_[at[:, 0], np.full(len(at), -0.4), at[:, 1]]
    dim = 1 - 0.62 * ease(c.q("h_left|2", 0.5) / 0.8) if ripple else 1.0
    fade = np.clip((2.9 - far) / 1.0, 0, 1) * ease(c.u / 0.8) * dim
    S.lines(list(np.stack([root, tip], 1)), ROSE, 0.014, 0.55 * fade, bub=0.4, cell=0.04)
    S.beads(tip, 0.040, ROSE, 1.0 * fade)
    S.beads(root, 0.016, GREY, 0.6 * fade)
    # the sheet that the tips draw
    for axis in (0, 1):
        for v in g:
            row = np.where(np.isclose(at[:, axis], v))[0]
            row = row[np.argsort(at[row, 1 - axis])]
            if len(row) > 1:
                S.lines([tip[row]], ROSE, 0.007, 0.30 * float(on.mean()) * ease(c.u / 0.8) * dim)
    S.flat()
    if ripple:
        card(S, c, "H", 1180, 400, 165)
    else:
        tag(S, 96, 120, "THE HIGGS FIELD, 246 GeV EVERYWHERE", "希格斯场，处处等于 246 GeV", ease(c.q("h_fill|1", 0.6) / 0.6), color=ROSE)


def ladder(S, c):
    """Mass against the strength of each particle's tie to the Higgs field."""
    x0, x1, y0, y1 = 300, 1620, 790, 130
    lo, hi = math.log10(0.2), math.log10(5e5)
    place = lambda m: (math.log10(m) - lo) / (hi - lo)
    a = ease(c.u / 0.8)
    arrow(S, (x0, y0), (x1 + 50, y0), GREY, 2, a, ease(c.u / 1.0))
    arrow(S, (x0, y0), (x0, y1 - 30), GREY, 2, a, ease(c.u / 1.0))
    for m, name in ((1, "1 MeV"), (1e3, "1 GeV"), (1e5, "100 GeV")):
        x = mix(x0, x1, place(m))
        S.lines([np.array([[x, y0], [x, y0 + 10]])], GREY, 2, a)
        S.text(x, y0 + 38, name, 21, "mono", GREY, a, "m")
    tag(S, x1 + 50, y0 + 76, "mass 质量", "", a, "r", size=22)
    tag(S, x0 + 24, y1 - 10, "pull of the Higgs field", "与希格斯场的耦合", a, size=22)
    S.lines([np.c_[np.linspace(x0, x1, 60), np.linspace(y0, y1, 60)]], ROSE, 3, 0.55, bub=0.8, cell=9, shown=ease((c.u - 0.6) / 2.4))
    said = {"e": c.q("h_couple|1", 0.1), "t": c.q("h_couple|1", 1.4)}
    for i, name in enumerate(("e", "u", "d", "s", "mu", "c", "tau", "b", "W", "t")):
        u = place(PARTICLES[name][4])
        g = c.u - 0.8 - 2.2 * u
        k = ease(g / 0.4)
        hot = pulse(said[name], 0.3, 1.2, 0.8) if name in said else 0
        dx, dy = ((-34, -34) if name in ("mu", "tau", "W") else (34, 34)) if name in ("s", "mu", "c", "tau", "W", "t") else (0, 0)
        x, y = mix(x0, x1, u), mix(y0, y1, u)
        S.beads(np.array([[x, y]]), 9, tint(name), 1.2 * k)
        particle(S, c, name, x + dx, y + dy, 33 * (1 + 0.5 * hot), k, 1.0, said.get(name, 9.0))
    p = c.q("h_couple|2", 0.0)
    if p > 0:  # light goes by untouched
        s = np.linspace(0, 1, 300)
        x = -200 + 2500 * clamp(p / 2.4) + s * 420
        S.lines([np.c_[x, 560 + np.sin(s * 70) * 20 * np.sin(np.pi * s)]], AMBER, 4, 1.2 * ease(p / 0.2) * (1 - ease((p - 2.2) / 0.5)))
        S.math(clamp(-200 + 2500 * clamp(p / 2.4) + 210, -80, 2300), 500, r"\gamma", 54, AMBER, ease(p / 0.2))


def unifiers(S, c):
    people = (("glashow", "SHELDON GLASHOW", "谢尔登·格拉肖", (0.10, 0.42, 2.1), c.q("h_weinberg|1", 0.2)),
              ("salam", "ABDUS SALAM, 1987", "阿卜杜斯·萨拉姆，1987年", (0.46, 0.36, 1.35), c.u - 1.0),
              ("weinberg", "STEVEN WEINBERG, 1983", "史蒂文·温伯格，1983年", (0.5, 0.38, 1.05), c.u - 0.2))
    for i, (name, en, zh, view, g) in enumerate(people):
        plate(S, c, name, (170 + 550 * i, 120, 480, 560), en, zh, view, (view[0], view[1] - 0.02, view[2] * 1.12), ease(g / 0.7), u=clamp(g / 12))
    b = c.q("h_weinberg|2", 0.3)
    S.text(960, 858, "electromagnetic + weak = electroweak    电磁力 + 弱力 = 电弱统一", 34, "serif", AMBER, ease(b / 0.6), "m", out(b / 1.4))


def promises(S, c):
    a = ease(c.q("h_promise|1", -0.4) / 0.6)
    b = ease(c.q("h_promise|2", -0.1) / 0.8)
    S.photo("gargamelle", (0, 0, S.w, S.h), (0.45, 0.5, 1.0), (0.42, 0.48, 1.15), clamp(c.u / 7), ease(c.u / 0.8) * (1 - b), gain=0.34, time=c.t)
    plate(S, c, "neutral", (1180, 90, 520, 700), "NEUTRAL CURRENT, 1973", "中性流事件，1973年", (0.45, 0.55, 1.0), (0.42, 0.6, 1.25), a * (1 - b), mono=0.0, gain=1.1, u=clamp(c.q("h_promise|1") / 5))
    tag(S, 96, 110, "GARGAMELLE, CERN", "加尔加梅勒气泡室，欧洲核子研究中心", ease((c.u - 0.4) / 0.6) * (1 - b))
    if b > 0:
        plate(S, c, "rubbia", (150, 110, 520, 690), "CARLO RUBBIA", "卡洛·鲁比亚，W和Z的发现者之一", (0.155, 0.42, 1.12), (0.155, 0.36, 1.3), b, mono=0.6, u=clamp(c.q("h_promise|2") / 6))
        for i, (name, want) in enumerate((("W", "80.4"), ("Z", "91.2"))):
            g = c.q("h_promise|2", 0.5 + 0.7 * i)
            card(S, c, name, 930, 290 + 330 * i, 130, g, year=True)


def machine(S, c):
    second = ease(c.q("h_lhc|2", -0.5) / 0.9)
    S.photo("tunnel", (0, 0, S.w, S.h), (0.42, 0.50, 1.0), (0.30, 0.47, 1.35), ease(c.k) * 0.9, ease(c.u / 0.8), mono=0.25, gain=0.80, time=c.t)
    for k in range(7):  # protons run down the pipe
        g = (c.t * 0.9 + k / 7) % 1.0
        v = g**2.2
        S.beads(np.array([[mix(650, 1900, v), mix(470, 760, v)]]), 5 + 34 * v, (1, 0.9, 0.65), 0.9 * (1 - second) * math.sin(math.pi * g) * ease((c.q("h_lhc|1")) / 0.6))
    S.photo("cms2", (0, 0, S.w, S.h), (0.5, 0.5, 1.0), (0.47, 0.47, 1.2), clamp(c.q("h_lhc|2", -0.5) / 6), second, mono=0.25, gain=0.75, time=c.t)
    tag(S, 96, 110, "LARGE HADRON COLLIDER, 27 km", "大型强子对撞机，周长27公里", ease((c.u - 0.4) / 0.6) * (1 - second))
    tag(S, 96, 110, "CMS DETECTOR, 14 000 TONNES", "CMS探测器，重一万四千吨", second)


def gather(S, c):
    """278 real collisions with four leptons, stacked by mass."""
    x0, x1, y0 = 240, 1680, 780
    lo, hi, wide = 70, 181, 3
    m = four_leptons()
    m = m[(m > lo) & (m < hi)]
    place = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    a = ease(c.u / 0.8)
    arrow(S, (x0 - 20, y0), (x1 + 60, y0), GREY, 2, a, ease(c.u / 0.9))
    for v in range(80, 181, 20):
        S.lines([np.array([[place(v), y0], [place(v), y0 + 10]])], GREY, 2, a)
        S.text(place(v), y0 + 38, str(v), 21, "mono", GREY, a, "m")
    S.text(x1 + 60, y0 + 76, "combined mass of the four leptons, GeV   四个轻子的总质量", 21, "sans", GREY, a, "r")
    order = np.random.default_rng(5).permutation(len(m))
    stack, step = {}, 36
    z, h = ease(c.q("h_data|1", 0.1) / 0.6), ease(c.q("h_data|2", 0.1) / 0.6)
    for rank, i in enumerate(order):
        k = int((m[i] - lo) // wide)
        level = stack.get(k, 0)
        stack[k] = level + 1
        g = c.u - 0.8 - rank * 0.047
        if g <= 0:
            continue
        x, y = place(lo + wide * (k + 0.5)), mix(-60, y0 - 22 - step * level, min(1, (g / 0.75)) ** 2)
        mid = lo + wide * (k + 0.5)
        tone = AMBER if 80 < mid < 100 else ROSE if 121 <= mid <= 130 else AQUA
        lit = z if tone is AMBER else h if tone is ROSE else 0
        S.beads(np.array([[x, y]]), 15, tuple(mix(np.array(AQUA), np.array(tone), lit)), mix(0.75, 1.25, lit) * (1 - 0.45 * max(z, h) * (lit == 0)))
    S.text(place(91), 136, "Z  91", 52, "title", AMBER, z, "m")
    S.text(place(125.5), 440, "Higgs 125", 58, "title", ROSE, h, "m")
    S.text(place(125.5), 480, "希格斯", 27, "hansans", ROSE, h * 0.8, "m")
    S.text(x1 + 60, 128, "CMS open data, 2011 and 2012", 21, "mono", GREY, a, "r")
    S.text(x1 + 60, 162, "each bead is one collision   每个光点是一次碰撞", 21, "sans", GREY, a, "r")


def waited(S, c):
    S.photo("higgs", (0, 0, 1140, S.h), (0.5, 0.44, 1.0), (0.5, 0.42, 1.1), c.k, ease(c.u / 0.8), mono=0.35, gain=0.95, feather=60, marks=0, light=1.0, time=c.t)
    tag(S, 96, 120, "PETER HIGGS, 1929–2024", "彼得·希格斯", ease((c.u - 0.4) / 0.6))
    a = ease((c.u - 0.5) / 0.7)
    S.text(1260, 330, "1964", 120, "title", GREY, ease(c.q("h_higgs|2") / 0.6), "l")
    arrow(S, (1330, 375), (1330, 500), GREY, 2.4, ease(c.q("h_higgs|2") / 0.6), ease(c.q("h_higgs|2") / 1.2))
    S.text(1260, 620, "2012", 120, "title", ROSE, a, "l")
    S.text(1264, 676, "4 July 7月4日", 28, "mono", IVORY, a, "l")


# ------------------------------------------------------------------ 6 one page

LAGRANGIAN = (r"\mathcal{L}\;=\;-\frac{1}{4}\,F_{\mu\nu}F^{\mu\nu}", r"+\;i\,\bar{\psi}\,D\!\!\!\!/\;\psi\;+\;h.c.", r"+\;\psi_i\,y_{ij}\,\psi_j\,\phi\;+\;h.c.",
              r"+\;|D_\mu\phi|^2\;-\;V(\phi)")


def stone(S, c):
    S.photo("stone", (0, 0, S.w, S.h), (0.50, 0.50, 1.0), (0.545, 0.455, 2.35), ease(c.u / 4.6), ease(c.u / 0.7), mono=0.3, gain=0.78, time=c.t)


def equation(S, c):
    notes = (("the forces", "力", AMBER), ("matter, and how it feels them", "物质，以及它怎样感受力", CORAL), ("how matter gets its mass", "物质怎样获得质量", AQUA),
             ("the Higgs field itself", "希格斯场本身", ROSE))
    chamber(S, c, 61, c.u + 2, 0.10, n=14)
    for i, (tex, (en, zh, tone)) in enumerate(zip(LAGRANGIAN, notes)):
        y = 205 + 178 * i
        q = c.q("p_lines" if i == 0 else f"p_lines|{i}")
        shown = ease((c.u - 0.25 * i) / 0.7)
        hot = ease(q / 0.5)
        S.math(200 if i == 0 else 345, y, tex, 84, IVORY, shown * mix(0.5, 1.0, hot), "l", out((c.u - 0.25 * i) / 1.2), gain=1.1)
        S.math(200 if i == 0 else 345, y, tex, 84, tone, hot, "l", gain=1.15)
        S.text(1180, y + 4, en, 38, "serif", tone, hot, "l", out(q / 0.9))
        S.text(1182, y + 50, zh, 27, "hansans", IVORY, hot * 0.75, "l")


def gathering(S, c):
    """The whole table, filled in as it is counted."""
    group = {"quark": c.q("p_count", -0.1), "lepton": c.q("p_count|1", -0.1), "neutrino": c.q("p_count|1", 2.9), "carrier": c.q("p_count|2", -0.1), "higgs": c.q("p_count|3", -0.1)}
    lit, age = {}, {}
    sing = when("p_notes>", 0.25)
    for name, p in PARTICLES.items():
        order = [n for n in PARTICLES if PARTICLES[n][3] == p[3]].index(name)
        g = group[p[3]] - 0.13 * order
        lit[name], age[name] = ease(g / 0.4), g
        hush = ease(c.q("p_notes", 0.8) / 1.0)
        level = mix(1.0, 0.34, hush)
        if name in ("g", "y"):
            level = mix(level, 1.0, pulse(c.q("p_notes|1", 0.2), 0.4, 2.2, 0.8))
        if name in ("ne", "nm", "nt"):
            level = mix(level, 1.0, pulse(c.q("p_notes|2", 0.1), 0.4, 2.4, 0.8))
        if name in SINGING:
            s = c.t - sing - NOTE_STEP * SINGING.index(name)
            if s > 0:
                level, age[name] = mix(1.35, 1.0, out(s / 1.2)), s
        end = ease((c.t - sing - NOTE_STEP * len(SINGING)) / 0.8)
        lit[name] *= mix(level, max(level, 1.0), end)
    table(S, c, lit, 1.0, age)


# ------------------------------------------------------------------ 7 missing


def well(S, c):
    """Gravity, as a dent in space: outside the theory."""
    turn = 0.4 + 0.06 * c.u
    S.camera((5.2 * math.sin(turn), 2.3, 5.2 * math.cos(turn)), (0, -0.7, 0), 40, 5.2, 0.002, shift=(0, 0.02))
    S.sheet(3.4, 260, time=c.t, shape=2.0, low=(0.06, 0.08, 0.14), high=(0.45, 0.50, 0.95), dot_px=0.011, alpha=ease(c.u / 0.8), extent=3.4)
    S.beads(sphere(900, 2) * 0.34 + (0, -1.55, 0), 0.016, IVORY, 0.9)
    S.beads(np.array([[0, -1.55, 0]]), 0.34, IVORY, 0.5)
    w = c.t * 0.9
    at = lambda b: np.array([1.45 * math.cos(b), -1.5 / math.sqrt(1.45**2 * 1.6 + 0.35) + 0.36, 1.45 * math.sin(b)])
    S.lines([np.array([at(w - 2.2 * k / 60) for k in range(61)])], AMBER, 0.02, 0.8, bub=0.8, cell=0.06)
    S.beads(at(w)[None], 0.08, AMBER, 1.6)
    S.flat()
    tag(S, 96, 120, "GRAVITY: NOT INCLUDED", "引力：不在其中", ease(c.q("x_gravity|1", 0.2) / 0.6))


def dark(S, c):
    b = ease(c.q("x_dark|1", -0.5) / 0.9)
    S.photo("andromeda", (0, 0, S.w, S.h), (0.5, 0.52, 1.0), (0.5, 0.55, 1.2), clamp(c.u / 7), ease(c.u / 0.8) * (1 - b), mono=0.0, gain=1.0, time=c.t)
    tag(S, 96, 110, "ANDROMEDA GALAXY", "仙女座星系", ease((c.u - 0.4) / 0.6) * (1 - b))
    if b <= 0:
        return
    S.photo("bullet", (0, 0, S.w, S.h), (0.5, 0.5, 1.0), (0.5, 0.5, 1.12), clamp(c.q("x_dark|1") / 8), b, mono=0.0, gain=mix(0.55, 0.16, ease(c.q("x_dark|1", 0.4) / 1.2)), time=c.t)
    tag(S, 96, 110, "BULLET CLUSTER, DARK MATTER IN BLUE", "子弹星系团，蓝色表示暗物质", b, size=21)
    # a hundred beads for the whole universe
    n = np.arange(100)
    p = np.c_[560 + (n % 20) * 42, 330 + (n // 20) * 62]
    kind = np.where(n < 5, 0, np.where(n < 32, 1, 2))
    shown = np.clip((c.q("x_dark|1", 0.2) - 0.010 * n) / 0.3, 0, 1)
    hush = ease(c.q("x_dark|2", 0.0) / 0.8)
    tones = np.array([IVORY, (0.35, 0.45, 1.0), (0.45, 0.40, 0.55)])[kind]
    S.beads(p, 15, tones, shown * np.where(kind == 0, 1.5, mix(0.35, 1.1, hush)))
    tag(S, 560, 700, "5%  ordinary matter", "普通物质", ease(c.q("x_dark|1", 0.9) / 0.5), size=25)
    tag(S, 960, 700, "27%  dark matter", "暗物质", hush, size=25, color=(0.55, 0.65, 1.0))
    tag(S, 1330, 700, "68%  dark energy", "暗能量", ease(c.q("x_dark|2", 0.7) / 0.8), size=25, color=(0.72, 0.64, 0.85))


def flavours(S, c):
    """A neutrino changes kind on its way."""
    under = 1 - ease(c.q("x_neutrino|1", 1.2) / 1.0)
    plate(S, c, "superk", (430, 110, 1060, 690), "SUPER-KAMIOKANDE: 50 000 TONNES OF WATER, 1 km UNDERGROUND", "超级神冈探测器：地下一千米处的五万吨水", (0.46, 0.5, 1.0), (0.46, 0.5, 1.08),
          ease(c.u / 0.8) * under, u=clamp(c.u / 8), gain=0.7, tint=(0.75, 0.95, 1.0))
    k = 1 - under
    if k <= 0:
        return
    tag(S, 96, 110, "CHANCE OF EACH KIND (SKETCH)", "每一种的概率（示意）", k, color=GREY)
    x = np.linspace(120, 1800, 420)
    u = (x - 120) / 1680
    # chances of the three kinds along the way: a drawing, not to scale
    p1 = 1 - 0.80 * np.sin(u * 4.6) ** 2
    p2 = (1 - p1) * (0.5 + 0.45 * np.sin(u * 9.2 + 0.6))
    p3 = 1 - p1 - p2
    tones = (AQUA, (0.75, 0.55, 1.0), (0.45, 1.0, 0.65))
    for p, tone in zip((p1, p2, p3), tones):
        S.lines([np.c_[x, 780 - p * 270]], tone, 3, 0.9 * k, bub=0.6, cell=9, shown=k)
    at = 0.04 + 0.92 * clamp(c.q("x_neutrino|1", 1.6) / 8.4)
    i = int(at * 419)
    mixd = p1[i] * np.array(tones[0]) + p2[i] * np.array(tones[1]) + p3[i] * np.array(tones[2])
    best = int(np.argmax((p1[i], p2[i], p3[i])))
    S.glyph(x[i], 330, 96, 2, tuple(mixd), c.t, 2.4, k)
    S.math(x[i], 330, (r"\nu_\mu", r"\nu_e", r"\nu_\tau")[best], 66, (1, 1, 1), k)
    S.lines([np.array([[x[i], 440], [x[i], 780]])], GREY, 1.6, 0.6 * k, bub=0.8, cell=8)
    for j, (en, tone) in enumerate((("muon type 缪子型", tones[0]), ("electron type 电子型", tones[1]), ("tau type 陶子型", tones[2]))):
        S.text(420 + 440 * j, 850, en, 25, "sans", tone, k, "l")
        S.beads(np.array([[398 + 440 * j, 842]]), 10, tone, k)


def leftover(S, c):
    """Matter meets antimatter. Nearly everything goes."""
    r = np.random.default_rng(99)
    n = 1500
    S.camera((0, 0, 4.4), (0, 0, 0), 40, 4.4, 0.002, shift=(0, 0.04))
    p = np.c_[r.uniform(-2.7, 2.7, n), r.uniform(-1.35, 1.35, n), r.uniform(-1.2, 0.8, n)]
    d = sphere(n, 12) * 0.16
    meet = np.sort(r.uniform(0.2, 3.6, n))
    q = c.q("x_anti|1", -0.2) - meet
    born = ease(c.u / 1.4)
    near = np.clip(-q / 1.3, 0, 1)[:, None]
    alive = (q < 0).astype("f4")
    swirl = 0.05 * np.sin(c.t * 1.3 + d * 60)
    S.beads(p + d * near + swirl, 0.026, CORAL, 0.95 * born * alive)
    S.beads(p - d * near + swirl, 0.026, AQUA, 0.95 * born * alive)
    S.beads(p, 0.05 + 0.10 * np.clip(q, 0, 1), (1, 0.85, 0.5), np.where(q > 0, 1.3 * np.exp(-np.clip(q, 0, 9) * 4), 0))
    k = ease(c.q("x_anti|2", -0.3) / 0.8)
    one = np.array([0.10, 0.05, 0.4])
    S.beads(sphere(300, 1) * 0.10 + one, 0.012, CORAL, 1.2 * max(k, 0.0))
    S.beads(one[None], 0.13, CORAL, 1.5 * k)
    S.flat()
    tag(S, 96, 120, "matter 物质", "", born * (1 - k), color=CORAL, size=26)
    tag(S, 96, 166, "antimatter 反物质", "", born * (1 - k), color=AQUA, size=26)
    S.text(960, 690, "1 in 1 000 000 000", 62, "title", IVORY, ease(c.q("x_anti|2", 0.4) / 0.6), "m")
    S.text(960, 745, "everything we can see 我们能看见的一切", 28, "serif", CORAL, ease(c.q("x_anti|2", 1.2) / 0.6), "m")


DIALS = (("m_u", "2.16 MeV"), ("m_d", "4.70 MeV"), ("m_s", "92.9 MeV"), ("m_c", "1.273 GeV"), ("m_b", "4.19 GeV"), ("m_t", "172.6 GeV"), ("m_e", "0.511 MeV"),
         (r"m_\mu", "105.7 MeV"), (r"m_\tau", "1.777 GeV"), (r"\theta_{12}", "13.0°"), (r"\theta_{23}", "2.4°"), (r"\theta_{13}", "0.21°"), (r"\delta", "65°"),
         (r"g_1", "0.36"), (r"g_2", "0.65"), (r"g_3", "1.22"), (r"\theta_{QCD}", "≈ 0"), ("v", "246 GeV"), ("m_H", "125.1 GeV"))


def dials(S, c):
    """Nineteen numbers nobody can derive."""
    for i, (sym, value) in enumerate(DIALS):
        row, col = divmod(i, 7)
        many = 7 if row < 2 else 5
        x = 960 + (col - (many - 1) / 2) * 236
        y = 195 + 262 * row
        g = c.u - 0.2 - 0.11 * i
        a = ease(g / 0.4)
        loop = ringline() * 66 + (x, y)
        S.lines([loop], GREY, 2.2, 0.8 * a, shown=ease(g / 0.7))
        th = np.linspace(0.75 * math.pi, 2.25 * math.pi, 11)
        S.lines([np.array([[x + math.cos(b) * 54, y + math.sin(b) * 54], [x + math.cos(b) * 60, y + math.sin(b) * 60]]) for b in th], GREY, 1.6, 0.8 * a)
        aim = 0.75 * math.pi + 1.5 * math.pi * ((i * 0.618) % 1.0)
        shake = 1.4 * math.exp(-max(0, g) * 1.3) * math.sin(g * 9) + 0.05 * math.sin(c.t * 1.7 + i) * ease(c.q("x_numbers|1") / 0.6)
        S.lines([np.array([[x, y], [x + math.cos(aim + shake) * 52, y + math.sin(aim + shake) * 52]])], AMBER, 4, a)
        S.math(x, y + 92, sym, 34, IVORY, a)
        S.text(x, y + 140, value, 24, "mono", GREY, a, "m")


WMASS = (("LEP", 80.376, 0.033), ("D0", 80.375, 0.023), ("CDF 2022", 80.4335, 0.0094), ("LHCb 2022", 80.354, 0.032), ("ATLAS 2024", 80.3665, 0.0159), ("CMS 2026", 80.3602, 0.0099))


def cracks(S, c):
    """Measured masses of the W against the theory's own figure."""
    place = lambda v: 700 + (v - 80.31) / 0.145 * 1000
    a = ease(c.u / 0.8)
    x0, x1 = place(80.351), place(80.363)
    S.lines([np.array([[x, 120], [x, 800]]) for x in np.arange(x0, x1 + 1, 5)], AMBER, 5, 0.13 * a, bub=0.5, cell=10, shown=ease(c.u / 1.2))
    tag(S, (x0 + x1) / 2, 846, "Standard Model 80.357 ± 0.006 GeV", "标准模型的预言", a, "m", size=21, color=AMBER)
    tag(S, 150, 120, "MASS OF THE W", "W的质量", a)
    for i, (name, v, e) in enumerate(WMASS):
        odd = name.startswith("CDF")
        g = c.q("x_cracks|1", 0.4) if odd else c.q("x_cracks|2", 0.2 + 0.5 * (i - 3)) if i > 2 else c.u - 0.8 - 0.3 * i
        k = ease(g / 0.5)
        y = 220 + 100 * i
        tone = CORAL if odd else IVORY
        S.text(540, y + 10, name, 30, "mono", tone, k, "r")
        S.lines([np.array([[place(v - e), y], [place(v + e), y]])] + [np.array([[place(v + s * e), y - 11], [place(v + s * e), y + 11]]) for s in (-1, 1)], tone, 3, k, shown=ease(g / 0.7))
        S.beads(np.array([[place(v), y]]), 13, tone, 1.4 * k)


# ------------------------------------------------------------------ 8 credit


def credit(S, c):
    """The table far off, over the field it describes."""
    turn = 0.3 + 0.03 * c.u
    S.camera((5.0 * math.sin(turn), 1.35, 5.0 * math.cos(turn)), (0, 0.15, 0), 40, 5.0, 0.004)
    S.sheet(4.4, 300, time=c.t, calm=0.9, low=(0.04, 0.10, 0.14), high=(0.25, 0.75, 0.9), dot_px=0.011, alpha=ease(c.u / 1.4), level=-0.75,
            packets=[(0.0, 0.0, 0.26 * ease(c.u / 1.0) * math.exp(-c.u * 0.12), 0.85 * c.u)], forms=[(6.0, 0, 1.2, 1.0)])
    S.flat()
    S.text(960, 330, "The Standard Model", 92, "title", IVORY, ease((c.u - 0.4) / 0.8), "m", out((c.u - 0.4) / 1.6))
    S.text(960, 400, "标准模型", 40, "han", AMBER, ease((c.u - 0.9) / 0.8), "m", spacing=16)
    a = ease((c.u - 1.4) / 0.8)
    S.text(960, 500, "Uio and Claude", 34, "serif", IVORY, a, "m")
    for i, row in enumerate(("Collisions: CMS open data, CC0. Masses: Particle Data Group, 2026.", "Photographs: Wikimedia Commons. Full list and licences in CREDITS.md.")):
        S.text(960, 780 + 34 * i, row, 22, "mono", IVORY, ease((c.u - 2.0) / 0.8) * 0.8, "m", shade=8)
