"""Work out how light bounces about in the box: for every point of a grid and six directions, what arrives there from the sky and the Sun by way of the painted
walls and whatever stands between them. One set at a time. python bake.py [cold hold ...]"""
import sys, time
from look import *
RAYS, PASSES = 32, (5, 6, 8, 14)
def bake(name, c):
    num, paint, L, act = SETS[name]; T = lambda f: (HERE / f).read_text('utf8'); t0 = time.time()
    p = c.compute_shader('#version 430\n' + T('box.glsl') + T('bake.glsl')); size = (GRID[0], GRID[1], GRID[2] * 6); new = lambda: c.texture3d(size, 4, dtype='f2'); src = new(); src.write(bytes(int(np.prod(size)) * 8)); put(p, n=GRID, lo=LO, cell=CELL, rays=RAYS, src=0, dst=0, scene=num, doors=(1.62, 1.62), paint=paint, act=act[0], act2=act[1], act3=act[2], wide=0., T=0., turnbar=0., **L)
    for bounce, passes in enumerate(PASSES):
        acc = 0
        for k in range(passes):
            d = new(); src.use(0); d.bind_to_image(0, read=False, write=True); put(p, bounce=bounce, seed=float(bounce * 50 + k + 1))
            for x in range(0, GRID[0], 32): put(p, x0=x); p.run(8, GRID[1] // 4, size[2] // 4); c.finish()
            acc = acc + np.frombuffer(d.read(), 'f2').astype('f4'); d.release()
        a = (acc / passes).reshape(6, GRID[2], GRID[1], GRID[0], 4); w = a[..., 3:]; k = np.array([.25, .5, .25], 'f4'); num_, den = a[..., :3] * w, w.copy()
        for ax in (1, 2, 3): num_, den = (sum(kk * np.roll(v, s, ax) for kk, s in zip(k, (-1, 0, 1))) for v in (num_, den))
        a = np.concatenate([np.where(w > .5, num_ / np.maximum(den, 1e-4), 0), w], -1).astype('f2'); src.write(a.tobytes())
    a = a.astype('f4')
    for _ in range(4):                                                             # points inside a thing borrow from their neighbours, lightly, for whatever has moved since
        w = (a[..., 3:] > 0).astype('f4'); num_ = sum(np.roll(a[..., :3] * w, s, ax) for ax in (1, 2, 3) for s in (-1, 1)); den = sum(np.roll(w, s, ax) for ax in (1, 2, 3) for s in (-1, 1)); e = (w == 0) & (den > 0); a = np.where(e, np.concatenate([num_ / np.maximum(den, 1), np.full_like(den, .015)], -1), a)
    f = HERE / f'build/light/{name}.npy'; f.parent.mkdir(parents=True, exist_ok=True); np.save(f, a.astype('f2')); print(name, f'{time.time() - t0:.0f} s', flush=True)
if __name__ == '__main__':
    import moderngl
    c = moderngl.create_standalone_context(require=430)
    for x in sys.argv[1:] or SETS:
        if len(sys.argv) > 1 or not (HERE / f'build/light/{x}.npy').exists(): bake(x, c)
