"""The drawing surface: beads, bubbly lines, sheets, type, photographs and the final grade, on the GPU."""

import math
import os
from collections import OrderedDict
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
IVORY, CORAL, AQUA, AMBER, ROSE = (1, 0.93, 0.80), (1, 0.36, 0.22), (0.25, 0.80, 0.92), (1, 0.66, 0.18), (1, 0.62, 0.78)
GREY, RED, GREEN, BLUE = (0.55, 0.58, 0.60), (1, 0.20, 0.16), (0.22, 0.90, 0.35), (0.24, 0.45, 1.0)
matplotlib.rcParams["mathtext.fontset"] = "cm"


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def out(x, n=3):
    return 1 - (1 - clamp(x)) ** n


def mix(a, b, t):
    return a + (b - a) * t


def pulse(x, rise=0.3, hold=1.0, fall=0.5):
    """0 to 1 to 0 over rise + hold + fall seconds."""
    return ease(x / rise) * ease((rise + hold + fall - x) / fall)


def rgba(color, alpha=1.0):
    return np.array([*color[:3], alpha], "f4")


# ------------------------------------------------------------------ type

FONTS = {"title": "Spectral-Light", "serif": "Spectral-Regular", "italic": "Spectral-Italic", "mono": "PlexMono",
         "sans": "PlexSans", "han": "NotoSerifSC", "hansans": "NotoSansSC"}


@lru_cache(None)
def font(name, size):
    f = ImageFont.truetype(f"build/fonts/{FONTS[name]}.ttf", size)
    weight = {"han": 400, "hansans": 500, "sans": 500}.get(name)
    if weight:
        axes = [a["name"].decode() if isinstance(a["name"], bytes) else a["name"] for a in f.get_variation_axes()]
        f.set_variation_by_axes([weight if "eight" in a else 100 for a in axes])
    return f


@lru_cache(None)
def glyphs(name):
    return set(map(chr, TTFont(f"build/fonts/{FONTS[name]}.ttf").getBestCmap()))


def runs(text, face):
    """Split into runs the face can draw and runs of Chinese. Anything neither can draw goes to the plain face."""
    han = {"title": "han", "serif": "han", "italic": "han"}.get(face, "hansans")
    parts = []
    for c in text:
        f = han if ord(c) > 0x2E7F or c in "“”‘’·" and any(ord(z) > 0x2E7F for z in text) else face
        if c not in glyphs(f):
            f = "sans"
            assert c in glyphs(f), (c, text)
        if parts and parts[-1][0] == f:
            parts[-1][1] += c
        else:
            parts.append([f, c])
    return parts


def lettering(text, face, size, color=(1, 1, 1), spacing=0, shadow=0):
    """Premultiplied type with a common baseline. Returns the picture; its baseline is at 1.25 size."""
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
        a = np.maximum(a, np.clip(dark * 2.6, 0, 0.86))
    return np.dstack([rgb, a])


@lru_cache(None)
def mathparser():
    return MathTextParser("agg")


def formula(tex, size, color=(1, 1, 1)):
    got = mathparser().parse(f"${tex}$", dpi=72, prop=FontProperties(size=size))
    a = np.asarray(got.image, "f4") / 255
    a = np.pad(a, 12)
    return np.dstack([a[..., None] * np.array(color, "f4"), a])


def caption(en, zh, width=W):
    """Warm white English above soft gold Chinese, with a dark shadow."""
    k = min(1, width / 1500)
    for size in range(round(36 * k), 18, -1):
        a = lettering(en, "sans", size, (0.97, 0.94, 0.88), shadow=9)
        if a.shape[1] <= min(1720, width - 60):
            break
    for size in range(round(33 * k), 16, -1):
        b = lettering(zh, "hansans", size, (0.93, 0.80, 0.55), shadow=9)
        if b.shape[1] <= min(1720, width - 60):
            break
    w = max(a.shape[1], b.shape[1])
    step = round(48 * k)
    page = np.zeros((a.shape[0] + step, w, 4), "f4")
    for im, y in ((a, 0), (b, step)):
        x = (w - im.shape[1]) // 2
        spot = page[y : y + im.shape[0], x : x + im.shape[1]]
        spot[:] = im[: spot.shape[0]] + spot * (1 - im[: spot.shape[0], :, 3:])
    return page


def read_image(name):
    im = cv2.imdecode(np.fromfile(path_of(name), "u1"), cv2.IMREAD_COLOR)[..., ::-1]
    if max(im.shape) > 4096:
        k = 4096 / max(im.shape)
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    for x0, y0, x1, y1 in PICTURES[name].get("blur", ()):  # number plates of parked cars
        h, w = im.shape[:2]
        y0, y1, x0, x1 = round(y0 * h) - 40, round(y1 * h) + 40, max(0, round(x0 * w) - 40), round(x1 * w) + 40
        spot = im[y0:y1, x0:x1].astype("f4")
        hide = np.zeros(spot.shape[:2], "f4")
        hide[40:-40, 40:-40] = 1
        hide = np.clip(cv2.GaussianBlur(cv2.dilate(hide, np.ones((25, 25))), (0, 0), 7), 0, 1)[..., None]
        im = im.copy()
        im[y0:y1, x0:x1] = cv2.GaussianBlur(spot, (0, 0), 16) * hide + spot * (1 - hide)
    return im


# ------------------------------------------------------------------ the stage


def projection(fov, aspect, near=0.02, far=200):
    f = 1 / math.tan(math.radians(fov / 2))
    p = np.zeros((4, 4))
    p[0, 0], p[1, 1] = f / aspect, f
    p[2, 2], p[2, 3] = (far + near) / (near - far), 2 * far * near / (near - far)
    p[3, 2] = -1
    return p


class Stage:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.gl = gl = moderngl.create_standalone_context()
        common = Path("shaders/common.glsl").read_text(encoding="utf8")
        read = lambda n: Path("shaders", n).read_text(encoding="utf8").replace("#include common.glsl", common)
        corners = gl.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4"))
        self.prog, self.quad = {}, {}
        for name in ("sprite", "photo", "glyph", "back", "join", "bloom", "finish"):
            self.prog[name] = gl.program(vertex_shader=read("quad.vert"), fragment_shader=read(name + ".frag"))
            self.quad[name] = gl.vertex_array(self.prog[name], [(corners, "2f", "at")])
            self.set(name, page=(w, h), turn=0.0)
        self.prog["beads"] = gl.program(vertex_shader=read("beads.vert"), fragment_shader=read("beads.frag"))
        self.prog["surface"] = gl.program(vertex_shader=read("surface.vert"), fragment_shader=read("beads.frag"))
        self.prog["lines"] = gl.program(vertex_shader=read("lines.vert"), geometry_shader=read("lines.geom"),
                                        fragment_shader=read("lines.frag"))
        self.set("lines", page=(w, h))
        self.beadbuf = gl.buffer(reserve=32 * 400000, dynamic=True)
        self.beadarr = gl.vertex_array(self.prog["beads"], [(self.beadbuf, "3f 4f 1f", "at", "color", "size")])
        self.linebuf = gl.buffer(reserve=32 * 400000, dynamic=True)
        self.linearr = gl.vertex_array(self.prog["lines"], [(self.linebuf, "3f 4f 1f", "at", "color", "along")])
        self.sheets, self.cache = {}, OrderedDict()
        self.layers = [self.target(w, h) for _ in range(2)]  # this shot and the one before
        self.joined = self.target(w, h, True)
        self.glow = [self.target(w // k, h // k) for k in (4, 8, 24)]
        self.final = gl.framebuffer([gl.renderbuffer((w, h), 3)])
        gl.enable(gl.BLEND)
        gl.enable(gl.PROGRAM_POINT_SIZE)
        self.flat()

    def target(self, w, h, mip=False):
        t = self.gl.texture((w, h), 4, dtype="f2")
        t.filter = (self.gl.LINEAR_MIPMAP_LINEAR if mip else self.gl.LINEAR, self.gl.LINEAR)
        t.repeat_x = t.repeat_y = False
        return t, self.gl.framebuffer([t])

    def set(self, name, **values):
        p = self.prog[name]
        for k, v in values.items():
            if k in p:
                p[k] = v

    # -------------------------------------------------------------- cameras

    def flat(self, x=0.0, y=0.0, zoom=1.0):
        """Page coordinates: pixels from the top left, moved by x, y and scaled about the centre."""
        m = np.eye(4)
        m[0, 0], m[1, 1] = 2 * zoom / self.w, -2 * zoom / self.h
        m[0, 3], m[1, 3] = -zoom - x * 2 * zoom / self.w, zoom + y * 2 * zoom / self.h
        m[2, 2] = 0
        self.view(m, zoom, (1.0, 0.0))

    def camera(self, eye, aim=(0, 0, 0), fov=40, focus=None, blur=0.0, roll=0.0, shift=(0, 0)):
        eye, aim = np.array(eye, "f8"), np.array(aim, "f8")
        back = eye - aim
        far = np.linalg.norm(back)
        back /= far
        up = np.array([math.sin(roll), math.cos(roll), 0.0])
        right = np.cross(up, back)
        right /= np.linalg.norm(right)
        v = np.eye(4)
        v[:3, :3] = [right, np.cross(back, right), back]
        v[:3, 3] = -v[:3, :3] @ eye
        p = projection(fov, self.w / self.h)
        p[0, 2], p[1, 2] = -shift[0], -shift[1]
        scale = self.h / 2 / math.tan(math.radians(fov / 2))
        self.view(p @ v, scale, (focus or far, blur * scale))

    def view(self, m, scale, lens):
        self.m, self.scale, self.lens = m, scale, lens
        for name in ("beads", "lines", "surface"):
            self.set(name, m=tuple(m.T.flatten()), scale=scale, lens=lens)

    def project(self, p):
        p = np.atleast_2d(p)
        q = np.c_[p, np.ones(len(p))] @ self.m.T
        return np.c_[(q[:, 0] / q[:, 3] * 0.5 + 0.5) * self.w, (0.5 - q[:, 1] / q[:, 3] * 0.5) * self.h]

    # -------------------------------------------------------------- marks of light

    def add(self):
        self.gl.blend_func = self.gl.ONE, self.gl.ONE

    def over(self):
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA

    def beads(self, at, size, color, alpha=1.0):
        n = len(at)
        if not n:
            return
        at = np.asarray(at, "f4").reshape(n, -1)
        a = np.zeros((n, 8), "f4")
        a[:, : at.shape[1]] = at
        color = np.asarray(color, "f4")
        a[:, 3 : 3 + color.shape[-1]] = color
        a[:, 6] = (color[..., 3] if color.shape[-1] == 4 else 1.0) * np.asarray(alpha, "f4")
        a[:, 7] = size
        self.beadbuf.write(a.tobytes())
        self.add()
        self.beadarr.render(self.gl.POINTS, n)

    def lines(self, paths, color, width=2.0, alpha=1.0, bub=0.0, cell=6.0, shown=1.0):
        """paths: array (n, points, 2 or 3) or a list of arrays. shown: share of each path drawn, scalar or one each.
        color and alpha: one for all, or one per path."""
        if isinstance(paths, np.ndarray) and paths.ndim == 2:
            paths = [paths]
        rows = []
        shown = np.broadcast_to(np.asarray(shown, "f8"), len(paths))
        alpha = np.broadcast_to(np.asarray(alpha, "f4"), len(paths))
        color = np.broadcast_to(np.asarray(color, "f4")[..., :3], (len(paths), 3))
        for p, k, a, c in zip(paths, shown, alpha, color):
            if k <= 0 or a <= 0.002 or len(p) < 2:
                continue
            p = np.asarray(p, "f4")
            step = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
            if k < 1:
                end = step[-1] * k
                n = int(np.searchsorted(step, end))
                n = max(1, min(n, len(p) - 1))
                f = (end - step[n - 1]) / max(1e-9, step[n] - step[n - 1])
                p = np.r_[p[:n], [p[n - 1] + (p[n] - p[n - 1]) * f]]
                step = np.r_[step[:n], end]
            q = np.zeros((len(p), 8), "f4")
            q[:, : p.shape[1]] = p
            q[:, 3:6], q[:, 6], q[:, 7] = c, a, step
            pair = np.empty((2 * (len(p) - 1), 8), "f4")
            pair[0::2], pair[1::2] = q[:-1], q[1:]
            rows.append(pair)
        if not rows:
            return
        a = np.concatenate(rows)
        self.linebuf.write(a.tobytes())
        self.set("lines", width=width, bub=bub, cell=cell)
        self.add()
        self.linearr.render(self.gl.LINES, len(a))

    def sheet(self, span=4.0, n=260, **values):
        """A field drawn as a grid of beads."""
        if (span, n) not in self.sheets:
            g = np.linspace(-span, span, n, dtype="f4")
            xy = np.stack(np.meshgrid(g, g), -1).reshape(-1, 2)
            self.sheets[span, n] = self.gl.vertex_array(self.prog["surface"], [(self.gl.buffer(xy.tobytes()), "2f", "at")]), n * n
        base = dict(time=0.0, shape=0.0, calm=1.0, dot_px=0.012, level=0.0, low=(0.05, 0.12, 0.16), high=AQUA, alpha=1.0, extent=span,
                    packets=[(0, 0, 0, 0)] * 6, forms=[(0, 0, 1, 0)] * 6)
        base.update(values)
        base["packets"] = [tuple(p) for p in base["packets"]] + [(0, 0, 0, 0)] * (6 - len(base["packets"]))
        base["forms"] = [tuple(p) for p in base["forms"]] + [(0, 0, 1, 0)] * (6 - len(base["forms"]))
        self.set("surface", **base)
        self.add()
        arr, count = self.sheets[span, n]
        arr.render(self.gl.POINTS, count)

    # -------------------------------------------------------------- pictures and type

    def texture(self, key, make, limit=160):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        a = np.ascontiguousarray(make())
        t = self.gl.texture((a.shape[1], a.shape[0]), a.shape[2], a.tobytes(), alignment=1,
                            dtype={"uint8": "f1", "float32": "f4"}[a.dtype.name])
        t.repeat_x = t.repeat_y = False
        t.build_mipmaps()
        t.filter = (self.gl.LINEAR_MIPMAP_LINEAR, self.gl.LINEAR)
        t.anisotropy = 4
        self.cache[key] = t
        pictures = [k for k in self.cache if k[0] == "picture"]
        while len(pictures) > 5:
            self.cache.pop(pictures.pop(0)).release()
        while len(self.cache) > limit:
            self.cache.popitem(last=False)[1].release()
        return t

    def fill(self, name, box=None):
        self.set(name, box=box or (0, 0, self.w, self.h))
        self.quad[name].render(self.gl.TRIANGLE_STRIP)

    def sprite(self, tex, box, alpha=1.0, wipe=1.0, gain=1.0):
        if alpha <= 0.003 or wipe <= 0:
            return
        tex.use(0)
        self.over()
        self.set("sprite", image=0, alpha=float(alpha), wipe=float(wipe), gain=float(gain))
        self.fill("sprite", box)

    def text(self, x, y, text, size=32, face="sans", color=IVORY, alpha=1.0, anchor="m", wipe=1.0, spacing=0, gain=0.9, grow=1.0, shade=0):
        """Type with its baseline at y; anchor l, m or r. shade: pixels of soft dark behind the letters."""
        if alpha <= 0.003 or wipe <= 0 or not text:
            return 0
        t = self.texture(("text", text, face, size, color, spacing, shade), lambda: lettering(text, face, size, color, spacing, shade))
        pad = round(size * 0.3) + 2 * shade
        w, h = t.width * grow, t.height * grow
        left = {"l": x - pad, "m": x - w / 2, "r": x - w + pad}[anchor]
        box = (left, y - (size * 1.25 + shade) * grow, w, h)
        if grow == 1.0:
            box = (round(left), round(box[1]), w, h)
        self.sprite(t, box, alpha, wipe, gain)
        return t.width - 2 * pad

    def math(self, x, y, tex, size=60, color=IVORY, alpha=1.0, anchor="m", wipe=1.0, gain=0.9):
        """A formula centred on y."""
        if alpha <= 0.003 or wipe <= 0:
            return 0
        t = self.texture(("math", tex, size, color), lambda: formula(tex, size, color))
        left = {"l": x - 12, "m": x - t.width / 2, "r": x - t.width + 12}[anchor]
        self.sprite(t, (round(left), round(y - t.height / 2), t.width, t.height), alpha, wipe, gain)
        return t.width - 24

    def photo(self, name, box, a=(0.5, 0.5, 1.0), b=None, u=0.0, alpha=1.0, mono=1.0, gain=1.0, feather=0.0, marks=1.0, turn=0.0,
              tint=(1.0, 0.95, 0.86), time=0.0, invert=0.0, light=0.0):
        """a and b: centre x, centre y and zoom at the start and the end of the move; u runs between them.
        light: 1 adds the picture to what is behind it, so that its black vanishes."""
        t = self.texture(("picture", name), lambda: read_image(name))
        x, y, zoom = (mix(p, q, u) for p, q in zip(a, b or a))
        shape, page = t.width / t.height, box[2] / box[3]
        w, h = min(1, page / shape) / zoom, min(1, shape / page) / zoom
        x, y = clamp(x, w / 2, 1 - w / 2), clamp(y, h / 2, 1 - h / 2)
        if alpha <= 0.003:
            return x, y, w, h
        t.use(0)
        self.over()
        self.set("photo", image=0, view=(x, y, w, h), alpha=float(alpha), mono=mono, gain=gain, feather=feather, marks=marks,
                 tint=tint, time=time, turn=turn, invert=invert, light=light)
        self.fill("photo", box)
        return x, y, w, h

    def glyph(self, x, y, size, kind, tint, time, rings=3.0, alpha=1.0, lit=1.0, phase=0.0):
        if alpha <= 0.003:
            return
        self.over()
        k = size * 1.6
        self.set("glyph", tint=tint[:3], kind=float(kind), time=time, rings=rings, alpha=float(alpha), lit=float(lit), phase=phase)
        self.fill("glyph", (x - k, y - k, 2 * k, 2 * k))

    # -------------------------------------------------------------- frames

    def begin(self, layer, tint=(0.4, 0.6, 0.8), time=0.0, marks=1.0):
        self.layers[layer][1].use()
        self.gl.clear()
        self.gl.disable(self.gl.BLEND)
        self.set("back", tint=tint, time=time, marks=marks)
        self.fill("back")
        self.gl.enable(self.gl.BLEND)
        self.flat()

    def finish(self, blend=1.0, fade=1.0, time=0.0, words=None, shade=0.0):
        """Join the two layers, add glow, grade, and lay the caption on top. shade: how dark the lower edge is for it."""
        self.gl.disable(self.gl.BLEND)
        self.joined[1].use()
        for i, (tex, _) in enumerate(self.layers):
            tex.use(i)
        self.set("join", now=0, last=1, blend=blend)
        self.fill("join")
        now = self.joined[0]
        now.build_mipmaps()
        for (tex, fb), level in zip(self.glow, (1.5, 2.8, 4.4)):
            fb.use()
            now.use(0)
            k = 2**level * 1.2
            self.set("bloom", image=0, level=level, px=(k / self.w, k / self.h))
            self.fill("bloom")
        self.final.use()
        now.use(0)
        for i, (tex, _) in enumerate(self.glow):
            tex.use(2 + i)
        self.set("finish", now=0, glow0=2, glow1=3, glow2=4, fade=fade, time=time, low=shade)
        self.fill("finish")
        self.gl.enable(self.gl.BLEND)
        if words:
            key, en, zh, a = words
            t = self.texture(("caption", key), lambda: caption(en, zh, self.w))
            self.sprite(t, ((self.w - t.width) // 2, self.h - 44 - t.height + 20, t.width, t.height), a)
        self.gl.disable(self.gl.BLEND)

    def pixels(self):
        return np.frombuffer(self.final.read(components=3, alignment=1), "u1").reshape(self.h, self.w, 3)[::-1]
