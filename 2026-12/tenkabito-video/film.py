"""Draw the film: python film.py [still SECONDS ... | sample [SHOT ...] | covers]"""

import math
import os
import subprocess as sp
import sys
from bisect import bisect_right
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path

import cv2
import moderngl
import numpy as np
from PIL import Image, ImageDraw

os.chdir(Path(__file__).resolve().parent)
import bird
import letters
import terrain
from assets import PICTURES, path_of
from provinces import INDEX

W, H = 1920, 1080

# Notes of the cuckoo's call: start and length in seconds, shared with the sound.
SONG = [(0.0, 0.16), (0.24, 0.16), (0.50, 0.12), (0.64, 0.11), (0.78, 0.11), (0.93, 0.20),
        (1.75, 0.16), (1.99, 0.16), (2.25, 0.12), (2.39, 0.11), (2.53, 0.11), (2.68, 0.20)]


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def glide(x):
    """Steady travel with soft ends."""
    x = min(1.0, max(0.0, x))
    return x + (ease(x) - x) * 0.35


def out(x):
    return 1 - (1 - min(1.0, max(0.0, x))) ** 3


def mix(a, b, t):
    return a + (b - a) * t


def read_image(name):
    im = cv2.imdecode(np.fromfile(path_of(name), "u1"), cv2.IMREAD_COLOR)[..., ::-1]
    x0, y0, x1, y1 = PICTURES[name].get("crop", (0, 0, 1, 1))
    h, w = im.shape[:2]
    return im[round(y0 * h) : round(y1 * h), round(x0 * w) : round(x1 * w)]


def projection(fov, aspect, near, far):
    f = 1 / math.tan(math.radians(fov / 2))
    p = np.zeros((4, 4))
    p[0, 0], p[1, 1] = f / aspect, f
    p[2, 2], p[2, 3] = (far + near) / (near - far), 2 * far * near / (near - far)
    p[3, 2] = -1
    return p


def look(eye, back, right):
    view = np.eye(4)
    view[:3, :3] = [right, np.cross(back, right), back]
    view[:3, 3] = -view[:3, :3] @ eye
    return view


class Screen:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.gl = gl = moderngl.create_standalone_context()
        common = Path("shaders/common.glsl").read_text(encoding="utf8")
        read = lambda n: Path("shaders", n).read_text(encoding="utf8").replace("#include common.glsl", common)
        corners = gl.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4"))
        self.prog, self.quad = {}, {}
        for name in ("plate", "room", "night", "clouds", "finish", "sprite"):
            self.prog[name] = gl.program(vertex_shader=read("quad.vert"), fragment_shader=read(name + ".frag"))
            self.quad[name] = gl.vertex_array(self.prog[name], [(corners, "2f", "at")])
            self.set(name, page=(w, h))
        for name in ("screen", "map", "line"):
            self.prog[name] = gl.program(vertex_shader=read(name + ".vert"), fragment_shader=read(name + ".frag"))
        self.set("line", page=(w, h))
        self.strip = gl.buffer(reserve=1 << 20, dynamic=True)
        self.strip_array = gl.vertex_array(self.prog["line"], [(self.strip, "4f", "at")])
        self.plates = []  # scenes are drawn at twice the size and reduced
        for _ in range(2):
            t = gl.texture((w * 2, h * 2), 4, dtype="f2")
            t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
            t.repeat_x = t.repeat_y = False
            self.plates.append((t, gl.framebuffer([t], gl.depth_renderbuffer((w * 2, h * 2)))))
        self.final = gl.framebuffer([gl.renderbuffer((w, h), 3)])
        self.cache, self.meshes, self.relief = OrderedDict(), {}, None
        gl.enable(gl.BLEND)

    def set(self, name, **values):
        """Give a shader its values, passing over any the compiler found unused."""
        p = self.prog[name]
        for k, v in values.items():
            if k in p:
                p[k] = v

    def texture(self, key, make, mip=True, limit=90):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        a = make()
        a = a[..., None] if a.ndim == 2 else a
        t = self.gl.texture((a.shape[1], a.shape[0]), a.shape[2], np.ascontiguousarray(a).tobytes(), alignment=1,
                            dtype={"uint8": "f1", "float32": "f4", "uint16": "nu2"}[a.dtype.name])
        t.repeat_x = t.repeat_y = False
        if mip:
            t.build_mipmaps()
            t.filter = (self.gl.LINEAR_MIPMAP_LINEAR, self.gl.LINEAR)
            t.anisotropy = 8
        else:
            t.filter = (self.gl.NEAREST, self.gl.NEAREST)
        self.cache[key] = t
        while len(self.cache) > limit:
            self.cache.popitem(last=False)[1].release()
        pictures = [k for k in self.cache if k[0] == "picture"]
        while len(pictures) > 6:  # the largest are hundreds of megabytes
            self.cache.pop(pictures.pop(0)).release()
        return t

    def picture(self, name):
        return self.texture(("picture", name), lambda: read_image(name))

    def sprite(self, key, make, box, alpha=1.0, wipe=None):
        self.texture(key, make).use(0)
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        self.set("sprite", image=0, alpha=alpha, wipe=(wipe[0], 1.0) if wipe else (0.0, 0.0),
                 turn=(wipe[1], 0.0) if wipe else (1.0, 0.0))
        self.fill("sprite", box)

    def fill(self, name, box=None):
        self.set(name, box=box or (0, 0, self.w, self.h))
        self.quad[name].render(self.gl.TRIANGLE_STRIP)

    # ---------------------------------------------------------------- pictures

    def flat(self, s, u, t):
        """A painting or photograph filling the page."""
        im = self.picture(s["src"])
        x, y, zoom = (mix(p, q, glide(u)) for p, q in zip(s["a"], s["b"]))
        page, shape = self.w / self.h, im.width / im.height
        hx, hy = 0.5 / zoom * min(1, page / shape), 0.5 / zoom * min(1, shape / page)
        x, y = float(np.clip(x, hx, 1 - hx)), float(np.clip(y, hy, 1 - hy))
        push = (0.0, 0.0, 0.0)
        if s["kind"] == "photo":
            name = s["src"]
            self.texture(("depth", name), lambda: cv2.imread(f"build/depth/{name}.png", cv2.IMREAD_UNCHANGED)).use(1)
            push = tuple(v * (u - 0.5) * 1.7 + 1e-9 for v in s["push"])
        im.use(0)
        self.set("plate", image=0, depth=1, view=(x, y, hx, hy), push=push, time=t,
                 grade=(s.get("warm", 0.0), s.get("sat", 1.0), s.get("gain", 1.0), s.get("gold", 0.0)))
        self.fill("plate")

    def mesh(self, wide, tall, panels, fold):
        key = (round(wide, 4), round(tall, 4), panels, fold)
        if key not in self.meshes:
            c, d = math.cos(math.radians(fold)), math.sin(math.radians(fold))
            each, rows = wide / panels, []
            for i in range(panels):
                s = 1 if i % 2 == 0 else -1
                x0 = (i - panels / 2) * each * c
                z0, z1 = (0, -each * d) if s > 0 else (-each * d, 0)
                for a, b in ((0, 0), (1, 0), (0, 1), (0, 1), (1, 0), (1, 1)):
                    rows.append([x0 + a * each * c, b * tall, mix(z0, z1, a), (i + a) / panels, 1 - b, s * d, 0, c])
            buf = self.gl.buffer(np.array(rows, "f4").tobytes())
            self.meshes[key] = self.gl.vertex_array(self.prog["screen"], [(buf, "3f 2f 3f", "at", "tex", "normal")])
        return self.meshes[key]

    def standing(self, s, u, t):
        """A folding screen on a polished floor, or a hanging scroll, seen by lamplight."""
        gl, scroll = self.gl, s["kind"] == "scroll"
        im = self.picture(s["src"])
        mount = (0.055, 0.30, 0.055, 0.20) if scroll else (0.045, 0.05, 0.045, 0.05)
        size = (im.width / im.height + mount[0] + mount[2], 1 + mount[1] + mount[3])
        panels, fold = (1, 0) if scroll else (s.get("panels", 6), s.get("fold", 17))
        half = size[0] * math.cos(math.radians(fold)) / 2
        x, y, dist, turn = (mix(p, q, glide(u)) for p, q in zip(s["a"], s["b"]))
        target, yaw = np.array([x * half, y, 0.0]), math.radians(turn)
        back = np.array([math.sin(yaw), 0.10, math.cos(yaw)])
        eye = target + dist * back
        back /= np.linalg.norm(back)
        right = np.cross([0, 1, 0], back)
        right /= np.linalg.norm(right)
        m = projection(34, self.w / self.h, 0.03, 20) @ look(eye, back, right)
        lamp = target + [-0.55 + 0.10 * math.sin(t * 0.6), 0.55, 1.15 + 0.05 * math.sin(t * 1.7)]
        base = m @ [0, 0, -6.0, 1]
        line = 3.0 if scroll else float(np.clip((1 - base[1] / base[3]) / 2, -2, 3))
        gl.disable(gl.DEPTH_TEST)
        self.set("room", horizon=line, glow=(0.5 * self.w / self.h - 0.15, 0.42))
        self.fill("room")
        gl.enable(gl.DEPTH_TEST)
        im.use(0)
        self.set("screen", image=0, mount=mount, size=size, eye=tuple(eye), lamp=tuple(lamp), time=t,
                 silk=s.get("silk", (0.16, 0.20, 0.13)), scroll=float(scroll))
        self.prog["screen"]["camera"].write(m.T.astype("f4").tobytes())
        for flip in (1.0,) if scroll else (-1.0, 1.0):
            self.set("screen", flip=flip)
            self.mesh(*size, panels, fold).render()
        gl.disable(gl.DEPTH_TEST)

    def night(self, s, u, t):
        age, wide, k = t - s["t0"], self.w / self.h, self.h / 1080
        zoom = mix(*s.get("zoom", (1.0, 1.06)), glide(u))
        mx, my = s.get("moon", (0.36, 0.36))
        self.set("night", moon=((0.5 + (mx - 0.5) * zoom) * wide, 0.5 + (my - 0.5) * zoom, 0.205 * zoom, 1.0),
                 time=t, dawn=s.get("dawn", 0.0) * ease(u * 1.2))
        self.fill("night")
        if s.get("empty"):
            return
        ox, oy = self.w / 2 + s.get("slide", 0) * k, self.h / 2 + s.get("drop", 0) * k

        def place(key, make, x, y, w, h, sway=0.0):
            x, y = ox + (x - 960 + sway) * zoom * k, oy + (y - 540) * zoom * k
            self.sprite(key, make, (x, y, x + w * zoom * k, y + h * zoom * k))

        sway = 2.2 * math.sin(t * 0.7)
        bx, by = 1010, 372
        song, leave = s.get("song"), s.get("leave")
        song, leave = (s["t0"] + v if v is not None else None for v in (song, leave))
        away = t - leave if leave else -1
        dip = 5 * math.exp(-away * 3) * math.sin(away * 14) if away > 0 else 0
        place(("branch",), bird.branch, 730, 360 + dip, 1240, 620, sway)
        if away < 0:
            beak = lift = puff = 0.0
            if song and t > song - 0.5:
                lift = ease((t - song + 0.5) / 0.4) * ease((leave - 0.1 - t) / 0.5)
                for a, d in SONG:
                    q = (t - song - a) / d
                    if 0 < q < 1:
                        beak = puff = math.sin(math.pi * q) ** 0.5
            elif (age % 5.1) < 0.55 and age > 3:
                lift = 0.5 * math.sin(math.pi * (age % 5.1) / 0.55)
            pose = (round(beak * 5) / 5, round(lift * 8) / 8, round(puff * 3) / 3)
            place(("bird", pose), lambda: bird.perched(*pose), bx, by, 460, 400, sway)
        else:  # across the moon and away
            q = away / 3.6
            x = bx - 1500 * (0.35 * q + 0.65 * q * q) - 60 * ease(away * 3)
            y = by - 60 * math.sin(min(1, q * 2) * math.pi / 2) - 300 * q * q
            size = mix(1.0, 0.36, ease(q))
            phase = int(away * 16 * 5.2) % 16
            if x > -700:
                place(("fly", phase), lambda: bird.flying(phase), x + 230 * (1 - size), y + 200 * (1 - size),
                      460 * size, 400 * size)

    # ---------------------------------------------------------------- map

    RISE = 7.0 / 1.9e6

    def load_relief(self):
        gl = self.gl
        self.field = np.load("build/map_height.npy")
        n, k = 1500, round(1500 * terrain.ASPECT)
        g = np.stack(np.meshgrid(np.linspace(0, 1, k, dtype="f4"), np.linspace(0, 1, n, dtype="f4")), -1).reshape(-1, 2)
        i = np.arange(n * k, dtype="i4").reshape(n, k)
        tri = np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:], i[:-1, 1:], i[1:, :-1], i[1:, 1:]], -1)
        self.set("map", aspect=terrain.ASPECT)
        self.relief = gl.vertex_array(self.prog["map"], [(gl.buffer(g.tobytes()), "2f", "at")], gl.buffer(tri.tobytes()))

    def project(self, m, p):
        p = np.atleast_2d(p)
        h = self.field.shape
        q = np.c_[p[:, 0] / terrain.ASPECT * h[1], p[:, 1] * h[0]].astype("f4").reshape(-1, 1, 2) - 0.5
        z = cv2.remap(self.field, q, None, cv2.INTER_LINEAR).ravel() * self.RISE
        q = np.c_[p[:, 0], -p[:, 1], z, np.ones(len(p))] @ m.T
        return np.c_[(q[:, 0] / q[:, 3] + 1) / 2 * self.w, (1 - q[:, 1] / q[:, 3]) / 2 * self.h]

    def tints(self, t):
        a = np.zeros((80, 4), "f4")
        for k in INK_LIST:
            q = (t - k["t0"]) / k["dur"]
            if q <= 0:
                continue
            for name in k["lands"]:
                i = INDEX[name]
                if a[i, 3] > 0.95:  # a new ruler: the colour itself changes
                    a[i, :3] = mix(a[i, :3], np.array(k["color"]), ease(q))
                else:
                    a[i, :3], a[i, 3] = k["color"], ease(q)
        return a

    def atlas(self, s, u, t):
        if self.relief is None:
            self.load_relief()
        gl, v = self.gl, ease(u) * 0.5 + u * 0.5
        lon, lat, distance, pitch, bearing = (mix(p, q, v) for p, q in zip(s["a"], s["b"]))
        tx, ty = terrain.uv(lon, lat)
        cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        cb, sb = math.cos(math.radians(bearing)), math.sin(math.radians(bearing))
        back = np.array([-sb * cp, -cb * cp, sp_])
        eye = np.array([tx, -ty, 0.0]) + back * distance
        m = projection(34, self.w / self.h, 0.02, 8) @ look(eye, back, np.array([cb, -sb, 0.0]))
        gl.enable(gl.DEPTH_TEST)
        self.texture(("relief",), lambda: cv2.imread("build/map_color.png")[..., ::-1]).use(0)
        self.texture(("field",), lambda: self.field).use(1)
        self.texture(("province",), lambda: cv2.imread("build/map_province.png", 0), mip=False).use(2)
        self.set("map", image=0, height=1, province=2, rise=self.RISE, haze=distance * 1.45, time=t)
        self.prog["map"]["tint"].write(self.tints(t).tobytes())
        self.prog["map"]["camera"].write(m.T.astype("f4").tobytes())
        self.relief.render()
        gl.disable(gl.DEPTH_TEST)
        for r in s.get("roads", ()):
            g = ease((t - s["t0"] - r["wait"]) / r["dur"])
            if g > 0.02:
                self.road(self.project(m, self.course(r["way"], g)), r["color"])
        for k in s.get("spots", ()):
            seen = out((t - s["t0"] - k["wait"]) / 0.5)
            if seen > 0:
                self.spots.append((k, *self.project(m, terrain.uv(*k["at"]))[0], seen))

    @staticmethod
    def course(way, share):
        """A smooth road through the places, drawn as far as `share` of its length."""
        q = np.array([terrain.uv(*c) for c in way])
        q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]])
        pts = []
        for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
            for k in np.linspace(0, 1, 30, endpoint=False):
                pts.append(0.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k**2
                                  + (3 * b - a - 3 * c + d) * k**3))
        pts = np.array([*pts, q[-2]])
        run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
        grid = np.linspace(0, run[-1] * share, 160)
        return np.stack([np.interp(grid, run, pts[:, k]) for k in (0, 1)], 1)

    def road(self, q, color):
        d = np.gradient(q, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        tip, ahead, wide = q[-1], d[-1], 22.0
        side, n = np.c_[-d[:, 1], d[:, 0]] * wide, np.arange(len(q))
        v = np.empty((len(q) * 2, 4), "f4")
        v[::2], v[1::2] = np.c_[q + side, np.ones(len(q)), n], np.c_[q - side, -np.ones(len(q)), n]
        self.strip.write(v.tobytes())
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        self.set("line", wide=wide, ink=color, alpha=1.0)
        self.strip_array.render(self.gl.TRIANGLE_STRIP, vertices=len(v))
        turn = round(math.degrees(math.atan2(-ahead[1], ahead[0])) / 4) * 4
        box = (tip[0] - 34, tip[1] - 34, tip[0] + 34, tip[1] + 34)
        self.sprite(("head", turn, color), lambda: arrow(color, turn), box)

    def labels(self, spots, alpha):
        for k, x, y, seen in spots:
            r = 17 * mix(1.7, 1, seen)
            self.sprite(("dot", k["color"]), lambda: dot(k["color"]), (x - r, y - r, x + r, y + r), alpha * seen)
        for k, x, y, seen in spots:
            key = ("slip", k["ja"], k["size"])
            a = self.texture(key, lambda: letters.slip(k["ja"], k["zh"], k["size"], max(22, k["size"] * 0.66)))
            w, h = a.width / 2, a.height / 2
            left = x + (6 if k["side"] > 0 else -6 - w)
            top = y - h * k["lift"] + 12 * (1 - seen)
            self.sprite(key, None, (left, top, left + w, top + h), alpha * seen)

    # ---------------------------------------------------------------- frame

    def scene(self, slot, s, t):
        tex, fbo = self.plates[slot]
        fbo.use()
        fbo.clear(0.055, 0.105, 0.18, 1)
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        self.spots = []
        draw = {"plate": self.flat, "photo": self.flat, "screen": self.standing, "scroll": self.standing,
                "night": self.night, "map": self.atlas}[s["kind"]]
        draw(s, (t - s["t0"]) / (s["t1"] - s["t0"]), t)
        tex.build_mipmaps()
        return tex, 0.8 if s["kind"] == "map" else 0.0

    @staticmethod
    def veil(t):
        """How far the gold clouds have closed at time t."""
        for c in (s["t0"] for s in SHOT_LIST if s.get("clouds")):
            d = t - c
            if -1.15 < d < 1.45:
                return ease((d + 1.15) / 1.0) if d < 0 else ease((1.45 - d) / 1.3)
        return 0.0

    def frame(self, t):
        j = bisect_right([s["t0"] for s in SHOT_LIST], t + 1e-6) - 1
        s, before = SHOT_LIST[j], SHOT_LIST[j - 1] if j else None
        age, length = t - s["t0"], s.get("dissolve", 0.45)
        blend = 1.0 if not before or s.get("clouds") or length == 0 else ease(age / length)
        fade = ease(t / 1.6) * ease((TOTAL - t) / 1.8)
        other, tilt = self.scene(1, before, t) if blend < 1 else (None, 0.0)
        mine, tilt_now = self.scene(0, s, t)
        spots = self.spots
        wet = np.zeros(3)
        for k, share in ((s, blend), (before, 1 - blend)):
            if k and share > 0:
                q = np.array(k.get("weather", (0, 0, 0)), "f8")
                if "storm" in k:  # weather that clears during the shot
                    q *= 1 - ease((t - k["t0"] - k["storm"][0]) / k["storm"][1])
                wet += q * share
        mine.use(0)
        (other or mine).use(1)
        self.set("finish", now=0, last=1, blend=blend, nowTilt=tilt_now, lastTilt=tilt, weather=tuple(wet),
                 fade=fade, time=t, low=1.0)
        self.final.use()
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        self.fill("finish")
        if spots:
            self.labels(spots, min(blend, ease((s["t1"] - t) / 0.3)))
        cover = self.veil(t)
        rim = mix(before.get("rim", 0), s.get("rim", 0), blend) if before else s.get("rim", 0)
        if cover > 0 or rim > 0:
            self.set("clouds", cover=cover, rim=rim, time=t, seed=s.get("seed", 2.0),
                     dim=mix(s.get("dim", 1.0), 1.0, cover) * fade)
            self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
            self.fill("clouds")
        self.writing(t)
        return self.final.read(components=3, alignment=1)

    def writing(self, t):
        for n, m in enumerate(MARK_LIST):
            age, left = t - m["t0"], m["t1"] - t
            if not (age > 0 and left > 0):
                continue
            a = self.texture(("mark", n), lambda: MAKE[m["kind"]](m))
            w, h = a.width / 2, a.height / 2
            x = (W - w) / 2 if m["x"] == 0 else m["x"] if m["x"] > 0 else W + m["x"] - w
            y, wipe = m["y"], None
            alpha = ease(age / 0.45) * ease(left / 0.45)
            if m["kind"] == "poem":
                wipe = (min(1.0, age / m.get("write", 1.6)), m["ja"].count("\n") + 1)
            elif m["kind"] == "seal":  # pressed on to the page
                k = mix(1.45, 1, out(age / 0.22))
                x, y, w, h = x - w * (k - 1) / 2, y - h * (k - 1) / 2, w * k, h * k
                alpha = ease(age / 0.16) * ease(left / 0.4)
            else:
                y += 16 * (1 - out(age / 0.7))
            self.sprite(("mark", n), None, (x, y, x + w, y + h), alpha, wipe)
        for n, (a, b, text) in enumerate(NOTES):
            if a < t < b:
                tex = self.texture(("note", n), lambda: letters.note(text))
                alpha = 0.82 * ease((t - a) / 0.5) * ease((b - t) / 0.35)
                self.sprite(("note", n), None, (24, 12, 24 + tex.width / 2, 12 + tex.height / 2), alpha)
        for n, (a, b, ja, zh) in enumerate(CAPTIONS):
            if a - 0.1 < t < b + 0.05:
                tex = self.texture(("cap", n), lambda: letters.caption(ja, zh))
                w, h = tex.width / 2, tex.height / 2
                alpha = ease((t - a + 0.1) / 0.16) * ease((b + 0.05 - t) / 0.15)
                self.sprite(("cap", n), None, ((W - w) / 2, 1060 - h, (W + w) / 2, 1060), alpha)


@lru_cache(None)
def dot(color):
    n = 136
    y, x = np.mgrid[:n, :n] - (n - 1) / 2
    r = np.hypot(x, y)
    a, ring = np.clip(60 - r, 0, 1), np.clip(44 - r, 0, 1)[..., None]
    rgb = np.array([250, 240, 214]) * (1 - ring) + np.array(color) * 255 * ring
    shade = np.exp(-((np.maximum(r - 56, 0) / 7) ** 2)) * 0.45
    return np.dstack([rgb * a[..., None], np.maximum(a, shade) * 255]).clip(0, 255).astype("u1")


def arrow(color, turn):
    im = Image.new("RGBA", (272, 272), (250, 240, 214, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(246, 136), (92, 44), (126, 136), (92, 228)], fill=(250, 240, 214, 255))
    d.polygon([(222, 136), (112, 70), (140, 136), (112, 202)], fill=(*(round(c * 255) for c in color), 255))
    return letters.finish(im.rotate(turn, Image.BICUBIC).resize((136, 136), Image.LANCZOS))


def stamped(m):
    return letters.seal("伝承", "传说") if m["what"] == "legend" else letters.seal("史料", "史料", (38, 62, 110))


MAKE = {
    "slip": lambda m: letters.slip(m["ja"], m["zh"], m.get("size", 40), m.get("small", 26)),
    "seal": stamped,
    "name": lambda m: letters.plate(m["ja"], m["years"], m["zh"]),
    "poem": lambda m: letters.upright(m["ja"], letters.BRUSH, m.get("size", 80), steps=m.get("steps"), blur=11),
    "title": lambda m: letters.upright(m["ja"], letters.BRUSH, m.get("size", 170), blur=16, pitch=1.0),
    "flat": lambda m: letters.flat(m["ja"], m.get("font", letters.MINCHO), m.get("size", 40),
                                   m.get("color", letters.CREAM), spacing=m.get("spacing", 0)),
}

if "covers" not in sys.argv:
    from timeline import CAPTIONS, FPS, INK_LIST, MARK_LIST, SHOT_LIST, TOTAL

    NOTES = []
    for _s in SHOT_LIST:
        _n = PICTURES.get(_s.get("src"), {}).get("note") or _s.get("note")
        if _n and NOTES and NOTES[-1][2] == _n and abs(NOTES[-1][1] - _s["t0"]) < 0.02:
            NOTES[-1] = (NOTES[-1][0], _s["t1"], _n)
        elif _n:
            NOTES.append((_s["t0"] + (0.9 if _s.get("clouds") else 0.1), _s["t1"], _n))


def encode(path):
    cmd = (f"ffmpeg -v error -y -f rawvideo -s {W}x{H} -pix_fmt rgb24 -r {FPS} -i - -vf "
           "vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 "
           f"-color_trc bt709 -c:v libx264 -preset medium -crf 17 {path}")
    return sp.Popen(cmd.split(), stdin=sp.PIPE)


def picture(screen, t):
    return Image.fromarray(np.frombuffer(screen.frame(t), "u1").reshape(H, W, 3)[::-1])


def main():
    if "covers" in sys.argv:
        from cover import covers

        covers(Screen)
        return
    Path("build/check").mkdir(exist_ok=True)
    screen = Screen()
    if "still" in sys.argv:
        for t in sys.argv[2:]:
            picture(screen, float(t)).save(f"build/check/{float(t):07.2f}.jpg", quality=92)
    elif "sample" in sys.argv:
        want = [int(v) for v in sys.argv[2:]] or range(len(SHOT_LIST))
        for page in range(0, len(want), 12):
            sheet = Image.new("RGB", (640 * 3, 360 * 4))
            for k, n in enumerate(want[page : page + 12]):
                s = SHOT_LIST[n]
                im = picture(screen, mix(s["t0"], s["t1"], 0.62))
                sheet.paste(im.resize((640, 360), Image.LANCZOS), (k % 3 * 640, k // 3 * 360))
            sheet.save(f"build/check/sheet{page // 12}.jpg", quality=90)
    else:
        part = "build/picture.part.mp4"
        with encode(part) as p:
            for n in range(round(TOTAL * FPS)):
                if n % 900 == 0:
                    print(f"{n / FPS:6.1f} / {TOTAL:.1f} s", flush=True)
                p.stdin.write(screen.frame(n / FPS))
            p.stdin.close()
            assert p.wait() == 0
        os.replace(part, "build/picture.mp4")


if __name__ == "__main__":
    main()
