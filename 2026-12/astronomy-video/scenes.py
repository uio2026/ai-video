"""One function per kind of shot. Each draws one frame: scene(S, n, **options), where n knows the time."""

import math
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

os.chdir(Path(__file__).resolve().parent)
import sky
from engine import BLUE, DIMGOLD, GOLD, IVORY, RED, H, W, clamp, ease, mix, smooth
from timeline import when

CX, CY = W / 2, H / 2
DEG = math.pi / 180
LAT = 38 * DEG  # the observer of the horizon scenes


class Now:
    def __init__(self, t, a, b):
        self.t, self.a, self.b = t, a, b

    @property
    def u(self):
        return self.t - self.a

    @property
    def p(self):
        return clamp((self.t - self.a) / max(1e-6, self.b - self.a))

    def since(self, spot, shift=0.0):
        return self.t - when(spot, shift)

    def ramp(self, spot, length=1.0, shift=0.0):
        return ease(self.since(spot, shift) / length)

    def fade(self, spot, length=0.8, shift=0.0):
        return 1 - self.ramp(spot, length, shift)


def lerp2(a, b, t):
    return (mix(a[0], b[0], t), mix(a[1], b[1], t))


# ------------------------------------------------------------------ common pieces


def label(S, x, y, en, zh=None, alpha=1.0, anchor="m", size=21, color=GOLD, zcolor=IVORY):
    """A small letter-spaced label, English capitals over Chinese; kept inside the frame."""
    if alpha <= 0:
        return
    width = len(en) * size * 0.86 + 20
    if anchor == "l" and x + width > W - 60:
        x, anchor = x - 60, "r"
    if anchor == "r" and x - width < 60:
        x, anchor = 60, "l"
    S.text(x, y, en.upper(), size, "sans", color, alpha, anchor, spacing=0.16, shadow=0.6)
    if zh:
        S.text(x, y + size * 1.5, zh, round(size * 0.95), "hansans", zcolor, alpha * 0.85, anchor, spacing=0.12, shadow=0.6)


def big(S, x, y, en, zh=None, alpha=1.0, anchor="m", size=64):
    S.text(x, y, en, size, "title", IVORY, alpha, anchor, shadow=0.5)
    if zh:
        S.text(x, y + size * 0.95, zh, round(size * 0.5), "hanlight", GOLD, alpha, anchor, spacing=0.25, shadow=0.5)


def photo(S, name, n, z0=1.0, z1=1.08, f0=(0.5, 0.5), f1=None, alpha=1.0, **kw):
    """A slow, eased camera move over a picture for the length of the shot."""
    p = smooth(n.p * 0.9 + 0.05)
    S.cover(name, lerp2(f0, f1 or f0, p), mix(z0, z1, p), alpha, **kw)


def portrait(S, name, x, y, h, alpha=1.0, en=None, zh=None, years=None, drift=0.0):
    """A framed portrait with its name beneath."""
    if alpha <= 0:
        return
    tw, th = S.size(name)
    w = h * tw / th
    S.rect(x - w / 2 - 14, y - h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14, (0, 0, 0), 0.55 * alpha)
    S.image(name, x, y, height=h, alpha=alpha, uv=(0, drift * 0.02, 1, 1 - drift * 0.02), exposure=0.95)
    S.lines([[(x - w / 2 - 8, y - h / 2 - 8), (x + w / 2 + 8, y - h / 2 - 8), (x + w / 2 + 8, y + h / 2 + 8), (x - w / 2 - 8, y + h / 2 + 8)]],
            GOLD, 1.2, 0.7 * alpha, closed=True)
    if en:
        S.text(x, y + h / 2 + 52, en, 36, "serif", IVORY, alpha, shadow=0.6)
        if zh:
            S.text(x, y + h / 2 + 96, zh, 24, "han", GOLD, alpha * 0.9, spacing=0.2)
        if years:
            S.text(x, y + h / 2 + 132, years, 19, "sans", DIMGOLD, alpha * 0.9, spacing=0.2)


def rot(axis, a):
    c, s = math.cos(a), math.sin(a)
    if axis == "x":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == "y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def body(tilt=0.0, spin=0.0, lean=0.0, turn=0.0):
    """Body-to-camera rotation for a globe facing us: spin about its pole, then tilt towards us, lean sideways, turn."""
    return rot("y", turn) @ rot("z", lean) @ rot("x", tilt) @ rot("y", spin)


def sky_view(ra_h, dec, rollang=0.0):
    v = sky.look(sky.radec(ra_h, dec), [0, 0, 1] if abs(dec) < 80 else [1, 0, 0])
    return sky.roll(v, rollang)


def ridge_line(S, view, fov, lat, lst, seed=3, height=1.0):
    """The projected skyline: low hills along the horizon, a little above altitude zero."""
    az = np.linspace(-math.pi, math.pi, 1441)
    rng = np.random.default_rng(seed)
    h = np.zeros_like(az)
    for k, amp in ((2, 1.6), (5, 1.0), (11, 0.6), (23, 0.35), (47, 0.18), (97, 0.08)):
        h += amp * np.sin(k * az + rng.uniform(0, 6.3)) * height
    alt = (1.3 + h) * DEG
    zen, north, east = sky.horizon(lat, lst)
    dirs = (np.cos(alt)[:, None] * (np.cos(az)[:, None] * north + np.sin(az)[:, None] * east) + np.sin(alt)[:, None] * zen)
    xy = S.project(view, fov, dirs)
    ok = ~np.isnan(xy).any(1) & (xy[:, 0] > -400) & (xy[:, 0] < W + 400)
    xy = xy[ok]
    return xy[np.argsort(xy[:, 0])]


def card(S, n, numeral, en, zh, ra, dec, spin=0.0):
    """A chapter card: the sky drifting behind a numeral and the chapter's name."""
    v = sky.roll(sky_view(ra + 0.004 * n.u, dec), spin + 0.012 * n.u)
    S.sky(v, math.radians(64 - 3 * n.p), gain=0.62, mlim=7.6, t=n.t)
    S.gradient(0, H, (0, 0, 0), 0.25, 0.25)
    k = ease((n.u - 0.3) / 1.2)
    out = 1 - ease((n.t - n.b + 0.2) / 0.9)
    a = k * out
    S.text(CX, CY - 120, numeral, 40, "serif", GOLD, a, spacing=0.3)
    w = 160 * ease(n.u / 1.6)
    S.line([(CX - w, CY - 78), (CX + w, CY - 78)], GOLD, 1.2, 0.8 * a)
    S.text(CX, CY + 2, en, 104, "title", IVORY, a, shadow=0.4)
    S.text(CX, CY + 104, zh, 50, "hanlight", GOLD, a, spacing=0.35, shadow=0.4)


# ------------------------------------------------------------------ opening


def opening(S, n):
    """The Milky Way over ALMA, brightening as the eyes adapt."""
    eye = mix(0.3, 1.0, smooth(n.since("o_dark|1", -1.0) / 6.0))
    p = smooth(n.p)
    S.cover("alma_mw", (0.42, mix(0.62, 0.5, p)), mix(1.22, 1.08, p), 1.0, exposure=eye, gamma=mix(1.5, 1.0, eye))


def stargazer(S, n):
    photo(S, "stargazer2", n, 1.15, 1.02, (0.5, 0.62), (0.5, 0.55))


def cliffs_reveal(S, n):
    photo(S, "cliffs", n, 2.4, 1.0, (0.62, 0.42), (0.5, 0.5))


def title(S, n):
    p = smooth(n.p)
    S.cover("cliffs", (0.5, 0.5), mix(1.0, 1.06, p), 1.0, exposure=mix(1.0, 0.55, ease(n.u / 2.5)))
    S.gradient(0, H, (0, 0, 0), 0.15, 0.55)
    a = ease((n.u - 0.6) / 1.6) * (1 - ease((n.t - n.b + 0.1) / 0.8))
    S.text(CX, CY - 40, "Looking Up", 150, "title", IVORY, a, spacing=0.04, shadow=0.6)
    S.text(CX, CY + 80, "仰  望  星  空", 60, "hanlight", GOLD, a, spacing=0.1, shadow=0.6)
    b = ease((n.u - 2.0) / 1.4) * (1 - ease((n.t - n.b + 0.1) / 0.8))
    S.line([(CX - 210, CY + 150), (CX + 210, CY + 150)], GOLD, 1.0, 0.6 * b)
    S.text(CX, CY + 190, "AN INTRODUCTION TO ASTRONOMY  ·  天文学入门", 22, "sans", IVORY, b * 0.9, spacing=0.22)


def journey(S, n):
    """Four windows open outward: planets, stars, galaxies, the universe."""
    S.sky(sky_view(19.5, 30), math.radians(70 - 6 * n.p), gain=0.45, mlim=7.0, t=n.t)
    S.gradient(0, H, (0, 0, 0), 0.35, 0.35)
    items = [("saturn", "planets", "行星", "t_plan|2", (0.52, 0.5), 1.25), ("sun_aia", "stars", "恒星", "t_plan|2", (0.5, 0.5), 1.05),
             ("andromeda", "galaxies", "星系", "t_plan|2", (0.5, 0.52), 4.2), ("deep", "the universe", "宇宙", "t_plan|3", (0.5, 0.5), 1.6)]
    for i, (name, en, zh, spot, focus, zoom) in enumerate(items):
        x = 300 + i * 440
        a = n.ramp(spot, 0.9, 0.0 + (i % 3) * 0.75 if i < 3 else 0.2) * (1 - ease((n.t - n.b + 0.1) / 0.7))
        if a <= 0:
            continue
        r = 175
        S.cover(name, focus, zoom * (1.0 + 0.03 * n.u), a, box=(x - r, CY - 40 - r, x + r, CY - 40 + r), clip=(x, CY - 40, r))
        S.circle(x, CY - 40, r + 10, GOLD, 1.0, 0.5 * a)
        label(S, x, CY + 190, en, zh, a, size=22)


# ------------------------------------------------------------------ 1 the turning sky


def turning(S, n, look_az=180, alt=24, fov=150, hours=7.0, labels=True):
    lst = (2.5 + hours * n.p) * 15 * DEG
    zen, north, east = sky.horizon(LAT, lst)
    f = sky.altaz(LAT, lst, look_az * DEG, alt * DEG)
    v = sky.look(f, zen)
    fv = math.radians(fov)
    S.sky(v, fv, gain=0.75, up=zen, mlim=7.2, t=n.t)
    ridge = ridge_line(S, v, fv, LAT, lst)
    S.ground(ridge)
    if labels:
        for az, en, zh in ((90, "East", "东"), (180, "South", "南"), (270, "West", "西")):
            p = S.project(v, fv, [sky.altaz(LAT, lst, az * DEG, -4 * DEG)])[0]
            if not np.isnan(p).any() and 0 < p[0] < W:
                label(S, p[0], min(p[1], 1000), en, zh, 0.8 * ease(n.u / 1.5), size=18)


def earth_axis(S, n):
    """The Earth turning under its axis, which points at the celestial pole."""
    S.sky(sky_view(14, 60, 0.3), math.radians(70), gain=0.35, mlim=6.8)
    spin = n.u * 0.35
    tilt = 0.32
    B = body(tilt=tilt, spin=spin, lean=-0.18)
    r = 300
    cx, cy = CX, CY + 120
    S.sphere("tex_earth", cx, cy, r, B, (0.75, 0.35, 0.55), atmos=(0.35, 0.6, 1.0), thick=0.025, night="tex_night", clouds="tex_clouds", cloud_turn=0.02 * n.u)
    pole = B @ np.array([0, 1, 0])
    a = n.ramp("s_earth|1", 1.2)
    top = (cx + pole[0] * r * 2.6, cy - pole[1] * r * 2.6)
    S.line([(cx + pole[0] * r * 1.02, cy - pole[1] * r * 1.02), top], GOLD, 1.6, 0.85 * a, dash=(10, 8))
    S.line([(cx - pole[0] * r * 1.02, cy + pole[1] * r * 1.02), (cx - pole[0] * r * 1.35, cy + pole[1] * r * 1.35)], GOLD, 1.6, 0.6 * a, dash=(10, 8))
    # the turning arrow
    b = n.ramp("s_earth|1", 1.0, 0.8)
    ang = np.linspace(-0.4 * math.pi, 1.1 * math.pi, 60) + n.u * 0.6
    ex, ey = r * 1.18, r * 0.30
    c = np.array([cx, cy - r * 0.35])
    pts = np.stack([c[0] + ex * np.cos(ang), c[1] + ey * np.sin(ang) * 0.6], 1)
    S.line(pts, IVORY, 1.4, 0.35 * b)
    k = n.ramp("s_earth|2", 1.2)
    S.glow(top[0], top[1] - 30, 60, GOLD, 0.5 * k)
    S.circle(top[0], top[1] - 30, 18, GOLD, 1.3, 0.8 * k)
    label(S, top[0] + 40, top[1] - 30, "north celestial pole", "北天极", k, anchor="l")


def trails(S, n):
    """Looking north: the sky turns about Polaris and every star leaves an arc."""
    lst0 = 1.0 * 15 * DEG
    zen, north, east = sky.horizon(LAT, lst0)
    pol = sky.star("Polaris")[0]
    f = sky.altaz(LAT, lst0, 0, (LAT / DEG + 4) * DEG)
    v = sky.look(f, zen)
    fv = math.radians(100)
    sweep = 1.6 * ease(n.since("s_polaris|1", -0.6) / (n.b - when("s_polaris|1") + 0.6))  # hours of trail
    steps = 1 + int(110 * sweep / 1.6)
    S.sky(v, fv, gain=0.55, up=zen, mlim=6.6, stars=False)
    for k in range(steps):
        dt = sweep * k / max(1, steps - 1)
        ang = -dt * 15 * DEG
        R = rotation_about(pol, ang)
        vk = v @ R
        S.sky(vk, fv, gain=0.0, up=zen, mlim=6.4 if k else 7.0, star_gain=(0.9 if k == 0 else 0.22 + 0.1 * (k == steps - 1)), pano=False, star_scale=0.8 if k else 1.0)
    p = S.project(v, fv, [pol])[0]
    ridge = ridge_line(S, v, fv, LAT, lst0, seed=8)
    S.ground(ridge)
    a = ease(n.u / 1.5)
    S.circle(p[0], p[1], 26, GOLD, 1.2, 0.8 * a)
    label(S, p[0] + 44, p[1] - 8, "Polaris", "北极星", a, anchor="l")


def rotation_about(axis, ang):
    k = np.asarray(axis, "f8")
    k = k / np.linalg.norm(k)
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K


class Cam3:
    """A perspective camera for diagrams in three dimensions."""

    def __init__(self, eye, target, up=(0, 0, 1), fov=40):
        self.eye = np.asarray(eye, "f8")
        self.rot = sky.look(np.asarray(target, "f8") - self.eye, up)
        self.f = (H / 2) / math.tan(math.radians(fov) / 2)

    def __call__(self, pts):
        p = (np.asarray(pts, "f8") - self.eye) @ self.rot.T
        z = p[..., 2]
        xy = np.stack([CX + p[..., 0] / z * self.f, CY + p[..., 1] / z * self.f], -1)
        xy[z < 0.05] = np.nan
        return xy, z

    def shader(self):
        """World-to-sphere-shader rotation (x right, y up, z towards the viewer)."""
        return np.diag([1, -1, -1]) @ self.rot

    def radius(self, r, z):
        return r * self.f / z


def orbit_cam(n, dist=6.0, el=0.35, az0=0.4, speed=0.05, target=(0, 0, 0), fov=40):
    az = az0 + speed * n.u
    eye = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)]) * dist + np.asarray(target)
    return Cam3(eye, target, (0, 0, 1), fov)


def circle3(r, n=180, z=0.0, tilt=None):
    a = np.linspace(0, 2 * math.pi, n + 1)
    pts = np.stack([r * np.cos(a), r * np.sin(a), np.full_like(a, z)], 1)
    return pts if tilt is None else pts @ tilt.T


def celestial_sphere(S, n):
    """The stars on a sphere around the Earth, with a grid of right ascension and declination."""
    cam = orbit_cam(n, dist=5.2, el=0.42, az0=-0.9, speed=0.06, fov=46)
    R = 1.6
    # sphere grid: declination circles and hour circles
    a = ease(n.u / 1.5)
    lines_back, lines_front = [], []
    for dec in range(-60, 90, 30):
        r = R * math.cos(math.radians(dec))
        lines_back.append(circle3(r, 200, R * math.sin(math.radians(dec))))
    for h in range(12):
        ang = h * math.pi / 12
        t = np.linspace(0, 2 * math.pi, 201)
        lines_back.append(np.stack([R * np.cos(t) * math.cos(ang), R * np.cos(t) * math.sin(ang), R * np.sin(t)], 1))
    # draw the far half dim, near half bright
    for pts in lines_back:
        xy, z = cam(pts)
        near = z < np.linalg.norm(cam.eye)
        far_xy, near_xy = xy.copy(), xy.copy()
        far_xy[near] = np.nan
        near_xy[~near] = np.nan
        S.lines([far_xy], DIMGOLD, 1.0, 0.35 * a)
        S.lines([near_xy], GOLD, 1.2, 0.55 * a)
    eq_xy, _ = cam(circle3(R, 240))
    S.lines([eq_xy], GOLD, 2.0, 0.8 * a)
    # stars on the sphere
    cat = sky.catalogue(5.2)
    xy, z = cam(cat[:, :3] * R)
    near = z < np.linalg.norm(cam.eye)
    br = np.power(10, -0.4 * (cat[:, 3] - 1)) ** 0.55 * np.where(near, 1.0, 0.45)
    S.points(xy, cat[:, 4:7], 3 + 7 * np.clip(br, 0, 2) ** 0.6, br * 1.3, a)
    # the Earth at the centre
    ex, ez = cam(np.zeros((1, 3)))
    rr = cam.radius(0.42, ez[0])
    spin = n.u * 0.3
    B = cam.shader() @ rot("x", math.pi / 2) @ rot("y", spin)
    S.sphere("tex_earth", ex[0, 0], ex[0, 1], rr, B, cam.shader() @ np.array([0.6, -0.8, 0.3]), atmos=(0.35, 0.6, 1.0), thick=0.03, clouds="tex_clouds")
    axis_xy, _ = cam(np.array([[0, 0, 0.5], [0, 0, R * 1.25]]))
    S.line(axis_xy, IVORY, 1.2, 0.6 * a, dash=(8, 7))
    # Betelgeuse's address
    b = n.ramp("s_sphere|1", 1.0)
    bet = sky.star("Betelgeuse")[0] * R
    pxy, _ = cam(bet[None])
    S.glow(pxy[0, 0], pxy[0, 1], 30, (1.0, 0.6, 0.3), 0.9 * b)
    S.circle(pxy[0, 0], pxy[0, 1], 16, GOLD, 1.4, b)
    ra = math.atan2(bet[1], bet[0])
    t = np.linspace(0, math.asin(bet[2] / R), 30)
    arc, _ = cam(np.stack([R * np.cos(t) * math.cos(ra), R * np.cos(t) * math.sin(ra), R * np.sin(t)], 1))
    S.line(arc, IVORY, 1.6, 0.8 * b)
    t2 = np.linspace(0, ra, 40)
    arc2, _ = cam(np.stack([R * np.cos(t2), R * np.sin(t2), np.zeros_like(t2)], 1))
    S.line(arc2, IVORY, 1.6, 0.8 * b)
    label(S, pxy[0, 0] + 30, pxy[0, 1] - 46, "Betelgeuse  RA 5h 55m  Dec +7° 24′", "参宿四  赤经 5时55分  赤纬 +7°24′", b, anchor="l", size=19)
    c = n.ramp("s_sphere|2", 1.0)
    label(S, 120, 120, "right ascension  ·  declination", "赤经  ·  赤纬", c, anchor="l", size=22)


def orion_sky(S, n, fov0=56, fov1=56, focus=(5.55, 2.0), all_figures=False):
    """Orion and its neighbours, with the stick figures drawn in."""
    zoom_out = n.ramp("s_const|1", 2.5, -0.3) * (1 - n.ramp("s_const|2", 2.2, -0.3))
    fv = math.radians(mix(52, 120, zoom_out))
    v = sky_view(mix(focus[0], 5.2, zoom_out), mix(focus[1], 12, zoom_out), 0.0)
    S.sky(v, fv, gain=0.55, mlim=7.4, t=n.t)
    figs = sky.figures()
    a = ease(n.u / 2.0)
    others = [S.project(v, fv, st) for k, f in figs.items() if k != "Ori" for st in f]
    S.lines([shorten(o) for o in others], GOLD, 1.1, 0.45 * zoom_out)
    ori = [S.project(v, fv, st) for st in figs["Ori"]]
    grow = ease(n.u / 3.0)
    S.lines([shorten(partial(o, grow)) for o in ori], GOLD, 1.6, 0.85 * a)
    lab = 1 - zoom_out
    big(S, 1380, 640, "Orion", "猎户座", lab * n.ramp("s_const|2", 1.2), size=64)
    b = zoom_out
    S.text(CX, 140, "88", 120, "title", IVORY, b)
    label(S, CX, 230, "constellations", "个星座", b, size=22)


def partial(pts, f):
    pts = np.asarray(pts)
    if f >= 1:
        return pts
    k = max(2, int(len(pts) * f + 1))
    return pts[:k]


def shorten(pts, gap=9.0):
    """Leave a little space around each star where a stick figure meets it."""
    pts = np.asarray(pts, "f8")
    out = []
    for a, b in zip(pts, pts[1:]):
        if np.isnan(a).any() or np.isnan(b).any():
            continue
        d = b - a
        L = np.hypot(*d)
        if L < 2 * gap + 2:
            continue
        u = d / L
        out += [a + u * gap, b - u * gap, (np.nan, np.nan)]
    return np.array(out) if out else np.zeros((0, 2))


def orion_depth(S, n):
    """Orion's stars pulled out to their true distances."""
    names = ["Betelgeuse", "Rigel", "Bellatrix", "Alnilam", "Alnitak", "Mintaka", "Saiph"]
    stars = [sky.star(x) for x in names]
    swing = ease(n.since("s_depth|1", -0.5) / 5.0)
    centre = sky.radec(5.6, 0)
    # the camera starts at the Earth looking at Orion and swings round to look from the side
    side = np.cross(centre, [0, 0, 1])
    side /= np.linalg.norm(side)
    target = centre * 220
    eye0 = np.zeros(3)
    eye1 = target + side * (900 + 25 * n.u) + np.array([0, 0, 160 + 6 * n.u])  # keeps drifting once round
    eye = eye0 * (1 - swing) + eye1 * swing
    look_at = target * (1 - swing) + (centre * 420) * swing
    cam = Cam3(eye + 1e-3, look_at, (0, 0, 1), mix(42, 50, swing))
    S.sky(cam.rot, math.radians(60), gain=0.25 * (1 - 0.6 * swing), mlim=6.5 * (1 - 0.4 * swing) + 1, star_gain=1 - 0.7 * swing)
    pos = np.array([d * s[1][3] * 3.2616 for d, s in zip([x[0] for x in stars], stars)])
    xy, z = cam(pos)
    earth, _ = cam(np.zeros((1, 3)))
    a = ease(n.u / 1.0)
    figs = [cam(s * 3.2616 * 0)[0] for s in []]
    # sight lines from the Earth
    for p in xy:
        S.line([earth[0], p], IVORY, 1.0, 0.25 * swing * a, dash=(6, 8))
    # figure lines between the real positions (belt and body)
    pairs = [(0, 3), (2, 3), (3, 1), (3, 6), (0, 2), (4, 3), (3, 5)]
    S.lines([np.array([xy[i], xy[j]]) for i, j in pairs], GOLD, 1.2, 0.55 * a * (1 - 0.6 * swing))
    for (d, rec), p, zz in zip(stars, xy, z):
        col = sky.bv_rgb(rec[6])
        S.points(p[None], col[None], 26, 2.2, a)
        S.glow(p[0], p[1], 26, tuple(col), 0.5 * a)
    for i, ly, zh in ((0, 550, "参宿四  约550光年"), (1, 860, "参宿七  约860光年")):
        k = n.ramp("s_depth|%d" % (i + 1), 1.0)
        p = xy[i]
        label(S, p[0] + 30, p[1] - 40, f"{stars[i][1][0]}  ·  about {ly} light-years", zh, k, anchor="l", size=19)
    S.glow(earth[0, 0], earth[0, 1], 14, BLUE, swing)
    label(S, earth[0, 0], earth[0, 1] + 40, "Earth", "地球", swing * n.ramp("s_depth|3", 1.0))


ZODIAC = [("Pisces", "双鱼"), ("Aries", "白羊"), ("Taurus", "金牛"), ("Gemini", "双子"), ("Cancer", "巨蟹"), ("Leo", "狮子"),
          ("Virgo", "室女"), ("Libra", "天秤"), ("Scorpius", "天蝎"), ("Sagittarius", "人马"), ("Capricornus", "摩羯"), ("Aquarius", "宝瓶")]


def year_orbit(S, n):
    """The Earth around the Sun; the night side faces a different part of the zodiac; the Sun slides along the ecliptic."""
    cam = Cam3((0, -5.6, 6.2), (0, 0.4, 0), (0, 0, 1), 50)
    years = n.u / 9.0
    a = ease((n.u + 0.8) / 1.2)
    # zodiac ring
    R = 3.4
    ring, _ = cam(circle3(R, 240))
    S.line(ring, DIMGOLD, 1.0, 0.6 * a)
    for i, (en, zh) in enumerate(ZODIAC):
        ang = (i * 30 + 15 - 15) * DEG
        p, _ = cam(np.array([[R * 1.12 * math.cos(ang), R * 1.12 * math.sin(ang), 0]]))
        S.text(p[0, 0], p[0, 1], en, 22, "italic", IVORY, 0.55 * a)
        S.text(p[0, 0], p[0, 1] + 26, zh, 17, "hansans", GOLD, 0.45 * a)
        tick, _ = cam(np.array([[R * math.cos(ang - 15 * DEG), R * math.sin(ang - 15 * DEG), 0], [R * 1.04 * math.cos(ang - 15 * DEG), R * 1.04 * math.sin(ang - 15 * DEG), 0]]))
        S.line(tick, DIMGOLD, 1.0, 0.6 * a)
    orbit, _ = cam(circle3(1.6, 200))
    S.line(orbit, GOLD, 1.2, 0.7 * a)
    sun, sz = cam(np.zeros((1, 3)))
    S.glow(sun[0, 0], sun[0, 1], 90, (1.0, 0.75, 0.4), 0.9 * a)
    S.sphere("tex_sun", sun[0, 0], sun[0, 1], cam.radius(0.32, sz[0]), cam.shader(), (0, 0, 1), emissive=True, atmos=(1.0, 0.6, 0.25), thick=0.08, exposure=1.2, alpha=a)
    ang = 2 * math.pi * (years + 0.15)
    e = np.array([1.6 * math.cos(ang), 1.6 * math.sin(ang), 0])
    exy, ez = cam(e[None])
    rr = cam.radius(0.13, ez[0])
    to_sun = cam.shader() @ (-e / np.linalg.norm(e))
    S.sphere("tex_earth", exy[0, 0], exy[0, 1], rr, cam.shader() @ rot("x", math.pi / 2) @ rot("y", n.u * 3), to_sun, atmos=(0.35, 0.6, 1.0), thick=0.04, alpha=a)
    # night side looks outward
    b = n.ramp("s_year", 1.0, 1.0)
    out = e / np.linalg.norm(e)
    tip, _ = cam((e + out * 1.45)[None])
    S.line([exy[0], tip[0]], IVORY, 1.6, 0.7 * b, dash=(9, 7))
    S.glow(tip[0, 0], tip[0, 1], 40, IVORY, 0.25 * b)
    # the Sun's apparent place on the ecliptic, opposite the night side
    c = n.ramp("s_year|2", 1.0)
    back, _ = cam((-out * R)[None])
    S.line([exy[0], back[0]], GOLD, 1.4, 0.7 * c, dash=(4, 6))
    S.glow(back[0, 0], back[0, 1], 46, (1.0, 0.8, 0.45), 0.8 * c)
    S.circle(back[0, 0], back[0, 1], 14, GOLD, 1.6, c)
    trail = np.array([-(np.array([math.cos(x), math.sin(x), 0])) * R for x in np.linspace(ang - 1.6, ang, 50)])
    txy, _ = cam(trail)
    S.line(txy, GOLD, 3.0, 0.5 * c)
    label(S, 130, 120, "the ecliptic", "黄道", c, anchor="l", size=24)


def mars_loop(S, n):
    """Mars against the stars of Taurus and Gemini, 2022–23: it stops, loops backwards and carries on."""
    y0, y1 = 22.70, 23.20  # years after 2000: from September 2022 to March 2023
    yy = mix(y0, y1, ease(n.since("s_wander|2", -1.0) / 8.0) * 0.98 + 0.02 * n.p)
    path = sky.seen_from_earth("mars", np.linspace(y0, yy, 300))
    full = sky.seen_from_earth("mars", np.linspace(y0, y1, 400))
    mid = full.mean(0)
    mid /= np.linalg.norm(mid)
    v = sky.look(mid, [0, 0, 1])
    fv = math.radians(62)
    S.sky(v, fv, gain=0.55, mlim=7.4, t=n.t)
    figs = sky.figures()
    lines = [S.project(v, fv, st) for k in ("Tau", "Gem", "Ori", "Aur", "Ari") for st in figs[k]]
    S.lines([shorten(o) for o in lines], GOLD, 1.0, 0.35)
    xy = S.project(v, fv, path)
    a = n.ramp("s_wander|2", 1.0, -1.0)
    S.line(xy, (1.0, 0.45, 0.32), 2.2, 0.85 * a)
    head = xy[-1]
    S.glow(head[0], head[1], 30, (1.0, 0.4, 0.25), 0.8)
    S.points(head[None], [(1.0, 0.55, 0.4)], 22, 2.5)
    label(S, head[0] + 30, head[1] - 30, "Mars", "火星", ease(n.u / 1.5), anchor="l")
    # dates along the path
    for when_y, text in ((22.80, "Oct 2022"), (23.03, "Jan 2023")):
        if yy > when_y:
            p = S.project(v, fv, sky.seen_from_earth("mars", np.array([when_y])))[0]
            S.text(p[0], p[1] + 34, text, 17, "sans", IVORY, 0.6 * ease((yy - when_y) * 12), spacing=0.12)
    big(S, 140, 140, "planētai", "漫游者", n.ramp("s_wander|1", 1.0) * n.fade("s_wander|2", 1.0, 1.5), anchor="l", size=54)


def moon_phases(S, n):
    """The Moon lit from one side as it goes round: crescent, quarter, gibbous, full."""
    S.sky(sky_view(12, -20), math.radians(70), gain=0.25, mlim=6.5)
    phase = (mix(0.15, 1.85, smooth(n.since("s_moon|2", -1.5) / 11.0)) + 0.012 * n.u) * math.pi
    sun = np.array([math.sin(phase), 0.05, -math.cos(phase)])
    B = body(tilt=0.1, spin=math.pi + 0.01 * n.u, lean=0.1 + 0.004 * n.u)
    S.sphere("tex_moon", CX - 160, CY - 20, 330 + 2.5 * n.u, B, sun, ambient=0.012, limb=0.15, exposure=1.05)
    # inset: the orbit seen from above
    ox, oy, r = 1560, 330, 140
    a = ease(n.u / 1.2)
    S.circle(ox, oy, r, GOLD, 1.0, 0.5 * a)
    S.disc(ox, oy, 12, BLUE, 0.9 * a)
    for k in range(8):
        y = oy - 170 + k * 48
        S.line([(1850, y), (1790, y)], (1.0, 0.85, 0.55), 1.2, 0.35 * a)
    label(S, 1820, oy - 210, "sunlight", "阳光", a, size=16)
    mx, my = ox - r * math.cos(phase), oy - r * math.sin(phase)
    S.disc(mx, my, 10, (0.85, 0.85, 0.85), a)
    S.disc(mx - 5, my, 10, (0.08, 0.08, 0.1), a * 0.85) if False else None
    S.text(ox, oy + r + 60, "29.5 days", 30, "title", IVORY, n.ramp("s_moon|3", 1.0))
    S.text(ox, oy + r + 98, "二十九天半", 20, "han", GOLD, n.ramp("s_moon|3", 1.0), spacing=0.2)


# ------------------------------------------------------------------ 2 finding our place


def diagram_backdrop(S, n, ra=10.5, dec=12):
    S.sky(sky_view(ra, dec, 0.2 + 0.01 * n.u), math.radians(80), gain=0.38, mlim=6.5, star_gain=0.7)


def ptolemy(S, n):
    diagram_backdrop(S, n)
    cx, cy = CX + 60, CY - 10
    a = ease(n.u / 1.2)
    S.disc(cx, cy, 16, BLUE, a)
    S.glow(cx, cy, 30, BLUE, 0.5 * a)
    R, r = 300, 110
    S.circle(cx, cy, R, DIMGOLD, 1.0, 0.6 * a, dash=(6, 6))
    t = np.linspace(0, max(0.01, n.u - 0.5), 600) * 0.9
    big_ang = t * 0.5
    small_ang = t * 3.5
    pts = np.stack([cx + R * np.cos(big_ang) + r * np.cos(small_ang), cy - R * np.sin(big_ang) - r * np.sin(small_ang)], 1)
    S.line(pts, (1.0, 0.5, 0.35), 2.0, 0.8 * a)
    tt = t[-1]
    c = (cx + R * math.cos(tt * 0.5), cy - R * math.sin(tt * 0.5))
    S.circle(c[0], c[1], r, GOLD, 1.0, 0.7 * a)
    S.line([(cx, cy), c], GOLD, 1.0, 0.4 * a)
    S.line([c, pts[-1]], GOLD, 1.0, 0.6 * a)
    S.glow(pts[-1][0], pts[-1][1], 24, RED, 0.8 * a)
    S.disc(pts[-1][0], pts[-1][1], 7, (1.0, 0.5, 0.35), a)
    label(S, cx, cy + 46, "Earth", "地球", a, size=17)
    k = n.ramp("p_ptolemy|1", 1.0)
    big(S, 150, 150, "Ptolemy", "托勒密", k, anchor="l", size=56)
    S.text(152, 262, "ALEXANDRIA, ABOUT 150 CE", 18, "sans", DIMGOLD, k, "l", spacing=0.2)
    label(S, c[0] + r + 20, c[1], "epicycle", "本轮", k * 0.9, anchor="l", size=16)


def copernicus(S, n):
    diagram_backdrop(S, n, 3, 15)
    a = n.ramp("p_copernicus", 1.0, -0.6)
    out = 1 - n.ramp("p_copernicus|1", 1.0, -0.2)
    portrait(S, "copernicus", 560, CY - 40, 560, a * out, "Nicolaus Copernicus", "哥白尼", "1473 – 1543")
    S.text(1300, CY - 60, "De revolutionibus", 64, "italic", IVORY, a * out)
    S.text(1300, CY + 10, "orbium coelestium  ·  1543", 30, "italic", GOLD, a * out)
    b = n.ramp("p_copernicus|1", 1.2)
    if b <= 0:
        return
    sx, sy = 700, CY - 20
    S.glow(sx, sy, 70, (1.0, 0.8, 0.45), b)
    S.disc(sx, sy, 16, (1.0, 0.9, 0.6), b)
    yrs = 0.0 + 1.35 * ease((n.t - when("p_copernicus|1")) / (n.b - when("p_copernicus|1")))
    re, rm = 150, 230
    starline = 1480
    S.line([(starline, 120), (starline, 940)], DIMGOLD, 1.0, 0.6 * b, dash=(3, 7))
    label(S, starline + 20, 110, "distant stars", "遥远的恒星", b, anchor="l", size=16)
    S.circle(sx, sy, re, BLUE, 1.0, 0.5 * b)
    S.circle(sx, sy, rm, (1.0, 0.5, 0.35), 1.0, 0.5 * b)
    hist = []
    for k, y in enumerate(np.linspace(0, yrs, 26)):
        ae = 2 * math.pi * y - 0.9
        am = 2 * math.pi * y / 1.88 - 0.55
        e = np.array([sx + re * math.cos(ae), sy - re * math.sin(ae)])
        m = np.array([sx + rm * math.cos(am), sy - rm * math.sin(am)])
        d = m - e
        if d[0] <= 0:
            continue
        s = (starline - e[0]) / d[0]
        hit = e + d * s
        hist.append((e, m, hit, k))
    for e, m, hit, k in hist:
        last = k == len(hist) - 1
        S.line([e, hit], IVORY, 1.0, (0.7 if last else 0.12) * b)
    if hist:
        S.line([h[2] for h in hist], (1.0, 0.5, 0.35), 2.0, 0.9 * b)
        e, m, hit, _ = hist[-1]
        S.disc(*e, 8, BLUE, b)
        S.disc(*m, 7, (1.0, 0.5, 0.35), b)
        S.glow(*hit, 22, RED, b)
        label(S, e[0], e[1] + 30, "Earth", "地球", b, size=15)
        label(S, m[0], m[1] + 30, "Mars", "火星", b, size=15)


def kepler(S, n):
    diagram_backdrop(S, n, 8, 20)
    a = n.ramp("p_kepler", 1.0)
    portrait(S, "kepler", 330, CY - 60, 460, a, "Johannes Kepler", "开普勒", "1571 – 1630")
    # an ellipse with the Sun at one focus
    cx, cy, A, e = 1190, CY - 30, 470, 0.6
    B = A * math.sqrt(1 - e * e)
    fx = cx + A * e
    t = np.linspace(0, 2 * math.pi, 300)
    S.line(np.stack([cx + A * np.cos(t), cy + B * np.sin(t)], 1), GOLD, 1.4, 0.75 * a)
    S.glow(fx, cy, 60, (1.0, 0.8, 0.45), a)
    S.disc(fx, cy, 12, (1.0, 0.9, 0.6), a)
    S.disc(cx - A * e, cy, 3, DIMGOLD, 0.7 * a)

    def place(M):
        E = M
        for _ in range(10):
            E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
        return np.array([cx + A * math.cos(E), cy + B * math.sin(E)])

    period = 7.0
    M = 2 * math.pi * max(0.0, n.u - 0.5) / period
    k = n.ramp("p_kepler|2", 1.0)
    for j, M0 in enumerate((0.0, math.pi * 0.9)):
        span = 2 * math.pi * 0.09
        pts = [np.array([fx, cy])] + [place(m) for m in np.linspace(M0, M0 + span, 30)] + [np.array([fx, cy])]
        S.lines([np.array(pts)], GOLD, 1.2, 0.8 * k)
        S.disc(*np.mean(pts[1:-1], 0), 1, GOLD, 0)
        poly_fill(S, pts, GOLD, 0.22 * k)
    p = place(M)
    S.glow(*p, 22, BLUE, a)
    S.disc(*p, 9, (0.6, 0.8, 1.0), a)
    b = n.ramp("p_kepler|1", 1.0)
    label(S, fx, cy + 50, "Sun", "太阳", b, size=15)
    label(S, cx, cy - B - 40, "ellipse", "椭圆", n.ramp("p_kepler", 1.0, 1.5), size=17)
    label(S, cx, cy + B + 40, "equal areas, equal times", "相等时间，扫过相等面积", k, size=17)


def poly_fill(S, pts, color, alpha):
    """A filled fan from the first point (convex enough for orbit sectors)."""
    pts = np.asarray(pts, "f8")
    c = pts[0]
    tri = []
    for a, b in zip(pts[1:-1], pts[2:-1]):
        tri.append(np.array([c, a, b]))
    if not tri:
        return
    for t in tri:
        pass
    # draw as thick lines from the focus: a cheap fan fill
    rays = [np.array([c, q]) for q in np.linspace(pts[1], pts[-2], 1)]
    seg = np.asarray(pts[1:-1])
    fan = []
    for q in np.linspace(0, len(seg) - 1, 160):
        i = int(q)
        f = q - i
        r = seg[i] * (1 - f) + seg[min(i + 1, len(seg) - 1)] * f
        fan.append(np.array([c, r]))
    S.lines(fan, color, 2.5, alpha)


def galileo(S, n):
    diagram_backdrop(S, n, 7, 22)
    a = n.ramp("p_galileo", 1.0)
    portrait(S, "galileo", 330, CY - 60, 470, a, "Galileo Galilei", "伽利略", "1564 – 1642")
    b = n.ramp("p_galileo|1", 1.0) * n.fade("p_galileo|2", 1.0, -0.2)
    if b > 0:
        tw, th = S.size("galileo_moon")
        S.image("galileo_moon", 1150, CY - 60, height=760, alpha=b, uv=(0.02, 0.02, 0.98, 0.98), exposure=0.92)
        S.text(1150, CY + 360, "Sidereus Nuncius, 1610", 26, "italic", IVORY, b)
    c = n.ramp("p_galileo|2", 1.0)
    if c > 0:
        # Galileo's notes: Jupiter and its four moons on successive nights
        nights = [(7, "Jan 7"), (8, "Jan 8"), (10, "Jan 10"), (11, "Jan 11"), (12, "Jan 12"), (13, "Jan 13")]
        periods = (1.769, 3.551, 7.155, 16.689)
        dists = (5.9, 9.4, 15.0, 26.4)
        phases = (0.3, 2.1, 4.0, 5.3)
        for i, (d, txt) in enumerate(nights):
            k = ease((n.since("p_galileo|2") - i * 0.55) / 0.6) * c
            y = 210 + i * 100
            S.text(800, y, txt, 21, "italic", IVORY, k, "r")
            S.disc(1150, y, 11, (1.0, 0.9, 0.75), k)
            for P, dd, ph in zip(periods, dists, phases):
                x = 1150 + dd * 16 * math.sin(2 * math.pi * d / P + ph)
                S.disc(x, y, 4, IVORY, k)
        S.text(1150, 860, "“stars” that circle Jupiter", 26, "italic", GOLD, n.ramp("p_galileo|3", 1.0))


def newton(S, n):
    diagram_backdrop(S, n, 16, -10)
    a = n.ramp("p_newton", 1.0)
    portrait(S, "newton", 330, CY - 60, 470, a, "Isaac Newton", "牛顿", "1643 – 1727")
    b = n.ramp("p_newton|1", 1.0)
    ex, ey, er = 1180, CY - 20, 120
    S.sphere("tex_earth", ex, ey, er, body(tilt=0.3, spin=n.u * 0.3), (0.6, 0.2, 0.75), atmos=(0.35, 0.6, 1.0), thick=0.04, clouds="tex_clouds", alpha=b)
    R = 360
    ang = 0.5 + n.u * 0.25
    S.circle(ex, ey, R, DIMGOLD, 1.0, 0.6 * b, dash=(6, 6))
    mx, my = ex + R * math.cos(ang), ey - R * math.sin(ang)
    S.sphere("tex_moon", mx, my, 34, body(spin=2.0), (ex - mx, -(ey - my), 30), alpha=b, ambient=0.03)
    # the pull towards the Earth, for the Moon and for an apple
    d = np.array([ex - mx, ey - my])
    d /= np.linalg.norm(d)
    S.line([(mx + d[0] * 45, my + d[1] * 45), (mx + d[0] * 120, my + d[1] * 120)], GOLD, 2.0, b)
    ax, ay = ex - 40, ey - er - 20 - 60 * ((n.u * 0.6) % 1.0) ** 2 * 0 + 0
    fall = (n.u * 0.5) % 1.0
    ay = ey - er - 150 + 130 * fall * fall
    S.disc(ax, ay, 9, (0.85, 0.2, 0.15), b * (1 - ease((fall - 0.9) / 0.1)))
    S.line([(ax, ay + 14), (ax, ay + 50)], GOLD, 2.0, b * 0.8)
    c = n.ramp("p_newton|2", 1.0)
    S.text(1180, 130, "F = G m₁m₂ / r²", 44, "italic", IVORY, c, shadow=0.6)


def cannon(S, n):
    """Newton's cannon on a mountain: faster and faster shots, until one never comes down."""
    S.sky(sky_view(20, 30), math.radians(70), gain=0.3, mlim=6.5)
    ex, ey, er = CX, CY + 10, 250
    S.sphere("tex_earth", ex, ey, er, body(tilt=0.4, spin=1.2 + n.u * 0.05), (0.5, 0.6, 0.6), atmos=(0.35, 0.6, 1.0), thick=0.035, clouds="tex_clouds")
    top = np.array([ex, ey - er - 26])
    S.line([(ex - 26, ey - er + 4), (ex, ey - er - 26), (ex + 26, ey - er + 4)], IVORY, 1.5, 0.8)
    speeds = [0.55, 0.75, 0.9, 1.0]
    starts = ["p_orbit", "p_orbit", "p_orbit", "p_orbit|1"]
    offs = [0.3, 1.6, 3.0, 0.0]
    for v, sp, off in zip(speeds, starts, offs):
        k = n.since(sp, off)
        if k < 0:
            continue
        # integrate an orbit in units of the Earth's radius
        pts = trajectory(v, (er + 26) / er)
        frac = clamp(k / (2.2 if v < 1 else 4.5))
        m = max(2, int(len(pts) * frac))
        xy = np.stack([ex + pts[:m, 0] * er, ey - pts[:m, 1] * er], 1)
        col = GOLD if v < 1 else (1.0, 0.9, 0.6)
        S.line(xy, col, 2.6 if v == 1 else 1.8, 0.9)
        S.disc(*xy[-1], 5, IVORY, 1.0)
    label(S, 130, 120, "Newton's cannon", "牛顿的大炮", ease(n.u / 1.0), anchor="l", size=22)


@lru_cache(None)
def trajectory(v, r0):
    """Positions from a horizontal throw at r0 with speed v (1 = circular orbit speed at r0)."""
    pos = np.array([0.0, r0])
    vel = np.array([v / math.sqrt(r0), 0.0])
    out = [pos.copy()]
    dt = 0.004
    for _ in range(12000):
        r = np.linalg.norm(pos)
        acc = -pos / r ** 3
        vel += acc * dt
        pos += vel * dt
        out.append(pos.copy())
        if np.linalg.norm(pos) < 1.0:
            break
        if len(out) > 50 and v >= 1 and math.atan2(pos[0], pos[1]) < 0 and math.atan2(out[-2][0], out[-2][1]) > 0:
            break
    return np.array(out)


# ------------------------------------------------------------------ 3 messages in light


def starlight(S, n):
    """Into the sky towards one star; its light arrives as a faint beam."""
    z = ease(n.p)
    fv = math.radians(mix(90, 32, z))
    v = sky_view(6.75, -16.7)
    S.sky(v, fv, gain=mix(0.5, 0.3, z), mlim=mix(7.0, 8.0, z), t=n.t, star_scale=mix(1.0, 1.4, z))
    p = S.project(v, fv, [sky.star("Sirius")[0]])[0]
    S.glow(p[0], p[1], mix(40, 110, z), (0.7, 0.8, 1.0), 0.45 * z)
    label(S, p[0] + 60, p[1] + 50, "Sirius", "天狼星", z * ease(n.u / 2), anchor="l", size=18)


def mirror(S, n):
    photo(S, "jwst_mirror", n, 1.05, 1.18, (0.45, 0.45), (0.55, 0.5))
    S.gradient(H - 360, H, (0, 0, 0), 0.0, 0.65)
    S.gradient(0, 420, (0, 0, 0), 0.75, 0.0)
    k = n.ramp("l_bucket|2", 1.0)
    S.text(140, 150, "6.5 m", 120, "title", IVORY, k, "l", shadow=0.6)
    label(S, 146, 240, "Webb's mirror", "韦布望远镜主镜", k, anchor="l", size=22)
    b = n.ramp("l_bucket|1", 1.0) * (1 - k)
    sizes = [("eye", "人眼", 0.007), ("Galileo", "伽利略", 0.037), ("Hubble", "哈勃", 2.4), ("Webb", "韦布", 6.5)]
    for i, (en, zh, d) in enumerate(sizes):
        x = 1240 + i * 160
        r = max(2.5, 60 * math.sqrt(d / 6.5))
        S.disc(x, 220, r, GOLD, 0.8 * b)
        label(S, x, 320, en, zh, b, size=15)


SPECTRUM_LINES = [(393.4, 1.0), (396.8, 1.0), (410.2, 0.5), (430.8, 0.7), (434.0, 0.6), (438.4, 0.4), (486.1, 0.9), (495.8, 0.3),
                  (516.7, 0.6), (517.3, 0.7), (518.4, 0.7), (527.0, 0.5), (589.0, 0.9), (589.6, 0.9), (656.3, 1.0), (686.7, 0.6), (759.4, 0.7)]


def wavelength_rgb(nm):
    """An approximate colour for each wavelength of visible light."""
    nm = np.asarray(nm, "f8")
    r = np.interp(nm, [380, 440, 490, 510, 580, 645, 780], [0.4, 0.0, 0.0, 0.0, 1.0, 1.0, 0.5])
    g = np.interp(nm, [380, 440, 490, 510, 580, 645, 780], [0.0, 0.0, 1.0, 1.0, 1.0, 0.0, 0.0])
    b = np.interp(nm, [380, 440, 490, 510, 580, 645, 780], [0.6, 1.0, 1.0, 0.0, 0.0, 0.0, 0.0])
    fade = np.interp(nm, [380, 420, 700, 780], [0.3, 1.0, 1.0, 0.3])
    return np.stack([r, g, b], -1) * fade[..., None]


@lru_cache(None)
def spectrum_texture(shift=0.0, lines=True, height=64):
    """A strip of the visible spectrum with the Sun's strongest dark lines, shifted by a fraction of the wavelength."""
    from PIL import Image

    nm = np.linspace(380, 780, 2048)
    rgb = wavelength_rgb(nm)
    if lines:
        depth = np.zeros_like(nm)
        for wl, s in SPECTRUM_LINES:
            depth = np.maximum(depth, s * np.exp(-((nm - wl * (1 + shift)) / 0.55) ** 2))
        rgb *= (1 - 0.92 * depth)[:, None]
    im = np.repeat((np.clip(rgb, 0, 1) * 255).astype("u1")[None], height, 0)
    path = Path(f"build/spectrum_{shift:+.4f}_{int(lines)}.png")
    if not path.exists():
        Image.fromarray(im).save(path)
    return str(path)


def prism(S, n):
    diagram_backdrop(S, n, 6.0, -20)
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0), 0.35)
    a = ease(n.u / 1.0)
    # the prism
    px, py, s = 640, 420, 170
    tri = np.array([(px, py - s), (px - s * 0.95, py + s * 0.7), (px + s * 0.95, py + s * 0.7), (px, py - s)])
    S.line(tri, IVORY, 1.6, 0.8 * a)
    S.line([(80, 470), (px - 70, py + 30)], (1, 1, 1), 5, (0.8 + 0.1 * math.sin(n.t * 3.0)) * a, add=True)
    S.glow(px - 70, py + 30, 30 + 4 * math.sin(n.t * 2.0), (1, 1, 1), 0.5 * a)
    # the fan of colours
    fan = []
    nm = np.linspace(390, 720, 80)
    cols = wavelength_rgb(nm)
    b = n.ramp("l_prism", 1.2, 0.6)
    for k, c in zip(np.linspace(0, 1, 80), cols):
        y_end = mix(360, 620, k)
        S.line([(px + 60, py + 40), (mix(px + 60, 1100, b), mix(py + 40, y_end, b))], tuple(c), 3.0, 0.08 + 0.15 * b, add=True)
    # the spectrum with its lines
    c = n.ramp("l_prism|1", 1.0, -0.6)
    S.image(spectrum_texture(0.0, False), 1440, 490, 640, 220, alpha=b * (1 - c))
    S.image(spectrum_texture(0.0, True), 1440, 490, 640, 220, alpha=c)
    for wl, el, zh in ((656.3, "H", "氢"), (589.3, "Na", "钠"), (517.0, "Mg", "镁"), (486.1, "H", "氢"), (393.4, "Ca", "钙")):
        x = 1440 - 320 + (wl - 380) / 400 * 640
        k = n.ramp("l_prism|2", 1.0, (656 - wl) / 300)
        S.line([(x, 610), (x, 640)], IVORY, 1.2, 0.7 * k)
        S.text(x, 668, el, 24, "serif", IVORY, k)
        S.text(x, 700, zh, 16, "hansans", GOLD, k)


def payne(S, n):
    S.cover("solar_spectrum", (0.5, 0.5), 1.12, 0.22)
    S.gradient(0, H, (0, 0, 0), 0.5, 0.5)
    a = n.ramp("l_payne", 1.0)
    portrait(S, "payne", 520, CY - 40, 470, a, "Cecilia Payne", "塞西莉亚·佩恩", "1900 – 1979")
    b = n.ramp("l_payne", 1.0, 3.0)
    parts = [("Hydrogen", "氢", 0.73, (0.95, 0.45, 0.45)), ("Helium", "氦", 0.25, (1.0, 0.85, 0.45)), ("other", "其他", 0.02, (0.7, 0.75, 0.85))]
    x0, y0, w = 1020, CY - 90, 720
    x = x0
    for en, zh, f, col in parts:
        ww = w * f * b
        S.rect(x, y0, x + ww, y0 + 48, col, 0.85 * b)
        if f > 0.1:
            S.text(x + ww / 2, y0 + 110, f"{en}  {round(f * 100)}%", 26, "serif", IVORY, b)
            S.text(x + ww / 2, y0 + 150, zh, 20, "han", GOLD, b)
        x += ww
    label(S, x0, y0 - 50, "the Sun, by mass", "太阳的成分（按质量）", b, anchor="l", size=17)


def doppler(S, n):
    diagram_backdrop(S, n, 9.0, 30)
    S.rect(0, 0, W, H, (0.0, 0.0, 0.0), 0.35)
    a = ease(n.u / 1.0)
    S.image(spectrum_texture(0.0, True), CX, 250, 1200, 90, alpha=a)
    label(S, CX, 160, "at rest", "静止", a, size=17)
    r = n.ramp("l_shift|1", 1.0)
    S.image(spectrum_texture(0.03, True), CX, 520, 1200, 90, alpha=r)
    label(S, CX, 430, "moving away: redshift", "远离：红移", r, size=17, color=(1.0, 0.5, 0.4))
    b = n.ramp("l_shift|2", 1.0)
    S.image(spectrum_texture(-0.03, True), CX, 790, 1200, 90, alpha=b)
    label(S, CX, 700, "approaching: blueshift", "靠近：蓝移", b, size=17, color=(0.5, 0.7, 1.0))
    for (y, k, sh) in ((520, r, 0.03), (790, b, -0.03)):
        for wl, s in SPECTRUM_LINES[::3]:
            x0 = CX - 600 + (wl - 380) / 400 * 1200
            x1 = CX - 600 + (wl * (1 + sh) - 380) / 400 * 1200
            S.line([(x0, y - 80), (x1, y - 50)], IVORY, 1.0, 0.35 * k)


def bands(S, n):
    """The spectrum from radio to gamma rays, then the Pillars of Creation in visible light and in infrared."""
    w = n.ramp("l_bands|2", 1.2, -0.3)
    tw, th = S.size("pillars")
    wipe = smooth(clamp(n.since("l_bands|2", 1.0) / 4.0))
    if w > 0:
        # Hubble (left half of the side-by-side picture) and Webb (right half) show the same field
        z = mix(1.0, 1.08, smooth(n.p))
        uw = 0.47 / z
        vh = tw * uw * 9 / (16 * th)
        vc = 0.42
        hub = (0.25 - uw / 2, vc - vh / 2, 0.25 + uw / 2, vc + vh / 2)
        web = (0.75 - uw / 2, vc - vh / 2, 0.75 + uw / 2, vc + vh / 2)
        S.image("pillars", CX, CY, W, H, alpha=w, uv=hub)
        if wipe > 0.002:
            S.image("pillars", W * wipe / 2, CY, W * wipe, H, alpha=w, uv=(web[0], web[1], web[0] + (web[2] - web[0]) * wipe, web[3]))
            S.line([(W * wipe, 0), (W * wipe, H)], IVORY, 1.2, 0.6 * w * (1 - ease((wipe - 0.95) / 0.05)))
        label(S, 130, 110, "visible light · Hubble", "可见光 · 哈勃", w * (1 - wipe), anchor="l")
        label(S, W - 130, 110, "infrared · Webb", "红外 · 韦布", w * wipe, anchor="r")
    a = 1 - w
    if a <= 0:
        return
    S.rect(0, 0, W, H, (0.01, 0.012, 0.02), a)
    S.sky(sky_view(9.0, 30, 0.2 + 0.01 * n.u), math.radians(80 - 0.5 * n.u), gain=0.25 * a, mlim=6.5, star_gain=0.5 * a)
    names = [("radio", "射电"), ("microwave", "微波"), ("infrared", "红外"), ("visible", "可见光"), ("ultraviolet", "紫外"), ("X-ray", "X射线"), ("gamma", "伽马")]
    x0, x1, y = 180, 1740, 520
    xs = np.linspace(x0, x1, 900)
    k = n.ramp("l_bands", 1.4)
    wave = y + 60 * np.sin(np.cumsum(np.geomspace(0.004, 0.9, 900)) - n.t * 2.2)
    S.line(np.stack([xs, wave], 1)[: max(2, int(900 * k))], IVORY, 1.6, 0.8 * a)
    vis0, vis1 = x0 + (x1 - x0) * 3 / 7, x0 + (x1 - x0) * 3.35 / 7
    S.image(spectrum_texture(0.0, False), (vis0 + vis1) / 2, y + 140, vis1 - vis0, 26, alpha=a * k)
    for i, (en, zh) in enumerate(names):
        x = x0 + (x1 - x0) * (i + 0.5) / 7
        b = n.ramp("l_bands|1", 0.8, i * 0.35) if i != 3 else k
        label(S, x, y + 210, en, zh, a * b, size=17, color=GOLD if i != 3 else IVORY)
    S.text(CX, 300, "only a sliver is visible", 34, "italic", IVORY, a * n.ramp("l_bands", 1.0, 1.5))


def light_travel(S, n):
    S.sky(sky_view(14.5, -60), math.radians(80), gain=0.35, mlim=6.8, t=n.t)
    S.gradient(0, H, (0, 0, 0), 0.3, 0.3)
    a = ease(n.u / 1.0)
    y = CY - 20
    x0, x1 = 200, 1720
    S.line([(x0, y), (x1, y)], GOLD, 1.2, 0.7 * a)
    marks = [("l_far|1", 0.14, "Sun → Earth", "太阳 → 地球", "8 minutes", "8分钟"),
             ("l_far|2", 0.95, "nearest star", "最近的恒星", "4.2 years", "4.2年")]
    for spot, f, en, zh, big_en, big_zh in marks:
        k = n.ramp(spot, 1.0)
        x = mix(x0, x1, f)
        S.line([(x, y - 16), (x, y + 16)], GOLD, 1.6, k)
        S.text(x, y - 90, big_en, 52, "title", IVORY, k)
        S.text(x, y - 46, big_zh, 20, "han", GOLD, k, spacing=0.15)
        label(S, x, y + 56, en, zh, k, size=16)
    S.glow(x0, y, 40, (1.0, 0.8, 0.45), a)
    # a pulse of light running along the line
    sp = (n.u * 0.35) % 1.0
    S.glow(mix(x0, x1, sp), y, 18, IVORY, 0.8 * a)
    c = n.ramp("l_far|3", 1.0)
    S.text(CX, 820, "1 light-year ≈ 9.46 trillion km", 34, "italic", IVORY, c)
    S.text(CX, 868, "1光年 ≈ 9.46万亿公里", 22, "han", GOLD, c, spacing=0.1)


def andromeda(S, n):
    p = smooth(n.p)
    S.cover("andromeda", (mix(0.36, 0.58, p), 0.5), mix(1.75, 1.6, p), 1.0)
    k = n.ramp("l_past|1", 1.0)
    S.gradient(H - 420, H, (0, 0, 0), 0.0, 0.8)
    S.rect(0, 0, W, H, (0, 0, 0), 0.25 * k)
    S.text(140, 760, "2,500,000", 92, "title", IVORY, k, "l", shadow=0.9)
    label(S, 146, 830, "years ago: the light you see left Andromeda", "年前，你看到的光离开了仙女座星系", k, anchor="l", size=19)


# ------------------------------------------------------------------ 4 the sun's family


def sun_scale(S, n):
    p = smooth(n.p)
    S.rect(0, 0, W, H, (0, 0, 0), 1)
    r = mix(420, 395, p)
    tw, th = S.size("sun_aia")
    S.image("sun_aia", CX - 260, CY, height=r * 2 * th / (0.88 * th), alpha=1.0, exposure=1.0)
    k = n.ramp("f_sun|2", 1.0)
    er = r / 109
    ex = 1640
    S.sphere("tex_earth", ex, CY, max(er, 3.2), body(tilt=0.3), (1, 0, 0.2), atmos=(0.35, 0.6, 1.0), thick=0.05, alpha=k)
    S.circle(ex, CY, 26, GOLD, 1.2, 0.8 * k)
    label(S, ex, CY + 70, "Earth", "地球", k, size=17)
    S.text(ex, CY - 150, "×109", 72, "title", IVORY, k)
    label(S, ex, CY - 90, "the Sun's diameter", "太阳的直径", k, size=16)
    c = n.ramp("f_sun|3", 1.0)
    S.text(ex, CY + 220, "15,000,000 °C", 44, "title", IVORY, c)
    label(S, ex, CY + 270, "in the core", "核心温度", c, size=16)


PLANETS = {  # texture, axial tilt (deg), atmosphere colour, thickness, limb darkening
    "Mercury": ("tex_mercury", 0, (0, 0, 0), 0, 0.1, "水星"),
    "Venus": ("tex_venus", 3, (1.0, 0.85, 0.6), 0.04, 0.25, "金星"),
    "Earth": ("tex_earth", 23.4, (0.35, 0.6, 1.0), 0.03, 0.0, "地球"),
    "Mars": ("tex_mars", 25, (0.9, 0.55, 0.4), 0.015, 0.05, "火星"),
    "Jupiter": ("tex_jupiter", 3, (0.9, 0.8, 0.65), 0.01, 0.35, "木星"),
    "Saturn": ("tex_saturn", 26.7, (0.9, 0.8, 0.6), 0.01, 0.3, "土星"),
    "Uranus": ("tex_uranus", 98, (0.6, 0.9, 1.0), 0.02, 0.3, "天王星"),
    "Neptune": ("tex_neptune", 28, (0.4, 0.6, 1.0), 0.02, 0.3, "海王星"),
}


def globe(S, name, x, y, r, n, alpha=1.0, spin_speed=0.15, sun=(-0.75, 0.25, 0.6), extra_tilt=0.0):
    tex, tilt, atm, thick, limb, _ = PLANETS[name]
    B = body(tilt=0.25 + extra_tilt, spin=n.t * spin_speed + hash(name) % 7, lean=-math.radians(tilt) * 0.6)
    kw = {}
    if name == "Earth":
        kw = dict(night="tex_night", clouds="tex_clouds", cloud_turn=0.02 * n.t)
    if name == "Saturn":
        kw["ring"] = (1.11, 2.33)
    S.sphere(tex, x, y, r, B, sun, atmos=atm, thick=thick, limb=limb, alpha=alpha, **kw)


def rocky(S, n):
    S.sky(sky_view(18, -25), math.radians(80), gain=0.3, mlim=6.8, t=n.t)
    order = [("Mercury", "f_rocky|1", 0.38), ("Venus", "f_rocky|2", 0.95), ("Earth", "f_rocky|3", 1.0), ("Mars", "f_rocky|4", 0.53)]
    # a slow camera slide from planet to planet
    times = [when(s) for _, s, _ in order]
    t = n.t
    pos = np.interp(t, [times[0] - 0.8, *[x + 0.6 for x in times]], [-0.6, 0, 1, 2, 3]) if True else 0
    pos = float(np.interp(t, [n.a, times[0] + 0.3, times[1] + 0.3, times[2] + 0.3, times[3] + 0.3], [-0.2, 0, 1, 2, 3]))
    spacing = 760
    for i, (name, spot, size) in enumerate(order):
        x = CX + (i - pos) * spacing
        if -500 < x < W + 500:
            r = 260 * size ** 0.5
            focus = 1 - min(1, abs(i - pos))
            globe(S, name, x, CY - 30, r, n, 1.0)
            label(S, x, CY + 300, name, PLANETS[name][5], 0.4 + 0.6 * focus, size=22)
    a = ease(n.u / 1.0) * n.fade("f_rocky|1", 0.8, -0.1)
    S.text(CX, 150, "four rocky planets", 64, "title", IVORY, a)


def belt(S, n):
    cam = Cam3((0, -3.2, 4.4), (0, 0.25, 0), (0, 0, 1), 52)
    t = n.u
    a = ease(n.u / 1.0)
    sun, sz = cam(np.zeros((1, 3)))
    S.glow(sun[0, 0], sun[0, 1], 80, (1.0, 0.75, 0.4), a)
    S.disc(sun[0, 0], sun[0, 1], 12, (1.0, 0.92, 0.7), a)
    for name, r, P, col in (("Mercury", 0.39, 0.24, (0.7, 0.7, 0.7)), ("Venus", 0.72, 0.62, (0.95, 0.85, 0.6)), ("Earth", 1.0, 1.0, BLUE), ("Mars", 1.52, 1.88, (1.0, 0.5, 0.35))):
        o, _ = cam(circle3(r, 160))
        S.line(o, DIMGOLD, 1.0, 0.6 * a)
        ang = 2 * math.pi * t / (P * 6) + r * 3
        p, _ = cam(np.array([[r * math.cos(ang), r * math.sin(ang), 0]]))
        S.disc(p[0, 0], p[0, 1], 6, col, a)
    rng = np.random.default_rng(4)
    N = 6000
    ra = rng.uniform(2.1, 3.3, N)
    ph = rng.uniform(0, 2 * math.pi, N) + 2 * math.pi * t / (ra ** 1.5 * 6)
    zz = rng.normal(0, 0.05, N)
    pts, _ = cam(np.stack([ra * np.cos(ph), ra * np.sin(ph), zz], 1))
    S.points(pts, np.array([(0.85, 0.78, 0.65)]), 2.6, 0.5, a)
    label(S, CX, 140, "the asteroid belt", "小行星带", a, size=24)


def giants(S, n):
    S.sky(sky_view(4, 20), math.radians(80), gain=0.28, mlim=6.8, t=n.t)
    j = n.fade("f_giants|2", 1.0, -0.3)
    s = n.ramp("f_giants|2", 1.0, -0.3) * n.fade("f_giants|3", 1.0, -0.2)
    c = n.ramp("f_giants|3", 1.0, -0.2)
    if j > 0:
        x = CX + 40 * (n.u / 10)
        globe(S, "Jupiter", x, CY - 10, 420, n, j, spin_speed=0.09, sun=(-0.5, 0.1, 0.86))
        label(S, 160, 140, "Jupiter", "木星", j * n.ramp("f_giants|1", 1.0), anchor="l", size=24)
    if s > 0:
        globe(S, "Saturn", CX, CY - 20, 250, n, s, spin_speed=0.08, sun=(-0.6, 0.3, 0.75), extra_tilt=0.15)
        label(S, 160, 140, "Saturn", "土星", s, anchor="l", size=24)
        S.text(W - 160, 160, "270,000 km", 48, "title", IVORY, s * n.ramp("f_giants|2", 1.0, 1.2), "r")
        label(S, W - 160, 214, "across the rings", "光环直径", s * n.ramp("f_giants|2", 1.0, 1.2), anchor="r", size=16)
    if c > 0:
        p = clamp(n.since("f_giants|3", -0.2) / 6.0)
        S.cover("saturn", (0.5, 0.52), mix(1.05, 1.25, smooth(p)), c)
        S.text(CX, 130, "a few tens of metres thick", 38, "italic", IVORY, c * n.ramp("f_giants|3", 1.0, 0.8), shadow=0.6)
        S.text(CX, 180, "大部分只有几十米厚", 24, "han", GOLD, c * n.ramp("f_giants|3", 1.0, 0.8), spacing=0.15, shadow=0.6)


def ice(S, n):
    S.sky(sky_view(22, -10), math.radians(80), gain=0.25, mlim=6.8, t=n.t)
    a = ease(n.u / 1.0) * n.fade("f_ice|1", 1.0, -0.2)
    S.image("uranus", 600, CY - 40, height=560, alpha=a, uv=(0.04, 0.04, 0.96, 0.96), add=True)
    S.image("neptune", 1320, CY - 40, height=560, alpha=a, uv=(0.04, 0.04, 0.96, 0.96), add=True)
    label(S, 600, CY + 300, "Uranus", "天王星", a, size=22)
    label(S, 1320, CY + 300, "Neptune", "海王星", a, size=22)
    b = n.ramp("f_ice|1", 1.0, -0.2) * n.fade("f_ice|2", 1.0, -0.2)
    if b > 0:
        S.image("pluto", CX, CY - 40, height=mix(640, 700, n.p), alpha=b, uv=(0.06, 0.06, 0.94, 0.94), add=True)
        label(S, CX, CY + 340, "Pluto", "冥王星", b, size=22)
    c = n.ramp("f_ice|2", 1.0, -0.2)
    if c > 0:
        # the Kuiper belt and the far cloud of comets, zooming out
        z = smooth(clamp(n.since("f_ice|2") / 3.0))
        D = 90 * 10 ** (3.2 * z)
        cam = Cam3((0, -D * 0.77, D * 0.64), (0, 0, 0), (0, 0, 1), 45)
        rng = np.random.default_rng(9)
        N = 9000
        rk = rng.uniform(30, 50, N)
        ph = rng.uniform(0, 2 * math.pi, N)
        kb, _ = cam(np.stack([rk * np.cos(ph), rk * np.sin(ph), rng.normal(0, 3, N)], 1))
        S.points(kb, np.array([(0.75, 0.85, 1.0)]), 2.4, 0.5, c)
        d = rng.normal(0, 1, (14000, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        oc = d * rng.uniform(2000, 60000, (14000, 1)) ** 1.0
        oxy, _ = cam(oc)
        S.points(oxy, np.array([(0.7, 0.8, 1.0)]), 2.6, 0.45, c * smooth(z * 1.6))
        for r, col in ((30, (0.4, 0.6, 1.0)), (19, (0.6, 0.9, 1.0)), (9.5, (0.9, 0.8, 0.6)), (5.2, (0.9, 0.8, 0.65))):
            o, _ = cam(circle3(r, 120))
            S.line(o, DIMGOLD, 1.0, 0.6 * c)
        S.glow(*cam(np.zeros((1, 3)))[0][0], 30, (1.0, 0.8, 0.45), c)
        label(S, CX, 130, "a vast cloud of comets", "庞大的彗星云", c * z, size=22)


def scale_walk(S, n):
    """If the Sun were a beach ball: the distances laid out along one logarithmic line."""
    S.sky(sky_view(2, 50), math.radians(80), gain=0.22, mlim=6.5, star_gain=0.6)
    stops = [("f_scale|1", 0.0, "beach ball", "沙滩球", "the Sun", "太阳"), ("f_scale|2", 30, "peppercorn", "胡椒粒", "Earth · 30 m", "地球 · 30米"),
             ("f_scale|3", 1000, "marble", "弹珠", "Neptune · 1 km", "海王星 · 1公里"), ("f_scale|4", 8.2e6, "", "", "nearest stars · 8,000 km", "最近的恒星 · 8000公里")]
    x0, x1, y = 230, 1690, CY - 20
    X = lambda m: x0 + math.log10(1 + m) / 7.0 * (x1 - x0)
    a = ease(n.u / 1.0)
    reach = 0.0
    for spot, m, *_ in stops:
        reach = mix(reach, X(m), n.ramp(spot, 1.6, -0.2))
    S.line([(x0, y), (x1 + 40, y)], DIMGOLD, 1.2, 0.5 * a)
    S.line([(x0, y), (max(x0 + 1, reach), y)], GOLD, 2.0, 0.9 * a)
    for k, txt in enumerate(["1 m", "10 m", "100 m", "1 km", "10 km", "100 km", "1,000 km", "10,000 km"]):
        x = x0 + (k / 7.0) * (x1 - x0)
        S.line([(x, y - 8), (x, y + 8)], DIMGOLD, 1.0, 0.7 * a)
        S.text(x, y + 34, txt, 15, "sans", DIMGOLD, 0.8 * a, spacing=0.08)
    for spot, m, obj, objzh, en, zh in stops:
        k = n.ramp(spot, 1.0, 0.4)
        x = X(m) if m else x0
        if m == 0:
            S.sphere("tex_sun", x, y - 130, 62, body(spin=n.t * 0.05), (0, 0, 1), emissive=True, atmos=(1.0, 0.6, 0.25), thick=0.08, alpha=k, exposure=1.2)
        elif m == 30:
            S.glow(x, y - 130, 26, BLUE, 0.7 * k)
            S.disc(x, y - 130, 4, (0.6, 0.8, 1.0), k)
        elif m == 1000:
            S.glow(x, y - 130, 30, (0.4, 0.6, 1.0), 0.7 * k)
            S.disc(x, y - 130, 6, (0.5, 0.7, 1.0), k)
        else:
            S.glow(x, y - 130, 40, IVORY, 0.8 * k)
            S.disc(x, y - 130, 5, IVORY, k)
        S.line([(x, y - 90), (x, y - 6)], IVORY, 1.0, 0.4 * k, dash=(3, 5))
        S.text(x, y + 100, en, 34, "title", IVORY, k, "l" if m == 0 else ("r" if m > 1e6 else "m"))
        S.text(x, y + 140, zh, 20, "han", GOLD, k, "l" if m == 0 else ("r" if m > 1e6 else "m"), spacing=0.1)
        if obj:
            S.text(x, y - 225, obj, 26, "italic", IVORY, 0.85 * k)
            S.text(x, y - 192, objzh, 17, "han", GOLD, 0.85 * k)
    S.text(CX, 150, "If the Sun were a beach ball", 48, "italic", IVORY, n.ramp("f_scale|1", 1.0))
    S.text(CX, 206, "如果太阳是一个沙滩球", 24, "han", GOLD, n.ramp("f_scale|1", 1.0), spacing=0.15)


def pale_dot(S, n):
    """Voyager 1's picture, closing in on the pixel that is the Earth."""
    p = smooth(n.p)
    dot = (0.5945, 0.5196)
    zoom = mix(1.0, 3.0, p)
    tw, th = S.size("pale_dot")
    focus = lerp2((0.5, 0.5), dot, p)
    S.cover("pale_dot", focus, zoom, 1.0)
    # where the dot lands on screen
    s = max(W / tw, H / th) * zoom
    vw, vh = W / s / tw, H / s / th
    fx = clamp(focus[0], vw / 2, 1 - vw / 2)
    fy = clamp(focus[1], vh / 2, 1 - vh / 2)
    x = (dot[0] - fx) / vw * W + CX
    y = (dot[1] - fy) / vh * H + CY
    k = n.ramp("f_dot|1", 1.0, 0.8)
    S.circle(x, y, 40, IVORY, 1.2, 0.7 * k)
    label(S, x + 70, y - 8, "Earth", "地球", k, anchor="l", size=20)


# ------------------------------------------------------------------ 5 the lives of stars


def nebula(S, n, name="rho_oph", z0=1.0, z1=1.15, f0=(0.5, 0.5), f1=(0.5, 0.45), text=None):
    photo(S, name, n, z0, z1, f0, f1)
    if text:
        k = ease((n.u - 1.0) / 1.0) * (1 - ease((n.t - n.b + 0.5) / 0.6))
        label(S, 130, 120, text[0], text[1], k, anchor="l", size=22)


@lru_cache(None)
def hr_data():
    rows = [r for r in sky.hyg() if 0 < r[3] < 120 and r[5] == r[5] and r[6] == r[6] and -0.4 < r[6] < 2.2]
    ci = np.array([r[6] for r in rows])
    am = np.array([r[5] for r in rows])
    app = np.array([r[4] for r in rows])
    return ci, am, app


def hr(S, n):
    S.rect(0, 0, W, H, (0.008, 0.01, 0.018), 1)
    ci, am, app = hr_data()
    z = 1 + 0.012 * n.u  # a slow push in
    x0, x1, y0, y1 = CX - 600 * z, CX + 600 * z, 525 - 375 * z, 525 + 375 * z
    X = x0 + (ci + 0.4) / 2.4 * (x1 - x0)
    Y = y0 + (am + 8) / 24 * (y1 - y0)
    a = ease(n.u / 1.0)
    grow = ease(n.since("st_colour|1", -0.3) / 6.0)
    order = np.argsort(-app)
    keep = order[: int(len(order) * grow)] if grow < 1 else order
    cols = sky.bv_rgb(ci)
    S.points(np.stack([X[keep], Y[keep]], 1), cols[keep], 4.0, 0.22, 1.0)
    # axes
    S.line([(x0, y1 + 20), (x1, y1 + 20)], GOLD, 1.2, 0.7 * a)
    S.line([(x0 - 20, y0), (x0 - 20, y1 + 20)], GOLD, 1.2, 0.7 * a)
    label(S, x0, y1 + 60, "hot · blue", "炽热 · 蓝", a, anchor="l", size=16, color=(0.6, 0.75, 1.0))
    label(S, x1, y1 + 60, "cool · red", "冷 · 红", a, anchor="r", size=16, color=(1.0, 0.55, 0.4))
    S.text(x0 - 60, y0 + 20, "brighter", 22, "italic", IVORY, a, "r")
    S.text(x0 - 60, y0 + 54, "更亮", 16, "han", GOLD, a, "r")
    k = n.ramp("st_colour|3", 1.2)
    xs = np.linspace(-0.3, 1.7, 40)
    ms = np.interp(xs, [-0.3, 0.0, 0.3, 0.65, 1.0, 1.4, 1.7], [-4.0, 0.8, 2.6, 4.8, 6.4, 9.5, 12.5])
    label(S, 1150, 770, "main sequence", "主序", k, size=22)
    sx, sy = x0 + (0.65 + 0.4) / 2.4 * (x1 - x0), y0 + (4.83 + 8) / 24 * (y1 - y0)
    s = n.ramp("st_colour|3", 1.0, 1.5)
    S.circle(sx, sy, 16, IVORY, 1.6, s)
    S.text(sx - 30, sy - 4, "Sun  太阳", 22, "serif", IVORY, s, "r")
    label(S, CX, 90, "the Hertzsprung–Russell diagram", "赫罗图", a, size=20)


def lifetimes(S, n):
    S.sky(sky_view(17, -30), math.radians(80), gain=0.25, mlim=6.6, star_gain=0.6)
    a = n.ramp("st_mass|1", 1.0)
    b = n.ramp("st_mass|2", 1.0)
    S.sphere("tex_sun", 520, CY - 90, 70, body(spin=n.t * 0.05), (0, 0, 1), emissive=True, atmos=(1.0, 0.35, 0.2), thick=0.1, alpha=a, exposure=0.85)
    S.glow(520, CY - 90, 160, (1.0, 0.35, 0.2), 0.6 * a)
    label(S, 520, CY + 90, "red dwarf", "红矮星", a, size=20)
    S.text(520, CY + 180, "trillions of years", 38, "title", IVORY, a)
    S.text(520, CY + 222, "数万亿年", 20, "han", GOLD, a, spacing=0.2)
    S.sphere("tex_sun", 1380, CY - 90, 200, body(spin=n.t * 0.05), (0, 0, 1), emissive=True, atmos=(0.6, 0.75, 1.0), thick=0.12, alpha=b, exposure=1.0)
    S.glow(1380, CY - 90, 380, (0.6, 0.75, 1.0), 0.4 * b)
    label(S, 1380, CY + 90, "massive star", "大质量恒星", b, size=20)
    S.text(1380, CY + 180, "a few million years", 38, "title", IVORY, b)
    S.text(1380, CY + 222, "几百万年", 20, "han", GOLD, b, spacing=0.2)
    label(S, CX, 120, "mass decides a star's life", "质量决定恒星的一生", n.ramp("st_mass", 1.0), size=22)


def sun_future(S, n):
    S.sky(sky_view(17.5, -29), math.radians(80), gain=0.3, mlim=6.6, star_gain=0.6)
    swell = n.ramp("st_sun", 4.0, 0.5)
    shell = n.ramp("st_sun|1", 1.5, -0.2)
    r = mix(80, 420, swell) * (1 - 0.6 * shell)
    col = (mix(1.0, 1.0, swell), mix(0.7, 0.35, swell), mix(0.35, 0.2, swell))
    S.sphere("tex_sun", CX, CY - 30, r, body(spin=n.t * 0.04), (0, 0, 1), emissive=True, atmos=col, thick=0.08,
             alpha=1 - shell, exposure=mix(1.2, 0.8, swell))
    S.glow(CX, CY - 30, r * 1.8, col, 0.6 * (1 - shell))
    label(S, CX, 120, "red giant", "红巨星", swell * (1 - shell), size=24)
    if shell > 0:
        S.cover("ring", (0.5, 0.5), mix(1.5, 1.15, smooth(clamp(n.since("st_sun|1") / 6))), shell)
        label(S, 130, 120, "the Ring Nebula · Webb", "环状星云 · 韦布", shell, anchor="l", size=20)
        d = n.ramp("st_sun|2", 1.0)
        S.circle(CX - 2, CY - 4, 34, IVORY, 1.2, 0.7 * d)
        label(S, CX + 60, CY - 70, "white dwarf", "白矮星", d, anchor="l", size=18)


def supernova(S, n):
    S.sky(sky_view(5.6, 22), math.radians(60), gain=0.3, mlim=7, star_gain=0.7)
    collapse = n.ramp("st_boom|1", 1.0, 0.3)
    boom = clamp(n.since("st_boom|2", -0.2))
    r0 = 260
    r = r0 * (1 - 0.9 * ease(collapse * 1.4)) if boom <= 0 else 0
    if r > 0:
        S.sphere("tex_sun", CX, CY - 30, r, body(spin=n.t * 0.05), (0, 0, 1), emissive=True, atmos=(1.0, 0.45, 0.25), thick=0.1, exposure=0.9)
        S.glow(CX, CY - 30, r * 1.7, (1.0, 0.45, 0.25), 0.6)
    if boom > 0:
        flash = math.exp(-boom * 0.9)
        S.glow(CX, CY - 30, 300 + 900 * (1 - math.exp(-boom * 0.8)), (0.85, 0.9, 1.0), 2.2 * flash + 0.3)
        S.glow(CX, CY - 30, 60, (1, 1, 1), 3.0 * flash)
        rng = np.random.default_rng(5)
        N = 20000
        d = rng.normal(0, 1, (N, 2))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        sp = rng.uniform(0.6, 1.0, N) ** 2
        R = 1200 * (1 - np.exp(-boom * 0.6)) * sp
        pts = np.stack([CX + d[:, 0] * R, CY - 30 + d[:, 1] * R * 0.95], 1)
        cols = np.where(rng.random((N, 1)) < 0.5, [[1.0, 0.5, 0.3]], [[0.5, 0.75, 1.0]])
        S.points(pts, cols, 3.2, 0.9 * math.exp(-boom * 0.15), 1.0)
    label(S, CX, 120, "supernova", "超新星", n.ramp("st_boom|2", 1.0, 0.8), size=24)


def crab(S, n):
    a = n.fade("st_crab|2", 1.2, -0.3)
    if a > 0:
        S.rect(0, 0, W, H, (0.012, 0.01, 0.008), 1)
        # the Song record: "visible by day like Venus ... seen for twenty-three days in all"
        cols = ["至和元年五月", "晨出东方", "守天关", "昼见如太白", "芒角四出", "色赤白", "凡见二十三日"]
        x = 1500
        for i, c in enumerate(cols):
            k = n.ramp("st_crab", 0.9, i * 0.55) * a
            for j, ch in enumerate(c):
                S.text(x - i * 120, 190 + j * 86, ch, 66, "han", IVORY if i != 3 and i != 6 else GOLD, k)
        b = n.ramp("st_crab", 1.0, 1.5) * a
        S.text(360, 470, "1054", 120, "title", IVORY, b)
        S.text(360, 570, "Song dynasty records", 26, "italic", GOLD, b)
        S.text(360, 610, "《宋会要》", 24, "han", GOLD, b)
        S.text(360, 700, "“visible by day, like Venus …", 26, "italic", IVORY, n.ramp("st_crab|1", 1.0) * a)
        S.text(360, 740, "seen for twenty-three days”", 26, "italic", IVORY, n.ramp("st_crab|1", 1.0, 0.6) * a)
    c = n.ramp("st_crab|2", 1.2, -0.3)
    if c > 0:
        S.cover("crab", (0.5, 0.5), mix(1.0, 1.12, clamp(n.since("st_crab|2") / 7)), c)
        label(S, 130, 120, "the Crab Nebula · Webb", "蟹状星云 · 韦布", c, anchor="l", size=20)


def remnant(S, n):
    S.sky(sky_view(5.58, 22), math.radians(50), gain=0.3, mlim=7, star_gain=0.7)
    a = n.fade("st_core|1", 1.0, -0.2)
    if a > 0:
        # a pulsar: a small bright sphere with two sweeping beams
        ang = n.t * 2.6
        S.glow(CX, CY - 30, 140, (0.6, 0.75, 1.0), 0.8 * a)
        for s in (1, -1):
            d = np.array([math.cos(ang) * 0.35, math.sin(0.4) + 0.0])
            tip = (CX + s * 900 * math.cos(ang) * 0.6, CY - 30 - s * 900 * 0.75)
            for w, al in ((40, 0.05), (16, 0.12), (5, 0.35)):
                S.line([(CX, CY - 30), tip], (0.6, 0.8, 1.0), w, al * a * (0.4 + 0.6 * abs(math.cos(ang))), add=True)
        S.disc(CX, CY - 30, 14, (0.9, 0.95, 1.0), a)
        label(S, CX, CY + 170, "neutron star · about 20 km across", "中子星 · 直径约20公里", a, size=19)
    b = n.ramp("st_core|1", 1.2, -0.2)
    if b > 0:
        # a black hole: a dark disc in a ring of light
        rr = 120
        S.glow(CX, CY - 30, rr * 2.6, (1.0, 0.6, 0.3), 0.7 * b)
        S.circle(CX, CY - 30, rr * 1.25, (1.0, 0.75, 0.45), 16, 0.6 * b, add=True)
        S.circle(CX, CY - 30, rr * 1.25, (1.0, 0.9, 0.7), 4, 0.8 * b, add=True)
        S.disc(CX, CY - 30, rr, (0, 0, 0), b)
        label(S, CX, CY + 200, "black hole", "黑洞", b * n.ramp("st_core|1", 1.0, 0.5), size=22)


def eht(S, n):
    photo(S, "eht_m87", n, 1.25, 1.1)
    k = n.ramp("st_eht|1", 1.0)
    label(S, 130, 120, "M87* · Event Horizon Telescope, 2019", "M87* · 事件视界望远镜 · 2019年", ease(n.u / 1.0), anchor="l", size=20)
    S.text(W - 140, 900, "6.5 billion Suns", 46, "title", IVORY, k, "r")
    S.text(W - 140, 950, "65亿个太阳的质量", 22, "han", GOLD, k, "r", spacing=0.12)


def stardust(S, n):
    photo(S, "crab", n, 1.6, 1.25, (0.45, 0.45), (0.5, 0.5))
    S.gradient(0, H, (0, 0, 0), 0.35, 0.35)
    els = [("C", "碳", "carbon"), ("O", "氧", "oxygen"), ("Fe", "铁", "iron"), ("Ca", "钙", "calcium")]
    for i, (sym, zh, en) in enumerate(els):
        spot = "st_dust" if i < 3 else "st_dust|1"
        k = n.ramp(spot, 1.0, 2.0 + i * 0.6 if i < 3 else 0.5)
        x = 420 + i * 360
        y = CY - 60 + 30 * math.sin(n.t * 0.5 + i)
        S.text(x, y, sym, 110, "title", IVORY, k)
        S.text(x, y + 90, f"{en}  {zh}", 22, "serif", GOLD, k)
    c = n.ramp("st_dust|2", 1.2)
    S.text(CX, 860, "made of stardust", 50, "italic", IVORY, c)


# ------------------------------------------------------------------ 6 island universes


def mw_band(S, n):
    p = smooth(n.p)
    S.cover("mw_deck", (mix(0.35, 0.62, p), 0.42), 1.55, 1.0)


@lru_cache(None)
def galaxy_points(N=120000, seed=11):
    """A barred spiral of points: x, y, z in light-years and a colour."""
    rng = np.random.default_rng(seed)
    pts, cols = [], []
    # disc stars along two log spiral arms and two minor ones
    for arm, (count, width, warm) in enumerate(((0.32, 0.30, 0.0), (0.32, 0.30, 0.0), (0.12, 0.45, 0.1), (0.12, 0.45, 0.1))):
        m = int(N * count)
        r = rng.gamma(2.2, 9000, m) + 4000
        base = arm * math.pi / 2 if arm >= 2 else arm * math.pi
        theta = base + np.log(r / 4000) / math.tan(math.radians(13)) + rng.normal(0, width, m)
        x, y = r * np.cos(theta), r * np.sin(theta)
        z = rng.normal(0, 300, m)
        young = rng.random(m) < 0.35
        c = np.where(young[:, None], [[0.65, 0.78, 1.0]], [[1.0, 0.9, 0.78]])
        pts.append(np.stack([x, y, z], 1))
        cols.append(c)
    m = int(N * 0.12)
    r = rng.exponential(2500, m)
    a = rng.uniform(0, 2 * math.pi, m)
    bar = np.stack([r * np.cos(a) * 1.0, r * np.sin(a) * 0.4, rng.normal(0, 700, m)], 1) @ np.array([[math.cos(0.5), -math.sin(0.5), 0], [math.sin(0.5), math.cos(0.5), 0], [0, 0, 1]]).T
    pts.append(bar)
    cols.append(np.tile([[1.0, 0.82, 0.6]], (m, 1)))
    m = N - sum(len(p) for p in pts)
    r = rng.exponential(14000, m)
    a = rng.uniform(0, 2 * math.pi, m)
    pts.append(np.stack([r * np.cos(a), r * np.sin(a), rng.normal(0, 600, m)], 1))
    cols.append(np.tile([[0.9, 0.88, 0.85]], (m, 1)))
    return np.vstack(pts), np.vstack(cols)


def milky_way(S, n):
    S.sky(sky_view(12, 80), math.radians(70), gain=0.15, mlim=6.0, star_gain=0.4)
    pts, cols = galaxy_points()
    spin = -0.02 * n.t
    R = np.array([[math.cos(spin), -math.sin(spin), 0], [math.sin(spin), math.cos(spin), 0], [0, 0, 1]])
    el = mix(0.95, 0.75, n.p)
    cam = Cam3(np.array([0, -math.cos(el), math.sin(el)]) * 140000, (0, 0, 0), (0, 0, 1), 42)
    xy, z = cam(pts @ R.T)
    dist = np.linalg.norm(pts[:, :2], axis=1)
    bright = 0.07 + 0.12 * np.exp(-dist / 5000)
    S.points(xy, cols, 3.0, bright, 1.0)
    S.glow(*cam(np.zeros((1, 3)))[0][0], 170, (1.0, 0.85, 0.6), 0.35)
    a = n.ramp("g_shape", 1.0)
    # the scale bar across the disc
    ends, _ = cam(np.array([[-50000, 0, 0], [50000, 0, 0]]))
    xl, xr, yb = ends[0, 0], ends[1, 0], 130
    S.line([(xl, yb), (xr, yb)], IVORY, 1.2, 0.7 * a)
    S.line([(xl, yb - 10), (xl, yb + 10)], IVORY, 1.2, 0.7 * a)
    S.line([(xr, yb - 10), (xr, yb + 10)], IVORY, 1.2, 0.7 * a)
    S.text(CX, yb - 40, "100,000 light-years", 32, "title", IVORY, a)
    S.text(CX, yb + 36, "10万光年", 18, "han", GOLD, a, spacing=0.12)
    b = n.ramp("g_shape|2", 1.0)
    sun = np.array([[26000 * math.cos(2.2), 26000 * math.sin(2.2), 0]]) @ R.T
    sxy, _ = cam(sun)
    S.circle(sxy[0, 0], sxy[0, 1], 14, GOLD, 1.6, b)
    S.glow(sxy[0, 0], sxy[0, 1], 30, (1.0, 0.85, 0.5), b)
    label(S, sxy[0, 0] + 34, sxy[0, 1] - 6, "Sun · 26,000 ly from the centre", "太阳 · 距中心2.6万光年", b, anchor="l", size=17)
    c = n.ramp("g_shape|3", 1.0)
    S.text(W - 140, 820, "230 million years", 44, "title", IVORY, c, "r")
    label(S, W - 140, 872, "for one orbit", "绕银心一圈", c, anchor="r", size=17)


def sgra(S, n):
    S.image("eht_sgra", CX, CY, height=H * mix(1.0, 1.08, smooth(n.p)))
    label(S, 130, 120, "Sagittarius A* · 2022", "人马座A* · 2022年", ease(n.u / 0.8), anchor="l", size=20)
    S.text(W - 140, 920, "4 million Suns", 46, "title", IVORY, ease((n.u - 0.8) / 1.0), "r")
    S.text(W - 140, 970, "400万个太阳的质量", 22, "han", GOLD, ease((n.u - 0.8) / 1.0), "r", spacing=0.12)


def leavitt(S, n):
    S.sky(sky_view(0.9, -72), math.radians(mix(60, 48, n.p)), gain=0.9, mlim=7, star_gain=0.8)
    smc = S.project(sky_view(0.9, -72), math.radians(mix(60, 48, n.p)), [sky.radec(0.88, -72.8)])[0]
    m = ease(n.u / 1.2) * n.fade("g_leavitt|1", 1.0)
    S.circle(smc[0], smc[1], 90, GOLD, 1.2, 0.7 * m)
    label(S, smc[0] + 120, smc[1] - 10, "the Small Magellanic Cloud", "小麦哲伦云", m, anchor="l", size=19)
    S.gradient(0, H, (0, 0, 0), 0.4 * (1 - m), 0.4 * (1 - m))
    a = n.ramp("g_leavitt|1", 1.0)
    portrait(S, "leavitt", 420, CY - 50, 480, a, "Henrietta Leavitt", "亨丽埃塔·勒维特", "1868 – 1921")
    b = n.ramp("g_leavitt|1", 1.0, 1.2)
    # two Cepheids: the slower one is brighter
    for i, (P, L, x) in enumerate(((1.0, 0.5, 1000), (2.2, 1.0, 1400))):
        ph = (n.t / P) % 1.0
        pulse = 0.65 + 0.35 * math.exp(-((ph - 0.15) % 1.0) * 4)
        S.glow(x, 330, 60 + 60 * L * pulse, (1.0, 0.88, 0.6), (0.4 + 0.6 * L) * pulse * b)
        S.disc(x, 330, 10 + 6 * L, IVORY, b)
        label(S, x, 470, f"period {['3', '30'][i]} days", f"周期 {['3', '30'][i]} 天", b, size=16)
    c = n.ramp("g_leavitt|2", 1.0)
    x0, x1, y0, y1 = 900, 1560, 560, 880
    S.line([(x0, y1), (x1, y1)], GOLD, 1.2, 0.7 * c)
    S.line([(x0, y0), (x0, y1)], GOLD, 1.2, 0.7 * c)
    S.line([(x0 + 30, y1 - 30), (x1 - 40, y0 + 30)], IVORY, 2.0, c)
    S.text((x0 + x1) / 2, y1 + 40, "slower pulse →", 22, "italic", IVORY, c)
    S.text(x0 - 20, y0 + 10, "brighter", 22, "italic", IVORY, c, "r")
    d = n.ramp("g_leavitt|3", 1.0)
    label(S, (x0 + x1) / 2, y0 - 40, "a yardstick for distance", "测量距离的标尺", d, size=18)


def hubble_andromeda(S, n):
    S.sky(sky_view(0.7, 41), math.radians(40), gain=0.3, mlim=7, star_gain=0.6)
    a = n.fade("g_hubble|1", 1.2, -0.3)
    if a > 0:
        portrait(S, "hubble", 480, CY - 50, 480, a, "Edwin Hubble", "埃德温·哈勃", "1889 – 1953")
        S.text(1300, CY - 40, "1923", 140, "title", IVORY, a * n.ramp("g_hubble", 1.0, 0.5))
        S.text(1300, CY + 60, "a Cepheid in Andromeda", 32, "italic", GOLD, a * n.ramp("g_hubble", 1.0, 1.2))
    b = n.ramp("g_hubble|1", 1.2, -0.3)
    if b > 0:
        p = smooth(clamp(n.since("g_hubble|1", 0.3) / 9))
        S.cover("andromeda", (mix(0.52, 0.42, p), 0.5), mix(1.6, 1.9, p), b, exposure=1.05)
        label(S, 130, 120, "Andromeda · Hubble", "仙女座星系 · 哈勃", b, anchor="l", size=20)


def deep_field(S, n):
    photo(S, "deep", n, 1.0, 1.9, (0.5, 0.5), (0.46, 0.55))
    k = n.ramp("g_deep|1", 1.0)
    label(S, 130, 120, "Webb's First Deep Field", "韦布第一张深空照片", ease(n.u / 1.0), anchor="l", size=20)
    c = n.ramp("g_deep|2", 1.0)
    S.gradient(H - 330, H, (0, 0, 0), 0.0, 0.5)
    S.text(W - 140, 820, "hundreds of billions of galaxies", 38, "italic", IVORY, c, "r")
    S.text(W - 140, 864, "几千亿个星系", 22, "han", GOLD, c, "r", spacing=0.15)


def expansion(S, n):
    S.rect(0, 0, W, H, (0.006, 0.008, 0.014), 1)
    rng = np.random.default_rng(21)
    N = 170
    base = rng.uniform(-1, 1, (N, 2)) * np.array([1.2, 0.7])
    scale = mix(0.55, 1.35, smooth(n.p))
    xy = np.stack([CX + base[:, 0] * 820 * scale, CY - 20 + base[:, 1] * 820 * scale], 1)
    cols = np.where(rng.random((N, 1)) < 0.5, [[1.0, 0.9, 0.8]], [[0.8, 0.85, 1.0]])
    S.points(xy, cols, 12, 1.2, 1.0)
    S.points(xy, cols, 40, 0.10, 1.0)
    # arrows from our galaxy at the centre to a few others, longer for farther ones
    a = n.ramp("g_expand|1", 1.0)
    pick = np.argsort(np.linalg.norm(base, axis=1))[[12, 30, 55, 80, 110, 140]]
    for i in pick:
        p = xy[i]
        d = p - np.array([CX, CY - 20])
        u = d / (np.linalg.norm(d) + 1e-6)
        tip = p + d * 0.28
        S.line([p + u * 14, tip], (1.0, 0.5, 0.4), 2.6, 0.9 * a)
        nrm = np.array([-u[1], u[0]])
        S.line([tip - u * 14 + nrm * 7, tip, tip - u * 14 - nrm * 7], (1.0, 0.5, 0.4), 2.6, 0.9 * a)
    S.disc(CX, CY - 20, 7, GOLD, 1)
    S.circle(CX, CY - 20, 18, GOLD, 1.4, 0.8)
    label(S, CX, CY + 20, "us", "我们", 0.8, size=15)
    b = n.ramp("g_expand|3", 1.0)
    S.text(CX, 140, "space itself is expanding", 46, "italic", IVORY, b)
    S.text(CX, 192, "空间本身在膨胀", 24, "han", GOLD, b, spacing=0.15)
    pa = n.ramp("g_expand|1", 1.0) * n.fade("g_expand|3", 1.0)
    portrait(S, "lemaitre", 230, 300, 230, pa * 0.95, None)
    portrait(S, "hubble", W - 230, 300, 230, pa * 0.95, None)
    S.text(230, 450, "Georges Lemaître", 24, "serif", IVORY, pa)
    S.text(W - 230, 450, "Edwin Hubble", 24, "serif", IVORY, pa)


# ------------------------------------------------------------------ 7 the universe


def big_bang(S, n):
    S.rect(0, 0, W, H, (0, 0, 0), 1)
    back = n.ramp("u_bang", 5.0, 0.2)
    glow = n.ramp("u_bang|1", 2.0, -0.5)
    rng = np.random.default_rng(31)
    N = 1500
    base = rng.normal(0, 1, (N, 2)) * 0.6
    s = mix(1.0, 0.02, back) + mix(0.0, 1.2, ease(n.since("u_bang|2", 0.0) / 5.0))
    xy = np.stack([CX + base[:, 0] * 900 * s, CY - 30 + base[:, 1] * 900 * s], 1)
    heat = clamp(1 - s)
    cols = np.stack([np.full(N, 1.0), np.full(N, mix(0.88, 0.7, heat)), np.full(N, mix(0.8, 0.4, heat))], 1)
    S.points(xy, cols, 8, 0.8, 1.0)
    S.glow(CX, CY - 30, 120 + 900 * (1 - s) * (1 - clamp(s)), (1.0, 0.75, 0.45), 0.8 * glow * heat + 0.2 * heat)
    # the grid of space, stretching
    g = 0.25 + 0.4 * ease(n.since("u_bang|2", 0.0) / 2.0)
    lines = []
    for k in np.linspace(-1, 1, 11):
        lines.append(np.array([(CX + k * 900 * s, CY - 30 - 900 * s), (CX + k * 900 * s, CY - 30 + 900 * s)]))
        lines.append(np.array([(CX - 900 * s, CY - 30 + k * 900 * s), (CX + 900 * s, CY - 30 + k * 900 * s)]))
    S.lines(lines, DIMGOLD, 1.0, g)
    c = n.ramp("u_bang|1", 1.0, 1.0)
    S.text(CX, 150, "13.8 billion years ago", 50, "title", IVORY, c)
    S.text(CX, 205, "138亿年前", 24, "han", GOLD, c, spacing=0.2)


@lru_cache(None)
def planck_oval():
    """The Planck map with its white page made transparent outside the oval."""
    from PIL import Image

    out = Path("build/pictures/planck_oval.png")
    if not out.exists():
        im = np.asarray(Image.open("build/pictures/planck.jpg").convert("RGB")).astype("f4")
        h, w, _ = im.shape
        y, x = np.mgrid[0:h, 0:w]
        e = ((x - w / 2) / (w * 0.497)) ** 2 + ((y - h / 2) / (h * 0.494)) ** 2
        alpha = np.clip((1.0 - e) * 300, 0, 1)
        rgba = np.dstack([im, alpha * 255]).astype("u1")
        Image.fromarray(rgba, "RGBA").save(out)
    return str(out)


def cmb(S, n):
    S.sky(sky_view(12, 30), math.radians(70), gain=0.15, mlim=6.0, star_gain=0.4)
    a = ease(n.u / 1.2)
    p = smooth(n.p)
    z = mix(1.0, 1.12, p)
    S.image(planck_oval(), CX, CY - 50, 1440 * z, 720 * z, alpha=a)
    label(S, 130, 100, "the cosmic microwave background · Planck", "宇宙微波背景 · 普朗克卫星", a, anchor="l", size=19)
    k = n.ramp("u_cmb|2", 1.0)
    S.text(CX, 990, "ripples of one part in 100,000", 30, "italic", IVORY, k * 0)


def rotation_curve(S, n):
    S.rect(0, 0, W, H, (0.006, 0.008, 0.014), 1)
    pts, cols = galaxy_points(60000, 12)
    spin = -0.05 * n.t
    R = np.array([[math.cos(spin), -math.sin(spin), 0], [math.sin(spin), math.cos(spin), 0], [0, 0, 1]])
    cam = Cam3(np.array([0, -math.cos(1.0), math.sin(1.0)]) * 130000, (0, 0, 0), (0, 0, 1), 40)
    xy, _ = cam(pts @ R.T)
    xy = xy * 0.62 + np.array([60, 140])
    dist = np.linalg.norm(pts[:, :2], axis=1)
    S.points(xy, cols, 2.6, 0.08 + 0.14 * np.exp(-dist / 5000), 1.0)
    a = n.ramp("u_dark|1", 1.0)
    portrait(S, "vera" if False else "leavitt", -500, -500, 10, 0)
    x0, x1, y0, y1 = 1100, 1780, 240, 760
    S.line([(x0, y1), (x1, y1)], GOLD, 1.2, 0.7 * a)
    S.line([(x0, y0), (x0, y1)], GOLD, 1.2, 0.7 * a)
    S.text((x0 + x1) / 2, y1 + 40, "distance from the centre →", 22, "italic", IVORY, a)
    S.text(x0 - 16, y0 + 10, "speed", 22, "italic", IVORY, a, "r")
    r = np.linspace(0.02, 1, 120)
    expect = np.minimum(r / 0.15, 1.0) * (0.15 / np.maximum(r, 0.15)) ** 0.5
    seen = np.minimum(r / 0.15, 1.0) * 0.95
    grow = ease(n.since("u_dark|1", 0.3) / 3.0)
    k = max(2, int(120 * grow))
    S.line(np.stack([x0 + r[:k] * (x1 - x0), y1 - expect[:k] * (y1 - y0) * 0.85], 1), DIMGOLD, 2.0, a, dash=(8, 7))
    S.line(np.stack([x0 + r[:k] * (x1 - x0), y1 - seen[:k] * (y1 - y0) * 0.85], 1), IVORY, 2.4, a)
    label(S, x1 - 10, y1 - 0.5 * (y1 - y0) * 0.85 + 70, "expected from what we see", "仅凭可见物质的预期", a * grow, anchor="r", size=15, color=DIMGOLD)
    label(S, x1 - 10, y1 - 0.95 * (y1 - y0) * 0.85 - 40, "measured", "实测", a * grow, anchor="r", size=15, color=IVORY)
    b = n.ramp("u_dark|1", 1.0, -0.3) * 0 + n.ramp("u_dark", 1.0, 1.5) * n.fade("u_dark|3", 1.0)
    S.text(130, 110, "Vera Rubin, 1970s", 40, "title", IVORY, b, "l")
    S.text(132, 156, "薇拉·鲁宾 · 20世纪70年代", 20, "han", GOLD, b, "l", spacing=0.1)


def bullet(S, n):
    photo(S, "bullet", n, 1.6, 1.3, (0.52, 0.5), (0.5, 0.5))
    S.text(130, 120, "dark matter", 60, "title", IVORY, ease(n.u / 1.0), "l", shadow=0.6)
    S.text(132, 180, "暗物质", 26, "han", GOLD, ease(n.u / 1.0), "l", spacing=0.2)
    label(S, 130, H - 210, "the Bullet Cluster · Webb and Chandra", "子弹星系团 · 韦布与钱德拉", ease(n.u / 1.0), anchor="l", size=17)
    label(S, 130, 250, "blue: where the mass is", "蓝色：质量所在", ease((n.u - 1.0) / 1.0), anchor="l", size=16, color=(0.6, 0.75, 1.0))
    label(S, 130, 310, "pink: hot gas", "粉色：炽热气体", ease((n.u - 1.6) / 1.0), anchor="l", size=16, color=(1.0, 0.6, 0.8))


def budget(S, n):
    S.sky(sky.roll(sky_view(12.5 + 0.01 * n.u, 27), 0.01 * n.u), math.radians(60 - 0.4 * n.u), gain=0.3, mlim=6.5, star_gain=0.6)
    S.gradient(0, H, (0, 0, 0), 0.4, 0.4)
    parts = [("dark energy", "暗能量", 0.68, (0.35, 0.45, 0.75)), ("dark matter", "暗物质", 0.27, (0.55, 0.45, 0.65)), ("ordinary matter", "普通物质", 0.05, (1.0, 0.8, 0.45))]
    cx, cy, R = 760, CY - 30, 300
    a = ease(n.u / 1.0)
    start = -math.pi / 2 + 0.03 * n.u
    grow = ease(n.since("u_energy|1", -0.6) / 2.0)
    for i, (en, zh, f, col) in enumerate(parts):
        span = 2 * math.pi * f
        k = a if i == 0 else grow
        ang = np.linspace(start, start + span * k, max(3, int(160 * f)))
        S.line(np.stack([cx + R * np.cos(ang), cy + R * np.sin(ang)], 1), col, 60 if i < 2 else 74, 0.9 * k)
        mid = start + span / 2
        lx, ly = 1180, 300 + i * 170
        S.text(lx, ly, f"{round(f * 100)}%", 64, "title", col if i == 2 else IVORY, k, "l")
        label(S, lx + 160, ly - 10, en, zh, k, anchor="l", size=19, color=col)
        start += span
    c = n.ramp("u_energy|2", 1.0)
    S.circle(cx, cy, R + 80, (1.0, 0.8, 0.45), 1.2, 0.5 * c)
    S.text(cx, cy, "5%", 90, "title", (1.0, 0.85, 0.5), c)
    S.text(cx, cy + 70, "stars, planets, people", 22, "italic", IVORY, c)


def worlds(S, n):
    a = n.fade("u_worlds|2", 1.2, -0.3)
    if a > 0:
        photo(S, "trappist", n, 1.12, 1.0, alpha=a)
        S.text(W - 140, 160, "6,000+", 96, "title", IVORY, a * n.ramp("u_worlds|1", 1.0, 0.8), "r", shadow=0.6)
        label(S, W - 146, 230, "confirmed exoplanets", "颗已确认的系外行星", a * n.ramp("u_worlds|1", 1.0, 0.8), anchor="r", size=18)
    b = n.ramp("u_worlds|2", 1.2, -0.3)
    if b <= 0:
        return
    S.rect(0, 0, W, H, (0.005, 0.006, 0.012), b)
    # a transit: a planet crosses its star and the light dips
    sx, sy, sr = CX, 340, 190
    S.sphere("tex_sun", sx, sy, sr, body(spin=n.t * 0.05), (0, 0, 1), emissive=True, atmos=(1.0, 0.7, 0.4), thick=0.08, alpha=b, exposure=1.0)
    ph = clamp(n.since("u_worlds|2", 0.3) / 6.0)
    px = mix(sx - 480, sx + 480, ph)
    S.disc(px, sy + 40, 26, (0.02, 0.02, 0.03), b)
    x0, x1, y0 = 420, 1500, 820
    xs = np.linspace(0, 1, 300)
    pxs = mix(sx - 480, sx + 480, xs)
    inside = np.clip((sr - np.abs(pxs - sx)) / 26 + 0.5, 0, 1)
    flux = 1 - 0.018 * inside
    k = max(2, int(300 * ph))
    S.line(np.stack([x0 + xs[:k] * (x1 - x0), y0 - (flux[:k] - 0.97) * 6000], 1), IVORY, 2.2, b)
    S.line([(x0, y0 - 180 - 10), (x1, y0 - 180 - 10)], DIMGOLD, 1.0, 0.0)
    label(S, x0, y0 - 230, "starlight", "星光亮度", b, anchor="l", size=16)
    label(S, CX, y0 + 70, "a tiny dip as the planet passes", "行星经过时，星光微微变暗", b * ease((ph - 0.5) * 3), size=17)


def open_questions(S, n):
    photo(S, "stephan", n, 1.0, 1.35, (0.5, 0.5), (0.55, 0.42))
    label(S, 130, 120, "Stephan's Quintet · Webb", "斯蒂芬五重星系 · 韦布", ease(n.u / 1.0), anchor="l", size=19)


# ------------------------------------------------------------------ 8 your turn


def tonight(S, n):
    photo(S, "stargazer", n, 1.0, 1.12, (0.5, 0.45), (0.55, 0.4))


def binoculars(S, n):
    S.rect(0, 0, W, H, (0, 0, 0), 1)
    views = [("y_bino", 480, "the Moon", "月球"), ("y_bino|1", 960, "Jupiter's moons", "木星的卫星"), ("y_bino|2", 1440, "the Pleiades", "昴星团")]
    for i, (spot, x, en, zh) in enumerate(views):
        k = n.ramp(spot, 1.0, 0.3 if i == 0 else -0.2)
        if k <= 0:
            continue
        y, r = CY - 60, 215
        clip = (x, y, r)
        if i == 0:
            S.sphere("tex_moon", x, y, 190, body(tilt=0.1, spin=math.pi + 0.02 * n.t, lean=0.1), (0.95, 0.1, 0.3), ambient=0.006, alpha=k)
        elif i == 1:
            S.sky(sky_view(6, 23), math.radians(6), gain=0.0, mlim=10, star_gain=1.6, star_scale=1.4, centre=(x, y), alpha=k, clip=clip)
            S.sphere("tex_jupiter", x, y, 14, body(tilt=0.1, spin=n.t * 0.3), (0.3, 0.1, 0.95), limb=0.3, alpha=k)
            S.glow(x, y, 30, (1.0, 0.9, 0.75), 0.4 * k)
            for dx in (-64, -34, 41, 96):
                S.disc(x + dx * (1 + 0.02 * math.sin(n.t + dx)), y + dx * 0.03, 2.6, IVORY, k)
        else:
            S.sky(sky_view(3.79, 24.1), math.radians(10), gain=0.0, mlim=10.5, star_gain=3.6, centre=(x, y), alpha=k, star_scale=1.9, clip=clip)
        S.circle(x, y, r, GOLD, 1.2, 0.6 * k)
        label(S, x, y + r + 60, en, zh, k, size=19)


def ending(S, n):
    p = smooth(n.p)
    S.cover("alma_mw", (0.42, mix(0.45, 0.55, p)), mix(1.15, 1.0, p), 1.0)
    k = n.ramp("y_end|2", 1.6)
    S.gradient(0, H, (0, 0, 0), 0.0, 0.0)


def credit(S, n):
    S.cover("alma_mw", (0.42, 0.55), 1.0, 1.0, exposure=mix(1.0, 0.45, ease(n.u / 1.5)))
    a = ease((n.u - 0.3) / 1.2)
    S.text(CX, CY - 90, "Looking Up", 96, "title", IVORY, a, shadow=0.6)
    S.text(CX, CY + 0, "仰  望  星  空", 40, "hanlight", GOLD, a, spacing=0.1, shadow=0.6)
    S.line([(CX - 150, CY + 60), (CX + 150, CY + 60)], GOLD, 1.0, 0.6 * a)
    S.text(CX, CY + 110, "UIO  &  CLAUDE", 24, "sans", IVORY, a, spacing=0.3)
