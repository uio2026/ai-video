"""The continents through time, from the plate model of Müller and others (2019), CC BY 4.0.

python plates.py -> build/land.npy: for every STEP million years, how far each point of an
equirectangular map is from a coast (positive on land, in degrees), and which plate it is on.
"""
import math, struct, zipfile
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent; ZIP = HERE / 'build/data/m19.zip'; W, H, STEP, LAST = 1440, 720, 2, 200
@lru_cache(None)
def rotations():
    """{plate: [(age, fixed plate, quaternion)]}"""
    out = {}; text = zipfile.ZipFile(ZIP).read('SimplifiedFiles/Muller_etal_2019_CombinedRotations.rot').decode('latin1')
    for l in text.splitlines():
        p = l.split('!')[0].split()
        if len(p) < 6 or p[0] == '999': continue
        m, age, la, lo, an, f = int(p[0]), *map(float, p[1:5]), int(p[5]); la, lo, an = map(math.radians, (la, lo, an)); s = math.sin(an / 2)
        out.setdefault(m, []).append((age, f, np.array([math.cos(an / 2), s * math.cos(la) * math.cos(lo), s * math.cos(la) * math.sin(lo), s * math.sin(la)])))
    return out
def mul(a, b): w, x, y, z = a; W_, X, Y, Z = b; return np.array([w * W_ - x * X - y * Y - z * Z, w * X + x * W_ + y * Z - z * Y, w * Y - x * Z + y * W_ + z * X, w * Z + x * Y - y * X + z * W_])
def turn(rot, plate, t, memo):
    """Where a plate was t million years ago, as one rotation from today's place."""
    if plate == 0: return np.array([1., 0, 0, 0])
    if (plate, t) in memo: return memo[plate, t]
    memo[plate, t] = None; r = None; L = rot.get(plate, [])
    for a, b in zip(L, L[1:]):
        if a[1] == b[1] and a[0] <= t <= b[0]:
            u = 0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0]); q, p = a[2], b[2]; p = -p if q @ p < 0 else p; o = math.acos(min(q @ p, 1)); q = q if o < 1e-9 else (math.sin((1 - u) * o) * q + math.sin(u * o) * p) / math.sin(o)
            f = turn(rot, a[1], t, memo)
            if f is not None: r = mul(f, q); break
    memo[plate, t] = r; return r
def apply(q, v): u = q[1:]; return v + 2 * np.cross(u, np.cross(u, v) + q[0] * v)
@lru_cache(None)
def shapes(name='StaticGeometries/Coastlines/Global_coastlines_2019_v1_low_res'):
    z = zipfile.ZipFile(ZIP); d = z.read(name + '.shp'); b = z.read(name + '.dbf'); n, hl, rl = struct.unpack('<IHH', b[4:12]); F = []; o = 32; c = 1
    while b[o] != 13: F.append((b[o:o + 11].split(b'\0')[0].decode(), c, b[o + 16])); c += b[o + 16]; o += 32
    rows = [{k: b[hl + i * rl + s:hl + i * rl + s + w].decode('latin1').strip() for k, s, w in F} for i in range(n)]; out = []; i = 100; k = 0
    while i < len(d):
        ln = struct.unpack('>i', d[i + 4:i + 8])[0] * 2; r = d[i + 8:i + 8 + ln]; i += 8 + ln; row = rows[k]; k += 1
        if struct.unpack('<i', r[:4])[0] not in (3, 5): continue
        np_, nn = struct.unpack('<2i', r[36:44]); parts = list(struct.unpack(f'<{np_}i', r[44:44 + 4 * np_])) + [nn]; P = np.frombuffer(r, '<f8', nn * 2, 44 + 4 * np_).reshape(-1, 2)
        for a, e in zip(parts, parts[1:]):
            if e - a > 3: out.append((row, P[a:e]))
    return out
def ball(p): lo, la = np.radians(p.T); return np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
def future(job):
    """Two guesses: the Pacific closes (0) or the Atlantic does (1). The Americas, Australia and Africa slide; nothing here is a forecast."""
    kind, u = job; ax = lambda la, lo, an: (lambda a, b, s: np.array([math.cos(math.radians(an * u) / 2), s * math.cos(a) * math.cos(b), s * math.cos(a) * math.sin(b), s * math.sin(a)]))(math.radians(la), math.radians(lo), math.sin(math.radians(an * u) / 2)); one = np.array([1., 0, 0, 0])
    am = ax(78, -40, -112) if kind == 0 else ax(74, 60, 62); au = ax(8, 48, 34) if kind == 0 else ax(0, 40, 22); af = ax(0, -70, 14) if kind == 0 else ax(0, -70, 10)
    return paint(0, lambda pl: am if str(pl)[0] in '12' else au if str(pl)[0] == '8' and not 802 <= pl < 805 else af if str(pl)[0] == '7' else one)
def paint(job, move=None):
    """One moment of the past: signed distance to the coast in degrees, and India's own mask."""
    t = job; R, S = rotations(), shapes(); memo = {}; big = 2; land, ind = np.zeros((H * big, W * big), 'u1'), np.zeros((H * big, W * big), 'u1')
    for row, p in S:
        pl = int(float(row['PLATEID1'])); q = move(pl) if move else turn(R, pl, t, memo)
        if q is None or float(row['FROMAGE']) < t: continue
        v = apply(q, ball(p)); lo = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0]))); la = np.degrees(np.arcsin(np.clip(v[:, 2], -1, 1)))
        if abs(lo[-1] - lo[0]) > 180: e = 90 * np.sign(la.mean()); lo, la = np.r_[lo, lo[-1], lo[0]], np.r_[la, e, e]      # a shape round a pole
        for m in (land, ind) if pl == 501 else (land,):
            for k in (-360, 0, 360): cv2.fillPoly(m, [np.c_[(lo + k + 180) / 360 * W * big, (90 - la) / 180 * H * big].round().astype('i4')], 1)
    def field(m):
        w = np.concatenate([m[:, -200:], m, m[:, :200]], 1); d = cv2.distanceTransform(w, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - w, cv2.DIST_L2, 5); return cv2.resize(np.clip(d[:, 200:-200] / (W * big / 360), -12, 12), (W, H), interpolation=cv2.INTER_AREA)
    return np.stack([field(land), field(ind)], -1).astype('f2')
def speed():
    R = rotations(); memo = {}
    ind = lambda t: apply(turn(R, 501, t, memo), ball(np.array([[78., 22.]])))[0]; asia = lambda t: apply(turn(R, 301, t, memo), ball(np.array([[78., 40.]])))[0]
    for a in range(0, 130, 10): d0, d1 = (math.acos(np.clip(ind(t) @ asia(t), -1, 1)) * 6371 for t in (a, a + 10)); print(f'{a}-{a + 10} million years: India towards Asia {(d1 - d0) / 100:.1f} cm a year')

if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex:
        a = np.stack(list(ex.map(paint, range(0, LAST + 1, STEP))))
        for k in (0, 1): np.save(HERE / f'build/future{k}.npy', np.stack(list(ex.map(future, [(k, i / 40) for i in range(41)]))))
    np.save(HERE / 'build/land.npy', a); print(a.shape); speed()
