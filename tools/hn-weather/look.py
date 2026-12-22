"""Type, colour, easing and small Skia helpers shared by the map, the scenes and the covers."""
import functools, math
from pathlib import Path
import skia
FONTS = Path(__file__).resolve().parent / 'build/fonts'
W, H, FPS = 1920, 1080, 30
NAVY, SEA, CREAM, GOLD, RED, SKY = '#0c1b33', '#12385c', '#fff6e4', '#ffc845', '#e5383b', '#7cc6e8'
# the ground, from low land to the highest story
HEAT = ['#6fae8f', '#8dbb86', '#aec77c', '#cfd272', '#ecd766', '#f6cb55', '#f8b648', '#f69d3e', '#f28338', '#ea6836', '#dd4e3a', '#cb3946', '#b22b54', '#94245f', '#752263', '#5a2262', '#fff1df', '#ffffff']


def ramp(t, a, b): return min(1., max(0., (t - a) / (b - a))) if b != a else float(t >= a)
def ease(t, a=0., b=1.): k = ramp(t, a, b); return k * k * k * (k * (6 * k - 15) + 10)
def out(t, a=0., b=1.): return 1 - (1 - ramp(t, a, b)) ** 3
def mix(a, b, k): return a + (b - a) * k
def spring(t, a=0., dur=.7):
    k = (t - a) / dur; return 0. if k <= 0 else 1 - math.exp(-5.5 * k) * math.cos(8.5 * k) if k < 2.4 else 1.
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
def lin(h): return tuple(((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in rgb(h))
def heat(height): return HEAT[min(15, int(height * 16))]
def col(h, a=1.): return skia.Color4f(*rgb(h), a)
def fill(h, a=1.): return skia.Paint(AntiAlias=True, Color4f=col(h, a))
def pen(h, w, a=1.): return skia.Paint(AntiAlias=True, Color4f=col(h, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


# ---- type: Overpass for Latin, Noto Sans SC for Chinese, then symbols and emoji
FACES = {'latin': ('Overpass.ttf', (400, 600, 700, 800, 900)), 'han': ('NotoSansSC.ttf', (400, 500, 700, 900)), 'math': ('NotoSansMath.ttf', None), 'emoji': ('NotoEmoji.ttf', (400, 700))}
@functools.lru_cache(None)
def face(name, weight=700):
    f, weights = FACES[name]; base = skia.Typeface.MakeFromFile(str(FONTS / f))
    if not weights: return base
    w = min(weights, key=lambda x: abs(x - weight)); a = skia.FontArguments(); c = skia.FontArguments.VariationPosition.Coordinate(int.from_bytes(b'wght', 'big'), w)
    a.setVariationDesignPosition(skia.FontArguments.VariationPosition(skia.FontArguments.VariationPosition.Coordinates([c]))); return base.makeClone(a)
@functools.lru_cache(None)
def face_for(ch):
    """The first face that has the letter; None when none has it."""
    return next((n for n in FACES if ch == ' ' or face(n).unicharToGlyph(ord(ch))), None)
@functools.lru_cache(None)
def glyph_runs(text):
    """Split text into (face, part), so that no letter is ever drawn as an empty box."""
    out = []
    for ch in text:
        f = out[-1][0] if ch == ' ' and out else face_for(ch)
        if not f: raise ValueError(f'no typeface has the letter {ch} (U+{ord(ch):04X}) in "{text}"; add one to FACES in look.py')
        if out and out[-1][0] == f: out[-1] = (f, out[-1][1] + ch)
        else: out.append((f, ch))
    return out
@functools.lru_cache(4096)
def font(name, size, weight): f = skia.Font(face(name, weight), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); return f
@functools.lru_cache(4096)
def width(text, size, weight=700): return sum(font(f, size, weight).measureText(p) for f, p in glyph_runs(text))
def text(c, s, x, y, size, paint, weight=700, align=0., fit=None):
    """Draw s with its baseline at y; align 0 left, .5 centre, 1 right. A longer line than fit is set smaller."""
    w = width(s, size, weight)
    if fit and w > fit: size *= fit / w; w = width(s, size, weight)
    x -= w * align
    for f, p in glyph_runs(s): g = font(f, size, weight); c.drawString(p, x, y, g, paint); x += g.measureText(p)
    return w
def shadow(blur, a=.5, h='#000000'): p = fill(h, a); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur)); return p
def wrap(s, size, weight, limit):
    """Break a headline into lines no wider than limit."""
    out, line = [], ''
    for w in s.split(' '):
        if line and width(line + ' ' + w, size, weight) > limit: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    return out + [line]
