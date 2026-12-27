"""The particle stage.

Every picture in the film is made of the same N points of light. A shot asks for "parts": sets of
target positions and colours taken from photographs, type, data or geometry. Between shots, and when a
part enters, each point flies from where it was to its new place along a swirling path, so pictures
settle out of noise and dissolve back into it. Points not used by a shot drift as faint dust.

Crisp type, thin lines and captions are drawn over the points afterwards.
"""

import json
import math
import os
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

os.chdir(Path(__file__).resolve().parent)

W, H = 1920, 1080
N = 64000
IVORY = (1.0, 0.93, 0.82)
AMBER = (1.0, 0.68, 0.30)
CYAN = (0.40, 0.82, 1.0)
ROSE = (1.0, 0.42, 0.50)
GREEN = (0.50, 0.92, 0.62)
VIOLET = (0.70, 0.58, 1.0)
GREY = (0.55, 0.58, 0.64)
GOLD_ZH = (0.95, 0.80, 0.52)
BG_TOP, BG_BOTTOM = np.array([0.010, 0.014, 0.030], "f4"), np.array([0.020, 0.018, 0.034], "f4")


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def ease_arr(x):
    x = np.clip(x, 0, 1)
    return x * x * x * (x * (6 * x - 15) + 10)


def mix(a, b, t):
    return a + (b - a) * t


def window(t, a, b, rise=0.5, fall=0.5):
    return ease((t - a) / rise) * ease((b - t) / fall)


# ------------------------------------------------------------------ type

FACES = {
    "sans": ("Inter", 420), "sansb": ("Inter", 640), "sansl": ("Inter", 300),
    "serif": ("Newsreader", 400), "serifl": ("Newsreader", 300), "serifb": ("Newsreader", 600),
    "italic": ("Newsreader-Italic", 400),
    "mono": ("JetBrainsMono", 420), "monob": ("JetBrainsMono", 700),
    "zh": ("NotoSansSC", 480), "zhb": ("NotoSansSC", 700), "zhl": ("NotoSansSC", 350), "zhserif": ("NotoSerifSC", 500),
}


@lru_cache(None)
def font(face, size):
    name, weight = FACES[face]
    f = ImageFont.truetype(f"build/fonts/{name}.ttf", size)
    try:
        axes = f.get_variation_axes()
        vals = []
        for a in axes:
            tag = a.get("name", b"")
            tag = tag.decode() if isinstance(tag, bytes) else str(tag)
            if "eight" in tag or tag.lower() == "wght":
                vals.append(clamp(weight, a["minimum"], a["maximum"]))
            elif "ptical" in tag or tag.lower() == "opsz":
                vals.append(clamp(size, a["minimum"], a["maximum"]))
            else:
                vals.append(a["default"])
        f.set_variation_by_axes(vals)
    except OSError:
        pass
    return f


@lru_cache(None)
def charset(name):
    return set(map(chr, TTFont(f"build/fonts/{name}.ttf").getBestCmap()))


def face_for(c, face):
    """Chinese characters fall back to Noto Sans SC; anything else must exist in the face."""
    name = FACES[face][0]
    if c in charset(name):
        return face
    for alt in ("zh", "sans"):
        if c in charset(FACES[alt][0]):
            return alt
    raise ValueError(f"no glyph for {c!r}")


def runs(text, face):
    out = []
    for c in text:
        f = face if c == " " else face_for(c, face)
        if out and out[-1][0] == f:
            out[-1][1] += c
        else:
            out.append([f, c])
    return out


@lru_cache(4000)
def type_mask(text, face, size, spacing=0.0):
    """Alpha mask of one line of type; baseline at 1.2 * size from the top. Returns (mask, baseline)."""
    pieces, x = [], 0.0
    for f, part in runs(text, face):
        fz = font(f, size)
        if spacing:
            for c in part:
                pieces.append((fz, c, x))
                x += fz.getlength(c) + spacing
        else:
            pieces.append((fz, part, x))
            x += fz.getlength(part)
    pad = int(size * 0.25) + 2
    w = max(4, int(math.ceil(x - spacing)) + 2 * pad)
    h = int(size * 1.6) + 2 * pad
    im = Image.new("L", (w, h))
    d = ImageDraw.Draw(im)
    base = pad + int(size * 1.2)
    for fz, part, at in pieces:
        d.text((pad + at, base), part, 255, fz, anchor="ls")
    return np.asarray(im, "f4") / 255, base


@lru_cache(3000)
def type_sprite(text, face, size, color, spacing=0.0, shadow=0.0):
    """Premultiplied RGBA sprite, and its baseline row."""
    a, base = type_mask(text, face, size, spacing)
    if shadow:
        p = int(shadow * 2.5)
        a = np.pad(a, p)
        base += p
        soft = cv2.GaussianBlur(a, (0, 0), shadow)
        under = np.clip(soft * 1.8, 0, 0.75)
    rgb = a[..., None] * np.array(color, "f4")
    alpha = np.maximum(a, under) if shadow else a
    return np.dstack([rgb, alpha]).astype("f4"), base


def text_width(text, face, size, spacing=0.0):
    return sum(font(f, size).getlength(p) + spacing * len(p) for f, p in runs(text, face)) - spacing


# ------------------------------------------------------------------ point sources

def _rng(*key):
    return np.random.default_rng(abs(hash(key)) % (2 ** 32))


def sample_mask(weight, n, seed=0):
    """n positions (x, y in mask pixels) drawn with probability proportional to weight, jittered within pixels."""
    w = np.asarray(weight, "f8").ravel()
    total = w.sum()
    r = np.random.default_rng(seed)
    if total <= 0:
        return r.random((n, 2)) * (weight.shape[1], weight.shape[0])
    idx = r.choice(w.size, n, p=w / total)
    y, x = np.divmod(idx, weight.shape[1])
    return np.stack([x + r.random(n), y + r.random(n)], 1)


@lru_cache(None)
def picture(name):
    from assets import picture_path

    im = cv2.imdecode(np.fromfile(str(picture_path(name)), "u1"), cv2.IMREAD_COLOR)[..., ::-1]
    if max(im.shape[:2]) > 2000:
        k = 2000 / max(im.shape[:2])
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    return im.astype("f4") / 255


def picture_box(name, cx, cy, h, crop=None):
    im = picture(name)
    ih, iw = im.shape[:2]
    if crop:
        iw, ih = iw * (crop[2] - crop[0]), ih * (crop[3] - crop[1])
    w = h * iw / ih
    return cx - w / 2, cy - h / 2, w, h


@lru_cache(64)
def photo_points(name, cx, cy, h, n, crop=None, mode="light", gamma=1.3, edge=0.35, tone=0.55, floor=0.02, oval=0.0):
    """Points sampled from a picture: bright areas (mode "light") or dark lines (mode "dark") draw more points."""
    im = picture(name)
    if crop:
        ih, iw = im.shape[:2]
        im = im[int(crop[1] * ih):int(crop[3] * ih), int(crop[0] * iw):int(crop[2] * iw)]
    x0, y0, w, hh = picture_box(name, cx, cy, h, crop)
    k = 700 / max(im.shape[:2])
    small = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    lum = small @ np.array([0.3, 0.59, 0.11], "f4")
    if mode == "dark":
        lum = 1 - lum
    lum = np.clip((lum - lum.min()) / (np.ptp(lum) + 1e-6), 0, 1)
    gx = cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3)
    mag = np.hypot(gx, gy)
    mag /= np.percentile(mag, 99) + 1e-6
    weight = np.clip(lum ** gamma * (1 - edge) + np.clip(mag, 0, 1) * edge, 0, None) + floor
    if oval:
        yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
        d = ((xx / lum.shape[1] - 0.5) / 0.5) ** 2 + ((yy / lum.shape[0] - 0.5) / 0.5) ** 2
        weight *= np.clip((1 - d) / oval, 0, 1)
    pts = sample_mask(weight, n, seed=hash((name, n)) % 9999)
    ix = np.clip(pts[:, 0].astype(int), 0, small.shape[1] - 1)
    iy = np.clip(pts[:, 1].astype(int), 0, small.shape[0] - 1)
    col = small[iy, ix]
    grey = col.mean(1, keepdims=True)
    col = mix(col, grey * np.array(IVORY, "f4"), tone)
    if mode == "dark":
        col = np.tile(np.array(IVORY, "f4"), (n, 1)) * 0.9
    col = col / (col.max(1, keepdims=True) + 0.15) * 1.0
    pts = pts / (small.shape[1], small.shape[0]) * (w, hh) + (x0, y0)
    return pts.astype("f4"), col.astype("f4")


@lru_cache(256)
def text_points(text, face, size, cx, cy, n, color=IVORY, anchor="m", spacing=0.0):
    """Points filling a line of type; (cx, cy) is the centre of its baseline (anchor "m"), or its left end ("l")."""
    a, base = type_mask(text, face, size, spacing)
    pts = sample_mask(a ** 1.5, n, seed=hash((text, n)) % 9999)
    pad = int(size * 0.25) + 2
    width = a.shape[1] - 2 * pad
    x0 = cx - pad - (width / 2 if anchor == "m" else width if anchor == "r" else 0)
    pts = pts + (x0, cy - base)
    return pts.astype("f4"), np.tile(np.array(color, "f4"), (n, 1))


def polyline_points(pts, n, color=IVORY, jitter=1.2, seed=0):
    """Points spread evenly along a polyline (n, 2)."""
    p = np.asarray(pts, "f8")
    seg = np.hypot(*np.diff(p, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    r = np.random.default_rng(seed)
    u = np.sort(r.random(n)) * cum[-1]
    k = np.clip(np.searchsorted(cum, u, side="right") - 1, 0, len(seg) - 1)
    f = (u - cum[k]) / np.maximum(seg[k], 1e-9)
    out = p[k] + (p[k + 1] - p[k]) * f[:, None] + r.normal(0, jitter, (n, 2))
    return out.astype("f4"), np.tile(np.array(color, "f4"), (n, 1))


def ring_points(cx, cy, r, n, color=IVORY, jitter=1.2, a0=0.0, a1=2 * math.pi, seed=0):
    rr = np.random.default_rng(seed)
    a = a0 + (a1 - a0) * rr.random(n)
    pts = np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1) + rr.normal(0, jitter, (n, 2))
    return pts.astype("f4"), np.tile(np.array(color, "f4"), (n, 1))


def disc_points(cx, cy, r, n, color=IVORY, seed=0, falloff=0.0):
    rr = np.random.default_rng(seed)
    rad = r * np.sqrt(rr.random(n)) ** (1 + falloff)
    a = 2 * math.pi * rr.random(n)
    pts = np.stack([cx + rad * np.cos(a), cy + rad * np.sin(a)], 1)
    return pts.astype("f4"), np.tile(np.array(color, "f4"), (n, 1))


def rect_points(x0, y0, x1, y1, n, color=IVORY, seed=0, outline=False, jitter=1.0):
    if outline:
        return polyline_points([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], n, color, jitter, seed)
    rr = np.random.default_rng(seed)
    pts = np.stack([x0 + (x1 - x0) * rr.random(n), y0 + (y1 - y0) * rr.random(n)], 1)
    return pts.astype("f4"), np.tile(np.array(color, "f4"), (n, 1))


def join(*parts):
    """Concatenate (pts, cols) pairs."""
    return np.concatenate([p for p, _ in parts]).astype("f4"), np.concatenate([c for _, c in parts]).astype("f4")


def split_counts(n, weights):
    w = np.asarray(weights, "f8")
    c = np.floor(w / w.sum() * n).astype(int)
    c[np.argmax(w)] += n - c.sum()
    return [int(x) for x in c]


@lru_cache(None)
def land_points(n=60000):
    """Points on the land of a unit sphere, from Natural Earth's 1:110m land polygons: (x, y, z)."""
    from matplotlib.path import Path as MPath

    shapes = json.loads(Path("build/data/ne_110m_land.geojson").read_text(encoding="utf8"))["features"]
    rings = []
    for f in shapes:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            rings.append(MPath(np.asarray(poly[0])))
    r = np.random.default_rng(11)
    got = []
    while sum(len(g) for g in got) < n:
        m = 200000
        z = r.uniform(-1, 1, m)
        lon = r.uniform(-180, 180, m)
        lat = np.degrees(np.arcsin(z))
        keep = lat > -60  # leave out Antarctica
        ll = np.stack([lon[keep], lat[keep]], 1)
        inside = np.zeros(len(ll), bool)
        for ring in rings:
            ext = ring.get_extents()
            box = (ll[:, 0] >= ext.x0) & (ll[:, 0] <= ext.x1) & (ll[:, 1] >= ext.y0) & (ll[:, 1] <= ext.y1)
            if box.any():
                inside[box] |= ring.contains_points(ll[box])
        got.append(ll[inside])
    ll = np.concatenate(got)[:n]
    return ll.astype("f4")


def lonlat_to_xyz(ll):
    lon, lat = np.radians(ll[:, 0]), np.radians(ll[:, 1])
    return np.stack([np.cos(lat) * np.sin(lon), -np.sin(lat), np.cos(lat) * np.cos(lon)], 1)


def globe(cx, cy, r, n, spin, tilt=0.35, color=CYAN, rim=0.18, lon0=0.0):
    """A turning globe of land points. Points on the far side are dimmed and pushed into the outline."""
    ll = land_points()[:n].copy()
    ll[:, 0] = ll[:, 0] + lon0 + spin
    p = lonlat_to_xyz(ll)
    ct, st = math.cos(tilt), math.sin(tilt)
    y = p[:, 1] * ct - p[:, 2] * st
    z = p[:, 1] * st + p[:, 2] * ct
    x = p[:, 0]
    front = np.clip(z * 2.2 + 0.2, 0.06, 1.0)
    pts = np.stack([cx + r * x, cy + r * y], 1)
    col = np.array(color, "f4") * front[:, None]
    return pts.astype("f4"), col.astype("f4")


def latlon_on_globe(lat, lon, cx, cy, r, spin, tilt=0.35, lon0=0.0):
    p = lonlat_to_xyz(np.array([[lon + lon0 + spin, lat]], "f4"))[0]
    ct, st = math.cos(tilt), math.sin(tilt)
    y = p[1] * ct - p[2] * st
    z = p[1] * st + p[2] * ct
    return cx + r * p[0], cy + r * y, z


@lru_cache(None)
def mnist(i):
    raw = np.fromfile("build/data/mnist-t10k-images.bin", "u1", offset=16, count=784 * 2000).reshape(-1, 28, 28)
    return raw[i].astype("f4") / 255


@lru_cache(None)
def protein():
    """C-alpha positions and AlphaFold confidence (pLDDT) of AF-P42212-F1, green fluorescent protein."""
    xyz, conf, seq = [], [], []
    names = {"ALA": "A", "ARG": "R", "ASN": "N", "ASP": "D", "CYS": "C", "GLN": "Q", "GLU": "E", "GLY": "G", "HIS": "H", "ILE": "I",
             "LEU": "L", "LYS": "K", "MET": "M", "PHE": "F", "PRO": "P", "SER": "S", "THR": "T", "TRP": "W", "TYR": "Y", "VAL": "V"}
    for line in Path("build/data/AF-P42212-F1.pdb").read_text().splitlines():
        if line.startswith("ATOM") and line[12:16].strip() == "CA":
            xyz.append([float(line[30:38]), float(line[38:46]), float(line[46:54])])
            conf.append(float(line[60:66]))
            seq.append(names.get(line[17:20], "X"))
    xyz = np.array(xyz)
    xyz -= xyz.mean(0)
    return xyz, np.array(conf), "".join(seq)


# ------------------------------------------------------------------ parts and the stage

class Part:
    """A set of target points. pts/cols are arrays, or a function of time returning both. at: entry time."""

    def __init__(self, pts, cols=None, at=None, gain=1.0, size=None):
        if callable(pts):
            self.fn, self.n = pts, None
        else:
            self.fn = None
            self.pts, self.cols = np.asarray(pts, "f4"), np.asarray(cols, "f4")
            self.n = len(self.pts)
        self.at, self.gain = at, gain

    def eval(self, t):
        if self.fn:
            p, c = self.fn(t)
            return np.asarray(p, "f4"), np.asarray(c, "f4")
        return self.pts, self.cols


def P(pair, at=None, gain=1.0):
    return Part(pair[0], pair[1], at, gain)


def F(fn, at=None, gain=1.0):
    return Part(fn, None, at, gain)


class Stage:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        y = np.linspace(0, 1, h, dtype="f4")[:, None, None]
        x = np.linspace(0, 1, w, dtype="f4")[None, :, None]
        self.bg = (BG_TOP * (1 - y) + BG_BOTTOM * y) * (1.0 + 0.6 * np.exp(-(((x - 0.5) / 0.6) ** 2 + ((y - 0.45) / 0.5) ** 2)))
        self.bg = np.broadcast_to(self.bg, (h, w, 3)).astype("f4")
        v = ((x - 0.5) / 0.75) ** 2 + ((y - 0.5) / 0.85) ** 2
        self.vignette = np.clip(1.08 - 0.55 * v, 0, 1).astype("f4")
        self.lower = np.clip((y - 0.74) / 0.22, 0, 1).astype("f4")
        self.under, self.over = [], []
        self.alpha = 1.0
        r = np.random.default_rng(5)
        self.grain = [r.normal(0, 1, (h // 2, w // 2)).astype("f4") for _ in range(4)]

    # -------- queued drawing (alpha scaled by the stage's current alpha, so outgoing shots fade)

    def text(self, x, y, s, size, face="sans", color=IVORY, alpha=1.0, anchor="m", spacing=0.0, shadow=0.0):
        if alpha * self.alpha > 0.004 and s:
            self.over.append(("text", x, y, s, size, face, tuple(color), alpha * self.alpha, anchor, spacing, shadow))

    def line(self, pts, color=IVORY, width=2.0, alpha=1.0, closed=False, dash=0):
        if alpha * self.alpha > 0.004 and len(pts) > 1:
            self.over.append(("line", np.asarray(pts, "f8"), tuple(color), width, alpha * self.alpha, closed, dash))

    def box(self, x0, y0, x1, y1, color=IVORY, width=2.0, alpha=1.0, fill=0.0):
        if fill > 0:
            self.over.append(("fill", (x0, y0, x1, y1), tuple(color), fill * alpha * self.alpha))
        self.line([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, width, alpha, closed=True)

    def circle(self, x, y, r, color=IVORY, width=2.0, alpha=1.0, fill=False):
        if alpha * self.alpha > 0.004:
            self.over.append(("circle", x, y, r, tuple(color), width, alpha * self.alpha, fill))

    def ghost(self, name, cx, cy, h, alpha, crop=None, tone=0.6):
        """The photograph itself, faint, under the points."""
        if alpha * self.alpha > 0.004:
            self.under.append(("ghost", name, cx, cy, h, alpha * self.alpha, crop, tone))

    def tag(self, x, y, en, zh, color=AMBER, alpha=1.0):
        """A small two-language label in a rounded outline."""
        self.over.append(("tag", x, y, en, zh, tuple(color), alpha * self.alpha))

    # -------- compositing helpers

    def _sprite(self, frame, sp, x0, y0, alpha):
        h, w = sp.shape[:2]
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(self.w, x0 + w), min(self.h, y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return
        part = sp[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]
        spot = frame[Y0:Y1, X0:X1]
        spot *= 1 - part[..., 3:] * alpha
        spot += part[..., :3] * alpha

    def put_text(self, frame, x, y, s, size, face, color, alpha, anchor, spacing, shadow):
        sp, base = type_sprite(s, face, int(size), color, spacing, shadow)
        pad = int(size * 0.25) + 2 + (int(shadow * 2.5) if shadow else 0)
        width = sp.shape[1] - 2 * pad
        x0 = x - pad - {"m": width / 2, "l": 0, "r": width}[anchor]
        self._sprite(frame, sp, int(round(x0)), int(round(y - base)), alpha)

    def _mask_layer(self, frame, box, draw, color, alpha):
        x0, y0 = max(0, int(box[0]) - 4), max(0, int(box[1]) - 4)
        x1, y1 = min(self.w, int(box[2]) + 5), min(self.h, int(box[3]) + 5)
        if x1 <= x0 or y1 <= y0:
            return
        m = np.zeros((y1 - y0, x1 - x0), "u1")
        draw(m, x0, y0)
        a = m.astype("f4")[..., None] * (alpha / 255)
        spot = frame[y0:y1, x0:x1]
        spot *= 1 - a
        spot += a * np.array(color, "f4")

    def draw_over(self, frame):
        for op in self.over:
            kind = op[0]
            if kind == "text":
                self.put_text(frame, *op[1:])
            elif kind == "line":
                _, pts, color, width, alpha, closed, dash = op
                if dash:
                    seg = []
                    for a, b in zip(pts[:-1], pts[1:]):
                        d = math.hypot(*(b - a))
                        k = max(1, int(d / dash))
                        for j in range(0, k, 2):
                            seg.append(np.array([a + (b - a) * j / k, a + (b - a) * min(j + 1, k) / k]))
                    lines = seg
                else:
                    lines = [pts]
                for ln in lines:
                    box = (*(ln.min(0) - width), *(ln.max(0) + width))
                    fix = lambda m, ox, oy, ln=ln: cv2.polylines(m, [np.round((ln - (ox, oy)) * 16).astype(np.int32)], closed and not dash, 255,
                                                               max(1, int(round(width))), cv2.LINE_AA, 4)
                    self._mask_layer(frame, box, fix, color, alpha)
            elif kind == "fill":
                _, (x0, y0, x1, y1), color, alpha = op
                x0, y0, x1, y1 = (int(max(0, x0)), int(max(0, y0)), int(min(self.w, x1)), int(min(self.h, y1)))
                frame[y0:y1, x0:x1] = frame[y0:y1, x0:x1] * (1 - alpha) + np.array(color, "f4") * alpha
            elif kind == "circle":
                _, x, y, r, color, width, alpha, fill = op
                th = -1 if fill else max(1, int(round(width)))
                self._mask_layer(frame, (x - r - width, y - r - width, x + r + width, y + r + width),
                                 lambda m, ox, oy: cv2.circle(m, (int(round((x - ox) * 16)), int(round((y - oy) * 16))), int(round(r * 16)), 255, th, cv2.LINE_AA, 4),
                                 color, alpha)
            elif kind == "tag":
                _, x, y, en, zh, color, alpha = op
                label = f"{en}  ·  {zh}"
                w = text_width(label, "sansb", 22, 1.5) + 36
                self._mask_layer(frame, (x - w / 2, y - 22, x + w / 2, y + 22),
                                 lambda m, ox, oy: _round_rect(m, x - w / 2 - ox, y - 21 - oy, x + w / 2 - ox, y + 21 - oy, 21),
                                 color, alpha * 0.9)
                self.put_text(frame, x, y + 8, label, 22, "sansb", color, alpha, "m", 1.5, 0)
        self.over = []

    def draw_under(self, frame):
        for op in self.under:
            _, name, cx, cy, h, alpha, crop, tone = op
            im = picture(name)
            if crop:
                ih, iw = im.shape[:2]
                im = im[int(crop[1] * ih):int(crop[3] * ih), int(crop[0] * iw):int(crop[2] * iw)]
            x0, y0, w, hh = picture_box(name, cx, cy, h, crop)
            im = _resized(id(im), im, int(round(w)), int(round(hh)))
            grey = im.mean(2, keepdims=True)
            im = mix(im, grey * np.array(IVORY, "f4"), tone)
            X0, Y0 = int(round(x0)), int(round(y0))
            hh2, ww2 = im.shape[:2]
            ax0, ay0, ax1, ay1 = max(0, X0), max(0, Y0), min(self.w, X0 + ww2), min(self.h, Y0 + hh2)
            if ax1 > ax0 and ay1 > ay0:
                # feather the edges so the photograph melts into the dark
                fy = np.minimum(np.arange(hh2), np.arange(hh2)[::-1]) / (0.12 * hh2)
                fx = np.minimum(np.arange(ww2), np.arange(ww2)[::-1]) / (0.12 * ww2)
                feather = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None].astype("f4")
                part = (im * feather)[ay0 - Y0:ay1 - Y0, ax0 - X0:ax1 - X0]
                frame[ay0:ay1, ax0:ax1] += part * alpha
        self.under = []

    # -------- the frame

    def render(self, pos, col, t, words=None, dusk=0.0, fade=1.0):
        h, w = self.h, self.w
        frame = self.bg.copy()
        self.draw_under(frame)
        x, y = pos[:, 0], pos[:, 1]
        ok = (x >= 0) & (x < w - 1) & (y >= 0) & (y < h - 1)
        x, y, c = x[ok], y[ok], col[ok]
        x0, y0 = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
        fx, fy = (x - x0).astype("f4"), (y - y0).astype("f4")
        base = y0 * w + x0
        idx = np.concatenate([base, base + 1, base + w, base + w + 1])
        wt = np.concatenate([(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy])
        acc = np.empty((h, w, 3), "f4")
        for ch in range(3):
            acc[..., ch] = np.bincount(idx, wt * np.tile(c[:, ch], 4), minlength=h * w).reshape(h, w)
        core = cv2.GaussianBlur(acc, (0, 0), 0.75)
        small = cv2.resize(acc, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
        glow = cv2.GaussianBlur(small, (0, 0), 2.5) * 2.2 + cv2.GaussianBlur(small, (0, 0), 9) * 1.6
        glow = cv2.resize(glow, (w, h), interpolation=cv2.INTER_LINEAR)
        light = core * 1.15 + glow
        light = light / (1 + light * 0.55)  # dense areas glow instead of burning out
        frame += light
        self.draw_over(frame)
        frame *= self.vignette
        if dusk > 0:
            frame *= 1 - 0.5 * dusk * self.lower
        if words:
            en, zh, a = words
            cap = caption(en, zh)
            self._sprite(frame, cap, int((w - cap.shape[1]) / 2), int(h - 44 - cap.shape[0]), a)
        frame *= fade
        g = cv2.resize(self.grain[int(t * 24) % 4], (w, h), interpolation=cv2.INTER_NEAREST)
        frame += g[..., None] * 0.006
        frame = np.clip(frame, 0, 1) ** (1 / 1.08)
        return (frame * 255 + 0.5).astype("u1")


def _round_rect(m, x0, y0, x1, y1, r):
    s = 16
    pts = []
    for cx, cy, a0 in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        for a in np.linspace(a0, a0 + 90, 8):
            pts.append((cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))))
    cv2.polylines(m, [np.round(np.array(pts) * s).astype(np.int32)], True, 255, 2, cv2.LINE_AA, 4)


_RESIZED = {}


def _resized(key, im, w, h):
    k = (key, w, h)
    if k not in _RESIZED:
        if len(_RESIZED) > 24:
            _RESIZED.clear()
        _RESIZED[k] = cv2.resize(im, (max(2, w), max(2, h)), interpolation=cv2.INTER_AREA)
    return _RESIZED[k]


@lru_cache(600)
def caption(en, zh):
    """English above Chinese, centred, with a soft dark shadow; shrinks only when a line is too long."""
    limit = 1640
    for size in range(34, 24, -1):
        a, ab = type_sprite(en, "sans", size, (0.98, 0.95, 0.89), 0.0, 3.0)
        if a.shape[1] - 30 <= limit:
            break
    for size in range(31, 22, -1):
        b, bb = type_sprite(zh, "zh", size, (0.96, 0.82, 0.55), 0.0, 3.0)
        if b.shape[1] - 30 <= limit:
            break
    gap = 50
    w = max(a.shape[1], b.shape[1])
    hgt = max(a.shape[0], gap + b.shape[0] - (bb - ab))
    page = np.zeros((hgt + 4, w, 4), "f4")
    for sp, y in ((a, 0), (b, gap - (bb - ab))):
        x = (w - sp.shape[1]) // 2
        y = max(0, y)
        spot = page[y:y + sp.shape[0], x:x + sp.shape[1]]
        part = sp[:spot.shape[0]]
        spot[:] = part + spot * (1 - part[..., 3:])
    return page
