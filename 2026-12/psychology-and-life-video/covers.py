"""The two covers, staged with the same paper, desk and light as the film. python covers.py"""
import math
from PIL import Image
import kit
from kit import *
from film import LIGHT
from scenes import art, house, up


def scene(tall):
    """The head with sixteen windows opens out of the book, and the reader stands beside it."""
    G = kit.G; G.begin(); desk(dict(mug=0, plant=0, duck=1, pencil=1, wood=0.), 0); book(art('#8fc9c4', seed=4))
    if tall:
        house(up(.2, -2.6, 1.), [1] * 16, 9, 1.08); person(up(-5.1, 3.0, 1.), 'you', eyes='r', brow=.5, mouth='wry', arms=((14, 6), (150, 14)), scale=.86)
    else:
        house(up(5.3, -2.4, 1.), [1] * 16, 9, .98); person(up(8.0, 3.4, 1.), 'you', eyes='l', brow=.5, mouth='wry', arms=((14, 6), (150, 14)), scale=.62)
def letters(G, c, x, y, z):
    """YOU, as cut paper laid over the picture."""
    f = font('big', z); w = [f.measureText(q) for q in 'YOU']; g = z * .02; x -= (sum(w) + 2 * g) / 2
    for i, (q, v, h) in enumerate(zip('YOU', w, (RED, GOLD, RED))):
        c.save(); c.translate(x + v / 2, y); c.rotate((-3, 2, -2)[i]); s = z * .055
        c.drawString(q, -v / 2 + z * .015, z * .035, f, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, .5), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=s, MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, z * .022)))
        c.drawString(q, -v / 2, 0, f, skia.Paint(AntiAlias=True, Color4f=col(CREAM), Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=s, StrokeJoin=skia.Paint.kRound_Join)); c.drawString(q, -v / 2, 0, f, fill(h)); c.restore(); x += v + g
def strip(c, s, x, y, z, f, h, ink, tilt=-1.5, pad=.32):
    w = tw(s, z, f) + 2 * pad * z; r = skia.Rect.MakeXYWH(-w / 2, -z * .92, w, z * 1.32); c.save(); c.translate(x, y); c.rotate(tilt)
    c.drawRoundRect(r.makeOffset(z * .05, z * .1), 12, 12, skia.Paint(AntiAlias=True, Color4f=skia.Color4f(0, 0, 0, .45), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, z * .09))); c.drawRoundRect(r, 12, 12, fill(h)); text(c, s, 0, z * .06, z, ink, f); c.restore()


def cover(tall):
    w, h = (1080, 1920) if tall else (1920, 1080); kit.G = Stage(160, w, h); scene(tall); s = skia.Surface.MakeRasterN32Premul(w, h); c = s.getCanvas()
    if tall:
        letters(kit.G, c, 540, 430, 385); strip(c, 'in Sixteen Chapters', 540, 560, 78, 'slab', CREAM, INK); strip(c, '十六章里的你', 540, 690, 92, 'zh', NAVY, '#ffe3a0', 1.2); strip(c, 'PSYCHOLOGY AND LIFE', 540, 1745, 66, 'big', RED, CREAM, -1); strip(c, '《心理学与生活》', 540, 1856, 66, 'zh', CREAM, INK, .8)
        cam = dict(eye=(0, 15, 38), target=(0, 10.2, -.6), fov=37.5, lens=.16)
    else:
        letters(kit.G, c, 555, 455, 385); strip(c, 'in Sixteen Chapters', 560, 610, 92, 'slab', CREAM, INK); strip(c, '十六章里的你', 560, 760, 104, 'zh', NAVY, '#ffe3a0', 1.2); strip(c, 'PSYCHOLOGY AND LIFE', 560, 905, 58, 'big', RED, CREAM, -1)
        cam = dict(eye=(0, 11.8, 25.5), target=(0, 4.7, -1), fov=31.5, lens=.16)
    im = kit.G.render(cam, dict(LIGHT), over=s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes(), expo=1.2); Image.fromarray(im.copy()).save(HERE / ('out/cover-vertical.jpg' if tall else 'out/cover.jpg'), quality=95, subsampling=0)


def cover_new(shape):
    """4:3 and 3:4, each with its own staging."""
    w, h = (1440, 1080) if shape == '4x3' else (1080, 1440); G = kit.G = Stage(160, w, h); s = skia.Surface.MakeRasterN32Premul(w, h); c = s.getCanvas()
    G.begin(); desk(dict(mug=0, plant=0, duck=1, pencil=1, wood=0.), 0); book(art('#8fc9c4', seed=4))
    if shape == '4x3':
        house(up(5.0, -2.4, 1.), [1] * 16, 9, .94); person(up(6.6, 3.6, 1.), 'you', eyes='l', brow=.5, mouth='wry', arms=((14, 6), (150, 14)), scale=.60)
        letters(G, c, 424, 420, 306); strip(c, 'in Sixteen Chapters', 426, 548, 72, 'slab', CREAM, INK); strip(c, '十六章里的你', 426, 670, 84, 'zh', NAVY, '#ffe3a0', 1.2); strip(c, 'PSYCHOLOGY AND LIFE', 426, 790, 47, 'big', RED, CREAM, -1)
        cam = dict(eye=(0, 11.8, 25.5), target=(0, 4.7, -1), fov=31.5, lens=.16)
    else:
        house(up(.6, -2.6, 1.), [1] * 16, 9, 1.0); person(up(-5.0, 3.0, 1.), 'you', eyes='r', brow=.5, mouth='wry', arms=((14, 6), (150, 14)), scale=.84)
        letters(G, c, 540, 330, 330); strip(c, 'in Sixteen Chapters', 540, 446, 70, 'slab', CREAM, INK); strip(c, '十六章里的你', 540, 558, 80, 'zh', NAVY, '#ffe3a0', 1.2); strip(c, 'PSYCHOLOGY AND LIFE', 540, 1308, 60, 'big', RED, CREAM, -1); strip(c, '《心理学与生活》', 540, 1404, 54, 'zh', CREAM, INK, .8)
        cam = dict(eye=(0, 15, 38), target=(0, 9.0, -.6), fov=35., lens=.16)
    im = G.render(cam, dict(LIGHT), over=s.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes(), expo=1.2); Image.fromarray(im.copy()).save(HERE / f'out/cover-{shape}.jpg', quality=95, subsampling=0)


if __name__ == '__main__':                               # each in its own process: one graphics context at a time
    import subprocess, sys
    if len(sys.argv) == 2: cover_new(sys.argv[1]) if 'x' in sys.argv[1] else cover(sys.argv[1] == 'tall')
    else: [subprocess.run([sys.executable, __file__, k], check=True) for k in sys.argv[1:] or ('wide', 'tall', '4x3', '3x4')]
