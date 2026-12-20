"""The ModernGL pattern renderer draws each group's pattern exactly.

Patterns are checked with their default colouring, which is the same for
every copy and so must be invariant too.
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
    v = dict(view(name), t=0.0, grow=1.0, overlay=0.0, band=0.0)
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


def moved(img, name, A, t, ymax=None):
    """Resample img through the isometry x -> A x + t (fractional coordinates):
    out(p) = img(g(p)).  A lattice translation keeps the centre near itself.
    Returns the resampled image and the mask of pixels whose source is inside.
    A 2x image (see fine()) is resampled at 2x and returned at N x N."""
    k = img.shape[0] // N
    if k > 1:
        out, ok = _moved(img, name, A, t, k, ymax)
        return shrink(out, k), shrink(ok.astype(float), k) > 0.999
    return _moved(img, name, A, t, 1, ymax)


def shrink(a, k):
    return a.reshape(N, k, N, k, *a.shape[2:]).mean((1, 3))


def fine(r2, name, **kw):
    """The test view rendered at 2x (1024 x 1024); kw replace the defaults
    (no overlay, no band)."""
    v = view(name)
    v.update(scale=v["scale"] * 2, anchor=(N, N))
    args = dict(t=0.0, grow=1.0, overlay=0.0, band=0.0)
    args.update(kw)
    return r2.frame(name, **v, **args)


def _moved(img, name, A, t, k, ymax=None):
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
    ok = (sx >= 1) & (sx <= n - 2) & (sy >= 1) & (sy <= (n - 2 if ymax is None else ymax * k))
    if ymax is not None:
        ok &= (py < ymax * k)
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
    v.update(band=0.0)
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
    v.update(band=0.0)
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


# ------------------------------------------------------------------ review additions
BAND_TOP = N * (1 - SAFE_BOTTOM) - 0.07 * N - 2     # where the default band begins to darken


@pytest.mark.parametrize("name", list(GROUPS))
def test_invariance_default_arguments(r512, r1024, name):
    """frame() with nothing but the test camera: colours, glow and the band as
    shipped.  Compared above the caption band, which is darkened on purpose."""
    big = fine(r1024, name, t=0.0)
    for k in ("grow", "overlay", "band"):
        assert k in patterns.Renderer.frame.__kwdefaults__
    v = view(name)
    v.update(scale=v["scale"] * 2, anchor=(N, N))
    big = r1024.frame(name, **v)
    img = shrink(big.astype(float), 2)
    for A, t in GROUPS[name].ops:
        out, ok = moved(big, name, A, t, ymax=BAND_TOP)
        m = central(ok)
        assert m.sum() > 0.15 * N * N
        assert mad(out, img, m) < 2 / 255, f"{name}: default colouring not invariant under {A.tolist()}, {t}"


def test_copies_coloured_is_opt_in():
    import inspect
    sig = inspect.signature(patterns.Renderer.frame)
    assert sig.parameters["copies_coloured"].default is False


def overlay_only(r2, name, parts):
    return fine(r2, name, overlay=1.0, pattern=0.0, parts=parts, safe=False)


def near_marks(img, k=1):
    bg = np.array([13, 16, 36])
    return ndimage.binary_dilation(np.abs(img.astype(int) - bg).sum(-1) > 30, iterations=2 * k)


@pytest.mark.parametrize("name", [n for n in GROUPS if elements(n)["rotations"] or elements(n)["mirrors"]])
def test_overlay_invariance(r1024, name):
    """Glyphs and mirrors drawn alone are invariant under every op of the
    group: each glyph turned to match its site, every axis in place."""
    big = overlay_only(r1024, name, 3)
    img = shrink(big.astype(float), 2)
    marks = shrink(near_marks(big, 2).astype(float), 2) > 0
    for A, t in GROUPS[name].ops:
        out, ok = moved(big, name, A, t)
        m = central(ok) & marks
        assert m.sum() > 200, name
        d = mad(out, img, m)
        assert d < 6 / 255, f"{name}: overlay not invariant under {A.tolist()}, {t} ({d * 255:.1f}/255)"


def _line_dist(q, B, p, d):
    """Distance (pattern units) from points q to the nearest line of a class."""
    P, U = B @ p, B @ d
    U = U / np.linalg.norm(U)
    nrm = np.array([-U[1], U[0]])
    S = min(v for v in (abs(nrm @ (B @ np.array(m, float))) for m in itertools.product(range(-3, 4), repeat=2)) if v > 1e-6)
    s = (q - P) @ nrm
    return np.abs(s - S * np.round(s / S))


@pytest.mark.parametrize("name", list(GROUPS))
def test_no_stray_overlay(r512, name):
    """Every overlay pixel lies on an expected axis or at an expected site."""
    v = view(name)
    B = BASIS[GROUPS[name].lattice]
    el = elements(name)
    py, px = np.mgrid[0:N, 0:N].astype(float)
    q = pattern_xy(px, py, v)
    glyph_r = float(np.clip(0.07 * v["scale"], 10, 22))
    for part, key in ((1, "rotations"), (2, "mirrors"), (4, "glides")):
        if not el[key]:
            continue
        mask = r512.frame(name, overlay=1.0, pattern=0.0, parts=part, safe=False, **v)
        mask = np.abs(mask.astype(int) - np.array([13, 16, 36])).sum(-1) > 30
        if key == "rotations":
            dmin = np.full((N, N), np.inf)
            for c, n in el[key]:
                for k in itertools.product(range(-4, 5), repeat=2):
                    x, y = screen_xy(B @ (c + np.array(k)), v)
                    dmin = np.minimum(dmin, np.hypot(px - x, py - y))
            allowed = dmin < 1.6 * glyph_r + 4
        else:
            dl = np.min([_line_dist(q, B, p, d) for p, d in el[key]], axis=0) * v["scale"]
            allowed = dl < 2.2 + 3.0 + 2
        stray = mask & ~allowed
        assert mask.sum() > 50 and stray.sum() == 0, f"{name} {key}: {stray.sum()} stray overlay pixels"


@pytest.mark.parametrize("name", [n for n in GROUPS if elements(n)["mirrors"] or elements(n)["glides"]])
def test_dash_coverage(r512, name):
    """Mirrors are solid (over 97% of axis points drawn); glides dashed (30-80%)."""
    v = view(name)
    B = BASIS[GROUPS[name].lattice]
    el = elements(name)
    for part, key, lo, hi in ((2, "mirrors", 0.97, 1.01), (4, "glides", 0.30, 0.80)):
        if not el[key]:
            continue
        img = r512.frame(name, overlay=1.0, pattern=0.0, parts=part, safe=False, **v)
        core = ndimage.binary_dilation(np.abs(img.astype(int) - np.array([13, 16, 36])).sum(-1) > 120, iterations=1)
        hits = tries = 0
        for p, d in el[key]:
            P, U = B @ p, B @ d
            U = U / np.linalg.norm(U)
            for k in itertools.product(range(-5, 6), repeat=2):
                for s_ in np.linspace(-4, 4, 641):
                    x, y = screen_xy(P + B @ np.array(k) + s_ * U, v)
                    if 20 < x < N - 20 and 20 < y < N - 20:
                        tries += 1
                        hits += core[int(y), int(x)]
        frac = hits / tries
        assert lo < frac < hi, f"{name} {key}: {frac:.2f} of axis points drawn"


@pytest.mark.parametrize("name", [n for n in GROUPS if elements(n)["rotations"]])
def test_glyph_sites_are_rotation_centres(r1024, name):
    """Turning the rendered pattern by 360/n about each glyph's site leaves it
    unchanged: the glyphs sit on the picture's real rotation centres."""
    big = fine(r1024, name)
    img = shrink(big.astype(float), 2)
    B = BASIS[GROUPS[name].lattice]
    Binv = np.linalg.inv(B)
    for c, n in elements(name)["rotations"]:
        a = 2 * np.pi / n
        Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        A = Binv @ Rm @ B
        assert np.allclose(A, np.round(A)), (name, n)
        A = np.round(A).astype(int)
        t = c - A @ c
        out, ok = moved(big, name, A, t)
        m = central(ok)
        d = mad(out, img, m)
        assert d < 2 / 255, f"{name}: not {n}-fold about {c} ({d * 255:.1f}/255)"
        # and a wrong centre is caught
        out, ok = moved(big, name, A, A @ np.array([0.137, 0.291]) - np.array([0.137, 0.291]) + t + 0.11)
        assert mad(out, img, central(ok)) > 10 / 255
