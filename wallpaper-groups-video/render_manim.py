"""Render the Manim shots of the reasoning chapters to build/shots/<shot>.mov.

    python render_manim.py                 # every shot, 1920x1080, 30 fps
    python render_manim.py five_trace ...  # only these shots
    python render_manim.py --preview ...   # 960x540 into build/shots_preview/

Each shot runs from its start spot to its end spot on the narration timeline
(timeline.when), so its frame count is fixed: round((end - start) * 30).
Frames are taken straight from Manim's Cairo renderer and piped to FFmpeg as
PNG-in-MOV (lossless RGB): Manim's own movie writer would re-encode with
x264 4:2:0, which smears thin coloured lines. Needs LaTeX (MiKTeX) for MathTex.
"""
import argparse
import importlib
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# Shots of the reasoning parts: (module in manim_scenes, Scene class, start spot, end spot).
# A shot ends where the next line (or chapter) begins, so it covers the pause too.
# Spans not listed here (history, archive, the pattern gallery) belong to other renderers.
SHOTS = {
    # I · Moves that change nothing
    "moves_four": ("moves", "MovesFour", "m_move", "m_why"),              # floor, rigid moves, the four isometries
    "moves_why": ("moves", "MovesWhy", "m_why", "m_artisans"),            # three points; compositions of reflections
    "moves_group": ("moves", "MovesGroup", "m_combine", "#lattice"),      # symmetries combine; the symmetry group
    # II · The lattice
    "lattice_points": ("lattice", "LatticePoints", "l_points", "l_hauy"),  # marks form a lattice
    "lattice_five": ("lattice", "LatticeFive", "l_five", "l_cell"),        # the five lattices morphing
    "lattice_cell": ("lattice", "LatticeCell", "l_cell", "#five"),         # unit cell, same area
    # III · Why never five
    "five_rule": ("five", "FiveRule", "f_rule", "f_shortest"),             # orders 2, 3, 4, 6 and no others
    "five_shortest": ("five", "FiveShortest", "f_shortest", "f_trace"),   # shortest-centre argument
    "five_trace": ("five", "FiveTrace", "f_trace", "f_penrose"),           # integer matrix, 2cos(2pi/n)
    # V · Why exactly seventeen
    "why17_cost": ("why17", "Why17Cost", "w_conway", "w_count"),           # Conway's code, costs, budget of 2
    "why17_count": ("why17", "Why17Count", "w_count", "#spot"),            # the 17 solutions; no five
    # VI · Spot the group
    "spot_chart": ("spot", "SpotChart", "p_steps", "q1_ask"),              # recognition flowchart
}

OUT = HERE / "build" / "shots"
PREVIEW = HERE / "build" / "shots_preview"


def _find_latex():
    """Put MiKTeX on PATH if it is installed per user but not yet on PATH."""
    if shutil.which("latex"):
        return
    for root in [os.environ.get("LOCALAPPDATA", ""), os.environ.get("ProgramFiles", "")]:
        for sub in [("Programs", "MiKTeX", "miktex", "bin", "x64"), ("MiKTeX", "miktex", "bin", "x64")]:
            p = Path(root, *sub)
            if (p / "latex.exe").exists():
                os.environ["PATH"] = str(p) + os.pathsep + os.environ["PATH"]
                return


def expected_frames(shot):
    import timeline

    _, _, a, b = SHOTS[shot]
    return round((timeline.when(b) - timeline.when(a)) * timeline.FPS)


def render(shot, preview=False):
    import timeline
    from manim import config, tempconfig
    from manim.mobject.text.text_mobject import register_font

    import fonts
    from style import FONT_EN

    timeline.require_real()
    fonts.fetch()
    mod_name, cls_name, *_ = SHOTS[shot]
    w, h = (960, 540) if preview else (1920, 1080)
    out_dir = PREVIEW if preview else OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{shot}.mov"
    tmp = out.with_name(out.stem + ".part.mov")
    opts = {
        "pixel_width": w, "pixel_height": h, "frame_rate": 30,
        "write_to_movie": False, "save_last_frame": False, "disable_caching": True,
        "media_dir": str(HERE / "build" / "manim"), "verbosity": "WARNING", "progress_bar": "none",
    }
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{w}x{h}", "-r", "30", "-i", "-", "-c:v", "png", "-pix_fmt", "rgb24",
         "-f", "mov", str(tmp)],
        stdin=subprocess.PIPE)
    count = [0]

    def write_frame(frame, num_frames=1):
        data = frame.tobytes()
        for _ in range(num_frames):
            ff.stdin.write(data)
        count[0] += num_frames

    t0 = time.time()
    try:
        with tempconfig(opts), register_font(FONT_EN):
            cls = getattr(importlib.import_module(f"manim_scenes.{mod_name}"), cls_name)
            scene = cls()
            scene.renderer.file_writer.write_frame = write_frame
            scene.render()
    finally:
        ff.stdin.close()
        ff.wait()
    want = expected_frames(shot)
    if count[0] != want:
        raise RuntimeError(f"{shot}: wrote {count[0]} frames, expected {want}")
    tmp.replace(out)
    print(f"{shot}: {count[0]} frames -> {out.relative_to(HERE)} in {time.time() - t0:.0f} s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("shots", nargs="*", help="shot ids (default: all)")
    ap.add_argument("--preview", action="store_true", help="960x540 into build/shots_preview")
    args = ap.parse_args()
    import timeline

    timeline.require_real()
    _find_latex()
    for s in args.shots or list(SHOTS):
        if s not in SHOTS:
            sys.exit(f"unknown shot {s!r}; known: {', '.join(SHOTS)}")
        render(s, args.preview)


if __name__ == "__main__":
    main()
