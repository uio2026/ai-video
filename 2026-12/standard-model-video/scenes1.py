"""Shots, first half: the collision, the title, matter, fields and the three forces."""

import math
from functools import lru_cache

import numpy as np

from parts import CELL, arrow, card, cell, chamber, particle, plate, ringline, tag, tint, wiggle
from physics import LIT, PARTICLES, event
from stage import AMBER, AQUA, BLUE, CORAL, GREEN, GREY, IVORY, RED, ROSE, clamp, ease, mix, out, pulse


def sphere(n, seed=0):
    p = np.random.default_rng(seed).normal(size=(n, 3))
    return p / np.linalg.norm(p, axis=1)[:, None]


def ball(S, at, radius, color, alpha=1.0, seed=0, n=700):
    """A ball drawn as a shell of beads, brighter at its rim."""
    S.beads(np.asarray(at) + sphere(n, seed) * radius, radius * 0.07, color, 0.55 * alpha)
    S.beads(np.array([at]), radius * 0.95, color, 0.30 * alpha)


# ------------------------------------------------------------------ the collision


@lru_cache(None)
def detector():
    """The outline of the detector: rings and rails at the radius of the tracker, calorimeters and coil."""
    a = np.linspace(0, 2 * math.pi, 73)
    loops, rails = [], []
    for r, half in ((1.24, 2.85), (1.75, 3.0), (2.95, 5.4)):
        for x in np.linspace(-half, half, 5 if r < 2 else 7):
            loops.append(np.c_[np.full(73, x), np.cos(a) * r, np.sin(a) * r])
        for b in np.linspace(0, 2 * math.pi, 13)[:-1]:
            rails.append(np.array([[-half, math.cos(b) * r, math.sin(b) * r], [half, math.cos(b) * r, math.sin(b) * r]]))
    return loops, rails


def collision(S, c, part="open"):
    """The real event, drawn from the record. It opens the film and closes it."""
    tracks, electrons, towers, vertices = event()
    if part == "open":
        hit = c.q("o_when|2", 1.0)
        four, know, late = ease(c.q("o_four", 0.1) / 1.2), 0.0, ease(c.q("o_theory", 0.5) / 4)
        turn, near = 0.55 + 0.030 * c.t, 7.6 - 1.4 * ease((c.t - 8) / 22)
    else:
        hit = 60.0
        four, know, late = ease(c.q("e_four", -0.2) / 1.2), 1.0, 0.0
        turn, near = 1.95 + 0.026 * c.u, 7.9 - 0.9 * ease(c.q("e_four", -1) / 14)
    aim = (-0.35 if know else 0.0, 0, 0)
    eye = np.array([near * math.sin(turn), 1.25 + 0.4 * math.sin(c.u * 0.07), near * math.cos(turn)])
    S.camera(eye, aim, 42, near, 0.0016, shift=(-0.16, 0.13) if know else (0.0, 0.05))
    loops, rails = detector()
    seen = ease(c.u / 4) if part == "open" else 1.0
    S.lines(loops, (0.35, 0.48, 0.58), 0.008, 0.20 * seen, shown=seen)
    S.lines(rails, (0.35, 0.48, 0.58), 0.006, 0.13 * seen)
    if hit < 0.2:  # two bunches of protons come in along the beam
        r = np.random.default_rng(7)
        n = 900
        p = np.c_[r.normal(0, 0.30, n), r.normal(0, 0.018, n), r.normal(0, 0.018, n)]
        for side in (-1, 1):
            q = p.copy()
            q[:, 0] = q[:, 0] * side - side * 1.25 * hit
            S.beads(q, 0.010, AMBER, 0.55 * ease((c.u - 1.0) / 2.5))
    names = []
    if hit > 0:
        flash = math.exp(-hit * 2.2) if part == "open" else 0.0
        S.beads(np.zeros((1, 3)), 0.5 * (0.5 + flash), (1, 0.92, 0.75), 2.6 * flash)
        grow = out(hit / 2.6, 2)
        dim = mix(1.0, 0.16, four) * (1 - 0.35 * late)
        tone = np.array([mix(np.array(IVORY), np.array(AMBER), 0.05 * ((i * 37) % 11)) for i in range(len(tracks))])
        S.lines(list(tracks), tone, 0.0085, 0.75 * dim, bub=0.65, cell=0.030, shown=grow)
        S.beads(vertices, 0.022, (1, 1, 0.95), 1.1 * ease(hit) * mix(1, 0.5, four))
        reach = out((hit - 0.8) / 1.6)
        S.lines([np.array([a, a + (b - a) * reach]) for (a, b), _, _ in towers], [AQUA if em else CORAL for *_, em in towers],
                0.030, 0.30 * dim * ease((hit - 0.7) / 1.0))
        for i, (path, charge, pt) in enumerate(electrons):
            on = ease(c.q("e_four", -0.2 - 0.18 * i) / 0.8) if know else four
            tone = np.array(AQUA)
            if know:
                tone = mix(tone, np.array(AMBER if i < 2 else ROSE), ease(c.q("e_four|1" if i < 2 else "e_four|2") / 0.8))
            S.lines([path], tone, 0.022, 1.5 * on, bub=0.5, cell=0.045)
            tip = path[-1] / np.linalg.norm(path[-1])
            S.lines([np.array([path[-1], path[-1] + tip * (0.35 + 0.02 * pt)])], tone, 0.075, 0.9 * on)
            names.append((S.project(path[-1] + tip * (0.62 + 0.02 * pt))[0], charge, on))
    ring = c.q("e_may|2", 0.8) if know else -1
    if ring > 0:  # the field rings once
        a = np.linspace(0, 2 * math.pi, 121)
        for k in range(5):
            g = ring - 0.45 * k
            if g > 0:
                S.lines([np.c_[np.cos(a) * 1.35 * g, 0 * a, np.sin(a) * 1.35 * g]], ROSE, 0.018, 0.9 * math.exp(-g * 0.42) * ease(g * 2), bub=0.8, cell=0.05)
    S.flat()
    if know:
        for (x, y), charge, on in names:
            S.math(clamp(x, 90, 1830), clamp(y, 90, 900), "e^+" if charge > 0 else "e^-", 46, (1, 1, 1), on)
        x, gone = 1830, 1 - ease(c.q("e_may|2") / 2)
        for spot, y, big, small, tone in (("e_four|1", 150, "93.7 GeV", "Z", AMBER), ("e_four|2", 258, "28.7 GeV", "Z*", ROSE)):
            a = ease(c.q(spot, 0.5) / 0.7) * gone
            S.text(x, y, big, 54, "title", tone, a, "r")
            S.text(x, y + 34, "e+ e−   " + small, 26, "mono", tone, a * 0.8, "r")
        a = ease(c.q("e_sum", 0.3) / 0.8) * gone
        S.lines([np.array([[x - 330, 322], [x, 322]])], IVORY, 1.6, a * 0.7)
        S.text(x, 398, "125.2 GeV", 74, "title", IVORY, a, "r", out(c.q("e_sum", 0.9) / 1.0))
        return
    a = ease((c.t - 1.2) / 1.0) * (1 - ease(c.q("o_theory", 4) / 2))
    for i, row in enumerate(("CMS DETECTOR, CERN", "RUN 202299   EVENT 421267699", "2012-09-06   12:45:27 CEST", "100 m BELOW CESSY, FRANCE")):
        S.text(96, 108 + 38 * i, row, 26, "mono", IVORY, a * 0.9, "l", out((c.t - 1.4 - 0.35 * i) / 0.9), shade=7)
    g = c.q("o_tracks|2", -0.2)
    if g > 0:
        b = ease(g / 0.5) * (1 - ease(c.q("o_theory") / 1.5))
        S.text(1824, 130, str(int(168 * out(g / 1.8))), 76, "title", IVORY, b, "r")
        S.text(1824, 172, "tracks 条径迹", 26, "mono", IVORY, b * 0.7, "r")


# ------------------------------------------------------------------ title and chapters


def title(S, c):
    chamber(S, c, 5, c.u, 0.42 * (1 - 0.3 * ease(c.q("t_name") / 2)), n=34)
    x = S.w / 2
    a = ease((c.u - 0.9) / 1.2) * (1 - ease(c.q("t_name|1", -1.1) / 0.8))
    S.text(x, 520, "The Standard Model", 150, "title", IVORY, a, "m", out((c.u - 0.9) / 2.2), gain=1.1)
    S.text(x, 628, "标准模型", 62, "han", AMBER, a, "m", out((c.u - 1.7) / 1.8), spacing=26)
    S.text(x, 716, "OF PARTICLE PHYSICS", 25, "mono", IVORY, a * 0.6, "m", out((c.u - 2.2) / 1.4), spacing=9)


def blank(S, c):
    """The empty table, waiting to be filled."""
    say = c.q("t_name|1", 0.2)
    stone = ease(c.q("t_name|2", 0.6) / 0.8) * (1 - ease(c.q("t_plan") / 0.8))
    for i, name in enumerate(PARTICLES):
        x, y = cell(name)
        g = out((say - 0.07 * i) / 0.8)
        glow = pulse(c.q("t_name|1", 1.8), 0.3, 0.6, 0.6) if name in ("g", "y", "Z", "W") else 0
        particle(S, c, name, x, y, 58 * g, g * (1 - 0.9 * stone), 0.10 + 0.55 * glow, letter=False)
    if stone > 0:
        plate(S, c, "stone", (330, 90, 1260, 800), "", "", (0.48, 0.45, 1.0), (0.5, 0.46, 1.18), stone, u=clamp(c.q("t_name|2") / 4.5), mono=0.25,
              gain=0.95, feather=60)
    back = ease(c.q("t_plan") / 0.6)
    for text, x in (("MATTER 物质", CELL[1]), ("FORCES 力", CELL[3]), ("HIGGS 希格斯", CELL[4])):
        S.text(x, 76, text, 20, "mono", GREY, back, "m")


def heading(S, c, n, en, zh, photo, seed, view=((0.5, 0.5, 1.15), (0.54, 0.47, 1.32)), invert=0.0, gain=0.75):
    """A chapter opens over a real bubble-chamber photograph."""
    a = ease(c.u / 1.4)
    S.photo(photo, (0, 0, S.w, S.h), *view, u=c.k, alpha=a, mono=1.0, gain=gain, marks=1.0, time=c.t, invert=invert, tint=(0.80, 0.94, 1.0))
    chamber(S, c, seed, c.u - 0.3, 0.16, n=12)
    S.text(150, 470, f"{n}", 34, "mono", AMBER, ease((c.u - 0.5) / 0.6), "l", spacing=4, shade=10)
    S.text(150, 590, en, 108, "title", IVORY, ease((c.u - 0.6) / 0.7), "l", out((c.u - 0.6) / 1.6), gain=1.1, shade=14)
    S.text(154, 668, zh, 44, "han", AMBER, ease((c.u - 1.0) / 0.7), "l", out((c.u - 1.0) / 1.4), spacing=8, shade=10)


# ------------------------------------------------------------------ 1 matter


def thomson(S, c):
    plate(S, c, "thomson", (130, 130, 600, 690), "J. J. THOMSON", "J. J. 汤姆孙", (0.52, 0.42, 1.02), (0.55, 0.38, 1.14), ease(c.u / 0.8))
    # the tube: a beam between two charged plates
    a = ease((c.u - 0.7) / 1.0)
    y0, x0 = 430, 850
    s = np.linspace(0, math.pi * 2, 90)
    glass = [np.c_[1655 + np.cos(s) * 130, y0 + np.sin(s) * 215],
             np.array([[x0, y0 - 62], [1500, y0 - 62], [1568, y0 - 160]]), np.array([[x0, y0 + 62], [1500, y0 + 62], [1568, y0 + 160]]),
             np.array([[x0, y0 - 62], [x0, y0 + 62]])]
    S.lines(glass, GREY, 2.2, 0.7 * a, shown=ease((c.u - 0.7) / 1.6))
    on = ease(c.q("m_thomson|1", 0.3) / 1.4)
    for side, sign, tone in ((-1, "+", CORAL), (1, "−", AQUA)):
        S.lines([np.array([[1130, y0 + side * 40], [1370, y0 + side * 40]])], tone, 5, a * (0.25 + 0.75 * on))
        S.text(1250, y0 + side * 92 + 10, sign, 36, "mono", tone, a * on, "m")
    x = np.linspace(x0 + 16, 1774, 220)
    sag = np.where(x < 1130, 0, np.where(x < 1370, (x - 1130) ** 2 / 480, 120 + (x - 1370)))
    path = np.c_[x, y0 - sag * 0.36 * on]
    go = out((c.u - 1.4) / 1.6)
    S.lines([path], AQUA, 4, 0.40 * a, bub=0.8, cell=9, shown=go)
    r = np.random.default_rng(1)
    where = (r.uniform(0, 1, 260) + c.t * 0.55) % 1.0
    where = where[where < go]
    grid = np.linspace(0, 1, 220)
    S.beads(np.c_[np.interp(where, grid, path[:, 0]), np.interp(where, grid, path[:, 1]) + r.normal(0, 3.0, len(where))], 3.2, AQUA, 0.9 * a)
    S.beads(path[-1:], 34, AQUA, 0.8 * a * ease((c.u - 2.8) / 0.6) * (0.9 + 0.1 * math.sin(c.t * 31)))
    tag(S, 850, 590, "CATHODE RAY TUBE, 1897", "阴极射线管，1897年", a)
    b = ease(c.q("m_thomson|3", 0.1) / 0.7)
    S.text(850, 750, "1 / 1837", 92, "title", IVORY, b, "l", out(c.q("m_thomson|3", 0.1) / 1.0))
    tag(S, 852, 796, "of a hydrogen atom, the lightest there is", "最轻的原子（氢）质量的 1/1837", b, size=22)


def electron(S, c):
    card(S, c, "e", 560, 440, 220)
    tag(S, 850, 740, "size: less than 0.000 000 000 000 000 001 m", "大小：不到一百亿亿分之一米，也许为零", ease(c.q("m_electron|2", 0.3) / 0.7), color=AQUA, size=26)


@lru_cache(None)
def cloud(n=9000):
    """Points for the electrons of an atom, thicker towards the middle."""
    r = np.random.default_rng(3)
    p = sphere(n, 4)
    rad = r.gamma(3.0, 0.16, n) * mix(0.55, 1.35, np.abs(p[:, 1]) ** 0.5)
    return p * rad[:, None], r.uniform(0, 6.28, n), r.uniform(0.3, 1.3, n)


@lru_cache(None)
def nucleons(n=12):
    """Twelve balls packed together: carbon."""
    p = np.random.default_rng(12).normal(size=(n, 3))
    for _ in range(400):
        d = p[:, None] - p[None]
        far = np.linalg.norm(d, axis=-1) + np.eye(n)
        p += (d / far[..., None] * np.clip(1.0 - far, 0, None)[..., None]).sum(1) * 0.25 - p * 0.02
    return p


def atom(S, c):
    """One long fall from the whole atom to its nucleus."""
    fall = ease(c.q("m_nucleus|1", 0.4) / 6.8)
    scale = 10 ** (4.35 * fall)
    a = ease(c.u / 1.0)
    near, turn = 3.1, c.u * 0.10
    S.camera((near * math.sin(turn), 0.5, near * math.cos(turn)), (0, 0, 0), 40, near, 0.0015, shift=(0.22 * (1 - fall), 0.03))
    p, phase, speed = cloud()
    q = p * (1 + 0.05 * np.sin(c.t * speed * 1.3 + phase))[:, None] * scale
    q = q[np.linalg.norm(q, axis=1) < 9]
    S.beads(q, 0.010 * min(3, scale**0.3), AQUA, 0.42 * a * (1 - ease((fall - 0.28) / 0.35)))
    size = 10 ** (4.35 * (fall - 1))  # the nucleus on the same scale
    S.beads(np.zeros((1, 3)), max(0.012, size), (1, 0.75, 0.5), 0.8 * a * (1 - 0.8 * ease((fall - 0.8) / 0.2)))
    if fall > 0.75:
        for i, q in enumerate(nucleons() * size * 0.52):
            jig = 0.015 * size * np.sin(c.t * (2 + 0.3 * i) + np.arange(3) * 2 + i)
            ball(S, q + jig, size * 0.25, CORAL if i % 2 else (0.75, 0.80, 0.86), 0.9 * ease((fall - 0.75) / 0.2), i, 420)
    S.flat()
    plate(S, c, "rutherford", (110, 130, 500, 640), "ERNEST RUTHERFORD", "欧内斯特·卢瑟福", (0.5, 0.42, 1.0), (0.5, 0.36, 1.12),
          a * (1 - ease(c.q("m_nucleus|1", 0.2) / 1.0)), u=clamp(c.u / 6))
    b = ease(c.q("m_nucleus|1", 0.6) / 0.6)
    S.text(1760, 170, "10", 70, "title", IVORY, b, "r")
    S.text(1764, 136, f"{-10 - 4.35 * fall:.1f}".replace("-", "−"), 34, "title", IVORY, b, "l")
    S.text(1820, 214, "metres 米", 22, "mono", GREY, b, "r")
    tag(S, 1190, 820, "atom 原子", "", b * (1 - ease((fall - 0.25) / 0.1)), color=AQUA)
    n = ease((fall - 0.94) / 0.05)
    S.beads(np.array([[1330, 338], [1330, 418]]), 11, [CORAL, (0.75, 0.80, 0.86)], n)
    tag(S, 1360, 346, "proton 质子", "", n, color=CORAL, size=26)
    tag(S, 1360, 426, "neutron 中子", "", n, size=26)


def slac(S, c):
    S.photo("slac", (0, 190, 1920, 600), (0.22, 0.60, 1.7), (0.78, 0.40, 1.7), c.k, ease(c.u / 0.8), gain=0.85, mono=0.8, feather=20, time=c.t)
    tag(S, 96, 120, "STANFORD LINEAR ACCELERATOR", "斯坦福直线加速器，全长三公里", ease((c.u - 0.4) / 0.6))


def three(c, r=0.5, seed=0, speed=1.0):
    """Places of three quarks wandering inside a ball."""
    t = c.t * speed + seed * 9
    q = np.array([[math.sin(t * (1.1 + 0.13 * i) + i * 2.1), math.cos(t * (0.9 + 0.17 * i) + i * 2.4), math.sin(t * 0.7 + i * 1.7 + 1)] for i in range(3)])
    ring = np.array([[math.cos(i * 2.094 + t * 0.35), math.sin(i * 2.094 + t * 0.35), 0] for i in range(3)])
    return (ring * 0.85 + q * 0.28) * r


def scatter(S, c):
    """Electrons fired at a proton. Most pass. A few are thrown aside by something small inside."""
    S.camera((0, 0.0, 4.2), (0, 0, 0), 40, 4.2, 0.0, shift=(0, 0.06))
    quarks = three(c, 0.42, speed=0.6)
    S.beads(sphere(2200, 5) * 0.86, 0.010, (0.8, 0.6, 0.5), 0.40)
    S.beads(quarks, 0.075, CORAL, 0.25 + 1.2 * ease(c.q("m_slac|2", 0.5) / 1.5))
    start = np.random.default_rng(11).uniform(0, 1.9, 46)
    s = np.linspace(0, 1, 30)[:, None]
    for i, begin in enumerate(start):
        age, turn = (c.u + begin) % 1.9, int((c.u + begin) // 1.9)
        r = np.random.default_rng(i * 97 + turn)
        hard = i % 9 == 0
        bend = r.choice([-1, 1]) * r.uniform(1.4, 2.7) if hard else r.normal(0, 0.05)
        # a quark drifts, so a struck one is remembered where it stood at the hit
        hit = quarks[i % 3] if hard else np.array([r.uniform(-0.3, 0.3), r.uniform(-0.85, 0.85), r.uniform(-0.3, 0.3)])
        before = np.array([-3.4, hit[1], hit[2]]) * (1 - s) + hit * s
        path = np.r_[before, hit + np.array([math.cos(bend), math.sin(bend), 0.0]) * s * 3.4]
        S.lines([path], AQUA, 0.012 if hard else 0.008, (1.5 if hard else 0.42) * (1 - ease((age - 1.1) / 0.8)), bub=0.7, cell=0.05, shown=clamp(age / 0.9))
        if hard and age > 0.42:
            S.beads(hit[None], 0.16, (1, 0.9, 0.8), 1.8 * math.exp(-(age - 0.42) * 6))
    S.flat()
    tag(S, 96, 120, "electrons 电子", "", ease(c.u / 0.6), color=AQUA, size=26)
    tag(S, 1824, 120, "proton 质子", "", ease(c.u / 0.6), "r", color=CORAL, size=26)


def quarkname(S, c):
    plate(S, c, "gellmann", (150, 130, 660, 660), "MURRAY GELL-MANN, 1965", "默里·盖尔曼，1965年", (0.46, 0.42, 1.0), (0.44, 0.36, 1.15), ease(c.u / 0.8))
    q = c.q("m_quarks|1", 0.5)
    b = ease((c.u - 0.9) / 0.7) * (1 - ease((q + 0.4) / 0.4))
    S.text(930, 430, "1964", 150, "title", IVORY, b, "l", out((c.u - 0.9) / 1.1))
    S.text(936, 510, "Gell-Mann, Zweig  盖尔曼，茨威格", 40, "serif", IVORY, ease((c.u - 1.6) / 0.7) * b, "l")
    S.text(930, 450, "quark", 150, "title", CORAL, ease(q / 0.7), "l", out(q / 1.1))
    S.text(936, 525, "夸克", 46, "han", IVORY, ease(q / 0.7), "l")
    tag(S, 936, 620, "after a line in Joyce's “Finnegans Wake”", "取自乔伊斯《芬尼根的守灵夜》中的一行", ease((q - 0.7) / 0.7), size=23)


def recipe(S, c):
    """Proton and neutron, each from three quarks, with their charges added up."""
    for side, (kind, quarks) in enumerate((("proton 质子", "uud"), ("neutron 中子", "udd"))):
        x, y, r = (560, 1360)[side], 400, 235
        show = c.q("m_two|1", 1.9) if side == 0 else c.q("m_two|2", 1.5)
        a = ease((show + 0.6) / 0.7)
        S.beads(sphere(1500, 8 + side)[:, :2] * r + (x, y), 2.6, CORAL if side == 0 else (0.75, 0.8, 0.86), 0.40 * a)
        S.text(x, y + r + 58, kind, 34, "serif", IVORY, a, "m")
        spots = three(c, r * 0.52, side + 1, 0.5)[:, :2]
        for i, name in enumerate(quarks):
            lit = c.q(*LIT[name]) - (0.3 if i == 1 else 0) if side == 0 else show - 0.35 * i
            place = np.array([x, y]) + spots[i]
            if side == 0:  # on first mention they wait in the middle, then go to their places
                wait = np.array([960 + (-80 if name == "u" else 80), 400 + (110 if i == 1 else 0)])
                place = mix(wait, place, ease((show + 0.4) / 0.9))
            particle(S, c, name, *place, 66, ease(lit / 0.5), 1.0, 9.0 if side == 0 and i == 1 else lit)
        q = c.q("m_charge|2", 0.2 + 1.2 * side)
        S.math(x, 800, r"\frac{2}{3}+\frac{2}{3}-\frac{1}{3}=1" if side == 0 else r"\frac{2}{3}-\frac{1}{3}-\frac{1}{3}=0", 50, IVORY, ease(q / 0.6), wipe=out(q / 0.9))
    for tex, spot, x in ((r"u:\ +\frac{2}{3}", "m_charge", 760), (r"d:\ -\frac{1}{3}", "m_charge|1", 1020)):
        S.math(x, 800, tex, 50, CORAL, ease(c.q(spot, 0.5) / 0.5) * (1 - ease(c.q("m_charge|2") / 0.4)), "l")


def pauli(S, c):
    S.photo("solvay", (0, 0, S.w, S.h), (0.52, 0.50, 1.0), (0.700, 0.435, 3.0), ease(c.u / 5.0), ease(c.u / 0.8), gain=0.52, time=c.t)
    tag(S, 96, 110, "WOLFGANG PAULI, SOLVAY CONFERENCE, 1927", "沃尔夫冈·泡利，1927年索尔维会议", ease((c.u - 2.0) / 0.7))


def spectrum(S, c):
    """What beta decay should look like and what it does look like."""
    x0, x1, y0 = 420, 1500, 720
    a = ease(c.u / 0.6)
    arrow(S, (x0, y0), (x1 + 60, y0), GREY, 2, a, ease(c.u / 0.9))
    arrow(S, (x0, y0), (x0, 190), GREY, 2, a, ease(c.u / 0.9))
    tag(S, x1 + 60, y0 + 42, "energy of the electron", "电子的能量", a, "r", size=21)
    tag(S, x0 + 24, 210, "how often", "出现的次数", a, size=21)
    e = np.linspace(0, 1, 160)
    hump = np.sqrt(e * (e + 0.6)) * (e + 0.3) * (1 - e) ** 2
    hump /= hump.max()
    g = ease((c.u - 0.8) / 0.8)
    S.lines([np.array([[x1 - 60, y0], [x1 - 60, 240]])], AMBER, 4, g, bub=0.6, cell=9, shown=g)
    tag(S, x1 - 84, 262, "expected", "预期", g, "r", color=AMBER, size=23)
    s = out((c.u - 2.0) / 1.6, 2)
    S.lines([np.c_[x0 + e * (x1 - 60 - x0), y0 - hump * 370]], AQUA, 4, 1, bub=0.75, cell=9, shown=s)
    r = np.random.default_rng(2)
    n = int(2600 * s)
    pick = np.interp(r.uniform(0, 1, 2600), np.cumsum(hump) / hump.sum(), e)[:n]
    up = r.uniform(0, 1, 2600)[:n] * np.interp(pick, e, hump)
    S.beads(np.c_[x0 + pick * (x1 - 60 - x0), y0 - up * 370], 2.4, AQUA, 0.5)
    tag(S, x0 + 560, 330, "measured", "实测", ease((c.u - 2.6) / 0.6), color=AQUA, size=23)
    b = ease(c.q("m_pauli|1", 2.2) / 0.7)
    S.text(960, 128, "Where did the rest go?  其余的能量去哪了？", 42, "serif", IVORY, b, "m")


def neutrino(S, c):
    card(S, c, "ne", 330, 430, 165)
    a = ease(c.q("m_neutrino|1", 0.2) / 0.8)
    plate(S, c, "reines", (1310, 130, 480, 640), "COWAN AND REINES, 1956", "考恩与莱因斯，1956年", (0.5, 0.35, 1.0), (0.5, 0.30, 1.15), a, u=clamp(c.q("m_neutrino|1") / 5))


def sunrain(S, c, weak=False):
    """Neutrinos leaving the Sun."""
    S.photo("sun", (-140, -40, 1270, 1130), (0.5, 0.5, 1.0), (0.5, 0.5, 1.06), c.k, ease(c.u / 0.9), mono=1.0, gain=2.6, marks=0, time=c.t, feather=90, tint=(1.0, 0.52, 0.16), light=1.0)
    r = np.random.default_rng(6)
    n = 1500
    a = r.uniform(-0.62, 0.62, n)
    d = np.c_[np.cos(a), np.sin(a)]
    run = ((r.uniform(0, 1, n) + c.t * r.uniform(0.24, 0.34, n)) % 1.0) * 1900
    head = np.array([495, 525]) + d * (r.uniform(0, 330, n) + run)[:, None]
    fade = ease(c.u / 1.2) * np.clip(run / 200, 0, 1)
    if weak:
        S.beads(head, 2.2, (1, 0.85, 0.6), 0.5 * fade)
        S.math(1500, 350, r"p\;\rightarrow\;n+e^{+}+\nu_e", 68, IVORY, ease((c.u - 0.8) / 0.7), wipe=out((c.u - 0.8) / 1.0), gain=1.1)
        tag(S, 1500, 440, "the first step of sunlight", "阳光的第一步", ease((c.u - 1.4) / 0.6), "m", size=25, color=AMBER)
        return
    S.lines([np.array([h - v * 46, h]) for h, v in zip(head[:900], d[:900])], AQUA, 1.5, 0.45 * fade[:900])
    k = ease((c.u - 0.9) / 0.8)
    x, y, w = 1480, 360, 190  # one square centimetre
    S.lines([np.array([[x, y], [x + w, y], [x + w, y + w], [x, y + w], [x, y]])], IVORY, 2.6, k, shown=k)
    S.text(x + w / 2, y + w + 46, "1 cm²", 26, "mono", IVORY, k, "m")
    S.text(x + w / 2, y - 92, "65 000 000 000", 48, "title", IVORY, ease((c.u - 1.3) / 0.8), "m", out((c.u - 1.3) / 1.1))
    S.text(x + w / 2, y - 46, "every second 每秒", 22, "mono", AQUA, ease((c.u - 1.7) / 0.8), "m")


def four(S, c):
    use = ease(c.q("m_four|2") / 0.9)
    for i, name in enumerate(("e", "ne", "u", "d")):
        x, g = 420 + 360 * i, c.q("m_four", 0.55 * i - 0.1)
        a = ease(g / 0.4) * (1 - (0.80 * use if name == "ne" else 0))
        particle(S, c, name, x, 400, 125 * mix(0.8, 1, out(g / 0.7)), a)
        S.text(x, 600, PARTICLES[name][1], 36, "serif", IVORY, a, "m")
        S.text(x, 646, PARTICLES[name][2], 26, "hansans", tint(name), a * 0.8, "m")


# ------------------------------------------------------------------ 2 fields


def box(S, c):
    """Tiny balls in a box, which give way to a field."""
    melt = ease(c.q("f_balls|1", 0.5) / 2.0)
    turn = 0.5 + c.u * 0.10
    S.camera((5.9 * math.sin(turn), 1.7, 5.9 * math.cos(turn)), (0, -0.05, 0), 36, 5.9, 0.001, shift=(0, 0.12))
    e = 1.15
    edges = [np.array([[x, y, -e], [x, y, e]]) for x in (-e, e) for y in (-e, e)]
    edges += [np.array([[x, -e, z], [x, e, z]]) for x in (-e, e) for z in (-e, e)]
    edges += [np.array([[-e, y, z], [e, y, z]]) for y in (-e, e) for z in (-e, e)]
    S.lines(edges, GREY, 0.010, 0.7 * (1 - melt), shown=ease(c.u / 1.2))
    r = np.random.default_rng(21)
    n = 34
    bounce = lambda x: 2 * np.abs(2 * (x / 2 - np.floor(x / 2 + 0.5))) - 1
    p = np.stack([bounce(r.uniform(0, 2, n) + c.t * r.uniform(-0.5, 0.5, n)) for _ in range(3)], 1) * (e - 0.12)
    tone = np.array([(CORAL, AQUA, IVORY)[i % 3] for i in range(n)])
    S.beads((p[:, None] + sphere(220, 3)[None] * 0.11).reshape(-1, 3), 0.008, np.repeat(tone, 220, 0), 0.6 * (1 - melt))
    S.beads(p, 0.09, tone, 0.6 * (1 - melt))
    S.sheet(3.4, time=c.t, calm=0.8, alpha=melt, level=-0.5, low=(0.04, 0.11, 0.15))


def field(S, c):
    """The electron field: first calm, then with one ripple, then with others just like it."""
    turn = 0.35 + 0.035 * c.u
    near = 5.2 - 0.7 * ease(c.q("f_ripple", -1) / 8)
    S.camera((near * math.sin(turn), 1.85, near * math.cos(turn)), (0, -0.1, 0), 40, near * 1.05, 0.0035)
    one, two, more = ease(c.q("f_ripple|1") / 1.6), ease(c.q("f_same", 0.2) / 1.4), ease(c.q("f_same|1", 0.2) / 1.2)
    place = [(mix(-1.5 + 0.16 * c.q("f_ripple|1"), -1.15, two), 0.15), (1.15, 0.15), (0.0, -1.5)]
    grow = [one, two, more]
    S.sheet(4.2, 300, time=c.t, calm=0.85 - 0.45 * one, packets=[(x, y, 0.34 * g, c.t * 5.5) for (x, y), g in zip(place, grow)],
            forms=[(9.0, 0.0, 5.0, 0.0)] * 3, low=(0.035, 0.10, 0.14), high=AQUA, dot_px=0.011, alpha=ease(c.u / 1.0))
    tips = S.project(np.array([[x, 0.55, y] for x, y in place]))
    S.flat()
    for (x, y), g in zip(tips, grow):
        S.math(x, y - 20, "e^-", 46, (1, 1, 1), g)
    tag(S, 96, 120, "THE ELECTRON FIELD", "电子场", ease(c.q("f_ripple", -0.2) / 0.8), color=AQUA)
    q = c.q("f_marry", 0.4)
    a = ease(q / 0.6) * (1 - ease(c.q("f_marry|2") / 0.8))
    S.text(960, 170, "quantum mechanics + relativity = quantum field theory", 38, "serif", IVORY, a, "m", out(q / 2.0))
    S.text(960, 226, "量子力学 + 相对论 = 量子场论", 27, "hansans", AMBER, a * 0.9, "m", out(q / 2.0))


def dirac(S, c):
    plate(S, c, "solvay", (130, 110, 740, 690), "PAUL DIRAC, 1927", "保罗·狄拉克，1927年索尔维会议", (0.50, 0.52, 1.9), (0.481, 0.515, 5.2), ease(c.u / 0.8), u=ease(c.u / 4.5))
    a = ease((c.u - 1.4) / 0.8)
    S.math(1370, 340, r"(i\gamma^\mu\partial_\mu - m)\,\psi = 0", 78, IVORY, a, wipe=out((c.u - 1.4) / 1.6), gain=1.3)
    b = c.q("f_dirac|1", 0.6)
    S.math(1260, 560, r"e^-", 92, AQUA, ease(b / 0.6), gain=1.2)
    S.math(1480, 560, r"?", 92, CORAL, ease((b - 0.8) / 0.6), wipe=out((b - 0.8) / 0.8), gain=1.2)


POSITRON = np.array([(540, 1740), (600, 1650), (705, 1490), (800, 1297), (850, 1150), (880, 1050), (902, 960), (915, 880), (919, 790), (918, 700),
                     (905, 620), (882, 548), (852, 475), (815, 405), (770, 345), (722, 290)]) / (1932, 1905)


def positron(S, c):
    x, y, w, h = S.photo("positron", (0, 0, S.w, S.h), (0.43, 0.50, 1.0), (0.45, 0.46, 1.22), ease(c.k), ease(c.u / 0.8), mono=1, gain=1.05, time=c.t, invert=1.0,
                         tint=(0.85, 0.96, 1.0))
    p = np.c_[(POSITRON[:, 0] - x) / w + 0.5, (POSITRON[:, 1] - y) / h + 0.5] * (S.w, S.h)
    s = np.linspace(0, 1, 160)
    along = lambda q: np.stack([np.interp(s, np.linspace(0, 1, len(q)), q[:, i]) for i in (0, 1)], 1)
    go = c.q("f_positron|1")
    S.lines([along(p)], CORAL, 5, 0.85 * ease(go / 0.5), bub=0.6, cell=10, shown=out(go / 2.4, 2))
    # an electron setting out the same way would have bent the other way
    q = p[:9]
    d = (q[1] - q[0]) / np.linalg.norm(q[1] - q[0])
    off = q - q[0]
    ghost = q[0] + 2 * (off @ d)[:, None] * d - off
    S.lines([along(ghost)], AQUA, 3.5, 0.7 * ease((go - 2.2) / 0.8), bub=0.95, cell=12, shown=out((go - 2.2) / 1.6, 2))
    b = ease(c.q("f_positron|2") / 0.6)
    S.math(1250, 300, "e^+", 120, CORAL, b, gain=1.3)
    tag(S, 1390, 310, "positron 正电子", "", b, color=CORAL, size=32)
    tag(S, 96, 110, "CARL ANDERSON'S CLOUD CHAMBER, 1932", "卡尔·安德森的云室照片，1932年", ease((c.u - 0.5) / 0.6))


def pairs(S, c):
    """A photon turns into an electron and a positron, which wind opposite ways in a magnetic field."""
    y, g, x = 455, c.u, 860
    S.lines([wiggle((170, y), (x, y), 15, 14)], AMBER, 3, 0.9, shown=ease(g / 1.0))
    th = np.linspace(0, 21, 700)
    r, d = 250 * np.exp(-th * 0.085), np.gradient(th)
    # start straight ahead, then curl upwards
    up = np.c_[np.cumsum(np.cos(th) * r * d), -np.cumsum(np.sin(th) * r * d)]
    go = out((g - 0.95) / 3.8, 2)
    S.lines([up + (x, y - 3), up * (1, -1) + (x, y + 3)], [AQUA, CORAL], 3.4, 1.0, bub=0.8, cell=9, shown=go)
    if g > 0.95:
        S.beads(np.array([[x, y]]), 46, (1, 0.95, 0.8), 2.0 * math.exp(-(g - 0.95) * 4))
    a = ease((g - 1.8) / 0.6)
    S.math(1185, 190, "e^-", 64, AQUA, a)
    S.math(1185, 720, "e^+", 64, CORAL, a)
    S.math(510, y - 66, r"\gamma", 54, AMBER, ease((g - 0.3) / 0.5))
    tag(S, 1230, 440, "the photon is its own antiparticle", "光子的反粒子就是它自己", ease(c.q("f_anti|1", -0.1) / 0.6), color=AMBER, size=25)


def families(S, c):
    """Matter fills its levels one by one. Force carriers crowd into the lowest."""
    boson = ease(c.q("f_boson") / 0.8)
    half = lambda y: 290 * math.sqrt(1 - (y - 150) / 620)
    for side, x in ((0, 560), (1, 1360)):
        s = np.linspace(-1, 1, 60)
        a = ease((c.u - 0.3) / 0.8) if side == 0 else boson
        S.lines([np.c_[x + s * 290, 150 + 620 * (1 - s**2)]], GREY, 2.4, 0.8 * a, bub=0.4, cell=8, shown=ease((c.u - 0.2) / 1.4) if side == 0 else boson)
        for k in range(6):
            y = 715 - 92 * k
            S.lines([np.array([[x - half(y) * 0.94, y], [x + half(y) * 0.94, y]])], GREY, 1.6, 0.6 * a)
        begin = c.q("f_pauli|1", -0.2) if side == 0 else c.q("f_boson|1", -0.3)
        for i in range(10):
            g = begin - (0.34 if side == 0 else 0.16) * i
            if g < 0:
                continue
            level = i // 2 if side == 0 else 0
            floor = 715 - 92 * level
            tx = x + (-1) ** i * min(60, half(floor) * 0.45) if side == 0 else x + (i - 4.5) * 17 + 3 * math.sin(c.t * 3 + i)
            y = mix(60, floor - 26, out(g / 0.6, 2))
            S.glyph(tx, y, 25, 1 if side == 0 else 3, AQUA if side == 0 else AMBER, c.t + i, 2.4, ease(g / 0.2) * (1 if side == 0 else 0.8))
            if side == 0:
                arrow(S, (tx, y + (15 if i % 2 else -15)), (tx, y + (-15 if i % 2 else 15)), IVORY, 2.2, 0.9, 1.0, 8)
    tag(S, 560, 830, "fermions: matter", "费米子：物质", ease((c.u - 0.4) / 0.6), "m", color=AQUA, size=26)
    tag(S, 1360, 830, "bosons: forces", "玻色子：力", boson, "m", color=AMBER, size=26)


# ------------------------------------------------------------------ 3 forces


def symmetry(S, c):
    """A pattern that is turned and fits itself again."""
    turn = (ease((c.u - 1.4) / 1.4) + ease(c.q("s_where|1", 0.9) / 1.4)) * math.pi / 3
    grow = out(c.u / 2.2, 2)
    a = np.linspace(0, 2 * math.pi, 260)
    for k, (m, size, deep) in enumerate(((6, 300, 0.22), (6, 230, -0.42), (12, 150, 0.22), (6, 70, 0.5))):
        r = size * (1 + deep * np.cos(m * a))
        S.lines([np.c_[np.cos(a + turn) * r, np.sin(a + turn) * r] + (960, 425)], (IVORY, AMBER, AQUA, CORAL)[k], 3.2, 0.9, bub=0.75, cell=9,
                shown=clamp(grow * 1.4 - 0.12 * k))
    for i in range(6):
        b = i * math.pi / 3 + turn
        S.beads(np.array([[960 + math.cos(b) * 366, 425 + math.sin(b) * 366]]), 13 if i else 20, IVORY if i else AMBER, ease((c.u - 0.8) / 0.6) * (0.5 if i else 1.2))
    S.text(960, 876, "symmetry 对称", 44, "serif", IVORY, ease(c.q("s_where|1", 1.6) / 0.6), "m", spacing=3)


def noether(S, c):
    plate(S, c, "noether", (170, 110, 480, 710), "EMMY NOETHER", "埃米·诺特", (0.5, 0.25, 1.55), (0.5, 0.20, 1.8), ease(c.u / 0.8))
    S.text(800, 190, "if the laws don't notice when you …", 22, "mono", GREY, ease((c.u - 1.4) / 0.6), "l")
    S.text(1330, 190, "… this is conserved", 22, "mono", GREY, ease(c.q("s_noether|2") / 0.6), "l")
    rows = (("wait", "等待", "energy", "能量"), ("move", "移动", "momentum", "动量"), ("turn", "转动", "angular momentum", "角动量"),
            ("shift the phase", "改变相位", "electric charge", "电荷"))
    for i, (en, zh, gives, what) in enumerate(rows):
        y = 310 + 142 * i
        hot = mix(1.0, 0.42, ease(c.q("s_noether|3") / 0.6)) if i else 1.0
        a = ease(c.q("s_noether|1", 0.35 * i) / 0.6) * hot
        S.text(800, y, en, 50, "title", IVORY, a, "l")
        S.text(802, y + 42, zh, 25, "hansans", IVORY, a * 0.6, "l")
        b = c.q("s_noether|2", 0.2 + 0.3 * i)
        arrow(S, (1150, y - 12), (1290, y - 12), AMBER, 2.4, ease(b / 0.4) * hot, ease(b / 0.7))
        S.text(1330, y, gives, 50, "title", AMBER, ease((b - 0.3) / 0.6) * hot, "l")
        S.text(1332, y + 42, what, 25, "hansans", AMBER, ease((b - 0.3) / 0.6) * 0.7 * hot, "l")


@lru_cache(None)
def meadow(nx=17, ny=8):
    gx, gy = np.meshgrid(np.arange(nx), np.arange(ny))
    p = np.c_[gx.ravel(), gy.ravel()].astype("f8")
    return p * 104 + (960 - 52 * (nx - 1), 452 - 52 * (ny - 1)), p


def hue(a):
    return 0.55 + 0.45 * np.stack([np.cos(a), np.cos(a - 2.094), np.cos(a + 2.094)], -1)


def clocks(S, c):
    """A dial at every point. Turned together nothing changes. Turned separately, something must connect them: light."""
    at, grid = meadow()
    n, nx = len(at), 17
    r = np.random.default_rng(14)
    whole = 2.2 * ease(c.q("s_clock|2", 0.2) / 2.0)
    own = ease(c.q("s_local", 0.6) / 2.2)
    mend = ease(c.q("s_local|2", 0.8) / 1.6)
    wave = ease(c.q("s_light") / 1.6)
    slow = 2.6 * (np.sin(grid[:, 0] * 0.62 + 0.8) * np.cos(grid[:, 1] * 0.8 + 0.4) + 0.5 * r.normal(size=n))
    beat = 1.15 * np.sin(grid[:, 0] * 0.75 - c.t * 3.6) + 0.4 * np.sin(grid[:, 0] * 0.4 + grid[:, 1] * 0.7 - c.t * 2.3)
    angle = 0.6 - math.pi / 2 + whole + own * mix(slow * (1 + 0.12 * np.sin(c.t * 1.1 + grid[:, 1])), slow * 0.25 + beat, wave)
    show = np.clip((c.q("s_clock|1", -0.5) - 0.045 * (grid[:, 0] + grid[:, 1])) / 0.5, 0, 1)
    tone = hue(angle)
    S.lines([p + ringline(33) * 33 for p in at], (0.45, 0.50, 0.55), 1.5, 0.55 * show * (1 - 0.5 * wave))
    hand = np.c_[np.cos(angle), np.sin(angle)]
    S.lines([np.array([p - h * 6, p + h * 28]) for p, h in zip(at, hand)], tone, 3.2, 1.1 * show)
    S.beads(at + hand * 28, 5.0, tone, 1.0 * show)
    if mend > 0:  # the connecting field lives on the links between neighbours
        links, heat = [], []
        s = np.linspace(0, 1, 14)[:, None]
        for i in range(n):
            for j in ([i + 1] if (i + 1) % nx else []) + ([i + nx] if i + nx < n else []):
                d = (at[j] - at[i]) / np.linalg.norm(at[j] - at[i])
                gap = abs(math.sin((angle[j] - angle[i]) / 2))
                links.append(at[i] + d * 36 + d * s * 32 + np.array([-d[1], d[0]]) * np.sin(s * 2 * math.pi - c.t * 4) * 9 * gap)
                heat.append(0.25 + 1.1 * gap)
        S.lines(links, AMBER, 2.8, np.array(heat) * mend, bub=0.3, cell=7)


def photon(S, c):
    """Light: electric and magnetic waves at right angles."""
    s = np.linspace(-1, 1, 420)
    S.camera((1.7 * math.sin(0.5 + c.u * 0.05), 0.75, 3.1), (0, 0, 0), 40, 3.2, 0.001, shift=(0.0, -0.26))
    e = np.sin(9.0 * s - c.t * 4.2) * np.exp(-((s * 1.15) ** 4)) * 0.42
    x = s * 2.4
    a = ease(c.u / 0.9)
    S.lines([np.c_[x, e, 0 * x]], AMBER, 0.020, a, bub=0.4, cell=0.04)
    S.lines([np.c_[x, 0 * x, e]], AQUA, 0.016, 0.8 * a, bub=0.4, cell=0.04)
    S.lines([np.array([[p, 0, 0], [p, q, 0]]) for p, q in zip(x[::7], e[::7])], AMBER, 0.007, 0.5 * a)
    S.lines([np.array([[p, 0, 0], [p, 0, q]]) for p, q in zip(x[::7], e[::7])], AQUA, 0.006, 0.4 * a)
    S.flat()
    card(S, c, "y", 700, 260, 150)


def qed(S, c):
    """The measured and the predicted magnetism of the electron, digit by digit."""
    plate(S, c, "feynman", (130, 130, 430, 560), "RICHARD FEYNMAN", "理查德·费曼", (0.5, 0.4, 1.15), (0.5, 0.36, 1.3), ease(c.u / 0.8), gain=0.72)
    a = ease(c.q("s_qed|1") / 0.6)
    S.text(680, 190, "magnetism of the electron, g/2", 28, "mono", GREY, a, "l")
    S.text(680, 232, "电子的磁性 g/2", 25, "hansans", GREY, a, "l")
    rows = (("predicted 预言", "1.001159652180252", c.q("s_qed|1", 0.6), AMBER), ("measured 测量", "1.001159652180590", c.q("s_qed|2", 0.1), AQUA))
    for k, (what, digits, q, tone) in enumerate(rows):
        y = 400 + 200 * k
        S.text(680, y - 82, what, 25, "mono", tone, ease(q / 0.5), "l")
        for i, ch in enumerate(digits):
            same = i < 14
            glow = ease(c.q("s_qed|2", 2.3 + 0.05 * i) / 0.4) if same else 0
            S.text(700 + i * 66, y, ch, 88, "title", IVORY if same else GREY, ease((q - 0.085 * i) / 0.2) * (1 if same else 0.5), "m", gain=0.75 + 0.6 * glow)
    b = ease(c.q("s_qed|2", 2.6) / 0.6)
    S.lines([np.array([[680, 660], [1595, 660]])], IVORY, 2.4, b, shown=b)
    S.text(680, 712, "agreement to about 1 part in 1 000 000 000 000", 28, "mono", IVORY, b, "l")
    S.text(680, 756, "相符程度约为一万亿分之一", 25, "hansans", IVORY, b * 0.7, "l")


TRIO = (RED, GREEN, BLUE)


def colours(S, c):
    """Three kinds of charge, and the eight gluons that join them."""
    eight = ease(c.q("g_eight", 0.2) / 1.0)
    cx, cy = mix(960, 560, eight), 440
    place = []
    for i, (tone, en, zh) in enumerate(zip(TRIO, ("red", "green", "blue"), ("红", "绿", "蓝"))):
        lit = ease(c.q("g_colour|1", 0.5 + 0.55 * i) / 0.5)
        ang = -math.pi / 2 + i * 2.094 + 0.06 * math.sin(c.t * 0.5)
        x, y = cx + math.cos(ang) * 205, cy + math.sin(ang) * 205
        place.append(np.array((x, y)))
        S.glyph(x, y, 88, 0, tuple(mix(np.array(GREY), np.array(tone), lit)), c.t + i, 3.0, ease(c.q("g_colour", 0.3) / 0.6), 0.4 + 0.6 * lit, phase=i)
        S.text(x, y - 112 if i == 0 else y + 138, f"{en} {zh}", 30, "mono", tone, lit, "m", gain=1.3)
    if eight <= 0:
        return
    for i in range(3):
        p, q = place[i], place[(i + 1) % 3]
        d = (q - p) / np.linalg.norm(q - p)
        m = np.array([-d[1], d[0]]) * 15
        for s in (1, -1):
            S.lines([wiggle(p + d * 96 + m * s, q - d * 96 + m * s, 7, 8, coil=True)], TRIO[i] if s > 0 else TRIO[(i + 1) % 3], 2.4, 0.9 * eight, shown=eight)
    for i, pair in enumerate([(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), None, None]):
        g = ease(c.q("g_eight", 1.5 + 0.16 * i) / 0.5)
        x, y = 1080 + (i % 4) * 190, 330 + (i // 4) * 230
        S.glyph(x, y, 62, 3, AMBER, c.t + i * 0.7, 2.4, g, 0.55, phase=1)
        if pair:
            S.beads(np.array([[x - 17, y]]), 17, TRIO[pair[0]], 1.2 * g)
            S.lines([ringline() * 13 + (x + 19, y)], TRIO[pair[1]], 4, 1.0 * g)
        else:
            S.beads(np.array([[x - 18 + 18 * k, y] for k in range(3)]), 11, np.array(TRIO), 1.0 * g)
    tag(S, 1365, 730, "eight gluons 八种胶子", "", ease(c.q("g_eight|1", 0.1) / 0.6), "m", color=AMBER, size=28)


def tube(S, c):
    """Two beams of light cross untouched. Gluon fields squeeze into a tube, stretch and snap."""
    pull = c.q("g_tube|1")
    beams = ease(c.u / 0.6) * (1 - ease((pull + 0.3) / 0.8))
    if beams > 0:
        S.lines([wiggle((260, 450 - 260 * s), (1660, 450 + 260 * s), 22, 13, 500) for s in (1, -1)], AMBER, 3.2, beams, shown=ease(c.u / 2.0))
        tag(S, 960, 820, "light passes through light", "光穿过光，互不影响", beams * ease((c.u - 1.0) / 0.6), "m", size=24)
    a = ease((pull + 0.1) / 0.9)
    if a <= 0:
        return
    snap = c.q("g_snap|1", 0.55)
    whole = c.q("g_snap", 0.1) - snap  # how long the pulling lasts
    half = 170 + 520 * ease(c.q("g_snap", 0.1) / whole)
    narrow = ease(c.q("g_tube|2", 0.3) / 1.8)
    ends = (960 - half, 960 + half)
    gap = 250 * out(snap / 0.8) if snap > 0 else 0
    segs = [(ends[0], 960 - gap), (960 + gap, ends[1])] if snap > 0 else [ends]
    glow = 0.40 + 0.55 * clamp((half - 200) / 400) * (1 - ease((snap - 0.2) / 1.2))
    r = np.random.default_rng(9)
    n = 2600
    v = r.normal(size=n)
    flow = (r.uniform(0, 1, n) + c.t * 0.10 * np.sign(r.uniform(-1, 1, n))) % 1.0
    wide = mix(150 * np.sin(np.pi * flow) ** 0.7, 22.0, narrow)
    along = np.linspace(0, 1, 70)
    for k, (p, q) in enumerate(segs):
        pick = slice(k, None, len(segs))
        x = p + (q - p) * flow[pick]
        S.beads(np.c_[x, 450 + v[pick] * wide[pick] * 0.5 + 3 * np.sin(x * 0.04 + c.t * 9)], 4.2, AMBER, a * glow)
        xs = p + (q - p) * along
        bow = [450 + mix(85 * (j - 2), 13 * (j - 2), narrow) * np.sin(np.pi * along) ** 0.6 + 2.5 * np.sin(xs * 0.05 + c.t * 8 + j) for j in range(5)]
        S.lines([np.c_[xs, b] for b in bow], AMBER, 2.2, 0.55 * a * glow)
    for x, sym in zip(ends, ("q", r"\bar{q}")):
        particle(S, c, "u", x, 450, 62, a, letter=False)
        S.math(x, 450, sym, 54, (1, 1, 1), a)
    if snap > 0:
        S.beads(np.array([[960, 450]]), 150, (1, 0.9, 0.7), 2.6 * math.exp(-snap * 4))
        m = ease(c.q("g_snap|2") / 0.6)
        t = np.linspace(0, 2 * math.pi, 90)
        for side, sym in ((-1, r"\bar{q}"), (1, "q")):
            particle(S, c, "d", 960 + side * gap, 450, 62, ease(snap / 0.3), 1.0, snap, letter=False)
            S.math(960 + side * gap, 450, sym, 54, (1, 1, 1), ease(snap / 0.3))
            mid = 960 + side * (half + gap) / 2
            S.lines([np.c_[mid + np.cos(t) * ((half - gap) / 2 + 105), 450 + np.sin(t) * 118]], IVORY, 2, 0.6 * m, bub=0.8, cell=9, shown=m)
            tag(S, mid, 640, "meson 介子", "", m, "m", size=26)


# The tracks on the printed plot, traced in its own pixels from the meeting point at 460, 516.
JETS = [
    [[(440, 455), (375, 360), (300, 210), (250, 92)], [(435, 430), (410, 345), (345, 135), (322, 60)], [(435, 430), (395, 280), (383, 170), (385, 55)],
     [(487, 420), (482, 290), (460, 175), (400, 45)], [(490, 420), (513, 340), (543, 170), (549, 45)]],
    [[(590, 470), (735, 418), (910, 345)], [(595, 515), (750, 510), (935, 490)], [(595, 518), (800, 540), (935, 556)], [(580, 570), (720, 650), (860, 752)]],
    [[(360, 605), (250, 712), (135, 835)], [(400, 630), (290, 750), (150, 840)], [(420, 640), (390, 790), (370, 975)], [(449, 650), (437, 800), (427, 985)],
     [(451, 650), (440, 850), (434, 985)]],
]


def jets(S, c):
    k, x0, y0, shown = 0.88, 640, 24, 1010  # scale, place and how many rows of the plot are kept
    S.photo("tasso", (x0, y0, 983 * k, shown * k), (0.5, shown / 2 / 1181, 1.0), alpha=ease(c.u / 0.8), invert=1.0, gain=0.50, marks=0, time=c.t, feather=40,
            tint=(0.85, 0.95, 1.0))
    s = np.linspace(0, 1, 50)
    for i, group in enumerate(JETS):
        paths = []
        for g in group:
            p = np.array([(460, 516), *g], "f8") * k + (x0, y0)
            paths.append(np.stack([np.interp(s, np.linspace(0, 1, len(p)), p[:, j]) for j in (0, 1)], 1))
        q = c.q("g_jets|1", 0.35 * i)
        S.lines(paths, mix(np.array(IVORY), np.array(CORAL), ease(c.q("g_jets|2") / 0.6)), 4.5, 0.9 * ease(q / 0.4), bub=0.6, cell=10, shown=out(q / 1.0, 2))
    tag(S, 110, 150, "TASSO DETECTOR, HAMBURG", "汉堡，TASSO探测器", ease((c.u - 0.4) / 0.6))
    tag(S, 110, 250, "22 SEPTEMBER 1980", "1980年9月22日", ease((c.u - 0.8) / 0.6), color=GREY)
    for i, (en, zh) in enumerate((("a quark", "夸克"), ("an antiquark", "反夸克"), ("a gluon", "胶子"))):
        tag(S, 110, 440 + 122 * i, en, zh, ease(c.q("g_jets|2", (0.0, 1.4, 3.0)[i]) / 0.5), color=AMBER if i == 2 else CORAL, size=32)


def scales(S, c):
    """Inside a proton: three quarks in a storm of gluons, and where the mass comes from."""
    one, rest = c.q("g_mass|1", 0.5), c.q("g_mass|2", 0.2)
    S.camera((0, 0, 3.9), (0, 0, 0), 40, 3.9, 0.0012, shift=(-0.40, 0.12))
    r = np.random.default_rng(31)
    n = 5200
    q = sphere(n, 9) * (r.uniform(0, 1, n) ** 0.42)[:, None] * 0.86
    q = q + 0.09 * np.sin(c.t * 0.8 * (1 + 0.4 * r.normal(size=(n, 3))) + q[:, [1, 2, 0]] * 7)
    S.beads(q, 0.011, AMBER, 0.28 + 0.34 * ease(rest / 1.0))
    quarks = three(c, 0.48, speed=1.7)
    s = np.linspace(0, 1, 90)[:, None]
    for i in range(3):
        a, b = quarks[i], quarks[(i + 1) % 3]
        S.lines([a * (1 - s) + b * s + 0.05 * np.sin(s * 40 + c.t * 9) * np.sin(s * np.pi) * [0.6, 0.8, 0.3]], AMBER, 0.012, 0.9, bub=0.3, cell=0.04)
        ball(S, quarks[i], 0.085, CORAL, 1.4, i, 260)
    S.flat()
    x, y0, y1 = 1180, 160, 800
    a = ease(c.u / 0.8)
    S.lines([np.array([[x, y0], [x + 90, y0], [x + 90, y1], [x, y1], [x, y0]])], GREY, 2, a, shown=ease(c.u / 1.4))
    f, g = ease(one / 0.7), ease(rest / 1.6)
    S.lines([np.array([[x + 3, y1 - 2 - 2 * k], [x + 87, y1 - 2 - 2 * k]]) for k in range(3)], CORAL, 3, f)
    S.lines([np.array([[x + 4, y], [x + 86, y]]) for y in np.arange(y1 - 10, y1 - 10 - (y1 - y0 - 14) * g, -5.0)], AMBER, 4, 0.40, bub=0.75, cell=9)
    S.text(x + 130, y1 + 4, "1%", 62, "title", CORAL, f, "l")
    tag(S, x + 240, y1 - 26, "the quarks' own masses", "夸克自身的质量", f, color=CORAL, size=23)
    S.text(x + 130, 430, "99%", 96, "title", AMBER, ease((rest - 0.4) / 0.6), "l")
    tag(S, x + 132, 478, "energy of motion and of gluons", "运动的能量与胶子场的能量", ease((rest - 0.6) / 0.6), color=AMBER, size=23)
    tag(S, 570, 880, "proton 质子 938 MeV", "", a, "m", size=23)


def decay(S, c):
    """A neutron becomes a proton: the W appears and is gone."""
    g, e = c.q("w_beta", 0.3), c.q("w_beta|1", 0.7)
    a, y, vx = ease(c.u / 0.7), 600, 820
    S.lines([np.array([[150, y - 180], [1770, y - 180]]), np.array([[150, y - 90], [1770, y - 90]])], CORAL, 3.2, 0.55 * a, bub=0.7, cell=9, shown=ease(c.u / 1.4))
    S.lines([np.array([[150, y], [vx, y]])], CORAL, 4, a, bub=0.6, cell=9, shown=ease(c.u / 1.1))
    if g > 0:
        S.lines([np.array([[vx, y], [1770, y]])], CORAL, 4, 1, bub=0.6, cell=9, shown=out(g / 0.9, 2))
        w = np.array([1180.0, 760.0])
        S.lines([wiggle((vx, y), w, 6, 13)], AMBER, 4, 1, shown=out((g - 1.2) / 0.9, 2))
        S.beads(np.array([[vx, y]]), 60, (1, 0.9, 0.7), 2 * math.exp(-g * 3))
        if e > 0:
            S.beads(w[None], 50, (1, 0.9, 0.7), 2 * math.exp(-e * 3))
        S.lines([np.array([w, [1770, 710]]), np.array([w, [1770, 870]])], AQUA, 4, [1.0, 0.6], bub=0.75, cell=9, shown=out(e / 1.0, 2))
        S.math(1815, 710, "e^-", 46, AQUA, ease((e - 0.5) / 0.4))
        S.math(1815, 870, r"\bar{\nu}_e", 46, AQUA, ease((e - 0.8) / 0.4))
    for k, sym in enumerate(("u", "d", "d")):
        yy = y - 180 + 90 * k
        particle(S, c, sym, 150, yy, 36, a)
        if k < 2:
            particle(S, c, sym, 1770, yy, 36, a)
        elif g > 0.7:
            particle(S, c, "u", 1770, yy, 36, ease((g - 0.7) / 0.3), 1.0, g - 0.7)
    tag(S, 150, 350, "neutron 中子", "", a, "m", size=25)
    tag(S, 1770, 350, "proton 质子", "", ease(c.q("w_beta|2", 0.4) / 0.6), "m", size=25)
    card(S, c, "W", 730, 205, 125)


def wu(S, c):
    """Cobalt nuclei lined up, the electrons favouring one side, and the same scene in a mirror."""
    left = ease(c.q("w_left", -0.3) / 1.2)
    plate(S, c, "wu", (130, 120, 720, 660), "CHIEN-SHIUNG WU, 1963", "吴健雄，1963年", (0.47, 0.40, 1.35), (0.475, 0.36, 1.9), ease(c.u / 0.8) * (1 - left), u=clamp(c.u / 11))
    seen, said = ease(c.q("w_wu|1", -0.2) / 0.8), ease(c.q("w_left|1", -0.2) / 0.6)
    r = np.random.default_rng(5)
    co = r.uniform(-1, 1, 400)
    co = co[r.uniform(0, 2, 400) < 1 - 0.9 * co][:90]  # the real preference is milder; this one can be seen
    th = np.arccos(co) * np.sign(r.uniform(-1, 1, len(co)))
    d = np.c_[np.sin(th), -np.cos(th)]
    age = (r.uniform(0, 1, len(co)) + c.t * 0.5) % 1.0
    turn = np.linspace(0, 2 * math.pi, 90) * 0.82 - 0.2
    y = 420
    for side in (0, 1):
        x, b, spin = (mix(1380, 560, left), seen, 1) if side == 0 else (1360, left, -1)
        if b <= 0:
            continue
        S.beads(sphere(700, 2)[:, :2] * 74 + (x, y), 3.2, CORAL, 0.6 * b)
        S.lines([np.c_[x + np.cos(turn) * 120 * spin, y + np.sin(turn) * 34]], IVORY, 3, b, bub=0.3, cell=8)
        m = ((c.t * 1.6 + np.arange(3) / 3) % 1.0) * 0.82 * 2 * math.pi - 0.2
        S.beads(np.c_[x + np.cos(m) * 120 * spin, y + np.sin(m) * 34], 9, IVORY, b)
        arrow(S, (x, y + 115 * spin), (x, y - 160 * spin), GREY, 2.4, 0.8 * b)
        e = ease(c.q("w_wu|2", -0.2) / 0.6) if side == 0 else left
        S.lines([np.array([[x, y] + v * (spin, 1) * (80 + 270 * z), [x, y] + v * (spin, 1) * (120 + 270 * z)]) for v, z in zip(d, age)], AQUA, 3, 1.1 * b * e * np.sin(np.pi * age), bub=0.6, cell=8)
        text, tone = ("what happens 实际发生的", IVORY) if side == 0 else ("never happens 从不发生", CORAL)
        S.text(x, 858, text, 30, "serif", tone, said * (b if side else 1), "m")
    if left > 0:
        S.lines([np.array([[960, 110], [960, 800]])], IVORY, 2.4, 0.8 * left, shown=left)
        tag(S, 984, 130, "mirror 镜子", "", left, size=24, color=GREY)
    tag(S, 1520, 250, "spin of the nucleus", "原子核的自旋", ease(c.q("w_wu|1", 1.2) / 0.6) * (1 - left), size=21, color=GREY)


def weights(S, c, part="real"):
    """Carriers of force on a common scale, and what symmetry would have them weigh."""
    a, y = ease(c.u / 0.6), 740
    rows = (("proton", "质子", 0.938, CORAL, 480), ("W", "W玻色子", 80.36, AMBER, 820), ("Z", "Z玻色子", 91.19, AMBER, 1100), ("photon, gluon", "光子、胶子", 0, AMBER, 1440))
    S.lines([np.array([[320, y], [1620, y]])], GREY, 2, a, shown=ease(c.u / 0.8))
    for i, (en, zh, mass, tone, x) in enumerate(rows):
        g, fall, heavy = ease((c.u - 0.4) / 0.6), 0.0, i in (1, 2)
        if heavy and part == "real":
            g, fall = out(c.q("w_heavy|1", 0.15 * i) / 1.4), ease(c.q("w_problem|1", 1.2) / 1.6)
        elif heavy:
            g, fall = 1.0, ease(c.q("h_back|1", 0.8) / 1.8)
        now = mass * g * (1 - fall)
        h = now * 5.2
        if mass:
            S.lines([np.array([[x - 70, k], [x + 70, k]]) for k in np.arange(y - 4, min(y - 5, y - h), -6.0)], tone, 4.5, 0.5 * a, bub=0.75, cell=10)
        if fall > 0:  # where the bar stood
            S.lines([np.array([[x - 72, y], [x - 72, y - mass * 5.2], [x + 72, y - mass * 5.2], [x + 72, y]])], GREY, 2, 0.6 * fall, bub=0.8, cell=9)
        text = "0" if now < 0.05 else "0.94 GeV" if mass < 1 else f"{now:.1f} GeV"
        S.text(x, y - h - 22, text, 32, "mono", IVORY, a * ease(g * 10), "m")
        S.text(x, y + 46, en, 30, "serif", tone, a, "m")
        S.text(x, y + 84, zh, 24, "hansans", IVORY, a * 0.6, "m")
    b = ease(c.q("w_problem|1", 0.3) / 0.6) if part == "real" else a
    S.text(960, 130, "by symmetry 0, in fact 80 and 91", 40, "serif", IVORY, b, "m")
    S.text(960, 182, "按对称性应为零，实际是 80 和 91", 27, "hansans", AMBER, b * 0.9, "m")
