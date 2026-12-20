"""ModernGL renderer for the patterns of The Seventeen.

Every wallpaper pattern is computed per pixel from its group's operations
(groups.py): the pixel is taken to lattice coordinates, and for each operation
the motif's signed distance is evaluated at the operation's image of the
pixel, so the picture is the orbit of one motif under the group and nothing
else.  Every copy is drawn alike, so the colours have the group's symmetry
too: one jewel per group (turned by `hue`) with a second tone on the motif's
tail end, a soft inner glow and a thin gold rim; the plane is divided into
one softly lit tile per copy (nearest copy wins), which gives the look of
interlocking tiles.  `copies_coloured=True` instead colours each copy by the
move that made it, for explaining "the copies made by each move"; such a
picture has only the translations as colour symmetries, so pattern-as-subject
shots must not use it.

Overlay (standard crystallographic notation): a lens, triangle, square or
hexagon marks each 2-, 3-, 4- or 6-fold rotation centre; mirrors are solid
gold lines and glide axes dashed teal lines.  Nothing of the overlay is drawn
in the caption band (style.SAFE_BOTTOM).

Also here: a Penrose rhomb tiling (de Bruijn pentagrid) and a girih tiling
(the five girih tiles grown with five-fold symmetry around a decagon, strapwork
by Hankin's method at 54 degrees) for chapter III.

    python patterns.py --sheet build/sheet.png
    python patterns.py --frame p4g --out build/p4g.png [--overlay 1]
    python patterns.py --penrose build/penrose.png
    python patterns.py --girih build/girih.png
    python patterns.py --motifs build/motifs.png
"""
import argparse
import functools
import itertools
import math
import os
import time as _time

import moderngl
import numpy as np

from groups import BASIS, GROUPS, elements
from motifs import LIB, MOTIFS
from style import PALETTE, SAFE_BOTTOM

# Which motif each group is shown with in chapter IV.
DEFAULT_MOTIF = {
    "p1": "bird", "p2": "fish", "pm": "leaf", "pg": "lizard", "cm": "swan",
    "pmm": "feather", "pmg": "snail", "pgg": "tadpole", "cmm": "sprout",
    "p4": "dolphin", "p4m": "flame", "p4g": "hare", "p3": "seahorse",
    "p3m1": "comet", "p31m": "hummingbird", "p6": "whale", "p6m": "cat",
}

# Jewel stones for the copies made by rotations (in order of angle); mirror
# images take the paler shade of the same stone.
JEWELS = ["#3f74e0", "#3cc6c0", "#e26d7d", "#e8b54a", "#9a72e0", "#5cc27a"]
MAXOPS, MAXROT, MAXLINES = 12, 16, 12


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)])


def _hue_shift(rgb, turns):
    """Rotate the hue of a colour (YIQ rotation, keeps brightness)."""
    if not turns:
        return rgb
    T = np.array([[0.299, 0.587, 0.114], [0.596, -0.274, -0.322], [0.211, -0.523, 0.312]])
    yiq = T @ rgb
    a = 2 * math.pi * turns
    c, s = math.cos(a), math.sin(a)
    yiq[1], yiq[2] = c * yiq[1] - s * yiq[2], s * yiq[1] + c * yiq[2]
    return np.clip(np.linalg.inv(T) @ yiq, 0, 1)


# ------------------------------------------------------------------ group data
@functools.lru_cache(maxsize=None)
def group_data(name):
    """Everything the shader needs about a group, in plain arrays."""
    g = GROUPS[name]
    B = BASIS[g.lattice]
    Binv = np.linalg.inv(B)
    ops = g.ops
    assert len(ops) <= MAXOPS

    # colours: rotation angle of the linear part (mirror images relative to the
    # first mirror), centring translations share their op's colour
    lin = [B @ A @ Binv for A, _ in ops]
    M0 = next((C for C in lin if np.linalg.det(C) < 0), None)
    angs = []
    for C in lin:
        R = C if np.linalg.det(C) > 0 else C @ np.linalg.inv(M0)
        angs.append(round(math.degrees(math.atan2(R[1, 0], R[0, 0])) % 360, 3))
    rot_angles = sorted(set(angs))
    cols = []
    for C, a in zip(lin, angs):
        c = _rgb(JEWELS[rot_angles.index(a) % len(JEWELS)])
        if np.linalg.det(C) < 0:
            c = 0.62 * c + 0.38 * _rgb(PALETTE["ivory"])
        cols.append(c)

    mf, best = _motif_place(name)
    el = elements(name)
    mirrors = [_line(B, p, d) for p, d in el["mirrors"]]
    glides = [_line(B, p, d) for p, d in el["glides"]]
    rots = []
    reps = {}                                            # orbit representative -> (centre, phi)
    for c, n in el["rotations"]:
        rep = _orbit_rep(name, c, reps)
        if rep is not None:                              # carry the representative's glyph here
            rc, rphi, A = rep
            C = B @ A @ Binv
            u = C @ np.array([math.cos(rphi), math.sin(rphi)])
            rots.append((c, n, math.atan2(u[1], u[0])))
            continue
        C = B @ c
        phi = None
        for P, U, S in mirrors:                      # a mirror through the centre
            nrm = np.array([-U[1], U[0]])
            s = (C - P) @ nrm
            if abs(s - S * round(s / S)) < 1e-6:
                phi = math.atan2(U[1], U[0])
                break
        if phi is None and mirrors:
            phi = math.atan2(mirrors[0][1][1], mirrors[0][1][0])
        if phi is None:
            phi = math.pi / 2 if n == 3 else 0.0
        if n == 4:
            phi = math.pi / 4                        # squares sit square to the lattice
        reps[tuple(np.round(c, 6))] = (c, phi)
        rots.append((c, n, phi))
    return dict(B=B, Binv=Binv, ops=ops, cols=cols, mf=mf, best=best,
                rots=rots, mirrors=mirrors, glides=glides,
                cell_area=abs(np.linalg.det(B)))


@functools.lru_cache(maxsize=None)
def _outline(motif, size=128):
    """Boundary points of a motif's silhouette, in its unit coordinates."""
    from scipy import ndimage

    m = Renderer(8, 8).motif_mask(motif, size)
    edge = m & ~ndimage.binary_erosion(m)
    y, x = np.nonzero(edge)
    return np.stack([(x + 0.5) / size * 2.2 - 1.1, 1.1 - (y + 0.5) / size * 2.2], 1)


LAYOUT_CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", "layout.json")


@functools.lru_cache(maxsize=None)
def _layout_key(group, motif):
    import hashlib
    import inspect

    g = GROUPS[group]
    src = "".join([LIB, MOTIFS[motif], inspect.getsource(_layout), inspect.getsource(_outline),
                   inspect.getsource(_motif_place), repr(BASIS[g.lattice].tolist()),
                   repr([(A.tolist(), t.tolist()) for A, t in g.ops])])
    return f"{group}/{motif}/" + hashlib.sha256(src.encode()).hexdigest()[:16]


@functools.lru_cache(maxsize=None)
def layout(group, motif):
    """(size, turn) of the motif in `group`, cached on disk in build/layout.json
    under a key that changes with the motif, the group and the layout code."""
    import json

    key = _layout_key(group, motif)
    try:
        with open(LAYOUT_CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    except (OSError, ValueError):
        cache = {}
    if key not in cache:
        cache[key] = list(_layout(group, motif))
        os.makedirs(os.path.dirname(LAYOUT_CACHE), exist_ok=True)
        try:
            with open(LAYOUT_CACHE, encoding="utf-8") as f:
                cache = {**json.load(f), **cache}
        except (OSError, ValueError):
            pass
        tmp = f"{LAYOUT_CACHE}.{os.getpid()}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=0, sort_keys=True)
        os.replace(tmp, LAYOUT_CACHE)
    return tuple(cache[key])


def _layout(group, motif):
    """Of 24 turns, the one that lets the motif be largest while every copy
    keeps a clear gap from its neighbours: (size, turn)."""
    from scipy.spatial import cKDTree

    gd = group_data(group)
    B, Binv, best = gd["B"], gd["Binv"], gd["best"]
    mc = B @ gd["mf"]
    P = _outline(motif)
    gap = 0.07 * best
    copies = []
    I = np.eye(2, dtype=int)
    for A, t in gd["ops"]:
        C = B @ A @ Binv
        for m in itertools.product(range(-2, 3), repeat=2):
            if np.array_equal(A, I) and not np.any(t) and m == (0, 0):
                continue
            sv = B @ (t + np.array(m))
            if np.linalg.norm(C @ mc + sv - mc) < 2.6 * best:
                copies.append((C, sv))
    winner = (0.0, 0.0)
    for k in range(24):
        a = 2 * math.pi * k / 24
        R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
        Q = P @ R.T

        def clear(s):
            base = mc + s * Q
            tree = cKDTree(base)
            for C, sv in copies:
                if tree.query(base @ C.T + sv)[0].min() < gap:
                    return False
            return True

        lo, hi = 0.15 * best, 1.2 * best
        if not clear(lo):
            continue
        for _ in range(14):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if clear(mid) else (lo, mid)
        if lo > winner[0] + 1e-9:
            winner = (lo, a)
    assert winner[0] > 0, (group, motif)
    return winner


def _orbit_rep(name, c, reps):
    """If centre c is the image of a known representative under some op,
    return (rep centre, rep phi, the op's matrix A)."""
    for rc, rphi in reps.values():
        for A, t in GROUPS[name].ops:
            d = (A @ rc + t - c) % 1.0
            if np.all(np.minimum(d, 1 - d) < 1e-6):
                return rc, rphi, A
    return None


def group_jewels(group, hue=0.0):
    """The group's jewel and its companion stone (for the motif's second tone)."""
    i = list(GROUPS).index(group)
    return (_hue_shift(_rgb(JEWELS[i % len(JEWELS)]), hue),
            _hue_shift(0.75 * _rgb(JEWELS[(i + 2) % len(JEWELS)]) + 0.25 * _rgb(PALETTE["ivory"]), hue))


def _line(B, p, d):
    """A lattice class of lines: point, unit direction (Cartesian), spacing."""
    P, U = B @ p, B @ d
    U = U / np.linalg.norm(U)
    nrm = np.array([-U[1], U[0]])
    proj = [abs(nrm @ (B @ np.array(m, float))) for m in itertools.product(range(-3, 4), repeat=2)]
    return P, U, min(v for v in proj if v > 1e-6)


def _motif_place(name):
    """The point of the cell farthest from all its images under the group:
    the motif sits there, clear of mirrors and rotation centres."""
    g = GROUPS[name]
    B = BASIS[g.lattice]
    n = 96
    u = (np.arange(n) + 0.5) / n
    X = np.stack(np.meshgrid(u, u, indexing="ij"), -1).reshape(-1, 2)
    best = np.full(len(X), np.inf)
    I = np.eye(2, dtype=int)
    for A, t in g.ops:
        for m in itertools.product(range(-2, 3), repeat=2):
            if np.array_equal(A, I) and not np.any(t) and m == (0, 0):
                continue
            Y = X @ A.T + t + np.array(m)
            best = np.minimum(best, np.linalg.norm((Y - X) @ B.T, axis=1))
    # among the near-best, prefer one near a pleasant generic point
    score = best - 0.02 * np.linalg.norm((X - np.array([0.38, 0.29])) @ B.T, axis=1)
    i = int(np.argmax(score))
    return X[i], float(best[i])


# ------------------------------------------------------------------ shaders
VS = """
#version 330
in vec2 in_pos;
void main(){ gl_Position = vec4(in_pos, 0.0, 1.0); }
"""

COMMON = """
uniform vec2 res; uniform vec2 anchor; uniform float scale; uniform float rot; uniform vec2 offset;
vec2 toPattern(vec2 px){ vec2 v = vec2(px.x - anchor.x, anchor.y - px.y) / scale; return offset + rot2(v, rot); }
vec2 toScreen(vec2 q){ vec2 v = rot2(q - offset, -rot) * scale; return vec2(anchor.x + v.x, anchor.y - v.y); }
float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
"""

PATTERN_FS = """
uniform vec4 Bm; uniform vec4 Bi;
uniform int nops; uniform vec4 opA[12]; uniform vec2 opT[12]; uniform vec4 opAi[12]; uniform vec3 opRGB[12];
uniform vec3 jewelA; uniform vec3 jewelB; uniform int perCopy; uniform float pattern;
uniform vec2 mf; uniform float msize; uniform float mang; uniform int nb;
uniform float growR; uniform float growW; uniform float time;
uniform float overlay; uniform float safeY; uniform float band; uniform int ss; uniform int parts;
uniform int nrot; uniform vec3 rotC[16]; uniform float rotPhi[16]; uniform float glyphR;
uniform int nmir; uniform vec4 mirL[12]; uniform float mirS[12];
uniform int ngl; uniform vec4 glL[12]; uniform float glS[12];
out vec4 o;

const vec3 BG = vec3(0.051, 0.063, 0.141);
const vec3 GOLD = vec3(0.910, 0.710, 0.290);
const vec3 TEAL = vec3(0.235, 0.776, 0.753);
const vec3 IVORY = vec3(0.953, 0.918, 0.847);
const vec3 INK = vec3(0.020, 0.024, 0.060);

vec2 mul(vec4 A, vec2 v){ return vec2(A.x*v.x + A.y*v.y, A.z*v.x + A.w*v.y); }
float mot(vec2 rel){ return motif(rot2(rel, -mang) / msize) * msize; }

vec3 shade(vec2 px){
    vec2 q = toPattern(px);
    vec2 f = mul(Bi, q);
    float d1 = 1e9, d2 = 1e9; int k1 = 0; vec2 m1 = vec2(0.0); vec2 l1 = vec2(0.0);
    for (int k = 0; k < 12; k++) {
        if (k >= nops) break;
        vec2 g = mul(opA[k], f) + opT[k];
        vec2 base = floor(g - mf + 0.5);
        for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) {
            if (abs(i) > nb || abs(j) > nb) continue;
            vec2 m = base + vec2(float(i), float(j));
            vec2 lp = rot2(mul(Bm, g - m - mf), -mang) / msize;   // the copy's own coordinates
            float d = motif(lp) * msize;
            if (d < d1) { d2 = d1; d1 = d; k1 = k; m1 = m; l1 = lp; } else if (d < d2) { d2 = d; }
        }
    }
    // growth: a copy appears when the growth front passes its centre
    vec2 fc = mul(opAi[k1], mf + m1 - opT[k1]);
    float dist = length(mul(Bm, fc - mf));
    float rev = clamp((growR - dist) / growW, 0.0, 1.0);
    float e = rev * rev * (3.0 - 2.0 * rev);
    // colour: alike for every copy (group-invariant), or per copy if asked;
    // the second tone sits on the motif's tail end, so it moves with the motif
    vec3 jewel = perCopy == 1 ? opRGB[k1] : jewelA;
    vec3 accent = perCopy == 1 ? mix(opRGB[k1], IVORY, 0.45) : jewelB;
    float tail = smoothstep(-0.10, -0.42, l1.x);
    float px1 = 1.0 / scale;
    float breathe = 1.0 + 0.10 * sin(6.2831853 * time / 6.0);

    float gap = d2 - d1;
    vec3 col = BG + jewel * 0.075 * e * (0.35 + 0.65 * smoothstep(0.0, 0.45 * msize, gap));
    col = mix(col, BG * 0.55, e * 0.7 * (1.0 - smoothstep(0.4 * px1, 1.6 * px1, gap)));
    float d = d1 + (1.0 - e) * 0.7 * msize;
    col += jewel * 0.32 * breathe * e * exp(-max(d, 0.0) / (0.20 * msize));
    float inside = smoothstep(0.75 * px1, -0.75 * px1, d);
    float depth = clamp(-d / (0.30 * msize), 0.0, 1.0);
    vec3 tone = mix(jewel, accent, 0.85 * tail) * (0.92 + 0.16 * smoothstep(-0.6, 0.6, l1.y));
    vec3 body = tone * (1.12 - 0.28 * depth) + IVORY * 0.16 * (1.0 - depth) * (1.0 - depth);
    col = mix(col, body, inside * e);
    float hw = max(0.6 * px1, 0.014 * msize);
    float rim = 1.0 - smoothstep(hw - 0.6 * px1, hw + 0.6 * px1, abs(d + hw));
    col = mix(col, GOLD * 1.12, rim * e * 0.92);
    return col;
}

float sdPoly(vec2 p, float r, float n){
    float an = 3.14159265 / n;
    vec2 acs = vec2(cos(an), sin(an));
    float bn = mod(atan(p.x, p.y), 2.0 * an) - an;
    p = length(p) * vec2(cos(bn), abs(sin(bn)));
    p -= r * acs;
    p.y += clamp(-p.y, 0.0, r * acs.y);
    return length(p) * sign(p.x);
}

float glyph(vec2 lp, float n, float phi){
    if (n < 2.5) {
        vec2 p = rot2(lp, -phi);
        float L = 1.40 * glyphR, W = 0.60 * glyphR;
        float R = 0.5 * (W + L*L/W), off = 0.5 * (L*L/W - W);
        return max(length(p - vec2(0.0, off)), length(p + vec2(0.0, off))) - R;
    }
    vec2 p = rot2(lp, 1.5707963 - phi);
    float r = n < 3.5 ? 1.55 * glyphR : (n < 4.5 ? 1.30 * glyphR : 1.18 * glyphR);
    return sdPoly(p, r, n);
}

vec3 lines(vec3 col, vec2 q, vec2 px, vec4 L, float S, vec3 ink, bool dashed, float wf){
    vec2 P = L.xy, U = L.zw, N = vec2(-U.y, U.x);
    float s = dot(q - P, N);
    s -= S * floor(s / S + 0.5);
    float dp = abs(s) * scale;
    float lw = clamp(0.0060 * scale, 1.0, 2.2) * wf;
    float a = overlay * wf * (1.0 - smoothstep(safeY - 30.0, safeY, px.y));
    if (dashed) {
        float period = max(16.0, 0.10 * scale);
        float ph = fract(dot(q - P, U) * scale / period);
        float dd = (abs(ph - 0.3) - 0.3) * period;
        a *= smoothstep(0.8, -0.8, dd);
    }
    col = mix(col, INK, 0.6 * a * (1.0 - smoothstep(lw + 0.5, lw + 2.8, dp)));
    col = mix(col, ink, a * (1.0 - smoothstep(lw - 0.6, lw + 0.6, dp)));
    return col;
}

vec3 addOverlay(vec3 col, vec2 px){
    vec2 q = toPattern(px);
    vec2 f = mul(Bi, q);
    if ((parts & 4) != 0) for (int k = 0; k < 12; k++) { if (k >= ngl) break; col = lines(col, q, px, glL[k], glS[k], TEAL, true, 0.8); }
    if ((parts & 2) != 0) for (int k = 0; k < 12; k++) { if (k >= nmir) break; col = lines(col, q, px, mirL[k], mirS[k], GOLD, false, 1.0); }
    if ((parts & 1) != 0) for (int k = 0; k < 16; k++) {
        if (k >= nrot) break;
        vec2 d = f - rotC[k].xy;
        d -= floor(d + 0.5);
        vec2 v = mul(Bm, d);
        float ys = toScreen(q - v).y;
        float a = overlay * step(ys, safeY - 1.6 * glyphR);   // a glyph is drawn whole or not at all
        if (a <= 0.0) continue;
        float sd = glyph(rot2(v, -rot) * scale, rotC[k].z, rotPhi[k] - rot);
        col = mix(col, INK, a * 0.55 * (1.0 - smoothstep(0.0, 3.0, sd)));
        col = mix(col, INK, a * smoothstep(0.6, -0.6, sd));
        col = mix(col, IVORY, a * smoothstep(0.6, -0.6, sd + 2.2));
    }
    return col;
}

void main(){
    vec2 fc = vec2(gl_FragCoord.x, res.y - gl_FragCoord.y);
    vec3 c = vec3(0.0);
    if (pattern > 0.0) {
        for (int a = 0; a < 4; a++) for (int b = 0; b < 4; b++) {
            if (a >= ss || b >= ss) continue;
            c += shade(fc + (vec2(float(a), float(b)) + 0.5) / float(ss) - 0.5);
        }
        c /= float(ss * ss);
    }
    c = mix(BG, c, pattern);
    if (overlay > 0.0) c = addOverlay(c, fc);
    c *= 1.0 - band * smoothstep(safeY - 0.07 * res.y, safeY + 0.02 * res.y, fc.y);
    c += (hash(fc) - 0.5) / 255.0;
    o = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""

MASK_FS = """
uniform vec2 res;
out vec4 o;
void main(){
    vec2 p = (gl_FragCoord.xy / res * 2.0 - 1.0) * 1.1;
    o = vec4(vec3(motif(p) < 0.0 ? 1.0 : 0.0), 1.0);
}
"""

# tiles of the Penrose and girih tilings: a fan of triangles per tile
TILE_VS = """
#version 330
uniform vec2 res; uniform vec2 anchor; uniform float scale; uniform float rot; uniform vec2 offset;
in vec2 in_pos; in vec3 in_col; in float in_e; in float in_h; in vec2 in_c; in float in_k;
out vec3 v_col; out float v_e; out float v_h; out vec2 v_c; out float v_k; out vec2 v_px; out vec2 v_w;
vec2 rot2(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c*p.x - s*p.y, s*p.x + c*p.y); }
void main(){
    vec2 v = rot2(in_pos - offset, -rot) * scale;
    vec2 px = vec2(anchor.x + v.x, anchor.y - v.y);
    gl_Position = vec4(px.x / res.x * 2.0 - 1.0, 1.0 - px.y / res.y * 2.0, 0.0, 1.0);
    v_col = in_col; v_e = in_e; v_h = in_h; v_c = in_c; v_k = in_k; v_px = px; v_w = in_pos;
}
"""

TILE_FS = """
#version 330
uniform float scale; uniform float time; uniform float revealR; uniform float glowAmt; uniform float rimAmt;
uniform float waveK; uniform float edgeR;
in vec3 v_col; in float v_e; in float v_h; in vec2 v_c; in float v_k; in vec2 v_px; in vec2 v_w;
out vec4 o;
const vec3 GOLD = vec3(0.910, 0.710, 0.290);
void main(){
    float dpx = v_e * v_h * scale;                     // distance to the tile's edge, in pixels
    float r = length(v_c);
    float rev = clamp((revealR - r) / 1.5, 0.0, 1.0) * (1.0 - smoothstep(edgeR - 2.5, edgeR, length(v_w)));
    float wave = 1.0 + 0.16 * sin(r * waveK - time * 0.9) + 0.05 * sin(6.2831853 * v_k + time * 0.5);
    vec3 col = v_col * (0.55 + 0.45 * exp(-dpx / (0.22 * v_h * scale + 1.0))) * wave;
    col += v_col * glowAmt * exp(-dpx / 5.0);
    float hw = max(0.7, 0.012 * scale);
    col = mix(col, GOLD * 1.1, rimAmt * (1.0 - smoothstep(hw - 0.7, hw + 0.7, dpx)));
    o = vec4(col * rev, rev);
}
"""

STRAP_VS = """
#version 330
uniform vec2 res; uniform vec2 anchor; uniform float scale; uniform float rot; uniform vec2 offset;
in vec2 in_pos; in float in_a; in vec2 in_c;
out float v_a; out vec2 v_c; out vec2 v_w;
vec2 rot2(vec2 p, float a){ float c = cos(a), s = sin(a); return vec2(c*p.x - s*p.y, s*p.x + c*p.y); }
void main(){
    vec2 v = rot2(in_pos - offset, -rot) * scale;
    vec2 px = vec2(anchor.x + v.x, anchor.y - v.y);
    gl_Position = vec4(px.x / res.x * 2.0 - 1.0, 1.0 - px.y / res.y * 2.0, 0.0, 1.0);
    v_a = in_a; v_c = in_c; v_w = in_pos;
}
"""

STRAP_FS = """
#version 330
uniform float scale; uniform float time; uniform float revealR; uniform float halfW; uniform float edgeR;
uniform int outline;
in float v_a; in vec2 v_c; in vec2 v_w;
out vec4 o;
const vec3 GOLD = vec3(0.910, 0.710, 0.290);
const vec3 IVORY = vec3(0.953, 0.918, 0.847);
void main(){
    float r = length(v_c);
    float rev = clamp((revealR - r) / 1.5, 0.0, 1.0) * (1.0 - smoothstep(edgeR - 2.5, edgeR, length(v_w)));
    float x = abs(v_a) * halfW * scale;                  // pixels from the strap's centre line
    float w = halfW * scale;
    float shimmer = 0.5 + 0.5 * sin(r * 1.3 - time * 1.1);
    vec3 col = mix(GOLD, IVORY, 0.30 + 0.40 * shimmer) * (1.0 - 0.25 * x / w);
    if (outline == 1) { col = vec3(0.02, 0.02, 0.06); }
    else { w = max(w - 1.8, 0.6 * w); }
    float a = (1.0 - smoothstep(w - 0.6, w + 0.6, x)) * rev;
    o = vec4(col * a, a);
}
"""


# ------------------------------------------------------------------ context
_CTX = None


def _context():
    global _CTX
    if _CTX is None:
        _CTX = moderngl.create_standalone_context(require=330)
    return _CTX


def _pad(a, n, width):
    out = np.zeros((n, width), "f4")
    a = np.asarray(a, "f4").reshape(-1, width) if len(a) else np.zeros((0, width), "f4")
    out[:len(a)] = a
    return out.tobytes()


class Renderer:
    """Off-screen renderer; every method returns uint8 RGB, top row first."""

    def __init__(self, w=1920, h=1080):
        self.w, self.h = int(w), int(h)
        ctx = self.ctx = _context()
        self.fbo = ctx.framebuffer(color_attachments=[ctx.renderbuffer((self.w, self.h), 4)])
        samples = min(8, ctx.max_samples)
        self.msfbo = ctx.framebuffer(color_attachments=[ctx.renderbuffer((self.w, self.h), 4, samples=samples)])
        self.quad = ctx.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
        self._progs = {}

    # ---------------------------------------------------------- helpers
    def _program(self, key, fs, vs=VS):
        if key not in self._progs:
            self._progs[key] = self.ctx.program(vertex_shader=vs, fragment_shader=fs)
        return self._progs[key]

    @staticmethod
    def _set(prog, name, value):
        if name in prog:
            prog[name].value = value

    @staticmethod
    def _write(prog, name, data):
        if name in prog:
            prog[name].write(data)

    def _read(self, fbo):
        data = fbo.read(components=3, alignment=1)
        return np.frombuffer(data, np.uint8).reshape(self.h, self.w, 3)[::-1].copy()

    def default_anchor(self):
        return (self.w / 2, self.h * (1 - SAFE_BOTTOM) / 2)

    def default_scale(self, group, motif=None):
        msize = layout(group, motif or DEFAULT_MOTIF[group])[0]
        return float(np.clip(0.11 * self.h / msize, self.h / 3.4, self.h / 1.5))

    def pattern_xy(self, px, py, scale, offset, rot=0.0, anchor=None):
        """Screen pixel centres -> pattern (Cartesian) coordinates."""
        ax, ay = anchor or self.default_anchor()
        x = (np.asarray(px, float) + 0.5 - ax) / scale
        y = (ay - (np.asarray(py, float) + 0.5)) / scale
        c, s = math.cos(rot), math.sin(rot)
        return np.stack([c * x - s * y + offset[0], s * x + c * y + offset[1]], -1)

    # ---------------------------------------------------------- wallpaper
    def frame(self, group, motif=None, t=0.0, *, grow=1.0, scale=None, offset=None, overlay=0.0,
              hue=0.0, rot=0.0, anchor=None, copies_coloured=False, band=0.45, parts=7, ss=2,
              safe=True, pattern=1.0):
        """One frame of `group`'s pattern built from `motif`.

        grow 0..1 reveals copies outward from the central motif (at 0 only it
        shows); overlay 0..1 fades in the symmetry elements (`parts` bits:
        1 rotation centres, 2 mirrors, 4 glides); scale is pixels per unit of
        the lattice (default frames the motif at a readable size); offset is
        the pattern point placed at the anchor (default: the central motif);
        the anchor defaults to the middle of the picture above the caption
        band; hue turns the group's jewel colours; band darkens the caption
        band.  copies_coloured=True colours each copy by the move that made it
        (for explaining the moves only: that colouring is not invariant, so
        never use it where the pattern itself is the subject).  safe=False
        lets the overlay into the caption band; pattern=0 draws the overlay
        alone on the background.
        """
        gd = group_data(group)
        motif = motif or DEFAULT_MOTIF[group]
        msize, mang = layout(group, motif)
        prog = self._program(("pat", motif), "#version 330\n" + LIB + MOTIFS[motif] + COMMON + PATTERN_FS)
        B, Binv = gd["B"], gd["Binv"]
        mc = B @ gd["mf"]
        scale = float(scale or self.default_scale(group, motif))
        offset = np.asarray(mc if offset is None else offset, float)
        anchor = anchor or self.default_anchor()

        corners = self.pattern_xy(np.array([0, self.w, 0, self.w]), np.array([0, 0, self.h, self.h]),
                                  scale, offset, rot, anchor)
        rmax = float(np.max(np.linalg.norm(corners - mc, axis=1))) + 2 * msize
        growW = 0.9 * gd["best"]
        growR = growW + float(np.clip(grow, 0, 1)) * (rmax + growW)

        ops = gd["ops"]
        S = self._set
        S(prog, "res", (self.w, self.h))
        S(prog, "anchor", tuple(map(float, anchor)))
        S(prog, "scale", scale)
        S(prog, "rot", float(rot))
        S(prog, "offset", tuple(map(float, offset)))
        S(prog, "Bm", tuple(B.reshape(-1)))
        S(prog, "Bi", tuple(Binv.reshape(-1)))
        S(prog, "nops", len(ops))
        self._write(prog, "opA", _pad([A.reshape(-1) for A, _ in ops], MAXOPS, 4))
        self._write(prog, "opT", _pad([tt for _, tt in ops], MAXOPS, 2))
        self._write(prog, "opAi", _pad([np.round(np.linalg.inv(A)).reshape(-1) for A, _ in ops], MAXOPS, 4))
        self._write(prog, "opRGB", _pad([_hue_shift(c, hue) for c in gd["cols"]], MAXOPS, 3))
        S(prog, "mf", tuple(gd["mf"]))
        S(prog, "msize", msize)
        S(prog, "mang", mang)
        # neighbour cells to search: every copy that can reach the pixel
        # (silhouette within 1.1 units, plus room for the tile seams)
        reach = 1.15 * msize + 0.1 * gd["best"]
        S(prog, "nb", int(math.floor(0.5 + reach * np.abs(Binv).sum(1).max() + 1e-9)))
        S(prog, "growR", growR)
        S(prog, "growW", growW)
        ja, jb = group_jewels(group, hue)
        S(prog, "jewelA", tuple(ja))
        S(prog, "jewelB", tuple(jb))
        S(prog, "perCopy", int(bool(copies_coloured)))
        S(prog, "pattern", float(np.clip(pattern, 0, 1)))
        S(prog, "time", float(t))
        S(prog, "overlay", float(np.clip(overlay, 0, 1)))
        S(prog, "safeY", self.h * (1 - SAFE_BOTTOM) if safe else 1e9)
        S(prog, "band", float(band))
        S(prog, "ss", int(ss))
        S(prog, "parts", int(parts))
        rots = gd["rots"]
        S(prog, "nrot", len(rots))
        self._write(prog, "rotC", _pad([(c[0], c[1], n) for c, n, _ in rots], MAXROT, 3))
        self._write(prog, "rotPhi", _pad([phi for _, _, phi in rots], MAXROT, 1))
        S(prog, "glyphR", float(np.clip(0.07 * scale, 10.0, 22.0)))
        for key, lines in (("mir", gd["mirrors"]), ("gl", gd["glides"])):
            S(prog, "n" + key, len(lines))
            self._write(prog, key + "L", _pad([(P[0], P[1], U[0], U[1]) for P, U, _ in lines], MAXLINES, 4))
            self._write(prog, key + "S", _pad([Sp for _, _, Sp in lines], MAXLINES, 1))

        vao = self.ctx.vertex_array(prog, [(self.quad, "2f", "in_pos")])
        self.fbo.use()
        vao.render(moderngl.TRIANGLE_STRIP)
        vao.release()
        return self._read(self.fbo)

    def motif_mask(self, motif, size=256):
        """The motif alone, as a boolean image (for the symmetry tests)."""
        prog = self._program(("mask", motif), "#version 330\n" + LIB + MOTIFS[motif] + MASK_FS)
        fbo = self.ctx.framebuffer(color_attachments=[self.ctx.renderbuffer((size, size), 4)])
        self._set(prog, "res", (size, size))
        vao = self.ctx.vertex_array(prog, [(self.quad, "2f", "in_pos")])
        fbo.use()
        vao.render(moderngl.TRIANGLE_STRIP)
        data = np.frombuffer(fbo.read(components=3, alignment=1), np.uint8).reshape(size, size, 3)
        vao.release()
        fbo.release()
        return data[::-1, :, 0] > 127

    # ---------------------------------------------------------- tilings
    def _draw_tiles(self, tiles, straps, t, scale, offset, rot, reveal, rim, glow, wave_k, strap_w, bg,
                    edge=1e6):
        ctx = self.ctx
        anchor = self.default_anchor()
        far = float(np.max(np.linalg.norm(self.pattern_xy(
            np.array([0, self.w, 0, self.w]), np.array([0, 0, self.h, self.h]), scale, offset, rot, anchor), axis=1)))
        revealR = -1.5 + float(np.clip(reveal, 0, 1)) * (far + 3.0)
        self.msfbo.use()
        ctx.clear(*bg, 1.0)
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        tile_p, strap_p = self._program("tile", TILE_FS, TILE_VS), self._program("strap", STRAP_FS, STRAP_VS)
        fmt_t, names_t = "2f 3f 1f 1f 2f 1f", ["in_pos", "in_col", "in_e", "in_h", "in_c", "in_k"]
        fmt_s, names_s = "2f 1f 2f", ["in_pos", "in_a", "in_c"]
        # straps: every dark outline first, then every core, so joints close cleanly
        for prog, data, fmt, names, outline in ((tile_p, tiles, fmt_t, names_t, 0),
                                                (strap_p, straps, fmt_s, names_s, 1),
                                                (strap_p, straps, fmt_s, names_s, 0)):
            if data is None or not len(data):
                continue
            self._set(prog, "outline", outline)
            for k, v in (("res", (self.w, self.h)), ("anchor", anchor), ("scale", scale), ("rot", rot),
                         ("offset", tuple(offset)), ("time", float(t)), ("revealR", revealR),
                         ("glowAmt", glow), ("rimAmt", rim), ("waveK", wave_k), ("halfW", strap_w),
                         ("edgeR", float(edge))):
                self._set(prog, k, v)
            buf = ctx.buffer(np.asarray(data, "f4").tobytes())
            vao = ctx.vertex_array(prog, [(buf, fmt, *names)])
            vao.render(moderngl.TRIANGLES)
            vao.release()
            buf.release()
        ctx.disable(moderngl.BLEND)
        ctx.copy_framebuffer(self.fbo, self.msfbo)
        img = self._read(self.fbo).astype(np.float32)
        img += (np.random.default_rng(0).random(img.shape[:2])[..., None] - 0.5)
        return np.clip(img, 0, 255).astype(np.uint8)

    def penrose(self, t=0.0, *, scale=None, offset=(0.0, 0.0), rot=None, reveal=1.0, hue=0.0, spin=0.012):
        """Penrose rhomb tiling (P3) from de Bruijn's pentagrid, five-fold
        symmetric about the origin; it turns slowly and a light wave runs out
        from the centre."""
        scale = float(scale or self.h / 13.0)
        rot = (math.radians(9) if rot is None else rot) + spin * t
        far = math.hypot(self.w, self.h) / 2 / scale + math.hypot(*offset) + 2
        thick = _hue_shift(_rgb("#2f6bd0") * 0.75 + _rgb("#3cc6c0") * 0.25, hue)
        thin = _hue_shift(_rgb("#e8b54a") * 0.55 + _rgb("#e26d7d") * 0.45, hue)
        data = []
        for verts, kind, key in penrose_tiles(far):
            data.append(_fan(verts, (thick if kind else thin) * (0.62 if kind else 0.72), key))
        tiles = np.concatenate(data) if data else None
        return self._draw_tiles(tiles, None, t, scale, offset, rot, reveal, rim=0.95, glow=0.25,
                                wave_k=0.55, strap_w=0.0, bg=_rgb(PALETTE["indigo"]))

    def girih(self, t=0.0, *, scale=None, offset=(0.0, 0.0), rot=None, reveal=1.0, hue=0.0, spin=0.010,
              growth=None):
        """Girih tiles (decagon, pentagon, hexagon, bowtie, rhombus) grown with
        five-fold symmetry around a central decagon, with their strapwork."""
        scale = float(scale or self.h / 12.0)
        rot = (math.radians(90) if rot is None else rot) + spin * t
        tiles, straps = girih_patch(**(growth or {}))
        colours = {k: _hue_shift(_rgb(c), hue) * f for k, (c, f) in GIRIH_COLOURS.items()}
        tdata = np.concatenate([_fan(v, colours[k], i * 0.618 % 1) for i, (k, v) in enumerate(tiles)])
        sdata = np.concatenate([_strap(a, b, GIRIH_STRAP) for a, b in straps])
        return self._draw_tiles(tdata, sdata, t, scale, offset, rot, reveal, rim=0.35, glow=0.12,
                                wave_k=0.45, strap_w=GIRIH_STRAP, bg=_rgb(PALETTE["indigo"]) * 0.8,
                                edge=GIRIH_RADIUS - 1.8)


# ------------------------------------------------------------------ tile geometry
def _fan(verts, col, key):
    """Triangles from the tile's centre to each edge; e is 1 at the centre and
    0 on the edge, h the centre's distance from that edge."""
    verts = np.asarray(verts, float)
    c = verts.mean(0)
    rows = []
    for i in range(len(verts)):
        a, b = verts[i], verts[(i + 1) % len(verts)]
        e = b - a
        h = abs(e[0] * (c - a)[1] - e[1] * (c - a)[0]) / np.linalg.norm(e)
        for p, ev in ((c, 1.0), (a, 0.0), (b, 0.0)):
            rows.append([p[0], p[1], *col, ev, h, c[0], c[1], key])
    return np.array(rows, "f4")


def _strap(a, b, hw):
    """A strap from a to b as two triangles, extended by its half width so
    that joints close."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    n = np.array([-u[1], u[0]]) * hw
    a, b = a - u * hw * 0.9, b + u * hw * 0.9
    c = (a + b) / 2
    quad = [(a - n, -1), (a + n, 1), (b + n, 1), (a - n, -1), (b + n, 1), (b - n, -1)]
    return np.array([[p[0], p[1], s, c[0], c[1]] for p, s in quad], "f4")


@functools.lru_cache(maxsize=8)
def _penrose_cached(n):
    """P3 rhombs from the pentagrid with all offsets 1/5 (five-fold symmetric
    about the origin): tiles with grid index |k| <= n."""
    e = np.array([[math.cos(2 * math.pi * j / 5), math.sin(2 * math.pi * j / 5)] for j in range(5)])
    gam = np.full(5, 0.2)
    ks = np.arange(-n, n + 1)
    out = []
    for r, s in itertools.combinations(range(5), 2):
        kr, kss = np.meshgrid(ks, ks, indexing="ij")
        kr, kss = kr.ravel(), kss.ravel()
        M = np.array([e[r], e[s]])
        rhs = np.stack([kr - gam[r], kss - gam[s]], 1)
        z = np.linalg.solve(M, rhs.T).T                     # grid intersections
        K = np.ceil(z @ e.T + gam)                          # the mesh cell index
        K[:, r], K[:, s] = kr, kss
        v0 = K @ e
        quad = np.stack([v0, v0 + e[r], v0 + e[r] + e[s], v0 + e[s]], 1)
        thick = (s - r) in (1, 4)
        for q in quad:
            out.append((q, thick))
    return out


def penrose_tiles(radius):
    n = int(radius / 2.2) + 3
    res = []
    for q, thick in _penrose_cached(n):
        c = q.mean(0)
        if np.linalg.norm(c) < radius:
            # counter-clockwise order
            area = sum(q[i][0] * q[(i + 1) % 4][1] - q[(i + 1) % 4][0] * q[i][1] for i in range(4))
            res.append((q if area > 0 else q[::-1], thick, (math.sin(c[0] * 12.9 + c[1] * 78.2) * 43758.5) % 1))
    return res


# ------------------------------------------------------------------ girih
GIRIH = {
    "decagon": [144] * 10,
    "pentagon": [108] * 5,
    "hexagon": [72, 144, 144, 72, 144, 144],
    "bowtie": [72, 72, 216, 72, 72, 216],
    "rhombus": [72, 108, 72, 108],
}
GIRIH_COLOURS = {   # (colour, brightness): lapis, turquoise, ochre, terracotta, amethyst
    "decagon": ("#2a52b8", 0.55), "pentagon": ("#2aa6a0", 0.55), "hexagon": ("#c99434", 0.50),
    "bowtie": ("#c4566a", 0.55), "rhombus": ("#7a5cc4", 0.55),
}
GIRIH_STRAP = 0.045
GIRIH_RADIUS = 10.0


def _unit(deg):
    a = math.radians(deg)
    return np.array([math.cos(a), math.sin(a)])


def _key(p):
    return (round(float(p[0]), 4) + 0.0, round(float(p[1]), 4) + 0.0)


def _poly(kind, corner, pos, d1):
    """Vertices (CCW) and edge directions of a girih tile whose corner
    `corner` is at pos with its next edge leaving along direction d1."""
    ang = GIRIH[kind]
    n = len(ang)
    verts, dirs = [None] * n, [None] * n
    i, d, p = corner, d1, np.asarray(pos, float)
    for _ in range(n):
        verts[i], dirs[i] = p, d % 360
        p = p + _unit(d)
        i = (i + 1) % n
        d = d + 180 - ang[i]
    return verts, dirs


def _convex_parts(kind, verts):
    if kind == "bowtie":
        v = verts
        return [[v[5], v[0], v[1], v[2]], [v[2], v[3], v[4], v[5]]]
    return [verts]


def _sat_overlap(P, Q, eps=1e-6):
    for poly in (P, Q):
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            n = np.array([a[1] - b[1], b[0] - a[0]])
            pa = [float(n @ p) for p in P]
            pb = [float(n @ p) for p in Q]
            if max(pa) <= min(pb) + eps or max(pb) <= min(pa) + eps:
                return False
    return True


class _Girih:
    def __init__(self, radius):
        self.R = radius
        self.tiles = []          # (kind, verts, dirs)
        self.sectors = {}        # vertex key -> list of (start, angle, tile)
        self.pos = {}

    def sectors_at(self, k):
        return self.sectors.get(k, [])

    def free(self, k):
        """Free angular intervals at a vertex as (start, length)."""
        occ = sorted((s % 360, a) for s, a, _ in self.sectors_at(k))
        if not occ:
            return [(0, 360)]
        out = []
        for i, (s, a) in enumerate(occ):
            end = (s + a) % 360
            nxt = occ[(i + 1) % len(occ)][0]
            gap = (nxt - end) % 360
            if gap:
                out.append((end, gap))
        return out

    def fits(self, kind, verts, dirs, extra=()):
        parts = _convex_parts(kind, verts)
        c = np.mean(verts, 0)
        for other in list(self.tiles) + list(extra):
            if np.linalg.norm(np.mean(other[1], 0) - c) > 4.0:
                continue
            for P in parts:
                for Q in _convex_parts(other[0], other[1]):
                    if _sat_overlap(P, Q):
                        return False
        # vertex sectors: no overlap, no gap narrower than the smallest corner
        ang = GIRIH[kind]
        for i, v in enumerate(verts):
            k = _key(v)
            secs = [(s, a) for s, a, _ in self.sectors_at(k)]
            for ok, ov, od in extra:
                for j, w in enumerate(ov):
                    if _key(w) == k:
                        secs.append((od[j], GIRIH[ok][j]))
            secs.append((dirs[i], ang[i]))
            if sum(a for _, a in secs) > 360:
                return False
            occ = sorted((s % 360, a) for s, a in secs)
            for j, (s, a) in enumerate(occ):
                nxt = occ[(j + 1) % len(occ)][0] + (360 if j == len(occ) - 1 else 0)
                gap = nxt - (s + a)
                if gap < 0 or 0 < gap < 72:
                    return False
        # edge-to-edge: no vertex in the middle of another tile's edge
        for other in list(self.tiles) + list(extra):
            ov = other[1]
            if np.linalg.norm(np.mean(ov, 0) - c) > 4.0:
                continue
            for P, Q in ((verts, ov), (ov, verts)):
                for j in range(len(Q)):
                    A, Bv = Q[j], Q[(j + 1) % len(Q)]
                    if any(_on_segment(p, A, Bv) for p in P):
                        return False
        return True

    def add(self, kind, verts, dirs):
        idx = len(self.tiles)
        self.tiles.append((kind, verts, dirs))
        for i, v in enumerate(verts):
            k = _key(v)
            self.sectors.setdefault(k, []).append((dirs[i], GIRIH[kind][i], idx))
            self.pos[k] = v

    def pop(self):
        kind, verts, dirs = self.tiles.pop()
        idx = len(self.tiles)
        for v in verts:
            k = _key(v)
            self.sectors[k] = [s for s in self.sectors[k] if s[2] != idx]
            if not self.sectors[k]:
                del self.sectors[k]
                del self.pos[k]

    def open_vertex(self):
        best = None
        for k, p in self.pos.items():
            r = float(np.linalg.norm(p))
            if r > self.R:
                continue
            fr = self.free(k)
            if fr:
                cand = (round(r, 3), sum(g for _, g in fr), k)
                if best is None or cand < best:
                    best = cand
        return best


def _on_segment(p, a, b):
    ab, ap = b - a, p - a
    L = float(ab @ ab)
    s = float(ap @ ab) / L
    if s <= 1e-6 or s >= 1 - 1e-6:
        return False
    return float(np.linalg.norm(ap - s * ab)) < 1e-5


def _rotate_tile(kind, verts, dirs, k):
    a = math.radians(36 * k)
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]])
    return kind, [R @ v for v in verts], [(d + 36 * k) % 360 for d in dirs]


ORDER = ["decagon", "pentagon", "hexagon", "bowtie", "rhombus"]


def _grow_girih(radius, budget=60.0, sym=10, weights=(0.0, 0.6, 1.2, 1.8, 2.4), jitter=2.2, seed=1453):
    G = _Girih(radius)
    ring = 1 / (2 * math.sin(math.radians(18)))
    start = np.array([ring, 0.0])
    G.add(*(("decagon",) + _poly("decagon", 0, start, 108)))
    t0 = _time.monotonic()
    rng = np.random.default_rng(seed)

    def step(depth):
        if _time.monotonic() - t0 > budget:
            raise TimeoutError
        ov = G.open_vertex()
        if ov is None:
            return True
        k = ov[2]
        start, length = G.free(k)[0]
        pos = G.pos[k]
        tries = []
        for kind in ORDER:
            for corner, a in enumerate(GIRIH[kind]):
                if a <= length:
                    tries.append((kind, corner))
        # a fixed shuffle that still favours the larger tiles
        order = sorted(range(len(tries)), key=lambda i: weights[ORDER.index(tries[i][0])] + rng.random() * jitter)
        seen = set()
        for i in order:
            kind, corner = tries[i]
            verts, dirs = _poly(kind, corner, pos, start)
            sig = (kind, tuple(sorted(_key(v) for v in verts)))
            if sig in seen:
                continue
            seen.add(sig)
            orbit, keys = [], set()
            for j in range(sym):
                tk = _rotate_tile(kind, verts, dirs, j * 10 // sym)
                kk = tuple(sorted(_key(v) for v in tk[1]))
                if kk not in keys:
                    keys.add(kk)
                    orbit.append(tk)
            ok = True
            placed = []
            for tk in orbit:
                if not G.fits(*tk, extra=placed):
                    ok = False
                    break
                placed.append(tk)
            if not ok:
                continue
            for tk in placed:
                G.add(*tk)
            if step(depth + 1):
                return True
            for _ in placed:
                G.pop()
        return False

    if not step(0):
        raise RuntimeError("girih: no tiling found")
    return G


def _hankin(verts, theta=54.0):
    """Strapwork of one tile: from each edge's midpoint two rays at theta to
    the edge, paired greedily with their nearest partners."""
    n = len(verts)
    rays = []
    for i in range(n):
        a, b = verts[i], verts[(i + 1) % n]
        m = (a + b) / 2
        e = (b - a) / np.linalg.norm(b - a)
        for sgn, base in ((1, e), (-1, -e)):
            ang = math.radians(theta) * sgn
            c, s = math.cos(ang), math.sin(ang)
            d = np.array([c * base[0] - s * base[1], s * base[0] + c * base[1]])
            rays.append((m, d))
    path = _Path(verts)
    cands = []
    for i, j in itertools.combinations(range(len(rays)), 2):
        (p, d), (q, f) = rays[i], rays[j]
        if np.allclose(p, q):
            continue
        den = d[0] * f[1] - d[1] * f[0]
        w = q - p
        if abs(den) < 1e-9:
            # facing each other along one line: meet halfway
            if abs(w[0] * d[1] - w[1] * d[0]) < 1e-6 and w @ d > 0 and w @ f < 0:
                L = float(np.linalg.norm(w))
                cands.append((L / 2, i, j, (p + q) / 2))
            continue
        s = (w[0] * f[1] - w[1] * f[0]) / den
        u = (w[0] * d[1] - w[1] * d[0]) / den
        if s > 1e-6 and u > 1e-6:
            x = p + s * d
            if path.inside(x):
                cands.append((max(s, u), i, j, x))
    cands.sort(key=lambda c: c[0])
    used, segs = set(), []
    for _, i, j, x in cands:
        if i in used or j in used:
            continue
        used.update((i, j))
        segs += [(rays[i][0], x), (rays[j][0], x)]
    return segs


class _Path:
    def __init__(self, verts):
        self.v = np.asarray(verts)

    def inside(self, p):
        v, c = self.v, False
        for i in range(len(v)):
            a, b = v[i], v[i - 1]
            if (a[1] > p[1]) != (b[1] > p[1]):
                x = a[0] + (p[1] - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
                if x > p[0]:
                    c = not c
        return c


# growth settings, chosen by eye among a few for a layout that uses all five
# tiles around the central rosette: five-fold symmetry, larger tiles first
GIRIH_GROWTH = dict(sym=5, weights=(0.0, 1.0, 1.5, 1.2, 2.0), seed=3)


@functools.lru_cache(maxsize=8)
def girih_patch(radius=GIRIH_RADIUS, **growth):
    """Tiles [(kind, verts)] and straps [(a, b)] of the girih medallion."""
    G = _grow_girih(radius, **(growth or GIRIH_GROWTH))
    tiles = [(k, np.array(v)) for k, v, _ in G.tiles]
    straps = []
    for _, v in tiles:
        straps += _hankin(list(v))
    return tiles, straps


# ------------------------------------------------------------------ CLI
def _label_font(size):
    from PIL import ImageFont

    from style import FONT_EN
    try:
        return ImageFont.truetype(FONT_EN, size)
    except OSError:
        return ImageFont.load_default()


def sheet(path, overlay=1.0):
    from PIL import Image, ImageDraw

    tw, th = 640, 400
    r = Renderer(tw, th)
    img = Image.new("RGB", (tw * 6, th * 3), PALETTE["indigo"])
    font = _label_font(30)
    for i, name in enumerate(GROUPS):
        g = GROUPS[name]
        f = r.frame(name, t=0.0, grow=1.0, overlay=overlay, band=0.0, safe=False,
                    scale=r.default_scale(name) * 1.5, anchor=(tw / 2, th / 2))
        tile = Image.fromarray(f)
        d = ImageDraw.Draw(tile)
        label = f"{g.iuc}   {g.conway}"
        d.rectangle([0, th - 48, tw, th], fill=PALETTE["indigo"])
        d.text((16, th - 44), label, font=font, fill=PALETTE["ivory"])
        img.paste(tile, ((i % 6) * tw, (i // 6) * th))
    legend = Image.fromarray(r.penrose(0.0, scale=th / 9))
    img.paste(legend, (5 * tw, 2 * th))
    img.save(path)


def motif_gallery(path):
    from PIL import Image, ImageDraw

    r = Renderer(64, 64)
    s = 220
    img = Image.new("RGB", (s * 6, s * 3), PALETTE["indigo"])
    font = _label_font(22)
    for i, name in enumerate(MOTIFS):
        m = r.motif_mask(name, s)
        tile = Image.fromarray(np.where(m[..., None], np.array([243, 234, 216], np.uint8),
                                        np.array([13, 16, 36], np.uint8)).astype(np.uint8))
        ImageDraw.Draw(tile).text((8, 4), name, font=font, fill=PALETTE["gold"])
        img.paste(tile, ((i % 6) * s, (i // 6) * s))
    img.save(path)


def main():
    from PIL import Image

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sheet")
    ap.add_argument("--frame")
    ap.add_argument("--out")
    ap.add_argument("--overlay", type=float, default=0.0)
    ap.add_argument("--grow", type=float, default=1.0)
    ap.add_argument("--t", type=float, default=0.0)
    ap.add_argument("--zoom", type=float, default=1.0, help="multiply the default scale")
    ap.add_argument("--penrose")
    ap.add_argument("--girih")
    ap.add_argument("--motifs")
    a = ap.parse_args()
    for p in (a.sheet, a.out, a.penrose, a.girih, a.motifs):
        if p:
            os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    if a.sheet:
        sheet(a.sheet)
    if a.motifs:
        motif_gallery(a.motifs)
    if a.frame or a.penrose or a.girih:
        r = Renderer()
        if a.frame:
            t0 = _time.perf_counter()
            f = r.frame(a.frame, t=a.t, grow=a.grow, overlay=a.overlay,
                        scale=r.default_scale(a.frame) * a.zoom)
            print(f"{a.frame}: {(_time.perf_counter() - t0) * 1000:.0f} ms")
            Image.fromarray(f).save(a.out or f"build/{a.frame}.png")
        if a.penrose:
            Image.fromarray(r.penrose(a.t)).save(a.penrose)
        if a.girih:
            Image.fromarray(r.girih(a.t)).save(a.girih)


if __name__ == "__main__":
    main()
