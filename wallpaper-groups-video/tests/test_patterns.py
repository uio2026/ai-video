"""The ModernGL pattern renderer draws each group's pattern exactly.

Patterns are checked in a single colour (``colourful=0``): colour by orbit copy
is a decoration that the moves permute, while the shapes must be invariant.
"""
import itertools
import os
import sys

import numpy as np
import pytest
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from groups import BASIS, GROUPS, elements  # noqa: E402
from style import SAFE_BOTTOM  # noqa: E402

import motifs  # noqa: E402
import patterns  # noqa: E402

N = 512
LATTICE_GROUPS = {}
for _g in GROUPS.values():
    LATTICE_GROUPS.setdefault(_g.lattice, []).append(_g.iuc)


@pytest.fixture(scope="module")
def r512():
    return patterns.Renderer(N, N)


@pytest.fixture(scope="module")
def r1080():
    return patterns.Renderer(1920, 1080)


def view(name):
    """Pattern-space framing for the tests: about three cells across, centred
    on the lattice origin."""
    return dict(scale=N / 3.2, offset=(0.0, 0.0), anchor=(N / 2, N / 2), rot=0.0)


def plain(r, name, **kw):
    v = dict(view(name), t=0.0, grow=1.0, overlay=0.0, colourful=0.0, band=0.0)
    v.update(kw)
    return r.frame(name, **v)


def screen_xy(cart, v):
    """Pattern (Cartesian) -> screen pixel coordinates (x right, y down)."""
    c, s = np.cos(-v["rot"]), np.sin(-v["rot"])
    d = np.asarray(cart, float) - np.asarray(v["offset"], float)
    d = np.stack([c * d[..., 0] - s * d[..., 1], s * d[..., 0] + c * d[..., 1]], -1)
    return np.stack([v["anchor"][0] + d[..., 0] * v["scale"],
                     v["anchor"][1] - d[..., 1] * v["scale"]], -1)


def pattern_xy(px, py, v):
    """Screen pixel centres -> pattern (Cartesian) coordinates."""
    x = (px + 0.5 - v["anchor"][0]) / v["scale"]
    y = (v["anchor"][1] - (py + 0.5)) / v["scale"]
    c, s = np.cos(v["rot"]), np.sin(v["rot"])
    return np.stack([c * x - s * y + v["offset"][0], s * x + c * y + v["offset"][1]], -1)


def moved(img, name, A, t):
    """Resample img through the isometry x -> A x + t (fractional coordinates):
    out(p) = img(g(p)).  A lattice translation keeps the centre near itself.
    Returns the resampled image and the mask of pixels whose source is inside.
    A 2x image (see fine()) is resampled at 2x and returned at N x N."""
    k = img.shape[0] // N
    if k > 1:
        out, ok = _moved(img, name, A, t, k)
        return shrink(out, k), shrink(ok.astype(float), k) > 0.999
    return _moved(img, name, A, t, 1)


def shrink(a, k):
    return a.reshape(N, k, N, k, *a.shape[2:]).mean((1, 3))


def fine(r2, name):
    """The test view rendered at 2x (1024 x 1024)."""
    v = view(name)
    v.update(scale=v["scale"] * 2, anchor=(N, N))
    return r2.frame(name, t=0.0, grow=1.0, overlay=0.0, colourful=0.0, band=0.0, **v)


def _moved(img, name, A, t, k):
    n = N * k
    v = view(name)
    v.update(scale=v["scale"] * k, anchor=(n / 2, n / 2))
    B = BASIS[GROUPS[name].lattice]
    C = B @ A @ np.linalg.inv(B)
    s = B @ t
    q0 = pattern_xy(n / 2, n / 2, v)
    g0 = C @ q0 + s
    shift = np.round(np.linalg.solve(B, q0 - g0))
    s = s + B @ shift
    py, px = np.mgrid[0:n, 0:n].astype(float)
    q = pattern_xy(px, py, v)
    g = q @ C.T + s
    sx, sy = screen_xy(g, v)[..., 0] - 0.5, screen_xy(g, v)[..., 1] - 0.5
    out = np.stack([ndimage.map_coordinates(img[..., c].astype(float), [sy, sx], order=1)
                    for c in range(3)], -1)
    ok = (sx >= 1) & (sx <= n - 2) & (sy >= 1) & (sy <= n - 2)
    return out, ok


def central(mask):
    m = np.zeros_like(mask)
    a, b = int(N * 0.2), int(N * 0.8)
    m[a:b, a:b] = True
    return mask & m


def mad(a, b, mask):
    return float(np.abs(a.astype(float) - b.astype(float))[mask].mean()) / 255.0


@pytest.fixture(scope="module")
def r1024():
    return patterns.Renderer(2 * N, 2 * N)


@pytest.mark.parametrize("name", list(GROUPS))
def test_invariance(r512, r1024, name):
    """Rendered at 2x and resampled there, so that thin rims are not lost to
    interpolation; compared at 512 x 512."""
    img = plain(r512, name)
    assert img.shape == (N, N, 3) and img.dtype == np.uint8
    assert img.mean() > 8, "pattern is blank"
    big = fine(r1024, name)
    img = shrink(big.astype(float), 2)
    for A, t in GROUPS[name].ops:
        out, ok = moved(big, name, A, t)
        m = central(ok)
        assert m.sum() > 0.2 * N * N
        assert mad(out, img, m) < 2 / 255, f"{name}: not invariant under {A.tolist()}, {t}"


def _in_group(name, A, t):
    for A2, t2 in GROUPS[name].ops:
        if np.array_equal(A, A2):
            d = (t - t2) % 1.0
            if np.all(np.minimum(d, 1 - d) < 1e-9):
                return True
    return False


def candidates(name):
    """Moves that are not in the group: ops of every group on the same lattice,
    half-cell translations, and for the oblique lattice a half turn, a quarter
    turn and a mirror."""
    g = GROUPS[name]
    I = np.eye(2, dtype=int)
    cands = []
    for other in LATTICE_GROUPS[g.lattice]:
        cands += GROUPS[other].ops
    cands += [(I, np.array(v, float)) for v in ((0.5, 0), (0, 0.5), (0.5, 0.5))]
    out = []
    for A, t in cands:
        if not _in_group(name, A, t) and not any(np.array_equal(A, a) and np.allclose(t, b) for a, b in out):
            out.append((A, t))
    if g.lattice == "obl":
        B = BASIS["obl"]
        Binv = np.linalg.inv(B)
        for C in (np.array([[-1, 0], [0, -1]]), np.array([[0, -1], [1, 0]]), np.array([[-1, 0], [0, 1]])):
            A = Binv @ C @ B   # not integral for a quarter turn or mirror; fine for resampling
            if not (np.allclose(A, np.round(A)) and _in_group(name, np.round(A).astype(int), np.zeros(2))):
                out.append((A, np.zeros(2)))
    return out


@pytest.mark.parametrize("name", list(GROUPS))
def test_not_more_symmetric(r512, name):
    img = plain(r512, name)
    cs = candidates(name)
    assert cs, name
    for A, t in cs:
        out, ok = moved(img, name, A, t)
        m = central(ok)
        d = mad(out, img, m)
        assert d > 20 / 255, f"{name}: also symmetric under {np.round(A, 3).tolist()}, {t} (diff {d * 255:.1f}/255)"


def test_motifs_original_and_chiral():
    assert len(motifs.MOTIFS) == 17
    assert all("float motif(vec2 p)" in src for src in motifs.MOTIFS.values())
    assert set(patterns.DEFAULT_MOTIF) == set(GROUPS)
    assert len(set(patterns.DEFAULT_MOTIF.values())) == 17
    assert set(patterns.DEFAULT_MOTIF.values()) == set(motifs.MOTIFS)


def test_motif_masks_have_no_symmetry(r512):
    """Each motif alone: no mirror (any axis through its centre of mass) and no
    rotation by 360/n, n = 2..6."""
    for name in motifs.MOTIFS:
        m = r512.motif_mask(name, 256).astype(float)
        assert 0.08 < m.mean() < 0.6, name
        cy, cx = ndimage.center_of_mass(m)
        area = m.sum()
        worst = 1.0
        for ang in np.arange(0, 180, 3):
            a = np.radians(ang)
            # reflect about the axis at angle a through the centre of mass
            R = np.array([[np.cos(2 * a), np.sin(2 * a)], [np.sin(2 * a), -np.cos(2 * a)]])
            worst = min(worst, _diff(m, R, cx, cy) / area)
        for n in range(2, 7):
            a = 2 * np.pi / n
            R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
            worst = min(worst, _diff(m, R, cx, cy) / area)
        assert worst > 0.12, f"motif {name} is nearly symmetric ({worst:.3f})"


def _diff(m, R, cx, cy):
    h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    v = np.stack([xx - cx, yy - cy])
    s = np.tensordot(R, v, 1)
    out = ndimage.map_coordinates(m, [s[1] + cy, s[0] + cx], order=1)
    return np.abs(out - m).sum()


def overlay_mask(r, name, parts, **v):
    base = r.frame(name, t=0.0, grow=1.0, overlay=0.0, parts=parts, **v)
    over = r.frame(name, t=0.0, grow=1.0, overlay=1.0, parts=parts, **v)
    return np.abs(over.astype(int) - base.astype(int)).sum(-1) > 40


# the overlay leaves the caption band empty: test above it
SAFE_Y = N * (1 - SAFE_BOTTOM) - 40


def glyph_centres(mask):
    """(x, y) centres of the glyphs: pixels within 3 px are one glyph; specks
    under 20 px are ignored."""
    lab, k = ndimage.label(ndimage.binary_dilation(mask, iterations=3))
    out = []
    for i in range(1, k + 1):
        m = mask & (lab == i)
        if m.sum() >= 20:
            y, x = ndimage.center_of_mass(m)
            out.append((x, y))
    return np.array(out) if out else np.zeros((0, 2))


def expected_centres(name, v, w, h, margin, bottom=None):
    g = GROUPS[name]
    B = BASIS[g.lattice]
    pts = []
    for c, n in elements(name)["rotations"]:
        for k in itertools.product(range(-6, 7), repeat=2):
            x, y = screen_xy(B @ (c + np.array(k)), v)
            if margin < x < w - margin and margin < y < (bottom or h - margin):
                pts.append((x, y))
    return np.array(pts)


@pytest.mark.parametrize("name", [n for n in GROUPS if n not in ("p1", "pm", "pg", "cm")])
def test_overlay_positions(r512, name):
    v = view(name)
    v.update(band=0.0, colourful=0.0)
    cents = glyph_centres(overlay_mask(r512, name, 1, **v))
    exp = expected_centres(name, v, N, N, 40, bottom=SAFE_Y)
    assert len(exp) >= 3, name
    for x, y in exp:
        assert len(cents) and np.min(np.hypot(cents[:, 0] - x, cents[:, 1] - y)) <= 2.0, \
            f"{name}: no glyph at ({x:.1f}, {y:.1f})"
    inner = [c for c in cents if 40 < c[0] < N - 40 and 40 < c[1] < N - 40]
    allexp = expected_centres(name, v, N, N, 0)
    for x, y in inner:
        assert np.min(np.hypot(allexp[:, 0] - x, allexp[:, 1] - y)) <= 2.0, f"{name}: stray glyph at ({x:.1f}, {y:.1f})"


@pytest.mark.parametrize("name", [n for n in GROUPS if elements(n)["mirrors"] or elements(n)["glides"]])
def test_line_positions(r512, name):
    """Mirror (solid) and glide (dashed) lines lie on the axes from elements()."""
    v = view(name)
    v.update(band=0.0, colourful=0.0)
    B = BASIS[GROUPS[name].lattice]
    el = elements(name)
    for part, key in ((2, "mirrors"), (4, "glides")):
        if not el[key]:
            continue
        mask = overlay_mask(r512, name, part, **v)
        near = ndimage.binary_dilation(mask, iterations=2)
        hits = tries = 0
        for p, d in el[key]:
            P, U = B @ p, B @ d
            U = U / np.linalg.norm(U)
            for k in itertools.product(range(-6, 7), repeat=2):
                for s in np.linspace(-4, 4, 161):
                    x, y = screen_xy(P + B @ np.array(k) + s * U, v)
                    if 30 < x < N - 30 and 30 < y < SAFE_Y:
                        tries += 1
                        hits += near[int(y), int(x)]
        assert tries > 50, name
        frac = hits / tries
        assert frac > (0.97 if key == "mirrors" else 0.45), f"{name} {key}: only {frac:.2f} of axis points drawn"


@pytest.mark.parametrize("name", [n for n in GROUPS if elements(n)["rotations"]])
def test_safe_band(r1080, name):
    cents = glyph_centres(overlay_mask(r1080, name, 1))
    assert len(cents) > 3, name
    assert cents[:, 1].max() < 1080 * (1 - SAFE_BOTTOM), f"{name}: glyph in the caption band"


def test_grow_reveals_outward(r512):
    full = plain(r512, "p4")
    seed = plain(r512, "p4", grow=0.0)
    half = plain(r512, "p4", grow=0.4)
    lit = lambda im: (im.max(-1) > 90).mean()
    assert lit(seed) < lit(half) < lit(full)
    assert lit(seed) > 0.002, "the central motif shows at grow=0"


def test_penrose_and_girih(r512):
    for f in (r512.penrose, r512.girih):
        a, b = f(0.0), f(1 / 30)
        assert a.shape == (N, N, 3) and a.dtype == np.uint8
        assert a.mean() > 10 and a.std() > 10
        step = np.abs(a.astype(int) - b.astype(int)).mean()
        assert 0.05 < step < 6, f"{f.__name__}: frame-to-frame change {step:.2f} is not gentle motion"
