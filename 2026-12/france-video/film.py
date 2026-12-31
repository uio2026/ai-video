"""Draw the film: python film.py [sample | still SECONDS ... | covers]"""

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
from PIL import Image

os.chdir(Path(__file__).resolve().parent)
import signs
import terrain
from plan import LINES
from timeline import BAR, CUES, FPS, LENGTH, SHOT_LIST, SIGN_LIST, TOTAL

W, H = 1920, 1080
if os.environ.get("CHINESE"):
    signs.use_han(os.environ["CHINESE"])


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def out(x):
    return 1 - (1 - min(1.0, max(0.0, x))) ** 3


def mix(a, b, t):
    return a + (b - a) * t


class Screen:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.gl = gl = moderngl.create_standalone_context()
        read = lambda n: Path("shaders", n).read_text(encoding="utf8")
        quad = read("quad.vert")
        corners = gl.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4"))
        self.prog, self.quad = {}, {}
        for name in ("photo", "clip", "finish", "sprite"):
            p = gl.program(vertex_shader=quad, fragment_shader=read(name + ".frag"))
            p["page"] = (w, h)
            self.prog[name] = p
            self.quad[name] = gl.vertex_array(p, [(corners, "2f", "at")])
        self.map = gl.program(vertex_shader=read("map.vert"), fragment_shader=read("map.frag"))
        self.line = gl.program(vertex_shader=read("line.vert"), fragment_shader=read("line.frag"))
        self.line["page"] = (w, h)
        self.strip = gl.buffer(reserve=1 << 20, dynamic=True)
        self.strip_array = gl.vertex_array(self.line, [(self.strip, "3f", "at")])
        # Photographs and the map are drawn at twice the size and reduced.
        self.plates = []
        for _ in range(2):
            t = gl.texture((w * 2, h * 2), 4, dtype="f2")
            t.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
            t.repeat_x = t.repeat_y = False
            self.plates.append((t, gl.framebuffer([t], gl.depth_renderbuffer((w * 2, h * 2)))))
        self.final = gl.framebuffer([gl.renderbuffer((w, h), 3)])
        self.cache = OrderedDict()
        self.relief = None
        gl.enable(gl.BLEND)

    def texture(self, key, make, mip=True, limit=40):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        a = make()
        a = a[..., None] if a.ndim == 2 else a
        t = self.gl.texture(
            (a.shape[1], a.shape[0]), a.shape[2], np.ascontiguousarray(a).tobytes(), alignment=1,
            dtype={"uint8": "f1", "float32": "f4", "uint16": "nu2"}[a.dtype.name],
        )
        t.repeat_x = t.repeat_y = False
        if mip:
            t.build_mipmaps()
            t.filter = (self.gl.LINEAR_MIPMAP_LINEAR, self.gl.LINEAR)
            t.anisotropy = 8
        self.cache[key] = t
        while len(self.cache) > limit:
            self.cache.popitem(last=False)[1].release()
        return t

    def sprite(self, key, make, box, alpha=1.0, glint=-9.0):
        self.texture(key, make).use(0)
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        p = self.prog["sprite"]
        p["box"], p["alpha"], p["glint"] = box, alpha, glint
        self.quad["sprite"].render(self.gl.TRIANGLE_STRIP)

    # ---------------------------------------------------------------- shots

    def photo(self, s, u):
        src = s["src"]
        im = self.texture(src, lambda: cv2.imread(f"build/photos/{src}.jpg")[..., ::-1])
        dp = self.texture(
            src + ".depth", lambda: cv2.imread(f"build/depth/{src}.png", cv2.IMREAD_UNCHANGED)
        )
        x, y, zoom = (mix(p, q, u) for p, q in zip(s["a"], s["b"]))
        page, shape = self.w / self.h, im.width / im.height
        hx = 0.5 / zoom * min(1, page / shape)
        hy = 0.5 / zoom * min(1, shape / page)
        x, y = np.clip(x, hx, 1 - hx), np.clip(y, hy, 1 - hy)
        k = (u - 0.5) * 1.7
        p = self.prog["photo"]
        im.use(0), dp.use(1)
        p["image"], p["depth"] = 0, 1
        p["box"] = (0, 0, self.w, self.h)
        p["view"] = (x, y, hx, hy)
        p["push"] = tuple(v * k for v in s["push"])
        p["grade"] = (s.get("warm", 0), s.get("sat", 1), s.get("gain", 1))
        self.quad["photo"].render(self.gl.TRIANGLE_STRIP)

    reader = None

    def footage(self, s, n):
        """Frame n of a clip. Source frames map one to one, so motion stays even."""
        key = (s["src"], s["t0"])
        if not self.reader or self.reader["key"] != key or self.reader["n"] > n:
            if self.reader:
                self.reader["pipe"].kill()
            path = f"build/clips/{s['src']}.mkv"
            info = sp.check_output(
                ["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                 "stream=width,height,avg_frame_rate", "-of", "csv=p=0", path], text=True
            ).strip().split(",")
            w, h = int(info[0]), int(info[1])
            a, b = map(int, info[2].split("/"))
            step = 2 if a / b > 40 else 1
            cmd = ["ffmpeg", "-v", "fatal", "-ss", str(s["at"] + n * step * b / a), "-i", path]
            cmd += ["-vf", f"select='not(mod(n,{step}))'", "-fps_mode", "passthrough"]
            cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            self.reader = {"key": key, "n": n - 1, "w": w, "h": h, "frame": None}
            self.reader["pipe"] = sp.Popen(cmd, stdout=sp.PIPE, bufsize=1 << 24)
        r = self.reader
        while r["n"] < n:
            raw = r["pipe"].stdout.read(r["w"] * r["h"] * 3)
            if len(raw) < r["w"] * r["h"] * 3:
                raise RuntimeError(f"{s['src']} ran out of frames at {n}")
            r["frame"], r["n"] = raw, r["n"] + 1
        return r

    def clip(self, s, u, t):
        n = max(0, round((t - s["t0"]) * FPS))
        r = self.footage(s, n)
        key = ("clip", r["w"], r["h"])
        tex = self.texture(key, lambda: np.zeros((r["h"], r["w"], 3), "u1"), mip=False)
        tex.write(r["frame"], alignment=1)
        tex.use(0)
        zoom = mix(*s.get("zoom", (1.0, 1.0)), u)
        page, shape = self.w / self.h, r["w"] / r["h"]
        p = self.prog["clip"]
        p["box"] = (0, 0, self.w, self.h)
        p["size"] = (min(1, page / shape) / zoom, min(1, shape / page) / zoom)
        p["grade"] = (s.get("warm", 0), s.get("sat", 1), s.get("gain", 1))
        self.quad["clip"].render(self.gl.TRIANGLE_STRIP)

    # ---------------------------------------------------------------- map

    RISE = 8.0 / 1.72e6

    def load_relief(self):
        gl = self.gl
        self.field = np.load("build/map_height.npy")
        n, k = 1400, 2100
        axes = [np.linspace(0, 1, v, dtype="f4") for v in (k, n)]
        g = np.stack(np.meshgrid(*axes), -1).reshape(-1, 2)
        i = np.arange(n * k, dtype="i4").reshape(n, k)
        self.map["aspect"] = terrain.ASPECT
        tri = np.stack([i[:-1, :-1], i[1:, :-1], i[:-1, 1:], i[:-1, 1:], i[1:, :-1], i[1:, 1:]], -1)
        self.relief = gl.vertex_array(
            self.map, [(gl.buffer(g.tobytes()), "2f", "at")], gl.buffer(tri.tobytes())
        )
        course = []
        for leg in terrain.COURSE:
            p = np.array([terrain.uv(*q) for q in leg])
            p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
            pts = []
            for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
                for k in np.linspace(0, 1, 40, endpoint=False):
                    pts.append(0.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k**2
                                      + (3 * b - a - 3 * c + d) * k**3))
            pts = np.array([*pts, p[-2]])
            run = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
            grid = np.linspace(0, run[-1], 260)
            course.append(np.stack([np.interp(grid, run, pts[:, k]) for k in (0, 1)], 1))
        self.course = course

    def altitude(self, p):
        q = np.asarray(p, "f4").reshape(-1, 1, 2) * len(self.field) - 0.5
        return cv2.remap(self.field, q, None, cv2.INTER_LINEAR).ravel()

    def camera(self, target, distance, pitch, bearing):
        tx, ty = target[0], -target[1]
        cp, sp_ = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
        cb, sb = math.cos(math.radians(bearing)), math.sin(math.radians(bearing))
        back = np.array([-sb * cp, -cb * cp, sp_])
        eye = np.array([tx, ty, 0]) + back * distance
        right = np.array([cb, -sb, 0.0])
        up = np.cross(back, right)
        view = np.eye(4)
        view[:3, :3] = [right, up, back]
        view[:3, 3] = -view[:3, :3] @ eye
        f = 1 / math.tan(math.radians(17))
        near, far = 0.02, 8
        proj = np.zeros((4, 4))
        proj[0, 0], proj[1, 1] = f * self.h / self.w, f
        proj[2, 2], proj[2, 3] = (far + near) / (near - far), 2 * far * near / (near - far)
        proj[3, 2] = -1
        return proj @ view

    def project(self, m, p):
        p = np.atleast_2d(p)
        z = self.altitude(p) * self.RISE
        q = np.c_[p[:, 0], -p[:, 1], z, np.ones(len(p))] @ m.T
        return np.c_[(q[:, 0] / q[:, 3] + 1) / 2 * self.w, (1 - q[:, 1] / q[:, 3]) / 2 * self.h]

    def head(self, g):
        leg = min(3, int(g))
        c = self.course[leg]
        x = min(1, g - leg) * (len(c) - 1)
        i = min(len(c) - 2, int(x))
        return mix(c[i], c[i + 1], x - i)

    def progress(self, s, t):
        if s["view"] == "finale":
            return 4.0
        if s["view"] == "leg":
            return s["a"] + ease((t - s["t0"] - 0.25) / (s["t1"] - s["t0"] - 1.15))
        i, g = s["line"], 0.0
        for line, lo, hi in ((i, 0, 1), (i + 1, 1, 2), (i + 1, 2, 3), (i + 2, 3, 4)):
            a, d = CUES[line], LENGTH[line]
            if line == i + 1:
                a, d = a + (lo - 1) * d * 0.5, d * 0.5
            else:
                a, d = a + d * 0.25, d * 0.75
            g += ease((t - a) / d)
        return g

    def atlas(self, s, u, t):
        if self.relief is None:
            self.load_relief()
        gl = self.gl
        g = self.progress(s, t)
        if s["view"] == "leg":
            a = np.array(terrain.uv(*terrain.STOPS[s["a"]][2:4]))
            b = np.array(terrain.uv(*terrain.STOPS[s["b"]][2:4]))
            v = ease((t - s["t0"]) / (s["t1"] - s["t0"]))
            focus = mix(mix(a, b, v), (a + b) / 2, 0.45) + [0, 0.006]
            reach = np.linalg.norm(b - a)
            distance = mix(0.46, 0.38, u) * (0.62 + reach * 2.5)
            pitch, bearing = mix(50, 43, u), mix(-9, 9, u)
        elif s["view"] == "overview":
            focus = np.array(terrain.uv(3.6, 46.35))
            distance, pitch, bearing = mix(1.14, 0.98, out(u)), mix(72, 58, ease(u)), mix(-7, 4, u)
        else:
            focus = np.array(terrain.uv(3.9, 46.30))
            distance, pitch, bearing = mix(0.88, 1.06, out(u)), mix(54, 60, u), mix(8, -2, u)
        m = self.camera(focus, distance, pitch, bearing)
        gl.enable(gl.DEPTH_TEST)
        self.texture("relief", lambda: cv2.imread("build/map_color.png")[..., ::-1]).use(0)
        self.texture("field", lambda: self.field).use(1)
        self.map["image"], self.map["height"] = 0, 1
        self.map["rise"] = self.RISE
        self.map["haze"] = distance * 1.40
        self.map["camera"].write(m.T.astype("f4").tobytes())
        self.relief.render()
        gl.disable(gl.DEPTH_TEST)

        done = [self.course[k] for k in range(min(4, int(g)))]
        if g < 4:
            c = self.course[int(g)]
            n = (g - int(g)) * (len(c) - 1)
            done.append(np.vstack([c[: int(n) + 1], self.head(g)]))
        path = np.vstack(done)
        path = path[np.r_[True, np.linalg.norm(np.diff(path, axis=0), axis=1) > 1e-7]]
        if len(path) > 2:
            q = self.project(m, path)
            for k in range(2):
                q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
            d = np.gradient(q, axis=0)
            d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
            wide = 26.0
            side = np.c_[-d[:, 1], d[:, 0]] * wide
            v = np.empty((len(q) * 2, 3), "f4")
            v[::2], v[1::2] = np.c_[q + side, np.ones(len(q))], np.c_[q - side, -np.ones(len(q))]
            self.strip.write(v.tobytes())
            gl.blend_func = gl.ONE, gl.ONE_MINUS_SRC_ALPHA
            self.line["wide"] = wide
            self.strip_array.render(gl.TRIANGLE_STRIP, vertices=len(v))
        self.stops = []
        for k, (name, zh, lon, lat, days) in enumerate(terrain.STOPS):
            x, y = self.project(m, terrain.uv(lon, lat))[0]
            seen = out((g - k + 0.16) / 0.14) if k else out((t - s["t0"]) / 0.4)
            if s["view"] == "leg" and k not in (s["a"], s["b"]):
                continue
            if s["view"] == "finale":
                seen = 1
            if seen > 0:
                self.stops.append((k, x, y, seen))
        if 0.002 < g % 1 < 0.998:
            x, y = self.project(m, self.head(g))[0]
            self.sprite("pin", signs.pin, (x - 40, y - 40, x + 40, y + 40))

    # Labels stay sharp, so they are drawn after the miniature blur.
    ANCHOR = {0: (-1, -0.75), 1: (0.62, -1.02), 2: (-1.0, -0.5), 3: (-1.0, -0.42), 4: (0.80, 0.95)}

    def labels(self, alpha):
        for k, x, y, seen in self.stops:
            r = 34 * mix(1.6, 1, seen)
            self.sprite("pin", signs.pin, (x - r, y - r, x + r, y + r), alpha * seen)
        for k, x, y, seen in self.stops:
            name, zh, *_, days = terrain.STOPS[k]
            a, margin = signs.label(name, zh, days)
            w, h = a.shape[1] / 2, a.shape[0] / 2
            ax, ay = self.ANCHOR[k]
            cx = x + ax * (w / 2 - margin + 28)
            cy = y + ay * (h / 2 - margin + 14) + 14 * (1 - seen)
            self.sprite(("stop", k), lambda: a, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), alpha * seen)

    # ---------------------------------------------------------------- frame

    def scene(self, slot, s, t):
        tex, fbo = self.plates[slot]
        fbo.use()
        fbo.clear(0.80, 0.88, 0.92, 1)
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        u = (t - s["t0"]) / (s["t1"] - s["t0"])
        if s["kind"] == "photo":
            self.photo(s, u)
        elif s["kind"] == "clip":
            self.clip(s, u, t)
        else:
            self.atlas(s, u, t)
        tex.build_mipmaps()
        return tex, 1.0 if s["kind"] == "map" else 0.0

    def frame(self, t):
        j = bisect_right([s["t0"] for s in SHOT_LIST], t + 1e-6) - 1
        s = SHOT_LIST[j]
        before = SHOT_LIST[j - 1] if j else None
        age = t - s["t0"]
        p = self.prog["finish"]
        blend, now_zoom, last_zoom = 1.0, 1.0, 1.0
        if before and "map" in (s["kind"], before["kind"]) and age < 0.62:
            blend = ease(age / 0.62)
            if before["kind"] == "map":  # fly down into the place
                last_zoom = 1 + 1.6 * ease(age / 0.62 * 0.5)
                now_zoom = 1 + 0.10 * (1 - out(age / 0.62))
        elif before and s.get("dissolve") and age < 0.5:
            blend = ease(age / 0.5)
        if blend < 1:
            self.stops = []
            other, p["lastTilt"] = self.scene(1, before, t)
            p["toward"] = (0.5, 0.5)
            for k, x, y, _ in self.stops:
                if before.get("view") == "leg" and k == before["b"]:
                    p["toward"] = (x / self.w, 1 - y / self.h)
            other.use(1)
        self.stops = []
        mine, p["nowTilt"] = self.scene(0, s, t)
        mine.use(0)
        if blend < 1:
            other.use(1)
        p["now"], p["last"] = 0, 1
        p["blend"], p["nowZoom"], p["lastZoom"] = blend, now_zoom, last_zoom
        p["fade"] = ease(t / 0.9) * ease((TOTAL - t) / 1.7)
        p["time"], p["captions"] = t % 61, 1.0
        p["box"] = (0, 0, self.w, self.h)
        self.final.use()
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        self.quad["finish"].render(self.gl.TRIANGLE_STRIP)
        if self.stops:
            leaving = ease((s["t1"] - t) / 0.25) if s["view"] != "finale" else ease((s["t1"] - t) / 0.2)
            self.labels(min(blend, leaving))
        for k, q in enumerate(SIGN_LIST):
            age, left = t - q["t0"], q["t0"] + q["hold"] - t
            if age > 0 and left > 0:
                self.sign(q, ease(age / 0.3) * ease(left / 0.28), 26 * (1 - out(age / 0.55)), age)
        i = bisect_right(CUES, t) - 1
        if i >= 0:
            a = ease((t - CUES[i]) / 0.12) * ease((CUES[i] + LENGTH[i] + 0.26 - t) / 0.18)
            if a > 0:
                en, zh, _ = LINES[i]
                self.sprite(("cap", i), lambda: signs.caption(en, zh), (0, 898, W, 1048), a)
        return self.final.read(components=3, alignment=1)

    def sign(self, q, alpha, drop, age):
        title = q.get("title")
        main = q["main"].replace("DAYS IN", "DAYS\nIN") if title else q["main"]
        size = 1.75 if title else 1.32 if q.get("city") else 0.92
        a, margin = signs.plaque(q["top"], main, q["zh"], size)
        w, h = a.shape[1] / 2, a.shape[0] / 2
        m = margin
        if title:
            x, y = (W - w) / 2, 430 - h / 2
        else:
            x = W - 84 - (w - m) if q.get("side") == "right" else 84 - m
            y = 74 - m
        y += drop
        self.sprite(("sign", main, size), lambda: a, (x, y, x + w, y + h), alpha, age * 1.35 - 0.55)


def encode(path, total):
    cmd = f"ffmpeg -v error -y -f rawvideo -s {W}x{H} -pix_fmt rgb24 -r {FPS} -i - -vf vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -preset medium -crf 16 {path}"
    return sp.Popen(cmd.split(), stdin=sp.PIPE)


def picture(screen, t):
    raw = np.frombuffer(screen.frame(t), "u1").reshape(H, W, 3)[::-1]
    return Image.fromarray(raw)


def covers():
    """Compose each cover for its own shape from the photograph of the Bay of Angels."""
    looks = (
        ("out/cover.jpg", 1920, 1080, (0.30, 0.50, 1.0), 1.95, (0.715, 0.60)),
        ("out/cover-vertical.jpg", 1080, 1920, (0.36, 0.50, 1.0), 2.05, (0.5, 0.735)),
    )
    for name, w, h, view, size, (cx, cy) in looks:
        screen = Screen(w, h)
        tex, fbo = screen.plates[0]
        fbo.use()
        screen.gl.blend_func = screen.gl.ONE, screen.gl.ZERO
        screen.photo({"src": "nice", "a": view, "b": view, "push": (0, 0, 0)}, 0.5)
        tex.build_mipmaps()
        p = screen.prog["finish"]
        tex.use(0)
        p["now"], p["last"], p["blend"], p["nowTilt"], p["nowZoom"] = 0, 0, 1.0, 0.0, 1.0
        p["fade"], p["time"], p["captions"], p["box"] = 1.0, 0.0, 0.0, (0, 0, w, h)
        screen.final.use()
        screen.quad["finish"].render(screen.gl.TRIANGLE_STRIP)
        a, _ = signs.plaque("PARIS – NICE BY TRAIN", "TWELVE DAYS\nIN FRANCE", "法国十二日", size)
        pw, ph = a.shape[1] / 2, a.shape[0] / 2
        x, y = cx * w - pw / 2, cy * h - ph / 2
        screen.sprite("title", lambda: a, (x, y, x + pw, y + ph))
        raw = np.frombuffer(screen.final.read(components=3, alignment=1), "u1")
        Image.fromarray(raw.reshape(h, w, 3)[::-1]).save(name, quality=95, subsampling=0)


def main():
    if "covers" in sys.argv:
        covers()
        return
    Path("build/check").mkdir(exist_ok=True)
    screen = Screen()
    if "still" in sys.argv:
        for t in sys.argv[2:]:
            picture(screen, float(t)).save(f"build/check/{float(t):07.2f}.png")
    elif "sample" in sys.argv:
        want = [int(v) for v in sys.argv[2:]] or range(len(SHOT_LIST))
        shots = [SHOT_LIST[i] for i in want]
        for page in range(0, len(shots), 12):
            sheet = Image.new("RGB", (640 * 3, 360 * 4))
            for k, s in enumerate(shots[page : page + 12]):
                im = picture(screen, mix(s["t0"], s["t1"], 0.6))
                sheet.paste(im.resize((640, 360), Image.LANCZOS), (k % 3 * 640, k // 3 * 360))
            sheet.save(f"build/check/sheet{page // 12}.jpg", quality=90)
    else:
        part = "build/picture.part.mp4"
        with encode(part, TOTAL) as p:
            for n in range(round(TOTAL * FPS)):
                if n % 600 == 0:
                    print(f"{n / FPS:6.1f} / {TOTAL:.1f} s", flush=True)
                p.stdin.write(screen.frame(n / FPS))
            p.stdin.close()
            assert p.wait() == 0
        os.replace(part, "build/picture.mp4")


if __name__ == "__main__":
    main()
