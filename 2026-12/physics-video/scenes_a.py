"""Shots of the opening, the title, motion and gravity."""

import math
from functools import lru_cache

import numpy as np

import cues
from engine import AMBER, CHROME, COPPER, CYAN, DIMAMBER, GOLDMETAL, IVORY, RED, STEEL, Camera, H, Scene, W, clamp, ease, mix, orbit_cam, smooth
from kit import (CX, CY, DEG, DUSK, Now, big, body, drops_to_sources, earth, falling, framed, label, lerp2, note, photo, plate, portrait)
from timeline import when

# ------------------------------------------------------------------ opening


def opening(S, n):
    """A drop falls into still water; rings spread and cross."""
    p = smooth(clamp((n.t - 0.5) / 22.0))
    cam = Camera((0.35 * p, mix(0.42, 1.25, p), mix(1.75, 2.7, p)), (0.0, 0.0, mix(-0.1, -0.35, p)), mix(30, 40, p))
    src = drops_to_sources(cues.OPENING, n.t, amp=0.045)
    S.water(cam, src, n.t, tiles=0.22, caustic=0.004, extent=9.0, drop=falling(cues.OPENING, n.t), **DUSK)


def sun_shine(S, n):
    """A shining star: the Sun in ultraviolet."""
    photo(S, "sun", n, 1.05, 1.22, (0.5, 0.5), (0.47, 0.46), exposure=1.05)
    S.gradient(0, H, (0, 0, 0), 0.0, 0.25)
    label(S, CX, 120, "the Sun · NASA SDO", "太阳 · 美国宇航局太阳动力学天文台", n.ramp("o_ask|2", 1.0, 0.5) * n.out, size=17)


EQUATIONS = [
    (r"F = ma", 0.22, 0.30, 1.0, AMBER), (r"E = mc^2", 0.70, 0.24, 1.1, IVORY), (r"F = G\,\frac{m_1 m_2}{r^2}", 0.43, 0.62, 0.8, IVORY),
    (r"\nabla \cdot \mathbf{E} = \frac{\rho}{\varepsilon_0}", 0.80, 0.58, 0.75, CYAN), (r"i\hbar\,\frac{\partial \psi}{\partial t} = \hat{H}\psi", 0.18, 0.74, 0.8, CYAN),
    (r"S = k \log W", 0.60, 0.82, 0.7, AMBER), (r"p = mv", 0.08, 0.48, 0.6, IVORY), (r"E = hf", 0.90, 0.38, 0.6, AMBER),
    (r"\Delta x\,\Delta p \geq \frac{\hbar}{2}", 0.37, 0.16, 0.6, IVORY),
    (r"G_{\mu\nu} = \frac{8\pi G}{c^4}\,T_{\mu\nu}", 0.62, 0.44, 0.75, IVORY), (r"\nabla \times \mathbf{B} = \mu_0 \mathbf{J} + \mu_0\varepsilon_0 \frac{\partial \mathbf{E}}{\partial t}", 0.30, 0.90, 0.55, CYAN),
]


def equations(S, n):
    """The language of mathematics: laws of physics drift in the dark at different depths."""
    S.rect(0, 0, W, H, (0.008, 0.012, 0.022))
    S.glow(CX, CY, 900, (0.05, 0.07, 0.11), 1.0)
    for i, (tex, x, y, depth, col) in enumerate(EQUATIONS):
        a = ease((n.u - 0.25 * i) / 1.4) * (1 - ease((n.t - n.b + 0.3) / 0.9))
        drift = n.u * 14 * depth
        S.formula(x * W + drift - 60, y * H, tex, round(70 * depth), col, a * mix(0.45, 1.0, depth), glow=0.15)


def earth_whole(S, n):
    """The astonishing thing is that it works: the whole Earth."""
    photo(S, "earth17", n, 1.0, 1.12, (0.5, 0.52), (0.5, 0.5), box=(CX - 600, 0, CX + 600, H), exposure=1.0)
    S.rect(0, 0, CX - 600, H, (0, 0, 0))
    S.rect(CX + 600, 0, W, H, (0, 0, 0))


def solvay(S, n):
    """Curious people: the Solvay Conference of 1927."""
    photo(S, "solvay", n, 1.02, 1.12, (0.5, 0.48), (0.52, 0.42), sat=0.0, exposure=1.05)
    S.gradient(H - 360, H, (0, 0, 0), 0.0, 0.7)
    label(S, CX, 70, "Solvay Conference · Brussels · 1927", "索尔维会议 · 布鲁塞尔 · 1927年", ease((n.u - 0.6) / 1.0) * n.out, size=17)


def night_earth(S, n):
    """Everything we see: the Earth at night from the space station."""
    tex = S.film("night_film", 2.0 + n.u * 0.8)
    S.image(tex, CX, CY, W, W * tex.height / tex.width, exposure=1.5)
    S.gradient(H - 360, H, (0, 0, 0), 0.0, 0.6)
    label(S, CX, 70, "The Earth at night · International Space Station", "夜晚的地球 · 国际空间站", ease((n.u - 0.6) / 1.0) * n.out, size=17)


# ------------------------------------------------------------------ title


def title(S, n):
    drops = cues.CARD_DROPS["title"]
    yaw = 0.12 * n.u
    cam = Camera((math.sin(yaw * DEG) * 3.0, 1.15, math.cos(yaw * DEG) * 3.0), (0, 0, -0.6), 40)
    S.water(cam, drops_to_sources(drops, n.t), n.t, tiles=0.0, caustic=0.0014, extent=7.0, **DUSK)
    S.gradient(0, H, (0, 0, 0), 0.45, 0.0)
    a = ease((n.u - 0.8) / 1.6) * (1 - ease((n.t - n.b + 0.4) / 1.0))
    S.text(CX, CY - 90, "How the World Works", 132, "title", IVORY, a, spacing=0.02, shadow=0.6)
    S.text(CX, CY + 40, "万  物  之  理", 60, "hanlight", AMBER, a, spacing=0.1, shadow=0.6)
    w = 260 * ease((n.u - 1.4) / 1.8)
    S.line([(CX - w, CY + 108), (CX + w, CY + 108)], AMBER, 1.2, 0.8 * a)
    S.text(CX, CY + 152, "AN INTRODUCTION TO PHYSICS  ·  物理学入门", 25, "sans", IVORY, a * 0.95, spacing=0.22, shadow=0.6)


PLAN = [("I", "Motion", "运动"), ("II", "Gravity", "引力"), ("III", "Energy", "能量"), ("IV", "Heat", "热"), ("V", "Electricity and magnetism", "电与磁"),
        ("VI", "Waves and light", "波与光"), ("VII", "Relativity", "相对论"), ("VIII", "The quantum", "量子"), ("IX", "Inside matter", "物质深处"),
        ("X", "What we don't know", "未解之谜")]
PLAN_AT = ["t_plan", "t_plan", "t_plan", "t_plan", "t_plan|1", "t_plan|1", "t_plan|2", "t_plan|2", "t_plan|3", "t_plan|3"]


def plan(S, n):
    """The road ahead: ten chapters lighting up as they are named."""
    drops = cues.CARD_DROPS["title"]
    cam = Camera((math.sin(0.12 * (n.t - when("#title")) * DEG) * 3.0, 1.15, 3.0), (0, 0, -0.6), 40)
    S.water(cam, drops_to_sources(drops, n.t), n.t, tiles=0.0, caustic=0.0014, extent=7.0, **DUSK)
    S.rect(0, 0, W, H, (0, 0, 0), 0.55)
    for i, (num, en, zh) in enumerate(PLAN):
        col, row = i % 5, i // 5
        x, y = 260 + col * 350, 380 + row * 260
        a = n.ramp(PLAN_AT[i], 0.9, 0.35 * (i % (4 if i < 4 else 2)) + 0.2) * n.out
        S.text(x, y - 56, num, 24, "serif", AMBER, a, spacing=0.2, shadow=0.5)
        S.line([(x - 40 * a, y - 30), (x + 40 * a, y - 30)], AMBER, 1.0, 0.6 * a)
        size = 40 if len(en) < 18 else 31
        S.text(x, y + 6, en, size, "serif", IVORY, a, shadow=0.6)
        S.text(x, y + 52, zh, 24, "han", AMBER, a * 0.9, spacing=0.2, shadow=0.5)


# ------------------------------------------------------------------ motion


def stars_bg(S, seed=3, n=500, alpha=1.0, t=0.0):
    """A faint field of stars that twinkle gently."""
    rng = np.random.default_rng(seed)
    xy = np.stack([rng.uniform(0, W, n), rng.uniform(0, H, n)], 1)
    b = rng.uniform(0.05, 0.5, n) ** 2 * (1 + 0.45 * np.sin(t * rng.uniform(1.5, 4.0, n) + rng.uniform(0, 6.3, n)))
    S.points(xy, np.ones((n, 3)) * np.array([0.9, 0.93, 1.0]), rng.uniform(2.5, 5.0, n), b, alpha)


def aristotle(S, n):
    """Aristotle's physics: heavy things fall faster, and moving things stop."""
    S.rect(0, 0, W, H, (0.010, 0.012, 0.020))
    portrait(S, "aristotle", 470, 470, 640, ease(n.u / 1.0) * n.out, "Aristotle", "亚里士多德", "384–322 BC", drift=n.p)
    x0, ground = 1000, 780
    a1 = n.window("m_aristotle|1", "m_aristotle|2", 0.8, 0.6, -0.2, -0.1)
    if a1 > 0:
        u = max(0.0, n.since("m_aristotle|1", 0.5))
        for k, (x, r, speed, col) in enumerate(((x0 + 120, 34, 260.0, IVORY), (x0 + 420, 13, 80.0, AMBER))):
            y = min(ground - r, 320 + speed * (u % 3.4))
            S.disc(x, y, r, col, a1 * 0.9)
            S.line([(x, 320), (x, y - r - 6)], col, 1.0, a1 * 0.3, dash=(5, 7))
        S.line([(x0 - 60, ground), (x0 + 600, ground)], DIMAMBER, 1.2, a1)
        label(S, x0 + 120, ground + 50, "heavy", "重", a1, size=18)
        label(S, x0 + 420, ground + 50, "light", "轻", a1, size=18)
        note(S, x0 + 270, 230, "“Heavy things fall faster”", "“重的东西下落得更快”", a1, size=34)
    a2 = n.ramp("m_aristotle|2", 0.8, -0.1) * n.out
    if a2 > 0:
        u = max(0.0, n.since("m_aristotle|2", 0.6))
        travel = 420 * (1 - math.exp(-u * 0.9))
        S.line([(x0 - 60, ground), (x0 + 600, ground)], DIMAMBER, 1.2, a2)
        S.rect(x0 + travel - 40, ground - 70, x0 + travel + 40, ground, (0.85, 0.62, 0.35), a2 * 0.9)
        if u < 2.5:
            S.arrow((x0 + travel - 120, ground - 35), (x0 + travel - 50, ground - 35), IVORY, 2.0, a2 * (1 - u / 2.5))
        note(S, x0 + 270, 230, "“Without a push, motion stops”", "“没有推力，运动就会停止”", a2, size=34)


def ramp_frame():
    """Geometry of Galileo's ramp: the board, its rails and the five gates."""
    L, tilt = 1.9, 7.0 * DEG
    top = np.array([-L / 2, 0.30, 0.0])
    down = np.array([math.cos(tilt), -math.sin(tilt), 0.0])
    up = np.array([math.sin(tilt), math.cos(tilt), 0.0])
    return L, tilt, top, down, up


def galileo_ramp(S, n, go):
    """Galileo's inclined plane: a ball rolls past gates at 1, 4, 9 and 16 units, one second apart."""
    L, tilt, top, down, up = ramp_frame()
    unit = (L - 0.12) / 19.0
    r = 0.032
    sc = Scene()
    mid = top + down * L / 2
    sc.box(tuple(mid - up * 0.02), (L / 2 + 0.04, 0.018, 0.09), (0.36, 0.22, 0.12), 5, turn=-tilt)
    for z in (-0.024, 0.024):
        a, b = top + up * 0.004 + np.array([0, 0, z]), top + down * L + up * 0.004 + np.array([0, 0, z])
        sc.capsule(tuple(a), tuple(b), 0.006, (0.75, 0.60, 0.40), 2)
    for k in (1, 2, 3, 4):
        g = top + down * (0.05 + unit * k * k) + up * (r + 0.004)
        sc.torus(tuple(g), 0.062, 0.0045, GOLDMETAL, 2, axis=0)
        sc.capsule(tuple(g - up * 0.062 + np.array([0, 0, 0.05])), tuple(top + down * (0.05 + unit * k * k) - up * 0.01 + np.array([0, 0, 0.05])), 0.004, GOLDMETAL, 2)
    sc.box(tuple(top + down * (L - 0.01) + up * 0.03), (0.01, 0.03, 0.07), (0.30, 0.18, 0.10), 5, turn=-tilt)
    for leg in (top + down * 0.1, top + down * (L - 0.1)):
        sc.box((leg[0], (leg[1] - 0.03) / 2, 0.0), (0.02, max(0.01, (leg[1] - 0.03) / 2), 0.06), (0.30, 0.18, 0.10), 5)
    s = cues.ramp_distance(n.t, go)
    ball = top + down * (0.05 + unit * s) + up * (r + 0.006)
    sc.sphere(tuple(ball), r, CHROME, 2)
    drift = 4 * smooth(n.p)
    cam = orbit_cam((0.05, 0.16, 0.0), 2.25, 12 + drift, 13, 34)
    S.studio(cam, sc, key_dir=(-0.35, 1.0, 0.55), spot=(0.0, 0.0, 0.0, 1.5), grid=0.0, floor_col=(0.03, 0.033, 0.04), fog=0.06)
    for k in (1, 2, 3, 4):
        g = top + down * (0.05 + unit * k * k) + up * 0.13
        x, y = cam.project([g])[0]
        lit = ease((n.t - (go + k * cues.RAMP_STEP)) / 0.35)
        S.text(x, y - 18, str(k * k), 40, "serif", AMBER, 0.25 + 0.75 * lit, shadow=0.6)
        S.text(x, y + 22, f"{k} s", 18, "sans", IVORY, lit * 0.85, spacing=0.1, shadow=0.6)
        if lit > 0:
            S.glow(*cam.project([top + down * (0.05 + unit * k * k) + up * (r + 0.004 + 0.062)])[0], 26, AMBER, (1 - ease((n.t - go - k * cues.RAMP_STEP) / 0.8)) * 0.7)
    return cam


def galileo(S, n):
    """Galileo, then his ramp."""
    a = 1 - n.ramp("m_galileo|1", 0.9, -0.6)
    if a < 1:
        galileo_ramp(S, n, cues.RAMP_GO)
        S.text(CX, 120, "distance in equal times", 22, "sans", IVORY, (1 - a) * 0.8, spacing=0.18, shadow=0.6)
        S.text(CX, 156, "相等时间内走过的距离", 20, "hansans", AMBER, (1 - a) * 0.8, spacing=0.12, shadow=0.6)
    if a > 0:
        S.rect(0, 0, W, H, (0.010, 0.012, 0.020), a)
        portrait(S, "galileo", CX, 470, 640, a * ease(n.u / 0.8), "Galileo Galilei", "伽利略", "1564–1642", drift=n.p)


def galileo_square(S, n):
    """The same roll again, with its law."""
    galileo_ramp(S, n, cues.RAMP_AGAIN)
    a = n.ramp("m_galileo|3", 1.0, 1.5) * n.out
    plate(S, CX - 260, 70, CX + 260, 210, a)
    S.formula(CX, 140, r"d \;\propto\; t^{\,2}", 60, AMBER, a)


def feather(S, n):
    """Apollo 15: the hammer and the feather fall together on the Moon."""
    S.rect(0, 0, W, H, (0.006, 0.007, 0.010))
    clip = 30.6 + (n.t - when("m_feather"))
    tex = S.film("feather_film", clamp(clip, 0.0, 46.5))
    a = ease(n.u / 0.8) * n.out
    framed(S, tex, CX, 470, 640, a, uv=(0.02, 0.02, 0.98, 0.98))
    label(S, CX, 850, "Apollo 15 · the Moon · 1971", "阿波罗15号 · 月球 · 1971年", a, size=17)


def inertia(S, n):
    """A ball on a smooth floor rolls on and on; on felt it soon stops."""
    v = 0.55
    x = v * n.u
    sc = Scene()
    r = 0.05
    sc.sphere((x, r, 0.0), r, (0.78, 0.40, 0.14), 1)
    f = n.ramp("m_inertia|3", 1.0, -0.2)
    if f > 0:
        u0 = when("m_inertia|3", -0.3) - n.a
        d = max(0.0, n.u - u0)
        stop = v * v / (2 * 0.35)
        xf = v * u0 + (v * d - 0.5 * 0.35 * d * d if d < v / 0.35 else stop)
        sc.sphere((xf + 0.25, r, 0.28), r, (0.50, 0.56, 0.66), 1)
        sc.box((v * u0 + 3.0, 0.002, 0.28), (3.5, 0.002, 0.09), (0.16, 0.06, 0.05), 0)
    cam = Camera((x - 0.55, 0.42, 1.35), (x + 0.1, 0.05, -0.1), 34)
    S.studio(cam, sc, key_dir=(-0.3, 1.0, 0.5), grid=0.25, floor_col=(0.03, 0.035, 0.045), fog=0.09, floor_refl=0.7)
    bx, by = cam.project([(x, r, 0)])[0]
    a = n.ramp("m_inertia|2", 0.8, -0.2) * (1 - f)
    S.arrow((bx + 60, by - 90), (bx + 220, by - 90), AMBER, 2.2, a * 0.9)
    label(S, bx + 140, by - 130, "keeps rolling", "一直滚下去", a, size=17)
    if f > 0:
        label(S, CX, 120, "smooth floor  ·  felt", "光滑地面  ·  毛毡", f * n.out, size=18)


LAWS = [("I", "An object keeps its motion", "unless a force acts on it", "物体保持原来的运动状态，除非受到力的作用", None),
        ("II", "Force equals mass times acceleration", "", "力等于质量乘以加速度", r"F = m\,a"),
        ("III", "Every push has an equal push back", "", "作用力与反作用力大小相等、方向相反", r"F_{AB} = -F_{BA}")]


def newton(S, n):
    """Newton and his three laws."""
    S.rect(0, 0, W, H, (0.010, 0.012, 0.020))
    a0 = ease(n.u / 0.9) * n.out
    portrait(S, "newton", 430, 470, 640, a0, "Isaac Newton", "艾萨克·牛顿", "1643–1727", drift=n.p)
    for i, (num, en, en2, zh, tex) in enumerate(LAWS):
        a = n.ramp(f"m_newton|{i + 1}", 0.8, -0.2) * n.out
        y = 250 + i * 250
        S.text(860, y - 40, num, 40, "serif", AMBER, a, shadow=0.5)
        S.line([(860, y - 4), (860 + 60 * a, y - 4)], AMBER, 1.0, 0.7 * a)
        S.text(950, y - 40, en, 38, "serif", IVORY, a, "l", shadow=0.5)
        if en2:
            S.text(950, y + 4, en2, 38, "serif", IVORY, a, "l", shadow=0.5)
        S.text(950, y + (52 if en2 else 8), zh, 24, "hansans", AMBER, a * 0.85, "l", spacing=0.08, shadow=0.5)
        if tex:
            S.formula(950, y + 70, tex, 46, IVORY, a, "l")


def rocket(S, n):
    """Artemis I lifts off: gas goes down, the rocket goes up."""
    tex = S.film("launch_film", 34.0 + n.u * 0.9)
    S.image(tex, CX, CY, W, W * tex.height / tex.width)
    S.gradient(H - 300, H, (0, 0, 0), 0.0, 0.5)
    label(S, 220, 70, "Artemis I · 2022", "阿耳忒弥斯一号 · 2022年", ease((n.u - 0.5) / 1.0) * n.out, size=17, anchor="l")
    a1 = n.ramp("m_rocket|1", 0.6) * n.out
    a2 = n.ramp("m_rocket|2", 0.6) * n.out
    S.arrow((1620, 520), (1620, 760), AMBER, 2.4, a1)
    label(S, 1620, 800, "gas pushed down", "气体被向下推", a1, size=17)
    S.arrow((1620, 450), (1620, 220), IVORY, 2.4, a2)
    label(S, 1620, 175, "rocket pushed up", "火箭被向上推", a2, size=17)


# ------------------------------------------------------------------ gravity


def apple_moon(S, n):
    """The same pull for the apple and the Moon?"""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    stars_bg(S, 5, 600, 0.8, n.t)
    ex, ey, er = 520, 1260, 760
    earth(S, ex, ey, er, spin=0.6 + 0.01 * n.u, tilt=0.2, sun=(0.5, 0.6, 0.62))
    mx, my = 1500 + 40 * math.cos(n.u * 0.05), 300 - 20 * math.sin(n.u * 0.05)
    S.sphere("tex_moon", mx, my, 74, body(0.1, 2.0, 0.0), (-0.7, 0.3, 0.64), limb=0.2)
    a = n.ramp("g_apple|1", 0.8, -0.3)
    u = max(0.0, n.since("g_apple|1", 0.6))
    ax0, ay0 = 880, 420
    ay = ay0 + min(0.5 * 900 * u * u, 75)
    S.disc(ax0, ay, 15, (0.85, 0.16, 0.12), a)
    S.line([(ax0, ay - 15), (ax0 + 3, ay - 27)], (0.4, 0.3, 0.15), 2.0, a)
    S.arrow((ax0, ay + 30), (ax0 - 30, ay + 150), AMBER, 2.0, a * 0.9)
    b = n.ramp("g_apple|2", 0.8, -0.3)
    S.line([(mx, my), (ex, ey)], AMBER, 1.2, b * 0.6, dash=(8, 10))
    S.arrow((mx - 70, my + 50), (mx - 210, my + 160), AMBER, 2.0, b * 0.9)
    q = n.ramp("g_apple|2", 1.0, 1.0) * n.out
    note(S, 1250, 620, "the same force?", "同一种力？", q, size=44)
    label(S, ax0 + 60, ay0 - 40, "apple", "苹果", a * n.out, size=17, anchor="l")
    label(S, mx, my + 120, "Moon", "月球", b * n.out, size=17)


@lru_cache(None)
def cannon_paths():
    """Newton's cannon: shots from a mountain top at rising speeds, integrated in units of the Earth's radius."""
    h = 0.16
    r0 = 1 + h
    vc = math.sqrt(1 / r0)
    out = []
    for f in (0.42, 0.62, 0.78, 0.9, 1.0):
        p, v = np.array([0.0, r0]), np.array([vc * f, 0.0])
        pts, dt = [p.copy()], 0.004
        for _ in range(4000):
            acc = -p / np.linalg.norm(p) ** 3
            v = v + acc * dt
            p = p + v * dt
            pts.append(p.copy())
            if np.linalg.norm(p) < 1.0 or (f == 1.0 and len(pts) > 1650):
                break
        out.append(np.array(pts))
    return out, h


def cannon(S, n):
    """Newton's cannon: faster and faster, until the ball never lands."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    stars_bg(S, 9, 700, 0.8, n.t)
    cx, cy, R = CX, 600, 290
    earth(S, cx, cy, R, spin=1.6 + 0.004 * n.u, tilt=0.3, sun=(-0.3, 0.6, 0.74))
    paths, h = cannon_paths()
    top = (cx, cy - R)
    m = [(cx - 40, cy - R + 10), (cx, cy - R * (1 + h)), (cx + 40, cy - R + 10)]
    S.fill(m, (0.10, 0.09, 0.08), 1.0)
    S.line(m, (0.55, 0.48, 0.40), 1.4, 0.9)
    S.rect(cx - 2, cy - R * (1 + h) - 8, cx + 22, cy - R * (1 + h) + 2, (0.35, 0.32, 0.30), 1.0)
    starts = ["g_cannon|1", "g_cannon|1", "g_cannon|1", "g_cannon|2", "g_cannon|2"]
    shifts = [0.2, 1.6, 3.0, 0.2, 2.2]
    for i, path in enumerate(paths):
        u = n.since(starts[i], shifts[i])
        if u < 0:
            continue
        speed = 0.9 if i < 4 else 0.55
        k = min(len(path), int(u / speed * len(path) * (1.0 if i < 4 else 0.35))) if i < 4 else int(u * 300)
        pts = path[: max(2, min(k, len(path)))] if i < 4 else np.vstack([path] * 4)[: max(2, k)]
        xy = np.stack([cx + pts[:, 0] * R, cy - pts[:, 1] * R], 1)
        col = AMBER if i < 4 else IVORY
        S.line(xy, col, 1.6 if i < 4 else 2.0, 0.8 * n.out)
        if (i < 4 and k < len(path)) or i == 4:
            S.glow(*xy[-1], 16, col, 0.9 * n.out)
            S.disc(*xy[-1], 4, IVORY, n.out)
    a = n.ramp("g_cannon|3", 0.8) * n.out
    label(S, cx + R + 200, cy - R - 40, "orbit", "轨道", a, size=22, anchor="l")


def gravity_law(S, n):
    """Gravity weakens with the square of the distance; one law for apple, Moon, tides and planets."""
    S.rect(0, 0, W, H, (0.008, 0.010, 0.018))
    a = ease((n.u - 0.3) / 1.0) * n.out
    # the Moon falling around the Earth
    ex, ey, R = 420, 520, 230
    earth(S, ex, ey, 70, spin=0.3 + 0.02 * n.u, tilt=0.3, sun=(0.6, 0.4, 0.69), alpha=a)
    th = 0.35 * n.u
    S.circle(ex, ey, R, DIMAMBER, 1.0, a * 0.5, dash=(6, 8))
    mx, my = ex + R * math.cos(th), ey - R * math.sin(th)
    S.sphere("tex_moon", mx, my, 22, body(0.1, 2.0), (ex - mx, my - ey, 120), limb=0.2, alpha=a)
    tx, ty = -math.sin(th), -math.cos(th)
    S.arrow((mx, my), (mx + tx * 110, my + ty * 110), IVORY, 1.6, a * 0.8 * n.ramp("g_law", 0.8, 1.0))
    S.arrow((mx, my), (mx + (ex - mx) * 0.32, my + (ey - my) * 0.32), AMBER, 1.6, a * 0.9 * n.ramp("g_law", 0.8, 1.0))
    label(S, ex, ey + R + 40, "always falling, always missing", "一直在下落，又一直落不到", a * n.ramp("g_law", 0.8, 1.5), size=16)
    # the inverse square
    b = n.ramp("g_law|1", 0.8, -0.2) * n.out
    S.formula(1290, 250, r"F = G\,\frac{m_1\, m_2}{r^{\,2}}", 70, AMBER, b)
    gx, gy, gw, gh = 960, 760, 660, 320
    S.line([(gx, gy - gh), (gx, gy), (gx + gw, gy)], DIMAMBER, 1.2, b)
    rs = np.linspace(0.75, 4.2, 200)
    curve = np.stack([gx + (rs - 0.5) / 3.9 * gw, gy - gh * 0.95 / rs ** 2 * 0.56], 1)
    from kit import grow
    S.line(grow(curve, n.ramp("g_law|1", 2.0, 0.3)), AMBER, 2.0, b)
    for k in (1, 2, 3, 4):
        x, y = gx + (k - 0.5) / 3.9 * gw, gy - gh * 0.95 / k ** 2 * 0.56
        q = b * n.ramp("g_law|1", 0.5, 0.6 + 0.4 * k)
        S.disc(x, y, 6, IVORY, q)
        S.text(x, gy + 34, f"{k}r", 22, "italic", IVORY, q)
        S.text(x + 34, y - 26, ["1", "1/4", "1/9", "1/16"][k - 1], 22, "sans", AMBER, q, "l")
    label(S, gx + gw / 2, gy + 90, "distance  ·  距离", None, b * 0.8, size=16)
    c = n.ramp("g_law|2", 0.8, -0.2) * n.out
    for i, (en, zh) in enumerate((("apple", "苹果"), ("Moon", "月球"), ("tides", "潮汐"), ("planets", "行星"))):
        q = c * n.ramp("g_law|2", 0.5, 0.5 * i)
        label(S, 1050 + i * 160, 860, en, zh, q, size=18)


def neptune(S, n):
    """Uranus strays; the maths points to an unseen planet; Neptune is found."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    stars_bg(S, 12, 700, 0.7, n.t)
    cx, cy = 760, 560
    S.glow(cx, cy, 60, (1.0, 0.85, 0.55), 1.0)
    S.disc(cx, cy, 10, (1.0, 0.95, 0.85), 1.0)
    ru, rn = 260, 430
    a = ease(n.u / 0.8) * n.out
    S.circle(cx, cy, ru, CYAN, 1.2, a * 0.6)
    th_u = 1.9 - 0.12 * n.u
    th_n = 1.25 - 0.05 * n.u
    ux, uy = cx + ru * math.cos(th_u), cy - ru * math.sin(th_u)
    nx, ny = cx + rn * math.cos(th_n), cy - rn * math.sin(th_n)
    b = n.ramp("g_neptune|1", 0.8, -0.2)
    pull = 16 * b
    dx, dy = nx - ux, ny - uy
    L = math.hypot(dx, dy)
    ux2, uy2 = ux + dx / L * pull, uy + dy / L * pull
    S.disc(ux2, uy2, 9, (0.6, 0.9, 1.0), a)
    label(S, ux2 - 30, uy2 + 40, "Uranus", "天王星", a, size=16, anchor="r")
    if b > 0:
        S.disc(ux, uy, 9, CYAN, b * 0.35, ring=1.2)
        label(S, ux - 40, uy - 40, "predicted", "预测位置", b * n.out * 0.8, size=14, anchor="r")
    c = n.ramp("g_neptune|2", 0.8, -0.2) * n.out
    S.circle(cx, cy, rn, AMBER, 1.0, c * 0.5, dash=(6, 8))
    S.line([(ux2, uy2), (nx, ny)], AMBER, 1.2, c * 0.8, dash=(4, 6))
    S.circle(nx, ny, 28 + 4 * math.sin(n.u * 3), AMBER, 1.4, c)
    S.text(nx + 46, ny - 6, "?", 44, "serif", AMBER, c * (1 - n.ramp("g_neptune|3", 0.6, 0.6)), "l")
    d = n.ramp("g_neptune|3", 1.2, 0.5) * n.out
    if d > 0:
        S.image("neptune", 1500, 470, 560 * d ** 0.3, alpha=d, clip=(1500, 470, 268))
        S.circle(1500, 470, 274, AMBER, 1.2, d * 0.7)
        S.line([(nx + 30, ny), (1500 - 280, 470)], AMBER, 1.0, d * 0.5)
        label(S, 1500, 800, "Neptune · found in 1846", "海王星 · 1846年发现", d, size=18)
        label(S, 1500, 860, "Voyager 2, 1989", "旅行者2号，1989年", d * 0.7, size=14, color=DIMAMBER)
