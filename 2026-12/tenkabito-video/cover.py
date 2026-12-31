"""The two covers, each composed for its own shape: python film.py covers"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import bird
import letters
from assets import path_of


def wash(screen, w, h, moon, perch, size):
    """The moonlit valley and the silent bird."""
    tex, fbo = screen.plates[0]
    fbo.use()
    gl = screen.gl
    gl.blend_func = gl.ONE, gl.ZERO
    wide = w / h
    screen.set("night", moon=(moon[0] * wide, moon[1], moon[2], 1.0), time=40.0, dawn=0.10)
    screen.fill("night")
    k = size
    bx, by = perch
    screen.sprite(("branch",), bird.branch, (bx - 280 * k, by - 12 * k, bx + 960 * k, by + 608 * k))
    screen.sprite(("bird", 0), bird.perched, (bx, by, bx + 460 * k, by + 400 * k))
    tex.build_mipmaps()
    tex.use(0)
    screen.set("finish", now=0, last=0, blend=1.0, nowTilt=0.0, lastTilt=0.0, weather=(0.0, 0.0, 0.0), fade=1.0, time=0.0, low=0.0)
    screen.final.use()
    gl.blend_func = gl.ONE, gl.ZERO
    screen.fill("finish")
    raw = np.frombuffer(screen.final.read(components=3, alignment=1), "u1").reshape(h, w, 3)[::-1]
    return Image.fromarray(raw).convert("RGBA")


def lay(page, art, x, y, scale=1.0):
    im = Image.fromarray(art)
    im = im.resize((round(im.width / 2 * scale), round(im.height / 2 * scale)), Image.LANCZOS)
    page.alpha_composite(im, (round(x), round(y)))
    return im.size


def faces(page, boxes):
    """The three portraits, mounted side by side like small hanging scrolls."""
    crops = {"nobunaga": (0.50, 0.553, 0.40), "hideyoshi": (0.425, 0.30, 0.42), "ieyasu": (0.50, 0.44, 0.40)}
    for (name, (cx, cy, part)), (x, y, w, h, tone) in zip(crops.items(), boxes):
        im = cv2.imdecode(np.fromfile(path_of(name), "u1"), cv2.IMREAD_COLOR)[..., ::-1]
        tall, wide = im.shape[:2]
        cw = wide * part
        ch = cw * h / w
        x0, y0 = cx * wide - cw / 2, cy * tall - ch / 2
        crop = cv2.warpAffine(im, np.float32([[w * 2 / cw, 0, -x0 * w * 2 / cw], [0, h * 2 / ch, -y0 * h * 2 / ch]]), (w * 2, h * 2),
                              flags=cv2.INTER_CUBIC if cw < w * 2 else cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        crop = Image.fromarray(crop).resize((w, h), Image.LANCZOS)
        m = 13
        shade = Image.new("RGBA", (w + 120, h + 120), (0, 0, 0, 0))
        ImageDraw.Draw(shade).rectangle((60 - m, 66 - m, 60 + w + m, 70 + h + m), fill=(0, 0, 0, 190))
        page.alpha_composite(shade.filter(ImageFilter.GaussianBlur(16)), (x - 60, y - 60))
        mount = Image.new("RGBA", (w + 2 * m, h + 2 * m), (*tone, 255))
        ImageDraw.Draw(mount).rectangle((m - 4, m - 4, m + w + 3, m + h + 3), fill=(226, 190, 112, 255))
        mount.paste(crop, (m, m))
        page.alpha_composite(mount, (x - m, y - m))


RED, GOLD, GREEN = (120, 30, 24), (150, 112, 36), (24, 74, 56)



def names(page, boxes, size):
    for (x, y, w, h, _), name in zip(boxes, ("信長", "秀吉", "家康")):
        a = letters.slip(name, size=size)
        lay(page, a, x + w - a.shape[1] / 4 - 4, y + h - a.shape[0] / 2 + 8)


def covers(make):
    w, h = 1920, 1080
    page = wash(make(w, h), w, h, (0.60, 0.27, 0.235), (1180, 150), 1.0)
    lay(page, letters.upright("鳴かぬなら", letters.BRUSH, 190, blur=18, pitch=0.98), 52, 14)
    lay(page, letters.upright("杜鹃不啼", letters.HAN, 62, letters.GOLD, 1.12, blur=12), 330, 74)
    boxes = [(470, 594, 340, 410, RED), (900, 594, 340, 410, GOLD), (1330, 594, 340, 410, GREEN)]
    faces(page, boxes)
    names(page, boxes, 48)
    page.convert("RGB").save("out/cover.jpg", quality=95, subsampling=0)

    w, h = 1080, 1920
    page = wash(make(w, h), w, h, (0.60, 0.235, 0.155), (470, 560), 0.92)
    lay(page, letters.upright("鳴かぬなら", letters.BRUSH, 214, blur=18, pitch=0.98), 20, 30)
    lay(page, letters.upright("杜鹃不啼", letters.HAN, 72, letters.GOLD, 1.12, blur=12), 300, 830)
    boxes = [(70, 1290, 290, 420, RED), (395, 1290, 290, 420, GOLD), (720, 1290, 290, 420, GREEN)]
    faces(page, boxes)
    names(page, boxes, 46)
    page.convert("RGB").save("out/cover-vertical.jpg", quality=95, subsampling=0)
