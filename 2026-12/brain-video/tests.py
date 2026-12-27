"""The experiments on the viewer: flat pictures in exact greys. python tests.py checks them."""
from toybox import *
BG = (128, 128, 128)
def canvas(c=128): return np.full((H, W, 3), c, 'f4')
def paper():      # striped wallpaper, for the detective to patch the hole with
    x = np.arange(W); a = canvas(); s = (np.sin(x * 2 * math.pi / 64) > 0) * 26. + (np.abs((x % 64) - 32) < 2) * 40; a += s[None, :, None] - 6; y, X = np.mgrid[:H, :W]; d = np.hypot((X % 64) - 48, (y % 96) - 48); a[d < 7] -= 34; return a
_p = {}
def disc(a, x, y, r, c, soft=1.2):
    x0, x1, y0, y1 = int(max(x - r - 4, 0)), int(min(x + r + 4, W)), int(max(y - r - 4, 0)), int(min(y + r + 4, H)); Y, X = np.mgrid[y0:y1, x0:x1]; m = np.clip((r - np.hypot(X - x, Y - y)) / soft + .5, 0, 1)[..., None]; a[y0:y1, x0:x1] += (np.asarray(c, 'f4') - a[y0:y1, x0:x1]) * m
CX, SX, YY = 600, 1290, 470      # the cross, and the suspect 690 to its right
def hole(t, show=1.):
    if 'w' not in _p: _p['w'] = paper()
    a = _p['w'].copy(); disc(a, CX, YY, 46, (128, 128, 128), 3)
    for dx, dy in ((26, 5), (5, 26)): a[YY - dy:YY + dy, CX - dx:CX + dx] = 8
    if show > 0:      # a very small gangster
        x, y = SX, YY; disc(a, x, y + 6, 44 * show, (238, 236, 230)); 
        if show > .9: a[y - 26:y - 14, x - 60:x + 60] = 10; a[y - 62:y - 20, x - 36:x + 36] = 10; a[y - 34:y - 26, x - 36:x + 36] = 120; [disc(a, x + s * 16, y + 4, 6, (8, 8, 8)) for s in (-1, 1)]; a[y + 24:y + 29, x - 14:x + 14] = 8
    return a
LIGHT, DARK, SHADE = 206., 118., 118. / 206.
QA, QB = (2, 1), (3, 3)      # A lies in the light on a dark square, B in the shadow on a pale one
def shadow_board():
    """A floor of squares, a hat, and the shadow of the hat."""
    n, m, z = 7, 5, 200; f = np.zeros((m * z, n * z), 'f4')
    for j in range(m):
        for i in range(n): f[j * z:(j + 1) * z, i * z:(i + 1) * z] = LIGHT if (i + j) % 2 == 0 else DARK
    Y, X = np.mgrid[:m * z, :n * z]; cx, cy = (QB[0] + .62) * z, (QB[1] + .45) * z; d = np.maximum(np.abs((X - cx) * .92 + (Y - cy) * .38) / 330, np.abs((Y - cy) * .95 - (X - cx) * .30) / 175); k = np.clip((1.18 - d) / .30, 0, 1); k = k * k * (3 - 2 * k); f *= 1 + (SHADE - 1) * k
    src = np.float32([[0, 0], [n * z, 0], [n * z, m * z], [0, m * z]]); dst = np.float32([[430, 210], [1490, 210], [1840, 850], [80, 850]]); M = cv2.getPerspectiveTransform(src, dst); a = canvas(26); w = cv2.warpPerspective(f, M, (W, H), flags=cv2.INTER_AREA); on = cv2.warpPerspective(np.ones_like(f), M, (W, H)); a = a * (1 - on[..., None]) + w[..., None] * on[..., None]
    at = lambda q: tuple(int(round(v)) for v in cv2.perspectiveTransform(np.float32([[[(q[0] + .5) * z, (q[1] + .5) * z]]]), M)[0, 0]); return a, at(QA), at(QB)
def shadow(t, link=0.):
    if 's' not in _p:
        a, A_, B_ = shadow_board(); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im); x, y = 1165, 420      # the hat that throws it
        for box, v in (((x - 165, y + 38, x + 165, y + 92), 60), ((x - 100, y - 78, x + 100, y + 66), 66)): d.ellipse(box, fill=v)
        d.polygon([(x - 100, y + 62), (x - 84, y - 40), (x - 30, y - 74), (x, y - 58), (x + 34, y - 74), (x + 84, y - 40), (x + 100, y + 62)], fill=70); d.rectangle((x - 101, y + 30, x + 101, y + 62), fill=22); m = np.asarray(im).astype('f4'); g = cv2.GaussianBlur(m, (0, 0), 1.0); a = np.where((m > 0)[..., None], g[..., None], a); _p['s'] = a, A_, B_
    a, A_, B_ = _p['s']; a = a.copy()
    if link > 0:      # a strip of the one grey, from A to B
        (x0, y0), (x1, y1) = A_, B_; X, Y = np.meshgrid(np.arange(W), np.arange(H)); dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); u = ((X - x0) * dx + (Y - y0) * dy) / L; v = np.abs((X - x0) * dy - (Y - y0) * dx) / L; a[(v < 62) & (u > 0) & (u < L * link)] = DARK
    im = Image.fromarray(a.astype('u1')); d = ImageDraw.Draw(im)
    for tx, (x, y) in (('A', A_), ('B', B_)): d.text((x, y), tx, font=font('slab', 62), fill=(20, 20, 20), anchor='mm')
    return np.asarray(im).astype('f4')
def motion(t, run=1.):
    """Two dots that seem to travel and never do. Both sides of each edge change brightness a quarter of a beat apart, twice a second."""
    a = canvas(128); disc(a, W / 2, 470, 13, (236, 236, 236)); disc(a, W / 2, 470, 30, (236, 236, 236)) if False else None; w = 2 * math.pi * 1.9 * t; g = lambda p: 128 + 96 * math.sin(p)
    for x, s in ((560, 1), (1360, -1)):
        y, R, e = 470, 150, 9; Y, X = np.mgrid[y - R - 14:y + R + 14, x - R - 14:x + R + 14]; d = np.hypot(X - x, Y - y); c = (X - x) / np.maximum(d, 1); inn = np.clip(R - e - d + .5, 0, 1); ring = np.clip(R - d + .5, 0, 1) - inn; q = w * run; edge = 128 + 110 * (np.sin(q + s * math.pi / 2) * np.clip(c * 3, 0, 1) + np.sin(q - s * math.pi / 2) * np.clip(-c * 3, 0, 1)); v = a[y - R - 14:y + R + 14, x - R - 14:x + R + 14]; v += (g(q) - v) * inn[..., None]; v += (edge[..., None] - v) * ring[..., None]
    return a
def pictures():
    """The photograph: its greys, and a version with the opposite colours and nearly even brightness."""
    if 'c' not in _p:
        im = np.asarray(Image.open(HERE / 'build/photo.png').convert('RGB')).astype('f4') / 255; lab = cv2.cvtColor(im, cv2.COLOR_RGB2LAB); L = lab[..., 0]; ab = cv2.GaussianBlur(lab[..., 1:], (0, 0), 2.2); inv = np.dstack([np.full_like(L, 68) + (L - L.mean()) * .10, np.clip(-ab * 2.6, -72, 72)]).astype('f4'); rgb_ = np.clip(cv2.cvtColor(inv, cv2.COLOR_LAB2RGB), 0, 1); gray = cv2.cvtColor(np.dstack([np.clip((L - 50) * .80 + 60, 6, 97), 0 * L, 0 * L]).astype('f4'), cv2.COLOR_LAB2RGB); _p['c'] = rgb_ * 255, gray * 255, im * 255
    return _p['c']
def spot(a, r=9): disc(a, 960, 470, r + 6, (255, 255, 255)); disc(a, 960, 470, r, (0, 0, 0)); return a
if __name__ == '__main__':
    a, A_, B_ = shadow_board(); print('A', a[A_[1], A_[0]], 'B', a[B_[1], B_[0]]); assert abs(a[A_[1] - 20:A_[1] + 20, A_[0] - 30:A_[0] + 30].mean() - a[B_[1] - 20:B_[1] + 20, B_[0] - 30:B_[0] + 30].mean()) < 1.; i, g, o = pictures(); assert np.ptp(g, axis=2).max() < 1.5, np.ptp(g, axis=2).max(); print('the grey picture has no colour in it'); b = np.vstack([np.hstack([x[::3, ::3] for x in r]) for r in ((hole(0), shadow(0, .0)), (shadow(0, 1.), motion(.1)), (i, g))]); Image.fromarray(np.clip(b, 0, 255).astype('u1')).save(HERE / 'build/tests.jpg', quality=92)
