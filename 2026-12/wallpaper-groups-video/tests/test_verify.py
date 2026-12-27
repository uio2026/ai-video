"""verify.py's black-frame gate, on a tiny synthetic clip (never the film)."""
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import verify  # noqa: E402


def clip(path):
    """1 s of the film's dark indigo ground with a thin line, 2 s of black carrying a caption-sized white box
    (a dropped shot with its burned-in caption), then 1 s of indigo ground again; 1920x1080, 30 fps."""
    ground = "color=c=0x0B0E24:s=1920x1080:r=30:d=1,drawbox=x=400:y=500:w=1100:h=2:c=0xC8A050:t=fill"
    black = "color=c=black:s=1920x1080:r=30:d=2,drawbox=x=810:y=960:w=300:h=30:c=white:t=fill"
    graph = f"{ground}[a];{black}[b];{ground}[c];[a][b][c]concat=n=3:v=1:a=0,format=yuv420p[v]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-filter_complex", graph, "-map", "[v]", "-c:v", "libx264",
                    "-crf", "18", str(path)], check=True)


def test_black_gap_with_a_caption_is_caught(tmp_path):
    path = tmp_path / "gap.mp4"
    clip(path)
    blacks, _ = verify.detect(path)
    assert len(blacks) == 1, blacks
    a, b = blacks[0]
    assert abs(a - 1.0) < 0.1 and abs(b - 3.0) < 0.1, blacks  # only the gap: the dark ground is not black
