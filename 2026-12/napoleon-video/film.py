"""Draw the film.

python film.py                 render every part that is missing and join them
python film.py part N ...      render these one-minute parts again
python film.py still SECONDS|KEY ...   single frames into build/look
python film.py sheet [A B]     contact sheets of the shots, or of the shots between two times
"""

import json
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
import letters
from assets import CLIPS, PICTURES, clip_path, view_path

W, H = 1920, 1080
PART = 1800  # frames in a part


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


def read_image(path, top=6400):
    if os.environ.get("DRAFT") and not Path(path).exists():
        return np.full((900, 1600, 3), 70, "u1")
    im = cv2.imdecode(np.fromfile(path, "u1"), cv2.IMREAD_COLOR)
    k = top / max(im.shape[:2])
    if k < 1:
        im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    return im[..., ::-1]


class Screen:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.gl = gl = moderngl.create_standalone_context()
        common = Path("shaders/common.glsl").read_text(encoding="utf8")
        read = lambda n: Path("shaders", n).read_text(encoding="utf8").replace("#include common.glsl", common)
        corners = gl.buffer(np.array([0, 0, 1, 0, 0, 1, 1, 1], "f4"))
        self.prog, self.quad = {}, {}
        for name in ("plate", "paper", "ink", "wall", "frame", "still", "sprite", "finish"):
            self.prog[name] = gl.program(vertex_shader=read("quad.vert"), fragment_shader=read(name + ".frag"))
            self.quad[name] = gl.vertex_array(self.prog[name], [(corners, "2f", "at")])
            self.set(name, page=(w, h))
        self.plates = []
        for _ in range(2):
            t = gl.texture((w, h), 4, dtype="f2")
            t.repeat_x = t.repeat_y = False
            self.plates.append((t, gl.framebuffer([t])))
        self.final = gl.framebuffer([gl.renderbuffer((w, h), 3)])
        self.cache = OrderedDict()
        self.video = {}
        self.stream = [gl.texture((W, H), 3, alignment=1) for _ in range(2)]
        gl.enable(gl.BLEND)

    def set(self, name, **values):
        """Give a shader its values, passing over any the compiler found unused."""
        p = self.prog[name]
        for k, v in values.items():
            if k in p:
                p[k] = v

    def texture(self, key, make, limit=160):
        if key in self.cache:
            self.cache.move_to_end(key)
            return self.cache[key]
        a = make()
        a = a[..., None] if a.ndim == 2 else a
        t = self.gl.texture((a.shape[1], a.shape[0]), a.shape[2], np.ascontiguousarray(a).tobytes(), alignment=1)
        t.repeat_x = t.repeat_y = False
        t.build_mipmaps()
        t.filter = (self.gl.LINEAR_MIPMAP_LINEAR, self.gl.LINEAR)
        t.anisotropy = 8
        self.cache[key] = t
        while len(self.cache) > limit:
            self.cache.popitem(last=False)[1].release()
        pictures = [k for k in self.cache if k[0] == "picture"]
        while len(pictures) > 16:
            self.cache.pop(pictures.pop(0)).release()
        return t

    def picture(self, name):
        return self.texture(("picture", name), lambda: read_image(view_path(name)))

    def depth(self, name):
        path = Path(f"build/depth/{name}.png")
        flat = np.full((8, 8), 115, "u1")
        return self.texture(("depth", name), lambda: cv2.imread(str(path), 0) if path.exists() else flat)

    def fill(self, name, box=None):
        self.set(name, box=box or (0, 0, self.w, self.h))
        self.quad[name].render(self.gl.TRIANGLE_STRIP)

    def sprite(self, key, make, box, alpha=1.0):
        self.texture(key, make).use(0)
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        self.set("sprite", image=0, alpha=alpha)
        self.fill("sprite", box)

    # ---------------------------------------------------------------- shots

    def view(self, im, at, page=None):
        """Centre and half size of the window of shape `page` on a picture, zoomed 1 = the picture just covers."""
        x, y, zoom = at
        page, shape = page or self.w / self.h, im.width / im.height
        hx, hy = 0.5 / zoom * min(1, page / shape), 0.5 / zoom * min(1, shape / page)
        return float(np.clip(x, hx, 1 - hx)), float(np.clip(y, hy, 1 - hy)), hx, hy

    def plate(self, s, u, t):
        im = self.picture(s["src"])
        at = [mix(p, q, glide(u)) for p, q in zip(s["a"], s["b"])]
        at[2] = 1 / mix(1 / s["a"][2], 1 / s["b"][2], glide(u))
        push = s.get("push", (0.010, 0.0, 0.030))
        self.depth(s["src"]).use(1)
        im.use(0)
        self.set("plate", image=0, depth=1, view=self.view(im, at), push=tuple(v * (u - 0.5) * 2 + 1e-9 for v in push), time=t,
                 grade=(s.get("warm", 0.0), s.get("sat", 1.0), s.get("gain", 1.0), s.get("candle", 0.35)), spot=s.get("spot", (0.5, 0.42)))
        self.fill("plate")

    def stream_into(self, slot, frame):
        self.stream[slot].write(np.ascontiguousarray(frame).tobytes())
        self.stream[slot].use(0)

    def table(self, s, u, t):
        frame = table_frame(s["src"], t)
        self.stream_into(self.slot, frame)
        self.set("still", image=0, view=(0.5, 0.5, 0.5, 0.5), gain=1.0, warm=0.0, time=t)
        self.fill("still")

    def clip(self, s, u, t):
        self.stream_into(self.slot, self.footage(s, t - s["t0"]))
        z = mix(s.get("z0", 1.0), s.get("z1", 1.04), u)
        self.set("still", image=0, view=(s.get("x", 0.5), s.get("y", 0.5), 0.5 / z, 0.5 / z), gain=s.get("gain", 0.85), warm=s.get("warm", 0.6), time=t)
        self.fill("still")

    def footage(self, s, age):
        """Frame of a clip, read on in order; a clip too short for its shot runs back."""
        key = (s["src"], self.slot)
        if self.video.get("key" + str(self.slot)) != s["src"]:
            old = self.video.pop(self.slot, None)
            if old:
                old["cap"].release()
            cap = cv2.VideoCapture(str(clip_path(s["src"])))
            self.video[self.slot] = {"cap": cap, "at": -1, "frame": None, "n": int(cap.get(cv2.CAP_PROP_FRAME_COUNT))}
            self.video["key" + str(self.slot)] = s["src"]
        v = self.video[self.slot]
        want = int(round((s.get("from", 0) + max(0, age) * s.get("speed", 1.0)) * 30))
        want = min(want, v["n"] - 2)
        if want < v["at"] or want > v["at"] + 40:
            v["cap"].set(cv2.CAP_PROP_POS_FRAMES, want)
            v["at"] = want - 1
        while v["at"] < want:
            ok, f = v["cap"].read()
            if not ok:
                break
            v["frame"], v["at"] = f[..., ::-1], v["at"] + 1
        return v["frame"]

    def paper(self, s, u, t):
        """A sheet with writing on it. The sheet is 2880 wide; elements are placed on it in pixels."""
        x, y, zoom = (mix(p, q, glide(u)) for p, q in zip(s["a"], s["b"]))
        kind = s.get("sheet", "plain")
        tex = self.texture(("paper", kind), lambda: letters.sheet(kind))
        k = self.w / 1920 * zoom
        half = (self.w / 2 / k / tex.width, self.h / 2 / k / tex.height)
        tex.use(0)
        light = s.get("light", 1.0)
        spot = s.get("spot", (0.46, 0.44))
        self.set("paper", image=0, view=(x / tex.width, y / tex.height, *half), time=t, light=light, cold=s.get("cold", 0.0), spot=spot)
        self.fill("paper")
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        for n, e in enumerate(s["ink"]):
            self.write(e, t - s["t0"], lambda px, py: ((px - x) * k + self.w / 2, (py - y) * k + self.h / 2), k, True, light, spot)

    def write(self, e, age, place, k, onpaper, light=1.0, spot=(0.5, 0.5), fade=1.0):
        if age < e["at"]:
            return
        a = self.texture(("ink", e["text"], e["font"], e["size"]), lambda: letters.glyphs(e["text"], e["font"], e["size"], e.get("gap", 0)))
        w, h = a.width / 2, a.height / 2
        left = {"c": e["x"] - w / 2, "l": e["x"], "r": e["x"] - w}[e.get("anchor", "c")]
        x0, y0 = place(left, e["y"] - h / 2)
        box = (x0, y0, x0 + w * k, y0 + h * k)
        if box[2] < 0 or box[0] > self.w or box[3] < 0 or box[1] > self.h:
            return
        a.use(0)
        scrape = min(1.0, max(0.0, (age - e["scrape"]) / e.get("scrape_dur", 1.6))) * e.get("scrape_to", 1.0) if "scrape" in e else 0.0
        hole = ease((age - e["hole"]) / 0.9) * e.get("gape", 1.0) if "hole" in e else 0.0
        self.set("ink", image=0, ink=e.get("ink", letters.SEPIA), alpha=e.get("alpha", 1.0) * fade * (ease(age - e["at"]) if e.get("soft") else 1.0),
                 write=1.0 if e.get("soft") else min(1.0, (age - e["at"]) / max(0.01, e.get("dur", 1.5))), scrape=scrape, hole=hole, onpaper=float(onpaper),
                 seed=float(e.get("seed", 3.0)), light=light, spot=spot)
        self.fill("ink", box)

    def wall(self, s, u, t):
        """Paintings hanging on green silk."""
        x, y, zoom = (mix(p, q, glide(u)) for p, q in zip(s["a"], s["b"]))
        k = self.w / 1920 * zoom
        spot = s.get("spot", (0.5, 0.45))
        self.set("wall", view=(-x * k, -y * k, k), time=t, light=s.get("light", 1.0), spot=spot, silk=s.get("silk", (0.050, 0.115, 0.072)))
        self.fill("wall")
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        for p in s["hang"]:
            seen = ease((t - s["t0"] - p.get("wait", 0)) / 0.8) if p.get("wait") else 1.0
            if seen <= 0:
                continue
            im = self.picture(p["src"])
            c = p.get("crop", (0, 0, 1, 1))
            shape = im.width * (c[2] - c[0]) / (im.height * (c[3] - c[1]))
            rim, pad = p.get("rim", 34), 60
            h = p["h"]
            w = h * shape
            cx, cy = (p["x"] - x) * k + self.w / 2, (p["y"] - y) * k + self.h / 2
            hw, hh = (w / 2 + rim + pad) * k, (h / 2 + rim + pad) * k
            im.use(0)
            self.set("frame", image=0, crop=c, spot=spot, rim=rim * k, pad=pad * k, time=t, light=s.get("light", 1.0), alpha=seen)
            self.fill("frame", (cx - hw, cy - hh, cx + hw, cy + hh))

    def black(self, s, u, t):
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        self.plates[self.slot][1].clear(0.012, 0.009, 0.007, 1)

    # ---------------------------------------------------------------- frame

    def scene(self, slot, s, t):
        tex, fbo = self.plates[slot]
        self.slot = slot
        fbo.use()
        fbo.clear(0.012, 0.009, 0.007, 1)
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        getattr(self, s["kind"])(s, (t - s["t0"]) / (s["t1"] - s["t0"]), t)
        return tex

    def frame(self, t):
        j = bisect_right(STARTS, t + 1e-6) - 1
        s, before = SHOTS[j], SHOTS[j - 1] if j else None
        age, length = t - s["t0"], s.get("dissolve", 0.5)
        blend = 1.0 if not before or length == 0 else ease(age / length)
        fade = ease(t / 2.0) * ease((TOTAL - t) / 2.6)
        for d in DIPS:  # the film goes dark for a breath
            fade *= 1 - ease((0.55 - abs(t - d)) / 0.5)
        other = self.scene(1, before, t) if blend < 1 else None
        mine = self.scene(0, s, t)
        wet, rain = np.zeros(4), 0.0
        for k, share in ((s, blend), (before, 1 - blend)):
            if k and share > 0:
                grow = ease((t - k["t0"] - k["air_from"]) / 4) if "air_from" in k else 1.0
                wet += np.array(k.get("air", (0, 0, 0.5, 0)), "f8") * share * grow
                rain += k.get("rain", 0.0) * share
        mine.use(0)
        (other or mine).use(1)
        talk = max([ease((t - a + 0.4) / 0.5) * ease((b + 0.5 - t) / 0.5) for a, b, _, _ in near(CAPTIONS, t)] or [0.0])
        flash = sum(f[1] * math.exp(-(t - f[0]) * 7) for f in FLASHES if 0 <= t - f[0] < 1)
        self.set("finish", now=0, last=1, blend=blend, weather=tuple(wet), rain=rain, fade=fade, time=t, low=0.55 * talk, flash=flash, join=int(s.get("join", 0)))
        self.final.use()
        self.gl.blend_func = self.gl.ONE, self.gl.ZERO
        self.fill("finish")
        self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
        for k, share in ((before, 1 - blend), (s, blend)):
            if k and k["kind"] == "table" and share > 0:
                self.tags(k["src"], t, share * fade)
        self.writing(t, fade)
        return self.final.read(components=3, alignment=1)

    def tags(self, name, t, alpha):
        """Names and numbers that belong to places on the table."""
        sc = table_scene(name)
        old = remap(sc, t)
        i = sc["index"].get(min(round(old * FPS), max(sc["index"])), None)
        for g in sc["tags"]:
            if i is None or not g["t0"] < old < g["t1"]:
                continue
            x, y, z = g["track"][i]
            if z <= 0 or not -0.1 < x < 1.1:
                continue
            seen = out((old - g["t0"]) / 0.5) * ease((g["t1"] - old) / 0.4) * alpha
            key = ("tag", g["style"], g["text"])
            a = self.texture(key, lambda: letters.tag(g["text"], g["style"], self.medal))
            w, h = a.width / 2, a.height / 2
            x, y = x * self.w, y * self.h
            x = float(np.clip(x, w / 2 + 24, self.w - w / 2 - 24))
            y = float(np.clip(y, h + (24 if g["style"] != "count" else 96), self.h - 190))
            rise = 14 * (1 - out((old - g["t0"]) / 0.6))
            self.sprite(key, None, (x - w / 2, y - h + rise, x + w / 2, y + rise), seen)

    def medal(self, name):
        return read_image(view_path(name), 1400), PICTURES[name].get("face", (0.5, 0.3, 0.3))

    def writing(self, t, fade):
        for n, m in near(list(enumerate(MARKS)), t, key=lambda r: (r[1]["t0"], r[1]["t1"])):
            age, left = t - m["t0"], m["t1"] - t
            if age < 0 or left < 0:
                continue
            soft = ease(left / 0.5) * fade
            if m["kind"] == "ink":
                self.gl.blend_func = self.gl.ONE, self.gl.ONE_MINUS_SRC_ALPHA
                self.write({"ink": letters.CREAM, **m, "at": 0}, age, lambda x, y: (x, y), 1.0, False, fade=soft)
                continue
            a = self.texture(("mark", n), lambda: letters.MAKE[m["kind"]](m))
            w, h = a.width / 2, a.height / 2
            x = {0: (self.w - w) / 2}.get(m["x"], m["x"] if m["x"] > 0 else self.w + m["x"] - w)
            y = m["y"] + 14 * (1 - out(age / 0.8))
            self.sprite(("mark", n), None, (x, y, x + w, y + h), ease(age / 0.6) * soft)
        for n, (a, b, text) in near(list(enumerate(NOTES)), t, key=lambda r: r[1]):
            if a < t < b:
                tex = self.texture(("note", text), lambda: letters.note(text))
                w, h = tex.width / 2, tex.height / 2
                self.sprite(("note", text), None, (self.w - 30 - w, 20, self.w - 30, 20 + h), 0.72 * ease((t - a) / 0.6) * ease((b - t) / 0.35) * fade)
        for a, b, fr, zh in near(CAPTIONS, t):
            if a - 0.08 < t < b + 0.04:
                tex = self.texture(("cap", fr, zh), lambda: letters.caption(fr, zh))
                w, h = tex.width / 2, tex.height / 2
                alpha = ease((t - a + 0.08) / 0.15) * ease((b + 0.04 - t) / 0.13)
                self.sprite(("cap", fr, zh), None, ((self.w - w) / 2, 1058 - h, (self.w + w) / 2, 1058), alpha)


def near(rows, t, key=lambda r: (r[0], r[1])):
    return [r for r in rows if key(r)[0] - 0.6 < t < key(r)[1] + 0.6]


# -------------------------------------------------------------------- the table's frames

@lru_cache(None)
def table_scene(name):
    if os.environ.get("DRAFT") and not Path(f"build/table/{name}.json").exists():
        done = sorted(int(p.stem) for p in Path(f"build/table/{name}").glob("*.jpg")) or None
        name, d = (name, {"frames": done, "tags": []}) if done else ("italie", {"frames": [9600], "tags": []})
        d["index"], d["times"] = {f: i for i, f in enumerate(d["frames"])}, json.loads(Path("build/times.json").read_text(encoding="utf8"))["lines"]
        return d
    d = json.loads(Path(f"build/table/{name}.json").read_text(encoding="utf8"))
    d.setdefault("frames", list(range(d.get("first", 0), d.get("first", 0) + d.get("count", 0))))
    d["index"] = {f: i for i, f in enumerate(d["frames"])}
    d["times"] = json.loads(Path(f"build/table/{name}_times.json").read_text(encoding="utf8"))["lines"]
    return d


def remap(scene, t):
    """Film time as it was when the table was filmed, if the narration has moved since."""
    key = max((k for k in scene["times"] if k in NOW and NOW[k] <= t + 1.2), key=lambda k: NOW[k])
    return scene["times"][key][0] + t - NOW[key]


def table_frame(name, t):
    sc = table_scene(name)
    f = round(remap(sc, t) * FPS)
    keys = sc["frames"]
    if f not in sc["index"]:
        f = min(keys, key=lambda k: abs(k - f))
    path = f"build/table/{name}/{f:06}.jpg"
    if os.environ.get("DRAFT") and not Path(path).exists():
        return np.full((H, W, 3), 60, "u1")
    im = cv2.imdecode(np.fromfile(path, "u1"), cv2.IMREAD_COLOR)
    return im[..., ::-1]


# -------------------------------------------------------------------- output

def encode(path):
    cmd = (f"ffmpeg -v error -y -f rawvideo -s {W}x{H} -pix_fmt rgb24 -r {FPS} -i - -vf "
           "vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -colorspace bt709 -color_primaries bt709 "
           f"-color_trc bt709 -c:v libx264 -preset medium -crf 17 -x264-params keyint=60:open-gop=0 {path}")
    return sp.Popen(cmd.split(), stdin=sp.PIPE)


def picture(screen, t):
    return Image.fromarray(np.frombuffer(screen.frame(t), "u1").reshape(H, W, 3)[::-1])


def main():
    from timeline import when

    args = sys.argv[1:]
    Path("build/look").mkdir(parents=True, exist_ok=True)
    screen = Screen()
    if args[:1] == ["still"]:
        for a in args[1:]:
            key, _, more = a.partition("+")
            t = float(a) if a.replace(".", "").isdigit() else when(key, float(more or 0))
            picture(screen, t).save(f"build/look/f{t:07.2f}.jpg", quality=92)
            print(a, round(t, 2))
        return
    if args[:1] == ["sheet"]:
        a, b = (float(v) for v in args[1:3]) if len(args) > 2 else (0, TOTAL)
        want = [s for s in SHOTS if a <= s["t0"] < b]
        for page in range(0, len(want), 24):
            sheet = Image.new("RGB", (480 * 4, 270 * 6))
            for k, s in enumerate(want[page : page + 24]):
                im = picture(screen, mix(s["t0"], s["t1"], 0.60)).resize((480, 270), Image.LANCZOS)
                sheet.paste(im, (k % 4 * 480, k // 4 * 270))
            sheet.save(f"build/look/sheet{page // 24:02}.jpg", quality=88)
            print(page // 24, [f"{s['t0']:.1f} {s.get('src') or s['kind']}" for s in want[page : page + 24]], flush=True)
        return
    folder = Path("build/parts")
    folder.mkdir(exist_ok=True)
    count = math.ceil(round(TOTAL * FPS) / PART)
    todo = [int(a) for a in args[1:]] if args[:1] == ["part"] else [n for n in range(count) if not (folder / f"{n:03}.mp4").exists()]
    for n in todo:
        half = folder / f"{n:03}.half.mp4"
        with encode(half) as p:
            for f in range(n * PART, min((n + 1) * PART, round(TOTAL * FPS))):
                p.stdin.write(screen.frame(f / FPS))
            p.stdin.close()
            assert p.wait() == 0
        os.replace(half, folder / f"{n:03}.mp4")
        print(f"PART {n} of {count}", flush=True)
    rows = "".join(f"file 'parts/{n:03}.mp4'\n" for n in range(count))
    Path("build/parts.txt").write_text(rows)
    sp.run("ffmpeg -v error -y -f concat -safe 0 -i build/parts.txt -c copy build/picture.mp4".split(), check=True)
    print("PICTURE DONE", flush=True)


if "covers" not in sys.argv:
    from shots import DIP_LIST, FLASH_LIST, MARK_LIST, SHOT_LIST
    from timeline import CAPTIONS, CUES, FPS, KEYS, TOTAL

    SHOTS, MARKS, DIPS, FLASHES = SHOT_LIST, MARK_LIST, DIP_LIST, FLASH_LIST
    STARTS = [s["t0"] for s in SHOTS]
    NOW = {k: CUES[i] for k, i in KEYS.items()}
    NOTES = []
    for _s in SHOTS:
        _n = " · ".join(dict.fromkeys(PICTURES[k].get("note", "") for k in ([_s["src"]] if _s["kind"] == "plate" and _s["src"] in PICTURES else [h["src"] for h in _s.get("hang", ())])))
        if _n.strip(" ·") and NOTES and NOTES[-1][2] == _n and abs(NOTES[-1][1] - _s["t0"]) < 0.02:
            NOTES[-1] = (NOTES[-1][0], _s["t1"], _n)
        elif _n.strip(" ·"):
            NOTES.append((_s["t0"] + 0.1, _s["t1"], _n))


if __name__ == "__main__":
    main()
