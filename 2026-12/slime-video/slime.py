"""The slime: one simulation that begins with the first picture of the film and is never reset. python slime.py [steps]

Its body is a mesh of thin tubes on the plate. It grows outward from where it starts, wherever it is dark. Inside, liquid is pumped between the places with food,
and towards the edge that is growing. Two rules, after Tero, Kobayashi and Nakagaki (2007) and Tero and others (2010), decide everything else:
the flow in every tube follows from the pressures (Poiseuille), and a tube with much flow gets wider while a tube with little flow shrinks:
    dD/dt = f(|Q|) - D,    f(Q) = Q  in the maze and at the fork,    f(Q) = Q^1.8 / (1 + Q^1.8)  on the map
In the maze the exponent grows from 1 to 1.8 once the way is chosen, so that strands lying side by side become one.
Nothing here knows a shortest way, a map or a railway. What the film decides is only when food is put down, how fast time runs, and one cut at the end.
"""
import json, sys, time
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix, csc_matrix, csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import splu
from scipy.spatial import Delaunay, cKDTree
from land import *
FILE = HERE / 'build/slime.npz'; HZ = 6; STEP = .20                     # stored six times a second; the distance between two knots of the mesh, in centimetres
@lru_cache(1)
def mesh():
    f = HERE / 'build/mesh.npz'
    if f.exists(): return dict(np.load(f))
    F = free(); R = np.random.default_rng(7); ok = lambda P: F[np.clip(((Y1 - P[:, 1]) * K).astype(int), 0, F.shape[0] - 1), np.clip(((P[:, 0] - X0) * K).astype(int), 0, F.shape[1] - 1)] > 0
    keep = np.array([START, ENTRY, EXIT, AFTER, *TOWN.values()]); a = int((X1 - X0) / STEP); g = np.stack(np.meshgrid(np.arange(a), np.arange(int((Y1 - Y0) / (STEP * .87)))), -1).reshape(-1, 2).astype('f8'); P = np.stack([X0 + (g[:, 0] + .5 * (g[:, 1] % 2)) * STEP, Y0 + g[:, 1] * STEP * .87], 1) + R.normal(0, STEP * .29, g.shape); P = P[ok(P)]
    d, _ = cKDTree(keep).query(P); P = np.concatenate([keep, P[d > STEP * .7]]); T = Delaunay(P).simplices; E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [0, 2]]]), 1), axis=0); L = np.hypot(*(P[E[:, 0]] - P[E[:, 1]]).T); good = L < STEP * 2.6
    for u in np.linspace(.1, .9, 9): good &= ok(P[E[:, 0]] * (1 - u) + P[E[:, 1]] * u)
    E, L = E[good], L[good]; have = {tuple(e) for e in E}; T = np.array([t for t in T if all(tuple(sorted(q)) in have for q in ((t[0], t[1]), (t[1], t[2]), (t[0], t[2])))])
    from scipy.sparse.csgraph import minimum_spanning_tree
    W = coo_matrix((L * R.uniform(.4, 1.6, len(E)), (E[:, 0], E[:, 1])), (len(P), len(P))).tocsr(); tree = minimum_spanning_tree(W).tocoo(); tree = {tuple(sorted(e)) for e in zip(tree.row.tolist(), tree.col.tolist())}; good = np.array([tuple(e) in tree or e[0] < 40 for e in E.tolist()]) | (R.random(len(E)) < .40); E, L = E[good], L[good]
    # how far each knot is from the start, for something that creeps with arms: some ground is quicker than other ground
    from scipy.ndimage import gaussian_filter
    s = gaussian_filter(R.normal(0, 1, (320, 640)), 5); s /= s.std(); f2 = gaussian_filter(R.normal(0, 1, (320, 640)), 1.6); f2 /= f2.std(); q = lambda P: (np.clip(((P[:, 1] - Y0) / (Y1 - Y0) * 319).astype(int), 0, 319), np.clip(((P[:, 0] - X0) / (X1 - X0) * 639).astype(int), 0, 639)); M = (P[E[:, 0]] + P[E[:, 1]]) / 2; w = L * np.exp(.30 * s[q(M)] + .16 * f2[q(M)])
    G = coo_matrix((w, (E[:, 0], E[:, 1])), (len(P), len(P))).tocsr(); reach, pre = dijkstra(G, False, 0, return_predecessors=True); o = dict(P=P, E=E, L=L, T=T, reach=reach); np.savez(f, **o); print(len(P), 'knots,', len(E), 'tubes,', int(np.isinf(reach).sum()), 'out of reach'); return o
def moments():
    """When the film puts food down, how far the edge has crept at each moment, and when the cut is made."""
    tl = json.loads((HERE / 'build/timeline.json').read_text('utf8')); by = {s['id']: s for s in tl['shots']}; c = lambda i, k, j=0: by[i]['lines'][k]['caps'][j]['start']; e = lambda i, k: by[i]['lines'][k]['end']; m = mesh(); r = m['reach']; at = lambda x, y: float(r[np.argmin(np.hypot(m['P'][:, 0] - x, m['P'][:, 1] - y))])
    inside = (m['P'][:, 0] > MX) & (m['P'][:, 0] < MX + 9.1) & np.isfinite(r); most = float(np.quantile(r[inside], .995)); ex = at(*EXIT); town = sorted(float(r[4 + i]) for i in range(36)); T0 = at(*TOWN['Tokyo']); fin = r[np.isfinite(r)].max()
    food = dict(start=.0, both=e('maze', 2) + .4, after=c('how', 2) - .3, map=c('tokyo', 3) - 1.5, cut=e('cut', 0) + 1.55)
    # the maze fills completely before the edge goes on: until then the exit is a door that is shut
    K_ = [(0, .72), (by['title']['start'] - .4, 2.75), (c('title', 0), 6.5), (by['title']['end'], 8.3), (by['maze']['start'], at(MX - .3, 0) - .2), (c('maze', 1), at(MX + 1.0, 0)), (food['both'] - .3, most)]
    J = [(food['both'] - .5, ex - .2), (c('maze', 5), at(24.8, 0)), (c('how', 0, 1), at(28.4, 0)), (c('how', 5), at(28.8, 0)), (c('tokyo', 0), at(35.4, -9.2)), (c('tokyo', 2) + .9, T0), (c('tokyo', 2, 1) + .3, T0 + 1.9), (e('tokyo', 2) + 1.2, float(np.quantile(town, .90))), (c('tokyo', 3) + 1.4, float(fin) + .1)]
    return dict(dur=tl['duration'], food=food, first=K_, then=J)
def rate(x, g): return x ** g / (1 + x ** g)
def grow(dt=.10):
    m, M = mesh(), moments(); P, E, L, reach = m['P'], m['E'], m['L'], m['reach']; n, ne = len(P), len(E); food = M['food']; R = np.random.default_rng(12); a_, b_ = E[:, 0], E[:, 1]; mid = (P[a_] + P[b_]) / 2
    zone = np.where(P[:, 0] < MX - .25, 0, np.where(P[:, 0] < MX + 9.2, 1, np.where(P[:, 0] < 30.2, 2, 3))); lane = (zone == 3) & dark_lane(P); ez = np.minimum(zone[a_], zone[b_]); onmap = (zone[a_] == 3) & (zone[b_] == 3) & ~lane[a_] & ~lane[b_]      # open ground, the maze, the fork, the map
    D = np.zeros(ne); q = np.zeros(ne); S = np.zeros(n); born = np.full(n, np.inf); trail = np.zeros(n); was = np.zeros(n); steps = int(M['dur'] / dt) + 1; every = round(1 / HZ / dt) if abs(1 / HZ / dt - round(1 / HZ / dt)) < 1e-6 else None; out, sh, times, next_ = [], [], [], 0.; gone = np.zeros(ne, bool); towns = np.arange(4, 40); t_w = time.time(); cutinfo = None
    k1, k2 = M['first'], M['then']; base = .035 * np.exp(R.normal(0, .7, ne)); dist, who = cKDTree(P[:40]).query(P); lunch = np.where(dist < np.where(who < 5, .44, .33), 1., 0.); late = (who == 1) | (who == 2)
    for i in range(steps):
        t = i * dt; r1 = np.interp(t, *zip(*k1)); r2 = np.interp(t, *zip(*k2)) if t > k2[0][0] else 0.; on = np.where(zone <= 1, reach <= r1, reach <= r2); new = on & np.isinf(born); born[new] = t; age = t - born
        live = on[a_] & on[b_] & ~gone; fresh = live & (D == 0) & (np.maximum(born[a_], born[b_]) > t - dt * 1.5); D[fresh] = R.uniform(.03, .10, int(fresh.sum())); use = np.nonzero(live & (D > 1e-4))[0]
        if len(use) > 3:
            # who pumps and who drinks: pairs of places with food, and a little for the edge that is growing
            edge = on & (np.arange(n) > 0) & np.where(zone <= 1, (reach > r1 - .7) & (t < food['both']), (reach > r2 - .7) & (t < food['map'])); pairs = []; has = lambda j: on[j]
            if edge.any(): pairs.append(('edge', None, 1.1))
            if has(1) and t > food['both']: pairs += [('p', (0, 1), .8)]
            if has(2) and t > food['both']: pairs += [('p', (1, 2), 1.)]
            if t > food['after'] and has(3): pairs.append(('p', (2, 3), 1.))
            elif has(3): pairs.append(('p', (2, 3), .12))
            if t > food['map']: pairs.append(('p', (3, 4), .8))
            mp = [j for j in towns if on[j]] if t > food['map'] else []; NP = 26
            if len(mp) > 3:
                w = np.array([7. if j == 4 else 1. for j in mp]); w /= w.sum()
                for _ in range(NP): x, y = R.choice(mp, 2, replace=False, p=w); pairs.append(('t', (x, y), I0))
            B = np.zeros((n, len(pairs)))
            for j, (kind, z, I) in enumerate(pairs):
                if kind == 'edge': w = edge / edge.sum(); B[:, j] -= I * w; B[0, j] += I
                else: B[z[0], j] += I; B[z[1], j] -= I
            g = D[use] / L[use]; ii, jj = a_[use], b_[use]; dg = np.bincount(ii, g, n) + np.bincount(jj, g, n) + 1e-7; A = csc_matrix((np.concatenate([-g, -g, dg]), (np.concatenate([ii, jj, np.arange(n)]), np.concatenate([jj, ii, np.arange(n)]))), (n, n))
            p = splu(A, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.).solve(B); Q = np.abs(g[:, None] * (p[ii] - p[jj])); kinds = np.array([x[0] for x in pairs]); f = np.zeros(ne)
            one = Q[:, kinds != 't'].sum(1); gam = np.where(ez[use] <= 1, 1 + .8 * np.clip((t - food['both'] - 3.5) / 3.5, 0, 1), np.where(ez[use] == 2, 1 + .15 * np.clip((t - food['after'] - 9.) / 6., 0, 1), 1.)); one = one ** gam; f[use] = one
            if len(mp) > 3: tq = Q[:, kinds == 't']; f[use] = np.where(onmap[use], rate(tq, 1.8).mean(1) * GAIN + rate(one, 1.8), one)
            q += (f - q) * .30; tau = np.where(onmap, SPEED[1] if t > food['map'] else 1.4, np.where(ez == 0, 2.2, np.where(ez == 1, SPEED[0] if t < food['both'] + 7 else .7, SPEED[2])))
            # before there is food at more than one place nothing decides: the tubes of the filled maze stay as they are, only the edge is fed
            still = np.where(ez == 0, False, np.where(ez == 1, t < food['both'], np.where(ez == 2, t < food['after'], t < food['map']))); floor = np.where(still, base, 0.); D = np.maximum(D + dt / tau * (q - D), floor * live) * ~gone; D[D < 2e-4] = 0
            if t > food['cut'] - .001:
                if cutinfo is None:
                    c = where_to_cut(P, E, D, onmap); cutinfo = np.array(c); print('cut at', cutinfo, flush=True)
                    far = np.hypot(mid[:, 0] - c[0], mid[:, 1] - c[1]); gone |= far < .30
                    D[gone] = 0
                far = np.hypot(mid[:, 0] - cutinfo[0], mid[:, 1] - cutinfo[1]); heal = (far < 1.9) & onmap & ~gone & (D < .012); D[heal] = np.maximum(D[heal], .012 * np.clip((t - food['cut'] - 1.) / 3, 0, 1) * (t < food['cut'] + 15))
        load = np.zeros(n); np.maximum.at(load, a_, D); np.maximum.at(load, b_, D); young = np.exp(-np.maximum(np.where(np.isfinite(age), age, 0), 0) / np.where(zone == 0, 3.6, 3.2)) * on; goal = np.where(on, np.clip(np.maximum(young, np.where(zone == 0, False, np.where(zone == 1, t < food['both'], np.where(zone == 2, t < food['after'], t < food['map']))) * .62) + 1.6 * np.minimum(load, .25), 0, 1), 0); goal = np.maximum(goal, lunch * on * ((t > food['both']) | ~late))
        S += (goal - S) * dt / np.where(goal > S, .5, 2.2); trail = np.maximum(trail, S)
        if t >= next_ - 1e-6: out.append(np.round(np.clip(D / 1.4, 0, 1) ** .25 * 65535).astype('u2')); sh.append(np.round(S * 255).astype('u1')); times.append(t); next_ += 1 / HZ
        if i % 200 == 0: print(f'{t:.0f} s, {int(on.sum())} knots, {len(use)} tubes, {time.time() - t_w:.0f} s of work', flush=True)
    np.savez_compressed(FILE, D=np.array(out), S=np.array(sh), t=np.array(times), born=born, cut=cutinfo if cutinfo is not None else np.zeros(3)); print('grown', time.time() - t_w)
I0, GAIN, SPEED = 2.0, 6.0, (1.3, 3.4, 1.25)
def dark_lane(P):
    from cv2 import pointPolygonTest
    d = np.full(len(P), 9.)
    for (x0, y0), (x1, y1) in zip(LANE[2:-2], LANE[3:-1]): u = np.clip(((P[:, 0] - x0) * (x1 - x0) + (P[:, 1] - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9), 0, 1); d = np.minimum(d, np.hypot(P[:, 0] - x0 - u * (x1 - x0), P[:, 1] - y0 - u * (y1 - y0)))
    return d < .42
def where_to_cut(P, E, D, onmap):
    """The strongest tube on the map that isn't the only way to any town, away from the towns themselves: its place and its direction."""
    import networkx as nx
    k = np.nonzero(onmap & (D > .02))[0]; G = nx.Graph(); G.add_weighted_edges_from([(int(E[i, 0]), int(E[i, 1]), float(D[i])) for i in k]); bridge = {tuple(sorted(e)) for e in nx.bridges(G)}; T_ = np.array(list(TOWN.values())); best = (-1, None)
    for i in k:
        a, b = P[E[i, 0]], P[E[i, 1]]; c = (a + b) / 2; near = np.hypot(*(T_ - c).T).min()
        if tuple(sorted(map(int, E[i]))) in bridge or near < .8: continue
        v = float(D[i]) * (1 if np.hypot(*(c - np.array([TOKYO[0], TOKYO[1] + 1.5]))) < 4.5 else .3); best = max(best, (v, (*c, math.atan2(b[1] - a[1], b[0] - a[0]))))
    return best[1]
if __name__ == '__main__': mesh(); grow()
