"""Drawing toolkit for the film: fonts, colours, easing, text, keyboard, staff, waveforms and captions (Skia)."""
import json
import math
import os

import numpy as np
import skia

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(HERE, "build")
FONTDIR = os.path.join(B, "fonts")


# ------------------------------------------------------------------ colour
def _oklch(L, C, hdeg):
    h = math.radians(hdeg)
    a, b = C * math.cos(h), C * math.sin(h)
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    rgb = (4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s,
           -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s,
           -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s)
    out = []
    for v in rgb:
        v = min(max(v, 0.0), 1.0)
        v = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
        out.append(int(round(v * 255)))
    return tuple(out)


COF = [0, 7, 2, 9, 4, 11, 6, 1, 8, 3, 10, 5]           # pitch classes around the circle of fifths
PC_RGB = {}
for _i, _pc in enumerate(COF):
    PC_RGB[_pc] = _oklch(0.78, 0.165, 75 + _i * 30)    # C is gold; each fifth turns the hue by 30 degrees
NAMES_SHARP = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"]
NAMES_FLAT = ["C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B"]

BG0 = (30, 16, 11)           # deep walnut shadow
BG1 = (78, 42, 26)           # lamplit rosewood
INK = (246, 236, 216)        # warm ivory
GOLD = (240, 200, 128)       # brass
DIM = (196, 174, 146)        # parchment
FAINT = (124, 98, 76)        # wood shade
PAPER = (240, 228, 202)      # cream card for notation
SEPIA = (52, 34, 24)         # engraving ink
FELT = (150, 28, 44)
KEY_WHITE = (242, 232, 212)  # ivory key face
KEY_BLACK = (28, 20, 18)     # ebony key body
KEY_DIM = (126, 112, 96)     # a white key greyed out on purpose
RED = (236, 120, 104)
BLUE = (120, 176, 236)
GREEN = (134, 206, 160)
AMBER = (240, 180, 90)


def pc_rgb(m):
    return PC_RGB[int(round(m)) % 12]


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def C4f(rgb, a=1.0):
    return skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, max(0.0, min(1.0, a)))


def paint(rgb=INK, a=1.0, stroke=None, blur=None, cap=None, aa=True):
    p = skia.Paint(AntiAlias=aa)
    p.setColor4f(C4f(rgb, a))
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        if stroke < 4.0:
            stroke = stroke * 1.3 + 0.35      # no hairlines: fine strokes read at a distance
        p.setStrokeWidth(stroke)
        p.setStrokeCap(cap or skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


# ------------------------------------------------------------------ time helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ramp(t, a, b):
    if b <= a:
        return 1.0 if t >= a else 0.0
    return smooth((t - a) / (b - a))


def vis(t, t0, t1=1e9, fin=0.35, fout=0.35):
    """1 inside [t0, t1], easing in before t0... no: fades in over [t0, t0+fin] and out over [t1-fout, t1]."""
    return ramp(t, t0, t0 + fin) * (1 - ramp(t, t1 - fout, t1))


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ fonts
def _tag(s):
    return (ord(s[0]) << 24) | (ord(s[1]) << 16) | (ord(s[2]) << 8) | ord(s[3])


_TF, _FONT, _KEY = {}, {}, {}
FILES = {"serif": "Fraunces.ttf", "serif-i": "Fraunces-Italic.ttf", "ui": "Inter.ttf", "zh-ui": "NotoSansSC.ttf",
         "zh-serif": "NotoSerifSC.ttf", "music": "Bravura.otf"}
# On-screen labels are set in the film's serifs (Fraunces, Noto Serif SC); only the captions use the sans faces.
LABEL_FACE = {"sans": "serif", "zh": "zh-serif"}


def font(name="sans", size=32, wght=400, **axes):
    if name in LABEL_FACE:
        name = LABEL_FACE[name]
        size = max(size * 1.06, 21.0)
        axes.setdefault("soft", 100)
    key = (name, round(size, 2), wght, tuple(sorted(axes.items())))
    if key in _FONT:
        return _FONT[key]
    if name not in _TF:
        _TF[name] = skia.Typeface.MakeFromFile(os.path.join(FONTDIR, FILES[name]))
    tf = _TF[name]
    if name != "music":
        VP = skia.FontArguments.VariationPosition
        coords = [VP.Coordinate(_tag("wght"), float(wght))]
        if name in ("serif", "serif-i"):
            coords.append(VP.Coordinate(_tag("opsz"), float(min(144, max(9, axes.get("opsz", size * 0.75))))))
            coords.append(VP.Coordinate(_tag("SOFT"), float(axes.get("soft", 50))))
            coords.append(VP.Coordinate(_tag("WONK"), float(axes.get("wonk", 0))))
        elif name == "ui":
            coords.append(VP.Coordinate(_tag("opsz"), float(min(32, max(14, size)))))
        fa = skia.FontArguments()
        fa.setVariationDesignPosition(VP(VP.Coordinates(coords)))
        tf = tf.makeClone(fa)
    f = skia.Font(tf, size)
    _KEY[id(f)] = key
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kSubpixelAntiAlias if name != "music" else skia.Font.Edging.kAntiAlias)
    f.setHinting(skia.FontHinting.kNone)
    _FONT[key] = f
    return f


def has_cjk(s):
    return any(0x2E80 <= ord(ch) <= 0x9FFF or 0xFF00 <= ord(ch) <= 0xFFEF or 0x3000 <= ord(ch) <= 0x303F for ch in s)


_RUNS = {}


def runs(s, f):
    """Split s into (text, font) runs: Chinese strings use the matching Noto CJK face throughout, and any other
    character the Latin face lacks (for example the sharp and flat signs, or arrows) falls back to it."""
    key = (id(f), s)
    if key in _RUNS:
        return _RUNS[key]
    k = _KEY.get(id(f))
    out = [(s, f)]
    if k and k[0] in ("ui", "serif", "serif-i"):
        fb = font("zh-ui" if k[0] == "ui" else "zh-serif", k[1] * (0.95 if has_cjk(s) else 1.0), min(k[2], 900))
        if has_cjk(s):
            out = [(s, fb)]
        else:
            gl = f.textToGlyphs(s)
            if any(g == 0 for g in gl):
                out = []
                last = font("ui", k[1], min(k[2], 900))       # Inter covers what the CJK faces lack (e.g. superscripts)
                for ch, g in zip(s, gl):
                    ff = f if g != 0 else fb if fb.textToGlyphs(ch)[0] != 0 else last
                    if out and out[-1][1] is ff:
                        out[-1] = (out[-1][0] + ch, ff)
                    else:
                        out.append((ch, ff))
    out2 = []
    for t_, ff in out:
        tight = ff is not f and not has_cjk(s) and all(ch in "\u266d\u266e\u266f" for ch in t_)
        out2.append((t_, ff, 0.22 * ff.getSize() if tight else 0.0))
    _RUNS[key] = out2
    return out2


def width(s, f):
    return sum(ff.measureText(t) - 2 * k for t, ff, k in runs(s, f))


PAPERS = []          # cards on screen this frame: (rect, alpha); film.frame clears it


def deep(rgb):
    """A pitch colour deep enough to read on cream paper."""
    return mix(rgb, (70, 34, 20), 0.42)


def on_paper(rgb, x, y):
    if not PAPERS:
        return rgb
    for r, pa in PAPERS:
        if pa > 0.5 and r.contains(x, y):
            lum = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
            if lum > 150:
                return SEPIA if max(rgb) - min(rgb) < 60 else deep(rgb)
    return rgb


def text(c, s, x, y, f, rgb=INK, a=1.0, align="left", shadow=0.0, glow=None):
    if a <= 0.003 or not s:
        return 0
    rs = runs(s, f)
    w = sum(ff.measureText(t) - 2 * k for t, ff, k in rs)
    if align == "center":
        x -= w / 2
    elif align == "right":
        x -= w
    if PAPERS:
        rgb2 = on_paper(rgb, x + w / 2, y - f.getSize() * 0.35)
        if rgb2 is not rgb:
            rgb, glow, shadow = rgb2, None, 0.0
    lum = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
    halo = lum > 110 and f.getSize() < 80 and _KEY.get(id(f), ("",))[0] != "music"
    for t, ff, k in rs:
        x -= k
        blob = skia.TextBlob.MakeFromString(t, ff)
        if blob is not None:
            if halo:
                # a soft dark halo, so light words read on the wood from a sofa
                c.drawTextBlob(blob, x, y + 1, paint((18, 9, 5), a * 0.8, blur=max(2.5, ff.getSize() * 0.16)))
            if shadow:
                c.drawTextBlob(blob, x, y + 2, paint((0, 0, 0), a * shadow, blur=4))
            if glow:
                c.drawTextBlob(blob, x, y, paint(glow[0], a * glow[1], blur=glow[2]))
            c.drawTextBlob(blob, x, y, paint(rgb, a))
        x += ff.measureText(t) - k
    return w


def glyph(c, ch, x, y, size, rgb=INK, a=1.0, align="left"):
    return text(c, ch, x, y, font("music", size), rgb, a, align)


# ------------------------------------------------------------------ background: inside the piano, by lamplight
TEXDIR = os.path.join(B, "dl", "tex")
_BG = {}


def _tex(name):
    import cv2
    im = cv2.imread(os.path.join(TEXDIR, name + ".jpg"), cv2.IMREAD_COLOR)
    if im is None:
        raise SystemExit(f"missing texture {name}: run python assets.py")
    return im.astype(np.float32) / 255.0          # BGR


def wood_ground(w, h, seed=5, lamp=(0.5, 0.36)):
    """Rosewood lit by one warm lamp: the film's ground, as a BGR float array (0..1)."""
    import cv2
    t = _tex("rosewood_veneer1")
    t = cv2.rotate(t, cv2.ROTATE_90_CLOCKWISE)        # grain runs across the frame, like a piano's lid
    s = max(w / t.shape[1], h / t.shape[0]) * 1.08
    t = cv2.resize(t, (int(t.shape[1] * s) + 1, int(t.shape[0] * s) + 1), interpolation=cv2.INTER_AREA)
    oy, ox = (t.shape[0] - h) // 2, (t.shape[1] - w) // 2
    t = t[oy:oy + h, ox:ox + w]
    t = cv2.GaussianBlur(t, (0, 0), 4.5)              # well out of focus, so drawings and words sit in front of it
    lin = t ** 2.2
    lin = lin / lin.reshape(-1, 3).mean(0)
    lin = 1.0 + 0.26 * (lin - 1.0)                     # a calm figure that never fights the text
    lin = lin * np.array([0.016, 0.036, 0.105])        # rosewood, warm and deep
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / w, yy / h
    lx, ly = lamp
    pool = np.exp(-(((u - lx) / 0.34) ** 2 + ((v - ly) / 0.42) ** 2))
    light = 0.30 + 2.1 * pool
    # lacquer sheen: a soft diagonal reflection of the lamp
    d = (u * 0.8 + v * 0.55) - 0.62
    sheen = 0.035 * np.exp(-(d / 0.06) ** 2) * (0.4 + 0.6 * pool)
    out = lin * light[..., None] + sheen[..., None] * np.array([0.20, 0.30, 0.42])
    # golden strings out of focus across the top: the inside of the instrument
    strings = np.zeros((h, w), np.float32)
    rng = np.random.default_rng(seed)
    x = -0.32 * w
    while x < 1.05 * w:                                 # trichords, as in the treble of a grand
        for j in range(3):
            xx0 = x + j * 6
            cv2.line(strings, (int(xx0), -10), (int(xx0 + 0.48 * w), int(h * 0.46)), 1.0, 1, cv2.LINE_AA)
        x += 74 + rng.uniform(-4, 4)
    fade = np.clip(1.0 - v / 0.46, 0, 1) ** 1.2
    shadow = cv2.GaussianBlur(np.roll(np.roll(strings, 9, 0), 4, 1), (0, 0), 4.0) * fade
    out *= (1 - 0.55 * np.clip(shadow * 2.2, 0, 1))[..., None]
    soft = cv2.GaussianBlur(strings, (0, 0), 1.1)
    glint = 0.25 + 1.6 * np.exp(-(((u - 0.56) / 0.16) ** 2 + ((v - 0.2) / 0.16) ** 2))   # where the lamp catches them
    out += (soft * fade * 0.55 * glint)[..., None] * np.array([0.10, 0.36, 0.70])
    # vignette, into warm shadow rather than black
    vig = np.clip(1.0 - 0.9 * ((u - 0.5) ** 2 * 1.7 + (v - 0.42) ** 2 * 2.0), 0.25, 1.0)
    out *= vig[..., None]
    out = np.clip(out, 0, 1) ** (1 / 2.2)
    g = rng.standard_normal((h, w)).astype(np.float32) * (1.6 / 255)
    return np.clip(out + g[..., None], 0, 1)


def _as_image(bgr):
    a = np.empty(bgr.shape[:2] + (4,), np.uint8)
    a[..., :3] = np.clip(bgr * 255 + 0.5, 0, 255).astype(np.uint8)
    a[..., 3] = 255
    return skia.Image.fromarray(a, colorType=skia.kBGRA_8888_ColorType, alphaType=skia.kPremul_AlphaType)


def background(c, t=0.0, w=W, h=H):
    key = (w, h)
    if key not in _BG:
        _BG[key] = _as_image(wood_ground(w, h))
    c.drawImage(_BG[key], 0, 0)


def note_light(c, sounding, a=1.0, y=470.0):
    """Light from the notes: each sounding note casts a soft pool of its colour onto the wood.
    sounding: list of (midi, strength 0..1)."""
    if a <= 0.003 or not sounding:
        return
    p = skia.Paint()
    p.setBlendMode(skia.BlendMode.kPlus)
    tot = sum(k for _, k in sounding)
    norm = 1.0 / max(1.0, tot / 1.6) ** 0.75          # a big chord colours the room, it does not blind it
    for m, k in sounding:
        k *= norm
        if k <= 0.01:
            continue
        x = 160 + (m - 36) / 48 * 1600
        x = min(max(x, 120), W - 120)
        rgb = pc_rgb(m)
        al = int(255 * min(1.0, 0.46 * k * a))
        p.setShader(skia.GradientShader.MakeRadial(
            (x, y), 560, [skia.Color(*rgb, al), skia.Color(*rgb, al // 3), skia.Color(*rgb, 0)], [0.0, 0.45, 1.0]))
        c.drawRect(skia.Rect(0, 0, W, H), p)


def paper(c, x, y, w, h, a=1.0, r=10):
    """A cream card on the wood: where notation is engraved."""
    if a <= 0.003:
        return
    rect = skia.Rect.MakeXYWH(x, y, w, h)
    c.drawRoundRect(rect.makeOffset(0, 10), r, r, paint((0, 0, 0), a * 0.55, blur=18))
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(x, y), (x + w * 0.3, y + h)],
                                               [skia.Color(*PAPER), skia.Color(226, 210, 180)]))
    p.setAlphaf(a)
    c.drawRoundRect(rect, r, r, p)
    c.drawRoundRect(rect.makeInset(5, 5), r - 3, r - 3, paint((180, 150, 110), a * 0.45, stroke=1.2))


def caption_shade(c, a=1.0):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeLinear(
        [(0, H - 150), (0, H)], [skia.Color(0, 0, 0, 0), skia.Color(12, 6, 4, int(130 * a))]))
    c.drawRect(skia.Rect(0, H - 150, W, H), p)


# ------------------------------------------------------------------ captions
CAP_EN = dict(name="ui", size=34, wght=500)
CAP_ZH = dict(name="zh-ui", size=31, wght=500)
CAP_MAX = 1640


def caption_fonts(en, zh):
    se, sz = 34, 31
    while se > 28 and (width(en, font("ui", se, 500)) > CAP_MAX or width(zh, font("zh-ui", sz, 500)) > CAP_MAX):
        se -= 1
        sz -= 1
    return font("ui", se, 500), font("zh-ui", sz, 500)


_CAP = {}


def _caption_image(cue):
    key = (cue["en"], cue["zh"])
    if key in _CAP:
        return _CAP[key]
    fe, fz = caption_fonts(cue["en"], cue["zh"])
    surf = skia.Surface(W, 140)
    cc = surf.getCanvas()
    cc.clear(skia.ColorTRANSPARENT)
    yz = 140 - 50
    ye = yz - 48
    for s_, f, y, col in ((cue["en"], fe, ye, (246, 240, 230)), (cue["zh"], fz, yz, (236, 205, 142))):
        blob = skia.TextBlob.MakeFromString(s_, f)
        w = f.measureText(s_)
        x = (W - w) / 2
        cc.drawTextBlob(blob, x, y + 2, paint((0, 0, 0), 0.9, blur=5))
        cc.drawTextBlob(blob, x, y + 1, paint((0, 0, 0), 0.6, blur=1.5))
        cc.drawTextBlob(blob, x, y, paint(col, 1.0))
    img = surf.makeImageSnapshot()
    _CAP[key] = img
    return img


def draw_caption(c, cue, a):
    img = _caption_image(cue)
    p = skia.Paint()
    p.setAlphaf(max(0.0, min(1.0, a)))
    c.drawImage(img, 0, H - 140, skia.SamplingOptions(), p)


# ------------------------------------------------------------------ keyboard
def is_black(m):
    return int(m) % 12 in (1, 3, 6, 8, 10)


class Keyboard:
    """A piano keyboard from lo to hi (MIDI). lit: {midi: (rgb, intensity 0..1)}."""

    def __init__(self, x, y, w, lo=36, hi=84, h=None, bh=0.62):
        self.x, self.y, self.w, self.lo, self.hi = x, y, w, lo, hi
        self.whites = [m for m in range(lo, hi + 1) if not is_black(m)]
        self.kw = w / len(self.whites)
        self.h = h if h is not None else self.kw * 3.1
        self.bh = bh
        self.slip = min(self.kw * 0.9, 64.0)     # height of the key slip above the keys

    def rect(self, m):
        m = int(m)
        if not is_black(m):
            i = self.whites.index(m)
            return skia.Rect.MakeXYWH(self.x + i * self.kw, self.y, self.kw, self.h)
        i = self.whites.index(m - 1)
        bw = self.kw * 0.6
        off = {1: -0.1, 3: 0.1, 6: -0.13, 8: 0.0, 10: 0.13}[m % 12]     # black keys sit slightly off-centre, as on a piano
        cx = self.x + (i + 1) * self.kw + off * bw
        return skia.Rect.MakeXYWH(cx - bw / 2, self.y, bw, self.h * self.bh)

    def center(self, m):
        r = self.rect(m)
        return r.centerX(), r.bottom() - (14 if is_black(m) else 22)

    def draw(self, c, lit=None, a=1.0, dim=None, names=False, name_set=None, glow=True, label_rgb=None):
        """Draw from a cached picture of the unlit keyboard, then repaint only the lit keys over it."""
        lit = {m: v for m, v in (lit or {}).items() if self.lo <= m <= self.hi and v[1] > 0.004}
        if a <= 0.003:
            return
        key = (bool(names), frozenset(dim) if dim else None, frozenset(name_set) if name_set else None, label_rgb)
        if not hasattr(self, "_base"):
            self._base = {}
        if key not in self._base:
            pad = int(self.kw * 1.6) + 30
            surf = skia.Surface(int(self.w + 2 * pad), int(self.h + 2 * pad))
            cc = surf.getCanvas()
            cc.clear(skia.ColorTRANSPARENT)
            cc.translate(pad - self.x, pad - self.y)
            self._draw(cc, {}, 1.0, dim, names, name_set, False, label_rgb)
            self._base[key] = (surf.makeImageSnapshot(), pad)
        img, pad = self._base[key]
        p = skia.Paint()
        p.setAlphaf(min(1.0, a))
        c.drawImage(img, self.x - pad, self.y - pad, skia.SamplingOptions(), p)
        if lit:
            if a < 0.999:
                c.saveLayerAlpha(None, int(255 * a))
            self._draw(c, lit, 1.0, dim, names, name_set, glow, label_rgb, only=set(lit))
            if a < 0.999:
                c.restore()

    def _frame(self, c, a):
        """Key slip, felt and cheeks around the keys: drawn once into the cached base."""
        x0, x1, y, h = self.x, self.x + self.w, self.y, self.h
        cw = max(14.0, self.slip)
        # soft shadow of the whole instrument on the wood
        c.drawRoundRect(skia.Rect.MakeLTRB(x0 - cw, y - self.slip, x1 + cw, y + h + 22), 8, 8,
                        paint((0, 0, 0), a * 0.55, blur=16))
        # key slip / fallboard: lacquered dark wood with a brass edge
        slip = skia.Rect.MakeLTRB(x0 - cw, y - self.slip, x1 + cw, y)
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(0, slip.top()), (0, slip.bottom())],
                                                   [skia.Color(58, 30, 20), skia.Color(24, 12, 9)]))
        p.setAlphaf(a)
        c.drawRect(slip, p)
        c.drawLine(slip.left(), slip.top() + 1.5, slip.right(), slip.top() + 1.5, paint((226, 186, 120), a * 0.55, stroke=1.4))
        # red felt where the keys meet the slip
        c.drawRect(skia.Rect.MakeLTRB(x0, y - 6, x1, y + 1), paint(FELT, a))
        c.drawRect(skia.Rect.MakeLTRB(x0, y - 6, x1, y - 4.5), paint((210, 80, 90), a * 0.5))
        # the dark bed the keys sit in (shows between keys) and the key fronts below
        c.drawRect(skia.Rect.MakeLTRB(x0, y, x1, y + h + 9), paint((16, 10, 8), a))
        # cheek blocks
        for xa, xb in ((x0 - cw, x0), (x1, x1 + cw)):
            p2 = skia.Paint(AntiAlias=True)
            p2.setShader(skia.GradientShader.MakeLinear([(xa, 0), (xb, 0)],
                                                        [skia.Color(70, 36, 22), skia.Color(36, 18, 12)]))
            p2.setAlphaf(a)
            c.drawRoundRect(skia.Rect.MakeLTRB(xa, y - self.slip, xb, y + h + 12), 4, 4, p2)

    def _draw(self, c, lit, a, dim, names, name_set, glow, label_rgb, only=None):
        rr = self.kw * 0.08
        if only is not None:
            # repaint lit white keys and every black key that overlaps them, then lit black keys
            redraw_w = {m for m in only if not is_black(m)}
            redraw_b = {m for m in only if is_black(m)} | {m + d for m in redraw_w for d in (-1, 1)
                                                            if self.lo <= m + d <= self.hi and is_black(m + d)}
        else:
            redraw_w = None
            redraw_b = None
            self._frame(c, a)
        # light thrown up onto the key slip by struck keys
        if glow:
            gp = skia.Paint(AntiAlias=True)
            gp.setBlendMode(skia.BlendMode.kPlus)
            for m, (rgb, k) in lit.items():
                if self.lo <= m <= self.hi and k > 0.02:
                    r = self.rect(m)
                    rad = max(70.0, self.kw * 3.0)
                    gp.setShader(skia.GradientShader.MakeRadial(
                        (r.centerX(), self.y), rad, [skia.Color(*rgb, int(220 * k * a)), skia.Color(*rgb, 0)], [0.0, 1.0]))
                    # the light falls on the key slip only; the wood around is lit by note_light
                    c.drawRect(skia.Rect.MakeLTRB(max(self.x, r.centerX() - rad), self.y - self.slip,
                                                  min(self.x + self.w, r.centerX() + rad), self.y), gp)
        # white keys
        for m in self.whites:
            if redraw_w is not None and m not in redraw_w:
                continue
            r = self.rect(m)
            inset = skia.Rect.MakeLTRB(r.left() + 1.0, r.top(), r.right() - 1.0, r.bottom())
            base = KEY_WHITE
            if dim is not None and m in dim:
                base = KEY_DIM
            k = 0.0
            if m in lit:
                rgb, k = lit[m]
                base = mix(base, rgb, 0.96 * k)
            path = skia.Path()
            path.addRoundRect(inset, rr, rr)
            c.drawPath(path, paint(base, a))
            # key front: a darker lip below the face
            front = skia.Rect.MakeLTRB(inset.left(), r.bottom() - 1, inset.right(), r.bottom() + 8)
            c.drawRoundRect(front, rr, rr, paint(mix(base, (90, 70, 56), 0.45), a))
            # shade under the felt, and a soft sheen down the face
            sh = skia.Paint(AntiAlias=True)
            sh.setShader(skia.GradientShader.MakeLinear(
                [(0, r.top()), (0, r.top() + max(18.0, self.h * 0.16))],
                [skia.Color(40, 20, 10, int(120 * a)), skia.Color(0, 0, 0, 0)]))
            c.drawRect(inset, sh)
            c.drawRect(skia.Rect.MakeLTRB(inset.left() + 1, r.top(), inset.left() + 2.5, r.bottom() - 2),
                       paint((255, 255, 255), a * 0.35))
            if k > 0.02:
                c.drawRoundRect(inset.makeInset(2, 2), rr, rr, paint(mix(base, (255, 255, 255), 0.4), a * 0.5 * k, stroke=2))
        # black keys
        for m in range(self.lo, self.hi + 1):
            if not is_black(m) or (redraw_b is not None and m not in redraw_b):
                continue
            r = self.rect(m)
            base = KEY_BLACK
            if m in lit:
                rgb, k = lit[m]
                base = mix(base, rgb, 0.96 * k)
            # shadow on the white keys
            c.drawRoundRect(r.makeOffset(3, 5), rr, rr, paint((0, 0, 0), a * 0.45, blur=4))
            side = mix(base, (255, 240, 220), 0.16)
            path = skia.Path()
            path.addRoundRect(r, rr * 0.8, rr * 0.8)
            c.drawPath(path, paint(side, a))
            top = skia.Rect.MakeLTRB(r.left() + r.width() * 0.14, r.top(), r.right() - r.width() * 0.14,
                                     r.bottom() - max(6.0, r.height() * 0.09))
            c.drawRoundRect(top, rr * 0.6, rr * 0.6, paint(base, a))
            c.drawRect(skia.Rect.MakeLTRB(top.left() + 1, top.bottom() - 2, top.right() - 1, top.bottom()),
                       paint((255, 255, 255), a * 0.12))
        if names:
            f = font("serif", max(13, self.kw * 0.4), 560)
            for m in self.whites:
                if name_set is not None and m not in name_set:
                    continue
                if redraw_w is not None and m not in redraw_w:
                    continue
                r = self.rect(m)
                text(c, NAMES_SHARP[m % 12] + ("" if m % 12 else str(m // 12 - 1)), r.centerX(), r.bottom() - 14, f,
                     label_rgb or (96, 70, 52), a * 0.95, "center")


def lit_from(notes, t, rgb_fn=pc_rgb, hold=0.55, fade=0.3, roles=None):
    """Keys lit by the notes sounding at time t: bright at the attack, settling while held, fading after."""
    lit = {}
    for e in notes:
        if e.get("m") is None:
            continue
        if roles and e.get("role") not in roles:
            continue
        t0, t1 = e["t"], e["t"] + e["d"]
        if t < t0 or t > t1 + fade:
            continue
        k = 1.0 if t < t0 + 0.06 else lerp(1.0, hold, smooth((t - t0 - 0.06) / 0.4))
        if t > t1:
            k *= 1 - (t - t1) / fade
        m = int(round(e["m"]))
        if m not in lit or lit[m][1] < k:
            lit[m] = (rgb_fn(m), k)
    return lit


# ------------------------------------------------------------------ staff (Bravura, SMuFL)
G_CLEF, F_CLEF = "", ""
HEAD_BLACK, HEAD_HALF, HEAD_WHOLE = "", "", ""
SHARP, FLAT, NATURAL, HALF_FLAT = "", "", "", ""
FLAG8_UP, FLAG8_DOWN = "", ""
DOT = ""
REST_Q, REST_8, REST_H = "", "", ""
FERMATA = ""
TS = {str(i): chr(0xE080 + i) for i in range(10)}
LETTER = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}


def dnum(name):
    """Diatonic number of a note name like 'E4' or 'F#4': octave*7 + letter."""
    return int(name[-1]) * 7 + LETTER[name[0]]


class Staff:
    """Treble staff. y0 = y of the top line; gap = staff space."""

    def __init__(self, x, y0, w, gap=22.0, paper=True):
        self.x, self.y0, self.w, self.gap, self.paper = x, y0, w, gap, paper

    def card(self):
        g = self.gap
        return skia.Rect.MakeLTRB(self.x - 1.2 * g, self.y0 - 3.4 * g, self.x + self.w + 1.2 * g, self.y0 + 7.6 * g)

    def ink(self, rgb, x=None, y=None):
        if not self.paper:
            return rgb
        lum = 0.3 * rgb[0] + 0.59 * rgb[1] + 0.11 * rgb[2]
        if lum < 150:
            return rgb
        return SEPIA if max(rgb) - min(rgb) < 60 else deep(rgb)

    def y(self, dn):
        bottom = self.y0 + 4 * self.gap        # E4 line
        return bottom - (dn - 30) * self.gap / 2

    def lines(self, c, a=1.0, x0=None, x1=None, rgb=(170, 178, 196)):
        x0 = self.x if x0 is None else x0
        x1 = self.x + self.w if x1 is None else x1
        if self.paper:
            r = self.card()
            paper(c, r.left(), r.top(), r.width(), r.height(), a)
            PAPERS.append((r, a))
            rgb = (88, 64, 48)
        for i in range(5):
            yy = self.y0 + i * self.gap
            c.drawLine(x0, yy, x1, yy, paint(rgb, a * 0.75, stroke=max(1.2, self.gap * 0.07)))

    def clef(self, c, x, a=1.0, rgb=INK):
        rgb = self.ink(rgb)
        glyph(c, G_CLEF, x, self.y(32), self.gap * 4, rgb, a)

    def barline(self, c, x, a=1.0, rgb=(170, 178, 196), final=False):
        rgb = self.ink(rgb)
        c.drawLine(x, self.y0, x, self.y0 + 4 * self.gap, paint(rgb, a * 0.8, stroke=max(1.4, self.gap * 0.08)))
        if final:
            c.drawRect(skia.Rect.MakeLTRB(x + self.gap * 0.35, self.y0, x + self.gap * 0.75, self.y0 + 4 * self.gap),
                       paint(rgb, a * 0.8))

    def timesig(self, c, x, top="4", bot="4", a=1.0, rgb=INK):
        size = self.gap * 4
        rgb = self.ink(rgb)
        glyph(c, TS[top], x, self.y(36), size, rgb, a)
        glyph(c, TS[bot], x, self.y(32), size, rgb, a)

    def ledgers(self, c, x, dn, a=1.0, rgb=(170, 178, 196)):
        rgb = self.ink(rgb)
        hw = self.gap * 0.85
        for d in range(28, dn - 1, -2) if dn <= 28 else ():
            c.drawLine(x - hw * 0.25, self.y(d), x + hw * 1.45, self.y(d), paint(rgb, a * 0.8, stroke=max(1.2, self.gap * 0.08)))
        for d in range(40, dn + 1, 2) if dn >= 40 else ():
            c.drawLine(x - hw * 0.25, self.y(d), x + hw * 1.45, self.y(d), paint(rgb, a * 0.8, stroke=max(1.2, self.gap * 0.08)))

    def note(self, c, x, dn, kind="quarter", rgb=INK, a=1.0, acc=None, stem=None, dot=False, glow=0.0):
        """Draw a note with its head's left edge at x. kind: whole, half, quarter, eighth."""
        g = self.gap
        yy = self.y(dn)
        rgb = self.ink(rgb)
        self.ledgers(c, x, dn, a)
        head = {"whole": HEAD_WHOLE, "half": HEAD_HALF}.get(kind, HEAD_BLACK)
        size = g * 4
        if glow > 0:
            c.drawCircle(x + g * 0.6, yy, g * 1.3, paint(rgb, a * glow * 0.6, blur=g * 0.9))
        glyph(c, head, x, yy, size, rgb, a)
        if acc:
            glyph(c, acc, x - g * 1.25, yy, size, rgb, a)
        if dot:
            dy = 0 if dn % 2 == 1 else -g / 2
            glyph(c, DOT, x + g * 1.55, yy + dy, size, rgb, a)
        if kind == "whole":
            return
        up = stem if stem is not None else dn < 34
        hw = g * 1.18
        sw = max(1.4, g * 0.11)
        if up:
            sx = x + hw - sw / 2
            c.drawLine(sx, yy - g * 0.15, sx, yy - g * 3.4, paint(rgb, a, stroke=sw, cap=skia.Paint.kButt_Cap))
            if kind == "eighth":
                glyph(c, FLAG8_UP, sx - sw / 2, yy - g * 3.4, size, rgb, a)
        else:
            sx = x + sw / 2
            c.drawLine(sx, yy + g * 0.15, sx, yy + g * 3.4, paint(rgb, a, stroke=sw, cap=skia.Paint.kButt_Cap))
            if kind == "eighth":
                glyph(c, FLAG8_DOWN, sx - sw / 2, yy + g * 3.4, size, rgb, a)


# ------------------------------------------------------------------ misc shapes
def rrect(c, x, y, w, h, r, rgb, a=1.0, stroke=None):
    path = skia.Path()
    path.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    c.drawPath(path, paint(rgb, a, stroke=stroke))


def polyline(c, pts, rgb, a=1.0, width=2.0, blur=None):
    if len(pts) < 2:
        return
    path = skia.Path()
    path.moveTo(*pts[0])
    for p in pts[1:]:
        path.lineTo(*p)
    c.drawPath(path, paint(rgb, a, stroke=width, blur=blur))


def arrow(c, x0, y0, x1, y1, rgb, a=1.0, width=3.0, head=12, curve=0.0):
    path = skia.Path()
    path.moveTo(x0, y0)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) + 1e-9
    nx, ny = -dy / L, dx / L
    cx, cy = mx + nx * curve * L, my + ny * curve * L
    path.quadTo(cx, cy, x1, y1)
    c.drawPath(path, paint(rgb, a, stroke=width))
    ang = math.atan2(y1 - cy, x1 - cx)
    p2 = skia.Path()
    p2.moveTo(x1, y1)
    p2.lineTo(x1 - head * math.cos(ang - 0.45), y1 - head * math.sin(ang - 0.45))
    p2.lineTo(x1 - head * math.cos(ang + 0.45), y1 - head * math.sin(ang + 0.45))
    p2.close()
    c.drawPath(p2, paint(rgb, a))
