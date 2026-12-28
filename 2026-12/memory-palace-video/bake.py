"""Work out how light bounces about in the house: for every point of a grid and six directions, what arrives there from the sky, the Sun, the candles and
the coloured things in the rooms. Four times of day, with and without the ten things. python bake.py [morning-0 ...]"""
import sys, time
from look import *
RAYS, PASSES = 24, (4, 5, 6, 12)
def bake(name):
    import moderngl
    c = moderngl.create_standalone_context(require=430); light, full = name.split('-'); on = [float(full)] * 10; T = lambda f: (HERE / f).read_text('utf8')
    p = c.compute_shader('#version 430\n' + T('house.glsl') + T('bake.glsl')); size = (GRID[0], GRID[1], GRID[2] * 6); new = lambda: c.texture3d(size, 4, dtype='f2'); src = new(); src.write(bytes(int(np.prod(size)) * 8)); put(p, n=GRID, lo=LO, cell=CELL, rays=RAYS, src=0, dst=0, on=on, door=1., keys=1., shut=0., squeeze=0., pair=(0., 0.), T=0., **LIGHT[light]); t0 = time.time()
    for bounce, passes in enumerate((4, 6, 8, 20) if light == 'dusk' else PASSES):
        acc = 0
        for k in range(passes):
            d = new(); src.use(0); d.bind_to_image(0, read=False, write=True); put(p, bounce=bounce, seed=float(bounce * 50 + k + 1))
            for x in range(0, GRID[0], 32): put(p, x0=x); p.run(8, GRID[1] // 4, size[2] // 4); c.finish()
            acc = acc + np.frombuffer(d.read(), 'f2').astype('f4'); d.release()
        a = (acc / passes).reshape(6, GRID[2], GRID[1], GRID[0], 4)
        w = a[..., 3:]; k = np.array([.25, .5, .25], 'f4'); num, den = a[..., :3] * w, w.copy()                       # a little smoothing, only between points in the same air
        for ax in (1, 2, 3): num, den = (sum(kk * np.roll(v, s, ax) for kk, s in zip(k, (-1, 0, 1))) for v in (num, den))
        a = np.concatenate([np.where(w > .5, num / np.maximum(den, 1e-4), 0), w], -1).astype('f2'); src.write(a.tobytes())
    a = a.astype('f4')
    for _ in range(3):                                                                                     # points just inside a wall or a thing borrow from their neighbours, lightly, for whatever has moved since
        w = (a[..., 3:] > 0).astype('f4'); num = sum(np.roll(a[..., :3] * w, s, ax) for ax in (1, 2, 3) for s in (-1, 1)); den = sum(np.roll(w, s, ax) for ax in (1, 2, 3) for s in (-1, 1)); e = (w == 0) & (den > 0); a = np.where(e, np.concatenate([num / np.maximum(den, 1), np.full_like(den, .015)], -1), a)
    a = a.astype('f2')
    f = HERE / f'build/light/{name}.npy'; f.parent.mkdir(parents=True, exist_ok=True); np.save(f, a); z = np.arange(GRID[2]) * CELL + LO[2]; L = a[..., :3].astype('f4') @ np.array([.2126, .7152, .0722], 'f4'); out = []
    for i in range(GRID[0]):
        h = floor(LO[0] + (i + .5) * CELL) + 1.5; k = (z > h - 1.0) & (z < h + .5); q = L[:4, k, 26:38, i]; m = a[:4, k, 26:38, i, 3] > .5; out.append(float(q[m].mean()) if m.any() else np.nan)
    out = np.array(out); ok = ~np.isnan(out); out = np.interp(np.arange(len(out)), np.arange(len(out))[ok], out[ok]); out = np.convolve(np.pad(out, 6, 'edge'), np.hanning(15)[1:-1] / np.hanning(15).sum(), 'valid'); np.save(f.with_name(name + '-lum.npy'), out); print(name, f'{time.time() - t0:.0f} s', np.round(out[::32], 2), flush=True); c.release()
if __name__ == '__main__':
    for x in sys.argv[1:] or [f'{a}-{b}' for a, b in BAKES]:
        if len(sys.argv) > 1 or not (HERE / f'build/light/{x}.npy').exists(): bake(x)
