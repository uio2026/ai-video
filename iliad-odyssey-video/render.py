"""Render the film on an OpenGL 3.3 context and encode it with FFmpeg.

  python render.py                 the whole film to out/Iliad-Odyssey.mp4 (needs build/mix.wav)
  python render.py --at 12.5 80    single frames to build/frames/
  python render.py --proof         one frame from the middle of every shot, as a contact sheet
"""

import argparse
import json
import math
import os
import subprocess
import sys
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path

import cv2
import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
TL = json.loads(Path("build/timeline.json").read_text(encoding="utf-8"))
PMETA = json.loads(Path("build/plates/meta.json").read_text())
MMETA = json.loads(Path("build/plates/maps.json").read_text(encoding="utf-8"))
SERIF = os.getenv("FILM_SERIF", "C:/Windows/Fonts/NotoSerifSC-VF.ttf")

IVORY = (244, 234, 214)
GOLD = (232, 192, 120)

# ----------------------------------------------------------------------------- GL setup
ctx = gl.create_standalone_context(require=330)
fbo = ctx.framebuffer(color_attachments=[ctx.texture((W, H), 4)])
fbo.use()

VS = """#version 330
in vec2 pos; in vec2 tc; out vec2 uv;
void main(){ uv = tc; gl_Position = vec4(pos, 0., 1.); }"""

PLATE_FS = """#version 330
in vec2 uv; out vec4 o;
uniform sampler2D tex; uniform sampler2D noise;
uniform vec2 c; uniform vec2 half_; uniform vec4 crop; uniform float asp;
uniform float alpha; uniform float reveal; uniform float prog; uniform int ismap; uniform float t;
void main(){
    // screen -> page fraction -> texture
    vec2 page = c + (uv - 0.5) * 2.0 * half_;
    vec2 st = (page - crop.xy) / (crop.zw - crop.xy);
    if (st.x < 0. || st.y < 0. || st.x > 1. || st.y > 1.) { o = vec4(0.); return; }
    vec4 p = texture(tex, st);
    float n = texture(noise, st * vec2(asp, 1.) * 2.3).r;
    float n2 = texture(noise, st * vec2(asp, 1.) * 9.0 + 0.37).r;
    // lines burn in, mostly left to right with a ragged front
    float thr = 0.62 * n + 0.30 * st.x + 0.08 * n2;
    float r = reveal * 1.12;
    float vis = smoothstep(thr - 0.05, thr, r);
    float front = smoothstep(thr - 0.05, thr, r) * (1.0 - smoothstep(thr, thr + 0.07, r));
    float line = p.r, glow = p.g, haze = p.b;
    float routeOn = 1.0, isRoute = 0.0;
    if (ismap == 1 && p.a < 0.999) {
        isRoute = 1.0;
        routeOn = smoothstep(p.a - 0.004, p.a, prog);
    }
    vec3 ink = mix(vec3(0.96, 0.90, 0.79), vec3(1.0, 0.74, 0.36), isRoute);
    vec3 terra = vec3(0.55, 0.21, 0.08);
    vec3 col = vec3(0.);
    float hz = (ismap == 1) ? haze * 0.38 : haze * haze * 0.42;
    col += terra * hz * smoothstep(0., 1., reveal * 1.4);
    float L = line * vis * routeOn;
    col += ink * L * 0.95;
    col += vec3(1.0, 0.62, 0.30) * glow * vis * routeOn * (0.22 + 0.25 * isRoute);
    col += vec3(1.0, 0.55, 0.2) * front * line * 2.2;
    o = vec4(col * alpha, 1.0);
}"""

BG_FS = """#version 330
in vec2 uv; out vec4 o;
uniform sampler2D noise; uniform float t; uniform float warm;
void main(){
    vec2 q = uv - 0.5;
    float v = 1.0 - dot(q * vec2(1.15, 1.35), q * vec2(1.15, 1.35)) * 1.6;
    float g = texture(noise, uv * vec2(4.2, 2.4) + vec2(t * 0.003, 0.)).r;
    vec3 base = vec3(0.034, 0.026, 0.022) + vec3(0.03, 0.012, 0.004) * warm;
    o = vec4(base * clamp(v, 0.25, 1.0) * (0.92 + 0.12 * g), 1.0);
}"""

POST_FS = """#version 330
in vec2 uv; out vec4 o;
uniform sampler2D src; uniform sampler2D noise; uniform float t;
void main(){
    vec3 c = texture(src, uv).rgb;
    vec2 q = uv - 0.5;
    float vig = 1.0 - smoothstep(0.35, 0.95, length(q * vec2(1.0, 1.25)));
    c *= mix(0.55, 1.0, vig);
    // soft highlight roll-off, then grain and dither
    c = c / (1.0 + max(c - 0.82, 0.0) * 1.6);
    float g = texture(noise, uv * vec2(9.0, 5.0) + fract(t * vec2(7.13, 3.71))).r - 0.5;
    c += g * 0.018;
    o = vec4(c, 1.0);
}"""

TEXT_FS = """#version 330
in vec2 uv; out vec4 o;
uniform sampler2D tex; uniform float alpha;
void main(){ vec4 p = texture(tex, uv); o = vec4(p.rgb, p.a * alpha); }"""

EMBER_VS = """#version 330
in vec3 p; out float a;
void main(){ gl_Position = vec4(p.xy, 0., 1.); gl_PointSize = 2.0 + 5.0 * p.z; a = p.z; }"""
EMBER_FS = """#version 330
in float a; out vec4 o; uniform float amount;
void main(){ vec2 d = gl_PointCoord - 0.5; float r = exp(-dot(d, d) * 18.0);
 o = vec4(vec3(1.0, 0.58, 0.25) * r * a * amount, 1.0); }"""

plate_prog = ctx.program(vertex_shader=VS, fragment_shader=PLATE_FS)
bg_prog = ctx.program(vertex_shader=VS, fragment_shader=BG_FS)
post_prog = ctx.program(vertex_shader=VS, fragment_shader=POST_FS)
text_prog = ctx.program(vertex_shader=VS, fragment_shader=TEXT_FS)
ember_prog = ctx.program(vertex_shader=EMBER_VS, fragment_shader=EMBER_FS)


def quad(prog, x0=-1, y0=-1, x1=1, y1=1):
    # Rows are written top-first so that fbo.read() gives the image the right way up:
    # pixel row 0 (top of the picture) is NDC y = -1.
    data = np.array([x0, y0, 0, 0, x1, y0, 1, 0, x0, y1, 0, 1, x1, y1, 1, 1], "f4")
    return ctx.vertex_array(prog, [(ctx.buffer(data.tobytes()), "2f 2f", "pos", "tc")])


full_plate = quad(plate_prog)
full_bg = quad(bg_prog)
full_post = quad(post_prog)

rng = np.random.default_rng(3)
noise = ctx.texture((1024, 1024), 1, cv2.GaussianBlur(rng.random((1024, 1024)).astype("f4"), (0, 0), 1.2)
                    .clip(0, 1).astype("f4").tobytes(), dtype="f4")
noise.repeat_x = noise.repeat_y = True
noise.filter = (gl.LINEAR, gl.LINEAR)
# smoother noise for the reveal front
big = cv2.resize(rng.random((96, 96)).astype("f4"), (1024, 1024), interpolation=cv2.INTER_CUBIC)
big = (big - big.min()) / (big.max() - big.min())
noise2 = ctx.texture((1024, 1024), 1, big.astype("f4").tobytes(), dtype="f4")
noise2.repeat_x = noise2.repeat_y = True

scene = ctx.texture((W, H), 4)
scene_fbo = ctx.framebuffer(color_attachments=[scene])

# ----------------------------------------------------------------------------- textures
_tex_cache = OrderedDict()


def plate_texture(name):
    if name in _tex_cache:
        _tex_cache.move_to_end(name)
        return _tex_cache[name]
    img = cv2.imread(f"build/plates/{name}.png", cv2.IMREAD_UNCHANGED)
    img = cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA)
    tex = ctx.texture((img.shape[1], img.shape[0]), 4, img.tobytes())
    tex.build_mipmaps()
    tex.filter = (gl.LINEAR_MIPMAP_LINEAR, gl.LINEAR)
    tex.anisotropy = 8.0
    tex.repeat_x = tex.repeat_y = False
    _tex_cache[name] = tex
    while len(_tex_cache) > 6:
        _, old = _tex_cache.popitem(last=False)
        old.release()
    return tex


def font(size, weight=b"Medium"):
    f = ImageFont.truetype(SERIF, size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def shadowed(im, radius=6, strength=0.85):
    """Put a soft dark halo behind text so it reads over lines."""
    a = im.getchannel("A")
    sh = a.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: int(min(255, v * 2.2 * strength)))
    out = Image.new("RGBA", im.size, (8, 5, 3, 0))
    out.putalpha(sh)
    return Image.alpha_composite(out, im)


_text_cache = {}


def text_texture(kind, *args):
    k = (kind,) + args
    if k in _text_cache:
        return _text_cache[k]
    im, anchor = TEXT_MAKERS[kind](*args)
    tex = ctx.texture(im.size, 4, im.tobytes())
    tex.filter = (gl.LINEAR, gl.LINEAR)
    vao = None
    _text_cache[k] = (tex, im.size, anchor)
    if len(_text_cache) > 400:
        for kk in list(_text_cache)[:100]:
            _text_cache.pop(kk)[0].release()
    return _text_cache[k]


def make_caption(text):
    f = font(46, b"Medium")
    w = int(f.getlength(text)) + 80
    im = Image.new("RGBA", (w, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((w / 2, 50), text, font=f, fill=IVORY + (255,), anchor="mm")
    return shadowed(im, 7), (0.5, 0.5)


def make_label(text, below=False):
    """A name with a short leader to the figure: above it, or hanging below when the figure is high in frame."""
    f = font(34, b"SemiBold")
    w = int(f.getlength(text)) + 60
    im = Image.new("RGBA", (w, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if below:
        d.polygon([(w / 2, 4), (w / 2 - 5, 11), (w / 2, 18), (w / 2 + 5, 11)], fill=GOLD + (230,))
        d.line([(w / 2, 18), (w / 2, 54)], fill=GOLD + (200,), width=2)
        d.text((w / 2, 80), text, font=f, fill=GOLD + (255,), anchor="mm")
        return shadowed(im, 5), (0.5, 4 / 110)
    d.text((w / 2, 30), text, font=f, fill=GOLD + (255,), anchor="mm")
    d.line([(w / 2, 56), (w / 2, 92)], fill=GOLD + (200,), width=2)
    d.polygon([(w / 2, 92), (w / 2 - 5, 99), (w / 2, 106), (w / 2 + 5, 99)], fill=GOLD + (230,))
    return shadowed(im, 5), (0.5, 106 / 110)  # anchored at the diamond's tip


def make_chapter(part, title):
    f1, f2 = font(26, b"SemiBold"), font(44, b"SemiBold")
    im = Image.new("RGBA", (760, 170), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 30
    if part:
        d.text((x, 40), "  ".join(part), font=f1, fill=GOLD + (255,), anchor="lm")
    d.text((x, 96), title, font=f2, fill=IVORY + (255,), anchor="lm")
    d.line([(x, 132), (x + 90, 132)], fill=GOLD + (230,), width=2)
    return shadowed(im, 6), (0.0, 0.0)


def meander(d, x0, y, length, size, fill):
    """A Greek key band."""
    s = size
    x = x0
    while x + 4 * s <= x0 + length:
        pts = [(x, y + s), (x, y - s), (x + 2 * s, y - s), (x + 2 * s, y + s * 0.0), (x + s, y), (x + s, y - s * 0.5)]
        d.line([(x, y + s), (x, y - s), (x + 3 * s, y - s), (x + 3 * s, y + 0.5 * s), (x + s, y + 0.5 * s),
                (x + s, y - 0.2 * s), (x + 2 * s, y - 0.2 * s)], fill=fill, width=3)
        d.line([(x, y + s), (x + 4 * s, y + s)], fill=fill, width=3)
        x += 4 * s


def make_title(title, sub):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    big = font(150 if len(title) <= 3 else 132, b"Bold")
    d.text((W / 2, H / 2 - 40), title, font=big, fill=IVORY + (255,), anchor="mm")
    if sub:
        d.text((W / 2, H / 2 + 92), sub, font=font(44, b"Medium"), fill=GOLD + (255,), anchor="mm")
    meander(d, W / 2 - 360, H / 2 - 210, 720, 13, GOLD + (210,))
    meander(d, W / 2 - 360, H / 2 + 175, 720, 13, GOLD + (210,))
    glow = im.filter(ImageFilter.GaussianBlur(14))
    g = Image.new("RGBA", im.size, (255, 150, 60, 0))
    g.putalpha(glow.getchannel("A").point(lambda v: int(v * 0.45)))
    return Image.alpha_composite(g, im), (0.0, 0.0)


def make_quote(text, by):
    f = font(58, b"Medium")
    lines = text.split("\n")
    lh = 92
    hgt = lh * len(lines) + 120
    wid = int(max(f.getlength(l) for l in lines)) + 140
    im = Image.new("RGBA", (wid, hgt), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        d.text((wid / 2, 60 + lh * i + lh / 2), l, font=f, fill=IVORY + (255,), anchor="mm")
    d.text((wid - 70, hgt - 40), "—— " + by, font=font(36, b"Medium"), fill=GOLD + (255,), anchor="rm")
    return shadowed(im, 10), (0.5, 0.5)


def make_credit(line1, line2):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((W / 2, H / 2 - 60), line1, font=font(60, b"SemiBold"), fill=IVORY + (255,), anchor="mm")
    d.text((W / 2, H / 2 + 30), "感谢观看", font=font(44, b"Medium"), fill=GOLD + (255,), anchor="mm")
    y = H / 2 + 170
    for l in line2.split("\n"):
        d.text((W / 2, y), l, font=font(26, b"Regular"), fill=(200, 186, 160, 255), anchor="mm")
        y += 44
    meander(d, W / 2 - 300, H / 2 - 170, 600, 11, GOLD + (190,))
    return im, (0.0, 0.0)


def make_dot():
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([2, 2, 14, 14], fill=(255, 40, 40, 255))
    return im, (0.5, 0.5)


DEBUG = bool(os.getenv("DEBUG_LABELS"))
TEXT_MAKERS = {"dot": make_dot, "caption": make_caption, "label": make_label, "chapter": make_chapter, "title": make_title,
               "quote": make_quote, "credit": make_credit}

text_quad_buf = ctx.buffer(reserve=16 * 4)
text_vao = ctx.vertex_array(text_prog, [(text_quad_buf, "2f 2f", "pos", "tc")])


def draw_text(entry, x, y, alpha):
    """Draw a text texture with its anchor at pixel (x, y)."""
    if alpha <= 0.003:
        return
    tex, (w, h), (ax, ay) = entry
    x0, y0 = x - ax * w, y - ay * h
    X0, X1 = x0 / W * 2 - 1, (x0 + w) / W * 2 - 1
    Y0, Y1 = y0 / H * 2 - 1, (y0 + h) / H * 2 - 1
    text_quad_buf.write(np.array([X0, Y0, 0, 0, X1, Y0, 1, 0, X0, Y1, 0, 1, X1, Y1, 1, 1], "f4").tobytes())
    tex.use(0)
    text_prog["tex"] = 0
    text_prog["alpha"] = float(alpha)
    text_vao.render(gl.TRIANGLE_STRIP)


# ----------------------------------------------------------------------------- timing helpers
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return 0.5 - 0.5 * math.cos(math.pi * x)


def smooth(a, b, x):
    return ease((x - a) / (b - a)) if b != a else float(x >= b)


SHOTS = TL["shots"]
PART = {}
part = ""
for s in SHOTS:
    if s["kind"] == "title" and s.get("title") in ("伊利亚特", "奥德赛"):
        part = s["title"]
    if s.get("chapter") == "序章 · 金苹果":
        part = ""
    if s.get("chapter") == "尾声":
        part = ""
    PART[s["index"]] = part

# runs of consecutive shots on the same plate fade in and out together
for i, s in enumerate(SHOTS):
    same_prev = i > 0 and s.get("plate") and SHOTS[i - 1].get("plate") == s.get("plate")
    s["run_start"] = SHOTS[i - 1]["run_start"] if same_prev else s["start"]
for i in range(len(SHOTS) - 1, -1, -1):
    s = SHOTS[i]
    same_next = i + 1 < len(SHOTS) and s.get("plate") and SHOTS[i + 1].get("plate") == s.get("plate")
    s["run_end"] = SHOTS[i + 1]["run_end"] if same_next else s["end"]
    s["same_prev"] = i > 0 and s.get("plate") and SHOTS[i - 1].get("plate") == s.get("plate")

XF = 0.9  # crossfade between shots


def shot_alpha(s, t):
    a = smooth(s["run_start"] - 0.05, s["run_start"] + XF, t) if s["run_start"] > 0.1 else smooth(0, 1.6, t)
    b = 1 - smooth(s["run_end"] - 0.1, s["run_end"] + XF, t)
    return a * b


def map_view(s, key):
    lon, lat, wd = key
    L0, L1, A0, A1 = MMETA["proj"]
    return ((lon - L0) / (L1 - L0), (A1 - lat) / (A1 - A0), wd / (L1 - L0))


def camera(s, t):
    keys = s["cam"]
    if s["kind"] == "map":
        keys = [map_view(s, k) for k in keys]
    a, b = keys[0], keys[-1]
    span = max(s["end"] - s["start"], 0.1)
    x = ease_io((t - s["start"]) / (span + 0.6))
    cam = [a[i] + (b[i] - a[i]) * x for i in range(3)]
    if s["same_prev"]:
        prev = SHOTS[s["index"] - 1]
        pe = camera(prev, prev["end"])
        k = ease_io((t - s["start"]) / 2.4)
        cam = [pe[i] + (cam[i] - pe[i]) * k for i in range(3)]
    return clamp(s, cam)


def clamp(s, cam):
    """Keep the view on the plate: never show beyond its edge unless the view is larger than the plate."""
    aspect, crop, _ = geometry(s)
    cx, cy, w = cam
    hw, hh = w / 2, w * aspect * 9 / 32
    x0, y0, x1, y1 = crop
    cx = (x0 + x1) / 2 if 2 * hw >= x1 - x0 else min(max(cx, x0 + hw), x1 - hw)
    cy = (y0 + y1) / 2 if 2 * hh >= y1 - y0 else min(max(cy, y0 + hh), y1 - hh)
    return [cx, cy, w]


def line_time(s, at):
    i = int(at)
    lines = s["lines"]
    if i >= len(lines):
        return s["end"]
    return lines[i]["t"] + (at - i) * lines[i]["dur"]


def route_progress(s, t):
    stops = MMETA[s["map"]]["stops"]
    val = lambda v: stops[v] if isinstance(v, str) else float(v)
    p = val(s["start"]) if s.get("start") is not None else 0.0
    steps = s.get("steps", [])
    for j, (at, target) in enumerate(steps):
        t0 = line_time(s, at)
        nxt = line_time(s, steps[j + 1][0]) if j + 1 < len(steps) else None
        li = int(at)
        t1 = s["lines"][li]["t"] + s["lines"][li]["dur"] if li < len(s["lines"]) else s["end"]
        if nxt is not None:
            t1 = min(t1, nxt)
        t1 = max(t1, t0 + 1.5)
        q = val(target)
        p = p + (q - p) * ease_io((t - t0) / (t1 - t0))
    return p


def geometry(s):
    if s["kind"] == "map":
        aspect = MMETA["size"][0] / MMETA["size"][1]
        return aspect, (0.0, 0.0, 1.0, 1.0), f"map_{s['map']}"
    m = PMETA[s["plate"]]
    return m["page_aspect"], tuple(m["crop"]), s["plate"]


def to_screen(cam, aspect, x, y):
    cx, cy, w = cam
    hw, hh = w / 2, w * aspect * 9 / 16 / 2
    return ((x - cx) / (2 * hw) + 0.5) * W, ((y - cy) / (2 * hh) + 0.5) * H


# ----------------------------------------------------------------------------- embers
EMB_N = 90
erng = np.random.default_rng(11)
E0 = erng.random((EMB_N, 2)).astype("f4")
EV = (erng.random((EMB_N, 2)).astype("f4") - 0.5) * np.array([0.010, 0.004], "f4") + np.array([0.0, -0.018], "f4")
ES = erng.random(EMB_N).astype("f4")
ember_buf = ctx.buffer(reserve=EMB_N * 12)
ember_vao = ctx.vertex_array(ember_prog, [(ember_buf, "3f", "p")])
MOOD_EMBERS = {"war": 1.0, "tense": 0.55, "end_iliad": 0.7, "title": 0.4, "part": 0.5}


def mood_at(t):
    m = "lyre"
    for s in SHOTS:
        if s.get("music"):
            if s["start"] <= t:
                m = s["music"]
    return m


def draw_embers(t, amount):
    if amount <= 0.01:
        return
    p = (E0 + EV * t) % 1.0
    flick = 0.55 + 0.45 * np.sin(t * (1.3 + 2.1 * ES) + ES * 40)
    data = np.column_stack([p[:, 0] * 2 - 1, p[:, 1] * 2 - 1, (0.25 + 0.75 * ES) * flick]).astype("f4")
    ember_buf.write(data.tobytes())
    ember_prog["amount"] = float(amount)
    ember_vao.render(gl.POINTS)


# ----------------------------------------------------------------------------- one frame
CREDIT2 = ("插图：约翰·弗拉克斯曼为荷马史诗所作线描（1793），托马索·皮罗利与阿希尔·勒韦伊刻版\n"
           "地图：Natural Earth　　旁白：微软 Azure 语音（晓晓）　　音乐：原创合成")


def render_frame(t):
    scene_fbo.use()
    ctx.disable(gl.BLEND)
    noise.use(1)
    bg_prog["noise"] = 1
    bg_prog["t"] = t
    mood = mood_at(t)
    bg_prog["warm"] = 1.0 if mood in ("war", "end_iliad") else 0.4
    full_bg.render(gl.TRIANGLE_STRIP)

    ctx.enable(gl.BLEND)
    ctx.blend_func = gl.ONE, gl.ONE
    active = [s for s in SHOTS if s["run_start"] - 0.2 <= t <= s["run_end"] + XF + 0.1]
    texts = []
    for s in active:
        # inside a run only the shot whose own window holds t draws the picture
        if s.get("plate") and not (s["start"] <= t < s["end"] or
                                   (t >= s["end"] and s["end"] == s["run_end"]) or
                                   (t < s["start"] and s["start"] == s["run_start"])):
            continue
        a = shot_alpha(s, t)
        if a <= 0.002:
            continue
        # dim the picture while a quotation is on screen
        dim = 1.0
        for ln in s["lines"]:
            if ln["quote"]:
                q = smooth(ln["t"] - 0.9, ln["t"] - 0.1, t) * (1 - smooth(ln["t"] + ln["dur"] + 0.3, ln["t"] + ln["dur"] + 1.2, t))
                dim = min(dim, 1 - 0.78 * q)
                texts.append(("quote", (ln["quote_text"], ln["by"]), W / 2, H / 2 - 10, a * q))
        if s["kind"] in ("plate", "map"):
            aspect, crop, name = geometry(s)
            cam = camera(s, t)
            tex = plate_texture(name)
            tex.use(0)
            noise2.use(1)
            plate_prog["tex"] = 0
            plate_prog["noise"] = 1
            plate_prog["c"] = (cam[0], cam[1])
            plate_prog["half_"] = (cam[2] / 2, cam[2] * aspect * 9 / 16 / 2)
            plate_prog["crop"] = crop
            plate_prog["asp"] = (crop[2] - crop[0]) * aspect / (crop[3] - crop[1])
            plate_prog["alpha"] = a * dim
            plate_prog["reveal"] = ease((t - s["run_start"] + 0.2) / 2.6)
            plate_prog["ismap"] = 1 if s["kind"] == "map" else 0
            plate_prog["prog"] = route_progress(s, t) if s["kind"] == "map" else 1.0
            full_plate.render(gl.TRIANGLE_STRIP)
            for (txt, lx, ly, li) in s.get("labels", []):
                if li >= len(s["lines"]):
                    continue
                t0 = s["lines"][li]["t"] - 0.2
                la = smooth(t0, t0 + 0.7, t) * (1 - smooth(s["end"] - 0.6, s["end"] + 0.1, t)) * a * dim
                sx, sy = to_screen(cam, aspect, lx, ly)
                # only when the whole label is in frame and clear of the captions
                below = sy < 140
                top, bottom = (sy - 20, sy + 110) if below else (sy - 110, sy + 10)
                over = max(30 - top, bottom - (H - 150), 110 - sx, sx - (W - 110))
                inside = 1 - smooth(-40, 0, over)
                if DEBUG:
                    inside = 1.0
                    texts.append(("dot", (), sx, sy, 1.0))
                texts.append(("label", (txt, below), sx, sy, la * inside))
        if s["kind"] == "title":
            ta = smooth(s["start"] + 0.1, s["start"] + 1.4, t) * (1 - smooth(s["end"] - 1.0, s["end"] + 0.2, t))
            if s.get("credit"):
                texts.append(("credit", ("本视频由 Uio 与 Claude 制作", CREDIT2), 0, 0, ta))
            else:
                texts.append(("title", (s["title"], s["sub"]), 0, 0, ta))
        if s.get("chapter"):
            ca = smooth(s["start"] + 0.5, s["start"] + 1.5, t) * (1 - smooth(s["start"] + 7.0, s["start"] + 8.2, t))
            texts.append(("chapter", (PART[s["index"]], s["chapter"]), 92, 70, ca))
    ctx.blend_func = gl.ONE, gl.ONE
    draw_embers(t, MOOD_EMBERS.get(mood, 0.18) * 0.6)

    # post: vignette, roll-off, grain
    fbo.use()
    ctx.disable(gl.BLEND)
    scene.use(0)
    noise.use(1)
    post_prog["src"] = 0
    post_prog["noise"] = 1
    post_prog["t"] = t
    full_post.render(gl.TRIANGLE_STRIP)

    # text on top
    ctx.enable(gl.BLEND)
    ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
    for kind, args, x, y, a in texts:
        draw_text(text_texture(kind, *args), x, y, a)
    credit_start = SHOTS[-1]["start"] if SHOTS[-1].get("credit") else 1e9
    for c0, c1, txt in TL["captions"]:
        if c0 - 0.15 <= t <= c1 + 0.15:
            if c0 >= credit_start - 0.5:  # the end card already shows these words
                continue
            ca = smooth(c0 - 0.15, c0 + 0.08, t) * (1 - smooth(c1 - 0.02, c1 + 0.15, t))
            draw_text(text_texture("caption", txt), W / 2, H - 82, ca)
    return fbo.read(components=3)


def frame_image(t):
    return Image.frombytes("RGB", (W, H), render_frame(t))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--at", nargs="*", type=float)
    ap.add_argument("--proof", action="store_true")
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float)
    ap.add_argument("--out", default="out/Iliad-Odyssey.mp4")
    args = ap.parse_args()
    Path("build/frames").mkdir(parents=True, exist_ok=True)
    if args.at:
        for t in args.at:
            frame_image(t).save(f"build/frames/f_{t:08.2f}.png")
            print("frame", t)
        return
    if args.proof:
        tiles = []
        for s in SHOTS:
            t = (s["start"] + s["end"]) / 2
            if s["lines"] and not s["lines"][0]["quote"]:
                t = max(t, s["lines"][0]["t"] + 1.0)
            tiles.append(frame_image(t).resize((480, 270), Image.LANCZOS))
        cols = 6
        sheet = Image.new("RGB", (cols * 480, math.ceil(len(tiles) / cols) * 270))
        for i, im in enumerate(tiles):
            sheet.paste(im, ((i % cols) * 480, (i // cols) * 270))
        sheet.save("build/frames/proof.jpg", quality=88)
        print("build/frames/proof.jpg")
        return
    end = args.end if args.end is not None else TL["duration"]
    n0, n1 = int(args.start * FPS), int(end * FPS)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-"]
    audio = Path("build/mix.wav")
    if audio.exists() and args.start == 0 and args.end is None:
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "256k"]
    cmd += ["-c:v", "libx264", "-preset", "slow", "-crf", "16", "-tune", "film", "-pix_fmt", "yuv420p",
            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
            "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", "-movflags", "+faststart",
            "-shortest" if audio.exists() else "-y", args.out]
    enc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(n0, n1):
        enc.stdin.write(render_frame(n / FPS))
        if n % (FPS * 30) == 0:
            print(f"{n / FPS / 60:5.1f} min", flush=True)
    enc.stdin.close()
    enc.wait()
    print("wrote", args.out)


if __name__ == "__main__":
    main()
