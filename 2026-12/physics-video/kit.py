"""Pieces shared by the shots: time within a shot, labels, portraits, photographs, the Earth, water and field lines."""

import math
from functools import lru_cache

import numpy as np

import cues
from engine import AMBER, CYAN, DIMAMBER, IVORY, H, W, Camera, clamp, ease, mix, smooth
from timeline import when

CX, CY = W / 2, H / 2
DEG = math.pi / 180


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

    def window(self, a, b, rise=0.6, fall=0.6, sa=0.0, sb=0.0):
        """1 between two spoken moments, easing in and out."""
        return self.ramp(a, rise, sa) * (1 - self.ramp(b, fall, sb)) if b else self.ramp(a, rise, sa)

    @property
    def out(self):
        """Eases to 0 while the next shot dissolves in, so overlays leave with their shot and never dip to black."""
        return 1 - ease((self.t - self.b) / 0.75)


def lerp2(a, b, t):
    return (mix(a[0], b[0], t), mix(a[1], b[1], t))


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


# ------------------------------------------------------------------ type


def label(S, x, y, en, zh=None, alpha=1.0, anchor="m", size=21, color=AMBER, zcolor=IVORY):
    """A small letter-spaced label, English capitals over Chinese."""
    if alpha <= 0:
        return
    S.text(x, y, en.upper(), size, "sans", color, alpha, anchor, spacing=0.16, shadow=0.6)
    if zh:
        S.text(x, y + size * 1.55, zh, round(size * 0.95), "hansans", zcolor, alpha * 0.85, anchor, spacing=0.12, shadow=0.6)


def big(S, x, y, en, zh=None, alpha=1.0, anchor="m", size=64, color=IVORY):
    S.text(x, y, en, size, "serif", color, alpha, anchor, shadow=0.5)
    if zh:
        S.text(x, y + size * 0.98, zh, round(size * 0.5), "hanlight", AMBER, alpha, anchor, spacing=0.25, shadow=0.5)


def note(S, x, y, en, zh=None, alpha=1.0, anchor="m", size=30, color=IVORY):
    """A short line of explanation, italic English with Chinese beneath."""
    S.text(x, y, en, size, "italic", color, alpha, anchor, shadow=0.6)
    if zh:
        S.text(x, y + size * 1.25, zh, round(size * 0.72), "hansans", AMBER, alpha * 0.9, anchor, spacing=0.1, shadow=0.6)


def plate(S, x0, y0, x1, y1, alpha=1.0, edge=AMBER):
    """A dark glass panel with a hairline edge."""
    if alpha <= 0:
        return
    S.rect(x0, y0, x1, y1, (0.0, 0.0, 0.0), 0.55 * alpha)
    S.lines([[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], edge, 1.0, 0.45 * alpha, closed=True)


# ------------------------------------------------------------------ pictures


def photo(S, name, n, z0=1.0, z1=1.08, f0=(0.5, 0.5), f1=None, alpha=1.0, **kw):
    """A slow, eased camera move over a picture for the length of the shot."""
    p = smooth(n.p * 0.9 + 0.05)
    S.cover(name, lerp2(f0, f1 or f0, p), mix(z0, z1, p), alpha, **kw)


def portrait(S, name, x, y, h, alpha=1.0, en=None, zh=None, years=None, drift=0.0, uv=None):
    """A framed portrait with its name beneath."""
    if alpha <= 0:
        return
    tw, th = S.size(name)
    u0, v0, u1, v1 = uv or (0, 0, 1, 1)
    w = h * tw * (u1 - u0) / (th * (v1 - v0))
    S.rect(x - w / 2 - 14, y - h / 2 - 14, x + w / 2 + 14, y + h / 2 + 14, (0, 0, 0), 0.6 * alpha)
    d = drift * 0.02
    S.image(name, x, y, w, h, alpha=alpha, uv=(u0, v0 + d, u1, v1 - d), exposure=0.95)
    S.lines([[(x - w / 2 - 8, y - h / 2 - 8), (x + w / 2 + 8, y - h / 2 - 8), (x + w / 2 + 8, y + h / 2 + 8), (x - w / 2 - 8, y + h / 2 + 8)]],
            AMBER, 1.1, 0.6 * alpha, closed=True)
    if en:
        S.text(x, y + h / 2 + 52, en, 36, "serif", IVORY, alpha, shadow=0.6)
        if zh:
            S.text(x, y + h / 2 + 94, zh, 24, "han", AMBER, alpha * 0.9, spacing=0.2)
        if years:
            S.text(x, y + h / 2 + 130, years, 19, "sans", DIMAMBER, alpha * 0.9, spacing=0.2)
    return w


def framed(S, tex, x, y, h, alpha=1.0, uv=(0, 0, 1, 1), caption=None, zh=None):
    """A frame of footage or a picture texture in a thin border, with a small caption beneath."""
    if alpha <= 0:
        return
    tw, th = (tex.width, tex.height) if not isinstance(tex, str) else S.size(tex)
    w = h * tw * (uv[2] - uv[0]) / (th * (uv[3] - uv[1]))
    S.rect(x - w / 2 - 10, y - h / 2 - 10, x + w / 2 + 10, y + h / 2 + 10, (0, 0, 0), 0.7 * alpha)
    S.image(tex, x, y, w, h, alpha, uv=uv)
    S.lines([[(x - w / 2 - 5, y - h / 2 - 5), (x + w / 2 + 5, y - h / 2 - 5), (x + w / 2 + 5, y + h / 2 + 5), (x - w / 2 - 5, y + h / 2 + 5)]],
            AMBER, 1.0, 0.5 * alpha, closed=True)
    if caption:
        label(S, x, y + h / 2 + 44, caption, zh, alpha, size=18)
    return w


def earth(S, cx, cy, r, spin=0.0, tilt=0.35, sun=(-0.6, 0.35, 0.72), alpha=1.0, exposure=1.0):
    S.sphere("tex_earth", cx, cy, r, body(tilt, spin, -0.2), sun, atmos=(0.30, 0.55, 1.0), thick=0.028, alpha=alpha,
             night="tex_night", clouds="tex_clouds", cloud_turn=spin * 0.15, limb=0.25, exposure=exposure)


# ------------------------------------------------------------------ water


def drops_to_sources(drops, t, amp=0.05, k=52.0, speed=0.55, width=0.20, upto=None):
    """Water sources for drops that have landed by time t."""
    out = []
    for at, x, z, size in drops:
        if at <= t + 0.01:
            out.append((x, z, at, 0, amp * size, k, speed, width))
    return out[-24:]


def falling(drops, t, height=1.4):
    """The drop still in the air, as (x, y, z, r), or zeros."""
    for at, x, z, size in drops:
        fall = math.sqrt(2 * height / cues.G)
        if at - fall < t < at:
            y = 0.5 * cues.G * (at - t) ** 2
            return (x, y + 0.02, z, 0.022 * size ** 0.5)
    return (0, 0, 0, 0)


DUSK = dict(deep=(0.004, 0.010, 0.020), shallow=(0.30, 0.55, 0.78), sky=(0.09, 0.10, 0.15), key_dir=(-0.45, 0.35, 1.0), key_col=(1.5, 1.08, 0.70))


def card(S, n, key, numeral, en, zh):
    """A chapter card: drops on dark water beneath a numeral and the chapter's name."""
    drops = cues.CARD_DROPS[key]
    yaw = 0.15 * n.u
    cam = Camera((math.sin(yaw * DEG) * 3.4, 1.55 - 0.05 * n.p, math.cos(yaw * DEG) * 3.4), (0, 0, -0.4), 38)
    S.water(cam, drops_to_sources(drops, n.t), n.t, tiles=0.0, caustic=0.0012, extent=7.0, **DUSK)
    S.gradient(0, H, (0, 0, 0), 0.35, 0.05)
    k = ease((n.u - 0.5) / 1.2)
    a = k * (1 - ease((n.t - n.b + 0.2) / 0.9))
    S.text(CX, CY - 150, numeral, 34, "serif", AMBER, a, spacing=0.3, shadow=0.5)
    w = 150 * ease((n.u - 0.3) / 1.6)
    S.line([(CX - w, CY - 108), (CX + w, CY - 108)], AMBER, 1.1, 0.8 * a)
    S.text(CX, CY - 20, en, 100, "title", IVORY, a, shadow=0.5)
    S.text(CX, CY + 86, zh, 46, "hanlight", AMBER, a, spacing=0.35, shadow=0.5)


# ------------------------------------------------------------------ fields


def field_lines(charges, seeds, step=4.0, steps=700, stop=12.0, box=(0, 0, W, H)):
    """Trace field lines from seed points (x, y, direction) through point sources [(x, y, q)], all at once; polylines in pixels."""
    q = np.array(charges, "f8")
    p = np.array([s[:2] for s in seeds], "f8")
    sign = np.array([s[2] for s in seeds], "f8")[:, None]
    alive = np.ones(len(p), bool)
    path = [p.copy()]
    for k in range(steps):
        d = p[:, None, :] - q[None, :, :2]
        r2 = (d ** 2).sum(2)
        e = (q[None, :, 2:3] * d / np.maximum(r2, 1.0)[:, :, None] ** 1.5).sum(1)
        m = np.hypot(e[:, 0], e[:, 1])[:, None]
        p = np.where(alive[:, None], p + sign * e / np.maximum(m, 1e-12) * step, p)
        if k > 3:
            alive &= ~(r2 < stop * stop).any(1)
        alive &= (p[:, 0] > box[0] - 200) & (p[:, 0] < box[2] + 200) & (p[:, 1] > box[1] - 200) & (p[:, 1] < box[3] + 200)
        path.append(np.where(alive[:, None], p, np.nan))
        if not alive.any():
            break
    arr = np.array(path)
    out = []
    for i in range(len(seeds)):
        line = arr[:, i]
        line = line[~np.isnan(line).any(1)]
        out.append(line)
    return out


def around(x, y, r, k, phase=0.0, sign=1):
    return [(x + r * math.cos(phase + 2 * math.pi * i / k), y + r * math.sin(phase + 2 * math.pi * i / k), sign) for i in range(k)]


def grow(line, f):
    """The first fraction f of a polyline, cut smoothly."""
    if f >= 1:
        return line
    if f <= 0 or len(line) < 2:
        return line[:1]
    seg = np.hypot(*np.diff(line, axis=0).T)
    run = np.concatenate([[0], np.cumsum(seg)])
    cut = f * run[-1]
    i = np.searchsorted(run, cut)
    i = max(1, min(i, len(line) - 1))
    a = (cut - run[i - 1]) / max(1e-9, seg[i - 1])
    return np.vstack([line[:i], line[i - 1] + (line[i] - line[i - 1]) * a])


def arrowheads(S, line, every, color, alpha, size=9.0, offset=0.0):
    """Small chevrons along a polyline, pointing along it."""
    seg = np.hypot(*np.diff(line, axis=0).T)
    run = np.concatenate([[0], np.cumsum(seg)])
    for s in np.arange(offset % every + every * 0.5, run[-1] - every * 0.3, every):
        i = max(1, min(np.searchsorted(run, s), len(line) - 1))
        p = line[i]
        d = line[i] - line[i - 1]
        L = np.hypot(*d)
        if L < 1e-6:
            continue
        u = d / L
        nrm = np.array([-u[1], u[0]])
        S.line([p - u * size + nrm * size * 0.6, p, p - u * size - nrm * size * 0.6], color, 1.4, alpha)


@lru_cache(None)
def gas(n, seed, box, speed, t_len, dt=1 / 60, radius=0.0):
    """Particles bouncing in a box (x0, y0, x1, y1): positions (frames, n, 2) at dt, elastic walls, no collisions."""
    rng = np.random.default_rng(seed)
    x0, y0, x1, y1 = box
    p = np.stack([rng.uniform(x0, x1, n), rng.uniform(y0, y1, n)], 1)
    a = rng.uniform(0, 2 * math.pi, n)
    s = speed * np.sqrt(rng.chisquare(2, n) / 2)
    v = np.stack([np.cos(a), np.sin(a)], 1) * s[:, None]
    frames = []
    for _ in range(int(t_len / dt) + 2):
        frames.append(p.copy())
        p = p + v * dt
        for k, (lo, hi) in enumerate(((x0, x1), (y0, y1))):
            low, high = p[:, k] < lo, p[:, k] > hi
            p[low, k] = 2 * lo - p[low, k]
            p[high, k] = 2 * hi - p[high, k]
            v[low | high, k] *= -1
    return np.array(frames)
