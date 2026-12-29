"""The dish, in centimetres: where the slime starts, the title, the maze, the place where the way divides, and the land round Tokyo with its towns.

It is one long plate, so that one slime can creep through the whole film. Slime keeps out of the light: light lies on the sea, on the mountains and on
everything that isn't part of an experiment.
"""
import io, math, struct, zipfile
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent
X0, X1, Y0, Y1 = 0., 54., -12.2, 13.9; K = 40                  # the plate, and dots to the centimetre in the masks
START = (2.6, 0.); TITLE = (8.55, 0., 7.3, 3.5)                 # the label with the title: x, y, wide, high
# ---- the maze: 9 x 9 cells of one centimetre, and the walls between them
MX, MY, CELL, WALL = 14.0, -4.5, 1.0, .10
def maze(seed=26):
    """A maze with a few loops, so that there are longer ways and not only dead ends. In at the left, out at the right."""
    R = np.random.default_rng(seed); n = 9; seen = {(0, 4)}; st = [(0, 4)]; open_ = set()
    while st:
        c = st[-1]; q = [(c[0] + a, c[1] + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= c[0] + a < n and 0 <= c[1] + b < n and (c[0] + a, c[1] + b) not in seen]
        if not q: st.pop(); continue
        d = q[R.integers(len(q))]; open_.add(frozenset((c, d))); seen.add(d); st.append(d)
    k = 0
    while k < 6:
        c = (int(R.integers(0, n)), int(R.integers(0, n))); d = (c[0] + 1, c[1]) if R.random() < .5 else (c[0], c[1] + 1)
        if d[0] < n and d[1] < n and frozenset((c, d)) not in open_: open_.add(frozenset((c, d))); k += 1
    W = []
    for i in range(n + 1):
        for j in range(n):
            if (0 < i < n and frozenset(((i - 1, j), (i, j))) not in open_) or (i in (0, n) and j != 4): W.append((MX + i, MY + j, MX + i, MY + j + 1))
    for i in range(n):
        for j in range(n + 1):
            if j in (0, n) or frozenset(((i, j - 1), (i, j))) not in open_: W.append((MX + i, MY + j, MX + i + 1, MY + j))
    return W, open_
WALLS, OPEN = maze()
ENTRY, EXIT = (MX - .55, 0.), (MX + 9.55, 0.)
# ---- the place where the way divides: an island that doesn't lie in the middle
FORK = (26.0, -.38, 1.15, .95); AFTER = (28.3, 0.)
# ---- the land round Tokyo
TOKYO = (40.2, -.6); KM = 12.6                                 # kilometres to the centimetre
def place(lon, lat): return TOKYO[0] + (lon - 139.75) * math.cos(math.radians(35.7)) * 111.32 / KM, TOKYO[1] + (lat - 35.68) * 110.9 / KM
TOWNS = dict(Tokyo=(139.75, 35.68), Yokohama=(139.63, 35.45), Chiba=(140.11, 35.61), Omiya=(139.62, 35.91), Hachioji=(139.34, 35.66), Machida=(139.44, 35.54), Odawara=(139.16, 35.27), Yokosuka=(139.66, 35.27), Atami=(139.06, 35.12), Numazu=(138.88, 35.12), Gotemba=(138.93, 35.31),
    Kofu=(138.57, 35.66), Otsuki=(138.94, 35.61), Chichibu=(139.08, 35.99), Kumagaya=(139.39, 36.14), Takasaki=(139.01, 36.32), Maebashi=(139.08, 36.40), Ota=(139.38, 36.29), Oyama=(139.81, 36.31), Tochigi=(139.72, 36.40), Utsunomiya=(139.90, 36.56), Nikko=(139.62, 36.74), Numata=(139.04, 36.64), Shimodate=(139.98, 36.31),
    Mito=(140.47, 36.37), Hitachi=(140.63, 36.58), Tsuchiura=(140.20, 36.08), Kashima=(140.62, 35.97), Narita=(140.32, 35.78), Choshi=(140.79, 35.73), Kashiwa=(139.98, 35.87), Mobara=(140.30, 35.43), Kisarazu=(139.95, 35.38), Tateyama=(139.86, 35.00), Kamogawa=(140.09, 35.12), Ome=(139.27, 35.79))
assert len(TOWNS) == 36
VALLEYS = [('Kofu', 'Otsuki', 'Hachioji'), ('Chichibu', 'Kumagaya'), ('Nikko', 'Utsunomiya'), ('Numata', 'Maebashi'), ('Numazu', 'Gotemba', 'Odawara'), ('Numazu', 'Atami', 'Odawara'), ('Tateyama', 'Kisarazu'), ('Tateyama', 'Kamogawa', 'Mobara'), ('Yokosuka', 'Yokohama'), ('Choshi', 'Kashima'), ('Hitachi', 'Mito'), ('Chichibu', 'Ome')]
TOWN = {k: place(*v) for k, v in TOWNS.items()}
LANE = [(MX + 9, 0), (24.6, 0), (28.9, 0), (30.2, -1.8), (30.9, -4.6), (32.6, -8.0), (35.4, -9.2), (38.6, -8.6), (39.9, -7.4), (40.5, -5.6), (40.42, -3.6), (40.7, -2.0), (40.4, -1.0)]          # the way through the light, up the Bay of Tokyo
def px(x, y): return (np.asarray(x) - X0) * K, (Y1 - np.asarray(y)) * K
SHAPE = (int((Y1 - Y0) * K), int((X1 - X0) * K))
@lru_cache(1)
def height():
    """Metres above the sea on the plate, from open elevation tiles."""
    z = 9; T = np.vstack([np.hstack([cv2.imread(str(HERE / f'build/map/9-{x}-{y}.png'))[..., ::-1] for x in range(452, 457)]) for y in range(199, 204)]).astype('f4'); H = T[..., 0] * 256 + T[..., 1] + T[..., 2] / 256 - 32768; yy, xx = np.mgrid[:SHAPE[0], :SHAPE[1]]; X = xx / K + X0; Y = Y1 - yy / K
    lon = 139.75 + (X - TOKYO[0]) * KM / (math.cos(math.radians(35.7)) * 111.32); lat = 35.68 + (Y - TOKYO[1]) * KM / 110.9; n = 2 ** z * 256; u = (lon + 180) / 360 * n - 452 * 256; v = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n - 199 * 256; return cv2.remap(cv2.GaussianBlur(H, (0, 0), 1.2), u.astype('f4'), v.astype('f4'), cv2.INTER_LINEAR, borderValue=-100.) * (Y > -9.9) - 100. * (Y <= -9.9)
EDGE = 30.6
@lru_cache(1)
def dark():
    """1 where the slime likes to be, 0 in the light."""
    m = np.zeros(SHAPE, 'u1'); q = lambda x, y: tuple(int(round(float(v))) for v in px(x, y))
    x = np.arange(SHAPE[1]) / K + X0; y = Y1 - np.arange(SHAPE[0]) / K; half = 2.75 + .42 * np.sin(x * .83 + .4) + .24 * np.sin(x * 1.9 + 2.2); half = np.minimum(half, 2.9 * np.sqrt(np.clip((x - .45) / 2.1, 0, 1)))
    end = np.clip((MX - .1 - x) / 1.9, 0, 1); half = np.where(x > MX - 2.0, .62 + (half - .62) * end ** .7, half); m[(np.abs(y[:, None] - .12 * np.sin(x * 1.1)[None]) < half[None]) & (x[None] < MX)] = 1; cv2.rectangle(m, q(MX, MY + 9), q(MX + 9, MY), 1, -1); cv2.rectangle(m, q(MX - .5, .45), q(MX + 9.5, -.45), 1, -1); cv2.ellipse(m, q(26.0, 0), (int(2.0 * K), int(1.85 * K)), 0, 0, 360, 1, -1); cv2.rectangle(m, q(MX + 9, .42), q(28.9, -.42), 1, -1)
    h = height(); a, b = place(139.2, 35.09), place(140, 36.80); land = ((h > 1.5) & (h < 520) & (x[None] > EDGE) & (y[:, None] < b[1] - .1 + .28 * np.sin(x * 1.3 + .8)[None] + .16 * np.sin(x * 3.4)[None]) & ~((x[None] < a[0]) & (y[:, None] < a[1])) & ~((x[None] < place(138.80, 35)[0]) & (y[:, None] < place(138, 35.5)[1]))).astype('u1'); land = cv2.morphologyEx(land, cv2.MORPH_CLOSE, np.ones((9, 9), 'u1')); m |= land
    for v in VALLEYS: cv2.polylines(m, [np.array([q(*TOWN[k]) for k in v], 'i4')], False, 1, int(.62 * K))
    for c in TOWN.values(): cv2.circle(m, q(*c), int(.50 * K), 1, -1)
    cv2.polylines(m, [np.array([q(*c) for c in LANE[3:-2]], 'i4')], False, 0, int(1.0 * K)); cv2.circle(m, q(*TOWN['Yokosuka']), int(.42 * K), 1, -1); cv2.polylines(m, [np.array([q(*c) for c in LANE], 'i4')], False, 1, int(.56 * K)); x0, x1 = int((29.4 - X0) * K), SHAPE[1]; n, lab = cv2.connectedComponents(m); m = (lab == lab[q(*TOWN['Tokyo'])[1], q(*TOWN['Tokyo'])[0]]).astype('u1')
    s = cv2.GaussianBlur(m.astype('f4'), (0, 0), .13 * K); m = (s > .5).astype('u1'); f = q(FORK[0], FORK[1]); cv2.ellipse(m, f, (int(FORK[2] * K), int(FORK[3] * K)), 0, 0, 360, 0, -1); return m
SLIDE = (30.0, 53.1, -11.0, 12.7)                               # the picture of the land has edges, like a slide
@lru_cache(1)
def relief():
    """The light on the map falls through a picture of the land: hills with their shadows, and a plain sea. 0 to 1; where the sea is; and where the picture is."""
    h = np.maximum(height(), 0); g = cv2.GaussianBlur(h, (0, 0), .8); gx, gy = np.gradient(g, axis=1), -np.gradient(g, axis=0); n = 1 / np.sqrt(1 + (gx * .016) ** 2 + (gy * .016) ** 2); s_ = np.clip((-gx * .016 * -.62 - gy * .016 * .45 + .64) * n, 0, 1); sea = cv2.GaussianBlur((height() < 1.).astype('f4'), (0, 0), 1.2); x = np.arange(SHAPE[1]) / K + X0; y = Y1 - np.arange(SHAPE[0]) / K; box = lambda v, a, b: np.clip((v - a) / .22, 0, 1) * np.clip((b - v) / .22, 0, 1); w = box(x, *SLIDE[:2])[None] * box(y, *SLIDE[2:])[:, None]
    return (s_ * w + .62 * (1 - w)).astype('f4'), (sea * w).astype('f4'), w.astype('f4')
def free():
    """Where it can grow: in the dark, and not where a wall of the maze stands."""
    m = dark().copy(); q = lambda x, y: tuple(int(round(float(v))) for v in px(x, y)); [cv2.line(m, q(a, b), q(c, d), 0, int((2 * WALL + .17) * K)) for a, b, c, d in WALLS]; return m
@lru_cache(1)
def rails():
    """The railway lines of the real world in this part of it (Natural Earth), as lines on the plate."""
    b = zipfile.ZipFile(HERE / 'build/map/rail.zip'); d = b.read(next(n for n in b.namelist() if n.endswith('.shp'))); i = 100; out = []
    while i < len(d):
        n = struct.unpack('>i', d[i + 4:i + 8])[0] * 2; r = d[i + 8:i + 8 + n]; i += 8 + n
        if struct.unpack('<i', r[:4])[0] not in (3, 13): continue
        x0, y0, x1, y1 = struct.unpack('<4d', r[4:36])
        if x1 < 138.3 or x0 > 141.2 or y1 < 34.7 or y0 > 37.1: continue
        a, m = struct.unpack('<2i', r[36:44]); P = list(struct.unpack(f'<{a}i', r[44:44 + 4 * a])) + [m]; Q = np.frombuffer(r[44 + 4 * a:44 + 4 * a + 16 * m], '<f8').reshape(-1, 2)
        for s, e in zip(P, P[1:]): L = np.array([place(*c) for c in Q[s:e]]); out.append(L)
    return out
if __name__ == '__main__':
    m = free(); im = np.dstack([m * 60 + 30, m * 60 + 20, m * 70 + 20]).astype('u1'); im[dark() == 0] = (150, 190, 215)
    for L in rails(): u, v = px(L[:, 0], L[:, 1]); cv2.polylines(im, [np.stack([u, v], 1).astype('i4')], False, (255, 120, 60), 2)
    for k, c in TOWN.items(): u, v = px(*c); cv2.circle(im, (int(u), int(v)), 8, (120, 230, 250), -1); cv2.putText(im, k, (int(u) + 8, int(v)), 0, .45, (255, 255, 255), 1); assert m[int(v), int(u)], k
    cv2.imwrite(str(HERE / 'build/land.jpg'), im); print(m.sum() / K ** 2, 'cm2', len(rails()), 'lines')
