"""The timeline as the picture and the sound use it, the easing curves, and the captions."""
import json, math, re
from pathlib import Path
import numpy as np, skia
from script import CAPTIONS
HERE = Path(__file__).resolve().parent; W, H, FPS = 1920, 1080, 30
def clamp(x, a=0., b=1.): return min(max(x, a), b)
def ss(a, b, x): x = clamp((x - a) / (b - a)) if a != b else float(x >= a); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def out(u, k=3): return 1 - (1 - clamp(u)) ** k
class Shot:
    """A shot on the timeline. s.c(line, caption) is the start of a caption, s.w(line, 'word') of a word, s.e(line) the end of a line, all in seconds from the start of the shot."""
    def __init__(s, d): s.id, s.start, s.end, s.lines = d['id'], d['start'], d['end'], d['lines']; s.dur = s.end - s.start
    def c(s, l, k=0): return s.lines[l]['caps'][k]['start'] - s.start
    def e(s, l): return s.lines[l]['end'] - s.start
    def w(s, l, word, n=0): return [x for x in s.lines[l]['words'] if re.sub(r'\W', '', x[0]).lower() == word.lower()][n][1] - s.start
_t = None
def timeline():
    global _t
    if _t is None: _t = json.loads((HERE / 'build/timeline.json').read_text('utf8')); _t['S'] = [Shot(d) for d in _t['shots']]; _t['by'] = {s.id: s for s in _t['S']}
    return _t
def at(t): S = timeline()['S']; return next((s for s in S if s.start <= t < s.end), S[-1])
_f, _k = {}, []
def face(name, wght=None):
    """A typeface from build/fonts; wght sets the weight of a variable one."""
    if (name, wght) not in _f:
        f = skia.Typeface.MakeFromFile(str(HERE / f'build/fonts/{name}.ttf')); assert f, name
        if wght: V = skia.FontArguments.VariationPosition; c = V.Coordinates([V.Coordinate(int.from_bytes(b'wght', 'big'), float(wght))]); a = skia.FontArguments(); a.setVariationDesignPosition(V(c)); _k.append((a, c)); f = f.makeClone(a)
        _f[name, wght] = f
    return _f[name, wght]
def font(name, size, wght=None): f = skia.Font(face(name, wght), size); f.setSubpixel(True); f.setEdging(skia.Font.Edging.kAntiAlias); f.setHinting(skia.FontHinting.kNone); return f
def surface(w, h): a = np.zeros((h, w, 4), 'u1'); return a, skia.Surface.MakeRasterDirect(skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType), a)
def hexc(c, a=1.): c = c.lstrip('#'); return skia.Color(int(c[:2], 16), int(c[2:4], 16), int(c[4:6], 16), int(255 * clamp(a)))
def text(c, tx, x, y, f, col, align=.5, blur=0., track=0.):
    """One line of type, track = extra space between letters; returns its width."""
    g = f.textToGlyphs(tx); ws = f.getWidths(g); L = sum(ws) + track * (len(g) - 1); p = skia.Paint(AntiAlias=True, Color=col if isinstance(col, int) else hexc(col))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    x0 = x - L * align; pos = []
    for w in ws: pos.append(skia.Point(x0, y)); x0 += w + track
    b = skia.TextBlobBuilder(); b.allocRunPos(f, g, pos); c.drawTextBlob(b.make(), 0, 0, p); return L
_c = {}
def caption(q, w, h):
    k = q['en'], w, h
    if k not in _c:
        if len(_c) > 5: _c.pop(next(iter(_c)))
        z = h / 1080; a, s = surface(w, h); c = s.getCanvas()
        if CAPTIONS.get('plate'):      # a soft strip of colour behind both lines, for pale pictures
            L_ = max(min(1660, font(CAPTIONS[n][0], CAPTIONS[n][2], CAPTIONS[n][1]).measureText(q[n])) for n in ('en', 'zh')) * z; p_ = skia.Paint(AntiAlias=True, Color=hexc(*CAPTIONS['plate'])); p_.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 9 * z)); c.drawRoundRect(skia.Rect(w / 2 - L_ / 2 - 40 * z, (CAPTIONS['en'][3] - CAPTIONS['en'][2] - 6) * z, w / 2 + L_ / 2 + 40 * z, (CAPTIONS['zh'][3] + 20) * z), 20 * z, 20 * z, p_)
        for tx, st in ((q['en'], CAPTIONS['en']), (q['zh'], CAPTIONS['zh'])):
            n, wt, size, y, col = st; size *= z; L = font(n, size, wt).measureText(tx); size *= min(1, 1660 * z / max(L, 1)); f = font(n, size, wt)
            if CAPTIONS.get('shade'): [text(c, tx, w / 2, y * z, f, skia.Color(0, 0, 0, int(255 * CAPTIONS['shade'])), blur=b * z) for b in (26, 26, 14)]
            if CAPTIONS.get('shadow', 1): text(c, tx, w / 2, y * z + 1.5 * z, f, skia.Color(0, 0, 0, 235), blur=2.2 * z); text(c, tx, w / 2, y * z, f, skia.Color(0, 0, 0, 200), blur=9 * z)
            elif CAPTIONS.get('halo'): [text(c, tx, w / 2, y * z, f, hexc(CAPTIONS['halo'], .9), blur=b * z) for b in (3, 8, 8, 16)]
            text(c, tx, w / 2, y * z, f, col)
        s.flushAndSubmit(); y0 = int(h * .8); b = a[y0:].astype('f4'); _c[k] = y0, b[..., :3], 1 - b[..., 3:] / 255
    return _c[k]
def captions(im, t):
    """Burn the captions of the moment t into an RGB picture."""
    for l in at(t).lines:
        for q in l['caps']:
            if q['start'] < t < q['end']: a = min((t - q['start']) / .1, (q['end'] - t) / .1, 1.); y0, col, keep = caption(q, im.shape[1], im.shape[0]); p = im[y0:].astype('f4'); im[y0:] = np.clip(p * (1 - (1 - keep) * a) + col * a + .5, 0, 255)
    return im
