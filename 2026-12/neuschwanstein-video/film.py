from plates import Image, ImageDraw, font, layer, ink, rust, cream
from timing import FPS, DURATION, times, cues, dur, lines, stamp
import math
from pathlib import Path
from fontTools.ttLib import TTFont
from functools import lru_cache
import cv2, numpy as np, subprocess as sp, sys
from bisect import bisect_right

cv2.setNumThreads(4)


def e(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def move(u, a, b):
    return e((u - a) / (b - a))


def mix(a, b, t):
    return a + (b - a) * t


def write(im, x, y, s, z=26, color=cream, face="ENGLISH", anchor="lm"):
    ImageDraw.Draw(im).text((x, y), s, fill=color, font=font(z, face), anchor=anchor)


def label(im, x, y, s, z=26, color=ink):
    write(im, x, y, s, z, color, "ENGLISH", "mm")


headers = {}


def diagram(j, u):
    im = layer("paper").convert("RGB")
    d = ImageDraw.Draw(im)

    def add(k, y=0, top=0, end=1920):
        m = layer(k)
        if top or end != 1920:
            m = m.crop((0, top, end, 1080))
        im.paste(m, (0, top + int(y)), m)

    def build(k, b, t, a, c):
        p = move(u, a, c)
        if p <= 0:
            return
        h = round(mix(b, t, p))
        add(k, top=h)
        if p < 1 and k in ("brick", "steel"):
            x, r = {
                "gate": (1236, 1595),
                "palace": (350, 1030),
                "brick": (422, 1497),
                "steel": (546, 1376),
            }[k]
            d.line((x, h, r, h), rust, 3)

    def title(s, t):
        headers[j] = (s, t)

    if j in (1, 3):
        add("ridge")
        if j == 1:
            title("1868    /    1869", "Preparing the ridge")
            a = move(u, 0.08, 0.5)
            add("rock", top=int(520 + a * 220))
            d.line((273, 740, 1090, 740), rust, 4)
            for y in [523, 740]:
                d.line((194, y, 266, y), ink, 3)
            d.line((230, 523, 230, 740), ink, 3)
            for x in (222, 238):
                d.line((x, 542, 230, 523), ink, 3)
                d.line((x, 721, 230, 740), ink, 3)
            for x in range(254, 780, 21):
                d.line((x, 523, x + 10, 523), rust, 2)
            label(im, 618, 436, "UP TO  8 m  OF ROCK", 30, rust)
            for k in range(int(105 * move(u, 0.5, 0.92))):

                def point(n):
                    return (1820 - n * 8, 881 - n * 1.37 + 11 * math.sin(n * 0.12))

                d.line([point(k), point(k + 1)], "#fee4aa", 15)
                d.line([point(k), point(k + 1)], rust, 4)
            if u > 0.5:
                label(im, 1460, 559, "ACCESS ROAD", 27)
                label(im, 1460, 602, "June 1869", 25, rust)
                d.line((1460, 640, 1460, 786), rust, 2)
        else:
            title("1872    /    1873", "Two worksites")
            build("gate", 796, 252, 0, 0.36)
            build("palace", 741, 82, 0.46, 0.945)
            if 0.38 < u < 0.59:
                for a in range(1000, 1370, 24):
                    d.line((a, 605, a + 12, 605), rust, 3)
                label(im, 1178, 581, "View from upstairs", 22, rust)
    elif j == 2:
        title("5 SEPTEMBER 1869", "The foundation stone")
        add("base")
        add("block", -110 * (1 - move(u, 0.01, 0.22)))
        if 0.22 < u < 0.795:
            p = move(u, 0.28, 0.55)
            add("items", -114 + 164 * p, 0, 1920)
            if u < 0.60:
                for x, y, s in [(469, 318, "Plans"), (1450, 302, "Portraits"), (961, 131, "Coins")]:
                    label(im, x, y, s, 27, rust)
                for x, y, a, b in [
                    (525, 318, 770, 286),
                    (1378, 302, 1166, 263),
                    (962, 160, 987, 235),
                ]:
                    d.line((x, y, a, b), rust, 2)
        if u > 0.60:
            add("lid", -710 * (1 - move(u, 0.60, 0.81)))
    elif j == 5:
        title("SITE EQUIPMENT", "Steam-powered lift")
        add("hoist")
        off = -354 * move(u, 0.04, 0.93)
        d.line((1302, 174, 1302, 572 + off), ink, 5)
        add("load", off)
        for x in (760, 1302):
            for k in range(5):
                a = k * math.tau / 5 + off / 28
                d.line(
                    (
                        x + 8 * math.cos(a),
                        174 + 8 * math.sin(a),
                        x + 21 * math.cos(a),
                        174 + 21 * math.sin(a),
                    ),
                    ink,
                    3,
                )
    elif j == 6:
        title("WALL DETAIL", "Masonry")
        build("brick", 846, 182, 0, 0.36)
        if 0.13 < u < 0.92:
            label(im, 244, 534, "Brick core", 30, rust)
            d.line((243, 566, 243, 631, 482, 631), ink, 2)
        if 0.34 < u < 0.68:
            for i in range(5):
                x = 513 + 30 * (i % 2)
                y = 515 - 30 * i
                d.line((x, y, x, y - 29 * move(u, 0.34 + i * 0.035, 0.39 + i * 0.035)), "#ffef99", 6)
        if u > 0.65:
            x = int(1512 - 1102 * move(u, 0.65, 1))
            m = layer("skin").crop((x, 0, 1920, 1080))
            im.paste(m, (x, 0), m)
            label(im, 1690, 417, "Limestone", 29, rust)
            d.line((1690, 454, 1690, 492, 1460, 492), ink, 2)
    elif j == 8:
        title("WEST END", "Steel frame")
        add("hall")
        for x in range(550, 1368, 29):
            if x < 550 + 818 * (1 - move(u, 0.29, 0.56)):
                d.line((x, 522, x + 17, 522), rust, 4)
        build("steel", 760, 292, 0.55, 0.98)
    return np.asarray(im)


@lru_cache(6)
def photo(i):
    return np.asarray(Image.open(f"build/{i}.jpg").convert("RGB"))


def cam(a, z, x, y, w=1920, h=1080):
    H, W = a.shape[:2]
    s = max(w / W, h / H) * z
    tx = np.clip(w / 2 - x * W * s, w - W * s, 0)
    ty = np.clip(h / 2 - y * H * s, h - H * s, 0)
    return cv2.warpAffine(
        a, np.float32([[s, 0, tx], [0, s, ty]]), (w, h), borderMode=cv2.BORDER_REPLICATE
    )


shots = {
    0: (22, (1.02, 0.50, 0.41), (1.44, 0.59, 0.40), ""),
    4: (8, (1.03, 0.5, 0.45), (1.79, 0.345, 0.26), "c. 1875     /     Ludwig Schradler"),
    7: (0, (1.58, 0.405, 0.36), (1.035, 0.5, 0.404), "1880s     /     August Sivers"),
    9: (34, (1.023, 0.5, 0.382), (1.48, 0.50, 0.785), "Throne Hall     /     Photochrom"),
    10: (34, (1.54, 0.5, 0.745), (1.043, 0.5, 0.585), ""),
    11: (3, (1.03, 0.50, 0.50), (1.42, 0.558, 0.457), "1887     /     Wood engraving"),
    12: (22, (1.83, 0.645, 0.365), (1.34, 0.58, 0.405), "1892     /     The last additions"),
    13: (22, (1.34, 0.58, 0.405), (1.01, 0.50, 0.415), ""),
}


@lru_cache(6)
def shade(w, h, style):
    y, x = np.ogrid[0:h, 0:w]
    v = y / h
    m = np.clip((v - 0.72) / 0.20, 0, 1)
    m = m * m * (3 - 2 * m) * 0.86
    if style == 1:
        m = np.maximum(
            m, 0.81 * np.clip((0.65 - x / w) / 0.55, 0, 1) * np.clip((v - 0.15) * 2.8, 0, 1)
        )
    if style == 2:
        m = np.maximum(m, 0.76 * np.clip(1 - v / 0.24, 0, 1))
    if style == 3:
        m = np.clip((v - 0.52) / 0.32, 0, 0.88)
    return Image.fromarray(np.broadcast_to((m * 255).astype("uint8"), (h, w)))


def darken(im, i):
    im.paste((7, 21, 28), (0, 0, *im.size), shade(*im.size, i))


def heading(im, vertical=False):
    x, y = (540, 1460) if vertical else (92, 612)
    a = "mm" if vertical else "lm"
    write(im, x, y, "B U I L D I N G", 39, "#f4d496", "ENGLISH", a)
    write(im, x, y + 101, "Neuschwanstein", 117 if not vertical else 119, cream, "SERIF", a)
    write(im, x, y + 205, "B A V A R I A      /      1 8 6 8   –   1 8 9 2", 26, cream, "ENGLISH", a)


def covers():
    for v in [False, True]:
        im = Image.fromarray(
            cam(
                photo(22), 1.01, 0.606 if v else 0.50, 0.432, 1080 if v else 1920, 1920 if v else 1080
            )
        )
        darken(im, 3 if v else 1)
        heading(im, v)
        im.save("out/cover" + ("-vertical" if v else "") + ".jpg", quality=96, subsampling=0)


@lru_cache(None)
def subtitles(i):
    im = Image.new("RGBA", (1920, 130))
    for j, face in enumerate(["ENGLISH", "CHINESE"]):
        s = lines[i][j]
        z = [36, 32][j]
        while font(z, face).getlength(s) > 1638:
            z -= 1
        assert z >= 29
        write(im, 960, 35 + 53 * j, s, z, ["#fffaf0", "#ffdf9f"][j], face, "mm")
    return im


def shot(j, t):
    u = np.clip((t - times[j]) / (times[j + 1] - times[j]), 0, 1)
    if j in shots:
        n, a, b, s = shots[j]
        im = Image.fromarray(
            cam(photo(n), *[mix(x, y, 0.72 * u + 0.28 * e(u)) for x, y in zip(a, b)])
        )
        darken(im, 1 if j == 0 else 2 if s else 0)
        if s:
            write(im, 88, 78, s, 31)
        if j == 0 and u < 0.68:
            tmp = im.copy()
            heading(tmp)
            im = Image.blend(im, tmp, move(u, 0, 0.11) * (1 - move(u, 0.55, 0.68)))
        if j == 13 and t > DURATION - 3.85:
            tmp = im.copy()
            write(tmp, 960, 948, "A film by Uio and Codex", 39, cream, "SERIF", "mm")
            im = Image.blend(im, tmp, move(t, DURATION - 3.85, DURATION - 3))
    else:
        z = 1 + 0.047 * (1 - u if j in [3, 8] else u)
        if j == 6:
            z += 0.34 * move(u, 0.32, 0.49) * (1 - move(u, 0.55, 0.74))
        im = Image.fromarray(cam(diagram(j, u), z, 0.5 - (z - 1) * 0.32 if j == 6 else 0.5, 0.5))
        darken(im, 0)
        s, titleText = headers[j]
        write(im, 84, 74, s, 23, rust)
        write(im, 80, 132, titleText, 49, ink, "SERIF")
        write(
            im,
            1831,
            78,
            "SCHEMATIC   /   " + str([1, 2, 3, 5, 6, 8].index(j) + 1).zfill(2),
            21,
            ink,
            "ENGLISH",
            "rm",
        )

    return im


def frame(t):
    j = bisect_right(times, t) - 1
    im = shot(j, t)
    if j and j != 13 and t - times[j] < 0.54:
        im = Image.blend(shot(j - 1, t), im, e((t - times[j]) / 0.54))
    i = bisect_right(cues, t) - 1
    if i >= 0:
        a = t - cues[i]
        p = e(a / 0.105) * e((dur[i] + 0.24 - a) / 0.14)
        if p:
            s = subtitles(i)
            im.paste(s, (0, 900), s.getchannel("A").point(lambda v: int(v * p)))
    f = e(t / 1.15) * e((DURATION - t) / 1.65)
    if f < 1:
        im = Image.blend(Image.new("RGB", im.size), im, f)
    return im


def prepare():
    for j, face in enumerate(["ENGLISH", "CHINESE"]):
        assert not set("".join(q[j] for q in lines)) - set(
            map(chr, TTFont(font(32, face).path, fontNumber=0).getBestCmap())
        )
        data = ""
        for i, t in enumerate(cues):
            subtitles(i)
            data += f"{i + 1}\n{stamp(t)} --> {stamp(t + dur[i] + 0.24)}\n{lines[i][j]}\n\n"
        Path("out/subtitles").mkdir(parents=True, exist_ok=True)
        Path(["out/subtitles/en.srt", "out/subtitles/zh.srt"][j]).write_text(data, encoding="utf8")
    covers()


if __name__ == "__main__":
    prepare()
    if "sample" in sys.argv:
        im = Image.new("RGB", (1440, 1350))
        for i, j in enumerate([0, 1, 2, 3, 4, 5, 6, 6, 7, 8, 9, 10, 11, 12, 13]):
            u = [
                0.31,
                0.33,
                0.38,
                0.87,
                0.42,
                0.56,
                0.47,
                0.83,
                0.46,
                0.96,
                0.42,
                0.43,
                0.4,
                0.4,
                0.45,
            ][i]
            im.paste(
                frame(mix(times[j], times[j + 1], u)).resize((480, 270)),
                (480 * (i % 3), 270 * (i // 3)),
            )
        im.save("build/sample.jpg", quality=91)
    else:
        cmd = "ffmpeg -loglevel error -y -f rawvideo -s 1920x1080 -pix_fmt rgb24 -r 24 -i - -vf scale=out_color_matrix=bt709,format=yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 16 -preset veryfast build/film.mp4"
        with sp.Popen(cmd.split(), stdin=sp.PIPE) as p:
            for i in range(DURATION * FPS):
                if i % 240 == 0:
                    print(i / FPS, flush=True)
                p.stdin.write(frame(i / FPS).tobytes())
            p.stdin.close()
            assert p.wait() == 0
