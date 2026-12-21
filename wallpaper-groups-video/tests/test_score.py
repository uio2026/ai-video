"""The score and mix of The Seventeen, tested on short synthetic inputs (never the whole film)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import score  # noqa: E402
import timeline  # noqa: E402
from script import KEYS  # noqa: E402

SR = score.SR


def test_length_is_total_to_the_sample():
    assert score.samples(timeline.TOTAL) == round(timeline.TOTAL * SR)
    assert abs(score.samples(timeline.TOTAL) / SR - timeline.TOTAL) < 1 / timeline.FPS


def test_composed_music_has_the_asked_length_and_is_stereo():
    total = 9.0
    n = score.samples(total)
    bed, lead = score.compose(n, [("open", 0.0, 4.0), ("moves", 4.0, total)], final_at=None)
    for x in (bed, lead):
        assert x.shape == (n, 2)
        assert np.isfinite(x).all()
    assert np.abs(bed).max() > 0 and np.abs(lead).max() > 0
    # the two channels differ: a real stereo field, not a copied mono
    assert np.abs(bed[:, 0] - bed[:, 1]).mean() > 1e-4 * np.abs(bed).mean() + 1e-9


def test_ducking_depth_under_speech_against_silence():
    total, rate = 20.0, 1000
    g = score.duck_db([(5.0, 9.0)], total, rate=rate)
    at = lambda t: g[round(t * rate)]
    assert abs(at(7.0) - score.DUCK_DB) < 0.01           # under speech: -18 dB
    assert abs(at(1.0)) < 0.01 and abs(at(16.0)) < 0.01  # far from speech: no cut
    # smooth: the cut starts before the voice, takes ~attack to fall and ~release to recover
    assert at(5.0 - score.ATTACK - 0.01) > -0.05
    assert abs(at(5.0) - score.DUCK_DB) < 0.01
    assert abs(at(9.0 + score.RELEASE + 0.01)) < 0.05
    step = np.abs(np.diff(g)).max()
    assert step < abs(score.DUCK_DB) / (score.ATTACK * rate) * 1.7  # no jumps: never faster than a cosine attack


def test_short_gaps_stay_ducked_and_quiz_pauses_come_up_a_little():
    total, rate = 30.0, 1000
    g = score.duck_db([(2.0, 6.0), (6.8, 10.0), (13.0, 16.0)], total, rate=rate)
    at = lambda t: g[round(t * rate)]
    assert abs(at(6.4) - score.DUCK_DB) < 0.01               # 0.8 s between sentences: no pumping
    assert abs(at(11.5) - score.PAUSE_DB) < 0.01              # 3 s pause: up to the pause level only
    assert score.DUCK_DB < score.PAUSE_DB < 0
    assert abs(at(25.0)) < 0.01


def test_deep_duck_for_the_closing_line():
    g = score.duck_db([(2.0, 5.0)], 8.0, rate=1000, deep=[(2.0, 5.0)])
    assert abs(g[3500] - score.CREDIT_DB) < 0.01
    assert score.CREDIT_DB < score.DUCK_DB


def test_gain_curve_upsamples_to_the_samples():
    rate = 1000
    g = score.duck_db([(0.5, 1.0)], 2.0, rate=rate)
    x = np.ones((score.samples(2.0), 2), "f4")
    score.apply_db(x, g, rate)
    assert abs(20 * np.log10(x[round(0.75 * SR), 0]) - score.DUCK_DB) < 0.01
    assert abs(x[round(1.9 * SR), 1] - 1.0) < 1e-4


def test_no_sample_reaches_full_scale_before_normalisation():
    n = score.samples(3.0)
    t = np.arange(n) / SR
    voice = (0.99 * np.sin(2 * np.pi * 180 * t)).astype("f4")         # a voice at full scale
    music = np.full((n, 2), 0.9, "f4") * np.sin(2 * np.pi * 220 * t)[:, None].astype("f4")
    fx = np.full((n, 2), 0.9, "f4")
    raw = score.mixdown(voice, music, fx)
    assert raw.shape == (n, 2)
    assert np.abs(raw).max() < 1.0
    assert 20 * np.log10(np.abs(raw).max()) <= score.HEADROOM_DB + 1e-3


def test_cues_fall_inside_their_lines():
    cues = score.cue_list()
    moves = [c for c in cues if c["kind"] in ("translation", "rotation", "reflection", "glide")]
    groups = [c for c in cues if c["kind"] in ("reveal", "example")]
    assert [c["kind"] for c in moves] == ["translation", "rotation", "reflection", "glide"]
    assert len([c for c in groups if c["kind"] == "reveal"]) == 17
    assert len([c for c in groups if c["kind"] == "example"]) == 17
    for c in moves + groups:
        a, b = timeline.when(c["key"]), timeline.when(c["key"] + ">")
        assert a <= c["t"] and c["t"] + c.get("length", 0.0) <= b + 0.5, c
        assert c["key"] in KEYS
    quiz = [c for c in cues if c["kind"] == "quiz"]
    assert len(quiz) == 4
    for c in quiz:  # in the pause after the question, before the answer
        q = c["key"]
        assert timeline.when(q + ">") < c["t"] < timeline.when(q.replace("_ask", "_ans"))


def test_theme_transformations():
    th = score.THEME
    assert [d for d, _ in score.transpose(th, 2)] == [d + 2 for d, _ in th]          # translation
    assert score.retrograde(score.retrograde(th)) == th                              # glide-like: twice is a shift
    assert [d for d, _ in score.retrograde(th)] == [d for d, _ in th][::-1]
    inv = score.invert(th, 2)
    assert [d for d, _ in inv] == [4 - d for d, _ in th]                            # mirror about degree 2
    assert score.invert(inv, 2) == th
    rot = score.rotate(th, 3)
    assert sorted(d for d, _ in rot) == sorted(d for d, _ in th)
    assert [b for _, b in rot] == [b for _, b in th]
    # every transformed note stays in D major
    for form in score.FORMS.values():
        for d, _ in form(th):
            assert (score.midi(d) - score.TONIC) % 12 in score.SCALE


def test_reverb_impulse_is_decaying_and_decorrelated():
    ir = score.impulse(1.5)
    assert ir.shape[1] == 2
    e = ir ** 2
    q = len(ir) // 4
    assert e[:q].sum() > 10 * e[-q:].sum()
    c = np.corrcoef(ir[:, 0], ir[:, 1])[0, 1]
    assert abs(c) < 0.2
