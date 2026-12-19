"""Shots of energy, heat, and electricity and magnetism."""

import math
from functools import lru_cache

import numpy as np

import cues
from engine import AMBER, CHROME, COPPER, CYAN, DIMAMBER, GOLDMETAL, IVORY, RED, STEEL, Camera, H, Scene, W, clamp, ease, mix, orbit_cam, smooth
from kit import (CX, CY, DEG, Now, around, arrowheads, big, field_lines, framed, gas, grow, label, note, photo, plate, portrait)
from timeline import when

BLUEGAS = (0.40, 0.70, 1.0)
HOTGAS = (1.0, 0.55, 0.25)

# ------------------------------------------------------------------ energy


def pendulum_rig(theta):
    """A brass bob on a fine wire from a dark stand."""
    sc = Scene()
    top = np.array([0.0, 1.32, 0.0])
    L = cues.PEND_LEN
    bob = top + L * np.array([math.sin(theta), -math.cos(theta), 0.0])
    sc.sphere(tuple(bob), 0.085, GOLDMETAL, 2)
    sc.capsule(tuple(top), tuple(bob), 0.0022, (0.85, 0.85, 0.85), 2)
    sc.capsule((-0.7, 1.32, 0.0), (0.7, 1.32, 0.0), 0.016, CHROME, 2)
    for x in (-0.7, 0.7):
        sc.capsule((x, 0.02, 0.0), (x, 1.32, 0.0), 0.016, CHROME, 2)
        sc.box((x, 0.012, 0.0), (0.08, 0.012, 0.2), (0.30, 0.18, 0.10), 5)
    sc.sphere(tuple(top), 0.022, STEEL, 2)
    return sc, top, bob


def pendulum(S, n, bars=False, damp=0.0, since=None):
    theta = cues.pendulum(n.t, damp, since)
    sc, top, bob = pendulum_rig(theta)
    yaw = -18 + 10 * smooth(clamp((n.t - cues.PEND_GO) / 40))
    cam = orbit_cam((0.0 if not bars else 0.38, 0.70, 0.0), 2.75, yaw, 7, 38)
    S.studio(cam, sc, key_dir=(-0.4, 1.0, 0.7), spot=(0, 0, 0, 2.2), floor_col=(0.05, 0.052, 0.06), grid=0.25, fog=0.04, exposure=1.25)
    if bars:
        a = n.ramp("e_energy", 0.8, -0.2) * n.out
        amax = 0.62
        pe = (1 - math.cos(theta)) / (1 - math.cos(amax))
        ke = 1 - pe
        x0, y0, hh = 1430, 760, 430
        for i, (v, col, en, zh) in enumerate(((ke, AMBER, "motion", "动能"), (pe, CYAN, "height", "势能"), (1.0, IVORY, "total", "总能量"))):
            x = x0 + i * 150
            q = a * (n.ramp(f"e_energy|{min(i + 1, 2)}", 0.6, -0.2) if i == 2 else a)
            S.rect(x - 32, y0 - hh, x + 32, y0, (0, 0, 0), 0.45 * q)
            S.rect(x - 32, y0 - hh * v, x + 32, y0, col, 0.85 * q)
            S.lines([[(x - 32, y0 - hh), (x + 32, y0 - hh), (x + 32, y0), (x - 32, y0)]], col, 1.0, 0.6 * q, closed=True)
            label(S, x, y0 + 40, en, zh, q, size=16, color=col)
        # the arc of the swing
        arc = np.array([top + cues.PEND_LEN * np.array([math.sin(t), -math.cos(t), 0]) for t in np.linspace(-amax, amax, 60)])
        S.line(cam.project(arc), DIMAMBER, 1.0, a * 0.5, dash=(4, 6))
    return cam


def energy_forms(S, n):
    """Chemical, electrical, nuclear, light: four panels, joined in one ring."""
    S.rect(0, 0, W, H, (0.008, 0.010, 0.018))
    names = [("chemical", "化学能", "launch_film"), ("electrical", "电能", "lightning"), ("nuclear", "核能", "sun"), ("light", "光能", "earth17")]
    pw, ph, gap = 380, 560, 40
    x0 = CX - (4 * pw + 3 * gap) / 2
    y0 = 200
    for i, (en, zh, name) in enumerate(names):
        a = n.ramp("e_forms", 0.7, 0.55 * i + 0.4) * n.out
        if a <= 0:
            continue
        box = (x0 + i * (pw + gap), y0 + (1 - a) * 40, x0 + i * (pw + gap) + pw, y0 + ph + (1 - a) * 40)
        if name == "launch_film":
            tex = S.film("launch_film", 40.0 + n.u * 0.5)
            u = (box[2] - box[0]) / (box[3] - box[1]) * tex.height / tex.width
            S.image(tex, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, box[2] - box[0], box[3] - box[1], a, uv=(0.42 - u / 2, 0, 0.42 + u / 2, 1))
        else:
            focus = {"lightning": (0.5, 0.4), "sun": (0.5, 0.5), "earth17": (0.5, 0.5)}[name]
            S.cover(name, focus, 1.0 + 0.06 * n.p, a, box=box)
        S.lines([[(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]], AMBER, 1.0, 0.5 * a, closed=True)
        label(S, (box[0] + box[2]) / 2, box[3] + 48, en, zh, a, size=20)
    b = n.ramp("e_forms|1", 0.8, 0.2) * n.out
    for i in range(3):
        xa = x0 + i * (pw + gap) + pw - 30
        u = (n.u * 0.6 + i * 0.3) % 1.0
        S.arrow((xa, y0 + ph / 2), (xa + gap + 60, y0 + ph / 2), IVORY, 2.2, b * (0.6 + 0.4 * math.sin(u * 6.28)))
    c = n.ramp("e_forms|2", 0.8, 0.2) * n.out
    if c > 0:
        S.text(CX, 110, "never created, never destroyed", 40, "italic", IVORY, c, shadow=0.6)
        S.text(CX, 158, "既不会凭空产生，也不会凭空消失", 24, "hansans", AMBER, c, spacing=0.1, shadow=0.6)


def cradle(S, n):
    """Newton's cradle: one ball's swing passes cleanly through the others."""
    left, right = cues.cradle(n.t)
    sc = Scene()
    ytop, l, zs = 0.66, 0.40, 0.17
    for i in range(5):
        x = (i - 2) * 0.122
        th = left if i == 0 else (right if i == 4 else 0.0)
        bx, by = x + l * math.sin(th), ytop - l * math.cos(th)
        sc.sphere((bx, by, 0.0), 0.06, CHROME, 2)
        for z in (zs, -zs):
            sc.capsule((bx, by, 0.0), (x, ytop, z), 0.0022, (0.85, 0.85, 0.85), 2)
    for z in (zs, -zs):
        sc.capsule((-0.46, ytop, z), (0.46, ytop, z), 0.011, CHROME, 2)
        sc.capsule((-0.46, 0.03, z), (-0.46, ytop, z), 0.011, CHROME, 2)
        sc.capsule((0.46, 0.03, z), (0.46, ytop, z), 0.011, CHROME, 2)
    sc.box((0, 0.016, 0), (0.54, 0.016, 0.26), (0.06, 0.035, 0.02), 5)
    yaw = 22 - 14 * smooth(n.p)
    cam = orbit_cam((0, 0.30, 0), 2.45 - 0.2 * smooth(n.p), yaw, 11, 32)
    S.studio(cam, sc, key_dir=(-0.45, 1.0, 0.6), spot=(0, 0, 0, 1.8), floor_col=(0.045, 0.048, 0.055), fog=0.05, exposure=1.2)
    a = n.ramp("e_cradle", 1.0, 0.8) * n.out
    plate(S, 120, 80, 600, 200, a)
    S.formula(250, 140, r"p = m\,v", 54, AMBER, a)
    S.text(470, 126, "momentum", 22, "sans", IVORY, a, spacing=0.14)
    S.text(470, 158, "动量", 22, "hansans", AMBER, a, spacing=0.2)


def noether(S, n):
    """Emmy Noether: every conservation law comes from a symmetry."""
    S.rect(0, 0, W, H, (0.010, 0.012, 0.020))
    portrait(S, "noether", 440, 470, 640, ease(n.u / 0.9) * n.out, "Emmy Noether", "埃米·诺特", "1882–1935", drift=n.p)
    a = n.ramp("e_noether|1", 0.8, -0.2) * n.out
    S.text(1240, 230, "symmetry", 52, "serif", IVORY, a, "r", shadow=0.5)
    S.arrow((1270, 222), (1400, 222), AMBER, 2.0, a)
    S.text(1430, 230, "conservation", 52, "serif", AMBER, a, "l", shadow=0.5)
    S.text(1335, 290, "对称性  →  守恒定律", 26, "hansans", AMBER, a * 0.9, spacing=0.12)
    rows = [("e_noether|2", "the same today as tomorrow", "今天和明天一样", "energy", "能量守恒"),
            ("e_noether|3", "the same here as there", "这里和那里一样", "momentum", "动量守恒")]
    for i, (spot, en, zh, what, wzh) in enumerate(rows):
        b = n.ramp(spot, 0.8, -0.2) * n.out
        y = 500 + i * 230
        plate(S, 880, y - 80, 1800, y + 80, b)
        cx = 980
        if i == 0:
            S.circle(cx, y, 44, IVORY, 1.6, b)
            hand = n.u * 1.2
            S.line([(cx, y), (cx + 30 * math.sin(hand), y - 30 * math.cos(hand))], AMBER, 2.0, b)
            S.line([(cx, y), (cx + 18 * math.sin(hand / 12), y - 18 * math.cos(hand / 12))], IVORY, 2.4, b)
        else:
            for k in (-1, 1):
                S.arrow((cx - 40 * k, y), (cx + 34 * k * 0.0 - 70 * k, y), IVORY, 1.8, b * 0.0)
            S.disc(cx - 40 + 20 * math.sin(n.u * 1.3), y, 12, IVORY, b)
            S.disc(cx + 40 + 20 * math.sin(n.u * 1.3), y, 12, AMBER, b)
            S.line([(cx - 70, y + 30), (cx + 70, y + 30)], DIMAMBER, 1.0, b)
        S.text(1060, y - 22, en, 34, "italic", IVORY, b, "l", shadow=0.5)
        S.text(1060, y + 22, zh, 22, "hansans", AMBER, b * 0.85, "l", spacing=0.1)
        S.text(1770, y - 22, what, 30, "serif", AMBER, b, "r")
        S.text(1770, y + 20, wzh, 22, "hansans", IVORY, b * 0.85, "r", spacing=0.1)


# ------------------------------------------------------------------ heat


@lru_cache(None)
def lattice():
    xs, ys = np.meshgrid(np.arange(-9, 10), np.arange(-5, 6))
    return np.stack([xs.ravel(), ys.ravel()], 1).astype("f8")


def jiggle(S, n, heat, cx=CX, cy=CY, gap=86.0, alpha=1.0):
    """Atoms in a solid, shaking about their places; heat sets how hard."""
    base = lattice()
    k = np.arange(len(base))
    t = n.t
    dx = np.sin(t * (9 + (k * 7) % 5) + k * 1.7) + 0.6 * np.sin(t * (13 + (k * 3) % 7) + k * 0.9)
    dy = np.cos(t * (8 + (k * 5) % 6) + k * 2.3) + 0.6 * np.cos(t * (15 + (k * 11) % 4) + k * 1.1)
    xy = np.stack([cx + base[:, 0] * gap + dx * heat * 9, cy + base[:, 1] * gap + dy * heat * 9], 1)
    col = np.array([mix(0.45, 1.0, heat), mix(0.7, 0.62, heat), mix(1.0, 0.35, heat)])
    for i in range(len(base)):
        pass
    links = []
    grid = {tuple(b): i for i, b in enumerate(base.astype(int))}
    for i, b in enumerate(base.astype(int)):
        for d in ((1, 0), (0, 1)):
            j = grid.get((b[0] + d[0], b[1] + d[1]))
            if j is not None:
                links.append([xy[i], xy[j]])
    S.lines(links, col, 1.0, 0.18 * alpha)
    S.points(xy, col, 30.0, 1.6, alpha)
    S.points(xy, np.array([1.0, 1.0, 1.0]), 9.0, 1.2, alpha)


def heat_where(S, n):
    """The pendulum runs down; inside the brass, atoms shake."""
    z = n.ramp("h_where|1", 1.6, -0.4)
    if z < 1:
        cam = pendulum(S, n, damp=0.45, since=n.a)
        if z > 0:
            S.rect(0, 0, W, H, (0.01, 0.012, 0.02), z)
    if z > 0:
        heat = 0.25 + 0.55 * n.ramp("h_where|2", 1.5, 0.0)
        jiggle(S, n, heat, alpha=z * n.out)
        a = n.ramp("h_where|2", 1.0, 0.5) * n.out
        label(S, CX, 110, "atoms in the metal, shaking", "金属中的原子在不停抖动", a, size=20)


@lru_cache(None)
def brown_walk(length=20.0, seed=1827):
    rng = np.random.default_rng(seed)
    dt = 1 / 30
    k = int(length / dt)
    v = np.zeros(2)
    p = np.zeros(2)
    out = []
    for _ in range(k):
        v = v * 0.9 + rng.normal(0, 1, 2) * 26.0
        p = p + v * dt - p * 0.004
        out.append(p.copy())
    return np.array(out)


def brownian(S, n):
    """A grain in water, kicked from every side by molecules too small to see."""
    S.rect(0, 0, W, H, (0.006, 0.010, 0.018))
    box = (900.0, 140.0, 1820.0, 900.0)
    S.glow((box[0] + box[2]) / 2, (box[1] + box[3]) / 2, 600, (0.03, 0.06, 0.10), 1.0)
    frames = gas(420, 4, box, 520.0, 22.0)
    k = min(len(frames) - 1, int(n.u * 60))
    mol = frames[k]
    zoom = n.ramp("h_brown|2", 1.2, -0.3)
    walk = brown_walk()
    i = min(len(walk) - 1, int(n.u * 30))
    centre = np.array([(box[0] + box[2]) / 2, (box[1] + box[3]) / 2])
    g = centre + walk[i]
    a = ease(n.u / 1.0) * n.out
    S.points(mol, BLUEGAS, 9.0 + 5 * zoom, 0.6 * zoom + 0.4, a)
    trail = centre + walk[max(0, i - 400) : i + 1]
    S.line(trail, AMBER, 1.2, a * 0.5)
    S.glow(*g, 46, HOTGAS, a * 0.5)
    S.disc(*g, 20, (0.95, 0.72, 0.40), a)
    S.lines([[(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]], DIMAMBER, 1.0, a * 0.5, closed=True)
    if zoom > 0:
        near = mol[np.hypot(*(mol - g).T) < 40]
        for m in near:
            S.line([m, g + (m - g) * 20 / max(1, np.hypot(*(m - g)))], IVORY, 1.0, zoom * a * 0.6)
    b = n.fade("h_brown|1", 0.8, -0.2) * a
    portrait(S, "brown", 430, 450, 520, b, "Robert Brown", "罗伯特·布朗", "1827", drift=n.p)
    c = n.ramp("h_brown|1", 0.8, -0.2) * n.fade("h_brown|3", 0.8, -0.2) * a
    portrait(S, "einstein", 430, 450, 520, c, "Albert Einstein", "阿尔伯特·爱因斯坦", "1905", drift=n.p)
    d = n.ramp("h_brown|3", 0.8, -0.1) * a
    S.text(430, 470, "Atoms are real.", 60, "serif", IVORY, d, shadow=0.6)
    S.text(430, 545, "原子是真实存在的。", 32, "han", AMBER, d, spacing=0.15, shadow=0.6)


def heat_curve(n, start, rise=2.5, hot=1.9):
    """Speed scale of the gas, and the time it has run at that scale (its own clock)."""
    t0 = when(start)
    u = n.t - t0
    s = 1.0 + (hot - 1.0) * ease(u / rise)
    tau = n.u if u < 0 else (t0 - n.a) + sum_speed(u, rise, hot)
    return s, tau


def sum_speed(u, rise, hot):
    xs = np.linspace(0, max(u, 1e-6), 64)
    return float(np.trapezoid(1.0 + (hot - 1.0) * np.array([ease(x / rise) for x in xs]), xs))


def gas_box(S, n):
    """A gas in a box: heat it and the atoms strike the walls harder and more often."""
    S.rect(0, 0, W, H, (0.008, 0.010, 0.018))
    box = (560.0, 160.0, 1360.0, 760.0)
    s, tau = heat_curve(n, "h_gas|1")
    frames = gas(260, 8, box, 260.0, 40.0)
    k = min(len(frames) - 1, int(tau * 60))
    p = frames[k]
    heat = (s - 1.0) / 0.9
    col = np.array([mix(0.42, 1.0, heat), mix(0.70, 0.55, heat), mix(1.0, 0.28, heat)])
    a = ease(n.u / 1.0) * n.out
    S.fill([(box[0], box[3] + 20), (box[2], box[3] + 20), (box[2], box[3] + 60), (box[0], box[3] + 60)], (0.10, 0.10, 0.12), a)
    if heat > 0:
        for j in range(9):
            x = box[0] + 60 + j * (box[2] - box[0] - 120) / 8
            S.glow(x, box[3] + 90, 70, (1.0, 0.45, 0.15), heat * a * (0.6 + 0.2 * math.sin(n.t * 9 + j)))
    S.points(p, col, 22.0, 1.3, a)
    S.points(p, np.array([1.0, 1.0, 1.0]), 7.0, 0.9, a)
    edge = 8.0
    for axis, lo, hi in ((0, box[0], box[2]), (1, box[1], box[3])):
        hit = p[(p[:, axis] - lo < edge) | (hi - p[:, axis] < edge)]
        S.points(hit, col, 46.0, 0.9 * (0.6 + heat), a)
    S.lines([[(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]], IVORY, 2.0, a * 0.8, closed=True)
    # a pressure gauge
    gx, gy, gr = 1600, 420, 120
    S.circle(gx, gy, gr, IVORY, 1.6, a)
    for j in range(11):
        th = math.radians(220 - j * 26)
        S.line([(gx + gr * 0.82 * math.cos(th), gy - gr * 0.82 * math.sin(th)), (gx + gr * 0.95 * math.cos(th), gy - gr * 0.95 * math.sin(th))], IVORY, 1.2, a * 0.7)
    th = math.radians(220 - 260 * (0.25 + 0.55 * heat) - 2 * math.sin(n.t * 7) * (0.5 + heat))
    S.line([(gx, gy), (gx + gr * 0.78 * math.cos(th), gy - gr * 0.78 * math.sin(th))], AMBER, 2.6, a)
    S.disc(gx, gy, 8, AMBER, a)
    label(S, gx, gy + gr + 50, "pressure", "压强", a, size=18)
    # a thermometer
    tx, ty0, ty1 = 360, 220, 700
    S.lines([[(tx - 14, ty0), (tx + 14, ty0), (tx + 14, ty1), (tx - 14, ty1)]], IVORY, 1.4, a, closed=True)
    level = ty1 - (ty1 - ty0) * (0.3 + 0.6 * heat)
    S.rect(tx - 8, level, tx + 8, ty1, (1.0, mix(0.65, 0.35, heat), mix(0.9, 0.2, heat)), a)
    S.disc(tx, ty1 + 26, 28, (1.0, mix(0.65, 0.35, heat), mix(0.9, 0.2, heat)), a)
    label(S, tx, ty1 + 100, "temperature", "温度", a, size=18)


def mixing(S, n, arrow=False):
    """Hot and cold even out; two gases mix and never unmix."""
    S.rect(0, 0, W, H, (0.008, 0.010, 0.018))
    a = ease(n.u / 1.0) * n.out
    box = (420.0, 230.0, 1500.0, 760.0)
    mid = (box[0] + box[2]) / 2
    # two blocks first: heat flows from hot to cold
    flow = n.fade("h_entropy|1", 0.8, -0.3) * a if not arrow else 0.0
    if flow > 0:
        e = ease(n.since("h_entropy", 0.8) / 6.0)
        hot = (1.0, mix(0.35, 0.55, e), mix(0.18, 0.42, e))
        cold = (mix(0.25, 0.62, e), mix(0.55, 0.55, e), mix(1.0, 0.48, e))
        S.rect(mid - 380, 380, mid, 700, hot, flow * 0.85)
        S.rect(mid, 380, mid + 380, 700, cold, flow * 0.85)
        for j in range(3):
            u = (n.u * 0.7 + j / 3) % 1
            S.arrow((mid - 120 + 240 * u - 60, 540 + (j - 1) * 70), (mid - 120 + 240 * u + 20, 540 + (j - 1) * 70), IVORY, 2.4, flow * math.sin(u * math.pi) * (1 - e))
        label(S, mid - 190, 760, "hot", "热", flow, size=20)
        label(S, mid + 190, 760, "cold", "冷", flow, size=20)
    g = n.ramp("h_entropy|1", 0.8, -0.3) * a if not arrow else a
    if g > 0:
        open_at = when("h_entropy|1", 0.7)
        u = n.t - open_at
        left = gas(150, 21, (box[0], box[1], mid - 6, box[3]), 240.0, 1.0)
        right = gas(150, 22, (mid + 6, box[1], box[2], box[3]), 240.0, 1.0)
        free_l = gas_from(150, 21, (box[0], box[1], mid - 6, box[3]), box, 240.0)
        free_r = gas_from(150, 22, (mid + 6, box[1], box[2], box[3]), box, 240.0)
        if u < 0:
            pl, pr = left[0], right[0]
            wall = 1.0
        else:
            k = min(len(free_l) - 1, int(u * 60))
            pl, pr = free_l[k], free_r[k]
            wall = 1 - ease(u / 0.5)
        S.points(pl, BLUEGAS, 22.0, 1.3, g)
        S.points(pr, HOTGAS, 22.0, 1.3, g)
        S.lines([[(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3])]], IVORY, 2.0, g * 0.8, closed=True)
        S.line([(mid, box[1] - 30 * (1 - wall)), (mid, box[3] - 30 * (1 - wall))], IVORY, 3.0, g * wall)
        # entropy meter
        mx, my0, my1 = 1660, 250, 720
        mixed = 1 - abs((pl[:, 0] < mid).mean() - (pr[:, 0] < mid).mean())
        level = (0.25 + 0.7 * mixed) if u > 0 else 0.25
        S.lines([[(mx - 22, my0), (mx + 22, my0), (mx + 22, my1), (mx - 22, my1)]], IVORY, 1.2, g, closed=True)
        S.rect(mx - 16, my1 - (my1 - my0) * level, mx + 16, my1, AMBER, g * 0.85)
        label(S, mx, my1 + 50, "entropy", "熵", g, size=18)
        b = n.ramp("h_entropy|2", 0.8, -0.2) * a if not arrow else a
        S.formula(CX - 140, 150, r"S = k \log W", 52, AMBER, b)
        S.text(CX + 200, 140, "the second law", 24, "sans", IVORY, b, spacing=0.14)
        S.text(CX + 200, 172, "热力学第二定律", 22, "hansans", AMBER, b, spacing=0.2)
    if arrow:
        c = n.ramp("h_arrow", 1.0, 0.0) * n.out
        S.arrow((300, 830), (300 + 1320 * c, 830), IVORY, 2.4, c, head=22)
        label(S, 300, 866, "past", "过去", c, size=17)
        label(S, 1620, 866, "future", "未来", c, size=17)


@lru_cache(None)
def gas_from(nn, seed, start_box, box, speed, t_len=30.0, dt=1 / 60):
    """Particles that begin in one part of a box and are free to fill all of it."""
    rng = np.random.default_rng(seed)
    p = np.stack([rng.uniform(start_box[0], start_box[2], nn), rng.uniform(start_box[1], start_box[3], nn)], 1)
    first = gas(nn, seed, start_box, speed, 1.0)[0]
    p = first.copy()
    rng = np.random.default_rng(seed + 100)
    ang = rng.uniform(0, 2 * math.pi, nn)
    s = speed * np.sqrt(rng.chisquare(2, nn) / 2)
    v = np.stack([np.cos(ang), np.sin(ang)], 1) * s[:, None]
    x0, y0, x1, y1 = box
    out = []
    for _ in range(int(t_len / dt)):
        out.append(p.copy())
        p = p + v * dt
        for k, (lo, hi) in enumerate(((x0, x1), (y0, y1))):
            low, high = p[:, k] < lo, p[:, k] > hi
            p[low, k] = 2 * lo - p[low, k]
            p[high, k] = 2 * hi - p[high, k]
            v[low | high, k] *= -1
    return np.array(out)


def arrow_of_time(S, n):
    mixing(S, n, arrow=True)


# ------------------------------------------------------------------ electricity and magnetism


def draw_charge(S, x, y, q, alpha=1.0, r=26):
    col = RED if q > 0 else CYAN
    S.glow(x, y, r * 3.2, col, 0.6 * alpha)
    S.disc(x, y, r, col, alpha)
    S.line([(x - r * 0.45, y), (x + r * 0.45, y)], (0.05, 0.05, 0.08), 3.0, alpha)
    if q > 0:
        S.line([(x, y - r * 0.45), (x, y + r * 0.45)], (0.05, 0.05, 0.08), 3.0, alpha)


def draw_field(S, charges, alpha, flow, k=24, color=IVORY, both=False):
    seeds = []
    for x, y, q in charges:
        if q > 0 or both:
            seeds += around(x, y, 30, k, 0.13, 1 if q > 0 else -1)
    lines = field_lines(charges, seeds, step=5.0, steps=520)
    S.lines(lines, color, 1.2, alpha * 0.55)
    for L in lines:
        if len(L) > 8:
            arrowheads(S, L, 120.0, AMBER, alpha * 0.7, 6.0, offset=flow)


def charges(S, n):
    """Like charges repel, opposite charges attract."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    S.glow(CX, CY, 800, (0.03, 0.04, 0.07), 1.0)
    a = ease(n.u / 0.8) * n.out
    u = max(0.0, n.since("f_charge|1", 0.2))
    two = ease(n.since("f_charge|1", -0.2) / 0.7)            # one charge gives way to two like charges
    flip = ease(n.since("f_charge|1", 3.1) / 0.7)            # then to an opposite pair
    v = max(0.0, n.since("f_charge|1", 3.4))
    configs = [([(CX, CY, 1.0)], 1 - two),
               ([(CX - (170 + 120 * ease(u / 2.4)), CY, 1.0), (CX + (170 + 120 * ease(u / 2.4)), CY, 1.0)], two * (1 - flip)),
               ([(CX - (300 - 150 * ease(v / 2.6)), CY, 1.0), (CX + (300 - 150 * ease(v / 2.6)), CY, -1.0)], flip)]
    for cs, w in configs:
        if w > 0.01:
            draw_field(S, cs, a * w, n.u * 60)
            for x, y, q in cs:
                draw_charge(S, x, y, q, a * w)
    S.text(CX, 170, "like charges repel", 34, "italic", IVORY, a * two * (1 - flip), shadow=0.5)
    S.text(CX, 214, "同种电荷相互排斥", 22, "hansans", AMBER, a * two * (1 - flip), spacing=0.1)
    S.text(CX, 170, "opposite charges attract", 34, "italic", IVORY, a * flip, shadow=0.5)
    S.text(CX, 214, "异种电荷相互吸引", 22, "hansans", AMBER, a * flip, spacing=0.1)


def magnet_field(S, n, cx=CX, cy=560, half=230, alpha=1.0):
    """A bar magnet and its field lines (two poles, as a sketch of a dipole)."""
    N, Sp = (cx + half * 0.82, cy, 1.0), (cx - half * 0.82, cy, -1.0)
    seeds = around(N[0], N[1], 26, 28, 0.06, 1)
    lines = field_lines([N, Sp], seeds, step=5.0, steps=800, stop=20)
    f = ease(n.since("f_field|1", -0.2) / 2.5)
    S.lines([grow(L, f) for L in lines], IVORY, 1.1, alpha * 0.5)
    for L in lines:
        if len(L) > 8:
            arrowheads(S, grow(L, f), 140.0, AMBER, alpha * 0.6 * f, 6.0, offset=n.u * 50)
    S.rect(cx - half, cy - 42, cx, cy + 42, (0.22, 0.40, 0.85), alpha)
    S.rect(cx, cy - 42, cx + half, cy + 42, (0.85, 0.22, 0.20), alpha)
    S.text(cx - half / 2, cy, "S", 44, "sansbold", IVORY, alpha)
    S.text(cx + half / 2, cy, "N", 44, "sansbold", IVORY, alpha)


@lru_cache(None)
def inverted(name):
    """A black-on-white picture as white lines on transparency."""
    from PIL import Image

    from assets import path_of
    with Image.open(path_of(name)) as im:
        g = np.asarray(im.convert("L"), "f4") / 255
    a = np.clip((1 - g) * 1.25, 0, 1)
    out = np.zeros(g.shape + (4,), "u1")
    out[..., :3] = 255
    out[..., 3] = (a * 255).astype("u1")
    return out


def faraday(S, n):
    """Faraday's lines of force, and the iron filings that show them."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    p = n.fade("f_field|1", 0.9, -0.3)
    portrait(S, "faraday", CX, 460, 640, p * ease(n.u / 0.8), "Michael Faraday", "迈克尔·法拉第", "1791–1867", drift=n.p)
    m = n.ramp("f_field|1", 0.9, -0.3) * n.fade("f_field|3", 0.9, -0.2)
    if m > 0:
        magnet_field(S, n, alpha=m * n.out)
        b = n.ramp("f_field|2", 0.8) * m
        S.text(CX, 150, "a field", 52, "serif", IVORY, b, shadow=0.5)
        S.text(CX, 205, "场", 30, "han", AMBER, b, spacing=0.2)
    f = n.ramp("f_field|3", 1.0, -0.2) * n.out
    if f > 0:
        S.image(S.picture("filings_inv", inverted("filings")), CX, 440, 1080 * (1 + 0.04 * n.p), alpha=f, tint=(1.0, 0.86, 0.62))
        label(S, CX, 840, "iron filings around a magnet · 1913", "磁铁周围的铁屑 · 1913年", f, size=16)


def induction(S, n):
    """A magnet moving through a coil drives a current; a meter swings."""
    g = n.ramp("f_induction|2", 1.0, -0.3)
    if g < 1:
        u = n.u
        x = 0.42 * math.sin(u * 1.6)
        v = 0.42 * 1.6 * math.cos(u * 1.6)
        sc = Scene()
        for k in range(14):
            sc.torus((-0.26 + k * 0.04, 0.22, 0.0), 0.12, 0.012, COPPER, 2, axis=0)
        sc.capsule((-0.26, 0.10, 0.0), (-0.26, 0.0, 0.25), 0.008, COPPER, 2)
        sc.capsule((0.26, 0.10, 0.0), (0.26, 0.0, 0.25), 0.008, COPPER, 2)
        sc.box((x - 0.55 - 0.15, 0.22, 0.0), (0.15, 0.045, 0.045), (0.20, 0.36, 0.85), 1, round_=0.01)
        sc.box((x - 0.55 + 0.15, 0.22, 0.0), (0.15, 0.045, 0.045), (0.85, 0.20, 0.18), 1, round_=0.01)
        sc.box((0, 0.01, 0), (0.42, 0.01, 0.2), (0.07, 0.04, 0.025), 5)
        cam = orbit_cam((-0.1, 0.2, 0.0), 1.9, 28 - 8 * smooth(n.p), 14, 34)
        S.studio(cam, sc, key_dir=(-0.3, 1.0, 0.7), spot=(0, 0, 0, 1.4), floor_col=(0.03, 0.033, 0.04), fog=0.06)
        a = ease(n.u / 0.8) * (1 - g)
        mx, my, mr = 1580, 300, 130
        plate(S, mx - 180, my - 170, mx + 180, my + 120, a)
        for j in range(9):
            th = math.radians(150 - j * 15)
            S.line([(mx + mr * 0.85 * math.cos(th), my + 40 - mr * 0.85 * math.sin(th)), (mx + mr * math.cos(th), my + 40 - mr * math.sin(th))], IVORY, 1.2, a * 0.7)
        inside = clamp(1 - abs(x - 0.55 + 0.15 - 0.0) / 0.5)
        th = math.radians(90 - 55 * clamp(v / 0.67, -1, 1) * mix(0.3, 1.0, inside))
        S.line([(mx, my + 40), (mx + mr * 0.9 * math.cos(th), my + 40 - mr * 0.9 * math.sin(th))], AMBER, 2.4, a)
        S.disc(mx, my + 40, 7, AMBER, a)
        label(S, mx, my + 92, "current", "电流", a, size=16)
        b = n.ramp("f_induction|1", 0.8, -0.1) * (1 - g)
        S.text(CX - 320, 140, "electricity", 40, "serif", AMBER, b, "r", shadow=0.5)
        S.text(CX - 160, 140, "and", 32, "italic", IVORY, b, shadow=0.5)
        S.text(CX, 140, "magnetism", 40, "serif", CYAN, b, "l", shadow=0.5)
    if g > 0:
        S.cover("generators", (0.5, 0.55), 1.02 + 0.08 * smooth(n.p), g)
        S.gradient(0, 300, (0, 0, 0), 0.6, 0.0)
        label(S, CX, 80, "generators at the Hoover Dam", "胡佛水坝的发电机", g * n.out, size=17)


MAXWELL = [r"\nabla \cdot \mathbf{E} = \frac{\rho}{\varepsilon_0}", r"\nabla \cdot \mathbf{B} = 0",
           r"\nabla \times \mathbf{E} = -\frac{\partial \mathbf{B}}{\partial t}", r"\nabla \times \mathbf{B} = \mu_0 \mathbf{J} + \mu_0 \varepsilon_0 \frac{\partial \mathbf{E}}{\partial t}"]


def maxwell(S, n):
    """Maxwell and his four equations."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    a = ease(n.u / 0.8) * n.out
    portrait(S, "maxwell", 450, 470, 620, a, "James Clerk Maxwell", "詹姆斯·克拉克·麦克斯韦", "1831–1879", drift=n.p)
    for i, tex in enumerate(MAXWELL):
        b = n.ramp("f_maxwell", 0.7, 0.4 + 0.35 * i) * n.out
        S.formula(900, 250 + i * 170, tex, 54, IVORY if i % 2 == 0 else AMBER, b, "l")


def em_wave(S, n):
    """An electromagnetic wave: electric and magnetic fields renewing each other, racing ahead at the speed of light."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    yaw = -38 + 14 * smooth(n.p)
    cam = orbit_cam((0.0, 0.0, 0.0), 6.2, yaw, 16, 34)
    z = np.linspace(-4.0, 4.0, 400)
    k = 2 * math.pi / 1.6
    ph = n.u * 4.0
    grow_ = ease(n.u / 2.0)
    zmax = -4.0 + 8.0 * grow_
    env = np.clip((zmax - z) / 0.4, 0, 1) * np.clip((z + 4.0) / 0.6, 0, 1)
    e = 0.9 * np.sin(k * z - ph) * env
    a = ease(n.u / 0.6) * n.out
    axis = cam.project(np.stack([np.zeros_like(z), np.zeros_like(z), z], 1)[:, [0, 1, 2]] @ np.array([[0, 0, 1], [0, 1, 0], [1, 0, 0]]))
    def pts(xs, ys):
        world = np.stack([z, ys, xs], 1)
        return cam.project(world)
    S.line(pts(np.zeros_like(z), np.zeros_like(z)), DIMAMBER, 1.0, a * 0.6)
    S.line(pts(np.zeros_like(z), e), AMBER, 2.2, a)
    S.line(pts(e, np.zeros_like(z)), CYAN, 2.2, a)
    stems_e, stems_b = [], []
    for i in range(0, len(z), 10):
        if env[i] <= 0.01:
            continue
        stems_e.append(cam.project([(z[i], 0, 0), (z[i], e[i], 0)]))
        stems_b.append(cam.project([(z[i], 0, 0), (z[i], 0, e[i])]))
    S.lines(stems_e, AMBER, 1.0, a * 0.45)
    S.lines(stems_b, CYAN, 1.0, a * 0.45)
    head = cam.project([(4.4, 0, 0)])[0]
    tail = cam.project([(3.6, 0, 0)])[0]
    S.arrow(tail, head, IVORY, 2.0, a * 0.8)
    l1 = n.ramp("f_maxwell|1", 0.8, 0.5) * n.out
    e_at = cam.project([(-1.0, 1.15, 0)])[0]
    b_at = cam.project([(-2.2, 0, 1.25)])[0]
    label(S, *e_at, "electric field", "电场", l1, size=17, color=AMBER)
    label(S, *b_at, "magnetic field", "磁场", l1, size=17, color=CYAN)
    l2 = n.ramp("f_maxwell|4", 1.0, 0.0) * n.out
    plate(S, CX - 330, 70, CX + 330, 210, l2)
    S.formula(CX - 150, 140, r"c = \frac{1}{\sqrt{\mu_0\,\varepsilon_0}}", 46, IVORY, l2)
    S.text(CX + 160, 124, "299,792 km/s", 30, "sans", AMBER, l2)
    S.text(CX + 160, 162, "光速", 22, "hansans", IVORY, l2, spacing=0.2)


def wavelength_rgb(nm):
    """An approximate colour of visible light."""
    if nm < 380 or nm > 750:
        return (0, 0, 0)
    if nm < 440:
        c = (-(nm - 440) / 60, 0, 1)
    elif nm < 490:
        c = (0, (nm - 440) / 50, 1)
    elif nm < 510:
        c = (0, 1, -(nm - 510) / 20)
    elif nm < 580:
        c = ((nm - 510) / 70, 1, 0)
    elif nm < 645:
        c = (1, -(nm - 645) / 65, 0)
    else:
        c = (1, 0, 0)
    f = 0.3 + 0.7 * (nm - 380) / 40 if nm < 420 else (0.3 + 0.7 * (750 - nm) / 70 if nm > 680 else 1.0)
    return tuple(max(0.0, x * f) ** 0.8 for x in c)


@lru_cache(None)
def rainbow(width=1024):
    nm = np.linspace(380, 750, width)
    row = np.array([wavelength_rgb(x) for x in nm])
    img = np.zeros((8, width, 4), "u1")
    img[..., :3] = (row * 255).astype("u1")[None]
    img[..., 3] = 255
    return img


BANDS = [("radio", "无线电波", 0.0), ("microwave", "微波", 0.22), ("infrared", "红外线", 0.42), ("visible", "可见光", 0.555),
         ("ultraviolet", "紫外线", 0.64), ("X-ray", "X射线", 0.79), ("gamma", "伽马射线", 0.93)]


def spectrum(S, n):
    """The electromagnetic spectrum, from radio to gamma rays, and the sliver we see."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    x0, x1, y = 160, 1760, 400
    a = ease(n.u / 0.8) * n.out
    xs = np.linspace(0, 1, 1600)
    phase = np.cumsum(2 * np.pi * (1 / 420) * 26 ** xs * (x1 - x0) / 1600)
    amp = 70
    wave = np.stack([x0 + xs * (x1 - x0), y + amp * np.sin(phase - n.u * 3)], 1)
    show = n.ramp("f_spectrum|1", 3.0, -0.5)
    S.line(wave[: max(2, int(len(wave) * (0.12 + 0.88 * show)))], IVORY, 1.6, a * 0.85)
    vis0, vis1 = 0.535, 0.575
    S.rect(x0 + vis0 * (x1 - x0), y - 110, x0 + vis1 * (x1 - x0), y + 110, (1, 1, 1), 0.0)
    S.image(S.picture("rainbow", rainbow()), x0 + (vis0 + vis1) / 2 * (x1 - x0), y + 150, (vis1 - vis0) * (x1 - x0), 16, a)
    for i, (en, zh, at) in enumerate(BANDS):
        b = (a if i == 0 else n.ramp("f_spectrum|1", 0.6, 0.6 * i)) * n.out
        x = x0 + at * (x1 - x0) + 40
        S.text(x, y - 160, en, 24, "sans", AMBER if en == "visible" else IVORY, b, spacing=0.12, shadow=0.5)
        S.text(x, y - 126, zh, 20, "hansans", AMBER, b * 0.85, spacing=0.12)
    S.line([(x0, y + 200), (x1, y + 200)], DIMAMBER, 1.0, a * 0.6)
    S.text(x0, y + 236, "long wavelength · 长波", 18, "sans", DIMAMBER, a, "l", spacing=0.1)
    S.text(x1, y + 236, "short wavelength · 短波", 18, "sans", DIMAMBER, a, "r", spacing=0.1)
    c = n.ramp("f_spectrum|3", 1.2, -0.2) * n.out
    if c > 0:
        cx0, cx1 = x0 + vis0 * (x1 - x0), x0 + vis1 * (x1 - x0)
        tx0, tx1 = 360, 1560
        ty = 760
        S.fill([(cx0, y + 158), (cx1, y + 158), (mix(cx1, tx1, c), ty - 40), (mix(cx0, tx0, c), ty - 40)], (1, 1, 1), 0.06 * c)
        S.image(S.picture("rainbow", rainbow()), (mix(cx0, tx0, c) + mix(cx1, tx1, c)) / 2, ty, mix(cx1 - cx0, tx1 - tx0, c), 70 * c, c, exposure=1.2)
        S.text(tx0, ty + 70, "380 nm", 18, "sans", IVORY, c, "l")
        S.text(tx1, ty + 70, "750 nm", 18, "sans", IVORY, c, "r")
        label(S, CX, ty - 70, "what our eyes see", "我们眼睛能看到的", c, size=18)
