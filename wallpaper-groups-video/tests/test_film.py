"""The shot list, the captions and the hand-placed overlays of The Seventeen."""
import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import timeline  # noqa: E402
from groups import GROUPS  # noqa: E402
from script import KEYS, LINES  # noqa: E402
from style import FONT_EN, FONT_ZH, SAFE_BOTTOM  # noqa: E402

import shots  # noqa: E402
import subtitles  # noqa: E402

have_fonts = os.path.exists(FONT_EN) and os.path.exists(FONT_ZH)
needs_fonts = pytest.mark.skipif(not have_fonts, reason="fonts not fetched (python fonts.py)")


# ------------------------------------------------------------------ shot list
def test_shots_cover_the_timeline_without_gaps_or_overlaps():
    sp = shots.spans()
    assert sp[0][0] == 0.0
    assert abs(sp[-1][1] - timeline.TOTAL) < 1e-9
    for (a0, b0), (a1, b1) in zip(sp, sp[1:]):
        assert b0 == a1
    for (a, b), s in zip(sp, shots.SHOTS):
        assert b - a >= 2 * shots.FADE, s           # room for both crossfades
    assert all(s.kind in {"manim", "pattern", "archive", "title"} for s in shots.SHOTS)


def test_every_group_line_is_a_pattern_shot_of_that_group():
    by_start = {s.start: s for s in shots.SHOTS}
    keys = [x["key"] for x in LINES if x["key"].startswith("g_")]
    assert len(keys) == 17
    for key in keys:
        s = by_start[key]
        assert s.kind == "pattern"
        assert s.params["group"] == key[2:]
    assert {k[2:] for k in keys} == set(GROUPS)


def test_group_examples_start_inside_their_line():
    for g, spot in shots.EXAMPLE_AT.items():
        key = "g_" + g
        i = KEYS[key]
        assert spot.startswith(key + "|")
        assert timeline.CUES[i] + 4 < timeline.when(spot) < timeline.CUES[i] + timeline.LENGTH[i] - 2


def test_manim_shots_use_the_clips_spans():
    import render_manim
    used = {s.params["clip"]: s for s in shots.SHOTS if s.kind == "manim"}
    assert set(used) == set(render_manim.SHOTS)
    for name, s in used.items():
        _, _, a, b = render_manim.SHOTS[name]
        assert (s.start, s.end) == (a, b), name


def test_no_shot_colours_copies_by_move():
    for s in shots.SHOTS:
        assert not s.params.get("copies_coloured"), s


def test_every_spot_resolves():
    for s in shots.SHOTS:
        shots.when(s.start)
        shots.when(s.end)


# ------------------------------------------------------------------ captions
def _chars(lang):
    return {c for row in timeline.captions(lang) for c in row[2]}


@needs_fonts
def test_font_coverage():
    from fontTools.ttLib import TTFont
    for lang, path in (("en", FONT_EN), ("zh", FONT_ZH)):
        cmap = TTFont(path, fontNumber=0).getBestCmap()
        missing = sorted(c for c in _chars(lang) if ord(c) not in cmap)
        assert not missing, (lang, missing)


@needs_fonts
def test_caption_box_stays_in_the_bottom_band():
    rows = list(zip(timeline.captions("en"), timeline.captions("zh")))
    longest = max(rows, key=lambda r: subtitles._width(r[0][2], "en", subtitles.EN_SIZE))
    longest_zh = max(rows, key=lambda r: subtitles._width(r[1][2], "zh", subtitles.ZH_SIZE))
    for (_, _, en), (_, _, zh) in rows:
        L = subtitles.layout(en, zh)
        assert L["top"] >= 1080 * (1 - SAFE_BOTTOM) - 1e-6, (en, zh)
        assert L["bottom"] <= 1080 - subtitles.BOTTOM
        assert len(L["en"]) <= 2 and len(L["zh"]) <= 2
        assert L["width"] <= subtitles.MAX_W
    for (_, _, en), (_, _, zh) in (longest, longest_zh):
        patch, x0, y0 = subtitles.render(en, zh)
        assert y0 + 24 >= 1080 * (1 - SAFE_BOTTOM) - 1
        assert x0 >= 0 and x0 + patch.shape[1] <= 1920


@needs_fonts
def test_draw_burns_only_inside_the_band():
    img = np.zeros((1080, 1920, 3), np.uint8)
    a, b, en, zh = timeline.CAPTIONS[10]
    subtitles.draw(img, (a + b) / 2)
    ys = np.nonzero(img.max(axis=(1, 2)))[0]
    assert len(ys) and ys.min() >= 1080 * (1 - SAFE_BOTTOM) - 24


# ------------------------------------------------------------------ overlays
def _ops(group):
    I = np.eye(2, dtype=int)
    out = [(A, t) for A, t in GROUPS[group].ops if not (np.array_equal(A, I) and not np.any(t))]
    return out + [(I, np.array([1.0, 0.0])), (I, np.array([0.0, 1.0]))]


def _symmetry_scores(img, Hm, group, n=5000, margin=0.06):
    """Correlation of the picture with itself moved by each operation of the
    group (through the homography Hm), and by the two lattice translations."""
    from scipy import ndimage
    rng = np.random.default_rng(1)
    h, w = img.shape[:2]
    P = np.c_[rng.uniform(w * margin, w * (1 - margin), n), rng.uniform(h * margin, h * (1 - margin), n)]
    f = shots.apply_h(np.linalg.inv(Hm), P)

    def sample(Q):                       # pixel i covers [i, i + 1]: its centre is i + 0.5
        return np.stack([ndimage.map_coordinates(img[..., c], [Q[:, 1] - 0.5, Q[:, 0] - 0.5], order=1)
                         for c in range(img.shape[2])], -1)
    v0 = sample(P)
    out = []
    for A, t in _ops(group):
        Q = shots.apply_h(Hm, f @ A.T + t)
        ok = (Q[:, 0] > 1) & (Q[:, 0] < w - 2) & (Q[:, 1] > 1) & (Q[:, 1] < h - 2)
        a, b = v0[ok] - v0[ok].mean(0), sample(Q[ok])
        b = b - b.mean(0)
        out.append(float((a * b).sum() / math.sqrt((a * a).sum() * (b * b).sum())))
    return out


def _features(asset, crop, kind, work=700):
    from PIL import Image
    from scipy import ndimage
    im = Image.open(next(shots.ASSETS.glob(asset + ".*"))).convert("RGB").crop(crop)
    s = work / max(im.size)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    a = ndimage.gaussian_filter(np.asarray(im, np.float32) / 255, (1.2, 1.2, 0))
    a = (a - a.mean((0, 1))) / (a.std((0, 1)) + 1e-6)
    if kind == "edge":
        g = ndimage.gaussian_filter(a.mean(2), 2.0)
        e = ndimage.gaussian_filter(np.hypot(ndimage.sobel(g, 1), ndimage.sobel(g, 0)), 1.5)
        a = ((e - e.mean()) / e.std())[..., None]
    return a, s


PLACED = [g for g, e in shots.EXAMPLES.items() if "pts" in e]


@pytest.mark.parametrize("group", PLACED)
def test_hand_placed_overlay_matches_the_picture(group):
    """Every operation of the group, moved through the placed lattice, maps
    the picture onto itself about as well as a plain lattice translation."""
    e = shots.EXAMPLES[group]
    if not any(shots.ASSETS.glob(e["asset"] + ".*")):
        pytest.skip("archive pictures not downloaded")
    crop = e.get("fig") or e["crop"]
    x0, y0 = crop[:2]
    img, s = _features(e["asset"], (max(0, x0), max(0, y0), crop[2], crop[3]), e.get("feature", "rgb"))
    pts = (np.asarray(e["pts"], float) - [max(0, x0), max(0, y0)]) * s
    sc = _symmetry_scores(img, shots.homography(pts), group)
    trans = min(sc[-2:])
    for v in sc[:-2]:
        assert v > 0.4 and v > 0.65 * trans, (group, np.round(sc, 2))


def test_misplaced_overlay_would_fail():
    """The check above is sharp: half a cell off, the mirrors of pm no longer fit."""
    e = shots.EXAMPLES["pm"]
    if not any(shots.ASSETS.glob(e["asset"] + ".*")):
        pytest.skip("archive pictures not downloaded")
    img, s = _features(e["asset"], e["crop"], "rgb")
    pts = (np.asarray(e["pts"], float) - e["crop"][:2]) * s
    pts[:, 0] += 0.25 * (pts[1, 0] - pts[0, 0])          # a quarter cell sideways
    sc = _symmetry_scores(img, shots.homography(pts), "pm")
    assert sc[0] < 0.5 * min(sc[-2:])


@pytest.mark.parametrize("name", ["brick", "honeycomb", "octagons", "pythagorean", "herringbone", "footprints"])
def test_exact_drawings_have_their_group(name):
    """The drawn patterns beside the photographs are invariant under every
    operation of their group, placed through the drawing's own homography."""
    im, Hm, group = shots.drawing(name, (600, 600), 70, vary=False)
    a = np.asarray(im, np.float32) / 255
    sc = _symmetry_scores(a, Hm, group)
    assert min(sc) > 0.93, (name, group, np.round(sc, 3))


def test_overlay_draws_nothing_outside_a_clip():
    Hm = shots.homography([(100, 100), (200, 100), (100, 200), (200, 200)])
    im = shots.overlay_layer("p4m", Hm, (400, 300), clip=[(0, 0), (200, 0), (200, 300), (0, 300)])
    a = np.asarray(im)[..., 3]
    assert a[:, :190].max() > 0 and a[:, 205:].max() == 0
