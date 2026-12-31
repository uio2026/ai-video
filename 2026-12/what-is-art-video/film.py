import os
import subprocess as sp
import sys
import time
from functools import lru_cache
from pathlib import Path

import moderngl as gl
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.io import wavfile

from timing import DURATION, FPS, cues
from voice import lines

ctx = gl.create_standalone_context()
pr = ctx.program(
    vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,1.,1.);}""",
    fragment_shader=Path("rain.frag").read_text(),
)
quad = ctx.vertex_array(pr, [])
textures = []
for j, name in enumerate("town0 town1 town2 tower house still bridge train wires".split()):
    im = Image.open("build/" + name + ".png")
    tex = ctx.texture(im.size, 4, im.tobytes())
    tex.repeat_x = tex.repeat_y = False
    tex.build_mipmaps()
    tex.use(j)
    pr[name].value = j
    textures.append(tex)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


def camera(t):
    # The wide shot returns with the same framing after the train.
    shots = [
        (0, (810, 509, 1.11), (964, 512, 1.05)),
        (12, (964, 512, 1.05), (1040, 498, 1.24)),
        (21.25, (1132, 483, 1.74), (1160, 476, 2.46)),
        (30.22, (1080, 489, 1.39), (1168, 457, 4.31)),
        (39.7, (1030, 509, 1.17), (948, 534, 1.04)),
        (53, (948, 534, 1.04), (1000, 520, 1.09)),
        (62.8, (1114, 476, 2.48), (1168, 457, 5.3)),
        (71.75, (1173, 449, 7.38), (1163, 459, 6.74)),
        (79.25, (1062, 998, 2.43), (1092, 945, 2.26)),
        (88.25, (1022, 503, 1.13), (1103, 487, 1.64)),
        (94.75, (1145, 472, 2.66), (1168, 456, 4.55)),
        (104.7, (996, 520, 1.11), (940, 510, 1.04)),
        (111, None, None),
    ]
    j = max(i for i, (s, *_) in enumerate(shots) if t >= s)
    s, a, b = shots[j]
    u = (t - s) / (shots[j + 1][0] - s)
    return np.array(a) + (np.array(b) - a) * (0.45 * u + 0.55 * ease(u))


def font(name, size):
    file = os.environ.get(
        name, {"SERIF": "georgia.ttf", "ENGLISH": "segoeuib.ttf", "CHINESE": "msyh.ttc"}[name]
    )
    return ImageFont.truetype(file, size)


def check():
    for k, name in enumerate(["ENGLISH", "CHINESE"]):
        face = TTFont(font(name, 32).path, fontNumber=0)
        assert not set("".join(row[k] for row in lines)) - set(map(chr, face.getBestCmap()))


lengths = [len(wavfile.read(f"build/{i}.wav")[1]) / 48000 for i in range(len(lines))]
ends = [min((cues + [110])[i + 1] - 0.04, a + lengths[i] + 0.25) for i, a in enumerate(cues)]
ends[5] = cues[6]
ends[18] = cues[19]


def stamp(t):
    ms = round(t * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    for k, lang in enumerate(["en", "zh"]):
        Path("out/subtitles").mkdir(parents=True, exist_ok=True)
        Path("out/subtitles/" + lang + ".srt").write_text(
            "".join(
                f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{lines[i][k]}\n\n"
                for i, (a, b) in enumerate(zip(cues, ends))
            ),
            encoding="utf-8",
        )


@lru_cache(None)
def label(i):
    layer = Image.new("RGBA", (1920, 148))
    d = ImageDraw.Draw(layer)
    for j, (name, y, sz, c) in enumerate(
        [("ENGLISH", 53, 37, "#fffaf2"), ("CHINESE", 103, 34, "#ffdf9d")]
    ):
        f = font(name, sz)
        assert f.getlength(lines[i][j]) < 1650
        d.text(
            (960, y),
            lines[i][j],
            anchor="ms",
            font=f,
            fill=c,
            stroke_width=2,
            stroke_fill=(4, 10, 27, 194),
        )
    bg = Image.new("RGBA", layer.size, (0, 0, 5, 0))
    bg.putalpha(
        layer.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda x: min(235, x * 3))
    )
    return Image.alpha_composite(bg, layer)


def title(im, y, size, amount, credit=False):
    layer = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(layer)
    text = "Uio  ×  Codex" if credit else "What Is Art?"
    f = font("SERIF", size)
    d.text(
        (im.width // 2, y),
        text,
        font=f,
        fill="#fff3d4",
        anchor="mm",
        stroke_width=1,
        stroke_fill="#374054",
    )
    shadow = Image.new("RGBA", im.size)
    shadow.putalpha(
        layer.getchannel("A").filter(ImageFilter.GaussianBlur(9)).point(lambda x: min(x * 4, 242))
    )
    layer = Image.alpha_composite(shadow, layer)
    im.paste(layer, (0, 0), layer.getchannel("A").point(lambda x: x * amount))


def draw(fbo, t, poster=False):
    w, h = fbo.size
    x, y, z = camera(t)
    if poster:
        x, y, z = (1133, 497, 1.94) if h > w else (1025, 494, 1.25)
    for k, val in dict(
        size=(w, h),
        center=(x, y),
        zoom=z,
        t=t,
        on=ease((t - 15.03) * 15) * (1 - ease((t - 103.63) * 14)),
        fade=ease(t / 1.48) * ease((110 - t) / 2.24),
    ).items():
        pr[k].value = val
    fbo.use()
    quad.render(vertices=3)
    im = Image.frombytes("RGB", (w, h), fbo.read(components=3)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    if poster:
        title(im, 264 if h > w else 134, 119, 1)
        title(im, h - 122, 47, 1, True)
        return im
    if t < 5.1:
        title(im, 156, 109, ease((t - 0.8) / 1.2) * ease((5.1 - t) / 0.74))
    if t > 105:
        title(im, 172, 49, ease(t - 105) * ease((109.47 - t) / 1.25), True)
    for i, (a, b) in enumerate(zip(cues, ends)):
        if a <= t < b:
            layer = label(i)
            alpha = ease((t - a) / 0.093) * ease((b - t) / 0.11)
            im.paste(layer, (0, 881), layer.getchannel("A").point(lambda x: x * alpha))
    return im


if __name__ == "__main__":
    check()
    subtitles()
    fbo = ctx.simple_framebuffer((1920, 1080))
    if "test" in sys.argv:
        sheet = Image.new("RGB", (1280, 1800))
        for j, t in enumerate([3, 14, 19, 28, 37, 46, 55, 74, 83, 101]):
            sheet.paste(draw(fbo, t).resize((640, 360)), (j % 2 * 640, j // 2 * 360))
        sheet.save("build/check.jpg", quality=94)
    else:
        Path("out").mkdir(exist_ok=True)
        for name, target in [
            ("out/cover.jpg", fbo),
            ("out/cover-vertical.jpg", ctx.simple_framebuffer((1080, 1920))),
        ]:
            draw(target, 20, True).save(name, quality=96, subsampling=0)
        proc = sp.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-s",
                "1920x1080",
                "-pix_fmt",
                "rgb24",
                "-r",
                "24",
                "-i",
                "-",
                "-vf",
                "scale=out_color_matrix=bt709,format=yuv420p",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-c:v",
                "libx264",
                "-crf",
                "16",
                "-preset",
                "veryfast",
                "build/film.mp4",
            ],
            stdin=sp.PIPE,
        )
        start = time.time()
        for i in range(DURATION * FPS):
            proc.stdin.write(draw(fbo, i / FPS).tobytes())
            if i % 240 == 0:
                print(i, time.time() - start, flush=True)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("encode")
