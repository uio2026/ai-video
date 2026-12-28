"""The plate: how it is cracked into six pieces, and how the pieces fall. python plate.py works both out and keeps them in build/plate/.

Lengths are centimetres. A piece keeps the coordinates that it had in the whole plate, so when nothing is broken every pose is the same.
The falls are simulated with MuJoCo: a piece is a tiling of small boxes as heavy as porcelain, and it bounces, rocks and settles by itself.
"""
import sys, time
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; D = HERE / 'build/plate'; N = 768; HALF = 13.6      # the map of the pieces covers -HALF..HALF
R0, HIT = 13., np.deg2rad(252.); TH = .20                                                      # rim, where it hit the floor, half the thickness

def height(r):
    s = np.clip((r - 7.2) / 2.2, 0, 1); return .40 + 1.15 * s * s * (3 - 2 * s) + .13 * np.maximum(r - 9., 0)
def slope(r): return (height(r + .01) - height(r - .01)) / .02
def wobble(x, y, seed, n=7, lo=.12, hi=.7):
    R = np.random.default_rng(seed); o = 0
    for _ in range(n): k = R.uniform(lo, hi); a = R.uniform(0, 2 * np.pi); o = o + np.sin(k * (x * np.cos(a) + y * np.sin(a)) * 2 * np.pi / 3 + R.uniform(0, 6.3)) * (lo / k) ** .8
    return o
def pieces():
    """Cracks run out from the point of impact. The labels are the parts of an apology in their order: 2 is the largest and 5, next to the blow, the smallest."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    k = (np.arange(N) + .5) / N * 2 * HALF - HALF; x, y = np.meshgrid(k, k); hx, hy = 12.6 * np.cos(HIT), 12.6 * np.sin(HIT)
    u = x + .55 * wobble(x, y, 3) + .10 * wobble(x, y, 5, 9, .8, 3.); v = y + .55 * wobble(x, y, 4) + .10 * wobble(x, y, 6, 9, .8, 3.); dx, dy = u - hx, v - hy; d = np.hypot(dx, dy); a = np.rad2deg(np.arctan2(dy, dx)) - (np.rad2deg(HIT) - 180); a = (a + 180) % 360 - 180
    L = np.where(a < -34, 0, np.where(a < -4, 1, np.where(a < 36, 2, 4))); far = d > 15.2 + 2.2 * np.sin(np.deg2rad(a * 5)); L[(L == 1) & far] = 3; L[(L == 0) & (d > 17.5)] = 3; L[d < 5.0 + .8 * np.sin(np.deg2rad(a * 3 + 40))] = 5
    out = []
    for i in range(6): m = L == i; s = np.where(m, -distance_transform_edt(m), distance_transform_edt(~m)) * 2 * HALF / N; s = s + np.where(m, .5, -.5) * 2 * HALF / N; out.append(gaussian_filter(s, .7))
    S = np.stack(out).astype('f4'); disc = np.hypot(x, y) < R0; area = [float((disc & (L == i)).sum()) * (2 * HALF / N) ** 2 for i in range(6)]; return S, L, area
def boxes(S, i, step=1.15):
    """The tiling of one piece: centre, normal."""
    k = np.arange(-13, 13.01, step); o = []
    for x in k:
        for y in k:
            r = np.hypot(x, y); a = int((y + HALF) / (2 * HALF) * N); b = int((x + HALF) / (2 * HALF) * N)
            if r < 12.6 and S[i, a, b] < -.42: s = slope(r); n = np.array([-s * x / max(r, 1e-6), -s * y / max(r, 1e-6), 1.]); o.append(((x, y, float(height(r))), n / np.linalg.norm(n)))
    for a in np.arange(0, 2 * np.pi, .2):                                    # the foot, on which it stands
        x, y = 6.9 * np.cos(a), 6.9 * np.sin(a)
        if S[i, int((y + HALF) / (2 * HALF) * N), int((x + HALF) / (2 * HALF) * N)] < -.3: o.append(((x, y, TH), np.array([0, 0, 1.])))
    return o
def quat_z(n):
    z = np.array([0, 0, 1.]); c = np.cross(z, n); q = np.array([1 + n[2], *c]); return q / np.linalg.norm(q)
def world(S, tilt=(1, 0, 0, 0), at=(0, 0, 0), friction=.35, touch=True, soft='0.0016 0.42'):
    import mujoco
    u = .01; b = []
    for i in range(6):
        g = ''.join(f'<geom type="box" size="{.56 * u} {.56 * u} {TH * u}" pos="{p[0] * u:.6f} {p[1] * u:.6f} {p[2] * u:.6f}" quat="{" ".join(f"{v:.6f}" for v in quat_z(n))}"/>' for p, n in boxes(S, i)); b.append(f'<body name="p{i}" pos="{at[0] * u} {at[1] * u} {at[2] * u}" quat="{" ".join(map(str, tilt))}"><freejoint/>{g}</body>')
    x = f'''<mujoco><option timestep="0.0004" gravity="0 0 -9.81" integrator="implicitfast" cone="elliptic"/><size memory="400M"/><default><geom density="2400" contype="{1 if touch else 2}" conaffinity="{1 if touch else 4}" friction="{friction} 0.002 0.0002" solref="{soft}" solimp="0.95 0.99 0.0002" condim="4"/></default><worldbody><geom type="plane" size="5 5 .1" contype="3" conaffinity="3"/>{"".join(b)}</worldbody></mujoco>'''
    m = mujoco.MjModel.from_xml_string(x); return mujoco, m, mujoco.MjData(m)
def turn(axis, deg): a = np.deg2rad(deg) / 2; v = np.asarray(axis, 'f8'); v = v / np.linalg.norm(v); return np.array([np.cos(a), *(np.sin(a) * v)])
def record(mj, m, d, secs, every, hold=None):
    """Positions in centimetres and turns, every so many seconds. hold(d, t) may keep some pieces where they are."""
    out = []; n = max(round(every / m.opt.timestep), 1)
    for k in range(int(secs / m.opt.timestep)):
        if hold: hold(d, k * m.opt.timestep)
        mj.mj_step(m, d)
        if k % n == 0: q = d.qpos.reshape(6, 7).copy(); q[:, :3] *= 100; out.append(q)
    return np.array(out, 'f4')
def kick(d, S, area, out=.3, up=.2, spin=2., seed=1, frm=(0, 0), calm=1.):
    """Push the pieces away from a point (cm) in the plate: metres a second."""
    R = np.random.default_rng(seed); k = (np.arange(N) + .5) / N * 2 * HALF - HALF; x, y = np.meshgrid(k, k); disc = np.hypot(x, y) < R0; v = d.qvel.reshape(6, 6)
    for i in range(6): g = calm if i == 5 else 1.; w = disc & (S[i] < 0); c = np.array([x[w].mean(), y[w].mean()]) - frm; c = c / np.linalg.norm(c); v[i, 0:2] += c * g * out * R.uniform(.7, 1.25); v[i, 2] += up * R.uniform(.6, 1.4); v[i, 3:] += R.normal(0, spin, 3) * g
def falls(S, area, only=()):
    t0 = time.time(); D.mkdir(parents=True, exist_ok=True)
    def spill(seed): mj, m, d = world(S, at=(0, 0, 3.)); kick(d, S, area, .42, .5, 2.2, seed, calm=.35); return record(mj, m, d, 2.4, 1 / 120)
    def spring(): mj, m, d = world(S, at=(0, 0, .02)); kick(d, S, area, .50, .85, 3.5, 5, calm=.5); return record(mj, m, d, 2.6, 1 / 240)
    def tape():
        mj, m, d = world(S, tilt=tuple(turn((1, 0, 0), 24)), at=(0, 0, 15.)); q0 = d.qpos.reshape(6, 7)[3].copy(); rel = {3: 9., 0: .10, 5: .0, 1: .55, 4: .30, 2: .16}
        q0 = d.qpos.reshape(6, 7).copy()
        def hold(d, t):
            for i, r in rel.items():
                if t < r: d.qpos.reshape(6, 7)[i] = q0[i]; d.qvel.reshape(6, 6)[i] = 0
        return record(mj, m, d, 2.6, 1 / 240, hold)
    def floor():
        q = turn((1, .25, 0), 66); mj, m, d = world(S, tilt=tuple(q), at=(0, 0, 0), touch=False, soft='0.004 1.1'); mj.mj_forward(m, d); low = min((d.geom_xpos[1:, 2]).min(), 0); d.qpos.reshape(6, 7)[:, 2] += -low + .012; v = d.qvel.reshape(6, 6); v[:, 2] = -3.6; v[:, 1] = .35
        mj.mj_forward(m, d); before = []; gone = [False]; q0 = None; out = []
        for k in range(int(.9 / m.opt.timestep)):
            if not gone[0]:
                d.qpos.reshape(6, 7)[:] = d.qpos.reshape(6, 7)[0]; d.qvel.reshape(6, 6)[:] = d.qvel.reshape(6, 6)[0]
                if d.geom_xpos[1:, 2].min() < .0085: gone[0] = len(out); kick(d, S, area, .50, .10, 4., 8, (12.6 * np.cos(HIT), 12.6 * np.sin(HIT)))
            mj.mj_step(m, d)
            if k % 2 == 0: z = d.qpos.reshape(6, 7).copy(); z[:, :3] *= 100; out.append(z)
        print('touches the floor at sample', gone[0]); return np.array(out, 'f4')
    F = dict(spill=lambda: spill(1), spill2=lambda: spill(4), spring=spring, tape=tape, floor=floor)
    for k, f in F.items():
        if only and k not in only: continue
        a = f(); np.save(D / f'{k}.npy', a); e = a[-1]; print(k, a.shape, 'last move', round(float(np.abs(a[-1] - a[-10]).max()), 3), 'rest xyz', e[:, :3].round(1).tolist(), f'{time.time() - t0:.0f} s', flush=True)
if __name__ == '__main__':
    D.mkdir(parents=True, exist_ok=True); S, L, area = pieces(); np.save(D / 'map.npy', S.astype('f2')); print('areas', [round(a) for a in area]); assert max(area) == area[2] and min(area) == area[5]
    from PIL import Image
    Image.fromarray((np.array([[230, 90, 80], [240, 180, 60], [80, 150, 230], [120, 200, 110], [180, 110, 210], [250, 250, 250]], 'u1')[L] * (np.hypot(*np.meshgrid(*[(np.arange(N) + .5) / N * 2 * HALF - HALF] * 2)) < R0)[..., None])[::-1]).save(D / 'map.png'); falls(S, area, sys.argv[1:])
