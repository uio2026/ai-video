import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import timeline  # noqa: E402
from script import CHAPTERS, LINES  # noqa: E402


def fake():
    """Each caption lasts 0.42 s a word, at least 1.1 s, like steady speech."""
    sizes, breaks = [], []
    for x in LINES:
        spans = [max(1.1, len(p.split()) * 0.42) for p in x["en"].split("|")]
        sizes.append(sum(spans))
        breaks.append([sum(spans[: k + 1]) for k in range(len(spans) - 1)])
    return sizes, breaks


def test_cues_increase():
    cues, length, *_ = timeline.build(*fake())
    assert all(b > a for a, b in zip(cues, cues[1:]))
    assert len(cues) == len(LINES) == len(length)


def captions(lang):
    cues, length, breaks, *_ = timeline.build(*fake())
    return timeline.captions(lang, cues, length, breaks)


def test_caption_lengths_and_overlap():
    for lang in ("en", "zh"):
        rows = captions(lang)
        for a, b, text in rows:
            assert b - a >= 1.0 - 1e-9, (a, b, text)
            assert b - a <= 7.0, (a, b, text)
        for (_, e, _), (s, _, _) in zip(rows, rows[1:]):
            assert e <= s + 1e-9


def test_chapter_before_group_keys():
    t = timeline
    cues, length, br, starts, total = t.build(*fake())
    first = next(x["key"] for x in LINES if x["key"].startswith("g_"))
    i = [x["key"] for x in LINES].index(first)
    assert starts["seventeen"] < cues[i]
    assert [k for _, k, *_ in CHAPTERS] == list(starts) or set(starts) == {k for _, k, *_ in CHAPTERS}


def test_total_rounds_to_frame():
    cues, length, br, starts, total = timeline.build(*fake())
    assert total >= cues[-1] + length[-1] + timeline.TAIL - 1 / timeline.FPS
    assert abs(total * timeline.FPS - round(total * timeline.FPS)) < 1e-6


def test_when_grammar():
    cues, length, br, starts, total = timeline.build(*fake())
    real = timeline.CUES, timeline.LENGTH, timeline.BREAKS, timeline.STARTS
    timeline.CUES, timeline.LENGTH, timeline.BREAKS, timeline.STARTS = cues, length, br, starts
    try:
        key = LINES[0]["key"]
        assert timeline.when(key) == cues[0]
        assert timeline.when(key + ">") == cues[0] + length[0]
        assert timeline.when(key + "|1") == cues[0] + br[0][0]
        assert timeline.when("#close", 1.0) == starts["close"] + 1.0
    finally:                    # later tests (the Manim clip lengths) need the real timeline
        timeline.CUES, timeline.LENGTH, timeline.BREAKS, timeline.STARTS = real


def test_real_cache_captions():
    import pytest

    if not os.path.exists("build/durations.json") or timeline.ESTIMATED:
        pytest.skip("no real durations")
    for lang in ("en", "zh"):
        rows = timeline.captions(lang)
        for a, b, text in rows:
            assert 1.0 - 1e-9 <= b - a <= 7.0, (a, b, text)
        for (_, e, _), (s, _, _) in zip(rows, rows[1:]):
            assert e <= s + 1e-9


def test_require_real_and_clamped_breaks():
    import pytest

    old = timeline.ESTIMATED
    timeline.ESTIMATED = True
    try:
        with pytest.raises(RuntimeError):
            timeline.require_real()
        with pytest.raises(RuntimeError):
            timeline.write()
    finally:
        timeline.ESTIMATED = old
    sizes, breaks = fake()
    breaks[0] = [-1.0, 0.5, 0.2][: len(breaks[0])] if len(breaks[0]) >= 3 else breaks[0]
    out = timeline.build(sizes, breaks)[2]
    assert all(x >= 0 and x <= y for row in out for x, y in zip(row, row[1:]))
