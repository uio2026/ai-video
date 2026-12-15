"""The drawing surface: fields on the GPU, then lines, type, formulas and photographs on top with OpenCV and NumPy."""

import math
import os
from functools import lru_cache
from pathlib import Path

import cv2
import matplotlib
import moderngl
import numpy as np
from fontTools.ttLib import TTFont
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser
from PIL import Image, ImageDraw, ImageFont

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES, path_of

W, H = 1920, 1080
GOLD, BLUE = (1.0, 0.70, 0.28), (0.36, 0.72, 1.0)
IVORY, RED, GREY, PAPER = (1.0, 0.95, 0.86), (1.0, 0.36, 0.30), (0.55, 0.58, 0.62), (0.020, 0.026, 0.040)
matplotlib.rcParams["mathtext.fontset"] = "cm"
CHARGE, CURRENT, SHEET, PLATE, WHIRL, EVEN, DIPOLE = range(7)


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def mix(a, b, t):
    return a + (b - a) * t


def pulse(x, rise=0.4, hold=1.0, fall=0.5):
    return ease(x / rise) * ease((rise + hold + fall - x) / fall)


# ------------------------------------------------------------------ sources


def charge(x, y, q):
    return (CHARGE, (x, y, q, 0), (0, 0, 0, 0))


def current(x, y, i):
    return (CURRENT, (x, y, i, 0), (0, 0, 0, 0))


def whirl(x, y, s, radius):
    return (WHIRL, (x, y, s, 0), (radius, 0, 0, 0))


def even(vx, vy):
    return (EVEN, (0, 0, 0, 0), (vx, vy, 0, 0))


def dipole(x, y, s, k, phase, angle=0.0):
    return (DIPOLE, (x, y, s, 0), (k, phase, angle, 0))


def plate(x0, y0, x1, y1, q):
    return (PLATE, (x0, y0, q, 0), (x1, y1, 0, 0))


def magnet(x, y, length, width, angle=0.0, strength=1.0):
    """A bar magnet as two current sheets, north pole at the end the angle points to."""
    c, s = math.cos(angle), math.sin(angle)
    ax, ay = c * length / 2, s * length / 2
    nx, ny = s * width / 2, -c * width / 2  # towards the side drawn on top when the angle is zero
    k = strength * 0.004
    return [(SHEET, (x - ax + nx, y - ay + ny, k, 0), (x + ax + nx, y + ay + ny, 0, 0)),
            (SHEET, (x - ax - nx, y - ay - ny, -k, 0), (x + ax - nx, y + ay - ny, 0, 0))]


def field_at(sources, x, y):
    """The same field as the shader, on the CPU, for arrows and needles. x, y: arrays of page positions."""
    x, y = np.asarray(x, "f8"), np.asarray(y, "f8")
    vx, vy = np.zeros_like(x), np.zeros_like(x)
    for kind, a, b in sources:
        rx, ry = x - a[0], y - a[1]
        if kind == CHARGE:
            d = np.hypot(rx, ry) + 1e-3
            soft = np.maximum(d, 9)
            vx += a[2] * rx / (d * soft * soft) * 60000
            vy += a[2] * ry / (d * soft * soft) * 60000
        elif kind in (CURRENT, WHIRL):
            d2 = np.maximum(rx * rx + ry * ry, 36 if kind == CURRENT else b[0] ** 2)
            vx += a[2] * ry / d2 * 240
            vy += a[2] * -rx / d2 * 240
        elif kind in (SHEET, PLATE):
            z, za, zb = x + 1j * y, a[0] + 1j * a[1], b[0] + 1j * b[1]
            u = (zb - za) / abs(zb - za)
            f = np.log((z - za) / (z - zb + 1e-4)) / u
            c = np.conj(f)
            v = c if kind == PLATE else -1j * c
            vx += a[2] * 240 * v.real
            vy += a[2] * 240 * v.imag
        elif kind == EVEN:
            vx += b[0]
            vy += b[1]
    return vx, vy


# ------------------------------------------------------------------ type

FONTS = {"title": "Spectral-Light", "serif": "Spectral-Regular", "italic": "Spectral-Italic", "sans": "PlexSans",
         "han": "NotoSerifSC", "hansans": "NotoSansSC"}


@lru_cache(None)
def font(name, size):
    f = ImageFont.truetype(f"build/fonts/{FONTS[name]}.ttf", size)
    weight = {"han": 500, "hansans": 500, "sans": 450}.get(name)
    if weight:
        axes = [a["name"].decode() if isinstance(a["name"], bytes) else a["name"] for a in f.get_variation_axes()]
        f.set_variation_by_axes([weight if "eight" in a else 100 for a in axes])
    return f


@lru_cache(None)
def glyphs(name):
    return set(map(chr, TTFont(f"build/fonts/{FONTS[name]}.ttf").getBestCmap()))


def runs(text, face):
    han = {"title": "han", "serif": "han", "italic": "han"}.get(face, "hansans")
    parts = []
    for c in text:
        f = han if ord(c) > 0x2E7F or c in "“”·" and any(ord(z) > 0x2E7F for z in text) else face
        if c not in glyphs(f):
            f = "sans" if c in glyphs("sans") else "hansans"
            assert c in glyphs(f), (c, text)
        if parts and parts[-1][0] == f:
            parts[-1][1] += c
        else:
            parts.append([f, c])
    return parts


@lru_cache(2000)
def lettering(text, face, size, color=(1, 1, 1), spacing=0, shadow=0):
    """Premultiplied RGBA type; the baseline is 1.25 size from the top."""
    pieces, x = [], 0
    for f, part in runs(text, face):
        if spacing:
            for c in part:
                pieces.append((f, c, x))
                x += font(f, size).getlength(c) + spacing
        else:
            pieces.append((f, part, x))
            x += font(f, size).getlength(part)
    pad = round(size * 0.3) + shadow * 2
    page = Image.new("L", (max(2, math.ceil(x - spacing + 2 * pad)), round(size * 1.7) + 2 * shadow))
    d = ImageDraw.Draw(page)
    for f, part, at in pieces:
        d.text((pad + at, round(size * 1.25) + shadow), part, 255, font(f, size), anchor="ls")
    a = np.asarray(page, "f4") / 255
    rgb = a[..., None] * np.array(color, "f4")
    if shadow:
        dark = cv2.GaussianBlur(a, (0, 0), shadow * 0.6)
        a = np.maximum(a, np.clip(dark * 2.4, 0, 0.8))
    return np.dstack([rgb, a])


@lru_cache(None)
def mathparser():
    return MathTextParser("agg")


@lru_cache(500)
def formula(tex, size, color=(1, 1, 1), shadow=0):
    got = mathparser().parse(f"${tex}$", dpi=72, prop=FontProperties(size=size))
    a = np.pad(np.asarray(got.image, "f4") / 255, 16 + shadow * 2)
    rgb = a[..., None] * np.array(color, "f4")
    if shadow:
        a = np.maximum(a, np.clip(cv2.GaussianBlur(a, (0, 0), shadow * 0.6) * 2.4, 0, 0.75))
    return np.dstack([rgb, a])


def caption(en, zh, width=W):
    """Warm white English above soft gold Chinese, with a dark shadow."""
    for size in range(35, 18, -1):
        a = lettering(en, "sans", size, (0.97, 0.94, 0.88), shadow=8)
        if a.shape[1] <= min(1700, width - 60):
            break
    for size in range(32, 16, -1):
        b = lettering(zh, "hansans", size, (0.93, 0.80, 0.55), shadow=8)
        if b.shape[1] <= min(1700, width - 60):
            break
    w = max(a.shape[1], b.shape[1])
    step = 47
    page = np.zeros((a.shape[0] + step, w, 4), "f4")
    for im, y in ((a, 0), (b, step)):
        x = (w - im.shape[1]) // 2
        spot = page[y : y + im.shape[0], x : x + im.shape[1]]
        spot[:] = im[: spot.shape[0]] + spot * (1 - im[: spot.shape[0], :, 3:])
    return page


@lru_cache(None)
def picture(name):
    path = path_of(name)
    im = cv2.imdecode(np.fromfile(path, "u1"), cv2.IMREAD_COLOR)[..., ::-1]
    if max(im.shape) > 2400:
        k = 2400 / max(im.shape)
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    return im.astype("f4") / 255


# ------------------------------------------------------------------ the stage


class Stage:
    def __init__(self, w=W, h=H, density=0.07, lo=0.15, hi=1.6):
        self.w, self.h = w, h
        self.gl = gl = moderngl.create_standalone_context()
        vert = "#version 330\nin vec2 at; out vec2 uv; void main() { uv = at; gl_Position = vec4(at * 2.0 - 1.0, 0.0, 1.0); }"
        self.prog = gl.program(vertex_shader=vert, fragment_shader=Path("shaders/field.frag").read_text(encoding="utf8"))
        corners = gl.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4"))
        self.quad = gl.vertex_array(self.prog, [(corners, "2f", "at")])
        r = np.random.default_rng(7)
        dots = (r.random((1024, 1024)) < density).astype("f4") * r.uniform(0.6, 1.0, (1024, 1024))
        dots = cv2.GaussianBlur(dots, (0, 0), 0.55)
        self.noise = gl.texture((1024, 1024), 1, (dots / dots.mean()).astype("f4").tobytes(), dtype="f4")
        self.noise.repeat_x = self.noise.repeat_y = True
        self.noise.filter = (gl.LINEAR, gl.LINEAR)
        self.mask = gl.texture((w // 2, h // 2), 1, dtype="f4")
        self.mask.filter = (gl.LINEAR, gl.LINEAR)
        self.target = gl.texture((w, h), 3, dtype="f2")
        self.fbo = gl.framebuffer([self.target])
        self.prog["page"] = (w, h)
        self.prog["lo"], self.prog["hi"] = lo, hi
        self.prog["noise"] = 0
        self.prog["mask"] = 1
        self.base = self.paper()
        y, x = np.mgrid[0:h, 0:w]
        v = ((x - w / 2) / w) ** 2 + ((y - h / 2) / h) ** 2
        self.vignette = (1 - 0.55 * v)[..., None].astype("f4")
        self.lower = np.clip((y / h - 0.70) / 0.26, 0, 1)[..., None].astype("f4")
        self.frame = self.base.copy()
        self.fields = 0

    def paper(self):
        r = np.random.default_rng(3)
        n = sum(cv2.resize(r.random((self.h // k, self.w // k)).astype("f4"), (self.w, self.h), interpolation=cv2.INTER_CUBIC) * (k / 64)
                for k in (8, 16, 32, 64))
        n = (n - n.mean()) / n.std()
        return (np.array(PAPER, "f4") * (1 + 0.22 * n[..., None])).astype("f4")

    # -------------------------------------------------------------- the frame

    def begin(self):
        self.frame = self.base.copy()
        self.gl.clear()
        self.fbo.use()
        self.fbo.clear(0, 0, 0, 1)
        self.fields = 0

    def field(self, sources, tint, t, gain=1.0, knee=1.0, reach=24.0, grain=1.3, floor=0.10, speed=0.5, mask=None, fade=1.0):
        """Add one field to the picture. Sources are (kind, a, b) tuples."""
        if fade <= 0.003 or not sources:
            return
        assert len(sources) <= 96
        kinds = [s[0] for s in sources] + [0] * (96 - len(sources))
        a = [tuple(map(float, s[1])) for s in sources] + [(0.0,) * 4] * (96 - len(sources))
        b = [tuple(map(float, s[2])) for s in sources] + [(0.0,) * 4] * (96 - len(sources))
        p = self.prog
        p["kinds"].value = kinds
        p["A"].value = a
        p["B"].value = b
        p["count"] = len(sources)
        p["phase"] = (t * speed) % 1.0
        p["reach"], p["grain"], p["gain"], p["knee"], p["floor_"] = reach, grain, gain * fade * 1.25, knee, floor * fade
        p["tint"] = tuple(tint)
        p["masked"] = int(mask is not None)
        if mask is not None:
            if mask.shape != (self.h // 2, self.w // 2):
                mask = cv2.resize(mask.astype("f4"), (self.w // 2, self.h // 2), interpolation=cv2.INTER_AREA)
            self.mask.write(np.ascontiguousarray(mask, "f4").tobytes())
        self.noise.use(0)
        self.mask.use(1)
        self.gl.enable(moderngl.BLEND)
        self.gl.blend_func = moderngl.ONE, moderngl.ONE
        self.fbo.use()
        self.quad.render(moderngl.TRIANGLE_STRIP)
        self.fields += 1

    def settle(self):
        """Bring the fields drawn so far into the frame; drawing on the CPU follows."""
        if self.fields:
            got = np.frombuffer(self.fbo.read(components=3, dtype="f2"), "f2").reshape(self.h, self.w, 3)
            self.frame += got[::-1].astype("f4")
            self.fields = 0
            self.fbo.clear(0, 0, 0, 1)

    # -------------------------------------------------------------- shapes, in page pixels

    def _layer(self, box, draw, color, alpha, glow=0.0):
        """Draw with OpenCV into a small mask covering box (x0, y0, x1, y1), then tint it into the frame.
        draw(mask, ox, oy) receives the mask and the page position of its corner."""
        pad = int(glow * 3) + 4
        x0, y0 = max(0, int(box[0]) - pad), max(0, int(box[1]) - pad)
        x1, y1 = min(self.w, int(box[2]) + pad + 1), min(self.h, int(box[3]) + pad + 1)
        if x1 <= x0 or y1 <= y0:
            return
        m = np.zeros((y1 - y0, x1 - x0), "u1")
        draw(m, x0, y0)
        a = m.astype("f4") / 255
        spot = self.frame[y0:y1, x0:x1]
        c = np.array(color, "f4")
        if glow:
            spot += cv2.GaussianBlur(a, (0, 0), glow)[..., None] * c * alpha * 0.7
        spot[:] = spot * (1 - a[..., None] * alpha) + a[..., None] * c * alpha

    @staticmethod
    def _fix(pts, ox, oy):
        return np.round((np.asarray(pts, "f8") - (ox, oy)) * 16).astype(np.int32)

    def line(self, pts, color, width=3, alpha=1.0, closed=False, glow=0.0):
        pts = np.asarray(pts, "f8")
        if len(pts) < 2 or alpha <= 0.003:
            return
        box = (*(pts.min(0) - width), *(pts.max(0) + width))
        self._layer(box, lambda m, ox, oy: cv2.polylines(m, [self._fix(pts, ox, oy)], closed, 255, max(1, round(width)), cv2.LINE_AA, 4),
                    color, alpha, glow)

    def poly(self, pts, color, alpha=1.0, glow=0.0):
        pts = np.asarray(pts, "f8")
        if alpha > 0.003:
            self._layer((*pts.min(0), *pts.max(0)), lambda m, ox, oy: cv2.fillPoly(m, [self._fix(pts, ox, oy)], 255, cv2.LINE_AA, 4), color, alpha, glow)

    def disc(self, x, y, r, color, alpha=1.0, glow=0.0):
        if alpha > 0.003 and r > 0.2:
            self._layer((x - r, y - r, x + r, y + r),
                        lambda m, ox, oy: cv2.circle(m, (round((x - ox) * 16), round((y - oy) * 16)), round(r * 16), 255, -1, cv2.LINE_AA, 4), color, alpha, glow)

    def ring(self, x, y, r, color, width=3, alpha=1.0, glow=0.0):
        if alpha > 0.003 and r > 0.5:
            self._layer((x - r - width, y - r - width, x + r + width, y + r + width),
                        lambda m, ox, oy: cv2.circle(m, (round((x - ox) * 16), round((y - oy) * 16)), round(r * 16), 255, max(1, round(width)), cv2.LINE_AA, 4),
                        color, alpha, glow)

    def arrow(self, x0, y0, x1, y1, color, width=3, alpha=1.0, head=16, glow=0.0):
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 1 or alpha <= 0.003:
            return
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        head = min(head, d * 0.6)
        bx, by = x1 - ux * head, y1 - uy * head
        self.line([(x0, y0), (bx + ux * 2, by + uy * 2)], color, width, alpha, glow=glow)
        self.poly([(x1, y1), (bx - uy * head * 0.5, by + ux * head * 0.5), (bx + uy * head * 0.5, by - ux * head * 0.5)], color, alpha, glow=glow)

    def dim(self, amount, box=None):
        if amount <= 0:
            return
        if box is None:
            self.frame *= 1 - amount
        else:
            x0, y0, x1, y1 = map(int, box)
            self.frame[y0:y1, x0:x1] *= 1 - amount

    def sprite(self, im, x, y, alpha=1.0, anchor="m", scale=1.0):
        """Premultiplied RGBA placed by its centre ("m"), left edge ("l") or right edge ("r") at height y (its middle)."""
        if alpha <= 0.003:
            return
        if scale != 1.0:
            im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
        h, w = im.shape[:2]
        x0 = round(x - {"m": w / 2, "l": 0, "r": w}[anchor])
        y0 = round(y - h / 2)
        X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(self.w, x0 + w), min(self.h, y0 + h)
        if X1 <= X0 or Y1 <= Y0:
            return
        part = im[Y0 - y0 : Y1 - y0, X0 - x0 : X1 - x0]
        spot = self.frame[Y0:Y1, X0:X1]
        spot[:] = spot * (1 - part[..., 3:] * alpha) + part[..., :3] * alpha

    def text(self, x, y, s, size, face="serif", color=IVORY, alpha=1.0, anchor="m", spacing=0, shadow=6):
        im = lettering(s, face, size, tuple(color), spacing, shadow)
        # place by the baseline: the picture's baseline is at 1.25 size + shadow from its top
        self.sprite(im, x, y - (1.25 * size + shadow) + im.shape[0] / 2, alpha, anchor)

    def math(self, x, y, tex, size, color=IVORY, alpha=1.0, anchor="m", scale=1.0):
        self.sprite(formula(tex, size, tuple(color), 5), x, y, alpha, anchor, scale)

    def photo(self, name, x, y, height, alpha=1.0, crop=None, zoom=1.0, drift=(0.0, 0.0), tone=0.85, frame=True):
        """A photograph, toned towards the page, with a thin light frame. Returns its size on the page."""
        im = picture(name)
        if crop:
            ih, iw = im.shape[:2]
            im = im[round(crop[1] * ih) : round(crop[3] * ih), round(crop[0] * iw) : round(crop[2] * iw)]
        ih, iw = im.shape[:2]
        if zoom != 1.0 or drift != (0.0, 0.0):  # a slow push in
            cw, ch = iw / zoom, ih / zoom
            cx, cy = iw / 2 + drift[0] * (iw - cw) / 2, ih / 2 + drift[1] * (ih - ch) / 2
            M = np.array([[zoom, 0, -(cx - cw / 2) * zoom], [0, zoom, -(cy - ch / 2) * zoom]], "f4")
            im = cv2.warpAffine(im, M, (iw, ih), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        k = height / ih
        if alpha <= 0.003:
            return round(iw * k), round(height)
        im = cv2.resize(im, (max(2, round(iw * k)), round(height)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        grey = im.mean(2, keepdims=True)
        im = mix(im, grey * np.array([1.0, 0.93, 0.80], "f4"), tone) * 0.92
        h, w = im.shape[:2]
        if frame:
            self.line([(x - w / 2 - 9, y - h / 2 - 9), (x + w / 2 + 9, y - h / 2 - 9), (x + w / 2 + 9, y + h / 2 + 9), (x - w / 2 - 9, y + h / 2 + 9)],
                      (0.85, 0.78, 0.62), 2, alpha * 0.7, closed=True)
        self.sprite(np.dstack([im, np.ones((h, w, 1), "f4")]), x, y, alpha)
        return w, h

    # -------------------------------------------------------------- finishing

    def finish(self, fade=1.0, words=None, dusk=0.0):
        f = self.frame
        small = cv2.resize(f, (self.w // 4, self.h // 4), interpolation=cv2.INTER_AREA)
        glow = cv2.GaussianBlur(np.maximum(small - 0.45, 0), (0, 0), 6) + cv2.GaussianBlur(np.maximum(small - 0.25, 0), (0, 0), 18) * 0.5
        f += cv2.resize(glow, (self.w, self.h), interpolation=cv2.INTER_LINEAR) * 0.45
        f *= self.vignette
        if dusk > 0:
            f *= 1 - 0.55 * dusk * self.lower
        if words:
            en, zh, a = words
            im = caption(en, zh)
            self.sprite(im, self.w / 2, self.h - 46 - im.shape[0] / 2, a)
        f *= fade
        f = f * (1 + f * 0.08) / (1 + f * 0.30)  # a soft shoulder
        self.out = np.clip(f * 255 + 0.5, 0, 255).astype("u1")
        return self.out
