import os
import subprocess as sp
import sys
import time
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from film import Film, ease


@lru_cache(None)
def label(w):
    im = Image.new("RGBA", (w, 320))
    draw = ImageDraw.Draw(im)
    for word, size, tracking, y, c in [
        ("Glasswing", int(0.105 * w), 0.021 * w, 178, "#fff9eb"),
        ("U I O    ×    C O D E X", int(0.0175 * w), 0.005 * w, 249, "#ffe5ac"),
    ]:
        for font in [os.getenv("GLASS_FONT", "GARA.TTF"), "georgia.ttf", "DejaVuSerif.ttf"]:
            try:
                f = ImageFont.truetype(font, size)
                break
            except OSError:
                continue
        x = (w - sum(f.getlength(a) for a in word) - tracking * (len(word) - 1)) / 2
        assert x > 0
        for a in word:
            draw.text((round(x), y), a, font=f, anchor="ls", fill=c)
            x += f.getlength(a) + tracking
    x = w // 2
    draw.polygon(
        [
            (x, 18),
            (x + 4, 43),
            (x + 32, 47),
            (x + 4, 51),
            (x, 76),
            (x - 4, 51),
            (x - 32, 47),
            (x - 4, 43),
        ],
        fill="#ffdfa6",
    )
    return im


def title(im, t):
    for a, b in [(7, 13.21), (154, 159.84)]:
        if a < t < b:
            opacity = ease((t - a) / 0.8) * ease((b - t) / 1.25)
            c = label(1360)
            im = Image.blend(im, Image.new("RGB", im.size, (0, 2, 9)), 0.54 * opacity)
            im.paste(c, (280, 356), c.getchannel("A").point(lambda p: p * opacity))
    return im


def posters():
    for vertical in (False, True):
        w, h = (1080, 1920) if vertical else (1920, 1080)
        im = Film(w, h, 2).draw(144.7, True)
        c = label(1020 if vertical else 1140)
        y = 1509 if vertical else 752
        shade = np.clip((np.arange(h) - y + 150) / 372, 0, 1) * 0.93
        im.paste(
            (2, 4, 13),
            (0, 0, w, h),
            Image.fromarray((np.tile(shade[:, None], (1, w)) * 255).astype("uint8")),
        )
        im.paste(c, ((w - c.width) // 2, y), c)
        os.makedirs("out", exist_ok=True)
        im.save("out/cover-vertical.jpg" if vertical else "out/cover.jpg", quality=96, subsampling=0)


def render():
    c = Film(1920, 1080, 1.5)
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
            "30",
            "-i",
            "-",
            "-i",
            "out/Glasswing.wav",
            "-vf",
            "scale=out_color_matrix=bt709,format=yuv420p",
            "-c:v",
            "libx264",
            "-crf",
            "16",
            "-preset",
            "veryfast",
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
            "-c:a",
            "aac",
            "-b:a",
            "320k",
            "-movflags",
            "+faststart",
            "out/Glasswing.mp4",
        ],
        stdin=sp.PIPE,
    )
    start = time.time()
    for f in range(4800):
        i = Image.blend(c.draw((f + 0.39) / 30), c.draw((f + 0.61) / 30), 0.5)
        proc.stdin.write(title(i, f / 30).tobytes())
        if f % 240 == 0:
            print(f, round(time.time() - start, 2), flush=True)
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError("Encoder failed")


if __name__ == "__main__":
    if "covers" in sys.argv:
        posters()
    else:
        render()
