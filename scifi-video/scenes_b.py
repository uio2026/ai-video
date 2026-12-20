"""Shots from the pulps to the closing: Gernsback and the magazines, the golden age, the atomic age and Sputnik,
inner space and Apollo, cyberspace, the century of many voices, and the question still open."""

import math
from functools import lru_cache

import numpy as np

import cues
import kit
from engine import AMBER, CYAN, DIMAMBER, IVORY, H, W, clamp, ease, mix, smooth
from kit import CX, CY, NEON, PHOSPHOR, caps, label, plate

PULPRED = (1.0, 0.30, 0.18)
PULPYEL = (1.0, 0.86, 0.20)


def halftone_bg(S, color=(0.08, 0.10, 0.30)):
    S.rect(0, 0, W, H, color)
    S.gradient(0, H, (0.0, 0.0, 0.0), 0.0, 0.6)


# ------------------------------------------------------------------ V the golden age


def gernsback(S, n):
    halftone_bg(S)
    a = n.window("g_gernsback", "g_gernsback|2", 0.8, 0.8, -0.4, -0.2)
    plate(S, "gernsback", 420, 420, 520, a, mount="mat")
    caps(S, 420, 740, "Hugo Gernsback", "雨果·根斯巴克", a, color=PULPYEL)
    b = n.ramp("g_gernsback|1", 0.9, -0.4) * (1 - n.ramp("g_gernsback|2", 0.5, -0.55))
    plate(S, "amazing_1926", 1180 + kit.drift(n, 10), 470, 860, b * a, mount="mat", angle=-0.02)
    label(S, 1520, 300, "Amazing", "April 1926", None, b * a, "l", "pulp", 54, PULPYEL, PULPRED)
    label(S, 1520, 370, "Stories", None, "《惊奇故事》创刊号", b * a, "l", "pulp", 54, PULPYEL, PULPRED)
    c = n.ramp("g_gernsback|2", 0.7, 0.05) * n.out
    plate(S, "wonder_1929", 700, 470, 860, c, mount="mat", angle=0.02)
    S.text(1340, 420, "SCIENCE", 96, "pulp", PULPYEL, c, shadow=0.6)
    S.text(1340, 530, "FICTION", 96, "pulp", PULPRED, c, shadow=0.6)
    caps(S, 1340, 640, "Science Wonder Stories · June 1929", "《科学奇异故事》 · 1929年6月", c, color=IVORY)


COVERS = ["amazing_1927", "wonder_robot", "astounding_1930", "wonder_mars", "planet_1940", "galaxy_1951", "wonder_1934",
          "astounding_may30", "asf_1941", "galaxy_1952", "amazing_1926", "wonder_1929", "martians_paul"]


def newsstand(S, n, start=0, speed=40.0, alpha=1.0, rows=3, h=430, tilt=-0.06):
    """A wall of pulp covers sliding past."""
    for r in range(rows):
        y = 170 + r * (h + 40) - 120
        order = [COVERS[(start + j + r * 5) % len(COVERS)] for j in range(len(COVERS))]
        widths = [kit.framesize(S, name, h) + 26 for name in order]
        cycle = sum(widths)
        x = -((n.t * speed * (1 if r % 2 else -0.8) + r * 300) % cycle)
        j = 0
        while x < W + 400:
            name = order[j % len(order)]
            w = widths[j % len(order)] - 26
            S.rect(x + 8, y - h / 2 + 10, x + w + 8, y + h / 2 + 10, (0, 0, 0), 0.5 * alpha)
            S.image(name, x + w / 2, y, w, h, alpha, angle=tilt)
            x += w + 26
            j += 1


def pulps(S, n):
    halftone_bg(S, (0.05, 0.05, 0.12))
    a = n.intro(0, 1.0) * n.out
    newsstand(S, n, 0, 36.0, a)
    S.rect(0, 0, W, H, (0, 0, 0), 0.25 * a)
    b = n.ramp("g_pulps|3", 1.0, -0.2) * n.out
    S.rect(0, 0, W, H, (0, 0, 0), 0.5 * b)
    S.text(CX, 380, "Discussions", 84, "pulp", PULPYEL, b * (1 - n.ramp("g_pulps|4", 0.6, -0.3)), shadow=0.6)
    caps(S, CX, 470, "the letter pages, where readers found each other", "读者来信栏", b * (1 - n.ramp("g_pulps|4", 0.6, -0.3)), color=IVORY)
    c = n.ramp("g_pulps|4", 0.8, -0.2) * n.out
    S.rect(0, 250, W, 640, (0.02, 0.02, 0.08), 0.75 * c)
    S.text(CX, 360, "WORLD SCIENCE", 92, "pulp", PULPYEL, c, shadow=0.6)
    S.text(CX, 470, "FICTION CONVENTION", 92, "pulp", PULPYEL, c, shadow=0.6)
    caps(S, CX, 570, "the first · New York · July 1939", "第一届世界科幻大会 · 纽约 · 1939年7月", c, color=IVORY)


def campbell(S, n):
    halftone_bg(S)
    a = n.window("g_campbell", "g_campbell|1", 0.8, 0.5, -0.4, -0.55)
    plate(S, "astounding_1930", 560, 460, 780, a, mount="mat", angle=-0.015)
    plate(S, "asf_1941", 1360, 460, 780, a * n.ramp("g_campbell", 0.8, 1.6), mount="mat", angle=0.015)
    caps(S, 560, 900 - 50, "Astounding Stories · 1930", "《新奇故事》 · 1930年", a, color=IVORY)
    caps(S, 1360, 900 - 50, "Astounding Science-Fiction · 1941", "《新奇科幻》 · 1941年", a * n.ramp("g_campbell", 0.8, 1.6), color=IVORY)
    b = n.ramp("g_campbell|1", 0.7, 0.05) * n.out
    for i, (name, en, zh) in enumerate((("asimov", "Isaac Asimov", "艾萨克·阿西莫夫"), ("asf_1941", "Robert A. Heinlein", "罗伯特·海因莱因"), ("clarke", "Arthur C. Clarke", "阿瑟·C·克拉克"))):
        e = b * ease(n.since("g_campbell|1", -0.3 + 0.5 * i) / 0.7)
        x = 420 + i * 540
        uv = (0, 0, 1, 1) if name != "asf_1941" else (0.15, 0.2, 0.85, 0.75)
        plate(S, name, x, 440, 560, e, mount="mat", uv=uv)
        caps(S, x, 780, en, zh, e, color=PULPYEL)
    S.text(CX, 120, "the golden age", 64, "pulp", PULPYEL, n.ramp("g_campbell|2", 0.8, -0.2) * n.out, shadow=0.6)


def asimov_laws(S, n):
    halftone_bg(S, (0.06, 0.06, 0.14))
    a = n.intro(0, 0.9) * n.out
    plate(S, "asimov", 430, 460, 720, a, mount="mat")
    S.rect(820, 170, 1800, 760, (0.95, 0.92, 0.84), a)
    laws = ["1.  Never harm a human being.", "2.  Obey human orders.", "3.  Protect yourself."]
    zh = ["一、不得伤害人类。", "二、服从人类的命令。", "三、保护自己。"]
    t0, t1 = cues.TYPING
    for i, line in enumerate(laws):
        k = clamp((n.t - t0 - i * (t1 - t0) / 3) / ((t1 - t0) / 3 * 0.9))
        kit.typed(S, 880, 280 + i * 140, line, k, 46, "sans", (0.12, 0.10, 0.10), a, cursor=False)
        S.text(880, 330 + i * 140, zh[i], 28, "hansans", (0.45, 0.20, 0.10), a * ease(k * 2 - 1), "l")
    caps(S, 1310, 720, "the Three Laws of Robotics, paraphrased · 1942", "机器人三定律（意译） · 1942年", a, color=(0.45, 0.20, 0.10), zcolor=(0.2, 0.15, 0.1), shadow=0.0)
    b = n.ramp("g_asimov|2", 0.8, 0.3) * n.out
    S.rect(0, 0, W, H, (0.03, 0.03, 0.10), 0.88 * b)
    S.text(CX, 450, "ROBOTICS", 140, "pulp", PULPYEL, b, spacing=0.1, shadow=0.6)
    caps(S, CX, 560, "first in print in Asimov’s “Liar!”, 1941", "机器人学 · 首见于1941年", b, color=IVORY)


def clarke_orbit(S, n):
    S.rect(0, 0, W, H, (0.01, 0.015, 0.04))
    kit.stars(S, n.t, seed=21, count=700, alpha=0.7)
    a = n.window("g_clarke", "g_clarke", 0.8, 0.8, -0.4, 3.0)
    pw = plate(S, "clarke", 460, 460, 760, a, mount="mat")
    label(S, 460 + pw / 2 + 64, 300, "“Extra-Terrestrial Relays”", "Arthur C. Clarke · Wireless World · October 1945", "克拉克《地外中继》 · 1945年10月", a, "l", "italic", 50)
    b = n.ramp("g_clarke", 1.0, 2.6) * n.out
    if b > 0:
        ex, ey, er = CX, 500, 170
        spin = n.t * 0.35
        kit_earth = kit.body(0.3, spin, -0.1)
        S.sphere("tex_earth", ex, ey, er, kit_earth, (-0.5, 0.35, 0.8), atmos=(0.3, 0.55, 1.0), thick=0.03, alpha=b, night="tex_night", clouds="tex_clouds", limb=0.2)
        R = er * 6.6 * 0.55  # the geostationary radius, drawn at about half scale for the frame
        ry = 0.28
        ang = np.linspace(0, 2 * np.pi, 200)
        ring = np.stack([ex + R * np.cos(ang), ey + R * ry * np.sin(ang)], 1)
        back = ring[np.sin(ang) < 0]
        S.lines([back], (0.6, 0.75, 1.0), 1.2, 0.4 * b, dash=(8, 8))
        S.lines([ring[np.sin(ang) >= 0]], (0.6, 0.75, 1.0), 1.4, 0.7 * b)
        crowd = n.ramp("g_clarke|1", 2.0, -0.3)
        g = np.random.default_rng(45)
        m = int(3 + 400 * crowd)
        phis = np.concatenate([[0, 2.094, 4.189], g.uniform(0, 6.28, max(0, m - 3))]) + spin
        px = ex + R * np.cos(phis)
        py = ey + R * ry * np.sin(phis)
        front = np.sin(phis) >= 0
        size = np.where(np.arange(len(phis)) < 3, 9.0, 3.0)
        S.points(np.stack([px, py], 1)[front], (1.0, 0.85, 0.5), size[front], 1.2 * b)
        S.points(np.stack([px, py], 1)[~front], (1.0, 0.85, 0.5), size[~front], 0.5 * b)
        caps(S, CX, 900 - 60, "35,786 km above the equator, a satellite circles once a day", "赤道上空35,786公里，卫星一天绕地球一圈", b, color=AMBER)
        S.text(CX, 160, "the Clarke orbit", 60, "italic", IVORY, b * n.ramp("g_clarke|2", 0.8, -0.2), shadow=0.6)


def atom(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    g = np.random.default_rng(45)
    m = 420
    ax_ = (g.uniform(0, W, m) + 30 * np.sin(n.t * 0.3 + g.uniform(0, 6, m))) % W
    ay_ = (g.uniform(0, H, m) + n.t * g.uniform(25, 60, m)) % H
    S.points(np.stack([ax_, ay_], 1), (0.75, 0.72, 0.68), g.uniform(3, 6, m), 0.5 * n.intro(0, 1.0) * n.out)
    a = n.window("g_atom", "g_atom|1", 1.2, 0.9, -0.2, -0.3)
    S.text(CX, 400, "6 August 1945  ·  Hiroshima", 54, "sans", IVORY, a, spacing=0.12)
    S.text(CX, 480, "9 August 1945  ·  Nagasaki", 54, "sans", IVORY, a * n.ramp("g_atom", 1.0, 1.5), spacing=0.12)
    S.text(CX, 580, "广岛 · 长崎", 40, "hansans", AMBER, a * n.ramp("g_atom", 1.0, 2.0), spacing=0.4)
    b = n.ramp("g_atom|1", 1.0, -0.2) * n.out
    pw = plate(S, "wells", 560, 460, 640, b * 0.8, mount="dark", uv=(0.12, 0.02, 0.88, 0.98), exposure=0.8)
    label(S, 560 + pw / 2 + 64, 380, "The World Set Free", "H. G. Wells · 1914", "威尔斯《获得自由的世界》 · 1914年", b, "l", "italic", 60)
    S.text(900, 560, "“atomic bombs”", 60, "italic", AMBER, b * n.ramp("g_atom|1", 0.8, 1.2), "l", shadow=0.6)


def fears(S, n):
    halftone_bg(S, (0.04, 0.04, 0.06))
    a = n.window("g_fears|1", "g_fears|2", 0.7, 0.5, 0.0, -0.55)
    pre = n.window("g_fears", "g_fears|1", 0.6, 0.5, -0.3, -0.55)
    S.text(CX, 470, "the fears of the age", 70, "pulp", PULPYEL, pre, shadow=0.6)
    S.text(CX, 560, "时代的恐惧", 40, "hansansbold", IVORY, pre, spacing=0.3)
    pw = plate(S, "huxley", 560, 460, 720, a, mount="mat")
    label(S, 560 + pw / 2 + 64, 380, "Brave New World", "Aldous Huxley · 1932", "赫胥黎《美丽新世界》 · 1932年", a, "l", "pulp", 56, PULPYEL, PULPRED)
    b = n.window("g_fears|2", "g_fears|3", 0.7, 0.5, 0.05, -0.55)
    pw = plate(S, "orwell", 560, 460, 720, b, mount="mat")
    label(S, 560 + pw / 2 + 64, 380, "Nineteen Eighty-Four", "George Orwell · 1949", "奥威尔《一九八四》 · 1949年", b, "l", "pulp", 56, PULPYEL, PULPRED)
    if b > 0:  # an eye made of scanning lines
        cx, cy = 1350, 690
        ang = np.linspace(-1, 1, 60)
        S.lines([np.stack([cx + 260 * ang, cy - 90 * (1 - ang ** 2)], 1), np.stack([cx + 260 * ang, cy + 90 * (1 - ang ** 2)], 1)], IVORY, 2.0, b)
        S.circle(cx + 40 * math.sin(n.t * 0.7), cy, 60, PULPRED, 3.0, b)
        S.disc(cx + 40 * math.sin(n.t * 0.7), cy, 24, PULPRED, b)
    c = n.ramp("g_fears|3", 0.7, 0.05) * n.out
    if c > 0:
        S.rect(0, 0, W, H, (0.01, 0.02, 0.03), c)
        horizon = 640
        for k in range(30):
            y = horizon + k * k * 0.5
            x = np.linspace(0, W, 200)
            S.line(np.stack([x, y + 6 * np.sin(x / (60 + k * 5) + n.t * (1 + k * 0.05) + k)], 1), (0.35, 0.55, 0.65), 1.2, c * 0.5)
        S.glow(CX, horizon, 500, (0.35, 0.9, 1.0), 0.18 * c * (0.7 + 0.3 * math.sin(n.t * 2)))
        S.text(CX, 320, "GODZILLA", 120, "pulp", (0.6, 0.95, 1.0), c, spacing=0.12, shadow=0.6)
        caps(S, CX, 430, "Ishirō Honda · Japan · 1954", "本多猪四郎《哥斯拉》 · 1954年", c, color=IVORY)


def sputnik(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    kit.stars(S, n.t, seed=31, count=600, alpha=0.6)
    a = n.window("g_sputnik", "g_sputnik|2", 0.9, 0.9, -0.4, -0.2)
    pw = plate(S, "sputnik", 620 + kit.drift(n, 40), 440, 620 * (1 + 0.04 * n.p), a, mount="dark")
    label(S, 620 + pw / 2 + 64, 300, "Sputnik 1", "4 October 1957", "斯普特尼克1号 · 1957年10月4日", a, "l", "pulp", 64, PULPYEL, PULPRED)
    # the beeps on a scope
    t0, t1 = cues.SPUTNIK
    x = np.linspace(1060, 1780, 400)
    tt = n.t - (x - 1060) / 720 * 1.2
    on = ((tt - t0) % 0.62 < 0.3) & (tt > t0) & (tt < t1)
    y = 600 + np.where(on, 40 * np.sin(x * 0.9), 0) + 3 * np.sin(x * 0.2 + n.t * 7)
    S.rect(1040, 500, 1800, 700, (0.0, 0.06, 0.03), a)
    S.line(np.stack([x, y], 1), PHOSPHOR, 2.0, a * n.ramp("g_sputnik", 0.6, 0.8), add=True)
    b = n.ramp("g_sputnik|2", 1.0, -0.3) * n.out
    if b > 0:
        S.rect(0, 0, W, H, (0, 0, 0), b * 0.9)
        kit.stars(S, n.t, seed=31, count=600, alpha=0.6 * b)
        ex, ey = CX, 560
        S.sphere("tex_earth", ex, ey, 230, kit.body(0.3, n.t * 0.1, -0.2), (-0.6, 0.3, 0.75), atmos=(0.3, 0.55, 1.0), thick=0.03, alpha=b, night="tex_night", clouds="tex_clouds", limb=0.2)
        ang = np.linspace(0, 2 * np.pi, 200)
        orbit = np.stack([ex + 330 * np.cos(ang), ey + 110 * np.sin(ang + 0.3)], 1)
        S.lines([orbit], (0.9, 0.8, 0.5), 1.2, 0.5 * b)
        ph = n.t * 0.9
        S.disc(ex + 330 * math.cos(ph), ey + 110 * math.sin(ph + 0.3), 6, (1.0, 0.95, 0.8), b)
        S.text(CX, 160, "the space age", 70, "pulp", PULPYEL, b, shadow=0.6)


# ------------------------------------------------------------------ VI inner space


def inner(S, n):
    """Inner space: the mind as a turning mandala of colour."""
    S.rect(0, 0, W, H, (0.02, 0.0, 0.04))
    t = n.t
    a = n.intro(0, 1.2) * n.out
    lines = []
    for k in range(44):
        r0 = 40 + k * 10.5
        ang = np.linspace(0, 2 * np.pi, 360)
        petals = 6 + 2 * (k % 4)
        wob = r0 * (1 + 0.06 * np.sin(petals * ang + t * (0.4 + 0.03 * k) * (1 if k % 2 else -1)))
        spin = t * 0.05 * (1 if k % 2 else -1) + k * 0.13
        lines.append(np.stack([CX + wob * np.cos(ang + spin), CY - 30 + wob * np.sin(ang + spin)], 1))
    for k, l in enumerate(lines):
        h = (k / 48 + t * 0.03) % 1
        c = (0.5 + 0.5 * math.cos(6.28 * h), 0.5 + 0.5 * math.cos(6.28 * (h - 0.33)), 0.5 + 0.5 * math.cos(6.28 * (h - 0.66)))
        S.lines([l], c, 1.8, 0.5 * a, add=True)
    S.disc(CX, CY - 30, 34, (0.0, 0.0, 0.0), a)
    S.glow(CX, CY - 30, 60, (1.0, 0.9, 0.8), 0.25 * a)
    S.text(CX, 160, "inner space", 72, "space", IVORY, a * n.ramp("i_newwave|1", 0.9, 0.0), shadow=0.6)
    caps(S, CX, 240, "J. G. Ballard, 1962", "J·G·巴拉德 · 内太空", a * n.ramp("i_newwave|1", 0.9, 0.3), color=(1.0, 0.7, 0.35))
    S.text(CX, 900 - 60, "THE NEW WAVE", 50, "space", (1.0, 0.7, 0.35), a * n.ramp("i_newwave|2", 0.8, 0.0), spacing=0.2, shadow=0.6)


def dune(S, n):
    a = n.window("i_dune", "i_dune|1", 0.9, 0.8, -0.4, -0.2)
    S.rect(0, 0, W, H, (0.05, 0.03, 0.02))
    if a > 0:
        kit.kenburns(S, "dunes", n, 1.05, 1.18, (0.4, 0.5), (0.6, 0.45), a)
        label(S, 140, 180, "Dune", "Frank Herbert · 1965", "赫伯特《沙丘》 · 1965年", a, "l", "space", 70, IVORY, (1.0, 0.7, 0.35))
    b = n.ramp("i_dune|1", 0.9, -0.3) * n.out
    S.rect(0, 0, W, H, (0.80, 0.84, 0.92), b)
    S.gradient(0, H, (0.55, 0.62, 0.75), 0.0, 0.8 * b)
    pw = plate(S, "leguin", 620, 410, 520, b, mount="dark")
    label(S, 620 + pw / 2 + 64, 300, "The Left Hand", None, None, b, "l", "space", 50, (0.1, 0.12, 0.2), (0.3, 0.4, 0.7), 0.0)
    label(S, 620 + pw / 2 + 64, 370, "of Darkness", "Ursula K. Le Guin · 1969", "勒古恩《黑暗的左手》 · 1969年", b, "l", "space", 50, (0.1, 0.12, 0.2), (0.3, 0.4, 0.7), 0.0)
    caps(S, 620, 710, "Ursula K. Le Guin, 1971", "厄休拉·勒古恩", b, color=(0.2, 0.28, 0.55), zcolor=(0.1, 0.12, 0.2), shadow=0.0)
    if b > 0:  # snow on the winter world Gethen
        g = np.random.default_rng(3)
        m = 400
        x = (g.uniform(0, W, m) + 30 * np.sin(n.t + g.uniform(0, 6, m))) % W
        y = (g.uniform(0, H, m) + n.t * g.uniform(40, 120, m)) % H
        S.points(np.stack([x, y], 1), (1.0, 1.0, 1.0), g.uniform(2, 6, m), 0.5 * b)


def solaris(S, n):
    S.rect(0, 0, W, H, (0.0, 0.02, 0.04))
    t = n.t
    a = n.window("i_east", "i_east|2", 0.8, 0.5, -0.4, -0.55)
    if a > 0:
        # a living ocean: slow swells that rise into shapes
        for k in range(46):
            y0 = 520 + k * k * 0.27
            x = np.linspace(-20, W + 20, 260)
            z = np.sin(x / (90 + 3 * k) + t * 0.5 + k * 0.4) * 10 + np.exp(-((x - CX - 300 * math.sin(t * 0.13)) / 160) ** 2) * 80 * (0.5 + 0.5 * math.sin(t * 0.6)) * (1 - k / 46)
            S.line(np.stack([x, y0 - z * (0.4 + k / 40)], 1), (0.35, 0.75, 0.80), 1.2, a * (0.25 + 0.5 * k / 46), add=True)
        S.glow(CX, 420, 600, (0.4, 0.9, 1.0), 0.1 * a)
        plate(S, "lem", 330, 300, 380, a, mount="dark")
        label(S, 560, 220, "Solaris", "Stanisław Lem · 1961", "莱姆《索拉里斯星》 · 1961年", a, "l", "space", 60, IVORY, (0.5, 0.9, 1.0))
    b = n.ramp("i_east|2", 0.7, 0.05) * n.out
    if b > 0:
        S.rect(0, 0, W, H, (0.03, 0.04, 0.02), b)
        g = np.random.default_rng(12)
        pts = np.stack([g.uniform(200, W - 200, 50), g.uniform(560, 860, 50)], 1)
        S.points(pts, (1.0, 0.85, 0.4), g.uniform(3, 9, 50), b * (0.5 + 0.5 * np.sin(t * 2 + np.arange(50))))
        x = W + 200 - (n.since("i_east|2", 0.0) * 260)
        S.glow(x, 260, 120, (1.0, 0.95, 0.8), 0.5 * b)
        label(S, 140, 200, "Roadside Picnic", "Arkady and Boris Strugatsky · 1972", "斯特鲁伽茨基兄弟《路边野餐》 · 1972年", b, "l", "space", 60, IVORY, (1.0, 0.7, 0.35))
        caps(S, CX, 900 - 60, "the litter left behind by visitors who never noticed us", "来访者留下的“垃圾”，他们甚至没有注意到我们", b, color=(1.0, 0.85, 0.5))


def trek(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.02))
    t = n.t
    a = n.window("i_trek", "i_trek|2", 0.8, 0.8, -0.4, -0.3)
    if a > 0:
        g = np.random.default_rng(17)
        m = 500
        ang = g.uniform(0, 6.28, m)
        d = (g.uniform(0, 1, m) + t * 0.25) % 1
        r0 = 40 + 900 * d ** 2
        r1 = r0 + 60 * d ** 2 + 4
        S.lines([[(CX + r0[i] * math.cos(ang[i]), CY + r0[i] * math.sin(ang[i])), (CX + r1[i] * math.cos(ang[i]), CY + r1[i] * math.sin(ang[i]))] for i in range(m)],
                (0.8, 0.9, 1.0), 1.5, 0.7 * a, add=True)
        S.text(CX, 470, "Star Trek", 110, "space", IVORY, a, shadow=0.6)
        caps(S, CX, 560, "first broadcast 1966", "《星际迷航》 · 1966年开播", a, color=(1.0, 0.7, 0.35))
    b = n.ramp("i_trek|2", 0.9, -0.3) * n.out
    if b > 0:
        kit.kenburns(S, "enterprise", n, 1.0, 1.08, (0.5, 0.55), (0.52, 0.6), b)
        S.gradient(0, 360, (0, 0, 0), 0.85 * b, 0.0)
        label(S, 120, 150, "Space Shuttle Enterprise", "rolled out with the cast of Star Trek · 17 September 1976", "航天飞机“企业号”与《星际迷航》演员 · 1976年", b, "l", "space", 50, IVORY, (1.0, 0.7, 0.35))


def odyssey(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.window("i_2001", "i_2001|2", 0.8, 0.8, -0.4, -0.3)
    pw = plate(S, "clarke_1956", 620, 440, 520, a, mount="dark")
    label(S, 620 + pw / 2 + 64, 330, "2001: A Space Odyssey", "Stanley Kubrick and Arthur C. Clarke · 1968", "库布里克与克拉克《2001太空漫游》 · 1968年", a, "l", "space", 46, IVORY, (1.0, 0.7, 0.35))
    caps(S, 620, 760, "Arthur C. Clarke, 1956", "阿瑟·C·克拉克", a * 0.9, size=18, color=DIMAMBER)
    b = n.ramp("i_2001|2", 1.2, -0.3) * n.out
    if b > 0:
        p = smooth(clamp(n.since("i_2001|2", -0.3) / 10))
        S.cover("earthrise", (0.56, mix(0.67, 0.63, p)), mix(1.05, 1.22, p), b)
        caps(S, 160, 160, "Earthrise · Apollo 8 · 24 December 1968", "地出 · 阿波罗8号 · 1968年12月24日", b, "l", color=IVORY)


def moonwalk(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.window("i_moon", "i_moon", 0.6, 0.8, -0.4, 3.0)
    if a > 0:
        kit.kenburns(S, "apollo11_launch", n, 1.0, 1.15, (0.5, 0.35), (0.5, 0.25), a)
        caps(S, 160, 160, "Apollo 11 · 16 July 1969", "阿波罗11号 · 1969年7月16日", a, "l", color=IVORY)
    b = n.window("i_moon", "i_moon|2", 0.9, 0.9, 2.6, -0.3)
    if b > 0:
        k = smooth(clamp(n.since("i_moon", 2.6) / 9))
        S.cover("aldrin", (0.5, 0.42), mix(1.0, 1.12, k), b)
        caps(S, 160, 160, "Buzz Aldrin on the Moon · 20 July 1969", "巴兹·奥尔德林在月球上 · 1969年7月20日", b, "l", color=IVORY)
    c = n.ramp("i_moon|2", 1.2, -0.3) * n.out
    if c > 0:
        kit.stars(S, n.t, seed=41, count=500, alpha=0.5 * c)
        k = smooth(clamp(n.since("i_moon|2", -0.3) / 7))
        S.sphere("tex_earth", CX, 470, mix(330, 120, k), kit.body(0.35, n.t * 0.08, -0.2), (-0.7, 0.25, 0.65), atmos=(0.3, 0.55, 1.0), thick=0.03,
                 alpha=c, night="tex_night", clouds="tex_clouds", limb=0.2)


def human(S, n):
    S.rect(0, 0, W, H, (0.03, 0.02, 0.02))
    a = n.window("i_human", "i_human|1", 0.8, 0.5, -0.4, -0.55)
    pw = plate(S, "pkd", 600, 460, 740, a, mount="dark")
    label(S, 600 + pw / 2 + 64, 380, "Philip K. Dick", "1928 – 1982", "菲利普·K·迪克", a, "l", "space", 60, IVORY, (1.0, 0.7, 0.35))
    S.text(960, 600, "What is real?", 56, "italic", IVORY, a * n.ramp("i_human", 0.8, 1.4), "l", shadow=0.6)
    b = n.ramp("i_human|1", 0.7, 0.05) * n.out
    for i, (name, en, zh) in enumerate((("delany", "Samuel R. Delany", "塞缪尔·德拉尼"), ("butler", "Octavia E. Butler", "奥克塔维娅·巴特勒"))):
        e = b * ease(n.since("i_human|1", 0.5 * i) / 0.7)
        x = 640 + i * 640
        plate(S, name, x, 430, 560, e, mount="dark")
        caps(S, x, 770, en, zh, e, color=(1.0, 0.7, 0.35))
    caps(S, CX, 120, "Joanna Russ · The Female Man · 1975", "乔安娜·拉斯《雌性男人》 · 1975年", b, color=IVORY)


def starwars(S, n):
    S.rect(0, 0, W, H, (0.01, 0.0, 0.02))
    kit.stars(S, n.t, seed=51, count=900, alpha=0.8, drift=(-8, 0))
    a = n.intro(0, 1.0) * n.out
    plate(S, "kepler16", 1300, 420, 720, a, mount="dark")
    caps(S, 1300, 815, "a real planet with two suns · NASA/JPL poster", "真实存在的双星行星 · 美国宇航局喷气推进实验室海报", a * 0.85, size=16, color=DIMAMBER)
    label(S, 200, 380, "Star Wars", "George Lucas · 1977", "卢卡斯《星球大战》 · 1977年", a, "l", "space", 80, IVORY, (1.0, 0.7, 0.35))


# ------------------------------------------------------------------ VII cyberspace


def screens(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.window("c_screens", "c_screens|2", 0.8, 0.8, -0.4, 0.4)
    if a > 0:
        kit.kenburns(S, "c64", n, 1.0, 1.1, (0.45, 0.5), (0.52, 0.52), a, exposure=0.9)
        caps(S, 160, 150, "Commodore 64 · 1982", "家用电脑 · 1982年", a, "l", color=PHOSPHOR)
    b = n.ramp("c_screens|2", 0.6, 0.0) * n.out
    S.rect(0, 0, W, H, (0.0, 0.03, 0.01), b)
    lines = ["**** HOME COMPUTER BASIC V2 ****", "64K RAM SYSTEM  38911 BASIC BYTES FREE", "", "READY.", "LOAD \"FUTURE\",8", "SEARCHING FOR FUTURE", "LOADING"]
    t0 = n.since("c_screens|2", 0.0)
    for i, l in enumerate(lines):
        k = clamp((t0 - i * 0.45) / 0.6)
        if k > 0:
            S.text(300, 240 + i * 74, l[: int(len(l) * k)], 56, "term", PHOSPHOR, b, "l", add=True)


@lru_cache(None)
def _static(seed):
    g = np.random.default_rng(seed)
    a = (g.random((270, 480)) * 255).astype("u1")
    rgba = np.zeros((270, 480, 4), "u1")
    rgba[..., :3] = a[..., None]
    rgba[..., 3] = 255
    return rgba


def gibson(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.window("c_gibson", "c_gibson|1", 0.8, 0.5, -0.4, -0.4)
    pw = plate(S, "gibson", 600, 460, 740, a, mount="dark", border=NEON)
    label(S, 600 + pw / 2 + 64, 380, "Neuromancer", "William Gibson · 1984", "吉布森《神经漫游者》 · 1984年", a, "l", "term", 92, PHOSPHOR, NEON)
    s0, s1 = cues.STATIC
    st = clamp((n.t - s0) / 0.3) * (1 - clamp((n.t - s1) / 0.4))
    if st > 0:
        tex = S.picture(("static", int(n.t * 30) % 12), _static(int(n.t * 30) % 12))
        S.image(tex, CX, CY, W, H, st * 0.9, tint=(0.8, 0.85, 0.9))
        S.text(CX, 470, "“the colour of television,", 64, "italic", IVORY, st * n.ramp("c_gibson|1", 0.6, 0.0), shadow=0.9)
        S.text(CX, 550, "tuned to a dead channel”", 64, "italic", IVORY, st * n.ramp("c_gibson|1", 0.6, 0.6), shadow=0.9)
    b = n.ramp("c_gibson|2", 0.8, 0.1) * n.out
    if b > 0:
        cyberspace(S, n.t, b)
        S.text(CX, 180, "CYBERSPACE", 110, "term", PHOSPHOR, b, spacing=0.2, add=True)
        caps(S, CX, 270, "coined in “Burning Chrome” · 1982", "赛博空间 · 1982年", b, color=NEON)


def cyberspace(S, t, alpha, color=(0.25, 0.9, 1.0), blocks=True):
    """Flying low over a grid of light with towers of data."""
    horizon = 430
    lines = []
    for k in range(-30, 31):
        lines.append([(CX + k * 40, horizon), (CX + k * 900, H + 200)])
    for k in range(40):
        z = 1 + ((k - t * 1.6) % 40)
        y = horizon + 2600 / z
        if y < H + 10:
            lines.append([(-100, y), (W + 100, y)])
    S.lines(lines, color, 1.3, 0.6 * alpha, add=True)
    S.gradient(horizon - 4, horizon + 120, (0, 0, 0), 0.9 * alpha, 0.0)
    if blocks:
        g = np.random.default_rng(7)
        for k in range(26):
            gx = g.uniform(-14, 14)
            z = 1 + ((g.uniform(0, 30) - t * 1.6) % 30)
            sx = CX + gx * 260 / z
            base = horizon + 2600 / z * 0.6 / 1.0
            h = g.uniform(200, 900) / z
            w = 160 / z
            c = (NEON if k % 3 == 0 else color)
            S.lines([[(sx - w, base), (sx - w, base - h), (sx + w, base - h), (sx + w, base)]], c, 1.4, alpha * min(1, z / 6), add=True)


def punk(S, n):
    from scenes_a import rain
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.window("c_punk", "c_punk|2", 0.8, 0.8, -0.4, -0.3)
    if a > 0:
        kit.kenburns(S, "chiba", n, 1.0, 1.12, (0.3, 0.5), (0.7, 0.5), a, exposure=1.1)
        rain(S, n.t, 0.25 * a, seed=8, slant=0.08)
        S.text(CX, 760, "high tech · low life", 76, "term", NEON, a * n.ramp("c_punk", 0.8, 0.8), add=True)
        caps(S, CX, 840, "cyberpunk", "赛博朋克：高科技，低生活", a * n.ramp("c_punk", 0.8, 0.8), color=PHOSPHOR)
    b = n.ramp("c_punk|2", 0.9, -0.3) * n.out
    if b > 0:
        kit.kenburns(S, "hongkong", n, 1.05, 1.15, (0.5, 0.5), (0.5, 0.45), b, exposure=1.05)
        rain(S, n.t, 0.35 * b, seed=9, slant=0.06)
        S.gradient(0, 460, (0, 0, 0), 0.9 * b, 0.0)
        label(S, 120, 150, "Blade Runner", "Ridley Scott · 1982", "斯科特《银翼杀手》 · 改编自迪克1968年的小说", b, "l", "term", 92, PHOSPHOR, NEON)


def japan(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.intro(0, 1.0) * n.out
    kit.kenburns(S, "kabukicho", n, 1.05, 1.18, (0.5, 0.5), (0.45, 0.45), a)
    S.rect(0, 0, W, H, (0, 0, 0), 0.25 * a)
    S.rect(0, 0, 1180, 560, (0, 0, 0), 0.55 * a)
    S.gradient(0, 640, (0, 0, 0), 0.5 * a, 0.0)
    label(S, 120, 150, "Akira · 1988", "Katsuhiro Otomo", "大友克洋《阿基拉》", a, "l", "term", 80, PHOSPHOR, NEON)
    label(S, 120, 390, "Ghost in the Shell · 1995", "Mamoru Oshii · from Masamune Shirow’s manga", "押井守《攻壳机动队》", a * n.ramp("c_japan", 0.8, 1.0), "l", "term", 80, PHOSPHOR, NEON)
    caps(S, 1700, 900 - 50, "Kabukichō, Tokyo", "东京歌舞伎町", a * 0.8, "r", size=16, color=IVORY)


def butler(S, n):
    S.rect(0, 0, W, H, (0.02, 0.0, 0.02))
    a = n.window("c_butler", "c_butler|2", 0.8, 0.6, -0.4, -0.5)
    pw = plate(S, "butler", 600, 460, 720, a, mount="dark", border=NEON)
    label(S, 600 + pw / 2 + 64, 380, "Parable of the Sower", "Octavia E. Butler · 1993", "巴特勒《播种者寓言》 · 1993年", a, "l", "term", 80, PHOSPHOR, NEON)
    b = n.ramp("c_butler|1", 0.9, -0.3) * n.out
    if b > 0:
        g = np.random.default_rng(14)
        m = 300
        ang = g.uniform(0, 6.28, m)
        r = 200 + 600 * ((g.random(m) + n.t * 0.05) % 1)
        S.points(np.stack([CX + r * np.cos(ang + n.t * 0.05), CY + r * 0.6 * np.sin(ang + n.t * 0.05)], 1), (1.0, 0.7, 0.3), 3, 0.6 * b)
        S.text(CX, 470, "AFROFUTURISM", 128, "term", (1.0, 0.82, 0.45), b * n.ramp("c_butler|2", 0.6, -0.5), spacing=0.12, shadow=0.6)
        caps(S, CX, 570, "the word coined by Mark Dery · 1993", "非洲未来主义 · 马克·德里，1993年", b * n.ramp("c_butler|2", 0.6, -0.3), color=NEON)


def web(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0))
    a = n.window("c_web", "c_web|1", 0.8, 0.5, -0.4, -0.5)
    if a > 0:
        kit.kenburns(S, "webserver", n, 1.0, 1.08, (0.45, 0.45), (0.5, 0.45), a, exposure=0.95)
        label(S, 120, 150, "the World Wide Web", "the first web server, CERN · 1990–91", "万维网 · 第一台网页服务器，欧洲核子研究中心", a, "l", "term", 80, PHOSPHOR, NEON)
    b = n.window("c_web|1", "c_web|2", 0.6, 0.6, -0.4, 0.7)
    if b > 0:
        cyberspace(S, n.t, b, NEON, blocks=True)
        label(S, CX, 180, "Snow Crash", "Neal Stephenson · 1992", "斯蒂芬森《雪崩》 · 1992年", b, "m", "term", 92, PHOSPHOR, NEON)
        S.text(CX, 480, "the Metaverse", 80, "term", NEON, b * n.ramp("c_web|1", 0.8, 0.6), add=True)
    c = n.ramp("c_web|2", 0.8, 1.1) * n.out
    if c > 0:  # the grid runs on faintly beneath the words
        cyberspace(S, n.t, 0.35 * c, PHOSPHOR, blocks=False)
        S.rect(500, 150, 1420, 760, (0.0, 0.0, 0.0), 0.6 * c)
    words = [("robot", "1920", "机器人"), ("robotics", "1941", "机器人学"), ("cyberspace", "1982", "赛博空间"), ("metaverse", "1992", "元宇宙")]
    for i, (en, yr, zh) in enumerate(words):
        e = c * ease(n.since("c_web|2", -0.3 + 0.4 * i) / 0.6)
        y = 240 + i * 150
        S.text(CX - 60, y, en, 96, "term", PHOSPHOR, e, "r", add=True)
        S.text(CX + 20, y, yr, 60, "term", NEON, e, "l", add=True)
        S.text(CX + 220, y, zh, 44, "hansans", IVORY, e * 0.9, "l")


# ------------------------------------------------------------------ VIII many worlds


def many_world(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.01))
    kit.stars(S, n.t, seed=61, count=800, alpha=0.6)
    a = n.intro(0, 1.4) * n.out
    spin = 2.0 + n.t * 0.06
    b = kit.body(0.38, spin, -0.15)
    S.sphere("tex_earth", CX, 500, 340, b, (0.6, 0.2, -0.75), atmos=(0.3, 0.55, 1.0), thick=0.03, alpha=a, night="tex_night", clouds="tex_clouds", limb=0.2, exposure=0.9)
    # sparks of light where stories are being written
    g = np.random.default_rng(71)
    lat = np.radians(np.array([40, 31, 35, 51, 48, 52, 19, 6, -1, -34, 39, 37, 55, 59, 28, 14, -23, 30, 41, 22, 13, 1, 45, 35, -33, 25]))
    lon = np.radians(np.array([116, 121, 139, 0, 2, 13, 72, 3, 36, -58, -77, 127, 37, 18, 77, 100, -46, 104, -74, 114, 80, 103, -73, -118, 151, 55]))
    v = np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)], 1) @ np.asarray(b).T
    front = v[:, 2] > 0.05
    p = np.stack([CX + 340 * v[:, 0], 500 - 340 * v[:, 1]], 1)
    on = np.clip((n.u - 1.0 - g.uniform(0, 3, len(lat))) / 0.8, 0, 1)
    on = on * on * (3 - 2 * on)
    S.points(p[front], (1.0, 0.85, 0.5), 14, (on * (0.8 + 0.2 * np.sin(n.t * 3 + np.arange(len(lat)))))[front] * a * 1.5)
    for i in np.where(front & (on > 0.01))[0]:  # each city sends out its signal
        ph = (n.t * 0.6 + i * 0.37) % 1
        S.circle(p[i, 0], p[i, 1], 8 + 60 * ph, (1.0, 0.85, 0.55), 1.6, a * on[i] * (1 - ph) * 0.8 * v[i, 2], add=True)


@lru_cache(None)
def three_body(seconds=60.0, dt=0.002):
    """Three suns of equal mass from a near-figure-eight start, perturbed so they fall into chaos; and a planet among them."""
    p = np.array([[-0.97000436, 0.24308753], [0.97000436, -0.24308753], [0.0, 0.0]]) * 1.0
    v3 = np.array([-0.93240737, -0.86473146])
    v = np.array([-v3 / 2, -v3 / 2, v3]) * 1.0
    v[0] += [0.16, -0.12]
    v -= v.mean(0)  # keep the three together in the frame
    planet = np.array([1.6, 0.0])
    pv = np.array([0.0, 0.62])
    out, pout = [], []
    steps = int(seconds / dt)
    for i in range(steps):
        acc = np.zeros((3, 2))
        for a in range(3):
            for b in range(3):
                if a != b:
                    d = p[b] - p[a]
                    acc[a] += d / (np.dot(d, d) + 0.01) ** 1.5
        pa = np.zeros(2)
        for b in range(3):
            d = p[b] - planet
            pa += d / (np.dot(d, d) + 0.02) ** 1.5
        v += acc * dt
        p += v * dt
        pv += pa * dt
        planet += pv * dt
        if np.hypot(*planet) > 3.0:
            planet *= 3.0 / np.hypot(*planet)
            pv *= -0.5
        if i % 10 == 0:
            out.append(p.copy())
            pout.append(planet.copy())
    return np.array(out), np.array(pout)


def liu(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.01))
    kit.stars(S, n.t, seed=62, count=700, alpha=0.6)
    a = n.window("n_liu", "n_liu|2", 0.8, 0.5, -0.4, -0.55)
    pw = plate(S, "liu", 600, 460, 740, a, mount="dark")
    label(S, 600 + pw / 2 + 64, 380, "The Three-Body Problem", "Liu Cixin · 2006", "刘慈欣《三体》 · 2006年", a, "l", "title", 66)
    b = n.ramp("n_liu|2", 0.8, 0.05) * n.out
    if b > 0:
        traj, planet = three_body()
        k = int(clamp(n.since("n_liu|2", -0.4) / 14.0) * (len(traj) - 1) * 0.9) + 40
        k = min(k, len(traj) - 1)
        scale, cx, cy = 250, CX, 480
        cols = [(1.0, 0.75, 0.4), (0.7, 0.85, 1.0), (1.0, 0.5, 0.35)]
        for s in range(3):
            tail = traj[max(0, k - 400) : k + 1, s]
            pts = np.stack([cx + scale * tail[:, 0], cy - scale * tail[:, 1]], 1)
            S.lines([pts], cols[s], 1.6, 0.6 * b, add=True)
            x, y = pts[-1]
            S.glow(x, y, 60, cols[s], 0.6 * b)
            S.disc(x, y, 12, (1.0, 0.98, 0.9), b, add=True)
        pt = planet[max(0, k - 200) : k + 1]
        pp = np.stack([cx + scale * pt[:, 0], cy - scale * pt[:, 1]], 1)
        S.lines([pp], (0.6, 0.9, 0.8), 1.0, 0.4 * b, add=True)
        S.disc(*pp[-1], 5, (0.6, 0.95, 0.8), b, add=True)
        caps(S, CX, 120, "three suns, and no way to predict them", "三颗太阳，无法预测的运动", b * n.ramp("n_liu|2", 0.8, 0.6), color=AMBER)
        e = n.ramp("n_liu|3", 1.0, -0.2)
        S.sphere("tex_earth", 1700, 820, 60, kit.body(0.3, n.t * 0.2, 0), (-0.6, 0.3, 0.7), atmos=(0.3, 0.55, 1.0), thick=0.03, alpha=e * b, clouds="tex_clouds")


def hugo(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.01))
    a = n.window("n_hugo", "n_hugo|2", 0.8, 0.8, -0.4, -0.3)
    pw = plate(S, "liu_hugo", 620, 460, 760, a, mount="dark")
    label(S, 620 + pw / 2 + 64, 380, "Hugo Award, 2015", "translated by Ken Liu", "雨果奖 · 2015年 · 刘宇昆译", a, "l", "title", 64)
    S.text(960, 600, "the first translated novel to win", 40, "italic", AMBER, a * n.ramp("n_hugo|1", 0.8, -0.2), "l", shadow=0.6)
    b = n.ramp("n_hugo|2", 1.0, -0.3) * n.out
    if b > 0:
        kit.kenburns(S, "chengdu", n, 1.0, 1.1, (0.5, 0.55), (0.5, 0.5), b)
        label(S, 120, 150, "Worldcon, Chengdu", "the 81st World Science Fiction Convention · 2023", "第81届世界科幻大会 · 成都 · 2023年", b, "l", "title", 64)


def voices(S, n):
    S.rect(0, 0, W, H, (0.02, 0.02, 0.03))
    a = n.window("n_voices", "n_voices|2", 0.8, 0.5, -0.4, -0.55)
    pw = plate(S, "jemisin", 700, 460, 560, a, mount="dark")
    label(S, 700 + pw / 2 + 64, 380, "The Broken Earth", "N. K. Jemisin · Hugo Awards 2016, 2017, 2018", "杰米辛《破碎的星球》三部曲", a, "l", "title", 64)
    b = n.ramp("n_voices|2", 0.7, 0.05) * n.out
    for i, (name, en, zh) in enumerate((("okorafor", "Nnedi Okorafor", "恩内迪·奥科拉福"), ("chiang", "Ted Chiang", "特德·姜"), ("hao", "Hao Jingfang", "郝景芳"))):
        e = b * ease(n.since("n_voices|2", -0.3 + 0.5 * i) / 0.7)
        x = 440 + i * 520
        plate(S, name, x, 440, 520, e, mount="dark")
        caps(S, x, 760, en, zh, e, color=AMBER)


def now(S, n):
    S.rect(0, 0, W, H, (0.0, 0.0, 0.01))
    kit.stars(S, n.t, seed=63, count=600, alpha=0.5)
    a = n.window("n_now", "n_now|2", 0.8, 0.5, -0.4, -0.55)
    if a > 0:
        S.sphere("tex_earth", 1400, 470, 330, kit.body(0.35, 4.3 + n.t * 0.05, -0.2), (-0.6, 0.3, 0.75), atmos=(0.3, 0.55, 1.0), thick=0.03, alpha=a,
                 night="tex_night", clouds="tex_clouds", cloud_turn=n.t * 0.01, limb=0.2)
        plate(S, "ksr", 480, 400, 420, a, mount="dark", uv=(0.2, 0, 0.8, 1))
        label(S, 160, 720, "The Ministry for the Future", "Kim Stanley Robinson · 2020", "罗宾逊《未来部》 · 2020年", a, "l", "title", 54)
    b = n.ramp("n_now|2", 0.8, 0.05) * n.out
    if b > 0:
        g = np.random.default_rng(81)
        m = 140
        pts = np.stack([g.uniform(150, W - 150, m), g.uniform(150, 850, m)], 1)
        lines = []
        for i in range(m):
            d = np.hypot(*(pts - pts[i]).T)
            for j in np.argsort(d)[1:4]:
                lines.append([pts[i], pts[j]])
        pulse = 0.5 + 0.5 * np.sin(n.t * 2.5 - pts[:, 0] / 200)
        S.lines(lines, CYAN, 1.0, 0.35 * b, add=True)
        S.points(pts, CYAN, 6, pulse * b)
        S.rect(560, 380, 1360, 560, (0.0, 0.0, 0.02), 0.75 * b)
        S.text(CX, 440, "Čapek · 1920     Asimov · 1942", 54, "title", IVORY, b * n.ramp("n_now|3", 0.8, -0.2), shadow=0.6)
        S.text(CX, 515, "恰佩克 · 阿西莫夫", 34, "hanlight", AMBER, b * n.ramp("n_now|3", 0.8, 0.0), spacing=0.3)


# ------------------------------------------------------------------ closing


WALL = ["godwin", "frankenstein", "nautilus", "martians", "melies_cannon", "rur_robots", "amazing_1926", "wonder_robot", "earthrise",
        "enterprise", "chiba", "liu", "robida_tele", "somnium", "galaxy_1951", "kepler16", "lucian_dreams", "goddard", "aldrin", "kabukicho"]


def rehearse(S, n):
    S.rect(0, 0, W, H, (0.025, 0.025, 0.04))
    a = n.intro(0, 0.5) * n.out
    for i, name in enumerate(WALL):
        col, row = i % 5, i // 5
        x = 200 + col * 390 - 140 * n.p + (row % 2) * 110
        y = 135 + row * 275 - 50 * n.p
        e = a * ease(n.since("#close", 0.05 + 0.07 * i) / 0.5)
        plate(S, name, x, y, 250, e * 0.95, mount="dark", shadow=0.4)
    S.rect(0, 0, W, H, (0, 0, 0), 0.45 * a)
    S.rect(0, 360, W, 640, (0, 0, 0), 0.35 * n.ramp("x_job|2", 1.0, -0.2) * n.out)
    k = n.ramp("x_job|2", 1.0, -0.2) * n.out
    S.text(CX, 470, "rehearsing tomorrow", 96, "title", IVORY, k, shadow=0.8)
    S.text(CX, 570, "预 演 明 天", 46, "hanlight", AMBER, k, spacing=0.3, shadow=0.8)


def ending(S, n):
    t = n.u
    a = n.window("x_moon", "x_moon|1", 0.9, 0.8, -0.4, -0.3)
    kit.paper(S)
    plate(S, "lucian_dreams", CX, 470, 820, a, mount="print")
    b = n.window("x_moon|1", "x_moon|2", 0.9, 0.8, -0.4, -0.2)
    if b > 0:
        S.rect(0, 0, W, H, (0, 0, 0), b)
        S.cover("aldrin", (0.5, 0.45), 1.05 + 0.04 * clamp(n.since("x_moon|1") / 5), b)
    c = n.window("x_moon|2", "x_moon|3", 1.0, 1.0, -0.3, -0.2)
    if c > 0:
        S.rect(0, 0, W, H, (0, 0, 0), c)
        S.cover("earthrise", (0.56, 0.65), 1.18 - 0.08 * clamp(n.since("x_moon|2") / 6), c)
    d = n.ramp("x_moon|3", 1.4, -0.3)
    if d > 0:
        S.rect(0, 0, W, H, (0.020, 0.028, 0.060), d)
        S.gradient(0, H, (0.006, 0.010, 0.026), d, 0.0)
        kit.stars(S, n.t, seed=11, count=1100, drift=(-3, 0), alpha=d)
        kit.moon(S, "modern", CX + 260, 330, 120, n.t, d)
        from scenes_a import sea
        sea(S, n.t, 790, d, CX + 260)
        q = n.ramp("x_moon|4", 1.4, -0.1)
        S.glow(CX - 240, 500, 420, (0.55, 0.65, 1.0), 0.10 * q)
        S.text(CX - 240, 480, "What if?", 170, "title", IVORY, q, shadow=0.5)
        S.text(CX - 240, 620, "假 如 … …？", 64, "hanlight", AMBER, q, spacing=0.2, shadow=0.5)


def credit(S, n):
    kit.night(S)
    kit.stars(S, n.t, seed=11, count=1100, drift=(-3, 0))
    kit.moon(S, "modern", CX + 260, 330, 120, n.t)
    from scenes_a import sea
    sea(S, n.t, 790, 1.0, CX + 260)
    a = n.intro(0.2, 1.2) * (1 - ease((n.t - n.b + 2.2) / 1.6))
    S.text(CX - 260, 490, "Tomorrow, Imagined", 84, "title", IVORY, a, shadow=0.6)
    S.text(CX - 260, 570, "想 象 明 天", 40, "hanlight", AMBER, a, spacing=0.15, shadow=0.6)
    S.text(CX - 260, 660, "Uio  ·  Claude", 34, "sans", IVORY, a * n.ramp("x_credit", 0.8, 0.3), spacing=0.25, shadow=0.6)
