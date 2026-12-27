"""One function for each kind of shot. Each draws into the stage S at the moment n."""

import math
from functools import lru_cache

import numpy as np

from gfx import (BLUE, GOLD, GREY, IVORY, RED, W, H, charge, clamp, current, dipole, ease, even, field_at, magnet, mix, plate, pulse,
                 whirl)
from timeline import when

CX, CY = 960, 470
NEG = (0.78, 0.86, 1.0)
PALE = (0.86, 0.82, 0.74)
EQ = [r"\nabla\cdot\mathbf{E}=\frac{\rho}{\varepsilon_0}",
      r"\nabla\cdot\mathbf{B}=0",
      r"\nabla\times\mathbf{E}=-\frac{\partial\mathbf{B}}{\partial t}",
      r"\nabla\times\mathbf{B}=\mu_0\mathbf{J}+\mu_0\varepsilon_0\frac{\partial\mathbf{E}}{\partial t}"]
EQ_TINT = [GOLD, BLUE, GOLD, BLUE]
WORDS = [("Charge is where electric field lines begin and end", "电荷是电场线的起点和终点"),
         ("Magnetic field lines never begin or end", "磁感线没有起点，也没有终点"),
         ("A changing magnetic field whirls up an electric field", "变化的磁场激起旋转的电场"),
         ("Currents and changing electric fields whirl up a magnetic field", "电流和变化的电场激起旋转的磁场")]


class Now:
    def __init__(self, t, a, b):
        self.t, self.a, self.b = t, a, b
        self.x, self.d = t - a, b - a

    def since(self, spot, shift=0.0):
        """Seconds since a spoken moment ("key|2", "key>")."""
        return self.t - when(spot, shift)

    def on(self, spot, rise=0.6, shift=0.0):
        return ease(self.since(spot, shift) / rise)

    @property
    def out(self):
        return ease((self.b + 0.4 - self.t) / 0.7)


# ------------------------------------------------------------------ shared pieces

_Y, _X = np.mgrid[0 : H // 2, 0 : W // 2].astype("f4") * 2


def disc_mask(x, y, r, soft=40.0):
    return np.clip((r - np.hypot(_X - x, _Y - y)) / soft + 0.5, 0, 1)


def box_mask(x0, y0, x1, y1, soft=6.0):
    return np.clip(np.minimum.reduce([_X - x0, x1 - _X, _Y - y0, y1 - _Y]) / soft + 0.5, 0, 1)


def sign(S, x, y, q, r=20, a=1.0):
    """A charge: red with a plus, or pale with a minus."""
    if a <= 0.003:
        return
    c = RED if q > 0 else NEG
    S.disc(x, y, r, c, a, glow=r * 0.6)
    S.line([(x - r * 0.5, y), (x + r * 0.5, y)], (0.08, 0.05, 0.04), max(2, r * 0.16), a)
    if q > 0:
        S.line([(x, y - r * 0.5), (x, y + r * 0.5)], (0.08, 0.05, 0.04), max(2, r * 0.16), a)


def wire_end(S, x, y, out=True, r=22, a=1.0, color=IVORY):
    """A wire seen end on: a dot for current towards you, a cross for current away."""
    S.disc(x, y, r, (0.10, 0.10, 0.12), a)
    S.ring(x, y, r, color, 3, a)
    if out:
        S.disc(x, y, r * 0.28, color, a)
    else:
        k = r * 0.5
        S.line([(x - k, y - k), (x + k, y + k)], color, 3, a)
        S.line([(x - k, y + k), (x + k, y - k)], color, 3, a)


def bar(S, x, y, length, width, angle=0.0, a=1.0, solid=0.85, labels=True):
    """A bar magnet, north half red."""
    c, s = math.cos(angle), math.sin(angle)
    def pt(u, v):
        return (x + c * u - s * v, y + s * u + c * v)
    L, Wd = length / 2, width / 2
    S.poly([pt(0, -Wd), pt(L, -Wd), pt(L, Wd), pt(0, Wd)], (0.62, 0.16, 0.13), a * solid)
    S.poly([pt(-L, -Wd), pt(0, -Wd), pt(0, Wd), pt(-L, Wd)], (0.42, 0.46, 0.52), a * solid)
    S.line([pt(-L, -Wd), pt(L, -Wd), pt(L, Wd), pt(-L, Wd)], IVORY, 2, a * 0.8, closed=True)
    if labels and length > 140:
        size = int(min(width * 0.55, 46))
        S.text(*pt(L * 0.6, size * 0.36), "N", size, "sans", IVORY, a, shadow=0)
        S.text(*pt(-L * 0.6, size * 0.36), "S", size, "sans", IVORY, a, shadow=0)


def needle(S, x, y, angle, length=46, a=1.0):
    """A compass needle; angle is where the north (red) end points."""
    c, s = math.cos(angle), math.sin(angle)
    w = length * 0.16
    tip, tail = (x + c * length, y + s * length), (x - c * length, y - s * length)
    side1, side2 = (x - s * w, y + c * w), (x + s * w, y - c * w)
    S.poly([tip, side1, side2], RED, a)
    S.poly([tail, side1, side2], (0.85, 0.86, 0.88), a)
    S.disc(x, y, 4, (0.15, 0.15, 0.15), a)
    S.ring(x, y, length + 8, (0.6, 0.62, 0.66), 2, a * 0.5)


def eq(S, i, x, y, size=64, a=1.0, color=None, anchor="m"):
    S.math(x, y, EQ[i], size, color or EQ_TINT[i], a, anchor)


def say(S, x, y, en, zh=None, size=44, a=1.0, color=IVORY, anchor="m", face="serif"):
    """A label in English with Chinese under it."""
    S.text(x, y, en, size, face, color, a, anchor)
    if zh:
        S.text(x, y + size * 1.15, zh, int(size * 0.78), "han" if face != "sans" else "hansans", (0.93, 0.80, 0.55), a, anchor)


def flux_arrows(S, srcs, x, y, r, a=1.0, count=28, scale=60.0, cap=70.0):
    """Arrows across a bubble showing the field's outward part: gold going out, red coming in."""
    S.ring(x, y, r, IVORY, 2, a * 0.9, glow=3)
    ang = np.linspace(0, 2 * np.pi, count, endpoint=False)
    px, py = x + r * np.cos(ang), y + r * np.sin(ang)
    vx, vy = field_at(srcs, px, py)
    normal = vx * np.cos(ang) + vy * np.sin(ang)
    for k in range(count):
        m = float(np.clip(normal[k] * scale, -cap, cap))
        if abs(m) < 6:
            continue
        cx, cy = math.cos(ang[k]), math.sin(ang[k])
        if m > 0:
            S.arrow(px[k], py[k], px[k] + cx * m, py[k] + cy * m, GOLD, 3, a, 12)
        else:
            S.arrow(px[k] - cx * m, py[k] - cy * m, px[k], py[k], RED, 3, a, 12)
    return float(np.sum(normal)) * 2 * np.pi * r / count


def stream(srcs, x, y, step=4.0, n=900, back=False):
    """A field line traced from (x, y)."""
    pts = [(x, y)]
    for _ in range(n):
        vx, vy = field_at(srcs, [x], [y])
        m = math.hypot(vx[0], vy[0]) + 1e-12
        d = -step if back else step
        x, y = x + vx[0] / m * d, y + vy[0] / m * d
        pts.append((x, y))
        if len(pts) > 30 and math.hypot(x - pts[0][0], y - pts[0][1]) < step * 1.5:
            pts.append(pts[0])
            break
    return np.array(pts)


def heading(S, n, num, en, zh, srcs, tint, **kw):
    S.field(srcs, tint, n.t, gain=0.55, **kw)
    S.settle()
    k = ease(n.x / 1.0) * n.out
    S.dim(0.25 * k)
    S.text(CX, CY - 70, num, 150, "title", tint, k)
    S.text(CX, CY + 60, en, 76, "serif", IVORY, k)
    S.text(CX, CY + 150, zh, 54, "han", (0.93, 0.80, 0.55), k, spacing=6)


def portrait(S, n, name, x, y, height, who, years, a=1.0, zoom=0.06, side="r", zh=None):
    k = a * ease(n.x / 0.8)
    w, h = S.photo(name, x, y, height, k, zoom=1 + zoom * clamp(n.x / max(n.d, 1)), drift=(0, -0.3))
    tx = x + w / 2 + 50 if side == "r" else x - w / 2 - 50
    anchor = "l" if side == "r" else "r"
    S.text(tx, y - 20, who, 54, "serif", IVORY, k, anchor)
    if zh:
        S.text(tx, y + 44, zh, 40, "han", (0.93, 0.80, 0.55), k, anchor)
    S.text(tx, y + (104 if zh else 50), years, 36, "italic", PALE, k, anchor)
    return w, h


def charge_field(S, n, srcs, gain=1.0, **kw):
    S.field(srcs, GOLD, n.t, gain=gain, **kw)


# ------------------------------------------------------------------ cold open and title


def wire_compass(S, n, start=0.8):
    """A wire end on, with compass needles around it; the current comes on at start seconds."""
    on = ease((n.x - start) / 0.6)
    S.field([current(CX, CY, 1.0)], BLUE, n.t, fade=on)
    S.settle()
    for k in range(10):
        a = 2 * math.pi * k / 10
        x, y = CX + 240 * math.cos(a), CY + 240 * math.sin(a)
        north = -math.pi / 2 + 0.05 * math.sin(k)
        along = math.atan2(-math.cos(a), math.sin(a))  # counter-clockwise on screen
        tt = max(0.0, n.x - start - 0.1)
        swing = 1 - math.exp(-tt * 3.0) * math.cos(tt * 9.0) if tt > 0 else 0.0
        turn = (along - north + math.pi) % (2 * math.pi) - math.pi
        needle(S, x, y, north + turn * swing, 44, ease(n.x / 0.6))
    wire_end(S, CX, CY, True, 24, ease(n.x / 0.5))
    S.text(CX - 60, CY + 16, "I", 46, "italic", IVORY, on * 0.9, "r")


def balloon(S, n):
    bx, by = 1180, 360
    pull = ease((n.x - 0.6) / 2.2)
    S.field([charge(bx, by, -1.2), charge(760, 820, 1.2)], GOLD, n.t, gain=0.8, fade=ease(n.x / 0.8))
    S.settle()
    # hair rising towards the balloon
    for k in range(11):
        x0 = 620 + 28 * k
        tip = np.array([x0 + 40 * math.sin(k), 760.0])
        goal = np.array([bx - 60 + 6 * k, by + 70])
        end = mix(np.array([x0 - 30 + 8 * k, 560.0 + 18 * abs(k - 5)]), goal, pull * 0.75)
        pts = [mix(mix(np.array([x0, 900.0]), tip, s), mix(tip, end, s), s) for s in np.linspace(0, 1, 18)]
        S.line(pts, (0.55, 0.38, 0.22), 3, 0.9)
    S.disc(bx, by, 120, (0.62, 0.16, 0.20), 0.92, glow=20)
    S.disc(bx - 38, by - 44, 26, (1, 0.8, 0.8), 0.25)
    S.line([(bx, by + 120), (bx + 10, by + 150), (bx - 6, by + 200)], PALE, 2, 0.8)
    for k in range(9):
        a = k * 0.7 + 0.3
        sign(S, bx + 72 * math.cos(a), by + 72 * math.sin(a), -1, 11, ease((n.x - 0.3) / 0.6))


def candle(S, n):
    cx, cy = CX, 640
    grow = max(0.0, n.x - 0.2) * 170
    S.field([dipole(cx, cy - 40, 1.0, 2 * math.pi / 220, n.t * 2 * math.pi * 0.75)], GOLD, n.t, gain=0.75,
            mask=disc_mask(cx, cy - 40, grow, 60) * np.clip(1.2 - np.hypot(_X - cx, _Y - cy) / 1300, 0, 1))
    S.settle()
    S.poly([(cx - 34, cy), (cx + 34, cy), (cx + 34, cy + 260), (cx - 34, cy + 260)], (0.86, 0.80, 0.70), 1.0)
    S.line([(cx, cy), (cx, cy - 18)], (0.2, 0.15, 0.1), 3)
    flick = 1 + 0.06 * math.sin(n.t * 23) + 0.04 * math.sin(n.t * 37)
    flame = [(cx + 20 * math.sin(a), cy - 50 + 28 * math.cos(a) - 50 * flick * max(0.0, -math.cos(a)) ** 2) for a in np.linspace(0, 2 * math.pi, 48)]
    S.poly(flame, (1.0, 0.78, 0.40), 1.0, glow=26)
    S.disc(cx, cy - 34, 9, (1, 1, 0.9), 1.0, glow=10)


def three_things(S, n):
    merge = n.on("o_one|1", 1.6, 0.3)
    S.field([dipole(CX, CY, 1.0, 2 * math.pi / 260, n.t * 2 * math.pi * 0.6)], GOLD, n.t, gain=0.5 * merge)
    S.field([current(CX, CY, 1.0)], BLUE, n.t, gain=0.5, fade=merge * 0.6)
    S.settle()
    names = [("magnetism", "磁"), ("electricity", "电"), ("light", "光")]
    for k, (en, zh) in enumerate(names):
        x = mix(CX + (k - 1) * 520, CX, merge)
        a = ease((n.x - 0.3 * k) / 0.7) * clamp(1 - 2 * merge)
        say(S, x, CY + 10, en, zh, 64, a, (GOLD, BLUE, IVORY)[[1, 0, 2][k]])
    say(S, CX, CY + 10, "one thing", "同一回事", 76, clamp(2 * merge - 1) * n.out)


def maxwell_intro(S, n):
    wave = n.on("o_maxwell|1", 1.2)
    S.field([dipole(1250, CY, 1.0, 2 * math.pi / 240, n.t * 2 * math.pi * 0.6)], GOLD, n.t, gain=0.8,
            mask=disc_mask(1250, CY, max(0.0, n.since("o_maxwell|1")) * 200, 80))
    S.settle()
    k = 1 - 0.75 * wave
    portrait(S, n, "maxwell", 430, CY, 640, "", "", k)
    if wave < 1:
        S.text(860, CY - 20, "James Clerk Maxwell", 64, "serif", IVORY, ease(n.x / 0.8) * (1 - wave), "l")
        S.text(860, CY + 50, "詹姆斯·克拉克·麦克斯韦", 42, "han", (0.93, 0.80, 0.55), ease(n.x / 0.8) * (1 - wave), "l")
        S.text(860, CY + 110, "1831 – 1879", 38, "italic", PALE, ease(n.x / 0.8) * (1 - wave), "l")
    c = n.on("o_maxwell|2", 0.8)
    S.math(1250, 140, r"v = c", 78, IVORY, c)
    S.text(1250, 236, "the speed of light · 光速", 34, "sans", PALE, c)


def title(S, n):
    S.field([dipole(CX, 560, 1.0, 2 * math.pi / 300, n.t * 2 * math.pi * 0.5)], GOLD, n.t, gain=0.42)
    S.field([current(CX, 560, 0.8)], BLUE, n.t, gain=0.25)
    S.settle()
    S.dim(0.25)
    k = ease(n.x / 1.4) * n.out
    S.text(CX, 230, "Maxwell's Equations", 116, "title", IVORY, k)
    S.text(CX, 330, "麦克斯韦方程组", 62, "han", (0.93, 0.80, 0.55), k, spacing=10)
    for i in range(4):
        a = n.on("t_name|1", 0.7, 0.35 * i) * n.out
        eq(S, i, CX + (-420 if i % 2 == 0 else 420), 520 + 170 * (i // 2), 66, a)


def plan(S, n):
    S.field([dipole(1500, CY, 1.0, 2 * math.pi / 260, n.t * 2 * math.pi * 0.6)], GOLD, n.t, gain=0.3 + 0.5 * n.on("t_plan|2", 1.0))
    S.settle()
    S.dim(0.35)
    for i in range(4):
        y = 180 + 190 * i
        a = ease((n.x - 0.15 * i) / 0.6) * n.out
        w = a * ease((n.since("t_plan|1") - 0.5 * i) / 0.6)
        eq(S, i, 420, y, 56, a)
        S.text(820, y - 2, WORDS[i][0], 33, "sans", IVORY, w, "l")
        S.text(820, y + 44, WORDS[i][1], 28, "hansans", (0.93, 0.80, 0.55), w, "l")


# ------------------------------------------------------------------ 1 fields


def amber(S, n):
    ax, ay = 760, 420
    S.field([charge(ax, ay, -1.4)], GOLD, n.t, gain=0.7, fade=ease((n.x - 0.4) / 1.0))
    S.settle()
    jump = n.on("f_amber|1", 1.4, 0.4)
    r = np.random.default_rng(4)
    for k in range(16):
        x0, y0 = 520 + 32 * k + r.uniform(-10, 10), 820 + r.uniform(-10, 10)
        a0 = r.uniform(0, 3.1)
        reach = clamp(jump * 1.6 - k * 0.04) if k % 3 else 0
        gx, gy = ax + 120 * math.cos(1.2 + k * 0.32), ay + 120 * math.sin(1.2 + k * 0.32)
        x, y = mix(x0, gx, ease(reach)), mix(y0, gy, ease(reach)) - 40 * math.sin(math.pi * reach)
        L = 22
        S.line([(x - L * math.cos(a0), y - L * math.sin(a0)), (x + L * math.cos(a0), y + L * math.sin(a0))], (0.86, 0.74, 0.40), 4, 1)
    pts = [(ax + (125 + 14 * math.sin(3 * a + 1)) * math.cos(a), ay + (100 + 10 * math.cos(2 * a)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60)]
    S.poly(pts, (0.95, 0.52, 0.10), 0.88, glow=24)
    S.disc(ax - 40, ay - 36, 22, (1, 0.9, 0.6), 0.35)
    for k in range(7):
        sign(S, ax + 70 * math.cos(k * 0.9), ay + 55 * math.sin(k * 0.9), -1, 10, n.on("f_amber|1", 0.6))
    g = n.on("f_amber|2", 0.8)
    S.text(1340, 380, "ēlektron", 96, "italic", GOLD, g)
    S.text(1340, 470, "amber · 琥珀", 40, "serif", PALE, g)
    S.text(1340, 600, "electricity", 64, "serif", IVORY, n.on("f_amber|2", 0.8, 2.0))


def two_charges(S, n):
    split = n.on("f_two|1", 0.9)
    if split < 1:
        srcs = [charge(700, CY, 1), charge(1220, CY, -1)]
        S.field(srcs, GOLD, n.t, fade=1 - split)
        S.settle()
        sign(S, 700, CY, 1, 26, 1 - split)
        sign(S, 1220, CY, -1, 26, 1 - split)
    if split > 0:
        d = 150 + 40 * ease(n.since("f_two|1") / 3)
        e = 150 - 40 * ease(n.since("f_two|1") / 3)
        top = [charge(CX - d, 260, 1), charge(CX + d, 260, 1)]
        low = [charge(CX - e, 680, 1), charge(CX + e, 680, -1)]
        S.field(top + low, GOLD, n.t, fade=split)
        S.settle()
        for x, q in ((CX - d, 1), (CX + d, 1)):
            sign(S, x, 260, q, 24, split)
        S.arrow(CX - d - 34, 260, CX - d - 130, 260, IVORY, 4, split)
        S.arrow(CX + d + 34, 260, CX + d + 130, 260, IVORY, 4, split)
        sign(S, CX - e, 680, 1, 24, split)
        sign(S, CX + e, 680, -1, 24, split)
        S.arrow(CX - e + 34, 680, CX - e + 110, 680, IVORY, 4, split)
        S.arrow(CX + e - 34, 680, CX + e - 110, 680, IVORY, 4, split)
        S.text(330, 270, "like charges repel", 36, "sans", PALE, split, "l")
        S.text(330, 316, "同种相斥", 30, "hansans", (0.93, 0.80, 0.55), split, "l")
        S.text(330, 690, "opposites attract", 36, "sans", PALE, split, "l")
        S.text(330, 736, "异种相吸", 30, "hansans", (0.93, 0.80, 0.55), split, "l")


def coulomb(S, n):
    graph = n.on("f_two|3", 0.8, -0.2)
    S.photo("coulomb", 560, CY, 760, ease(n.x / 0.8) * (1 - 0.6 * graph), zoom=1.03 + 0.05 * n.x / n.d)
    S.text(1000, 200, "Charles-Augustin de Coulomb, 1785", 40, "serif", IVORY, ease(n.x / 0.8), "l")
    S.text(1000, 250, "库仑的扭秤", 32, "han", (0.93, 0.80, 0.55), ease(n.x / 0.8), "l")
    if graph > 0:
        x0, y0, w, h = 1020, 760, 720, 420
        S.line([(x0, y0 - h), (x0, y0), (x0 + w, y0)], PALE, 3, graph)
        r = np.linspace(0.18, 1, 200)
        k = clamp(n.since("f_two|3") / 2.0)
        pts = [(x0 + w * u, y0 - h * min(1, 0.032 / u**2)) for u in r[: max(2, int(200 * k))]]
        S.line(pts, GOLD, 4, graph, glow=4)
        S.text(x0 + w, y0 + 50, "distance r", 30, "italic", PALE, graph, "r")
        S.text(x0 - 20, y0 - h - 10, "force", 30, "italic", PALE, graph, "r")
        S.math(x0 + w * 0.62, y0 - h * 0.62, r"F \propto \frac{q_1 q_2}{r^2}", 60, IVORY, graph)


def wonder(S, n):
    k = ease(n.x / 0.6) * (1 - n.on("f_how|1", 0.6, -0.3))
    bob = 14 * math.sin(n.t * 1.3)
    sign(S, 700 + bob, CY - bob * 0.5, 1, 28, k)
    sign(S, 1220 - bob, CY + bob * 0.5, -1, 28, k)
    for j in range(9):
        x = 760 + 50 * j
        S.disc(x, CY + 6 * math.sin(n.t * 2 + j), 4, PALE, k * 0.6)
    S.text(CX, CY - 80, "?", 120, "title", IVORY, k * ease((n.x - 0.8) / 0.6))
    f = n.on("f_how|1", 0.8, -0.3)
    if f > 0:
        w, h = S.photo("faraday", 600, CY, 700, f, zoom=1.0 + 0.05 * clamp(n.since("f_how|1") / 8), drift=(0, -0.4))
        S.text(1000, CY - 40, "Michael Faraday", 64, "serif", IVORY, f, "l")
        S.text(1000, CY + 30, "迈克尔·法拉第", 42, "han", (0.93, 0.80, 0.55), f, "l")
        S.text(1000, CY + 92, "1791 – 1867", 38, "italic", PALE, f, "l")
        S.text(1000, CY + 160, "bookbinder's apprentice · 装订学徒", 32, "sans", PALE, f * n.on("f_how|1", 0.8, 1.5), "l")


def filings(S, n):
    live = n.on("f_filings|2", 1.4, -0.3)
    srcs = magnet(CX, CY, 420, 110)
    if live < 1:
        S.photo("filings", CX, CY, 820, (1 - live) * ease(n.x / 0.8), zoom=1.02 + 0.10 * clamp(n.x / 9), frame=True, tone=0.6)
    if live > 0:
        S.field(srcs, BLUE, n.t, fade=live, gain=1.1, knee=0.6)
        S.settle()
        bar(S, CX, CY, 420, 110, 0, live)
    S.text(CX, 90, "lines of force · 力线", 46, "serif", IVORY, n.on("f_filings|1", 0.8) * n.out)


def arrows_field(S, n):
    q = (720, CY)
    srcs = [charge(*q, 1)]
    S.field(srcs, GOLD, n.t, gain=0.5)
    S.settle()
    sign(S, *q, 1, 30)
    show = n.on("f_field|1", 0.8)
    xs, ys = np.meshgrid(np.arange(160, 1800, 120), np.arange(110, 860, 120))
    xs, ys = xs.ravel().astype("f8"), ys.ravel().astype("f8")
    vx, vy = field_at(srcs, xs, ys)
    m = np.hypot(vx, vy) + 1e-9
    for k in range(len(xs)):
        if math.hypot(xs[k] - q[0], ys[k] - q[1]) < 70:
            continue
        L = min(54, 16 + 30 * math.sqrt(m[k] / 0.4))
        S.arrow(xs[k] - vx[k] / m[k] * L / 2, ys[k] - vy[k] / m[k] * L / 2, xs[k] + vx[k] / m[k] * L / 2, ys[k] + vy[k] / m[k] * L / 2,
                IVORY, 2, show * 0.8, 10)
    test = n.on("f_field|2", 0.6)
    if test > 0:
        u = n.since("f_field|2")
        tx, ty = 1240 + 120 * math.cos(u * 0.6), 330 + 160 * math.sin(u * 0.6)
        fx, fy = field_at(srcs, [tx], [ty])
        f = math.hypot(fx[0], fy[0])
        S.arrow(tx, ty, tx + fx[0] / f * 110, ty + fy[0] / f * 110, RED, 5, test, 18, glow=4)
        sign(S, tx, ty, 1, 14, test)
        S.text(tx + 30, ty - 30, "test charge", 30, "italic", PALE, test, "l")


def key(S, n):
    pulse_ = 1 + 0.3 * n.on("f_key|2", 1.0)
    S.field([charge(540, CY, 1.0 * pulse_)], GOLD, n.t, mask=box_mask(0, 0, 960, H, 30))
    S.field([current(1380, CY, 1.0 * pulse_)], BLUE, n.t, mask=box_mask(960, 0, W, H, 30))
    S.settle()
    sign(S, 540, CY, 1, 26)
    wire_end(S, 1380, CY, True, 24)
    say(S, 540, 120, "electric field  E", "电场", 46, ease(n.x / 0.8), GOLD)
    say(S, 1380, 120, "magnetic field  B", "磁场", 46, ease((n.x - 0.4) / 0.8), BLUE)


def two_men(S, n):
    eqs = n.on("f_maxwell|2", 1.0)
    a = ease(n.x / 0.8) * (1 - 0.7 * eqs)
    push = 1.02 + 0.06 * clamp(n.x / n.d)
    S.photo("faraday", 560, 420, 560, a, zoom=push, drift=(0, -0.4))
    S.photo("maxwell", 1360, 420, 560, a * n.on("f_maxwell|1", 0.8, -0.6), zoom=push, drift=(0, -0.4))
    S.text(560, 770, "Faraday  1791 – 1867", 38, "serif", IVORY, a)
    S.text(1360, 770, "Maxwell  1831 – 1879", 38, "serif", IVORY, a * n.on("f_maxwell|1", 0.8, -0.6))
    for i in range(4):
        eq(S, i, CX + (-430 if i % 2 == 0 else 430), 330 + 200 * (i // 2), 64, eqs * ease((n.since("f_maxwell|2") - 0.3 * i) / 0.6))


# ------------------------------------------------------------------ 2 gauss


def big_eq(S, n, i, name, zh, srcs, tint):
    S.field(srcs, tint, n.t, gain=0.45)
    S.settle()
    S.dim(0.2)
    k = ease(n.x / 0.9) * n.out
    eq(S, i, CX, CY - 40, 120, k)
    S.text(CX, CY + 160, name, 46, "serif", IVORY, k)
    S.text(CX, CY + 220, zh, 34, "han", (0.93, 0.80, 0.55), k)


def bubble_empty(S, n):
    srcs = [charge(420, CY, 1.2), charge(1500, CY, -1.2)]
    S.field(srcs, GOLD, n.t, gain=0.75)
    S.settle()
    sign(S, 420, CY, 1, 26)
    sign(S, 1500, CY, -1, 26)
    a = ease(n.x / 0.8)
    S.disc(CX, CY, 200, (0.9, 0.95, 1.0), a * 0.06)
    out = n.on("g_bubble|1", 0.6)
    inn = n.on("g_bubble|2", 0.6)
    S.ring(CX, CY, 200, IVORY, 2, a, glow=3)
    ang = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    px, py = CX + 200 * np.cos(ang), CY + 200 * np.sin(ang)
    vx, vy = field_at(srcs, px, py)
    normal = vx * np.cos(ang) + vy * np.sin(ang)
    for k in range(28):
        m = float(np.clip(normal[k] * 70, -70, 70))
        cx, cy = math.cos(ang[k]), math.sin(ang[k])
        if m > 6:
            S.arrow(px[k], py[k], px[k] + cx * m, py[k] + cy * m, GOLD, 3, out, 12)
        elif m < -6:
            S.arrow(px[k] - cx * m, py[k] - cy * m, px[k], py[k], RED, 3, inn, 12)
    S.text(CX + 320, CY - 200, "out", 40, "sans", GOLD, out)
    S.text(CX - 320, CY - 200, "in", 40, "sans", RED, inn)
    fl = n.on("g_bubble|3", 0.6)
    S.text(CX, 840, "flux = out − in   · 通量", 44, "serif", IVORY, fl)


def gauss_law(S, n):
    srcs = [charge(CX, 540, 1.2)]
    S.field(srcs, GOLD, n.t, gain=0.7)
    S.settle()
    sign(S, CX, 540, 1, 26)
    flux_arrows(S, srcs, CX, 540, 190, ease(n.x / 0.8))
    k = ease(n.x / 0.8)
    S.math(CX, 150, r"\oint\;\;\mathbf{E}\cdot d\mathbf{A} = \frac{Q_{\mathrm{inside}}}{\varepsilon_0}", 78, IVORY, k)
    S.text(CX + 160, 590, "Q", 54, "italic", IVORY, n.on("g_law|1", 0.6), "l")
    S.math(1480, 760, r"\varepsilon_0 \approx 8.854\times10^{-12}\ \mathrm{F/m}", 46, PALE, n.on("g_law|2", 0.6))


def cases(S, n):
    pos, neg = (640, CY), (1280, CY)
    srcs = [charge(*pos, 1.0), charge(*neg, -1.0)]
    S.field(srcs, GOLD, n.t, gain=0.75)
    S.settle()
    sign(S, *pos, 1, 26)
    sign(S, *neg, -1, 26)
    m1, m2 = n.on("g_cases|1", 1.2), n.on("g_cases|2", 1.4)
    x = mix(mix(pos[0], neg[0], m1), CX, m2)
    r = mix(170, 470, m2)
    flux_arrows(S, srcs, x, CY, r, ease(n.x / 0.6), count=int(mix(26, 44, m2)))
    for label, a in (("flux > 0", clamp(1 - 2 * m1)), ("flux < 0", clamp(2 * m1 - 1) * clamp(1 - 2 * m2)), ("flux = 0", clamp(2 * m2 - 1))):
        S.text(x + (r + 60 if r > 300 else 0), max(90, CY - r - 50) if r <= 300 else CY - 120, label, 44, "serif", IVORY, a, "l" if r > 300 else "m")


def empty(S, n):
    srcs = [even(1.0, 0.0)]
    S.field(srcs, GOLD, n.t, gain=0.7)
    S.settle()
    x = mix(1300, CX, ease(n.x / 1.6))
    flux_arrows(S, srcs, x, CY, 210, 1.0, scale=55)
    S.text(x, CY - 290, "no charge inside", 40, "serif", IVORY, n.on("g_empty", 0.6, 0.6))
    S.text(x, CY + 300, "flux = 0", 48, "serif", IVORY, n.on("g_empty|2", 0.6))


def divergence(S, n):
    shrink = ease(n.x / 2.4)
    cloud = n.on("g_point|2", 1.0)
    r = np.random.default_rng(2)
    pts = [(CX + 90 * math.sqrt(u) * math.cos(v), 560 + 90 * math.sqrt(u) * math.sin(v)) for u, v in r.random((14, 2)) * (1, 6.283)]
    srcs = [charge(CX, 560, 1.3 * (1 - cloud))] + [charge(x, y, 1.3 / 14 * cloud) for x, y in pts]
    S.field(srcs, GOLD, n.t, gain=0.75)
    S.settle()
    if cloud < 1:
        sign(S, CX, 560, 1, 24, 1 - cloud)
    for x, y in pts:
        S.disc(x, y, 6, RED, cloud, glow=4)
    if shrink < 1:
        S.ring(CX, 560, mix(230, 30, shrink), IVORY, 2, 1 - shrink * 0.8)
    k = n.on("g_point|2", 0.8)
    eq(S, 0, CX, 150, 90, k)
    S.text(CX, 260, "divergence · 散度", 40, "serif", IVORY, k)
    S.text(CX + 260, 600, "ρ  charge density", 34, "italic", PALE, n.on("g_point|3", 0.6), "l")


def meaning(S, n):
    spots = [(420, 300, 1), (760, 640, -1), (1060, 260, 1), (1300, 620, -1), (1560, 340, 1), (600, 820, -1)]
    srcs = [charge(x, y, q) for x, y, q in spots]
    S.field(srcs, GOLD, n.t, gain=0.85)
    S.settle()
    for k, (x, y, q) in enumerate(spots):
        sign(S, x, y, q, 22, ease((n.x - 0.1 * k) / 0.5))
    S.text(CX, 90, "+  begin · 起点", 40, "sans", RED, n.on("g_meaning", 0.6, 0.6), "r")
    S.text(CX + 40, 90, "−  end · 终点", 40, "sans", NEG, n.on("g_meaning|1", 0.6), "l")


def inverse_square(S, n):
    c = (700, CY)
    S.field([charge(*c, 1)], GOLD, n.t, gain=0.4)
    S.settle()
    sign(S, *c, 1, 24)
    grow = n.on("g_coulomb|1", 1.0)
    for k in range(24):
        a = 2 * math.pi * k / 24
        S.line([(c[0] + 34 * math.cos(a), c[1] + 34 * math.sin(a)), (c[0] + 420 * math.cos(a), c[1] + 420 * math.sin(a))], GOLD, 2, 0.5 * grow)
    for r, label in ((150, "r"), (300, "2r")):
        a = n.on("g_coulomb|2", 0.8, 0.0 if r == 150 else 0.8)
        S.ring(*c, r, IVORY, 2, a)
        S.text(c[0] + r * 0.72, c[1] - r * 0.72 - 10, label, 38, "italic", IVORY, a)
    S.text(1180, 330, "area × 4", 46, "serif", IVORY, n.on("g_coulomb|2", 0.8, 1.4), "l")
    S.text(1180, 410, "field ÷ 4", 46, "serif", GOLD, n.on("g_coulomb|3", 0.8), "l")
    S.math(1380, 600, r"E = \frac{q}{4\pi\varepsilon_0 r^2}", 66, IVORY, n.on("g_coulomb|3", 0.8, 1.0))


# ------------------------------------------------------------------ 3 no monopoles


def cut(S, n):
    split = n.on("b_cut|2", 1.6)
    gap = 120 * split
    if split <= 0:
        srcs = magnet(CX, CY, 560, 120)
    else:
        srcs = magnet(CX - 140 - gap, CY, 280, 120) + magnet(CX + 140 + gap, CY, 280, 120)
    S.field(srcs, BLUE, n.t, gain=1.0, knee=0.6)
    S.settle()
    if split <= 0:
        bar(S, CX, CY, 560, 120)
        c = n.on("b_cut|1", 0.6)
        S.line([(CX, CY - 110), (CX, CY + 110)], IVORY, 3, c, glow=4)
        S.text(CX + 230, CY - 120, "N alone?", 40, "italic", IVORY, n.on("b_cut|1", 0.6, 1.0))
    else:
        bar(S, CX - 140 - gap, CY, 280, 120)
        bar(S, CX + 140 + gap, CY, 280, 120)


def monopole(S, n):
    S.field([charge(CX, CY, 1.0)], BLUE, n.t, gain=0.7 * ease(n.x / 1.0))
    S.settle()
    S.disc(CX, CY, 40, (0.62, 0.16, 0.13), 1, glow=10)
    S.text(CX, CY + 18, "N", 50, "sans", IVORY, 1, shadow=0)
    S.text(CX, 160, "a magnetic monopole · 磁单极子", 46, "serif", IVORY, ease(n.x / 0.8))
    S.text(CX, 800, "never found · 从未发现", 44, "serif", RED, n.on("b_search|1", 0.8))


def closed(S, n):
    srcs = magnet(CX, CY, 520, 120)
    S.field(srcs, BLUE, n.t, gain=0.85, knee=0.6)
    S.settle()
    bar(S, CX, CY, 520, 120, solid=0.35)
    b = 1 - n.on("b_closed|1", 0.6)
    flux_arrows(S, srcs, CX + 260, CY, 120, b * ease(n.x / 0.6), scale=12, cap=60)
    S.text(CX + 260, CY - 170, "in = out", 40, "serif", IVORY, b * ease((n.x - 1.2) / 0.6))
    S.text(CX, 140, "flux of B = 0", 46, "serif", IVORY, b * ease((n.x - 1.6) / 0.6))
    loops = loops_for(CX, CY, 520, 120)
    for j, pts in enumerate(loops):
        a = n.on("b_closed|2", 0.6, 0.4 * j)
        k = clamp(n.since("b_closed|2", 0.4 * j) / 3.0)
        if k > 0:
            S.line(pts[: max(2, int(len(pts) * k))], (0.75, 0.90, 1.0), 4, a, glow=5)
            i = min(len(pts) - 1, int(len(pts) * k))
            S.disc(*pts[i], 7, IVORY, a, glow=6)


@lru_cache(None)
def loops_for(x, y, length, width):
    srcs = magnet(x, y, length, width)
    return [stream(srcs, x - 100, y + dy, 3.0, 2600) for dy in (-30, 30)]


# ------------------------------------------------------------------ 4 faraday


def ring_photo(S, n):
    a = ease(n.x / 0.8)
    S.photo("ring", 600, CY, 760, a, zoom=1.02 + 0.06 * n.x / n.d, tone=0.7)
    S.text(1060, 380, "29 August 1831", 64, "serif", IVORY, n.on("d_ring|1", 0.8), "l")
    S.text(1060, 450, "1831年8月29日", 42, "han", (0.93, 0.80, 0.55), n.on("d_ring|1", 0.8), "l")
    S.text(1060, 560, "two coils on one iron ring", 36, "sans", PALE, n.on("d_ring|2", 0.8), "l")
    S.text(1060, 606, "铁环上的两组线圈", 30, "hansans", (0.93, 0.80, 0.55), n.on("d_ring|2", 0.8), "l")


def faraday_ring(S, n):
    c, R, th = (CX, 450), 220, 70
    on, off = when("d_twitch", 1.2), when("d_twitch|2", 0.4)
    level = ease((n.t - on) / 0.25) * (1 - ease((n.t - off) / 0.25))
    rate = (math.exp(-((n.t - on - 0.12) / 0.25) ** 2) - math.exp(-((n.t - off - 0.12) / 0.25) ** 2))
    S.field([whirl(*c, 1.6, 10)], BLUE, n.t, mask=disc_mask(*c, R + th / 2, 3) * (1 - disc_mask(*c, R - th / 2, 3)), fade=level, gain=1.3)
    S.settle()
    S.ring(*c, R, (0.42, 0.42, 0.46), th, 0.55)
    S.ring(*c, R + th / 2, PALE, 2, 0.8)
    S.ring(*c, R - th / 2, PALE, 2, 0.8)
    for side in (-1, 1):  # coils
        for k in range(9):
            a = math.pi * (0.5 + 0.5 * side) + (k - 4) * 0.12
            x0, y0 = c[0] + (R - th / 2 - 8) * math.cos(a), c[1] + (R - th / 2 - 8) * math.sin(a)
            x1, y1 = c[0] + (R + th / 2 + 8) * math.cos(a), c[1] + (R + th / 2 + 8) * math.sin(a)
            S.line([(x0, y0), (x1, y1)], (0.85, 0.55, 0.30), 5, 1)
    # battery and switch on the left
    S.line([(c[0] - R - 40, 380), (380, 380), (380, 520), (c[0] - R - 40, 520)], (0.85, 0.55, 0.30), 3)
    S.line([(360, 430), (400, 430)], IVORY, 5)
    S.line([(370, 452), (390, 452)], IVORY, 5)
    S.text(300, 300, "battery", 32, "italic", PALE, 1)
    S.text(300, 620, "ON" if level > 0.5 else "OFF", 40, "sans", GOLD if level > 0.5 else GREY, 1)
    # the meter on the right
    mx, my = 1560, 450
    S.line([(c[0] + R + 40, 380), (mx - 60, 380), (mx - 60, 420)], (0.85, 0.55, 0.30), 3)
    S.line([(c[0] + R + 40, 520), (mx - 60, 520), (mx - 60, 480)], (0.85, 0.55, 0.30), 3)
    meter(S, mx, my, rate * 1.0)


def meter(S, x, y, value, r=110, label="current"):
    S.disc(x, y, r, (0.09, 0.09, 0.11), 0.95)
    S.ring(x, y, r, PALE, 3)
    for k in range(-4, 5):
        a = -math.pi / 2 + k * 0.22
        S.line([(x + (r - 18) * math.cos(a), y + (r - 18) * math.sin(a)), (x + (r - 6) * math.cos(a), y + (r - 6) * math.sin(a))], PALE, 2)
    a = -math.pi / 2 + clamp(value, -1.1, 1.1) * 0.9
    S.line([(x, y + 20), (x + (r - 20) * math.cos(a), y + (r - 20) * math.sin(a))], RED, 4, glow=3)
    S.disc(x, y + 20, 7, IVORY)
    S.text(x, y + r + 50, label, 30, "italic", PALE)


def magnet_coil(S, n):
    # the magnet goes in during the first three captions and stops on the last
    t0, t1 = when("d_change", 0.3), when("d_change|3", -0.2)
    u = (n.t - t0) / (t1 - t0)
    pos = mix(380, 1010, ease(clamp(u)))
    vel = (ease(clamp(u + 0.01)) - ease(clamp(u - 0.01))) / 0.02 / (t1 - t0) * 2.2 if 0 < u < 1 else 0.0
    vel *= math.sin(math.pi * clamp(u)) ** 0.3
    srcs = magnet(pos, CY, 380, 100)
    S.field(srcs, BLUE, n.t, knee=0.6)
    S.settle()
    coil = (1080, 1460)
    for k in range(11):
        x = mix(*coil, k / 10)
        S.line([(x + 18 * math.cos(a), CY + 150 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 30)], (0.85, 0.55, 0.30), 5, 0.9)
    bar(S, pos, CY, 380, 100)
    for k in range(11):
        x = mix(*coil, k / 10)
        S.line([(x - 18 * math.cos(a), CY + 150 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 30)], (0.85, 0.55, 0.30), 5, 0.9)
    S.line([(coil[1], CY + 150), (coil[1] + 120, CY + 150), (coil[1] + 120, 770)], (0.85, 0.55, 0.30), 3)
    S.line([(coil[0], CY + 150), (coil[0], 770), (coil[1] + 30, 770)], (0.85, 0.55, 0.30), 3)
    meter(S, 1640, 760, vel, 90)
    still = n.on("d_change|3", 0.5, 0.6)
    S.text(1010, 170, "moving: current", 40, "serif", GOLD, n.on("d_change|2", 0.6) * (1 - n.on("d_change|3", 0.4)))
    S.text(1010, 170, "still: nothing", 40, "serif", PALE, still)


def faraday_law(S, n):
    c, R = (760, 540), 200
    w = 2 * math.pi / 5.0
    level = math.sin(w * n.x)
    rate = math.cos(w * n.x)
    S.field([whirl(*c, -1.6 * rate, R)], GOLD, n.t, gain=0.9 * ease(n.x / 0.8), speed=0.5 * (1 if rate >= 0 else -1))
    S.settle()
    S.ring(*c, R, BLUE, 2, 0.6)
    for k in range(-3, 4):
        for j in range(-3, 4):
            x, y = c[0] + 52 * k, c[1] + 52 * j
            if math.hypot(x - c[0], y - c[1]) < R - 20:
                a = 0.3 + 0.7 * abs(level)
                if level >= 0:
                    S.disc(x, y, 6, BLUE, a, glow=3)
                    S.ring(x, y, 14, BLUE, 2, a * 0.6)
                else:
                    S.line([(x - 9, y - 9), (x + 9, y + 9)], BLUE, 3, a)
                    S.line([(x - 9, y + 9), (x + 9, y - 9)], BLUE, 3, a)
    S.text(c[0], c[1] + R + 60, "changing B", 38, "italic", BLUE)
    eq(S, 2, 1440, 300, 86, ease(n.x / 0.8))
    S.text(1440, 460, "Faraday's law · 法拉第定律", 40, "serif", IVORY, ease(n.x / 0.8))
    S.text(1440, 600, "E curls round · 电场打旋", 38, "serif", GOLD, n.on("d_law|2", 0.6))


def curl(S, n):
    c, R = (760, 520), 260
    S.field([whirl(*c, 1.5, R)], GOLD, n.t, gain=0.85)
    S.settle()
    wheel = n.on("d_curl|2", 0.6)
    spin = n.since("d_curl|2") * 1.3 if wheel > 0 else 0
    for (x, y, s) in ((c[0], c[1], 1.0), (c[0] + 130, c[1] - 60, 1.0)):
        S.ring(x, y, 62, IVORY, 3, wheel * 0.7)
        for b in range(6):
            a = -spin * s + b * math.pi / 3
            S.line([(x + 10 * math.cos(a), y + 10 * math.sin(a)), (x + 58 * math.cos(a), y + 58 * math.sin(a))], IVORY, 7, wheel)
        S.disc(x, y, 10, IVORY, wheel)
    eq(S, 2, 1450, 250, 80, ease(n.x / 0.8))
    S.text(1450, 400, "curl · 旋度", 54, "serif", IVORY, ease(n.x / 0.8))
    S.text(1450, 470, "how hard it circulates", 34, "sans", PALE, n.on("d_curl|1", 0.6))
    S.text(1450, 640, "paddle wheel spins", 38, "italic", IVORY, n.on("d_curl|3", 0.6))


def lenz(S, n):
    loop = 1300
    u = clamp(n.x / max(n.d - 0.5, 1))
    pos = mix(380, 900, ease(u))
    vel = 2.0 * math.sin(math.pi * u)
    srcs = magnet(pos, CY, 340, 100)
    induced = [current(loop, CY - 150, 2.4 * vel), current(loop, CY + 150, -2.4 * vel)]
    S.field(srcs + induced, BLUE, n.t, knee=0.6)
    S.settle()
    bar(S, pos, CY, 340, 100)
    S.line([(loop - 30 * math.cos(a), CY + 150 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 30)], (0.85, 0.55, 0.30), 5, 0.5)
    wire_end(S, loop, CY - 150, True, 20)
    wire_end(S, loop, CY + 150, False, 20)
    p = n.on("d_minus|1", 0.6)
    S.arrow(loop - 60, CY, loop - 60 - 160 * min(1, vel), CY, RED, 6, p * min(1, vel * 1.5), 22, glow=4)
    S.text(loop - 140, CY - 60, "pushes back", 36, "italic", RED, p)
    S.text(CX, 140, "Lenz, 1834 · 楞次定律", 46, "serif", IVORY, n.on("d_minus|2", 0.6))
    eq(S, 2, CX, 150, 70, n.on("d_minus", 0.6) * (1 - n.on("d_minus|2", 0.6)))


def generator(S, n):
    a = n.t * 2 * math.pi * 0.35
    srcs = magnet(CX - 220, CY, 300, 110, a)
    S.field(srcs, BLUE, n.t, knee=0.6, mask=disc_mask(CX - 220, CY, 380, 60))
    S.settle()
    bar(S, CX - 220, CY, 300, 110, a)
    for side in (-1, 1):
        x = CX - 220 + side * 290
        S.poly([(x - 30, CY - 110), (x + 30, CY - 110), (x + 30, CY + 110), (x - 30, CY + 110)], (0.42, 0.42, 0.46), 0.8)
        for k in range(8):
            yy = CY - 90 + k * 26
            S.line([(x - 40, yy), (x + 40, yy + 8)], (0.85, 0.55, 0.30), 5)
    # the voltage, drawn as it is made
    x0, y0, w, h = 1180, CY, 560, 150
    S.line([(x0, y0), (x0 + w, y0)], GREY, 2, 0.7)
    ts = np.linspace(n.t - 4.0, n.t, 200)
    pts = [(x0 + w * (s - ts[0]) / 4.0, y0 - h * math.sin(s * 2 * math.pi * 0.35)) for s in ts if s > n.a]
    S.line(pts, GOLD, 4, 1, glow=4)
    S.text(x0 + w / 2, y0 + 220, "50 or 60 times a second", 38, "serif", IVORY, n.on("d_power|2", 0.6))
    S.text(x0 + w / 2, y0 + 270, "每秒反转 50 或 60 次", 32, "han", (0.93, 0.80, 0.55), n.on("d_power|2", 0.6))


def devices(S, n):
    items = [("transformer", "变压器"), ("induction hob", "电磁炉"), ("wireless charger", "无线充电")]
    for k, (en, zh) in enumerate(items):
        x = CX + (k - 1) * 520
        a = ease((n.x - 0.35 * k) / 0.6)
        wobble = math.sin(n.t * 2 * math.pi * 1.2)
        if k == 0:
            S.line([(x - 120, 300), (x + 120, 300), (x + 120, 560), (x - 120, 560)], (0.55, 0.56, 0.60), 26, a, closed=True)
            for j in range(7):
                S.line([(x - 150, 340 + 30 * j), (x - 90, 350 + 30 * j)], (0.85, 0.55, 0.30), 6, a)
                S.line([(x + 90, 345 + 25 * j), (x + 150, 355 + 25 * j)], (0.85, 0.55, 0.30), 5, a)
        elif k == 1:
            for j in range(5):
                S.ring(x, 560, 40 + 26 * j, (0.85, 0.55, 0.30), 4, a * 0.9)
            S.poly([(x - 160, 420), (x + 160, 420), (x + 140, 480), (x - 140, 480)], (0.30, 0.31, 0.34), a)
            S.line([(x + 160, 440), (x + 260, 430)], (0.30, 0.31, 0.34), 14, a)
        else:
            S.poly([(x - 140, 520), (x + 140, 520), (x + 140, 560), (x - 140, 560)], (0.25, 0.26, 0.29), a)
            for j in range(4):
                S.ring(x, 540, 30 + 18 * j, (0.85, 0.55, 0.30), 3, a * 0.6)
            S.poly([(x - 70, 330), (x + 70, 330), (x + 70, 500), (x - 70, 500)], (0.12, 0.13, 0.15), a)
            S.line([(x - 70, 330), (x + 70, 330), (x + 70, 500), (x - 70, 500)], PALE, 2, a, closed=True)
        for j in range(3):  # a breathing magnetic field
            S.ring(x, 440, 60 + 40 * j + 10 * wobble, BLUE, 2, a * 0.25 * (1 - j / 3), glow=4)
        say(S, x, 700, en, zh, 40, a)


# ------------------------------------------------------------------ 5 ampere and maxwell


def oersted(S, n):
    wire_compass(S, n, start=when("a_oersted|1", 0.6) - n.a)
    S.text(CX, 110, "Hans Christian Ørsted, 1820", 46, "serif", IVORY, ease((n.x - 0.4) / 0.8))
    S.text(CX, 170, "奥斯特", 34, "han", (0.93, 0.80, 0.55), ease((n.x - 0.4) / 0.8))


def ampere(S, n):
    S.field([current(1360, 560, 1.0)], BLUE, n.t, gain=0.7, mask=box_mask(980, 0, W, H, 80))
    S.settle()
    wire_end(S, 1360, 560, True, 22)
    k = ease(n.x / 0.8)
    portrait(S, n, "ampere", 520, 450, 660, "", "", k)
    S.text(520, 850, "André-Marie Ampère", 46, "serif", IVORY, n.on("a_ampere|1", 0.8))
    S.math(1360, 200, r"\nabla\times\mathbf{B}=\mu_0\mathbf{J}", 80, BLUE, n.on("a_ampere|2", 0.8))


GAP = (880, 1040)  # the plates of the capacitor
PLATE_Y = (290, 650)


def capacitor(S, n, charge_level, efield=0.0, bfield=0.0, gapb=0.0, flow=True):
    if efield > 0:
        q = 0.05 + 0.03 * charge_level
        S.field([plate(GAP[0], PLATE_Y[0], GAP[0], PLATE_Y[1], q), plate(GAP[1], PLATE_Y[0], GAP[1], PLATE_Y[1], -q)], GOLD, n.t, gain=0.9,
                fade=efield, mask=box_mask(GAP[0], PLATE_Y[0], GAP[1], PLATE_Y[1], 8))
    S.settle()
    wire = (0.85, 0.55, 0.30)
    S.line([(120, CY), (GAP[0], CY)], wire, 8)
    S.line([(GAP[1], CY), (1800, CY)], wire, 8)
    for x in GAP:
        S.line([(x, PLATE_Y[0]), (x, PLATE_Y[1])], (0.78, 0.78, 0.82), 12)
    for k in range(int(8 * charge_level)):
        y = PLATE_Y[0] + 30 + (PLATE_Y[1] - PLATE_Y[0] - 60) * (k + 0.5) / 8
        sign(S, GAP[0] - 26, y, 1, 11)
        sign(S, GAP[1] + 26, y, -1, 11)
    if flow:
        for k in range(18):
            x = 120 + ((k * 90 + n.t * 120) % 1680)
            if not GAP[0] - 10 < x < GAP[1] + 10:
                S.disc(x, CY, 6, IVORY, 0.9)
        S.arrow(300, CY - 50, 460, CY - 50, IVORY, 3, 0.8)
        S.text(380, CY - 80, "I", 40, "italic", IVORY)
    for x in [260, 520, 760, 1160, 1400, 1660] + ([CX] if gapb > 0 else []):  # magnetic field around the axis
        a = bfield if x != CX else gapb
        if a > 0:
            S.line([(x + 30 * math.cos(t), CY + 120 * math.sin(t)) for t in np.linspace(0.3, 2 * math.pi - 0.3, 50)], BLUE, 3, a, glow=4)
            S.arrow(x + 30 * math.cos(-0.5), CY + 120 * math.sin(-0.5), x + 30 * math.cos(-0.3) + 1, CY + 120 * math.sin(-0.3), BLUE, 3, a, 12)


def cap_problem(S, n):
    level = clamp(0.3 + n.x / 9)
    capacitor(S, n, level, bfield=n.on("a_problem|2", 0.8))
    S.text(CX, 180, "capacitor · 电容器", 46, "serif", IVORY, n.on("a_problem|1", 0.6))
    no = n.on("a_problem|3", 0.6)
    S.text(CX, 760, "no charge flows here", 38, "italic", RED, no)
    S.text(CX, 810, "这里没有电荷流过", 32, "han", RED, no)


def cap_loop(S, n):
    capacitor(S, n, 0.6, flow=True)
    lx = 600
    a = ease(n.x / 0.6)
    S.line([(lx + 40 * math.cos(t), CY + 170 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80)], IVORY, 4, a, glow=4)
    S.text(lx, CY - 200, "loop", 36, "italic", IVORY, a)
    flat = n.on("a_loop|1", 0.6) * (1 - n.on("a_loop|2", 0.6))
    S.poly([(lx + 40 * math.cos(t), CY + 170 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 80)], (0.6, 0.8, 1.0), 0.25 * flat)
    S.text(lx, CY + 250, "current passes through", 34, "sans", GOLD, flat)
    bulge = n.on("a_loop|2", 1.0)
    if bulge > 0:
        depth = 360 * bulge
        for k in range(9):
            t = k / 8
            x = lx + depth * math.sin(t * math.pi / 2)
            ry = 170 * math.cos(t * math.pi / 2) ** 0.6 * (1 - 0.05 * t)
            S.line([(x + 30 * math.cos(s), CY + ry * math.sin(s)) for s in np.linspace(0, 2 * math.pi, 60)], (0.6, 0.8, 1.0), 2, 0.5 * bulge)
        S.text(lx + 340, CY + 250, "no current through it", 34, "sans", RED, bulge)
    two = n.on("a_loop|3", 0.6)
    S.text(CX, 160, "same loop, two answers?", 46, "serif", IVORY, two)
    S.text(CX, 214, "同一个圈，两个答案？", 34, "han", (0.93, 0.80, 0.55), two)


def cap_fix(S, n):
    grow = n.on("a_fix|1", 1.0)
    capacitor(S, n, clamp(0.4 + n.x / 12), efield=grow, bfield=1.0, gapb=n.on("a_fix|2", 1.0))
    k = ease(n.x / 0.8)
    S.math(CX - 120, 150, r"\nabla\times\mathbf{B}=\mu_0\mathbf{J}\;+", 72, BLUE, k, "r")
    hi = n.on("a_fix", 0.8, 0.8)
    S.math(CX - 100, 150, r"\mu_0\varepsilon_0\frac{\partial\mathbf{E}}{\partial t}", 72, GOLD, hi, "l")
    S.line([(CX - 104, 92), (CX + 180, 92), (CX + 180, 214), (CX - 104, 214)], GOLD, 2, hi * n.on("a_fix|2", 0.6), closed=True, glow=4)
    S.text(CX, 760, "E growing · 电场增强", 38, "italic", GOLD, grow)


def displacement(S, n):
    capacitor(S, n, 0.8, efield=1.0, bfield=1.0, gapb=1.0)
    k = ease(n.x / 0.8)
    S.text(CX, 160, "displacement current", 56, "serif", GOLD, k)
    S.text(CX, 225, "位移电流", 40, "han", (0.93, 0.80, 0.55), k)
    S.text(CX, 790, "the same B all along · 处处衔接", 38, "serif", BLUE, n.on("a_displace|1", 0.6))


def mirror(S, n):
    k = ease(n.x / 0.8)
    eq(S, 2, 560, 200, 74, k)
    eq(S, 3, 1360, 200, 74, k)
    b = n.on("a_mirror|1", 0.6)
    e = n.on("a_mirror|2", 0.6)
    S.text(560, 330, "changing B → E", 40, "serif", GOLD, b)
    S.text(1360, 330, "changing E → B", 40, "serif", BLUE, e)
    # a chain of loops: each field's change winds up the next
    for j in range(7):
        x = 330 + j * 210
        a = ease((n.since("a_mirror|1") - 0.35 * j) / 0.6)
        if j % 2 == 0:
            S.line([(x + 140 * math.cos(t), 640 + 60 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 70)], GOLD, 5, a, glow=5)
        else:
            S.line([(x + 60 * math.cos(t), 640 + 140 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 70)], BLUE, 5, a, glow=5)


# ------------------------------------------------------------------ 6 light


def shake(S, n):
    start = when("l_shake|1", 0.3)
    u = n.t - start
    k, w = 2 * math.pi / 300, 2 * math.pi * 0.55
    amp = ease(u / 1.0)
    y = CY + 46 * amp * math.sin(w * u) if u > 0 else CY
    S.field([charge(CX, y, 1.0)], GOLD, n.t, fade=1 - ease(u / 2.0), gain=0.9)
    if u > 0:
        S.field([dipole(CX, CY, 1.0, k, w * u - math.pi / 2)], GOLD, n.t, fade=ease(u / 1.5),
                mask=disc_mask(CX, CY, u * w / k + 40, 70), gain=0.9)
        S.field([current(CX, CY, 0.0)], BLUE, n.t, fade=0)
    S.settle()
    sign(S, CX, y, 1, 22)
    S.text(CX, 110, "E makes B makes E …", 42, "serif", IVORY, n.on("l_shake|3", 0.6))


def plane_wave(S, n):
    """The wave in three dimensions: E up and down in gold, B side to side in blue, moving along the axis."""
    S.settle()
    yaw = -0.75 + 0.35 * math.sin(n.x * 0.18)
    pitch = 0.32
    def project(p):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        x1 = x * math.cos(yaw) + z * math.sin(yaw)
        z1 = -x * math.sin(yaw) + z * math.cos(yaw)
        y1 = y * math.cos(pitch) - z1 * math.sin(pitch)
        z2 = y * math.sin(pitch) + z1 * math.cos(pitch)
        f = 1500 / (1500 + z2)
        return np.stack([CX + x1 * f, 520 - y1 * f], -1)
    phase = n.t * 2 * math.pi * 0.45
    xs = np.linspace(-760, 760, 260)
    s = np.sin(2 * math.pi * xs / 420 - phase)
    a = ease(n.x / 0.8)
    axis = project(np.stack([xs, 0 * xs, 0 * xs], -1))
    S.line(axis, PALE, 2, a * 0.6)
    e = project(np.stack([xs, 200 * s, 0 * xs], -1))
    b = project(np.stack([xs, 0 * xs, 200 * s], -1))
    for i in range(0, 260, 8):
        S.line([axis[i], e[i]], GOLD, 2, a * 0.55)
        S.line([axis[i], b[i]], BLUE, 2, a * 0.55)
    S.line(e, GOLD, 5, a, glow=6)
    S.line(b, BLUE, 5, a, glow=6)
    tip = project(np.array([[840.0, 0, 0], [960.0, 0, 0]]))
    S.arrow(*tip[0], *tip[1], IVORY, 4, a, 22)
    S.text(*(project(np.array([840.0, 230, 0])) + (0, 0)), "E", 54, "italic", GOLD, n.on("l_free|2", 0.6))
    S.text(*(project(np.array([840.0, 0, 260])) + (0, 0)), "B", 54, "italic", BLUE, n.on("l_free|2", 0.6))
    S.text(*(tip[1] + (40, 14)), "c", 54, "italic", IVORY, n.on("l_free|3", 0.6), "l")


def wave_speed(S, n):
    S.field([dipole(CX, 1300, 1.0, 2 * math.pi / 300, n.t * 2 * math.pi * 0.5)], GOLD, n.t, gain=0.35)
    S.settle()
    k = n.on("l_speed|1", 0.8)
    S.math(CX, 300, r"\nabla^2\mathbf{E}=\mu_0\varepsilon_0\,\frac{\partial^2\mathbf{E}}{\partial t^2}", 80, IVORY, k)
    S.text(CX, 420, "a wave equation · 波动方程", 38, "serif", PALE, k)
    c = n.on("l_speed|2", 0.8)
    S.math(CX, 640, r"v=\frac{1}{\sqrt{\mu_0\varepsilon_0}}", 110, GOLD, c)


def bench(S, n):
    a = ease(n.x / 0.8)
    # charged plates
    S.line([(420, 260), (420, 560)], (0.78, 0.78, 0.82), 12, a)
    S.line([(620, 260), (620, 560)], (0.78, 0.78, 0.82), 12, a)
    for k in range(6):
        sign(S, 394, 290 + 50 * k, 1, 10, a)
        sign(S, 646, 290 + 50 * k, -1, 10, a)
    S.math(520, 680, r"\varepsilon_0 \approx 8.854\times10^{-12}\ \mathrm{F/m}", 54, GOLD, a)
    # a coil
    for k in range(10):
        x = 1220 + 46 * k
        S.line([(x + 20 * math.cos(t), 410 + 140 * math.sin(t)) for t in np.linspace(-math.pi / 2, 3 * math.pi / 2, 40)], (0.85, 0.55, 0.30), 5, a)
    S.math(1420, 680, r"\mu_0 \approx 1.257\times10^{-6}\ \mathrm{N/A^2}", 54, BLUE, a)
    S.text(CX, 860, "nothing about light · 与光无关", 42, "serif", IVORY, n.on("l_bench|2", 0.6))


def numbers(S, n):
    a = ease(n.x / 0.8)
    S.math(560, 300, r"\frac{1}{\sqrt{\mu_0\varepsilon_0}}", 96, GOLD, a)
    v = n.on("l_number|1", 0.8)
    S.text(560, 560, "≈ 310,000 km/s", 64, "serif", IVORY, v)
    S.text(560, 630, "Maxwell, 1862", 38, "italic", PALE, v)
    f = n.on("l_number|2", 0.8)
    S.photo("fizeau", 1300, 360, 380, f, zoom=1.02)
    S.text(1300, 650, "light itself: ≈ 315,000 km/s", 50, "serif", IVORY, f)
    S.text(1300, 715, "Fizeau, 1849 · 菲佐", 38, "italic", PALE, f)


def light_is(S, n):
    S.field([dipole(CX, 1500, 1.0, 2 * math.pi / 320, n.t * 2 * math.pi * 0.5)], GOLD, n.t, gain=0.5)
    S.settle()
    k = n.on("l_light|1", 0.8)
    S.text(CX, 260, "light is an electromagnetic wave", 64, "serif", IVORY, k)
    S.text(CX, 345, "光就是电磁波", 48, "han", (0.93, 0.80, 0.55), k, spacing=6)
    c = n.on("l_light|2", 0.8)
    S.text(CX, 600, "c = 299,792 km/s", 96, "title", GOLD, c)


def hertz(S, n):
    m = 1 - n.on("l_hertz|1", 0.8)
    if m > 0:
        portrait(S, n, "maxwell", 640, CY, 680, "James Clerk Maxwell", "1831 – 1879", m * (1 - 0.3 * ease(n.x / 4)))
    h = n.on("l_hertz|1", 0.8)
    if h > 0:
        S.photo("hertz", 520, CY, 700, h, zoom=1.0 + 0.04 * clamp(n.since("l_hertz|1") / 10), drift=(0, -0.5))
        S.text(520, 880, "Heinrich Hertz, 1887", 42, "serif", IVORY, h)
        d = n.on("l_hertz|2", 0.8)
        S.photo("hertzspark", 1340, 430, 640, d, tone=0.4)
        S.text(1340, 800, "his spark transmitter · 火花发射器", 34, "sans", PALE, d)


def spark_gap(S, n):
    tx, rx = 520, 1460
    k, w = 2 * math.pi / 330, 2 * math.pi * 0.6
    u = n.x
    S.field([dipole(tx, CY, 1.0, k, w * u)], GOLD, n.t, gain=0.9, mask=disc_mask(tx, CY, u * w / k + 40, 70))
    S.settle()
    for s in (-1, 1):
        S.line([(tx, CY + s * 20), (tx, CY + s * 160)], (0.78, 0.78, 0.82), 6)
        S.disc(tx, CY + s * 160, 26, (0.78, 0.78, 0.82))
        S.disc(tx, CY + s * 18, 9, (0.78, 0.78, 0.82))
    spark = max(0.0, math.sin(w * u)) ** 8
    S.line([(tx, CY - 9), (tx + 6, CY - 2), (tx - 6, CY + 3), (tx, CY + 9)], (0.8, 0.9, 1.0), 3, spark, glow=8)
    S.ring(rx, CY, 120, (0.78, 0.78, 0.82), 5)
    arrive = u * w / k > rx - tx
    flash = max(0.0, math.sin(w * u - k * (rx - tx))) ** 10 if arrive else 0
    S.disc(rx + 120, CY, 6, (0.8, 0.9, 1.0), flash, glow=12)
    items = ["reflect · 反射", "bend · 折射", "polarize · 偏振"]
    for j, s in enumerate(items):
        S.text(CX, 130 + 56 * j, s, 38, "serif", IVORY, n.on("l_proof|1", 0.6, 0.6 * j))
    S.text(rx, CY + 220, "speed = c", 44, "serif", GOLD, n.on("l_proof|2", 0.6))


def radio(S, n):
    top = (560, 360)
    k, w = 2 * math.pi / 360, 2 * math.pi * 0.5
    S.field([dipole(*top, 1.0, k, w * n.t)], GOLD, n.t, gain=0.85, mask=np.clip((_Y < 820).astype("f4") * 1.0, 0, 1))
    S.settle()
    for s in (-1, 1):
        S.line([top, (top[0] + s * 110, 880)], (0.78, 0.78, 0.82), 5)
    for j in range(9):
        y = 400 + 52 * j
        half = 110 * (y - top[1]) / (880 - top[1])
        S.line([(top[0] - half, y), (top[0] + half, y + 52)], (0.78, 0.78, 0.82), 2)
        S.line([(top[0] + half, y), (top[0] - half, y + 52)], (0.78, 0.78, 0.82), 2)
    S.disc(*top, 10, RED, 1, glow=10)
    S.text(1380, 330, "Guglielmo Marconi", 50, "serif", IVORY, n.on("l_radio|1", 0.8))
    S.text(1380, 395, "1895 · 无线电报", 38, "italic", PALE, n.on("l_radio|1", 0.8))


BANDS = [("radio", "无线电"), ("microwave", "微波"), ("infrared", "红外"), ("visible", "可见光"), ("ultraviolet", "紫外"), ("X-ray", "X射线"), ("gamma", "伽马")]


def spectrum(S, n):
    zoom = n.on("l_spectrum|2", 1.4)
    x0, x1, y = 120, 1800, 420
    vis = (900, 1020)
    # a wave whose wavelength shrinks from radio to gamma
    xs = np.linspace(x0, x1, 2400)
    lam = 380 * np.exp(-(xs - x0) / (x1 - x0) * 3.9)
    ph = np.cumsum(2 * np.pi / lam * (xs[1] - xs[0]))
    a = ease(n.x / 0.8) * (1 - zoom)
    S.line(np.stack([xs, y - 70 * np.sin(ph - n.t * 4)], -1), IVORY, 2, a)
    for j, (en, zh) in enumerate(BANDS):
        cx = x0 + (x1 - x0) * (j + 0.5) / 7
        b = ease((n.x - 0.4 - 0.35 * j) / 0.5) * (1 - zoom)
        S.text(cx, y + 160, en, 32, "sans", GOLD if en == "visible" else PALE, b)
        S.text(cx, y + 200, zh, 26, "hansans", (0.93, 0.80, 0.55), b)
    span = n.on("l_spectrum|1", 0.6) * (1 - zoom)
    S.text(CX, 160, "one wave, many wavelengths · 同一种波", 42, "serif", IVORY, span)
    if zoom > 0:
        bx0, bx1 = mix(vis[0], 360, zoom), mix(vis[1], 1560, zoom)
        cols = 300
        for i in range(cols):
            lam_nm = 380 + 370 * i / cols
            S.line([(mix(bx0, bx1, i / cols), 300), (mix(bx0, bx1, i / cols), 560)], wavelength_rgb(lam_nm), (bx1 - bx0) / cols + 1.2, zoom)
        S.text(bx0, 640, "380 nm", 34, "sans", PALE, zoom)
        S.text(bx1, 640, "750 nm", 34, "sans", PALE, zoom)
        S.text(CX, 780, "less than one octave · 不到一个八度", 42, "serif", IVORY, n.on("l_spectrum|3", 0.6))
    else:
        S.poly([(vis[0], y - 110), (vis[1], y - 110), (vis[1], y + 110), (vis[0], y + 110)], (1, 1, 1), 0.06 * a)


def wavelength_rgb(nm):
    """Approximate colour of a wavelength, for the visible band."""
    if nm < 440:
        r, g, b = -(nm - 440) / 60, 0.0, 1.0
    elif nm < 490:
        r, g, b = 0.0, (nm - 440) / 50, 1.0
    elif nm < 510:
        r, g, b = 0.0, 1.0, -(nm - 510) / 20
    elif nm < 580:
        r, g, b = (nm - 510) / 70, 1.0, 0.0
    elif nm < 645:
        r, g, b = 1.0, -(nm - 645) / 65, 0.0
    else:
        r, g, b = 1.0, 0.0, 0.0
    edge = 0.3 + 0.7 * (nm - 380) / 40 if nm < 420 else 0.3 + 0.7 * (750 - nm) / 50 if nm > 700 else 1.0
    return tuple(0.92 * (c * edge) ** 0.8 for c in (r, g, b))


# ------------------------------------------------------------------ 7 four lines


def twenty(S, n):
    S.photo("paper", 560, CY, 840, ease(n.x / 0.8), zoom=1.0 + 0.12 * clamp(n.x / n.d), drift=(0, -0.6), tone=0.5)
    S.text(1080, 330, "A Dynamical Theory of the", 40, "italic", IVORY, ease(n.x / 0.8), "l")
    S.text(1080, 385, "Electromagnetic Field, 1865", 40, "italic", IVORY, ease(n.x / 0.8), "l")
    k = n.on("e_twenty|1", 0.8)
    S.text(1080, 540, "20 equations", 72, "title", GOLD, k, "l")
    S.text(1080, 620, "20 unknowns", 72, "title", GOLD, k, "l")
    S.text(1080, 700, "二十个方程，二十个未知量", 36, "han", (0.93, 0.80, 0.55), k, "l")


def heaviside(S, n):
    k = ease(n.x / 0.8)
    S.photo("heaviside", 400, 430, 520, k)
    S.text(400, 760, "Oliver Heaviside", 44, "serif", IVORY, k)
    S.text(400, 815, "1850 – 1925 · 亥维赛", 32, "italic", PALE, k)
    for i in range(4):
        eq(S, i, 1220, 200 + 170 * i, 66, n.on("e_heaviside|1", 0.6, 0.6 * i))


def readout(S, n):
    k = ease(n.x / 0.8)
    for i in range(4):
        x, y = (560, 1360)[i // 2], 230 + 170 * (i % 2)
        eq(S, i, x, y, 62, k * (0.45 + 0.55 * max(n.on("e_read", 0.6, 0.6) * (i < 2) * (1 - n.on("e_read|1", 0.6)),
                                               n.on("e_read|1", 0.6) * (i >= 2) * (1 - n.on("e_read|2", 0.6)), n.on("e_read|2", 0.6))))
    S.text(560, 540, "where fields come from", 38, "serif", IVORY, n.on("e_read", 0.6, 0.6))
    S.text(560, 590, "场从哪里来", 30, "han", (0.93, 0.80, 0.55), n.on("e_read", 0.6, 0.6))
    S.text(1360, 540, "how change makes the other", 38, "serif", IVORY, n.on("e_read|1", 0.6))
    S.text(1360, 590, "变化如何生出另一种场", 30, "han", (0.93, 0.80, 0.55), n.on("e_read|1", 0.6))
    f = n.on("e_read|2", 0.8)
    S.math(CX, 730, r"\mathbf{F}=q\,(\mathbf{E}+\mathbf{v}\times\mathbf{B})", 68, IVORY, f)
    S.text(CX, 830, "the force on a charge · 电荷受的力", 34, "sans", PALE, f)


def einstein(S, n):
    k = ease(n.x / 0.8)
    for j, (y, ship_v) in enumerate(((330, 0.0), (610, 0.45))):
        a = ease((n.x - 0.5 * j) / 0.8)
        S.line([(140, y + 60), (1780, y + 60)], GREY, 2, a * 0.6)
        u = (n.t * 0.22 + 0.3 * j) % 1.0
        px = 160 + 1600 * u
        xs = np.linspace(px - 260, px, 80)
        S.line(np.stack([xs, y - 26 * np.sin((xs - px) / 22) * np.exp((xs - px) / 90)], -1), GOLD, 3, a, glow=5)
        S.disc(px, y, 9, (1, 0.95, 0.8), a, glow=10)
        sx = 200 + (1500 * ((n.t * 0.22 * ship_v + 0.1) % 1.0)) if ship_v else 300
        S.poly([(sx - 40, y + 50), (sx + 40, y + 50), (sx + 20, y + 20), (sx - 20, y + 20)], PALE, a)
        S.text(sx, y + 110, "at rest · 静止" if not ship_v else "moving · 运动", 30, "sans", PALE, a)
        S.text(1700, y - 40, "c", 60, "italic", GOLD, a * n.on("e_einstein|2", 0.6), "r")
    S.text(CX, 140, "the speed of light is just a constant · 光速只是一个常数", 40, "serif", IVORY, n.on("e_einstein|1", 0.6))
    S.text(CX, 860, "Einstein, 1905 · relativity · 相对论", 44, "serif", IVORY, n.on("e_einstein|3", 0.8))


def wall(S, n):
    k = ease(n.x / 0.8)
    S.photo("faraday", 640, 430, 560, k, zoom=1.03)
    S.photo("maxwell", 1280, 430, 560, k, zoom=1.03)
    q = n.on("e_feynman|1", 0.8)
    S.dim(0.55 * q)
    S.text(CX, 380, "ten thousand years from now", 56, "serif", IVORY, q)
    S.text(CX, 450, "一万年后回头看", 40, "han", (0.93, 0.80, 0.55), q)
    S.text(CX, 580, "the most important event of the 19th century", 44, "italic", GOLD, n.on("e_feynman|2", 0.8))
    S.text(CX, 640, "十九世纪最重要的事件", 36, "han", (0.93, 0.80, 0.55), n.on("e_feynman|2", 0.8))
    S.text(CX, 760, "— Richard Feynman (paraphrased)", 32, "sans", PALE, n.on("e_feynman|1", 0.8, 1.0))


def phone(S, n):
    p = (CX, 520)
    S.field([dipole(p[0], p[1] - 170, 1.0, 2 * math.pi / 160, n.t * 2 * math.pi * 0.9)], GOLD, n.t, gain=0.8,
            mask=disc_mask(p[0], p[1] - 170, (n.x + 0.3) * 260, 70))
    S.settle()
    S.poly([(p[0] - 95, p[1] - 180), (p[0] + 95, p[1] - 180), (p[0] + 95, p[1] + 180), (p[0] - 95, p[1] + 180)], (0.08, 0.08, 0.10), 1)
    S.line([(p[0] - 95, p[1] - 180), (p[0] + 95, p[1] - 180), (p[0] + 95, p[1] + 180), (p[0] - 95, p[1] + 180)], PALE, 3, 1, closed=True)
    for j in range(4):
        S.poly([(p[0] - 40 + 22 * j, p[1] - 120), (p[0] - 26 + 22 * j, p[1] - 120), (p[0] - 26 + 22 * j, p[1] - 140 - 14 * j),
                (p[0] - 40 + 22 * j, p[1] - 140 - 14 * j)], GOLD, ease((n.x - 0.3 * j) / 0.3))


def motor(S, n):
    a = n.t * 2 * math.pi * 0.6
    S.field(magnet(CX, 520, 300, 100, a), BLUE, n.t, knee=0.6, mask=disc_mask(CX, 520, 330, 60))
    S.settle()
    S.ring(CX, 520, 260, (0.42, 0.42, 0.46), 40, 0.8)
    bar(S, CX, 520, 300, 100, a)


def sun(S, n):
    S.field([dipole(CX, -900, 1.0, 2 * math.pi / 200, n.t * 2 * math.pi * 0.5)], GOLD, n.t, gain=0.7)
    S.settle()
    S.disc(CX, -330, 520, (1, 0.82, 0.45), 1, glow=60)
    k = ease(n.x / 1.0)
    for j in range(5):  # warmth arriving
        y = 300 + ((n.t * 90 + 130 * j) % 650)
        S.line([(CX + x, y + 12 * math.sin(x / 40 - n.t * 3)) for x in range(-700, 701, 20)], (1, 0.82, 0.45), 2, k * 0.35 * math.sin(math.pi * (y - 300) / 650))


def finale(S, n):
    S.field([dipole(CX, 1200, 1.0, 2 * math.pi / 300, n.t * 2 * math.pi * 0.5)], GOLD, n.t, gain=0.4)
    S.field([current(CX, 1200, 0.9)], BLUE, n.t, gain=0.3)
    S.settle()
    for i in range(4):
        eq(S, i, CX + (-420 if i % 2 == 0 else 420), 300 + 220 * (i // 2), 74, ease((n.x - 0.3 * i) / 0.8) * n.out)


def credit(S, n):
    S.field([dipole(CX, 1300, 1.0, 2 * math.pi / 300, n.t * 2 * math.pi * 0.5)], GOLD, n.t, gain=0.3)
    S.settle()
    k = ease(n.x / 1.0)
    S.text(CX, 380, "Maxwell's Equations", 96, "title", IVORY, k)
    S.text(CX, 470, "麦克斯韦方程组", 52, "han", (0.93, 0.80, 0.55), k, spacing=8)
