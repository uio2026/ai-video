"""Offline recorder. One frame = three shutter samples at twice delivery resolution."""

import os
import subprocess
import sys
import time
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from cut import DURATION, FPS, ease
from frontier import TIMES
from render import Camera, ctx, gl, plane, put, target


def font(size, light=False):
    for path in (
        os.environ.get("LIGHTSPAN_FONT"),
        "segoeuil.ttf" if light else "segoeui.ttf",
        "DejaVuSans.ttf",
        "Arial.ttf",
    ):
        if not path:
            continue
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    raise RuntimeError("Set LIGHTSPAN_FONT to a TrueType font")


def letters(im, x, y, s, size, spacing, color, center=True, thin=False):
    draw = ImageDraw.Draw(im)
    f = font(size, thin)
    widths = [f.getlength(c) for c in s]
    total = sum(widths) + spacing * (len(s) - 1)
    if center:
        x -= total * 0.5
    if x < 0 or x + total > im.width:
        raise ValueError("Title outside frame")
    for c, w in zip(s, widths):
        draw.text((round(x), y), c, font=f, fill=color, anchor="ls")
        x += w + spacing


@lru_cache(None)
def card(n):
    if n == 2:
        im = Image.new("RGBA", (830, 320))
        letters(im, 415, 161, "LIGHTSPAN", 85, 21, "#f4faff", thin=True)
        letters(im, 415, 231, "A FILM BY UIO AND CODEX", 22, 7, "#ffd19a")
    else:
        im = Image.new("RGBA", (920, 360))
        letters(
            im, 121, 187, ["PELAGO", "ORISON", "", "ORISON", "ORISON A"][n], 55, 15, "#ffffff", False
        )
        letters(
            im,
            124,
            242,
            [
                "YEAR 2841",
                "14 LIGHT-YEARS FROM PELAGO",
                "",
                "ORBITAL HABITAT   /   2863",
                "DYSON SWARM   /   3019",
            ][n],
            25,
            5,
            "#ffe3bd",
            False,
        )
    mask = im.getchannel("A").filter(ImageFilter.GaussianBlur(20))
    if n == 2:
        y, x = np.mgrid[-1:1:320j, -1:1:830j]
        alpha = np.exp(-1.7 * (x * x + y * y)) * 172 * (1 - y**4) * (1 - x**6)
    else:
        y, x = np.mgrid[-1:1:360j, 0:1:920j]
        alpha = np.exp(-2.15 * ((x * 1.2) ** 2 + (y - 0.18) ** 2)) * 217 * (1 - y**4) * (1 - x**5)
    bg = Image.new("RGBA", im.size, (0, 3, 10))
    bg.putalpha(Image.fromarray(np.clip(alpha + np.array(mask) * 1.7, 0, 251).astype("uint8")))
    return Image.alpha_composite(bg, im)


def lettering(im, t, extended=False):
    cues = [(1.14, 6.62, 0, 720), (15.27, 20.73, 0, 720)]
    if extended:
        cues.extend([(115.29, 119.86, 1090, 391), (72.48, 77.92, 0, 720), (96.52, 101.8, 0, 720)])
    else:
        cues.append((69.69, 74.55, 1090, 391))
    for j, (a, b, x, y) in enumerate(cues):
        if a < t < b:
            f = ease((t - a) / 0.98) * ease((b - t) / 1.24)
            c = card(j)
            im.paste(c, (x, y), c.getchannel("A").point(lambda v: v * f))
    return im


def posters(extended=False):
    for vertical in [False, True]:
        w, h = (1080, 1920) if vertical else (1920, 1080)
        c = Camera(w, h, 2)
        pic = c.still(
            (111.35 if vertical else 117.53) if extended else (56.2 if vertical else 69.5), True
        )
        if vertical:
            overlay = Image.new("RGBA", (w, h))
            alpha = np.linspace(0, 1, h)
            shade = (
                np.maximum(0, 1 - alpha * 3.3) ** 1.7 * 245
                + np.maximum(0, alpha * 3.5 - 2.5) ** 1.5 * 222
            )
            overlay.putalpha(Image.fromarray(np.repeat(shade.astype("uint8")[:, None], w, axis=1)))
            pic.paste(overlay, (0, 0), overlay)
            letters(pic, 540, 248, "LIGHTSPAN", 115, 29, "white", thin=True)
            letters(pic, 540, 1794, "A FILM BY UIO AND CODEX", 28, 8, "#ffe3bd")
        else:
            c = card(2)
            pic.paste(c, (1090, 391), c)
        folder = Path("out/extended") if extended else Path("out")
        folder.mkdir(parents=True, exist_ok=True)
        pic.save(
            folder / ("cover-vertical.jpg" if vertical else "cover.jpg"), quality=96, subsampling=0
        )


def prefix():
    # Only use the cache when it can be split on the original closed GOP.
    source = Path("build/picture.mp4")
    if not source.exists():
        return 0
    keys = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-skip_frame",
            "nokey",
            "-show_entries",
            "frame=pts_time",
            "-of",
            "csv=p=0",
            source,
        ],
        text=True,
    )
    if "64.333333" not in keys.splitlines():
        return 0
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            source,
            "-frames:v",
            "1544",
            "-c:v",
            "copy",
            "build/prefix.mp4",
        ],
        check=True,
    )
    return 1544


def record(extended=False, reuse=False):
    first = prefix() if extended and reuse else 0
    duration = TIMES[-1] if extended else DURATION
    output = "build/extended.mp4" if extended else "build/picture.mp4"
    start = time.time()
    cam = Camera(1920, 1080, 2)
    acc, tex = target(1920, 1080, "f2")
    buf, final = target(1920, 1080, "f1")
    p, screen = plane("""#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D im;
uniform float samples;
void main(){
 vec3 c=texture(im,uv).rgb;
 frag=vec4(samples>0.?pow(c,vec3(1.65))/samples:pow(c,vec3(1./1.65)),1.);
}""")
    args = [
        "ffmpeg",
        "-loglevel",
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
        "-vf",
        "scale=out_color_matrix=bt709,format=yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "14",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "build/finale.mp4" if first else output,
    ]
    proc = subprocess.Popen(args, stdin=subprocess.PIPE)
    for f in range(first, round(duration * FPS)):
        acc.clear()
        for dt in [0.31, 0.50, 0.69]:
            cam.draw((f + dt) / FPS, read=False, extended=extended)
            acc.use()
            ctx.enable_only(gl.BLEND)
            ctx.blend_func = gl.ONE, gl.ONE
            put(p, samples=3.0)
            cam.image.use(0)
            screen.render(vertices=3)
        ctx.enable_only(0)
        buf.use()
        put(p, samples=0.0)
        tex.use(0)
        screen.render(vertices=3)
        im = Image.frombytes("RGB", (1920, 1080), buf.read(components=3)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )
        proc.stdin.write(lettering(im, f / FPS, extended).tobytes())
        if f % 96 == 0:
            print(f, round(time.time() - start, 1), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("Picture encode failed")
    if first:
        Path("build/reels.txt").write_text(
            "file 'prefix.mp4'\nduration 64.333333\nfile 'finale.mp4'\n", encoding="ascii"
        )
        subprocess.run(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-i",
                "build/reels.txt",
                "-c",
                "copy",
                output,
            ],
            check=True,
        )
    print("Recorded", round(time.time() - start, 1))


if __name__ == "__main__":
    if "covers" in sys.argv:
        posters("extended" in sys.argv)
    else:
        record("extended" in sys.argv, "reuse" in sys.argv)
