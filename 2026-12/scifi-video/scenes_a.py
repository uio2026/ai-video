"""Shots from the opening to the silent-film age: the Moon, Lucian, Kepler and the early voyages, Mary Shelley,
Verne and Wells, Méliès, Rokeya, Forster, Čapek, Zamyatin, the rocket builders and Lu Xun."""

import math

import numpy as np

import cues
import kit
from engine import AMBER, CYAN, DIMAMBER, IVORY, H, W, clamp, ease, mix, smooth
from kit import CX, CY, INKBROWN, PAPER, caps, label, plate

WARM = (1.0, 0.86, 0.62)


# ------------------------------------------------------------------ opening


def sea(S, t, horizon=780, alpha=1.0, moonx=None):
    """A dark sea under the Moon, its path of light broken into glints."""
    S.rect(0, horizon, W, H, (0.004, 0.008, 0.018), alpha)
    S.gradient(horizon - 160, horizon, (0.05, 0.07, 0.12), 0.0, 0.5 * alpha)
    if moonx is None:
        return
    g = np.random.default_rng(3)
    k = 1400
    y = horizon + (H - horizon) * g.random(k) ** 1.7
    depth = (y - horizon) / (H - horizon)
    spread = 30 + 260 * depth
    x = moonx + g.normal(0, 1, k) * spread
    ph = g.uniform(0, 6.28, k)
    on = np.clip(np.sin(ph + t * g.uniform(1.5, 3.5, k)), 0, 1) ** 6
    S.points(np.stack([x, y], 1), (1.0, 0.95, 0.85), 1.2 + 2.5 * depth, on * (0.5 + 0.8 * depth) * alpha)


def opening(S, n):
    t = n.u
    kit.night(S)
    kit.stars(S, n.t, seed=11, count=1100, alpha=ease(t / 3), drift=(-3, 0))
    rise = ease((t - 0.5) / 9.0)
    mx, my = CX + 260, mix(820, 330, rise)
    kit.moon(S, "photo", mx, my, 120, n.t, ease(t / 2.5))
    sea(S, n.t, 790, 1.0, mx)


def lucian_whirl(S, n):
    """A ship caught up in a whirlwind and carried towards the Moon."""
    t = n.u
    kit.night(S)
    kit.stars(S, n.t, seed=11, count=1100, drift=(-3, 0))
    kit.moon(S, "photo", CX + 260, 330 - 20 * n.p, 120 + 20 * n.p, n.t)
    sea(S, n.t, 790 + 40 * n.p, 1.0, CX + 260)
    k = clamp(n.since("o_lucian|1", -0.2) / 7.0)
    if k > 0:
        g = np.random.default_rng(5)
        m = 900
        h = g.random(m)
        ang = g.uniform(0, 6.28, m) + n.t * (2.2 + 3 * h)
        base = np.array([CX - 330, 800])
        top = np.array([CX + 150, 360])
        c = base + (top - base) * (h[:, None] * min(1.0, k * 1.6))
        r = 30 + 140 * h
        pts = c + np.stack([np.cos(ang) * r, np.sin(ang) * r * 0.22], 1)
        S.points(pts, (0.75, 0.85, 1.0), 1.6, 0.5 * ease(k * 4) * (1 - h * 0.4))
        sx, sy = base + (top - base) * smooth(k)
        rock = 0.25 * math.sin(n.t * 2.4)
        hull = [(-96, 0), (96, 0), (68, 34), (-68, 34)]
        sail = [(-6, -12), (-6, -140), (72, -28)]
        c_, s_ = math.cos(rock), math.sin(rock)
        tr = lambda pts: [(sx + px * c_ - py * s_, sy + px * s_ + py * c_) for px, py in pts]
        S.fill(tr(hull), (0.02, 0.03, 0.05), 1.0)
        S.fill(tr(sail), (0.06, 0.07, 0.10), 1.0)
        S.lines([tr(hull + hull[:1]), tr(sail + sail[:1])], (0.7, 0.8, 1.0), 1.2, 0.5)
    a = n.window("o_lucian", "o_lucian|1", 1.0, 1.0, -0.2, 0.6)
    plate(S, "lucian", 430, 450, 520, a * n.out, mount="mat", exposure=0.95)
    label(S, 760, 620, "A True Story", "Lucian of Samosata · 2nd century", "琉善《真实的故事》 · 公元二世纪", a * n.out)


def lucian_war(S, n):
    kit.paper(S)
    w = plate(S, "lucian_dreams", CX + 260 + kit.drift(n, 10), 470, 800, n.intro(0, 1.0), mount="print")
    label(S, 220, 330, "A True Story", "Lucian · illustrated by Aubrey Beardsley, 1894", "琉善《真实的故事》 · 比亚兹莱插图", n.intro(0.4) * n.out,
          color=INKBROWN, accent=(0.50, 0.25, 0.10), shadow=0.0, face="fellit")


def what_if(S, n):
    t = n.u
    kit.night(S)
    kit.stars(S, n.t, seed=11, count=1100, drift=(-3, 0), alpha=0.8)
    kit.moon(S, "photo", CX + 520, 260, 90, n.t, 0.8)
    a = n.window("o_lies", "o_lies|2", 0.8, 0.8, -0.3, -0.2)
    plate(S, "lucian", CX - 300, 450, 560, a, mount="mat", exposure=0.9)
    S.text(CX + 140, 420, "“I shall say one true thing:", 46, "fellit", IVORY, a, "l", shadow=0.6)
    S.text(CX + 140, 480, "that I am lying.”", 46, "fellit", IVORY, a, "l", shadow=0.6)
    caps(S, CX + 140, 560, "Lucian, A True Story (paraphrased)", "琉善：“我只说一句真话：我在说谎。”", a * 0.9, "l")
    q = n.ramp("o_lies|2", 1.4, 0.9) * n.out
    S.glow(CX, 470, 420, (0.55, 0.65, 1.0), 0.12 * q)
    S.text(CX, 450, "What if?", 190, "title", IVORY, q, shadow=0.5)
    S.text(CX, 600, "假 如 … …？", 70, "hanlight", AMBER, q, spacing=0.2, shadow=0.5)


def icon_moon(S, x, y, s, a, t):
    kit.moon(S, "photo", x, y, 70 * s, t, a)


def icon_mind(S, x, y, s, a, t):
    g = np.random.default_rng(8)
    pts = np.array([x, y]) + g.normal(0, 1, (40, 2)) * np.array([70, 52]) * s
    pts = pts[np.hypot((pts[:, 0] - x) / 80, (pts[:, 1] - y) / 60) < 1.15]
    lines = []
    for i in range(len(pts)):
        d = np.hypot(*(pts - pts[i]).T)
        for j in np.argsort(d)[1:3]:
            lines.append([pts[i], pts[j]])
    S.lines(lines, CYAN, 1.2, 0.6 * a, add=True)
    S.points(pts, CYAN, 6 * s, (0.6 + 0.4 * np.sin(t * 3 + np.arange(len(pts)))) * a)


def icon_clock(S, x, y, s, a, t):
    S.circle(x, y, 70 * s, AMBER, 2.0, a)
    for k in range(12):
        ang = k * math.pi / 6
        S.line([(x + 60 * s * math.sin(ang), y - 60 * s * math.cos(ang)), (x + 68 * s * math.sin(ang), y - 68 * s * math.cos(ang))], AMBER, 2.0, a)
    for length, speed in ((40, 0.4), (58, 4.0)):
        ang = t * speed
        S.line([(x, y), (x + length * s * math.sin(ang), y - length * s * math.cos(ang))], IVORY, 2.4, a)


def questions(S, n):
    t = n.u
    kit.night(S)
    kit.stars(S, n.t, seed=12, count=900, drift=(-3, 0), alpha=0.7)
    k = n.window("o_this", "o_this|2", 0.8, 0.8, 0.0, -0.4)
    S.text(CX, 300, "science fiction", 74, "italic", IVORY, k * n.intro(0, 1.2), shadow=0.5)
    S.text(CX, 380, "科 幻", 44, "hanlight", AMBER, k * n.intro(0, 1.2), spacing=0.4)
    for i, (f, en, zh) in enumerate(((icon_moon, "reach the Moon?", "登上月球？"), (icon_mind, "build a mind?", "造出心智？"), (icon_clock, "travel through time?", "穿越时间？"))):
        a = k * n.ramp("o_this|1", 0.7, 0.2 + 1.45 * i)
        x = CX + (i - 1) * 480
        f(S, x, 600, 1.0, a, n.t)
        S.text(x, 740, en, 34, "italic", IVORY, a, shadow=0.5)
        S.text(x, 790, zh, 26, "hansans", AMBER, a * 0.9, spacing=0.1)
    # the Moon as each age drew it, a preview of the film
    m = n.ramp("o_this|2", 1.0, -0.2) * n.out
    if m > 0:
        for i, style in enumerate(kit.ERAS):
            x = 210 + i * 214
            a = m * ease(n.since("o_this|2", -0.2 + 0.22 * i) / 0.7)
            if style in ("engraved",):
                S.disc(x, 520, 90, PAPER, a)
            kit.moon(S, style, x, 520, 80, n.t, a)
            S.text(x, 660, kit.ERA_YEARS[i], 26, "sans", DIMAMBER, a, spacing=0.2)


def title(S, n):
    t = n.u
    kit.night(S)
    kit.stars(S, n.t, seed=13, count=1200, drift=(-2.5, 0))
    # one Moon passing through the manners of every age
    i = int(t / 1.1) % len(kit.ERAS)
    f = (t / 1.1) % 1
    a0 = 1 - smooth((f - 0.65) / 0.35)
    x, y, r = CX, 410, 210
    if kit.ERAS[i] == "engraved":
        S.disc(x, y, r + 14, PAPER, a0 * 0.95)
    kit.moon(S, kit.ERAS[i], x, y, r, n.t, a0 * ease(t / 1.2))
    j = (i + 1) % len(kit.ERAS)
    if f > 0.65:
        if kit.ERAS[j] == "engraved":
            S.disc(x, y, r + 14, PAPER, smooth((f - 0.65) / 0.35) * 0.95)
        kit.moon(S, kit.ERAS[j], x, y, r, n.t, smooth((f - 0.65) / 0.35))
    k = n.ramp("t_name", 1.4, -0.4) * n.out
    S.gradient(560, H, (0, 0, 0), 0.0, 0.85 * k)
    S.text(CX, 745, "Tomorrow, Imagined", 120, "title", IVORY, k, spacing=0.01, shadow=0.6)
    S.text(CX, 850, "想 象 明 天", 54, "hanlight", AMBER, k, spacing=0.15, shadow=0.6)
    k2 = n.ramp("t_name|1", 1.2, -0.3) * n.out
    S.line([(CX - 230, 905), (CX + 230, 905)], AMBER, 1.2, 0.8 * k2)
    S.text(CX, 945, "A HISTORY OF SCIENCE FICTION  ·  科幻简史", 26, "sans", IVORY, k2, spacing=0.22, shadow=0.6)


# ------------------------------------------------------------------ I other worlds


def kepler(S, n):
    t = n.u
    kit.paper(S)
    a = n.window("#worlds", "w_kepler|2", 0.8, 0.9, 0.0, -0.3)
    plate(S, "kepler", 470, 450, 600, a * n.intro(0, 1.0), mount="mat")
    plate(S, "somnium", 1350, 450, 640, a * n.ramp("w_kepler|1", 0.9, -0.3), mount="print")
    label(S, 790, 760, "Somnium", "Johannes Kepler · written 1608, printed 1634", "开普勒《梦》 · 1608年写成，1634年出版",
          a * n.ramp("w_kepler|1", 0.9), "l", "fellit", 42, INKBROWN, (0.5, 0.25, 0.1), 0.0)
    # the view from the Moon: an engraved lunar horizon, the Earth hanging still, the heavens wheeling about it
    v = n.ramp("w_kepler|2", 1.2, -0.4) * n.out
    if v > 0:
        S.rect(0, 0, W, H, PAPER, v)
        cx, cy = CX, 1500
        arcs = []
        g = np.random.default_rng(4)
        for r in g.uniform(300, 1500, 70):
            a0 = g.uniform(0, 6.28) + n.t * 0.03
            ang = np.linspace(a0, a0 + 0.45, 40)
            arcs.append(np.stack([cx + r * np.cos(ang), cy + r * np.sin(ang)], 1))
        S.lines(arcs, INKBROWN, 1.3, 0.55 * v)
        S.sphere("tex_earth", CX + 280, 330, 120, kit.body(0.35, n.t * 0.25, -0.2), (-0.7, 0.2, 0.7), alpha=v, mode=1,
                 ink=INKBROWN, paper=PAPER, pitch=62, ambient=0.06)
        hx = np.linspace(-50, W + 50, 220)
        hy = 760 + 40 * np.sin(hx / 170) + 25 * np.sin(hx / 61 + 1) + 12 * np.sin(hx / 23)
        S.fill([(-50, H + 50)] + list(zip(hx, hy)) + [(W + 50, H + 50)], PAPER, v)
        S.line(np.stack([hx, hy], 1), INKBROWN, 2.2, v)
        for k in range(26):  # hatching on the near ground
            y0 = 790 + k * 11
            S.line([(0, y0), (W, y0 + 18 * math.sin(k))], INKBROWN, 1.0, 0.35 * v)
        caps(S, CX + 280, 500, "Volva, the Earth, seen from the Moon", "从月球上看到的地球", v * n.ramp("w_kepler|2", 1.0, 0.6), color=INKBROWN, zcolor=INKBROWN, shadow=0.0)


def godwin(S, n):
    kit.paper(S)
    a = n.window("w_godwin", "w_godwin|2", 0.8, 0.5, -0.4, -0.55)
    pw = plate(S, "godwin", 640 + kit.drift(n), 460, 820, a, mount="print")
    label(S, 640 + pw / 2 + 64, 400, "The Man in the Moone", "Francis Godwin · 1638", "戈德温《月中人》 · 1638年", a * n.ramp("w_godwin|1", 0.8, -0.4),
          "l", "fellit", 52, INKBROWN, (0.5, 0.25, 0.1), 0.0)
    b = n.ramp("w_godwin|2", 0.7, 0.05) * n.out
    plate(S, "cyrano", 1260, 470, 820, b, mount="print")
    label(S, 260, 400, "The States and Empires", None, None, b, "l", "fellit", 52, INKBROWN, (0.5, 0.25, 0.1), 0.0)
    label(S, 260, 455, "of the Moon", "Cyrano de Bergerac · 1657", "贝热拉克《月球上的国家与帝国》 · 1657年", b, "l", "fellit", 52, INKBROWN, (0.5, 0.25, 0.1), 0.0)
    # fireworks under his machine
    k = n.t - cues.FIREWORKS
    if 0 < k < 4:
        g = np.random.default_rng(int(cues.FIREWORKS * 10))
        m = 260
        v = g.normal(0, 1, (m, 2)) * np.array([140, 90]) + np.array([0, -260])
        p = np.array([1260, 760]) + v * k + np.array([0, 160]) * k * k
        S.points(p, (1.0, 0.65, 0.25), 3.0, (1 - k / 4) * 1.4 * b)


def cavendish(S, n):
    kit.paper(S)
    a = n.window("w_cavendish", "w_cavendish|2", 0.8, 0.9, -0.4, -0.2)
    pw = plate(S, "cavendish", 560 + kit.drift(n), 460, 760, a, mount="mat")
    label(S, 560 + pw / 2 + 64, 400, "The Blazing World", "Margaret Cavendish · 1666", "卡文迪什《燃烧的世界》 · 1666年", a * n.ramp("w_cavendish|1", 0.8, -0.3),
          "l", "fellit", 56, INKBROWN, (0.5, 0.25, 0.1), 0.0)
    # two worlds touching at the pole
    b = n.ramp("w_cavendish|2", 1.0, -0.4) * n.out
    if b > 0:
        S.rect(0, 0, W, H, PAPER, b)
        S.sphere("tex_earth", CX, 690, 230, kit.body(0.5, 2.2 + n.t * 0.05, 0.0), (-0.6, 0.4, 0.7), alpha=b, mode=1,
                 ink=INKBROWN, paper=PAPER, pitch=105, ambient=0.06)
        glow = ease(n.since("w_cavendish|3", -0.2) / 1.5)
        S.sphere("tex_moon", CX, 690 - 230 - 190, 190, kit.body(-0.5, 1.0 + n.t * 0.04, 0.0), (-0.6, 0.4, 0.7), alpha=b, mode=1,
                 ink=(0.45, 0.20, 0.05), paper=(0.98, 0.86, 0.62), pitch=90, ambient=0.1)
        g = np.random.default_rng(9)
        pts = np.array([CX, 270]) + g.normal(0, 1, (60, 2)) * 120
        S.points(pts, (1.0, 0.75, 0.35), 4, 0.6 * glow * b)
        caps(S, CX + 300, 280, "the Blazing World", "燃烧的世界", b, "l", color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
        caps(S, CX + 300, 760, "our world", "我们的世界", b, "l", color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
        caps(S, CX - 330, 470, "the North Pole", "北极", b, "r", color=INKBROWN, zcolor=INKBROWN, shadow=0.0)


def mercier(S, n):
    kit.paper(S)
    a = n.intro(0, 0.9) * n.out
    pw = plate(S, "mercier", 520 + kit.drift(n), 470, 800, a, mount="print")
    label(S, 520 + pw / 2 + 64, 300, "L’An 2440", "Louis-Sébastien Mercier · 1771", "梅西耶《2440年》 · 1771年", a * n.ramp("w_future|1", 0.8, -0.3),
          "l", "fellit", 64, INKBROWN, (0.5, 0.25, 0.1), 0.0)
    a0, a1 = cues.SLEEP
    k = clamp((n.t - a0) / (a1 - a0))
    c = n.ramp("w_future|2", 0.8, -0.2) * n.out
    S.text(1260, 600, "the year", 36, "fellit", INKBROWN, c, shadow=0.0)
    kit.counter(S, 1260, 700, 1771, 2440, k, 150, "fell", INKBROWN, c, sep="")
    S.line([(1060, 790), (1460, 790)], INKBROWN, 1.4, c)


# ------------------------------------------------------------------ II the modern Prometheus


def rain(S, t, alpha=0.5, seed=2, slant=0.18):
    g = np.random.default_rng(seed)
    m = 520
    x0 = g.uniform(-200, W + 200, m)
    sp = g.uniform(1400, 2200, m)
    y = (g.uniform(0, H, m) + t * sp) % (H + 200) - 100
    x = x0 + slant * y
    L = g.uniform(30, 70, m)
    lines = [[(xi, yi), (xi + slant * li, yi + li)] for xi, yi, li in zip(x, y, L)]
    S.lines(lines, (0.75, 0.82, 0.95), 1.0, alpha, add=True)


def lightning(S, t, alpha=1.0, x=None):
    """The flash of the nearest bolt, if one has just struck."""
    f = 0.0
    for L in cues.LIGHTNING:
        d = t - L
        if 0 <= d < 1.2:
            f = max(f, math.exp(-d * 6) * (1 + 0.6 * math.sin(d * 60) * (d < 0.15)))
    if f > 0:
        S.rect(0, 0, W, H, (0.80, 0.86, 1.0), 0.55 * f * alpha)
    return f


def bolt(S, a, b, seed, alpha, width=2.4):
    g = np.random.default_rng(seed)
    pts = [np.array(a, float)]
    for i in range(1, 30):
        q = np.array(a) + (np.array(b) - np.array(a)) * i / 30
        pts.append(q + g.normal(0, 26, 2))
    pts.append(np.array(b, float))
    S.lines([pts], (0.75, 0.85, 1.0), width, alpha, add=True)
    S.lines([pts], (0.6, 0.7, 1.0), width * 4, alpha * 0.25, add=True)


def summer(S, n):
    t = n.u
    a = n.window("s_summer", "s_summer|1", 0.8, 1.0, -0.4, 0.2)
    # a sun dimmed by the ash of a volcano, over a grey lake
    S.rect(0, 0, W, H, (0.10, 0.09, 0.09))
    S.gradient(0, 700, (0.30, 0.22, 0.16), 0.0, 0.9)
    S.glow(CX + 200, 360, 300, (1.0, 0.55, 0.25), 0.45 * a)
    S.disc(CX + 200, 360, 70, (1.0, 0.62, 0.32), 0.55 * a)
    S.rect(0, 700, W, H, (0.06, 0.06, 0.07), a)
    caps(S, CX + 200, 520, "1816 · the year without a summer", "1816年 · 无夏之年", a, color=(1.0, 0.75, 0.5))
    b = n.ramp("s_summer|1", 1.0, -0.3) * n.out
    if b > 0:
        kit.kenburns(S, "diodati", n, 1.05, 1.15, (0.5, 0.5), (0.45, 0.48), b, exposure=0.55, sat=0.4)
        S.rect(0, 0, W, H, (0.02, 0.03, 0.06), 0.35 * b)
        rain(S, n.t, 0.35 * b)
        f = lightning(S, n.t, b)
        caps(S, 160, 160, "Villa Diodati, Lake Geneva", "日内瓦湖畔的迪奥达蒂别墅", b * (1 - f), "l")


def mary(S, n):
    t = n.u
    S.rect(0, 0, W, H, (0.02, 0.025, 0.04))
    rain(S, n.t, 0.12)
    a = n.intro(0, 1.0) * n.out
    pw = plate(S, "mary", 560 + kit.drift(n), 460, 760, a, mount="dark", border=(0.6, 0.65, 0.8))
    label(S, 560 + pw / 2 + 64, 360, "Mary Shelley", "1797 – 1851", "玛丽·雪莱", a, "l", "bodonit", 64, IVORY, (0.7, 0.78, 0.95))
    # the spark of life
    k = n.t - cues.SPARK
    if -0.2 < k < 2.5:
        e = math.exp(-max(k, 0) * 1.5) * (k > 0)
        for s in range(3):
            bolt(S, (1180 + 60 * s, 40), (1420 - 40 * s, 880), int(n.t * 24) + s * 7, e * a * (0.9 - 0.25 * s), 3.0)
        S.glow(1300, 460, 420, (0.6, 0.7, 1.0), 0.35 * e * a)
    lightning(S, n.t, 0.6)


def monster(S, n):
    S.rect(0, 0, W, H, (0.02, 0.02, 0.03))
    a = n.intro(0, 1.2) * n.out
    p = smooth(n.p)
    plate(S, "frankenstein", 700, 480 + 10 * p, mix(820, 870, p), a, mount="dark", border=(0.6, 0.65, 0.8))
    label(S, 1180, 380, "Frankenstein", "Mary Shelley · 1818", "玛丽·雪莱《弗兰肯斯坦》 · 1818年", a, "l", "bodonit", 70, IVORY, (0.7, 0.78, 0.95))
    caps(S, 1180, 560, "frontispiece of the 1831 edition", "1831年版卷首插图", a * 0.8, "l", size=18, color=DIMAMBER)
    lightning(S, n.t, 0.4)


def owe(S, n):
    S.rect(0, 0, W, H, (0.015, 0.018, 0.03))
    a = n.window("s_first", "s_first|2", 0.8, 0.8, -0.4, -0.2)
    plate(S, "frankenstein", CX, 470, 820, 0.35 * a * n.out, mount="dark", exposure=0.6)
    S.text(CX, 470, "the first true science fiction?", 60, "bodonit", IVORY, a, shadow=0.7)
    q1 = n.window("s_first|2", "s_first|3", 0.6, 0.6, -0.2, 0.2)
    S.text(CX, 400, "Can we build it?", 78, "bodoni", (0.75, 0.80, 0.95), q1 * n.out, shadow=0.6)
    S.text(CX, 490, "我们能不能造出来？", 40, "han", (0.75, 0.80, 0.95), q1 * n.out, spacing=0.15)
    q2 = n.ramp("s_first|3", 1.0, -0.2) * n.out
    S.text(CX, 400, "What do we owe to what we build?", 76, "bodonit", IVORY, q2, shadow=0.6)
    S.text(CX, 490, "我们对自己造出的东西，负有什么责任？", 40, "han", AMBER, q2, spacing=0.12)


def lastman(S, n):
    S.rect(0, 0, W, H, (0.03, 0.02, 0.02))
    a = n.intro(0, 1.2) * n.out
    p = smooth(n.p)
    h = mix(600, 640, p)
    plate(S, "lastman", CX, 380, h * 0.92, a, mount="dark", border=(0.7, 0.6, 0.5), exposure=1.1)
    label(S, 300, 735, "The Last Man", "Mary Shelley · 1826  ·  painting: John Martin, 1849", "玛丽·雪莱《最后的人》 · 1826年", a, "l", "bodonit", 48, IVORY, (0.9, 0.7, 0.5))
    S.rect(0, 0, W, H, (0, 0, 0), 0.4 * n.ramp("s_last|2", 2.0, 0.5) * n.out)


# ------------------------------------------------------------------ III extraordinary voyages


def verne(S, n):
    kit.paper(S)
    a = n.window("v_verne", "v_verne|2", 0.9, 0.5, -0.4, -0.55)
    pw = plate(S, "verne", 560 + kit.drift(n), 460, 780, a, mount="mat")
    label(S, 560 + pw / 2 + 64, 380, "Jules Verne", "1828 – 1905", "儒勒·凡尔纳", a, "l", "playfair", 70, INKBROWN, (0.55, 0.15, 0.08), 0.0)
    b = n.ramp("v_verne|2", 0.7, 0.05) * n.out
    plate(S, "voyages", 1400, 450, 780, b, mount="print")
    label(S, 200, 380, "Voyages", None, None, b, "l", "playfair", 76, INKBROWN, (0.55, 0.15, 0.08), 0.0)
    label(S, 200, 460, "extraordinaires", "Verne and Hetzel · from 1863", "凡尔纳与出版人埃策尔 · 1863年起", b, "l", "playfair", 76, INKBROWN, (0.55, 0.15, 0.08), 0.0)


def voyages3(S, n):
    kit.paper(S)
    items = [("balloon", "v_voyages", "Five Weeks in a Balloon · 1863", "《气球上的五星期》", (0.0, 0.06, 1.0, 0.60)),
             ("riou", "v_voyages|1", "Journey to the Centre of the Earth · 1864", "《地心游记》", (0, 0, 1, 1)),
             ("nautilus", "v_voyages|2", "Twenty Thousand Leagues Under the Seas · 1870", "《海底两万里》", (0, 0, 1, 1))]
    for i, (name, spot, en, zh, uv) in enumerate(items):
        nxt = items[i + 1][1] if i + 1 < len(items) else None
        a = n.window(spot, nxt, 0.8, 0.8, -0.4, -0.3) if nxt else n.ramp(spot, 0.8, -0.4) * n.out
        if a <= 0:
            continue
        k = clamp(n.since(spot, -0.4) / 5)
        h = 690 if name != "riou" else 600
        plate(S, name, CX + 30 * (k - 0.5) * (1 if i % 2 else -1), 420, h * (1 + 0.04 * k), a, mount="print", uv=uv)
        caps(S, CX, 830, en, zh, a, color=INKBROWN, zcolor=INKBROWN, shadow=0.0)


def verne_moon(S, n):
    t = n.u
    kit.paper(S)
    a = n.window("v_moon", "v_moon|2", 0.8, 0.5, -0.4, -0.55)
    if a > 0:
        # the shot from Florida to the Moon, drawn as an engraver would plot it
        S.sphere("tex_earth", 420, 640, 220, kit.body(0.55, 1.75, 0.15), (-0.5, 0.6, 0.6), alpha=a, mode=1, ink=INKBROWN, paper=PAPER, pitch=95, ambient=0.06)
        kit.moon(S, "victorian", 1530, 300, 150, n.t, a)
        k = clamp((n.t - cues.CANNON) / 6.0)
        if k > 0:
            s = np.linspace(0, k, 80)
            x = mix(560, 1390, s)
            y = mix(560, 340, s) - 260 * np.sin(np.pi * s)
            S.lines([np.stack([x, y], 1)], INKBROWN, 2.0, a, dash=(14, 10))
            S.disc(x[-1], y[-1], 8, INKBROWN, a)
        flash = math.exp(-max(0.0, n.t - cues.CANNON) * 4) * clamp((n.t - cues.CANNON) / 0.12)
        S.glow(560, 560, 160, (1.0, 0.7, 0.3), flash * a)
        label(S, 160, 160, "From the Earth to the Moon", "Jules Verne · 1865", "凡尔纳《从地球到月球》 · 1865年", a, "l", "playfair", 58, INKBROWN, (0.55, 0.15, 0.08), 0.0)
        caps(S, 665, 560, "Florida", "佛罗里达", a, "l", color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
    b = n.ramp("v_moon|2", 0.7, 0.05) * n.out
    plate(S, "splashdown", CX + kit.drift(n, 14), 450, 800, b, mount="print")
    label(S, 160, 360, "Around the Moon", "Jules Verne · 1870", "凡尔纳《环绕月球》 · 1870年", b, "l", "playfair", 58, INKBROWN, (0.55, 0.15, 0.08), 0.0)
    caps(S, 1500, 820, "splashdown in the Pacific", "落入太平洋", b, color=INKBROWN, zcolor=INKBROWN, shadow=0.0)


def verne_real(S, n):
    kit.paper(S, (0.86, 0.80, 0.68))
    a = n.ramp("v_real|1", 0.9, -0.5) * n.out
    w1 = plate(S, "uss_nautilus", 560, 420, 520, a, mount="mat")
    caps(S, 560, 740, "USS Nautilus · 1954", "鹦鹉螺号核潜艇 · 1954年", a, color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
    b = n.ramp("v_real|2", 0.9, -0.4) * n.out
    plate(S, "apollo8_rocket", 1400, 420, 520, b, mount="mat")
    caps(S, 1400, 740, "Apollo 8 · 1968", "阿波罗8号 · 1968年", b, color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
    c = n.window("v_real", "v_real|1", 0.6, 0.6, -0.3, -0.3)
    S.text(CX, 470, "a century later", 80, "playfair", INKBROWN, c)
    S.text(CX, 560, "一个世纪后", 44, "hanbold", INKBROWN, c, spacing=0.3)


def robida(S, n):
    a = n.window("v_robida", "v_robida|3", 0.9, 0.8, -0.4, -0.3)
    kit.paper(S)
    if a > 0:
        p = smooth(clamp(n.since("v_robida", 0.0) / 9.0))
        S.cover("robida_opera", (mix(0.2, 0.8, p), 0.45), 1.25, a)
        S.gradient(0, 420, (0.08, 0.05, 0.03), 0.85 * a, 0.0)
        label(S, 140, 150, "Leaving the Opera in the Year 2000", "Albert Robida · about 1882", "罗比达《2000年的歌剧散场》 · 约1882年", a * n.ramp("v_robida|1", 0.8, -0.2), "l", "playfair", 50, IVORY, (1.0, 0.85, 0.55))
    b = n.ramp("v_robida|3", 1.0, -0.4) * n.out
    plate(S, "robida_tele", 1240, 460, 760, b, mount="print")
    label(S, 220, 380, "Le Vingtième Siècle", "Albert Robida · 1883", "罗比达《二十世纪》 · 1883年", b, "l", "playfair", 60, INKBROWN, (0.55, 0.15, 0.08), 0.0)
    caps(S, 220, 560, "the téléphonoscope", "电传视镜", b, "l", color=INKBROWN, zcolor=INKBROWN, shadow=0.0)


def wells(S, n):
    kit.paper(S)
    a = n.intro(0, 0.9) * n.out
    pw = plate(S, "wells", 600 + kit.drift(n), 460, 800, a, mount="mat", uv=(0.12, 0.02, 0.88, 0.98))
    label(S, 600 + pw / 2 + 64, 400, "H. G. Wells", "1866 – 1946", "H·G·威尔斯", a, "l", "playfair", 74, INKBROWN, (0.55, 0.15, 0.08), 0.0)


def timemachine(S, n):
    kit.paper(S)
    a = n.window("v_time", "v_time|1", 0.8, 0.8, -0.4, -0.2)
    pw = plate(S, "timemachine", 520, 470, 760, a, mount="mat")
    label(S, 520 + pw / 2 + 64, 300, "The Time Machine", "H. G. Wells · 1895", "威尔斯《时间机器》 · 1895年", a, "l", "playfair", 62, INKBROWN, (0.55, 0.15, 0.08), 0.0)
    a0, a1 = cues.DIAL
    k = clamp((n.t - a0) / (a1 - a0))
    S.text(1300, 560, "A.D.", 34, "playfair", INKBROWN, a * ease(n.since("v_time", 1.6) / 0.6))
    kit.counter(S, 1300, 660, 1895, 802701, k, 120, "playfair", INKBROWN, a * ease(n.since("v_time", 1.6) / 0.6))
    # above and below
    b = n.ramp("v_time|1", 1.0, -0.3) * n.out
    if b > 0:
        S.rect(0, 0, W, H, PAPER, b)
        S.rect(0, 0, W, 470, (0.98, 0.92, 0.76), b)
        S.glow(CX, 120, 500, (1.0, 0.85, 0.5), 0.25 * b)
        S.rect(0, 470, W, H, (0.10, 0.07, 0.05), b)
        g = np.random.default_rng(2)
        for x in g.uniform(150, W - 150, 9):
            S.rect(x - 14, 470, x + 14, 900, (0.04, 0.03, 0.02), b)
            S.glow(x, 880, 50, (1.0, 0.55, 0.25), 0.5 * b * (0.7 + 0.3 * math.sin(n.t * 3 + x)))
        S.line([(0, 470), (W, 470)], INKBROWN, 3, b)
        e = n.ramp("v_time|2", 0.8, -0.2) * b
        S.text(CX, 300, "the Eloi", 80, "playfair", INKBROWN, e)
        S.text(CX, 380, "埃洛伊人 · 地面上", 36, "hanbold", INKBROWN, e, spacing=0.2)
        S.text(CX, 620, "the Morlocks", 80, "playfair", (1.0, 0.75, 0.45), e)
        S.text(CX, 700, "莫洛克人 · 地底下", 36, "hanbold", (1.0, 0.75, 0.45), e, spacing=0.2)


def martians(S, n):
    kit.paper(S)
    a = n.window("v_martians", "v_martians|2", 1.0, 0.9, -0.4, 0.3)
    p = smooth(n.p)
    plate(S, "martians", CX + 270, 440, mix(740, 790, p), a, mount="print")
    label(S, 140, 200, "The War of the Worlds", "H. G. Wells · 1898", "威尔斯《世界大战》 · 1898年", a, "l", "playfair", 58, INKBROWN, (0.55, 0.15, 0.08), 0.0)
    caps(S, 140, 360, "illustration: Henrique Alvim Corrêa, 1906", "插图：阿尔维姆·科雷亚，1906年", a * 0.9, "l", size=18, color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
    b = n.ramp("v_martians|2", 1.0, 0.0) * n.out
    S.rect(0, 0, W, H, PAPER, b * 0.85)
    S.text(CX, 440, "Tasmania", 96, "playfair", INKBROWN, b)
    S.text(CX, 530, "塔斯马尼亚", 46, "hanbold", INKBROWN, b, spacing=0.3)
    caps(S, CX, 610, "where European settlers had all but destroyed the island's people", "欧洲殖民者几乎消灭了这里的原住民", b, color=(0.55, 0.15, 0.08), zcolor=INKBROWN, shadow=0.0)


def two_roads(S, n):
    kit.paper(S)
    a = n.window("v_paths", "v_paths|1", 0.8, 0.8, -0.4, -0.2)
    plate(S, "verne", 640, 450, 640, a, mount="mat")
    plate(S, "wells", 1280, 450, 640, a, mount="mat", uv=(0.12, 0.02, 0.88, 0.98))
    b = n.ramp("v_paths|1", 1.0, -0.3) * n.out
    if b > 0:
        k = clamp(n.since("v_paths|1", -0.3) / 2.5)
        s = np.linspace(0, smooth(k), 60)
        for side in (-1, 1):
            x = CX + side * 500 * s ** 1.4
            y = 860 - 450 * s
            S.lines([np.stack([x, y], 1)], INKBROWN, 3.0, b)
        S.line([(CX, 900), (CX, 860)], INKBROWN, 3.0, b)
        caps(S, CX - 500, 250, "the adventure of the possible", "可能性的冒险", b * n.ramp("v_paths|2", 0.6, -0.2), color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
        caps(S, CX + 500, 250, "the warning", "对未来的警告", b * n.ramp("v_paths|3", 0.6, -0.2), color=INKBROWN, zcolor=INKBROWN, shadow=0.0)
        S.text(CX - 500, 160, "Verne", 64, "playfair", INKBROWN, b * n.ramp("v_paths|2", 0.6, -0.2))
        S.text(CX + 500, 160, "Wells", 64, "playfair", INKBROWN, b * n.ramp("v_paths|3", 0.6, -0.2))


# ------------------------------------------------------------------ IV machines and dreams


def film_frame(S, tex, x, y, h, alpha, round_=True):
    """A projected frame: picture inside a soft-cornered black mask."""
    w = h * tex.width / tex.height if not isinstance(tex, str) else kit.framesize(S, tex, h)
    S.rect(x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6, (0, 0, 0), alpha)
    S.image(tex, x, y, w, h, alpha, soft=0.02)
    return w


def melies(S, n):
    S.rect(0, 0, W, H, (0.03, 0.03, 0.03))
    a = n.window("m_melies", "m_melies|2", 0.9, 0.5, -0.4, -0.55)
    plate(S, "melies_cannon", CX, 400, 640, a, mount="dark", border=(0.8, 0.8, 0.8))
    label(S, 520, 790, "A Trip to the Moon", "Georges Méliès · 1902", "梅里爱《月球旅行记》 · 1902年", a * n.ramp("m_melies|1", 0.8, -0.2), "l", "deco", 52, IVORY, IVORY)
    b = n.ramp("m_melies|2", 0.6, 0.0) * n.out
    if b > 0:
        clip = clamp(n.since("m_melies|2", -0.4), 0, 40)
        tex = S.film("melies_film", clip)
        film_frame(S, tex, CX, 470, 860, b)


def rokeya(S, n):
    S.rect(0, 0, W, H, (0.04, 0.04, 0.04))
    a = n.window("m_rokeya", "m_rokeya|1", 0.8, 0.8, -0.4, 0.0)
    pw = plate(S, "rokeya", 600, 470, 760, a, mount="mat")
    label(S, 600 + pw / 2 + 64, 380, "Sultana’s Dream", "Rokeya Sakhawat Hossain · 1905", "罗琪雅《苏尔塔娜之梦》 · 1905年", a, "l", "deco", 64, IVORY, IVORY)
    # Ladyland: a sun that powers the country, and air-cars gliding across it
    b = n.ramp("m_rokeya|1", 1.0, -0.4) * n.out
    if b > 0:
        S.rect(0, 0, W, H, (0.06, 0.06, 0.06), b)
        cx, cy = CX, 760
        for k in range(36):
            ang = math.pi + k * math.pi / 35
            S.line([(cx + 170 * math.cos(ang), cy + 170 * math.sin(ang)), (cx + 900 * math.cos(ang), cy + 900 * math.sin(ang))], IVORY, 2.0, 0.35 * b)
        S.disc(cx, cy, 160, IVORY, b)
        S.rect(0, cy, W, H, (0.06, 0.06, 0.06), b)
        S.line([(0, cy), (W, cy)], IVORY, 2, b)
        for i in range(6):
            x = (n.t * (70 + 25 * i) + i * 380) % (W + 400) - 200
            y = 280 + i * 62
            s = 1.7 - 0.12 * i
            S.fill([(x - 70 * s, y), (x + 60 * s, y - 14 * s), (x + 90 * s, y), (x + 60 * s, y + 14 * s)], IVORY, 0.9 * b)
            S.line([(x - 40 * s, y - 26 * s), (x + 40 * s, y - 26 * s)], IVORY, 2, 0.8 * b)
            S.line([(x, y - 14 * s), (x, y - 26 * s)], IVORY, 2, 0.8 * b)
        caps(S, CX, 160, "Ladyland", "女儿国", b, color=IVORY)


def forster(S, n):
    S.rect(0, 0, W, H, (0.03, 0.03, 0.03))
    a = n.window("m_forster", "m_forster|1", 0.8, 0.8, -0.4, 0.0)
    pw = plate(S, "forster", 560, 470, 760, a, mount="mat")
    label(S, 560 + pw / 2 + 64, 380, "The Machine Stops", "E. M. Forster · 1909", "福斯特《大机器停止》 · 1909年", a, "l", "deco", 64, IVORY, IVORY)
    b = n.ramp("m_forster|1", 1.0, -0.4) * n.out
    if b > 0:
        S.rect(0, 0, W, H, (0.02, 0.02, 0.02), b)
        r = 92
        rows = []
        for j in range(-1, 8):
            for i in range(-1, 13):
                x = i * r * 1.75 + (j % 2) * r * 0.875 + (n.t * 10) % (r * 1.75) - 60
                y = j * r * 1.5 + 40
                hexa = [(x + r * math.cos(k * math.pi / 3 + math.pi / 6), y + r * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
                rows.append(hexa)
                on = 0.5 + 0.5 * math.sin(i * 1.7 + j * 2.3 + n.t * 0.8)
                S.rect(x - 34, y - 24, x + 34, y + 20, (0.9, 0.9, 0.85), (0.25 + 0.55 * on) * b)
                S.disc(x, y + 2, 10, (0.1, 0.1, 0.1), 0.8 * b * on)
                S.disc(x, y + 22, 18, (0.1, 0.1, 0.1), 0.8 * b * on)
        S.lines(rows, IVORY, 1.4, 0.5 * b, closed=True)
        dim = n.ramp("m_forster|2", 2.5, 0.5)
        S.rect(0, 0, W, H, (0, 0, 0), 0.25 * dim * b)


def robots(S, n):
    S.rect(0, 0, W, H, (0.03, 0.03, 0.03))
    a = n.window("m_robot", "m_robot|2", 0.8, 0.6, -0.4, -0.3)
    pw = plate(S, "rur_cover", 460, 430, 660, a, mount="mat")
    plate(S, "capeks", 1480, 400, 520, a * n.ramp("m_robot|1", 0.8, -0.3), mount="mat")
    label(S, 460 + pw / 2 + 64, 300, "R.U.R.", "Karel Čapek · 1920", "恰佩克《罗素姆的万能机器人》", a, "l", "deco", 60, IVORY, IVORY)
    caps(S, 1480, 700, "Karel and Josef Čapek", "卡雷尔与约瑟夫·恰佩克", a * n.ramp("m_robot|1", 0.8, -0.3) * 0.9, size=18, color=IVORY)
    b = n.ramp("m_robot|2", 0.6, -0.3) * n.out
    if b > 0:
        kit.kenburns(S, "rur_robots", n, 1.0, 1.08, (0.5, 0.42), (0.5, 0.40), b)
        S.text(CX, 820, "ROBOT", 150, "deco", IVORY, b * n.ramp("m_robot|2", 0.8, 0.2), spacing=0.25, shadow=0.7)
        caps(S, CX, 920 - 20, "from robota, forced labour", "源自捷克语“苦役”", b * n.ramp("m_robot|2", 0.8, 0.6), color=IVORY)


def glass_city(S, n):
    S.rect(0, 0, W, H, (0.03, 0.03, 0.03))
    a = n.window("m_we", "m_we|1", 0.8, 0.8, -0.4, -0.2)
    pw = plate(S, "zamyatin", 560, 470, 760, a, mount="mat")
    label(S, 560 + pw / 2 + 64, 380, "We", "Yevgeny Zamyatin · 1920–21", "扎米亚京《我们》 · 1920–1921年", a, "l", "deco", 80, IVORY, IVORY)
    b = n.ramp("m_we|1", 1.0, -0.4) * n.out
    if b > 0:
        S.rect(0, 0, W, H, (0.02, 0.02, 0.02), b)
        horizon = 420
        vx = CX + 200 * math.sin(n.t * 0.1)
        lines = []
        g = np.random.default_rng(6)
        for col in range(-7, 8):
            for depth in (1.0, 1.6, 2.6):
                x0 = vx + col * 260 / depth
                w = 90 / depth
                top = horizon - 520 / depth
                bot = horizon + 600 / depth
                lines.append([(x0 - w, top), (x0 + w, top), (x0 + w, bot), (x0 - w, bot)])
                for k in range(1, 10):
                    yk = top + (bot - top) * k / 10
                    lines.append([(x0 - w, yk), (x0 + w, yk)])
        S.lines(lines, IVORY, 1.1, 0.45 * b, closed=False)
        for k in range(14):
            x = g.uniform(200, W - 200)
            y = g.uniform(250, 800)
            num = f"{'DIOU'[k % 4]}-{g.integers(100, 999)}"
            S.text(x, y, num, 26, "deco", IVORY, 0.55 * b * (0.5 + 0.5 * math.sin(n.t + k)))
        S.text(CX, 160, "D-503", 72, "deco", IVORY, b * n.ramp("m_we|1", 0.8, 0.5), spacing=0.2)


def rockets(S, n):
    S.rect(0, 0, W, H, (0.03, 0.03, 0.03))
    a = n.window("m_rockets|1", "m_rockets|2", 0.7, 0.5, -0.2, -0.5)
    plate(S, "tsiolkovsky", 480, 450, 700, a, mount="mat")
    plate(S, "tsiol_rocket", 1260, 380, 300, a * n.ramp("m_rockets|1", 0.8, 1.2), mount="mat")
    label(S, 880, 640, "Konstantin Tsiolkovsky", "1857 – 1935 · the rocket equation, 1903", "齐奥尔科夫斯基 · 1903年提出火箭方程", a, "l", "deco", 50, IVORY, IVORY)
    pre = n.window("m_rockets", "m_rockets|1", 0.6, 0.5, -0.3, -0.6)
    S.text(CX, 470, "from the page to the launch pad", 64, "deco", IVORY, pre)
    S.text(CX, 560, "从书页到发射架", 40, "hanlight", IVORY, pre, spacing=0.3)
    b = n.ramp("m_rockets|2", 0.8, 0.0) * n.out
    pw = plate(S, "goddard", 700, 460, 820, b, mount="mat")
    label(S, 700 + pw / 2 + 64, 380, "Robert Goddard", "16 March 1926", "戈达德 · 第一枚液体燃料火箭", b, "l", "deco", 56, IVORY, IVORY)


def luxun(S, n):
    S.rect(0, 0, W, H, (0.05, 0.045, 0.04))
    a = n.intro(0, 1.0) * n.out
    pw = plate(S, "luxun", 470, 460, 760, a, mount="mat")
    label(S, 470 + pw / 2 + 64, 210, "Lu Xun", "1881 – 1936", "鲁迅 · 1903年译《月界旅行》", a, "l", "deco", 64, IVORY, IVORY)
    # his words, brushed column by column, right to left
    cols = ["导中国人群以进行", "必自科学小说始"]
    k = clamp(n.since("m_luxun|1", -0.3) / 5.5)
    for c, text in enumerate(cols):
        x = 1500 - c * 160
        for i, ch in enumerate(text):
            share = clamp(k * (len(cols[0]) + len(cols[1])) - (c * len(cols[0]) + i))
            S.text(x, 360 + i * 92, ch, 88, "brush", IVORY, a * ease(share), shadow=0.5)
