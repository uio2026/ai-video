"""Pieces shared by many shots: particles, plates, labels, bubble tracks and the table."""

import math
from functools import lru_cache

import numpy as np

from physics import LIT, PARTICLES
from stage import AMBER, AQUA, CORAL, GREY, IVORY, ROSE, clamp, ease, mix, out
from timeline import when

TINT = {"quark": CORAL, "lepton": AQUA, "neutrino": AQUA, "carrier": AMBER, "higgs": ROSE}
KIND = {"quark": 0, "lepton": 1, "neutrino": 2, "carrier": 3, "higgs": 4}


class Now:
    """The moment being drawn: t in the film, u since the shot began, d its length."""

    def __init__(self, t, t0, t1):
        self.t, self.u, self.d, self.t0, self.t1 = t, t - t0, t1 - t0, t0, t1

    def q(self, spot, shift=0.0):
        """Seconds since a word was spoken."""
        return self.t - when(spot, shift)

    @property
    def k(self):
        return clamp(self.u / self.d)


def tint(name):
    return TINT[PARTICLES[name][3]]


def rings(name):
    """Heavier particles ripple more finely."""
    mass = PARTICLES[name][4]
    return 2.2 if mass is None else 2.2 + 0.30 * math.log2(mass / 0.5)


def particle(S, c, name, x, y, r, alpha=1.0, lit=1.0, age=9.0, letter=True, anti=False):
    sym, _, _, family = PARTICLES[name][:4]
    tone = tint(name)
    S.glyph(x, y, r, KIND[family], tone, c.t, rings(name), alpha, lit, phase=hash(name) % 7 if family != "carrier" else 1.0)
    if 0 <= age < 1.6:  # a ring runs outward when the particle appears
        a = np.linspace(0, 2 * math.pi, 97)
        ring = np.c_[np.cos(a), np.sin(a)]
        for k in range(3):
            g = age - 0.12 * k
            if g > 0:
                S.lines(ring * r * (1 + 1.5 * out(g / 1.5)) + (x, y), tone, 2.2, 0.8 * alpha * (1 - out(g / 1.5, 2)), bub=0.7, cell=7)
    if letter:
        S.math(x, y, rf"\bar{{{sym}}}" if anti else sym, max(12, round(r * 0.86)), (1, 1, 1), alpha * mix(0.4, 1, lit), gain=1.25)


def tag(S, x, y, en, zh="", alpha=1.0, anchor="l", size=23, color=IVORY, wipe=1.0):
    """A small bilingual note: English in monospace, Chinese below."""
    size = round(size * 1.18)
    S.text(x, y, en, size, "mono", color, alpha, anchor, wipe, shade=7)
    if zh:
        S.text(x, y + round(size * 1.38), zh, round(size * 0.96), "hansans", color, alpha * 0.72, anchor, wipe, shade=7)


def plate(S, c, name, box, en="", zh="", a=(0.5, 0.5, 1.0), b=None, alpha=1.0, below=True, u=None, **kw):
    """A photograph with its note underneath."""
    got = S.photo(name, box, a, b, c.k if u is None else u, alpha, time=c.t, **kw)
    if en:
        x, y = box[0] + 2, box[1] + box[3] + 34
        if not below:
            x, y = box[0] + 34, box[1] + box[3] - 60
        tag(S, x, y, en, zh, alpha, size=21)
    return got


def card(S, c, name, x, y, r=150, age=None, alpha=1.0, year=True, wide=0):
    """A particle beside its vital statistics."""
    age = c.q(*LIT[name]) if age is None else age
    a = alpha * ease(age / 0.5)
    if a <= 0:
        return
    sym, en, zh, family, _, mass, charge, spin, first, *_ = PARTICLES[name]
    particle(S, c, name, x, y, r * (0.86 + 0.14 * out(age / 0.9)), a, 1.0, age)
    tx = x + r * 1.32 + wide
    k = r / 150
    S.text(tx, y - 62 * k, en, round(64 * k), "title", IVORY, a, "l", out(age / 0.9), shade=8)
    S.text(tx, y - 10 * k, zh, round(30 * k), "han", tint(name), a, "l", out((age - 0.2) / 0.8), shade=7)
    rows = [("mass 质量", mass), ("charge 电荷", charge), ("spin 自旋", spin)] + ([("found 发现", first)] if year else [])
    for i, (what, value) in enumerate(rows):
        g = ease((age - 0.5 - 0.16 * i) / 0.4) * a
        S.text(tx, y + (44 + 40 * i) * k, what, max(20, round(24 * k)), "mono", GREY, g, "l", shade=7)
        S.text(tx + max(170, 215 * k), y + (44 + 40 * i) * k, value, max(20, round(25 * k)), "mono", IVORY, g, "l", shade=7)


CELL = {0: 470, 1: 685, 2: 900, 3: 1185, 4: 1450}


def cell(name):
    col, row = PARTICLES[name][9:11]
    return CELL[col], 168 + row * 192


def table(S, c, lit, alpha=1.0, age=None, strong=None):
    """All seventeen. lit: name to brightness 0..1. age: name to seconds since it was lit. strong: names kept bright."""
    for name in PARTICLES:
        x, y = cell(name)
        on = lit.get(name, 0.0)
        a = alpha * (1.0 if strong is None or name in strong else 0.22)
        particle(S, c, name, x, y, 58, a, on, (age or {}).get(name, 9.0), letter=on > 0.02)
        if on > 0.02:
            S.text(x, y + 86, PARTICLES[name][1], 21, "sans", IVORY, a * on)
            S.text(x, y + 111, f"{PARTICLES[name][2]}  {PARTICLES[name][5]}", 18, "sans", tint(name), a * on * 0.9)


@lru_cache(None)
def curls(seed, n=26, w=1920, h=1080):
    """Invented chamber tracks: long straight ones and electrons winding inward."""
    r = np.random.default_rng(seed)
    paths = []
    for i in range(n):
        if i % 3:
            p = np.array([r.uniform(0.05, 0.95) * w, r.uniform(0.05, 0.95) * h])
            a, bend, turn = r.uniform(0, 6.28), r.uniform(60, 230), r.choice([-1, 1])
            steps = 420
            th = np.linspace(0, r.uniform(5, 17), steps)
            rad = bend * np.exp(-th * r.uniform(0.07, 0.16))
            d = np.stack([np.cos(a + turn * th), np.sin(a + turn * th)], 1) * (rad * np.gradient(th))[:, None]
            paths.append(p + np.cumsum(d, 0))
        else:
            y0, y1 = r.uniform(-0.1, 1.1, 2) * h
            s = np.linspace(0, 1, 80)
            paths.append(np.c_[s * (w + 200) - 100, mix(y0, y1, s) + r.uniform(-90, 90) * 4 * s * (1 - s)])
    return paths, r.uniform(0, 1, n), r.uniform(0.35, 1, n)


def chamber(S, c, seed, grow, alpha=1.0, color=IVORY, n=26, width=2.0):
    """The invented tracks, appearing one after another. grow: seconds since the first."""
    paths, start, bright = curls(seed, n)
    S.lines(paths, color, width, alpha * bright, bub=0.9, cell=7.5, shown=[out((grow - 1.6 * s) / 1.7, 2) for s in start])


def ringline(n=97):
    a = np.linspace(0, 2 * math.pi, n)
    return np.c_[np.cos(a), np.sin(a)]


def arrow(S, p, q, color=IVORY, width=2.2, alpha=1.0, shown=1.0, head=14, bub=0.0):
    p, q = np.array(p, "f8"), np.array(q, "f8")
    S.lines([np.linspace(p, q, 24)], color, width, alpha, bub, 7, shown)
    if shown > 0.92:
        d = (q - p) / max(1e-6, np.linalg.norm(q - p))
        n = np.array([-d[1], d[0]])
        S.lines([np.array([q - d * head + n * head * 0.55, q, q - d * head - n * head * 0.55])], color, width, alpha * clamp((shown - 0.92) / 0.08))


def wiggle(p, q, waves=9, size=13, n=220, coil=False):
    """A wavy line from p to q, or a coil for a gluon."""
    p, q = np.array(p, "f8"), np.array(q, "f8")
    s = np.linspace(0, 1, n)
    d = q - p
    long = np.linalg.norm(d)
    d, m = d / long, np.array([-d[1], d[0]]) / long
    th = s * waves * 2 * math.pi
    if coil:
        along = s * long + size * 1.1 * (np.cos(th) - 1 + 0 * s)
        return p + along[:, None] * d + (np.sin(th) * size)[:, None] * m
    return p + (s * long)[:, None] * d + (np.sin(th) * size * np.minimum(1, 8 * np.minimum(s, 1 - s)))[:, None] * m
