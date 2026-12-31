"""Assemble the illustrated film on an OpenGL 3.3 context."""

import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import moderngl as gl
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

W, H, FPS = 1920, 1080, 24
cues = json.loads(Path("build/timing.json").read_text(encoding="utf8"))
with wave.open("build/mix.wav", "rb") as f:
    duration = round(f.getnframes() / f.getframerate())
ctx = gl.create_standalone_context()
fbo = ctx.simple_framebuffer((W, H), components=3)
fbo.use()
prog = ctx.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}""",
    fragment_shader=Path("film.frag").read_text(encoding="utf-8-sig"),
)
screen = ctx.vertex_array(prog, [])
for i, slot in enumerate(["plate", "cap", "lettering", "relief"]):
    prog[slot] = i


def texture(im):
    tex = ctx.texture(im.size, len(im.getbands()), im.tobytes(), alignment=1)
    tex.repeat_x = tex.repeat_y = False
    return tex


def font(env, name, size):
    return ImageFont.truetype(os.getenv(env, name), size)


english = font("FILM_EN", "seguisb.ttf", 38)
chinese = font("FILM_ZH", "msyh.ttc", 33)
for lang, face in [("en", english), ("zh", chinese)]:
    cmap = TTFont(face.path, fontNumber=0).getBestCmap()
    for c in cues:
        assert all(ord(ch) in cmap for ch in c[lang]) and face.getlength(c[lang]) < 1640, c


def caption(c):
    im = Image.new("RGBA", (W, 180))
    d = ImageDraw.Draw(im)
    for lang, face, color, y in [("en", english, "#fffaf0", 55), ("zh", chinese, "#ffdc99", 108)]:
        d.text((960, y), c[lang], font=face, fill=color, anchor="mm")
    shadow = Image.new("RGBA", im.size)
    shadow.putalpha(
        im.getchannel("A").filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4))
    )
    shadow.alpha_composite(im)
    return texture(shadow)


caps = [caption(c) for c in cues]


def tracked(im, phrase, y, size, spacing, small=False):
    face = font("FILM_EN", "seguisb.ttf", size) if small else font("FILM_TITLE", "georgia.ttf", size)
    d = ImageDraw.Draw(im)
    length = sum(face.getlength(c) for c in phrase) + spacing * (len(phrase) - 1)
    assert length < im.width * 0.95
    x = (im.width - length) / 2
    for c in phrase:
        d.text((x, y), c, font=face, anchor="lm", fill="#ffda98" if small else "#fff6df")
        x += face.getlength(c) + spacing


title = Image.new("RGBA", (W, H))
tracked(title, "THE DAY WE LEAVE", 294, 85, 14)
tracked(title, "A FILM BY UIO AND CODEX", 408, 25, 7, True)
texture(title).use(2)


def make_relief():
    # Heights in red. Narrow streets split the riverside blocks.
    y, x = np.mgrid[:1536, :1536].astype("f") / 1536
    rng = np.random.default_rng(21)
    dist = np.abs(x - 0.5 - 0.075 * np.sin(y * 21) - 0.042 * np.cos(y * 37))
    height = np.clip((dist - 0.018) * 3.2, 0.0, 0.38)
    b = rng.random((64, 64))[(x * 63).astype(int), (y * 63).astype(int)]
    blocks = ((x * 63 % 1) > 0.19) & ((y * 63 % 1) > 0.24) & (dist > 0.07)
    height += blocks * (b**3 * 0.46 + 0.055)
    return Image.fromarray((np.stack([height, blocks, blocks * b], 2) * 255).astype("uint8"))


terrain = texture(make_relief())
terrain.use(3)
plates = {}
for name, keys in [
    ("kitchen", ["boots", "tea"]),
    ("town", ["city", "care"]),
    ("port", ["port", "worker"]),
    ("council", ["meeting", "marsh"]),
    ("river", ["eye", "fish"]),
    ("space", ["space"]),
    ("pier", ["pier"]),
    ("ending", ["ending"]),
    ("sleeve", ["sleeve"]),
]:
    orig = Image.open(f"assets/{name}.png").convert("RGB")
    h = orig.height // len(keys)
    for i, key in enumerate(keys):
        im = orig.crop((0, i * h + 3, orig.width, (i + 1) * h - 3))
        ratio = im.width / im.height / (16 / 9)
        plates[key] = (texture(im), (min(1, 1 / ratio), min(1, ratio)))

# Start relative to the chosen line, plate, shader, and initial and final framing.
cuts = [
    (0, 2, "space", 0, (0.55, 0.49, 1.16), (0.5, 0.5, 1.01)),
    (1, 0.32, "boots", 1, (0.48, 0.5, 1.025), (0.42, 0.51, 1.16)),
    (2, 0.55, "tea", 2, (0.625, 0.49, 1.26), (0.538, 0.50, 1.025)),
    (4, 0.68, "pier", 3, (0.5, 0.58, 1.23), (0.5, 0.5, 1.005)),
    (5, 0.56, "city", 4, (0.48, 0.52, 1.08), (0.555, 0.52, 1.16)),
    (6, 0.29, "care", 5, (0.5, 0.5, 1.01), (0.5, 0.45, 1.17)),
    (8, 0.51, "port", 6, (0.44, 0.54, 1.16), (0.50, 0.49, 1.04)),
    (10, 0.39, "worker", 16, (0.49, 0.49, 1.027), (0.52, 0.425, 1.22)),
    (12, 0.64, "meeting", 17, (0.455, 0.5, 1.025), (0.535, 0.55, 1.135)),
    (13, 0.16, "city", 7, (0.5, 0.5, 1), (0.5, 0.5, 1)),
    (14, 0.22, "meeting", 17, (0.385, 0.381, 1.39), (0.358, 0.369, 1.45)),
    (15, 0.45, "marsh", 8, (0.601, 0.46, 1.16), (0.42, 0.5, 1.02)),
    (17, 0.82, "eye", 9, (0.50, 0.50, 1.01), (0.472, 0.427, 1.19)),
    (18, 0.42, "pier", 10, (0.5, 0.50, 1.005), (0.536, 0.46, 1.10)),
    (20, 2.23, "sleeve", 12, (0.50, 0.50, 1.02), (0.46, 0.47, 1.18)),
    (21, 1.25, "fish", 11, (0.5, 0.5, 1.01), (0.394, 0.445, 1.29)),
    (23, 0.64, "ending", 15, (0.5, 0.475, 1.11), (0.5, 0.5, 1.01)),
    (24, 0.48, "pier", 13, (0.50, 0.54, 1.12), (0.5, 0.50, 1.005)),
]
times = [cues[j]["start"] - offset for j, offset, *_ in cuts] + [duration]
for _, _, name, _, a, b in cuts:
    for x, y, z in [a, b]:
        assert all(0.5 * s / z <= v <= 1 - 0.5 * s / z for v, s in zip((x, y), plates[name][1])), (
            name,
            x,
            y,
            z,
        )


def smooth(a, b, t):
    x = min(1, max(0, (t - a) / (b - a)))
    return x * x * (3 - 2 * x)


def frame(t):
    i = np.searchsorted(times, t, side="right") - 1
    _, _, key, mode, a, b = cuts[i]
    pct = (t - times[i]) / (times[i + 1] - times[i])
    progress = 0.5 * pct + 0.5 * smooth(0, 1, pct)
    plate, crop = plates[key]
    plate.use(0)
    j = min(range(len(cues)), key=lambda k: max(cues[k]["start"] - t, t - cues[k]["end"]))
    caps[j].use(1)
    c = cues[j]
    params = {
        "t": t,
        "pct": pct,
        "shot": mode,
        "crop": crop,
        "flight": t - cues[18]["start"] - 1.22,
        "sub": smooth(c["start"] - 0.15, c["start"], t) * smooth(c["end"] + 0.22, c["end"] + 0.065, t),
        "title": smooth(cues[-1]["end"] + 0.15, cues[-1]["end"] + 1.4, t),
        "fade": smooth(0, 1.45, t) * smooth(duration - 0.05, duration - 1.45, t),
        "camera": tuple(np.array(a) * (1 - progress) + np.array(b) * progress),
    }
    for k, v in params.items():
        prog[k].value = v
    screen.render(vertices=3)
    return fbo.read(components=3, alignment=1)


def still(t):
    return Image.frombytes("RGB", (W, H), frame(t))


def covers():
    master = still(72.55)
    # Draw on a separate type layer for each format.
    for vertical in (False, True):
        im = master.copy()
        if vertical:
            im = ImageOps.fit(im, (1080, 1920), centering=(0.498, 0.50), method=Image.Resampling.LANCZOS)
            tracked(im, "THE DAY", 295, 124, 19)
            tracked(im, "WE LEAVE", 462, 124, 13)
            tracked(im, "A FILM BY UIO AND CODEX", 625, 29, 5, True)
        else:
            tracked(im, "THE DAY WE LEAVE", 242, 100, 12)
            tracked(im, "A FILM BY UIO AND CODEX", 365, 25, 7, True)
        im.save("out/cover-vertical.jpg" if vertical else "out/cover.jpg", quality=96, subsampling=0)


def preview():
    shots = [
        3,
        7,
        11,
        17,
        20,
        24,
        28,
        37,
        44,
        50,
        54,
        56.4,
        60,
        65.5,
        69,
        72.5,
        75.4,
        79,
        82,
        86,
        89,
        92,
        94,
        98,
    ]
    im = Image.new("RGB", (4 * 480, 6 * 270))
    for i, t in enumerate(shots):
        im.paste(still(t).resize((480, 270)), (480 * (i % 4), 270 * (i // 4)))
    im.save("build/proof.jpg", quality=94)


def export():
    ff = subprocess.Popen(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1920x1080",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            "build/mix.wav",
            "-vf",
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-movflags",
            "+faststart",
            "out/The-Day-We-Leave.mp4",
        ],
        stdin=subprocess.PIPE,
    )
    for n in range(duration * FPS):
        if n % 240 == 0:
            print(f"Rendering second {n // FPS}", flush=True)
        ff.stdin.write(frame(n / FPS))
    ff.stdin.close()
    if ff.wait():
        raise RuntimeError("Encoder failed")


if __name__ == "__main__":
    covers()
    if "--proof" in sys.argv:
        preview()
    else:
        export()
