"""Shots of waves and light, relativity, the quantum, the inside of matter, the unknown and the end."""

import math
from functools import lru_cache

import numpy as np

import cues
from engine import AMBER, CHROME, COPPER, CYAN, DIMAMBER, GOLDMETAL, GREEN, IVORY, RED, STEEL, VIOLET, Camera, H, Scene, W, clamp, ease, mix, orbit_cam, smooth
from kit import (CX, CY, DEG, DUSK, Now, body, drops_to_sources, earth, falling, grow, label, note, photo, plate, portrait)
from scenes_a import stars_bg
from scenes_b import rainbow, wavelength_rgb
from timeline import TOTAL, when

LAB = dict(deep=(0.003, 0.010, 0.020), shallow=(0.30, 0.62, 0.85), sky=(0.07, 0.09, 0.13), key_dir=(-0.4, 0.5, 1.0), key_col=(1.3, 1.1, 0.85))

# ------------------------------------------------------------------ waves and light


def two_sources(S, n):
    """Two steady sources: where crest meets crest they build, where crest meets trough they cancel."""
    t0 = n.a - 3.0
    src = [(-0.32, -0.3, t0, 1, 0.016, 42.0, 0.30, 0), (0.32, -0.3, t0, 1, 0.016, 42.0, 0.30, 0)]
    yaw = -6 + 12 * smooth(n.p)
    cam = Camera((math.sin(yaw * DEG) * 1.2, 2.35, math.cos(yaw * DEG) * 1.2 + 0.6), (0.0, 0.0, 0.25), 44)
    S.water(cam, src, n.t, tiles=0.2, caustic=0.006, extent=4.0, relief=1.4, **LAB)
    lam = 2 * math.pi / 42.0
    a1 = n.ramp("l_waves|1", 0.8, -0.2) * n.out
    a2 = n.ramp("l_waves|2", 0.8, -0.2) * n.out
    p = cam.project([(0.0, 0.0, 0.75)])[0]
    label(S, p[0], p[1] - 30, "build", "加强", a1, size=19)
    # a point on the first quiet line, where the paths differ by half a wavelength
    z = 0.75 + 0.3
    xs = np.linspace(0.0, 1.0, 2000)
    d = np.abs(np.hypot(xs + 0.32, z) - np.hypot(xs - 0.32, z)) - lam / 2
    x = xs[np.argmin(np.abs(d))]
    q = cam.project([(x, 0.0, 0.75)])[0]
    label(S, q[0] + 20, q[1] - 30, "cancel", "抵消", a2, size=19, anchor="l")


SLIT = dict(x=-0.25, half=0.022, za=-0.17, zb=0.17, gap=0.024)


def slit_sources(t0):
    k, v = 72.0, 0.30
    x0 = -2.0
    reach = t0 + (SLIT["x"] - x0) / v
    return [(x0, 0.0, t0, 2, 0.012, k, v, 0), (SLIT["x"], SLIT["za"], reach, 3, 0.008, k, v, 0), (SLIT["x"], SLIT["zb"], reach, 3, 0.008, k, v, 0)], k


def young(S, n):
    """Thomas Young's two slits, shown with water waves, and the bands they make."""
    t0 = when("l_young", -2.5)
    src, k = slit_sources(t0)
    cam = Camera((0.45, 2.7, 0.35), (0.45, 0.0, 0.0), 44)
    S.water(cam, src, n.t, tiles=0.2, caustic=0.006, extent=4.0, relief=1.6, wall=(SLIT["x"], SLIT["half"], SLIT["za"], SLIT["zb"]), wall_gap=SLIT["gap"], **LAB)
    # the screen, with the bright and dark bands on it
    b = n.ramp("l_young|1", 1.2, 0.0) * n.out
    sx = 1.35
    zs = np.linspace(-0.85, 0.85, 240)
    lam = 2 * math.pi / k
    path = np.hypot(sx - SLIT["x"], zs - SLIT["za"]) - np.hypot(sx - SLIT["x"], zs - SLIT["zb"])
    inten = np.cos(math.pi * path / lam) ** 2 * np.exp(-(zs / 0.9) ** 2)
    red = n.ramp("l_young|3", 1.0, 0.0)
    col = np.array(AMBER) * (1 - red) + np.array((1.0, 0.25, 0.18)) * red
    pts_a = cam.project(np.stack([np.full_like(zs, sx), np.full_like(zs, 0.002), zs], 1))
    pts_b = cam.project(np.stack([np.full_like(zs, sx + 0.06), np.full_like(zs, 0.002), zs], 1))
    for i in range(len(zs) - 1):
        S.fill([pts_a[i], pts_a[i + 1], pts_b[i + 1], pts_b[i]], tuple(col * (0.08 + 1.6 * inten[i])), b, add=True)
    S.lines([[pts_a[0], pts_a[-1]], [pts_b[0], pts_b[-1]]], IVORY, 1.0, b * 0.5)
    p = cam.project([(sx + 0.03, 0.0, -0.88)])[0]
    label(S, p[0], p[1] - 40, "screen", "屏幕", b, size=17)
    c = n.fade("l_young", 0.9, 3.0)
    if c > 0:
        S.rect(0, 0, W, H, (0.006, 0.008, 0.016), c)
        portrait(S, "young", CX, 460, 640, c * ease(n.u / 0.8), "Thomas Young", "托马斯·杨", "1773–1829")
    d = n.ramp("l_young|3", 0.8, 0.3) * n.out
    S.text(CX, 110, "Light is a wave.", 54, "serif", IVORY, d, shadow=0.6)
    S.text(CX, 168, "光是一种波。", 28, "han", AMBER, d, spacing=0.2, shadow=0.6)


def light_speed(S, n):
    """In one second, light could circle the Earth seven and a half times."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    stars_bg(S, 21, 700, 0.8, n.t)
    cx, cy, R = 820, 560, 280
    earth(S, cx, cy, R, spin=2.4 + 0.01 * n.u, tilt=0.35, sun=(-0.5, 0.5, 0.7))
    go = when("l_speed|2", -0.3)
    run = 6.0
    f = clamp((n.t - go) / run)
    laps = 7.5 * smooth(f) if f < 1 else 7.5
    a = n.ramp("l_speed|2", 0.6, -0.5) * n.out
    tilt = 0.28
    def at(angle):
        x = math.cos(angle) * R * 1.06
        y = math.sin(angle) * R * 1.06 * tilt
        return cx + x, cy + y - 20
    ring = np.array([at(t) for t in np.linspace(0, 2 * math.pi, 200)])
    S.line(ring, IVORY, 1.0, a * 0.25)
    ang = laps * 2 * math.pi
    trail = np.array([at(ang - s) for s in np.linspace(0, min(ang, 2.5), 60)])
    front = math.sin(ang) > -0.2 or abs(math.cos(ang)) > 0.95
    S.line(trail, (1.0, 0.95, 0.75), 3.0, a * 0.8)
    S.glow(*at(ang), 34, (1.0, 0.95, 0.8), a)
    S.disc(*at(ang), 5, IVORY, a)
    plate(S, 1400, 480, 1800, 640, a)
    S.text(1600, 530, f"{f:.3f} s", 46, "sans", AMBER, a)
    S.text(1600, 584, f"{laps:.1f} laps  ·  绕地球 {laps:.1f} 圈", 22, "sans", IVORY, a)
    b = n.ramp("l_speed|1", 0.8, -0.2) * n.out
    S.text(CX, 130, "299,792 km every second", 40, "serif", IVORY, b, shadow=0.5)
    S.text(CX, 182, "每秒 299,792 公里", 24, "hansans", AMBER, b, spacing=0.1)


# ------------------------------------------------------------------ relativity


def light_puzzle(S, n):
    """Moving or not, everyone measures the same speed of light."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    a = ease(n.u / 0.8) * n.out
    for row, (v, en, zh) in enumerate(((0.0, "standing still", "静止"), (0.5, "moving at half the speed of light", "以半光速运动"))):
        y = 400 + row * 330
        b = a * (n.ramp("r_puzzle|2", 0.8, -0.3) if row else 1.0)
        if b <= 0:
            continue
        S.line([(140, y + 60), (1780, y + 60)], DIMAMBER, 1.0, b * 0.5)
        u = (n.u * 0.45) % 1.0
        ox = 220 + v * 1300 * u
        S.disc(ox, y + 30, 22, IVORY, b)
        S.rect(ox - 30, y + 52, ox + 30, y + 60, IVORY, b)
        lx = 220 + 1300 * u + 60
        S.glow(lx, y, 30, (1.0, 0.95, 0.75), b)
        S.disc(lx, y, 5, IVORY, b)
        S.line([(max(ox + 30, lx - 300), y), (lx, y)], (1.0, 0.95, 0.75), 2.0, b * 0.5)
        label(S, 160, y - 70, en, zh, b, size=17, anchor="l")
        plate(S, 1560, y - 60, 1820, y + 20, b)
        S.text(1690, y - 20, "c = 299,792 km/s", 24, "sans", AMBER, b)
    c = n.ramp("r_puzzle|2", 1.0, 1.2) * n.out
    S.text(CX, 180, "the same, however fast you move", 40, "italic", IVORY, c, shadow=0.5)
    S.text(CX, 232, "无论你运动得多快，都一样", 24, "hansans", AMBER, c, spacing=0.1)


def einstein(S, n):
    S.rect(0, 0, W, H, (0.008, 0.010, 0.018))
    a = ease(n.u / 0.8) * n.out
    portrait(S, "einstein", 600, 440, 600, a, "Albert Einstein", "阿尔伯特·爱因斯坦", "1879–1955", drift=n.p)
    b = n.ramp("r_einstein|2", 0.8, 0.0) * n.out
    S.text(1350, 400, "1905", 120, "title", AMBER, a, shadow=0.5)
    S.text(1350, 560, "time and space stretch", 40, "italic", IVORY, b, shadow=0.5)
    S.text(1350, 612, "时间和空间会伸缩", 26, "hansans", AMBER, b, spacing=0.12)


def mirror_pair(S, x, y0, y1, a, w=90):
    for y in (y0, y1):
        S.rect(x - w / 2, y - 4, x + w / 2, y + 4, (0.75, 0.82, 0.92), a)


def light_clock(S, n):
    """A clock of light at rest, and one moving past: its light runs a longer slanted path, so it ticks slower."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    a = ease(n.u / 0.8) * n.out
    T, g = cues.CLOCK_T, cues.GAMMA
    u = max(0.0, n.t - cues.CLOCK_GO)
    y0, y1 = 300, 720
    # at rest
    x = 340
    mirror_pair(S, x, y0, y1, a)
    ph = (u / T) % 1.0
    yy = y1 - (y1 - y0) * (1 - abs(1 - 2 * ph))
    S.glow(x, yy, 26, (1.0, 0.95, 0.75), a)
    S.disc(x, yy, 5, IVORY, a)
    S.line([(x, y0), (x, y1)], (1.0, 0.95, 0.75), 1.0, a * 0.3)
    label(S, x, y1 + 70, "at rest", "静止的钟", a, size=17)
    S.text(x, y1 + 150, f"{int(u / T)} ticks", 30, "sans", AMBER, a)
    # moving
    b = n.ramp("r_clock|1", 0.8, -0.3) * n.out
    if b > 0:
        span = 1250
        speed = 0.78
        T2 = T * g
        u2 = max(0.0, n.t - cues.CLOCK_GO)
        tot = 9.0
        px = 640 + span * ((u2 % tot) / tot)
        ph2 = (u2 / T2) % 1.0
        mirror_pair(S, px, y0, y1, b)
        # the zigzag so far in this pass
        start = u2 - (u2 % tot)
        pts = []
        for s in np.linspace(start, u2, 120):
            q = (s / T2) % 1.0
            pts.append((640 + span * ((s % tot) / tot), y1 - (y1 - y0) * (1 - abs(1 - 2 * q))))
        S.line(pts, (1.0, 0.95, 0.75), 1.6, b * 0.7)
        yy2 = y1 - (y1 - y0) * (1 - abs(1 - 2 * ph2))
        S.glow(px, yy2, 26, (1.0, 0.95, 0.75), b)
        S.disc(px, yy2, 5, IVORY, b)
        S.arrow((px - 60, y1 + 40), (px + 60, y1 + 40), DIMAMBER, 1.6, b)
        label(S, 1260, y1 + 70, "moving", "运动的钟", b, size=17)
        S.text(1260, y1 + 150, f"{int(u2 / T2)} ticks", 30, "sans", AMBER, b)
    c = n.ramp("r_clock|3", 0.8, 0.0) * n.out
    S.text(CX, 150, "Moving clocks run slow.", 48, "serif", IVORY, c, shadow=0.5)
    S.text(CX, 205, "运动的钟会变慢。", 26, "han", AMBER, c, spacing=0.2)


def emc2(S, n):
    """E = mc^2, and the Sun's fusion."""
    sun = n.ramp("r_emc2|3", 1.2, -0.4)
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    S.glow(CX, CY, 700 + 60 * math.sin(n.u * 0.8), (0.16, 0.09, 0.03), 1.0 - sun)
    stars_bg(S, 51, 400, 0.4 * (1 - sun), n.t)
    if sun > 0:
        photo(S, "sun", n, 1.0, 1.15, (0.5, 0.5), alpha=sun, exposure=1.0)
        S.gradient(0, H, (0, 0, 0), 0.25, 0.25)
    a = ease((n.u - 0.3) / 1.2) * n.out
    y = mix(CY - 20, 160, sun)
    S.formula(CX, y, r"E = m\,c^{2}", 170, AMBER, a, glow=0.35, scale=mix(1.0, 0.47, sun) * (1 + 0.05 * n.p))
    b = n.window("r_emc2|2", "r_emc2|3", 0.8, 0.8, -0.2, -0.4) * n.out
    S.text(CX, 760, "1 gram of mass  =  90 trillion joules", 38, "serif", IVORY, b, shadow=0.5)
    S.text(CX, 812, "1克质量 ＝ 90万亿焦耳，约相当于两万吨TNT", 24, "hansans", AMBER, b, spacing=0.08)
    c = sun * n.out
    label(S, CX, 840, "about 0.7% of the mass of fusing hydrogen becomes energy", "聚变的氢约有0.7%的质量转化为能量", c, size=17)


@lru_cache(None)
def sheet_lines(nl=29, half=3.0, samples=120):
    g = np.linspace(-half, half, nl)
    s = np.linspace(-half, half, samples)
    rows = [np.stack([s, np.full_like(s, v)], 1) for v in g]
    cols = [np.stack([np.full_like(s, v), s], 1) for v in g]
    return rows + cols


def well(xz, depth=0.9, soft=0.35):
    r = np.hypot(xz[:, 0], xz[:, 1])
    return -depth / np.sqrt(1 + (r / soft) ** 2)


def spacetime(S, n):
    """Mass curves spacetime; a planet follows the straightest path it can."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.014))
    stars_bg(S, 31, 500, 0.5, n.t)
    k = n.ramp("r_general|2", 2.0, -0.6)
    yaw = 20 + 25 * smooth(n.p)
    cam = orbit_cam((0.0, -0.45, 0.0), 6.0, yaw, 24 - 6 * smooth(n.p), 36)
    lines = []
    for L in sheet_lines():
        y = well(L, 1.4 * k, 0.5)
        lines.append(cam.project(np.stack([L[:, 0], y, L[:, 1]], 1)))
    a = ease(n.u / 0.8) * n.out
    S.lines(lines, CYAN, 1.0, a * 0.45)
    sun = cam.project([(0.0, -1.4 * k + 0.22, 0.0)])[0]
    S.glow(*sun, 120, (1.0, 0.8, 0.45), a)
    S.disc(*sun, 30, (1.0, 0.92, 0.75), a)
    b = n.ramp("r_general|3", 0.8, -0.3) * n.out
    if b > 0:
        rr = 1.5
        th = np.linspace(0, 2 * math.pi, 200)
        orb = np.stack([rr * np.cos(th), well(np.stack([rr * np.cos(th), rr * np.sin(th)], 1), 1.4 * k, 0.5) + 0.05, rr * np.sin(th)], 1)
        S.line(cam.project(orb), AMBER, 1.2, b * 0.5, dash=(6, 8))
        ang = 0.6 * n.since("r_general|3")
        p = (rr * math.cos(ang), float(well(np.array([[rr * math.cos(ang), rr * math.sin(ang)]]), 1.4 * k, 0.5)[0]) + 0.08, rr * math.sin(ang))
        q = cam.project([p])[0]
        S.glow(*q, 30, (0.4, 0.7, 1.0), b)
        S.disc(*q, 11, (0.55, 0.78, 1.0), b)
    c = n.ramp("r_general|1", 0.8, 0.0) * n.out
    S.text(CX, 110, "gravity is curved spacetime", 40, "italic", IVORY, c, shadow=0.5)
    S.text(CX, 160, "引力就是弯曲的时空", 24, "hansans", AMBER, c, spacing=0.12)


def gps(S, n):
    """GPS clocks run faster in orbit; without relativity, the map would drift."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    stars_bg(S, 41, 700, 0.7, n.t)
    cx, cy, R = 700, 540, 210
    earth(S, cx, cy, R, spin=1.0 + 0.02 * n.u, tilt=0.3, sun=(-0.5, 0.4, 0.76))
    a = ease(n.u / 0.8) * n.out
    for i in range(6):
        incl = 0.30 + 0.12 * (i % 2)
        rot = i * math.pi / 3
        th = np.linspace(0, 2 * math.pi, 180)
        ro = R * 3.0
        x = ro * np.cos(th)
        y = ro * np.sin(th) * incl
        X = cx + x * math.cos(rot * 0.3) - y * math.sin(rot * 0.3)
        Y = cy + x * math.sin(rot * 0.3) * 0.25 + y
        behind = np.sin(th) < 0
        pts = np.stack([X, Y], 1)
        S.line(pts, CYAN, 1.0, a * 0.3)
        for j in range(2):
            s = 0.12 * n.u + i * 0.9 + j * math.pi
            px = cx + ro * math.cos(s) * math.cos(rot * 0.3) - ro * math.sin(s) * incl * math.sin(rot * 0.3)
            py = cy + ro * math.cos(s) * math.sin(rot * 0.3) * 0.25 + ro * math.sin(s) * incl
            S.glow(px, py, 16, CYAN, a * 0.8)
            S.disc(px, py, 4, IVORY, a)
    b = n.ramp("r_gps|1", 0.8, -0.2) * n.out
    plate(S, 1300, 150, 1800, 440, b)
    S.text(1550, 200, "satellite clock vs ground clock", 20, "sans", IVORY, b, spacing=0.08)
    S.text(1550, 232, "卫星上的钟与地面上的钟", 18, "hansans", AMBER, b, spacing=0.1)
    gain = 38.0 * clamp(n.since("r_gps|1", 0.5) / 5.0)
    S.text(1550, 320, f"+{gain:4.1f} μs", 64, "sans", AMBER, b)
    S.text(1550, 390, "per day  ·  每天", 20, "sans", IVORY, b, spacing=0.12)
    c = n.ramp("r_gps|2", 0.8, -0.2) * n.out
    if c > 0:
        x0, y0, x1, y1 = 1300, 520, 1800, 840
        plate(S, x0, y0, x1, y1, c)
        streets = []
        for k in range(1, 8):
            streets.append([(x0 + k * 62, y0 + 10), (x0 + k * 62 + 20, y1 - 10)])
        for k in range(1, 6):
            streets.append([(x0 + 10, y0 + k * 60), (x1 - 10, y0 + k * 60 - 18)])
        S.lines(streets, DIMAMBER, 1.0, c * 0.6)
        true = (x0 + 170, y0 + 190)
        drift = clamp(n.since("r_gps|2", 0.6) / 5.0)
        wrong = (true[0] + 230 * drift, true[1] - 110 * drift)
        S.disc(*true, 9, GREEN, c)
        S.glow(*wrong, 30, RED, c)
        S.disc(*wrong, 9, RED, c)
        S.line([true, wrong], RED, 1.2, c * 0.6, dash=(4, 5))
        S.text((true[0] + wrong[0]) / 2 + 20, (true[1] + wrong[1]) / 2 + 40, f"{10 * drift:.0f} km", 26, "sans", IVORY, c, "l")
        label(S, (x0 + x1) / 2, y0 - 30, "the map without relativity, after a day", "不考虑相对论时，一天后的地图", c, size=15)


def chirp_wave(u):
    """A sketch of the LIGO signal: rising pitch and growing strength, then the ring-down."""
    t = np.asarray(u)
    tc = 0.0
    tau = np.clip(tc - t, 1e-3, None)
    f = 35 * (tau / 0.2) ** (-3 / 8)
    f = np.minimum(f, 250)
    phase = -2 * math.pi * 35 * 0.2 * (8 / 5) * (tau / 0.2) ** (5 / 8)
    amp = np.minimum((tau / 0.2) ** (-1 / 4), 3.2)
    h = amp * np.cos(phase)
    ring = np.where(t > tc, 3.2 * np.exp(-(t - tc) / 0.008) * np.cos(2 * math.pi * 250 * (t - tc)), 0)
    return np.where(t > tc, ring, h)


def ligo(S, n):
    """LIGO, and the chirp of two black holes merging."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    photo(S, "ligo", n, 1.02, 1.12, (0.5, 0.5), (0.55, 0.45), exposure=0.95)
    S.gradient(H - 640, H, (0, 0, 0), 0.0, 0.9)
    label(S, CX, 70, "LIGO Hanford, Washington", "LIGO 汉福德天文台，华盛顿州", ease((n.u - 0.5) / 1.0) * n.out, size=17)
    a = n.ramp("r_ligo|1", 0.8, -0.3) * n.out
    if a > 0:
        x0, x1, y = 260, 1660, 690
        ts = np.linspace(-0.22, 0.04, 1600)
        h = chirp_wave(ts)
        f = clamp((n.t - (cues.CHIRP - 1.6)) / 1.8)
        k = max(2, int(len(ts) * f))
        pts = np.stack([x0 + (ts - ts[0]) / (ts[-1] - ts[0]) * (x1 - x0), y - h * 38], 1)[:k]
        S.line([(x0, y), (x1, y)], DIMAMBER, 1.0, a * 0.4)
        S.line(pts, AMBER, 1.8, a)
        if k < len(ts):
            S.glow(*pts[-1], 22, AMBER, a)
        label(S, CX, 560, "GW150914 · 14 September 2015", "GW150914 · 2015年9月14日", a, size=17)


# ------------------------------------------------------------------ quantum


def blackbody(temp):
    """Approximate colour of a body glowing at a temperature in kelvin, brightness included."""
    t = temp / 100.0
    r = 1.0 if t <= 66 else clamp(1.29 * (t - 60) ** -0.1332)
    g = clamp(0.39 * math.log(t) - 0.63) if t <= 66 else clamp(1.13 * (t - 60) ** -0.0755)
    b = 1.0 if t >= 66 else (0.0 if t <= 19 else clamp(0.543 * math.log(t - 10) - 1.196))
    glow = 0.15 + clamp((temp - 700) / 2600) ** 1.6 * 2.6
    return (r * glow, g * glow, b * glow)


def planck(S, n):
    """A ball of metal heated until it glows; Planck's packets of energy."""
    temp = 750 + 2600 * smooth(clamp((n.t - when("q_planck|1", -0.8)) / 8.0))
    sc = Scene()
    sc.sphere((0.0, 0.18, 0.0), 0.16, blackbody(temp), 3)
    sc.capsule((0.0, 0.0, 0.0), (0.0, 0.02, 0.0), 0.06, STEEL, 2)
    cam = orbit_cam((-0.40, 0.30, 0.0), 1.7, 10 + 6 * smooth(n.p), 6, 34)
    S.studio(cam, sc, key_dir=(-0.4, 1.0, 0.6), key_col=(0.6, 0.6, 0.6), spot=(0, 0, 0, 1.0), floor_col=(0.03, 0.03, 0.035), fog=0.08, floor_refl=0.12)
    p = cam.project([(0.0, 0.18, 0.0)])[0]
    col = blackbody(temp)
    m = max(col) or 1
    S.glow(*p, 420, tuple(c / m for c in col), clamp((temp - 900) / 2000) * 0.5)
    S.text(p[0], p[1] + 200, f"{temp:,.0f} K", 28, "sans", IVORY, ease(n.u / 0.8) * n.out)
    a = ease(n.u / 0.8) * n.out
    portrait(S, "planck", 470, 470, 600, a, "Max Planck", "马克斯·普朗克", "1858–1947", drift=n.p)
    b = n.ramp("q_planck|2", 0.8, -0.2) * n.out
    if b > 0:
        x0, y0 = 1320, 420
        steps = []
        for k in range(6):
            steps += [(x0 + k * 60, y0 - k * 45), (x0 + (k + 1) * 60, y0 - k * 45)]
        S.line(steps, AMBER, 2.0, b)
        S.text(x0 + 200, y0 + 44, "energy comes in steps:  E = hf", 22, "sans", IVORY, b)
        S.text(x0 + 200, y0 + 76, "能量是一份一份的", 20, "hansans", AMBER, b, spacing=0.1)


def photons(S, n):
    """Light itself in packets: photons strike a metal and knock out electrons."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    a = ease(n.u / 0.6) * n.out
    mx = 1300
    S.rect(mx, 160, mx + 60, 920, (0.45, 0.48, 0.55), a)
    S.lines([[(mx, 160), (mx, 920)]], IVORY, 1.2, a * 0.7)
    for i in range(14):
        t0 = i * 0.42
        u = n.u - t0
        if u < 0:
            continue
        y = 220 + (i * 263) % 640
        x = 200 + u * 520
        if x < mx - 30:
            xs = np.linspace(x - 120, x, 80)
            env = np.exp(-((xs - x + 60) / 34) ** 2)
            S.line(np.stack([xs, y + 18 * env * np.sin((xs - x) * 0.3)], 1), (0.75, 0.55, 1.0), 1.8, a)
            S.glow(x - 60, y, 26, VIOLET, a * 0.6)
        else:
            v = (x - mx + 30) / 520
            ex, ey = mx - 30 - v * 300, y - v * 260 * (1 if i % 2 else -1) * 0.6
            if v < 2.0:
                S.glow(mx - 20, y, 30, (1, 1, 1), a * max(0, 1 - v * 4))
                S.disc(ex, ey, 7, CYAN, a)
                S.glow(ex, ey, 20, CYAN, a * 0.6)
    label(S, 520, 120, "photons", "光子", a, size=20, color=VIOLET)
    label(S, mx - 260, 990, "electrons knocked out", "被打出的电子", a, size=17, color=CYAN)


LEVELS = [(1, -13.6), (2, -3.4), (3, -1.51), (4, -0.85)]
SPECTRA = [("hydrogen", "氢", [410.2, 434.0, 486.1, 656.3]), ("helium", "氦", [447.1, 471.3, 492.2, 501.6, 587.6, 667.8, 706.5]),
           ("sodium", "钠", [498.3, 568.8, 589.0, 589.6, 615.4])]


def atom_levels(S, n):
    """Electrons only at certain energies; each element's own colours."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    a = ease(n.u / 0.8) * n.out
    f = n.fade("q_atom|2", 1.0, -0.2)
    cx, cy = 560, 520
    if f > 0:
        S.glow(cx, cy, 40, RED, a * f)
        S.disc(cx, cy, 10, (1.0, 0.6, 0.5), a * f)
        for k, e in LEVELS:
            S.circle(cx, cy, 70 * k * k ** 0.25, IVORY, 1.0, a * f * 0.5)
        u = n.since("q_atom|1", 0.0)
        r3, r2 = 70 * 3 * 3 ** 0.25, 70 * 2 * 2 ** 0.25
        jump = clamp((u % 4.0 - 1.5) / 0.3)
        rr = mix(r3, r2, jump) if u > 0 else r3
        th = n.u * 1.1
        S.glow(cx + rr * math.cos(th), cy + rr * math.sin(th), 22, CYAN, a * f)
        S.disc(cx + rr * math.cos(th), cy + rr * math.sin(th), 7, CYAN, a * f)
        emit = (u % 4.0 - 1.8) if u > 0 else -1
        if 0 < emit < 2.2:
            x = cx + r2 + emit * 500
            xs = np.linspace(x - 140, x, 80)
            S.line(np.stack([xs, cy + 20 * np.sin(xs * 0.12) * np.exp(-((xs - x + 70) / 50) ** 2)], 1), (1.0, 0.3, 0.25), 2.0, a * f)
            S.glow(x - 70, cy, 30, (1.0, 0.25, 0.2), a * f)
        # the energy ladder
        lx, ly0, ly1 = 1250, 260, 820
        for k, e in LEVELS:
            y = ly0 + (e + 13.6) / 13.6 * 0 + (1 - (e + 13.6) / 12.75) * (ly1 - ly0) * 0.0
            y = ly1 - (e + 13.6) / 12.75 * (ly1 - ly0)
            S.line([(lx, y), (lx + 360, y)], IVORY, 1.6, a * f)
            S.text(lx + 380, y, f"n = {k}", 20, "sans", IVORY, a * f, "l")
        S.text(lx + 180, ly1 + 60, "allowed energies", 22, "sans", AMBER, a * f, spacing=0.1)
        S.text(lx + 180, ly1 + 94, "允许的能量", 20, "hansans", IVORY, a * f, spacing=0.12)
    g = n.ramp("q_atom|2", 1.0, -0.2) * n.out
    if g > 0:
        x0, x1 = 300, 1620
        for i, (en, zh, lines) in enumerate(SPECTRA):
            y = 330 + i * 220
            S.rect(x0, y - 50, x1, y + 50, (0.0, 0.0, 0.0), g)
            for nm in lines:
                x = x0 + (nm - 380) / 370 * (x1 - x0)
                c = wavelength_rgb(nm)
                S.rect(x - 3, y - 50, x + 3, y + 50, tuple(v * 1.6 for v in c), g * n.ramp("q_atom|2", 0.5, 0.2 + 0.3 * i))
                S.glow(x, y, 40, c, g * 0.35)
            S.lines([[(x0, y - 50), (x1, y - 50), (x1, y + 50), (x0, y + 50)]], DIMAMBER, 1.0, g * 0.6, closed=True)
            label(S, x0 - 40, y - 12, en, zh, g, size=18, anchor="r")
        S.text(CX, 160, "each element's own fingerprint", 38, "italic", IVORY, g, shadow=0.5)
        S.text(CX, 210, "每种元素都有自己的“指纹”", 24, "hansans", AMBER, g, spacing=0.1)


def slit_pattern(z):
    """Intensity on the screen for two narrow slits (a sketch, in screen units -1..1)."""
    return np.cos(z * 9.0) ** 2 * np.sinc(z * 1.6) ** 2


@lru_cache(None)
def electron_hits(count=24000, seed=1961):
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < count:
        z = rng.uniform(-1, 1, count)
        keep = rng.uniform(0, 1, count) < slit_pattern(z)
        out += list(zip(z[keep], rng.uniform(-1, 1, keep.sum())))
    return np.array(out[:count])


def arrived(n, start):
    u = max(0.0, n.t - start)
    return int(min(24000, (u * 3.0) if u < 4 else 12 + 0.6 * (math.exp((u - 4) * 0.75) - 1) * 40))


def double_slit(S, n, chance=False):
    """Electrons through two slits, one at a time: dots, then bands."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    a = ease(n.u / 0.8) * n.out
    start = when("q_slit", 0.8)
    k = 24000 if chance else arrived(n, start)
    hits = electron_hits()[:k]
    sx0, sy0, sx1, sy1 = 900, 140, 1760, 820
    S.rect(sx0, sy0, sx1, sy1, (0.012, 0.016, 0.026), a)
    S.lines([[(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)]], DIMAMBER, 1.0, a * 0.6, closed=True)
    if k:
        xy = np.stack([(sx0 + sx1) / 2 + hits[:, 0] * (sx1 - sx0) / 2, (sy0 + sy1) / 2 + hits[:, 1] * (sy1 - sy0) / 2], 1)
        size = 12.0 if k < 200 else (7.0 if k < 3000 else 4.5)
        bright = 1.5 if k < 200 else (0.9 if k < 3000 else 0.45)
        S.points(xy, CYAN, size, bright, a)
        if not chance and k < 24000 and k > 0:
            S.glow(*xy[-1], 26, (0.8, 0.95, 1.0), a)
    # the gun and the slits, small, on the left
    gx, gy = 200, 540
    S.rect(gx - 60, gy - 26, gx + 20, gy + 26, (0.35, 0.38, 0.45), a)
    S.line([(560, 300), (560, 500)], IVORY, 3.0, a)
    S.line([(560, 520), (560, 560)], IVORY, 3.0, a)
    S.line([(560, 580), (560, 780)], IVORY, 3.0, a)
    if not chance:
        u = n.t - start
        if 0 < u:
            ph = (u * 3.0) % 1.0 if u < 4 else (u * 9) % 1.0
            x = mix(gx + 30, 560, ph)
            S.glow(x, gy, 18, CYAN, a * 0.8)
    w = n.ramp("q_slit|3", 1.0, -0.2) * a if not chance else 0
    if w > 0:
        for s in (510, 570):
            for rr in np.arange((n.u * 60) % 40, 340, 40):
                th = np.linspace(-1.1, 1.1, 40)
                S.line(np.stack([560 + rr * np.cos(th), s + rr * np.sin(th)], 1), CYAN, 1.0, w * 0.35 * (1 - rr / 340))
    S.text(sx1, sy1 + 40, f"{k:,} electrons", 26, "sans", IVORY, a * (0 if chance else 1), "r")
    S.text(sx1, sy1 + 72, f"{k:,} 个电子", 20, "hansans", AMBER, a * (0 if chance else 1), "r")
    if chance:
        c = n.window("q_chance", "q_chance|2", 0.8, 0.8, 0.5, -0.3)
        zs = np.linspace(-1, 1, 400)
        curve = np.stack([(sx0 + sx1) / 2 + zs * (sx1 - sx0) / 2, sy1 - slit_pattern(zs) * (sy1 - sy0) * 0.85], 1)
        S.line(curve, AMBER, 2.2, c)
        S.text((sx0 + sx1) / 2, sy0 - 40, "probability of landing", 24, "sans", AMBER, c, spacing=0.1)
        S.text((sx0 + sx1) / 2, sy0 - 8 + 40 * 0, "", 20, "hansans", IVORY, c)
        S.text(330, 230, "落点的概率", 22, "hansans", AMBER, c * 0, spacing=0.1)


def chance(S, n):
    double_slit(S, n, chance=True)
    d = n.ramp("q_chance|2", 1.0, -0.3) * n.out
    if d > 0:
        S.rect(0, 0, W, H, (0.004, 0.006, 0.012), d * 0.85)
        xs = np.linspace(-1, 1, 600)
        for row, (width, en, zh) in enumerate(((0.06, "sharp position, spread momentum", "位置确定，动量弥散"), (0.4, "spread position, sharp momentum", "位置弥散，动量确定"))):
            y = 420 + row * 280
            k0 = 60 if row == 0 else 24
            env = np.exp(-(xs / width) ** 2 / 2)
            wave = env * np.cos(xs * k0 * (1 + 0.6 * (row == 0) * xs) - n.u * 4)
            S.line(np.stack([CX + xs * 700, y - wave * 90], 1), CYAN, 2.0, d)
            label(S, CX, y + 120, en, zh, d, size=17)
        S.formula(CX, 180, r"\Delta x \, \Delta p \;\geq\; \frac{\hbar}{2}", 64, AMBER, d)


def tech(S, n):
    photo(S, "wafer", n, 1.02, 1.22, (0.5, 0.5), (0.45, 0.42), exposure=1.0)
    S.gradient(H - 380, H, (0, 0, 0), 0.0, 0.7)
    S.gradient(0, 260, (0, 0, 0), 0.6, 0.0)
    label(S, CX, 70, "a silicon wafer of computer chips", "一片布满计算机芯片的硅晶圆", ease((n.u - 0.4) / 1.0) * n.out, size=17)
    a = n.ramp("q_tech|2", 0.8, -0.2) * n.out
    for i, (en, zh) in enumerate((("transistor", "晶体管"), ("laser", "激光"), ("LED", "发光二极管"), ("MRI", "核磁共振成像"))):
        q = a * n.ramp("q_tech|2", 0.5, 0.45 * i) if i else n.ramp("q_tech|1", 0.6, 0.0) * n.out
        label(S, 420 + i * 360, 160, en, zh, q, size=20)


# ------------------------------------------------------------------ inside matter


@lru_cache(None)
def alphas(count=160, seed=1911):
    rng = np.random.default_rng(seed)
    out = []
    for i in range(count):
        y = rng.uniform(-1, 1)
        b = abs(y) + 1e-3
        theta = 2 * math.atan(0.0035 / b)
        if rng.uniform() < 0.02:
            theta = rng.uniform(1.8, 2.9)
        out.append((i * 0.06 + rng.uniform(0, 0.04), y, theta * (1 if y > 0 else -1)))
    return out


def rutherford(S, n):
    """Alpha particles at gold foil: most pass, a few bounce back. Then the atom, nearly empty."""
    S.rect(0, 0, W, H, (0.004, 0.006, 0.012))
    a = ease(n.u / 0.8) * n.out
    zoom = n.ramp("a_rutherford|2", 1.5, -0.2)
    f = 1 - zoom
    if f > 0:
        fx = 1180
        S.rect(fx - 4, 120, fx + 4, 960, GOLDMETAL, a * f * 0.9)
        S.glow(fx, CY, 400, (1.0, 0.75, 0.35), a * f * 0.12)
        label(S, fx, 1010, "gold foil", "金箔", a * f, size=17)
        go = when("a_rutherford", 2.0)
        for t0, y, th in alphas():
            u = n.t - go - t0
            if u < 0 or u > 4:
                continue
            speed = 900
            ys = CY + y * 380
            x = 180 + u * speed
            if x < fx:
                pts = [(max(180, x - 160), ys), (x, ys)]
                head = (x, ys)
            else:
                d = x - fx
                head = (fx + d * math.cos(th), ys - d * math.sin(th))
                pts = [(max(180, fx - max(0, 160 - d)), ys), (fx, ys), head]
            S.line(pts, RED, 1.4, a * f * 0.6)
            S.disc(*head, 4, (1.0, 0.7, 0.6), a * f)
            S.glow(*head, 14, RED, a * f * 0.7)
        S.rect(60, 480, 180, 600, (0.25, 0.25, 0.30), a * f)
        label(S, 120, 640, "alpha particles", "α粒子", a * f, size=15)
    if zoom > 0:
        S.glow(CX, CY, 30, RED, zoom * n.out)
        S.disc(CX, CY, 4, (1.0, 0.8, 0.7), zoom * n.out)
        rng = np.random.default_rng(3)
        th = rng.uniform(0, 2 * math.pi, 900)
        r = 380 * np.sqrt(rng.uniform(0.6, 1.0, 900))
        spin = n.u * (0.35 + 0.25 * rng.uniform(0, 1, 900))
        cloud = np.stack([CX + r * np.cos(th + spin), CY + r * np.sin(th + spin) * 0.95], 1)
        S.points(cloud, CYAN, 5.0, 0.10 + 0.08 * np.sin(n.u * 3 + th * 7) ** 2, zoom * n.out)
        S.glow(CX, CY, 30 + 6 * math.sin(n.u * 2.5), RED, 0.6 * zoom * n.out)
        S.circle(CX, CY, 380, CYAN, 1.0, zoom * n.out * 0.25, dash=(4, 8))
        label(S, CX, CY + 60, "nucleus", "原子核", zoom * n.out, size=17)
        label(S, CX + 300, CY - 330, "electrons", "电子", zoom * n.out, size=17, color=CYAN)
    p = n.fade("a_rutherford", 0.8, 2.0)
    if p > 0:
        S.rect(0, 0, W, H, (0.006, 0.008, 0.016), p)
        portrait(S, "rutherford", CX, 460, 640, p * ease(n.u / 0.8), "Ernest Rutherford", "欧内斯特·卢瑟福", "1871–1937")


def stadium(S, n):
    photo(S, "stadium", n, 1.0, 1.06, (0.5, 0.55), (0.5, 0.55), exposure=0.8)
    S.gradient(0, H, (0, 0, 0), 0.35, 0.35)
    a = n.ramp("a_scale|1", 0.8, -0.2) * n.out
    S.glow(CX, 640, 60, (1.0, 0.6, 0.5), a)
    S.disc(CX, 640, 3, IVORY, a)
    S.circle(CX, 640, 26, AMBER, 1.2, a * (0.6 + 0.4 * math.sin(n.u * 4)))
    label(S, CX, 700, "the nucleus", "原子核", a, size=17)
    label(S, CX, 120, "if the atom were a stadium", "如果原子有体育场那么大", ease((n.u - 0.3) / 0.9) * n.out, size=18)
    b = n.ramp("a_scale|2", 0.8, -0.2) * n.out
    S.text(CX, 920, "almost entirely empty space", 40, "italic", IVORY, b, shadow=0.6)
    S.text(CX, 970, "几乎全是空的", 24, "hansans", AMBER, b, spacing=0.15)


PROTON, NEUTRON = (0.95, 0.32, 0.22), (0.55, 0.62, 0.72)


@lru_cache(None)
def cluster(count=12, seed=4):
    rng = np.random.default_rng(seed)
    pts = [np.zeros(3)]
    while len(pts) < count:
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        p = pts[rng.integers(len(pts))] + d * 0.17
        if all(np.linalg.norm(p - q) > 0.165 for q in pts) and np.linalg.norm(p) < 0.32:
            pts.append(p)
    return np.array(pts)


def nucleus(S, n):
    """A nucleus of protons and neutrons; inside a proton, three quarks."""
    q = n.ramp("a_quarks|1", 1.2, -0.3)
    sc = Scene()
    spin = n.u * 0.25
    R = np.array([[math.cos(spin), 0, math.sin(spin)], [0, 1, 0], [-math.sin(spin), 0, math.cos(spin)]])
    c0 = np.array([0.0, 0.55, 0.0])
    if q < 1:
        for i, p in enumerate(cluster()):
            sc.sphere(tuple(c0 + R @ p), 0.09, PROTON if i % 2 == 0 else NEUTRON, 1)
        cam = orbit_cam(tuple(c0), mix(2.4, 0.6, ease(q)), 15, 12, 30)
        S.studio(cam, sc, floor_on=False, key_dir=(-0.4, 1.0, 0.8), fog=0.0, spp=2)
        a = ease(n.u / 0.8) * n.out * (1 - q)
        label(S, 600, 860, "protons", "质子", a, size=18, color=RED)
        label(S, 1320, 860, "neutrons", "中子", a, size=18, color=(0.7, 0.78, 0.9))
    if q > 0:
        sc = Scene()
        th = n.u * 0.6
        cols = [(0.95, 0.25, 0.25), (0.30, 0.85, 0.40), (0.30, 0.50, 1.0)]
        qs = []
        for k in range(3):
            ang = th + k * 2 * math.pi / 3
            p = c0 + np.array([0.16 * math.cos(ang), 0.16 * math.sin(ang) * 0.8, 0.16 * math.sin(ang) * 0.6])
            qs.append(p)
            sc.sphere(tuple(p), 0.05, cols[k], 1)
        for k in range(3):
            a_, b_ = qs[k], qs[(k + 1) % 3]
            m = 9
            prev = a_
            for j in range(1, m + 1):
                s = j / m
                p = a_ + (b_ - a_) * s + np.array([0, 0.015 * math.sin(s * 18 + n.u * 8), 0.015 * math.cos(s * 18 + n.u * 8)])
                sc.capsule(tuple(prev), tuple(p), 0.008, (1.0, 0.85, 0.4), 3)
                prev = p
        cam = orbit_cam(tuple(c0), 1.1, 20 + 10 * smooth(n.p), 10, 30)
        S.studio(cam, sc, floor_on=False, key_dir=(-0.4, 1.0, 0.8), fog=0.0, spp=2, alpha=ease(q))
        pc = cam.project([c0])[0]
        S.glow(*pc, 360, (0.9, 0.5, 0.3), 0.18 * q)
        S.circle(*pc, cam.scale(c0) * 0.27, AMBER, 1.0, 0.3 * q, dash=(5, 7))
        b = q * n.out
        label(S, pc[0], pc[1] + cam.scale(c0) * 0.27 + 60, "a proton: two up quarks and a down quark", "质子：两个上夸克和一个下夸克", b, size=17)
        c = n.ramp("a_quarks|2", 0.8, -0.2) * n.out
        S.text(CX, 130, "no smaller parts, as far as we know", 38, "italic", IVORY, c, shadow=0.5)
        S.text(CX, 180, "就目前所知，没有更小的组成部分", 24, "hansans", AMBER, c, spacing=0.1)


FORCES = [("gravity", "引力", "a_forces|1", 0), ("electromagnetism", "电磁力", "a_forces|1", 1), ("strong force", "强力", "a_forces|2", 0), ("weak force", "弱力", "a_forces|3", 0)]


def forces(S, n):
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    S.glow(CX + 200 * math.sin(n.u * 0.3), CY, 900, (0.04, 0.05, 0.08), 1.0)
    pw, ph, gap = 360, 460, 40
    x0 = CX - (4 * pw + 3 * gap) / 2 + 24 * (0.5 - smooth(n.p))
    for i, (en, zh, spot, extra) in enumerate(FORCES):
        a = (n.ramp(spot, 0.7, 1.4 * extra - 0.2)) * n.out
        bx = x0 + i * (pw + gap)
        plate(S, bx, 260, bx + pw, 260 + ph, max(a, 0.6 * n.ramp("a_forces", 0.6, 0.3 + 0.35 * i) * n.out))
        S.text(bx + pw / 2, 300, ("I", "II", "III", "IV")[i], 20, "serif", AMBER, n.ramp("a_forces", 0.6, 0.3 + 0.35 * i) * n.out, spacing=0.2)
        cx, cy = bx + pw / 2, 440
        u = n.u
        if i == 0:
            S.glow(cx, cy, 40, (1.0, 0.85, 0.5), a)
            S.disc(cx, cy, 14, (1.0, 0.9, 0.7), a)
            S.circle(cx, cy, 100, DIMAMBER, 1.0, a * 0.6)
            S.disc(cx + 100 * math.cos(u), cy + 100 * math.sin(u) * 0.95, 8, CYAN, a)
        elif i == 1:
            for k in range(-3, 4):
                S.line([(cx - 90, cy), (cx - 50, cy + k * 22), (cx + 50, cy + k * 22), (cx + 90, cy)], IVORY, 1.0, a * 0.4)
            S.disc(cx - 90, cy, 14, RED, a)
            S.disc(cx + 90, cy, 14, CYAN, a)
        elif i == 2:
            pts = [(cx + 50 * math.cos(u + k * 2.094), cy + 50 * math.sin(u + k * 2.094)) for k in range(3)]
            S.lines([[pts[k], pts[(k + 1) % 3]] for k in range(3)], AMBER, 2.0, a * 0.7)
            for p, c in zip(pts, ((0.95, 0.25, 0.25), (0.3, 0.85, 0.4), (0.3, 0.5, 1.0))):
                S.disc(*p, 15, c, a)
        else:
            ph = (u * 0.5) % 1.0
            S.disc(cx - 60, cy, 18, NEUTRON, a * (1 - ease((ph - 0.3) / 0.1)))
            S.disc(cx - 60, cy, 18, PROTON, a * ease((ph - 0.3) / 0.1))
            if ph > 0.3:
                d = (ph - 0.3) * 260
                S.disc(cx - 60 + d, cy - d * 0.5, 6, CYAN, a)
                S.disc(cx - 60 + d, cy + d * 0.4, 5, IVORY, a * 0.7)
        S.text(cx, 600, en, 32, "serif", IVORY, a, shadow=0.5)
        S.text(cx, 646, zh, 24, "han", AMBER, a, spacing=0.2)
    b = ease(n.u / 0.8) * n.out
    S.text(CX, 160, "four forces", 46, "serif", IVORY, b, shadow=0.5)
    S.text(CX, 212, "四种基本力", 26, "hanlight", AMBER, b, spacing=0.3)


MODEL = [  # column, row, symbol, name, Chinese, group
    (0, 0, "u", "up", "上", 0), (1, 0, "c", "charm", "粲", 0), (2, 0, "t", "top", "顶", 0),
    (0, 1, "d", "down", "下", 0), (1, 1, "s", "strange", "奇", 0), (2, 1, "b", "bottom", "底", 0),
    (0, 2, "e", "electron", "电子", 1), (1, 2, r"\mu", "muon", "μ子", 1), (2, 2, r"\tau", "tau", "τ子", 1),
    (0, 3, r"\nu_e", "e neutrino", "电子中微子", 1), (1, 3, r"\nu_\mu", "μ neutrino", "μ中微子", 1), (2, 3, r"\nu_\tau", "τ neutrino", "τ中微子", 1),
    (3, 0, "g", "gluon", "胶子", 2), (3, 1, r"\gamma", "photon", "光子", 2), (3, 2, "Z", "Z boson", "Z玻色子", 2), (3, 3, "W", "W boson", "W玻色子", 2),
    (4, 1.5, "H", "Higgs", "希格斯", 3),
]
GROUPS = [(0.95, 0.45, 0.35), (0.40, 0.78, 1.0), (1.0, 0.78, 0.40), (0.85, 0.62, 1.0)]


def standard_model(S, n):
    """The Standard Model's particles; the Higgs, found in 2012."""
    S.rect(0, 0, W, H, (0.006, 0.008, 0.016))
    cw, ch, g = 190, 136, 14
    x0 = CX - (5 * cw + 4 * g) / 2
    y0 = 230
    higgs = n.ramp("a_model|1", 0.8, 0.0)
    for i, (col, row, sym, en, zh, grp) in enumerate(MODEL):
        a = n.ramp("a_model", 0.5, 0.12 * i) * n.out
        x = x0 + col * (cw + g)
        y = y0 + row * (ch + g)
        c = GROUPS[grp]
        lit = higgs if grp == 3 else 0.0
        S.rect(x, y, x + cw, y + ch, tuple(v * 0.12 for v in c), a)
        S.lines([[(x, y), (x + cw, y), (x + cw, y + ch), (x, y + ch)]], c, 1.2 + 1.5 * lit, a * (0.6 + 0.4 * lit), closed=True)
        if lit:
            S.glow(x + cw / 2, y + ch / 2, 220, c, 0.35 * lit * a)
        S.formula(x + cw / 2, y + ch * 0.38, sym, 46, c, a)
        S.text(x + cw / 2, y + ch * 0.72, en, 17, "sans", IVORY, a * 0.9, spacing=0.06)
        S.text(x + cw / 2, y + ch * 0.89, zh, 15, "hansans", c, a * 0.8, spacing=0.06)
    b = ease(n.u / 0.8) * n.out
    for k, (en, zh, xx) in enumerate((("quarks", "夸克", x0 + 1.5 * (cw + g) - g / 2), ("leptons", "轻子", x0 + 1.5 * (cw + g) - g / 2), ("force carriers", "传递力的粒子", x0 + 3 * (cw + g) + cw / 2))):
        y = y0 - 48 if k != 1 else y0 + 4 * (ch + g) + 20
        if k == 1:
            continue
        label(S, xx, y, en, zh, b, size=17, color=GROUPS[0 if k == 0 else 2])
    label(S, x0 + 1.5 * (cw + g) - g / 2, y0 + 4 * (ch + g) + 16, "leptons", "轻子", b, size=17, color=GROUPS[1])
    S.text(CX, 110, "The Standard Model", 46, "serif", IVORY, b, shadow=0.5)


def atlas(S, n):
    photo(S, "atlas", n, 1.0, 1.12, (0.55, 0.55), (0.6, 0.5), exposure=1.0)
    S.gradient(H - 360, H, (0, 0, 0), 0.0, 0.75)
    label(S, CX, 70, "the ATLAS detector at CERN, one of two that found the Higgs boson in 2012", "欧洲核子研究中心的ATLAS探测器，2012年发现希格斯玻色子的两台探测器之一", ease((n.u - 0.4) / 1.0) * n.out, size=16)


# ------------------------------------------------------------------ the unknown


def dark(S, n):
    q = n.ramp("x_dark|3", 1.2, -0.4)
    if q < 1:
        photo(S, "bullet", n, 1.0, 1.15, (0.5, 0.5), (0.52, 0.5), exposure=1.0)
        S.gradient(H - 360, H, (0, 0, 0), 0.0, 0.7)
        a = ease((n.u - 0.5) / 1.0) * n.out * (1 - q)
        label(S, CX, 70, "the Bullet Cluster · dark matter mapped in blue", "子弹星系团 · 蓝色是推算出的暗物质分布", a, size=16)
    if q > 0:
        S.rect(0, 0, W, H, (0.006, 0.008, 0.016), q)
        u = n.since("x_dark|3")
        gap = 260 + 30 * math.sin(u * 1.2)
        S.formula(CX - gap - 200, CY - 40, r"G_{\mu\nu} = \frac{8\pi G}{c^4}\,T_{\mu\nu}", 60, AMBER, q * n.out)
        S.formula(CX + gap + 200, CY - 40, r"i\hbar\,\frac{\partial\psi}{\partial t} = \hat{H}\psi", 60, CYAN, q * n.out)
        S.text(CX, CY - 40, "?", 90, "title", IVORY, q * n.out * (0.6 + 0.4 * math.sin(u * 2)))
        label(S, CX - gap - 200, CY + 70, "gravity", "引力", q * n.out, size=17, color=AMBER)
        label(S, CX + gap + 200, CY + 70, "the quantum", "量子", q * n.out, size=17, color=CYAN)


def ending(S, n):
    """Back at the water: one more drop, and the question."""
    p = smooth(clamp((n.t - n.a) / 30.0))
    cam = Camera((0.2 - 0.4 * p, mix(0.55, 1.6, p), mix(1.9, 3.0, p)), (0.0, 0.0, mix(-0.1, -0.5, p)), mix(32, 42, p))
    S.water(cam, drops_to_sources(cues.ENDING, n.t, amp=0.045), n.t, tiles=0.22, caustic=0.004, extent=9.0, drop=falling(cues.ENDING, n.t), **DUSK)


def credit(S, n):
    ending(S, n)
    a = ease((n.u - 0.3) / 1.4)
    S.gradient(0, H, (0, 0, 0), 0.3, 0.1)
    S.text(CX, CY - 60, "How the World Works", 84, "title", IVORY, a, shadow=0.6)
    S.text(CX, CY + 22, "万  物  之  理", 40, "hanlight", AMBER, a, spacing=0.1, shadow=0.6)
    S.text(CX, CY + 100, "UIO  ·  CLAUDE", 22, "sans", IVORY, a * 0.85, spacing=0.3, shadow=0.6)
