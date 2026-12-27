"""Pieces the shots share: time within a shot, the looks of the eras, labels for works, mounted prints, starfields,
the Moon as each age drew it, chapter cards, counters and typed text."""

import math
from functools import lru_cache

import numpy as np

from engine import AMBER, CYAN, DIMAMBER, IVORY, H, W, clamp, ease, mix, smooth
from timeline import when

CX, CY = W / 2, H / 2
DEG = math.pi / 180
PAPER = (0.90, 0.84, 0.70)
INKBROWN = (0.16, 0.10, 0.06)
PHOSPHOR = (0.35, 1.0, 0.55)
NEON = (1.0, 0.25, 0.75)

# The look of each era, laid over its pictures after they are drawn (the captions stay clean).
LOOKS = {
    "night": {"cool": 0.15},
    "worlds": {"paper": 0.85},
    "prometheus": {"paper": 0.25, "cool": 0.45},
    "voyages": {"paper": 0.62},
    "machines": {"silent": 0.92},
    "golden": {"pulp": 0.55},
    "inner": {"kodak": 0.65},
    "cyber": {"crt": 0.75},
    "many": {},
}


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
        """Eases to 0 while the next shot dissolves in."""
        return 1 - ease((self.t - self.b) / 0.75)

    def intro(self, delay=0.0, length=0.9):
        return ease((self.u - delay) / length)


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
    return rot("y", turn) @ rot("z", lean) @ rot("x", tilt) @ rot("y", spin)


# ------------------------------------------------------------------ backgrounds


def paper(S, tone=PAPER, alpha=1.0):
    S.rect(0, 0, W, H, tone, alpha)


@lru_cache(None)
def _stars(seed, count, w, h):
    g = np.random.default_rng(seed)
    xy = g.uniform([0, 0], [w, h], (count, 2))
    mag = g.power(3.0, count)
    col = np.array([[0.75, 0.85, 1.0], [1.0, 0.95, 0.85], [1.0, 0.82, 0.62]])[g.integers(0, 3, count)]
    tw = g.uniform(0, 6.28, count)
    return xy, mag, col, tw


def stars(S, t, seed=1, count=900, alpha=1.0, drift=(0.0, 0.0), scale=1.0):
    """A field of stars that twinkle faintly and drift with the camera."""
    xy, mag, col, tw = _stars(seed, count, W * 1.3, H * 1.3)
    p = xy - (W * 0.15, H * 0.15) + np.array(drift) * t
    p[:, 0] %= W * 1.3
    p[:, 1] %= H * 1.3
    p -= (W * 0.15, H * 0.15)
    bright = (0.15 + 0.85 * (1 - mag) ** 3) * (0.85 + 0.15 * np.sin(tw + t * 1.7)) * alpha
    S.points(p, col, (1.6 + 3.2 * (1 - mag) ** 2) * scale, bright * 1.3)


def night(S, top=(0.006, 0.010, 0.026), bottom=(0.020, 0.028, 0.060)):
    S.rect(0, 0, W, H, bottom)
    S.gradient(0, H, top, 1.0, 0.0)


# ------------------------------------------------------------------ type


def label(S, x, y, title, meta=None, zh=None, alpha=1.0, anchor="l", face="italic", size=40, color=IVORY, accent=AMBER, shadow=0.7):
    """A work's label: its title, then author and year in small capitals, then the Chinese."""
    if alpha <= 0.002:
        return
    S.text(x, y, title, size, face, color, alpha, anchor, shadow=shadow)
    yy = y + size * 0.95
    if meta:
        S.text(x, yy, meta.upper(), round(size * 0.46), "sans", accent, alpha, anchor, spacing=0.18, shadow=shadow)
        yy += size * 0.82
    if zh:
        S.text(x, yy, zh, round(size * 0.55), "hansans", color, alpha * 0.9, anchor, spacing=0.08, shadow=shadow)


def caps(S, x, y, en, zh=None, alpha=1.0, anchor="m", size=22, color=AMBER, zcolor=IVORY, shadow=0.6):
    """A small letter-spaced note, English capitals over Chinese."""
    if alpha <= 0.002:
        return
    S.text(x, y, en.upper(), size, "sans", color, alpha, anchor, spacing=0.18, shadow=shadow)
    if zh:
        S.text(x, y + size * 1.6, zh, round(size * 1.0), "hansans", zcolor, alpha * 0.88, anchor, spacing=0.1, shadow=shadow)


def typed(S, x, y, text, k, size, face="term", color=PHOSPHOR, alpha=1.0, anchor="l", cursor=True, t=0.0, add=False, spacing=0.0):
    """Text typed out: k is the share of its letters shown."""
    n = int(round(len(text) * clamp(k)))
    shown = text[:n]
    w = S.text(x, y, shown, size, face, color, alpha, anchor, add=add, spacing=spacing) if shown else 0
    if cursor and (math.sin(t * 6.0) > 0 or k < 1):
        cx = (x + w + size * 0.15) if anchor == "l" else x + w / 2 + size * 0.15
        S.rect(cx, y - size * 0.35, cx + size * 0.45, y + size * 0.35, color, alpha * 0.9)


def counter(S, x, y, a, b, k, size, face, color, alpha=1.0, sep=","):
    """A number running from a to b as k goes from 0 to 1, quickly at first and slowing to a stop."""
    v = int(round(a + (b - a) * (1 - (1 - clamp(k)) ** 3)))
    s = f"{v:,}".replace(",", sep) if sep else str(v)
    S.text(x, y, s, size, face, color, alpha, "m", shadow=0.5)
    return v


# ------------------------------------------------------------------ pictures


def framesize(S, name, h, uv=(0, 0, 1, 1)):
    tw, th = (name.width, name.height) if not isinstance(name, str) else S.size(name)
    return h * tw * (uv[2] - uv[0]) / (th * (uv[3] - uv[1]))


def plate(S, name, x, y, h, alpha=1.0, mount="dark", uv=(0, 0, 1, 1), border=None, shadow=0.55, angle=0.0, **kw):
    """A picture mounted on the page: dark glass, a cream mat, or printed straight onto paper."""
    if alpha <= 0.002:
        return 0
    w = framesize(S, name, h, uv)
    if mount == "print":  # an engraving printed onto the paper beneath
        S.image(name, x, y, w, h, alpha, uv=uv, mul=True, angle=angle, **kw)
        return w
    pad = 16 if mount == "mat" else 10
    S.rect(x - w / 2 - pad + 8, y - h / 2 - pad + 12, x + w / 2 + pad + 8, y + h / 2 + pad + 12, (0, 0, 0), shadow * alpha)
    if mount == "mat":
        S.rect(x - w / 2 - pad, y - h / 2 - pad, x + w / 2 + pad, y + h / 2 + pad, (0.94, 0.90, 0.80), alpha)
    else:
        S.rect(x - w / 2 - pad, y - h / 2 - pad, x + w / 2 + pad, y + h / 2 + pad, (0.02, 0.02, 0.025), 0.8 * alpha)
    S.image(name, x, y, w, h, alpha, uv=uv, angle=angle, **kw)
    if border or mount == "dark":
        e = 5
        S.lines([[(x - w / 2 - e, y - h / 2 - e), (x + w / 2 + e, y - h / 2 - e), (x + w / 2 + e, y + h / 2 + e), (x - w / 2 - e, y + h / 2 + e)]],
                border or AMBER, 1.0, 0.45 * alpha, closed=True)
    return w


def kenburns(S, name, n, z0=1.0, z1=1.08, f0=(0.5, 0.5), f1=None, alpha=1.0, box=None, **kw):
    """A slow, eased move over a picture for the length of the shot."""
    p = smooth(n.p * 0.9 + 0.05)
    S.cover(name, lerp2(f0, f1 or f0, p), mix(z0, z1, p), alpha, box=box, **kw)


def drift(n, amount=12.0):
    """A small, slow sideways float for mounted prints."""
    return amount * (smooth(n.p) - 0.5)


# ------------------------------------------------------------------ the Moon, as each age drew it

SUN = (-0.42, 0.22, 0.88)


def moon(S, style, x, y, r, t=0.0, alpha=1.0, sun=SUN):
    """The Moon in the manner of an era: engraved, storm, victorian, melies, pulp, photo, wire or modern."""
    if alpha <= 0.002:
        return
    spin = 0.02 * t
    b = body(0.10, -0.12 + spin, 0.08)  # the near side, as we always see it
    if style == "engraved":
        S.sphere("tex_moon", x, y, r, b, sun, alpha=alpha, mode=1, ink=INKBROWN, paper=PAPER, pitch=max(40.0, r / 2.1), ambient=0.05, limb=0.3)
    elif style == "storm":
        S.glow(x, y, r * 2.4, (0.35, 0.45, 0.62), 0.30 * alpha)
        S.sphere("tex_moon", x, y, r, b, (0.55, 0.35, 0.75), alpha=alpha, exposure=0.62, ambient=0.02, limb=0.25)
        clouds_over(S, x, y, r, t, alpha)
    elif style == "victorian":
        S.glow(x, y, r * 1.8, (1.0, 0.9, 0.7), 0.22 * alpha)
        S.disc(x, y, r, (0.05, 0.05, 0.05), alpha)
        S.image("moonplate", x, y, r * 2.3, r * 2.3, alpha=alpha, uv=MOONPLATE, clip=(x, y, r))
    elif style == "melies":
        S.image("melies_face", x, y, height=r * 2.6, alpha=alpha, clip=(x, y, r * 1.0))
    elif style == "pulp":
        S.sphere("tex_moon", x, y, r, b, sun, alpha=alpha, mode=2, ink=(0.10, 0.12, 0.42), paper=(1.0, 0.80, 0.30), pitch=max(7.0, r / 22), ambient=0.08)
    elif style == "photo":
        S.glow(x, y, r * 1.5, (0.9, 0.85, 0.75), 0.12 * alpha)
        S.sphere("tex_moon", x, y, r, b, sun, alpha=alpha, exposure=1.05, ambient=0.01, limb=0.15)
    elif style == "wire":
        wire_sphere(S, x, y, r, t, PHOSPHOR, alpha)
    else:  # modern
        S.glow(x, y, r * 1.7, (0.75, 0.82, 1.0), 0.14 * alpha)
        S.sphere("tex_moon", x, y, r, b, (-0.35, 0.25, 0.9), alpha=alpha, exposure=1.1, ambient=0.015, limb=0.12)


@lru_cache(None)
def cloud_rgba(seed, w=768, h=256):
    """A soft band of storm cloud: layered noise, dark and ragged, fading out at its edges."""
    g = np.random.default_rng(seed)
    acc = np.zeros((h, w))
    for octave in range(6):
        k = 2 ** octave
        n = g.random((3 * k + 2, 8 * k + 2))
        from PIL import Image as _I
        acc += np.asarray(_I.fromarray((n * 255).astype("u1")).resize((w, h), _I.BICUBIC), "f4") / 255 / (1.7 ** octave)
    acc /= acc.max()
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.clip(1 - ((xx - w / 2) / (w / 2)) ** 2, 0, 1) * np.clip(1 - ((yy - h / 2) / (h / 2)) ** 2, 0, 1)
    a = np.clip((acc - 0.45) * 2.6, 0, 1) * edge ** 0.8
    rgba = np.zeros((h, w, 4), "u1")
    rgba[..., :3] = (np.stack([0.05 + 0.10 * acc, 0.055 + 0.11 * acc, 0.08 + 0.13 * acc], -1) * 255).astype("u1")
    rgba[..., 3] = (a * 255).astype("u1")
    return rgba


def clouds_over(S, x, y, r, t, alpha):
    """Storm clouds drifting across a Moon."""
    for k, (dy, speed, scale) in enumerate(((-0.5, 14, 1.0), (0.15, 22, 1.25), (0.7, 10, 0.9), (-0.05, 30, 1.5))):
        tex = S.picture(("cloud", k), cloud_rgba(k + 3))
        w = r * 2.8 * scale
        f = ((t * speed / 250 + k * 0.29) % 1.0)
        cx = x + (f - 0.5) * 2.4 * r
        S.image(tex, cx, y + dy * r, w, w / 3, 0.92 * alpha * math.sin(math.pi * f))


def wire_sphere(S, x, y, r, t, color, alpha=1.0, n_lat=9, n_lon=14, width=1.6):
    """A wireframe globe as a vector display draws it: only the near side's lines."""
    lines = []
    tilt = 0.35
    turn = t * 0.25
    def project(lat, lon):
        v = np.stack([np.cos(lat) * np.sin(lon + turn), np.sin(lat), np.cos(lat) * np.cos(lon + turn)], -1)
        c, s = math.cos(tilt), math.sin(tilt)
        yv = v[..., 1] * c - v[..., 2] * s
        zv = v[..., 1] * s + v[..., 2] * c
        p = np.stack([x + r * v[..., 0], y - r * yv], -1)
        p[zv < -0.02] = np.nan
        return p
    for i in range(1, n_lat):
        lat = -math.pi / 2 + i * math.pi / n_lat
        lines.append(project(np.full(120, lat), np.linspace(0, 2 * math.pi, 120)))
    for j in range(n_lon):
        lon = j * 2 * math.pi / n_lon
        lines.append(project(np.linspace(-math.pi / 2, math.pi / 2, 80), np.full(80, lon)))
    S.lines(lines, color, width, alpha, add=True)
    S.circle(x, y, r, color, width * 1.2, alpha, add=True)
    S.glow(x, y, r * 1.3, color, 0.10 * alpha)


# where the Moon's disc sits in Bayard and de Neuville's plate, in picture units, with a little margin
MOONPLATE = (0.517 - 0.172, 0.440 - 0.239, 0.517 + 0.172, 0.440 + 0.239)

ERAS = ["engraved", "storm", "victorian", "melies", "pulp", "photo", "wire", "modern"]
ERA_YEARS = ["1634", "1818", "1865", "1902", "1926", "1969", "1984", "2026"]


# ------------------------------------------------------------------ chapter cards

CARDS = {
    "worlds": dict(numeral="I", moon="engraved", face="fell", zface="han", bg="paper", color=INKBROWN, accent=(0.45, 0.24, 0.10)),
    "prometheus": dict(numeral="II", moon="storm", face="bodoni", zface="han", bg="night", color=IVORY, accent=(0.70, 0.78, 0.95)),
    "voyages": dict(numeral="III", moon="victorian", face="playfair", zface="hanbold", bg="hetzel", color=(1.0, 0.86, 0.50), accent=(1.0, 0.80, 0.45)),
    "machines": dict(numeral="IV", moon="melies", face="deco", zface="hanlight", bg="intertitle", color=IVORY, accent=IVORY),
    "golden": dict(numeral="V", moon="pulp", face="pulp", zface="hansansbold", bg="pulp", color=(1.0, 0.86, 0.20), accent=(1.0, 0.35, 0.20)),
    "inner": dict(numeral="VI", moon="photo", face="space", zface="hansans", bg="night", color=IVORY, accent=(1.0, 0.62, 0.30)),
    "cyber": dict(numeral="VII", moon="wire", face="term", zface="hansans", bg="black", color=PHOSPHOR, accent=NEON),
    "many": dict(numeral="VIII", moon="modern", face="title", zface="hanlight", bg="night", color=IVORY, accent=AMBER),
}


def card(S, n, key, en, zh, years):
    c = CARDS[key]
    t = n.u
    if c["bg"] == "paper":
        paper(S)
    elif c["bg"] == "hetzel":  # red cloth with gold stamping, like Hetzel's bindings
        S.rect(0, 0, W, H, (0.42, 0.05, 0.05))
        S.gradient(0, H, (0.12, 0.0, 0.0), 0.0, 0.7)
        g = (0.95, 0.74, 0.36)
        for k, inset in enumerate((60, 76)):
            S.lines([[(inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset)]], g, 2.2 if k == 0 else 1.0, 0.85, closed=True)
        for cx, cy in ((76, 76), (W - 76, 76), (76, H - 76), (W - 76, H - 76)):
            S.circle(cx, cy, 16, g, 1.6, 0.8)
            S.disc(cx, cy, 5, g, 0.9)
    elif c["bg"] == "intertitle":  # a black intertitle in an Art Deco border
        S.rect(0, 0, W, H, (0.02, 0.02, 0.02))
        g = (0.92, 0.90, 0.84)
        S.lines([[(250, 110), (W - 250, 110), (W - 250, H - 110), (250, H - 110)]], g, 2.0, 0.9, closed=True)
        S.lines([[(266, 126), (W - 266, 126), (W - 266, H - 126), (266, H - 126)]], g, 1.0, 0.7, closed=True)
        for sx in (-1, 1):
            for k in range(5):
                x0 = CX + sx * (420 + k * 26)
                S.line([(x0, H - 230), (x0, H - 230 - 60 + k * 10)], g, 1.4, 0.7)
    elif c["bg"] == "pulp":  # a cover's sunburst in two inks
        S.rect(0, 0, W, H, (0.05, 0.08, 0.32))
        rays = [[(W * 0.32, H * 0.42), (W * 0.32 + 2400 * math.cos(a), H * 0.42 + 2400 * math.sin(a)),
                 (W * 0.32 + 2400 * math.cos(a + 0.09), H * 0.42 + 2400 * math.sin(a + 0.09))] for a in np.arange(0, 6.28, 0.18) + 0.02 * t]
        for ray in rays:
            S.fill(ray, (0.10, 0.16, 0.55), 0.8)
    elif c["bg"] == "black":
        S.rect(0, 0, W, H, (0.0, 0.035, 0.02))
        S.glow(W * 0.32, H * 0.42, 700, (0.1, 0.4, 0.2), 0.25)
    else:
        night(S)
        stars(S, t, seed=hash(key) % 997, count=700, alpha=0.8, drift=(-4, 0))
    # the Moon of the age
    mx, my, mr = (W * 0.32, H * 0.42, 250) if key != "machines" else (W * 0.5, H * 0.40, 170)
    a = ease(t / (0.6 if key == "cyber" else 1.4))
    rise = 30 * (1 - ease(t / 3.0))
    if key == "machines":
        moon(S, "melies", mx, my + rise, mr, t, a)
    else:
        moon(S, c["moon"], mx, my + rise, mr, t, a)
    if key == "golden":
        rocket(S, mx + 330 - 60 * n.p, my - 220 + 40 * n.p, 1.0, a, t)
    if key == "prometheus":
        flash = max([0.0] + [math.exp(-max(0.0, n.t - L) * 9) * (n.t >= L) for L in [n.a + 1.2]])
        S.rect(0, 0, W, H, (0.8, 0.85, 1.0), 0.35 * flash)
    # the words
    k = ease((t - 0.7) / 1.2) * (1 - ease((n.t - n.b + 0.1) / 0.8))
    tx = W * 0.62 if key != "machines" else CX
    ty = H * 0.38 if key != "machines" else H * 0.70
    anchor = "l" if key != "machines" else "m"
    S.text(tx, ty - 110, c["numeral"], 40, c["face"] if key not in ("cyber",) else "term", c["accent"], k, anchor, spacing=0.25, shadow=0.4)
    big = {"term": 120, "deco": 92, "pulp": 92, "space": 66, "playfair": 96, "fell": 100, "bodoni": 96}.get(c["face"], 104)
    room = (W - 110 - tx) if anchor == "l" else W - 520
    big = int(min(big, big * room / max(1, S.measure(en, big, c["face"]))))
    S.text(tx, ty, en, big, c["face"], c["color"], k, anchor, shadow=0.4 if c["bg"] != "paper" else 0.0)
    zy = ty + max(big * 0.95, 82)
    S.text(tx, zy, zh, 50, c["zface"], c["color"], k * 0.92, anchor, spacing=0.3, shadow=0.4 if c["bg"] != "paper" else 0.0)
    S.text(tx, zy + 78, years, 28, "sans", c["accent"], k * 0.9, anchor, spacing=0.25, shadow=0.4 if c["bg"] != "paper" else 0.0)
    if key == "cyber":
        typed(S, tx, zy + 140, "> _", 1.0, 40, "term", PHOSPHOR, k, cursor=True, t=t)


def rocket(S, x, y, s, alpha, t, angle=-0.6):
    """A pulp rocket: a silver hull, red fins and a flame."""
    if alpha <= 0.002:
        return
    c, si = math.cos(angle), math.sin(angle)
    def tr(pts):
        return [(x + s * (px * c - py * si), y + s * (px * si + py * c)) for px, py in pts]
    hull = [(0, -110)] + [(36 * math.sin(a), -110 + 150 * (1 - math.cos(a)) / 1.0) for a in np.linspace(0.1, 1.5, 10)] + [(34, 90), (-34, 90)] + \
           [(-36 * math.sin(a), -110 + 150 * (1 - math.cos(a))) for a in np.linspace(1.5, 0.1, 10)]
    flick = 1 + 0.15 * math.sin(t * 40) + 0.1 * math.sin(t * 23)
    S.fill(tr([(-22, 92), (22, 92), (0, 92 + 120 * flick)]), (1.0, 0.75, 0.2), alpha, add=True)
    S.fill(tr([(-12, 92), (12, 92), (0, 92 + 70 * flick)]), (1.0, 0.95, 0.7), alpha, add=True)
    for side in (-1, 1):
        S.fill(tr([(side * 30, 30), (side * 78, 110), (side * 30, 84)]), (0.85, 0.12, 0.10), alpha)
    S.fill(tr(hull), (0.80, 0.82, 0.86), alpha)
    S.fill(tr([(6, -80), (20, -20), (20, 60), (8, 70)]), (1.0, 1.0, 1.0), 0.35 * alpha)
    S.disc(*tr([(0, -30)])[0], 12 * s, (0.15, 0.45, 0.85), alpha)
    S.circle(*tr([(0, -30)])[0], 13 * s, (0.95, 0.9, 0.8), 2.0, alpha)
