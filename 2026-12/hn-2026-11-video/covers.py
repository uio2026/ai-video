"""The covers of November 2026: the forecast, and what came instead."""
import sys
from pathlib import Path
import numpy as np, skia
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cards import *
from stage import cam
import math
SHOT = dict(weather=1., gloom=.45, dusk=0., lens=.03, hole=('50467087', 1.15), focus=None)


def view(place, dist, pitch, yaw, **k):
    x, y, z, d, p, a = cam(place, dist, pitch, yaw, **k); p, a = math.radians(p), math.radians(a); return dict(eye=(x + d * math.cos(p) * math.sin(a), y + d * math.sin(p), z + d * math.cos(p) * math.cos(a)), target=(x, y, z))
def words(c, s, x, y, size, h, align=0., w=900):
    p = shadow(size * .10, .8); text(c, s, x, y + size * .05, size, p, w, align); text(c, s, x, y, size, fill(h), w, align)
def wide(m):
    m.lightning(-8.6, -3.2, 1., 5)
    def f(c):
        p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(1250, 0)], [col('#071226', .82), col('#071226', 0)])); c.drawRect(skia.Rect.MakeWH(1920, 1080), p)
        words(c, 'THE HACKER NEWS', 84, 214, 92, CREAM); words(c, 'WEATHER', 78, 400, 214, GOLD); words(c, '黑客新闻天气预报', 84, 504, 84, CREAM)
        c.save(); c.translate(84, 600); c.scale(1.36, 1.36); forecast(c, 0, 0, 'November 2026', '2026年11月', 'calm', 'Nothing much', '没什么大事', 1., 1., w=600, at=.79); c.restore()
    m.over(f); return Image.fromarray(m.draw(4.0, **view('chips', 7.4, 24, 6, dx=-2.35, y=1.25), flash=(-8.6, -3.2, .38), **SHOT)).convert('RGB')
def tall(m):
    """Taller than a frame of the map, so it is drawn as two frames of one camera and joined."""
    v = dict(view('chips', 7.3, 25, 4, dx=.12, y=1.15), fov=58., flash=(-8.75, -3.2, .38), t=4.0, **SHOT); up, down = (m.draw(tile=(0, y), **v)[:, 420:1500] for y in (420, -420)); im = np.concatenate([up[:960], down[-960:]])
    a = np.dstack([im, np.full((1920, 1080), 255, 'u1')]).copy(); s = skia.Surface.MakeRasterN32Premul(1080, 1920); c = s.getCanvas(); c.drawImage(skia.Image.fromarray(a, colorType=skia.kRGBA_8888_ColorType), 0, 0); c.save(); c.translate(-420, 420); m._bolt(c, -8.75, -3.2, 1., 5); c.restore()
    p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 800)], [col('#071226', .85), col('#071226', 0)])); c.drawRect(skia.Rect.MakeWH(1080, 1920), p)
    words(c, 'THE HACKER NEWS', 540, 232, 104, CREAM, .5); words(c, 'WEATHER', 540, 412, 206, GOLD, .5); words(c, '黑客新闻天气预报', 540, 524, 98, CREAM, .5)
    c.save(); c.translate(100, 1410); c.scale(1.466, 1.466); forecast(c, 0, 0, 'November 2026', '2026年11月', 'calm', 'Nothing much', '没什么大事', 1., 1., w=600, at=.79); c.restore()
    return Image.fromarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')
def over(im, shade):
    """A canvas over a finished picture, darkened where the words go."""
    h, w = im.shape[:2]; s = skia.Surface.MakeRasterN32Premul(w, h); c = s.getCanvas(); c.drawImage(skia.Image.fromarray(np.dstack([im, np.full((h, w), 255, 'u1')]).copy(), colorType=skia.kRGBA_8888_ColorType), 0, 0); p = skia.Paint(); p.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(*shade)], [col('#071226', .85), col('#071226', 0)]))
    return s, c, lambda: c.drawRect(skia.Rect.MakeWH(w, h), p)
def wide_4x3(m):
    s, c, dark = over(m.draw(4.0, **view('chips', 7.6, 24, 6, dx=-1.75, y=1.35), flash=(-8.6, -3.2, .38), **SHOT)[:, 240:1680], (1060, 0)); c.save(); c.translate(-240, 0); m._bolt(c, -8.6, -3.2, 1., 5); c.restore(); dark()
    words(c, 'THE HACKER NEWS', 66, 200, 78, CREAM); words(c, 'WEATHER', 61, 358, 182, GOLD); words(c, '黑客新闻天气预报', 66, 450, 72, CREAM)
    c.save(); c.translate(66, 610); c.scale(1.2, 1.2); forecast(c, 0, 0, 'November 2026', '2026年11月', 'calm', 'Nothing much', '没什么大事', 1., 1., w=600, at=.79); c.restore(); return Image.fromarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')
def tall_3x4(m):
    v = dict(view('chips', 7.3, 25, 4, dx=.12, y=.95), fov=54., flash=(-8.75, -3.2, .38), t=4.0, **SHOT); up, down = (m.draw(tile=(0, y), **v)[:, 420:1500] for y in (180, -180)); s, c, dark = over(np.concatenate([up[:720], down[-720:]]), (0, 640)); c.save(); c.translate(-420, 180); m._bolt(c, -8.75, -3.2, 1., 5); c.restore(); dark()
    words(c, 'THE HACKER NEWS', 540, 172, 100, CREAM, .5); words(c, 'WEATHER', 540, 342, 198, GOLD, .5); words(c, '黑客新闻天气预报', 540, 444, 92, CREAM, .5)
    c.save(); c.translate(130, 1050); c.scale(1.35, 1.35); forecast(c, 0, 0, 'November 2026', '2026年11月', 'calm', 'Nothing much', '没什么大事', 1., 1., w=600, at=.79); c.restore(); return Image.fromarray(s.toarray(colorType=skia.kRGBA_8888_ColorType)).convert('RGB')
