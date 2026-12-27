"""The Manim shots match the narration timeline to the frame."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))

import timeline  # noqa: E402
from render_manim import SHOTS, expected_frames  # noqa: E402

pytest.importorskip("manim")
from manim_scenes import common  # noqa: E402


def test_shots_in_order_and_disjoint():
    spans = sorted((timeline.when(a), timeline.when(b), s) for s, (_, _, a, b) in SHOTS.items())
    for (a0, b0, s0), (a1, b1, s1) in zip(spans, spans[1:]):
        assert b0 <= a1 + 1e-9, f"{s0} overlaps {s1}"
    assert all(b - a > 3 for a, b, _ in spans)


@pytest.mark.parametrize("shot", list(SHOTS))
def test_beats_inside_shot(shot):
    b = common.beats(shot)
    dur = expected_frames(shot) / timeline.FPS
    assert b["end"] == pytest.approx(dur)
    start_spot = SHOTS[shot][2]
    if not start_spot.startswith("#"):
        assert b[start_spot] == pytest.approx(0.0, abs=1e-6)
    assert len(b) > 2
    assert all(0.0 <= v <= dur + 1e-9 for v in b.values())


@pytest.mark.parametrize("shot", list(SHOTS))
def test_clip_length_matches_shot(shot):
    clip = HERE / "build" / "shots" / f"{shot}.mov"
    if timeline.ESTIMATED or not (HERE / "build" / "timeline.json").exists():
        pytest.skip("no real timeline yet: run python timeline.py")
    if not clip.exists():
        pytest.skip(f"{clip.name} not rendered: run python render_manim.py {shot}")
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries", "stream=nb_read_frames,width,height,r_frame_rate", "-of", "json", str(clip)],
        capture_output=True, text=True, check=True)
    st = json.loads(probe.stdout)["streams"][0]
    assert (st["width"], st["height"], st["r_frame_rate"]) == (1920, 1080, "30/1")
    assert int(st["nb_read_frames"]) == expected_frames(shot)
