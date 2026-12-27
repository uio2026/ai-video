"""The record sleeves, one for each track, with their title cards, and the small drawings that several scenes share."""
from look import *
SL = {      # inks, in the manner of each age
 'cold': dict(bg='0e0c0a', ink='efe6d2', a='efe6d2', b='d8a957', c='7d7263', cap='efe6d2', cap2='e0b25a'),
 'title': dict(bg='ece3cd', ink='1b1a18', a='e2452b', b='1f5aa6', c='f0b429', cap='1b1a18', cap2='b5331c'),
 'air': dict(bg='ece3cd', ink='1b1a18', a='e2452b', b='1f5aa6', c='f0b429', cap='1b1a18', cap2='b5331c', no='1', en='Air', zh='空气', years='since the beginning', face=lambda z: JOST(z, 700)),
 'line': dict(bg='1f5aa6', ink='f6eedb', a='ffcf3f', b='ff7a59', c='9ad8ee', cap='f6eedb', cap2='ffd75e', no='1', en='Air', zh='空气', years='', face=lambda z: JOST(z, 700)),
 'soot': dict(bg='15110e', ink='efe6d2', a='b9c7d1', b='d8a957', c='7d7263', cap='efe6d2', cap2='e0b25a', no='2', en='Soot', zh='烟灰', years='1857 – 1878', face=lambda z: font('Playfair', z, wght=700)),
 'horn': dict(bg='5b1322', ink='f3e3c3', a='e0a83c', b='d9452f', c='2b0a10', cap='f3e3c3', cap2='f0bd55', no='3', en='Breath', zh='一口气', years='1888 – 1925', face=lambda z: font('Abril', z)),
 'wire': dict(bg='10233f', ink='f2e6cb', a='dda94a', b='3fa7a3', c='e8654a', cap='f2e6cb', cap2='e6b658', no='4', en='Wire', zh='电线', years='1915 – 1954', face=lambda z: font('Limelight', z)),
 'tape': dict(bg='1a6a95', ink='fdf6e6', a='0d1a22', b='f0693a', c='8fcbe0', cap='fdf6e6', cap2='ffd26b', no='5', en='tape', zh='磁带', years='1928 – 1963', face=lambda z: font('LeagueGothic', z * 1.25)),
 'mono': dict(bg='c9c6bf', ink='2a2927', a='4a4844', b='77746d', c='e8e5dd', cap='2a2927', cap2='4a4844', no='6', en='Two Ears', zh='两只耳朵', years='1931 – 1989', face=lambda z: font('Shrikhand', z)),
 'two': dict(bg='f47a20', ink='2b0d3a', a='ff3d7f', b='5b2a9d', c='ffd84a', cap='2b0d3a', cap2='6a1450', no='6', en='Two Ears', zh='两只耳朵', years='1931 – 1989', face=lambda z: font('Shrikhand', z)),
 'numbers': dict(bg='f5c518', ink='141414', a='ffffff', b='d92b2b', c='1f5aa6', cap='141414', cap2='8a1f1f', no='1', en='Numbers', zh='数字', years='1937 –', face=lambda z: font('SpaceMono', z * .82)),
 'disc': dict(bg='14151b', ink='e9ebf2', a='8fe9df', b='ff9ed2', c='c3b5ff', cap='e9ebf2', cap2='a9e6de', no='2', en='Pits', zh='小坑', years='1979 – 1982', face=lambda z: font('Unbounded', z * .8, wght=600)),
 'sing': dict(bg='0b464e', ink='fbe9d2', a='ff7d5c', b='ffc857', c='2fb5a8', cap='fbe9d2', cap2='ffc857', no='3', en='No Mouth', zh='没有嘴', years='1951 – 1998', face=lambda z: font('Righteous', z)),
 'less': dict(bg='b9dc3a', ink='101010', a='101010', b='ffffff', c='ff4f9a', cap='101010', cap2='2e3310', no='4', en='Less', zh='更少', years='1987 –', face=lambda z: SANS(z, 800, 112)),
 'dark': dict(bg='0b0a0e', ink='f1e6d0', a='e03a2f', b='f3c86a', c='6a6f8a', cap='f1e6d0', cap2='f3c86a', no='5', en='The Dark Room', zh='黑屋子', years='1927 –', face=lambda z: font('Limelight', z * .9)),
 'tools': dict(bg='1a1d23', ink='dfe4ea', a='59c3a4', b='f2a541', c='6c9bf5', cap='dfe4ea', cap2='f2b865', no='6', en='Tools', zh='工具', years='now', face=lambda z: MONO(z * .86, 700)),
}
SL['flip'] = SL['two']; SL['back'] = SL['cold']; SL['end'] = SL['title']
SIDE2 = ('numbers', 'disc', 'sing', 'less', 'dark', 'tools', 'back', 'end')

def badge(c, x, y, tx, ink, bg, a=1., z=1.):
    c.save(); c.translate(x, y); c.scale(z, z); f = SANS(24, 800, 118); w = width(tx, f, 3) + 44; c.drawRoundRect(skia.Rect.MakeXYWH(-w, -24, w, 48), 24, 24, fill(bg, a)); c.drawRoundRect(skia.Rect.MakeXYWH(-w, -24, w, 48), 24, 24, line(ink, 3, a)); text(c, tx, -w / 2, 9, f, ink, .5, 3, a); c.restore()
def head(c, S, side, kind, u=1.):
    """What stands in the corner of every sleeve: the side, the track, and how many channels there are."""
    if not S.get('no'): return
    if u > 0: f = S['face'](40); w = text(c, f"{'SIDE ONE' if side == 1 else 'SIDE TWO'}  {S['no']}", 96, 84, SANS(22, 700, 110), S['ink'], 0, 2, u * .8); w = text(c, S['en'], 96 + w + 26, 87, f, S['ink'], 0, 0, u) + 96 + w + 26; text(c, S['zh'], w + 18, 85, HAN(25, 500), S['ink'], 0, 1, u * .85)
    badge(c, 1824, 76, kind, S['ink'], S['bg'], .9)
def titled(c, S, t, lead=3.):
    """The big title of a track on its sleeve, which then goes up into the corner."""
    if t > lead + .3 or not S.get('no'): return 1.
    u = ss(lead - .75, lead - .05, t); z = lerp(250, 40, u); a = ss(.15, .5, t); f = S['face'](z); L = width(S['en'], S['face'](250)); z = z * min(1, 1500 / L * lerp(1, L / 1500 if L > 1500 else 1, u)); f = S['face'](z); y = lerp(610, 87, u); x = 96 + u * (width(f"SIDE ONE  {S['no']}", SANS(22, 700, 110), 2) + 26); k = out((t - .15) / .6)
    text(c, S['en'], x, y + (1 - k) * 60, f, S['ink'], 0, 0, a)
    q = 1 - ss(lead - 1., lead - .6, t); text(c, S['no'], 100, 330, S['face'](120), S['a'] if S['a'] != S['ink'] else S['b'], 0, 0, a * q); text(c, S['zh'], 104, 720, HAN(64, 700), S['ink'], 0, 10, ss(.5, .9, t) * q); text(c, S['years'], 104, 790, SANS(34, 600, 100), S['ink'], 0, 2, ss(.7, 1.1, t) * q * .85); return u

# ---------------------------------------------------------------- one record in the crate falls forward, and there is the next
def crate(c, im, u):
    """The old sleeve im, tipping over towards us; u from 0 to 1."""
    th = u * math.pi / 2 * 1.02; D = 2300.; f = D / max(D - H * math.sin(th), 200); y = H - H * math.cos(th) * f; hw = W / 2 * f; m = skia.Matrix(); m.setPolyToPoly([skia.Point(0, 0), skia.Point(W, 0), skia.Point(W, H), skia.Point(0, H)], [skia.Point(W / 2 - hw, y), skia.Point(W / 2 + hw, y), skia.Point(W, H), skia.Point(0, H)])
    c.save(); c.concat(m); c.drawImage(im, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear)); c.drawRect(skia.Rect.MakeWH(W, H), fill('000000', .35 * math.sin(th))); c.drawRect(skia.Rect.MakeWH(W, H), line('ffffff', 5, .25)); c.restore()

# ---------------------------------------------------------------- small drawings; x, y is the middle unless it says otherwise
def horn(c, x, y, z, col, rim, t=0., amp=0., flip=1, elbow=True):
    """A flower horn that opens to the right; it swells with the sound."""
    c.save(); c.translate(x, y); c.scale(z * flip, z); g = 1 + .035 * amp
    P = [(-150, 74), (-60, 36), (30, -4), (96, -70 * g), (150 * g, -158 * g)]; Q = [(206 * g, 82 * g), (110, 50 * g), (30, 34), (-54, 58), (-144, 96)]; c.drawPath(smooth(P + Q, True), fill(col)); c.save(); c.translate(178 * g, -38); c.rotate(-13); c.scale(g, g); c.drawOval(skia.Rect.MakeXYWH(-38, -124, 76, 248), fill(rim)); c.drawOval(skia.Rect.MakeXYWH(-27, -108, 54, 216), fill('000000', .42)); c.restore()
    if elbow: c.drawPath(smooth([(-140, 84), (-196, 104), (-206, 158)]), line(col, 24))
    c.restore()
def phonograph(c, x, y, z, S, t, amp=0., wax='c9a56b', wood='7a3b1d'):
    """A cylinder machine with its horn."""
    c.save(); c.translate(x, y); c.scale(z, z); rect(c, -210, 40, 420, 130, wood, 10); rect(c, -230, 162, 460, 26, mix(wood, '000000', .3), 8); rect(c, -190, 62, 380, 6, S['a'], a=.7); text(c, '1906', 0, 128, font('Abril', 34), S['a'], .5, 3)
    rect(c, -110, -26, 220, 60, wax, 8); [c.drawLine(-104 + 9 * i + (t * 30) % 9, -26, -104 + 9 * i + (t * 30) % 9, 34, line(mix(wax, '000000', .35), 1.6, .6)) for i in range(23)]; rect(c, -150, -8, 40, 22, 'd5d9dc', 4); rect(c, 110, -8, 50, 22, 'd5d9dc', 4)
    a = t * 5; c.drawLine(-190, 104, -190 - 46, 104, line('d5d9dc', 9)); c.drawLine(-236, 104, -236 + 34 * math.cos(a) * .4, 104 + 40 * math.sin(a), line('d5d9dc', 9)); rect(c, -16, -62, 32, 40, 'd5d9dc', 6); c.restore(); horn(c, x + 190 * z, y - 214 * z, 1.05 * z, S['a'], mix(S['a'], 'ffffff', .35), t, amp)
def mic(c, x, y, z, col, dark, amp=0.):
    """A ring-and-spring microphone of the thirties."""
    c.save(); c.translate(x, y); c.scale(z, z); c.drawLine(0, 120, 0, 330, line(col, 16)); rect(c, -90, 322, 180, 24, col, 12); ring(c, 0, 0, 122, col, 16); [c.drawLine(74 * math.cos(q), 74 * math.sin(q), 116 * math.cos(q), 116 * math.sin(q), line(col, 6)) for q in (.785, 2.356, 3.927, 5.498)]; disc(c, 0, 0, 80 + 3 * amp, col); disc(c, 0, 0, 66 + 3 * amp, dark); [c.drawLine(-52, d, 52, d, line(col, 5, .8)) for d in range(-36, 37, 18)]; c.restore()
def valve(c, x, y, z, col, glow, a=1.):
    """A vacuum tube; glow 0..1."""
    c.save(); c.translate(x, y); c.scale(z, z)
    if glow: p = fill('ff9a3c', .55 * glow); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 34)); c.drawOval(skia.Rect.MakeXYWH(-70, -110, 140, 200), p)
    c.drawPath(smooth([(-46, 92), (-58, 10), (-52, -70), (0, -118), (52, -70), (58, 10), (46, 92)]), line(col, 6, a)); rect(c, -50, 92, 100, 46, col, 6, a); [c.drawLine(d, 138, d, 162, line(col, 6, a)) for d in (-30, -10, 10, 30)]; rect(c, -26, -30, 52, 70, col, 4, a * .45); c.drawPath(smooth([(-12, 60), (-8, -48), (0, -62), (8, -48), (12, 60)]), line('ffb35c' if glow else col, 5, a)); c.restore()
def cone(c, x, y, z, push, S, labels=0., wave=None):
    """A loudspeaker cut in half, facing right: magnet, coil and paper cone; push moves the coil (in pixels at z = 1)."""
    c.save(); c.translate(x, y); c.scale(z, z); m = S['c']; g = S['ink']
    c.drawPath(poly([(-40, -190), (150, -270), (150, -246), (-10, -168), (-10, -110), (-40, -110)], True), fill(g, .55)); c.drawPath(poly([(-40, 190), (150, 270), (150, 246), (-10, 168), (-10, 110), (-40, 110)], True), fill(g, .55))
    rect(c, -190, -110, 150, 220, m, 4); rect(c, -40, -110, 34, 76, mix(m, '000000', .25)); rect(c, -40, 34, 34, 76, mix(m, '000000', .25)); rect(c, -60, -24, 60, 48, mix(m, '000000', .25)); text(c, 'N', -30, 10, SANS(28, 800), S['ink']); [text(c, 'S', -23, y_, SANS(28, 800), S['ink']) for y_ in (-62, 82)]; p = push
    c.drawPath(poly([(-44 + p, -29), (20 + p, -29), (20 + p, 29), (-44 + p, 29)]), line(S['ink'], 4)); [disc(c, -36 + p + 9 * i, s * 29, 5, S['a']) for i in range(6) for s in (-1, 1)]
    for s in (-1, 1): c.drawPath(smooth([(18 + p, s * 29), (62 + p, s * 90), (112 + p * .9, s * 182), (132 + p * .8, s * 228)]), line(S['ink'], 11)); c.drawPath(smooth([(132 + p * .8, s * 228), (150 + p * .3, s * 226), (152, s * 256)]), line(S['a'], 9))
    c.drawPath(smooth([(20 + p, -31), (58 + p, 0), (20 + p, 31)]), line(S['ink'], 9)); c.restore()
def front(c, x, y, w, h, S, big=0., small=0., wood=None):
    """A bookshelf loudspeaker from the front; big and small are how far the cones move."""
    rect(c, x - w / 2, y - h / 2, w, h, wood or S['c'], 10); rect(c, x - w / 2 + 12, y - h / 2 + 12, w - 24, h - 24, mix(wood or S['c'], '000000', .35), 6); r = w * .36
    disc(c, x, y + h * .18, r, '15151a'); ring(c, x, y + h * .18, r, S['ink'], 4, .7); disc(c, x, y + h * .18, r * (.80 + big), '3a3a44'); disc(c, x, y + h * .18, r * (.30 + big * .6), '15151a'); q = w * .15; disc(c, x, y - h * .27, q * 1.3, '15151a'); disc(c, x, y - h * .27, q * (.8 + small), S['ink'], .85)
def reel(c, x, y, r, col, tape, rot, full=.8):
    disc(c, x, y, r * full, tape); [ring(c, x, y, r * full * (.5 + .06 * i), 'ffffff', 1, .10) for i in range(8)]; p = skia.Path(); p.addCircle(x, y, r); p.setFillType(skia.PathFillType.kEvenOdd)
    for i in range(3): a = rot + i * TAU / 3; p.addCircle(x + r * .56 * math.cos(a), y + r * .56 * math.sin(a), r * .27)
    p.addCircle(x, y, r * .09); c.drawPath(p, fill(col)); ring(c, x, y, r * .99, mix(col, '000000', .3), 3)
def tv(c, x, y, w, h, col, screen):
    rect(c, x - w / 2 - 34, y - h / 2 - 34, w + 150, h + 68, col, 26); rect(c, x - w / 2, y - h / 2, w, h, screen, 22); [disc(c, x + w / 2 + 56, y - h / 2 + 50 + 74 * i, 24, mix(col, '000000', .45)) for i in range(2)]; [rect(c, x + w / 2 + 34, y + 20 + 16 * i, 46, 6, mix(col, '000000', .45), 3) for i in range(6)]; [c.drawLine(x + s * 30, y - h / 2 - 34, x + s * 110, y - h / 2 - 104, line(col, 8)) for s in (-1, 1)]
def hand(c, x, y, z, col, u):
    """A hand that goes up; u 0..1."""
    if u <= 0: return
    c.save(); c.translate(x, y + (1 - back(u)) * 200 * z); c.scale(z, z); c.drawLine(0, 60, 0, 400, line(col, 44)); rect(c, -36, -20, 72, 88, col, 26); [c.drawLine(dx, 0, dx * 1.18, -l, line(col, 16)) for dx, l in ((-27, 56), (-9, 74), (9, 72), (27, 52))]; c.drawLine(32, 40, 62, 8, line(col, 17)); c.restore()
def bubble(c, x, y, w, h, bg, tip=(0, 60), a=1.):
    c.drawRoundRect(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), 24, 24, fill(bg, a)); s = 1 if tip[1] > 0 else -1; c.drawPath(poly([(x + tip[0] * .4 - 22, y + s * (h / 2 - 3)), (x + tip[0], y + s * (h / 2 + abs(tip[1]))), (x + tip[0] * .4 + 22, y + s * (h / 2 - 3))], True), fill(bg, a))
def person(c, x, y, z, col, lean=0., hat=None):
    """Somebody, in outline; x, y at the feet."""
    c.save(); c.translate(x, y); c.scale(z, z); c.rotate(lean); c.drawPath(smooth([(-46, 0), (-50, -120), (-62, -230), (-40, -270), (0, -282), (40, -270), (62, -230), (50, -120), (46, 0)], True), fill(col)); disc(c, 0, -330, 42, col)
    if hat == 'top': rect(c, -36, -430, 72, 72, col, 4); rect(c, -58, -368, 116, 12, col, 4)
    if hat == 'red': c.drawOval(skia.Rect.MakeXYWH(-74, -372, 148, 22), fill('d8342a')); c.drawPath(smooth([(-38, -364), (-30, -398), (0, -404), (30, -398), (38, -364)], True), fill('d8342a'))
    c.restore()
@lru_cache(4)
def rainbow(r, seed=0):
    """Light on a compact disc: colours that depend on the angle, as from a very fine groove."""
    n = 2 * r; Y, X = np.mgrid[0:n, 0:n].astype('f4') - r; d = np.hypot(X, Y) / r; th = np.arctan2(Y, X); h = np.zeros((n, n, 3), 'f4')
    for th0, s in ((.7, .55), (.7 + np.pi, .55), (2.5, .30), (2.5 + np.pi, .30)):
        u = (np.mod(th - th0 + np.pi, 2 * np.pi) - np.pi) / s; e = np.exp(-(u * 1.1) ** 2) * (.35 + .65 * d)
        for k, (p, w) in enumerate(((-.55, .42), (0., .42), (.55, .42))): h[..., k] += e * np.exp(-((u + .5 * (d - .7) - p) / w) ** 2) * 1.15
    v = np.clip(.33 + .10 * np.cos(2 * th + .5)[..., None] * d[..., None] + h * .85, 0, 1); m = np.clip((1 - d) * r, 0, 1) * np.clip((d - .13) * r, 0, 1); v[(d > .13) & (d < .30)] = v[(d > .13) & (d < .30)] * .35 + .55; v[(d > .30) & (d < .312)] *= .6
    q = np.dstack([v * 255 * m[..., None], m * 255]).astype('u1'); return skia.Image.fromarray(np.ascontiguousarray(q), colorType=skia.kRGBA_8888_ColorType)
def cd(c, x, y, r, rot=0., a=1.):
    c.save(); c.translate(x, y); c.rotate(rot); z = r / 420; c.scale(z, z); c.drawImage(rainbow(420), -420, -420, skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear), skia.Paint(AntiAlias=True, Alphaf=clamp(a))); c.restore()
@lru_cache(None)
def spectrogram(name, a=0., b=None, top=22000, w=1200, h=420, floor=-78, logf=False):
    """What an editor shows of a sound: time to the right, pitch upwards, loudness as 0..1."""
    from scipy.signal import stft
    x = sound(name)[int(a * SR):int(b * SR) if b else None]; n = 2048; f, t, Z = stft(x, SR, nperseg=n, noverlap=n - max(len(x) // w, 64)); P = 20 * np.log10(np.abs(Z) + 1e-7); P = np.clip((P - floor) / -floor / .72, 0, 1); k = (np.geomspace(60, top, h) if logf else np.linspace(0, top, h)) / (SR / n); i = np.clip(k.astype(int), 0, len(f) - 2); u = (k - i)[:, None]; P = P[i] * (1 - u) + P[i + 1] * u; return cv2.resize(P[::-1].astype('f4'), (w, h), interpolation=cv2.INTER_AREA)
def heat(P, cols):
    """A spectrogram in inks: cols from silence to loudest."""
    C = np.stack([rgb(q) for q in cols]); u = np.clip(P, 0, 1) * (len(C) - 1); i = np.minimum(u.astype(int), len(C) - 2); f = (u - i)[..., None]; o = C[i] * (1 - f) + C[i + 1] * f; return skia.Image.fromarray(np.dstack([o, np.full(P.shape, 255.)]).astype('u1'), colorType=skia.kRGBA_8888_ColorType)
_h = {}
def heated(key, P, cols):
    if key not in _h: _h[key] = heat(P, cols)
    return _h[key]
