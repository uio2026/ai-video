"""Draw the film: python film.py [still SECONDS ... | sheet [FIRST LAST] | covers]"""

import os
import subprocess as sp
import sys
import time
from bisect import bisect_right
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

__file__ = str(Path(__file__).resolve())
os.chdir(Path(__file__).parent)
import scenes1 as one
import scenes2 as two
from parts import Now, particle
from physics import PARTICLES, event
from script import CHAPTERS
from stage import AMBER, AQUA, CORAL, IVORY, Stage, ease, mix
from timeline import CAPTIONS, FPS, TOTAL, when

HEADS = {key: (en, zh) for _, key, en, zh in CHAPTERS}


def opener(n, key, photo, seed, **kw):
    return ("#" + key, 0.0, one.heading, dict(n=n, en=HEADS[key][0], zh=HEADS[key][1], photo=photo, seed=seed, **kw))


# Each shot starts at a spoken word, or a little before or after it, and lasts until the next.
SHOTS = [
    ("#open", 0.0, one.collision, {}),
    ("#title", 0.0, one.title, {}),
    ("t_name|1", -0.5, one.blank, {}),
    opener("1", "matter", "chamber1", 11),
    ("m_thomson", -0.5, one.thomson, {}),
    ("m_electron", -0.4, one.electron, {}),
    ("m_nucleus", -0.4, one.atom, {}),
    ("m_slac", -0.4, one.slac, {}),
    ("m_slac|1", -0.2, one.scatter, {}),
    ("m_quarks", -0.4, one.quarkname, {}),
    ("m_two", -0.4, one.recipe, {}),
    ("m_pauli", -0.4, one.spectrum, {}),
    ("m_pauli|2", -0.3, one.pauli, {}),
    ("m_neutrino", -0.4, one.neutrino, {}),
    ("m_neutrino|2", -0.3, one.sunrain, {}),
    ("m_four", -0.4, one.four, {}),
    opener("2", "fields", "chamber2", 12, invert=1.0, gain=0.30, view=((0.55, 0.62, 1.25), (0.50, 0.60, 1.45))),
    ("f_balls", -0.5, one.box, {}),
    ("f_marry", -0.4, one.field, {}),
    ("f_dirac", -0.4, one.dirac, {}),
    ("f_positron", -0.4, one.positron, {}),
    ("f_anti", -0.4, one.pairs, {}),
    ("f_pauli", -0.4, one.families, {}),
    opener("3", "forces", "chamber1", 13, view=((0.72, 0.60, 1.9), (0.66, 0.60, 2.2))),
    ("s_where", -0.5, one.symmetry, {}),
    ("s_noether", -0.4, one.noether, {}),
    ("s_clock", -0.4, one.clocks, {}),
    ("s_light|2", -0.3, one.photon, {}),
    ("s_qed", -0.4, one.qed, {}),
    ("g_colour", -0.4, one.colours, {}),
    ("g_tube", -0.4, one.tube, {}),
    ("g_jets", -0.4, one.jets, {}),
    ("g_mass", -0.4, one.scales, {}),
    ("w_odd", -0.4, one.decay, {}),
    ("w_sun", -0.4, one.sunrain, dict(weak=True)),
    ("w_wu", -0.4, one.wu, {}),
    ("w_heavy", -0.4, one.weights, {}),
    opener("4", "three", "chamber2", 14, invert=1.0, gain=0.30, view=((0.38, 0.60, 2.0), (0.42, 0.60, 2.3))),
    ("c_muon", -0.5, two.cosmic, {}),
    ("c_rabi", -0.4, two.ordered, {}),
    ("c_more", -0.4, two.more, {}),
    ("c_data", -0.4, two.mountain, {}),
    ("c_top", -0.4, two.top, {}),
    ("c_top|1", -0.3, two.tungsten, {}),
    ("c_tau", -0.4, two.complete, {}),
    ("c_fourth", -0.4, two.counting, {}),
    ("c_ckm", -0.4, two.mixing, {}),
    opener("5", "higgs", "chamber1", 15, view=((0.22, 0.68, 2.0), (0.28, 0.66, 2.3))),
    ("h_back", -0.5, one.weights, dict(part="zero")),
    ("h_1964", -0.4, two.theorists, {}),
    ("h_hill", -0.4, two.hat, {}),
    ("h_fill", -0.4, two.vacuum, {}),
    ("h_couple", -0.4, two.ladder, {}),
    ("h_weinberg", -0.4, two.unifiers, {}),
    ("h_promise", -0.4, two.promises, {}),
    ("h_left", -0.4, two.vacuum, dict(ripple=True)),
    ("h_lhc", -0.4, two.machine, {}),
    ("h_data", -0.4, two.gather, {}),
    ("h_higgs", -0.4, two.waited, {}),
    opener("6", "page", "chamber2", 16, invert=1.0, gain=0.30, view=((0.70, 0.62, 2.2), (0.66, 0.64, 2.5))),
    ("p_stone", -0.5, two.stone, {}),
    ("p_lines", -0.5, two.equation, {}),
    ("p_count", -0.5, two.gathering, {}),
    opener("7", "missing", "chamber1", 17, view=((0.45, 0.34, 1.7), (0.40, 0.30, 1.9))),
    ("x_gravity", -0.5, two.well, {}),
    ("x_dark", -0.4, two.dark, {}),
    ("x_neutrino", -0.4, two.flavours, {}),
    ("x_anti", -0.4, two.leftover, {}),
    ("x_numbers", -0.4, two.dials, {}),
    ("x_cracks", -0.4, two.cracks, {}),
    ("#again", 0.0, one.collision, dict(part="again")),
    ("e_credit", -0.6, two.credit, {}),
]
STARTS = [round(when(spot, shift) * FPS) / FPS for spot, shift, *_ in SHOTS]
assert all(b - a > 1.2 for a, b in zip(STARTS, STARTS[1:])), [(SHOTS[i][0], round(b - a, 2)) for i, (a, b) in enumerate(zip(STARTS, STARTS[1:])) if b - a <= 1.2]
ENDS = STARTS[1:] + [TOTAL]
JOIN = 0.75  # seconds over which one shot turns into the next
MOOD = {0: (0.45, 0.62, 0.80), 3: (0.55, 0.60, 0.70), 16: (0.30, 0.70, 0.80), 23: (0.80, 0.60, 0.35), 37: (0.40, 0.55, 0.85), 47: (0.80, 0.45, 0.60),
        59: (0.60, 0.60, 0.60), 63: (0.35, 0.35, 0.60), 70: (0.45, 0.62, 0.80)}


def words(t):
    for i, (a, b, en, zh) in enumerate(CAPTIONS):
        if a - 0.05 <= t < b:
            joined = i and CAPTIONS[i - 1][1] > a - 0.02
            follows = i + 1 < len(CAPTIONS) and CAPTIONS[i + 1][0] < b + 0.02
            return i, en, zh, (1 if joined else ease((t - a + 0.05) / 0.18)) * (1 if follows else ease((b - t) / 0.18))
    return None


def dusk(t):
    """The darkening behind the captions comes and goes slowly, and stays through short pauses."""
    return max([0.0] + [min(ease((t - a + 0.7) / 0.6), ease((b + 0.7 - t) / 0.6)) for a, b, *_ in CAPTIONS if a - 0.7 < t < b + 0.7])


def paint(S, t, speech=True):
    i = max(0, bisect_right(STARTS, t + 1e-6) - 1)
    blend = ease((t - STARTS[i]) / JOIN) if i else 1.0
    for layer, k in ((1, i - 1), (0, i)) if blend < 1 else ((0, i),):
        S.begin(layer, MOOD[max(m for m in MOOD if m <= k)], t)
        _, _, scene, kw = SHOTS[k]
        scene(S, Now(t, STARTS[k], ENDS[k]), **kw)
    S.finish(blend, ease(t / 1.2) * ease((TOTAL - 0.1 - t) / 1.6), t, words(t) if speech else None, dusk(t) if speech else 0.0)


def still(S, t, path):
    paint(S, t)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(S.pixels()).save(path)


def sheet(S, first, last):
    """Contact sheets: three moments of every shot."""
    Path("build/check").mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(first, min(last, len(SHOTS))):
        row = []
        for f in (0.30, 0.62, 0.95):
            t = mix(STARTS[i], ENDS[i], f)
            paint(S, t)
            im = cv2.resize(S.pixels(), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{i} {SHOTS[i][0]} {t:.1f}", (6, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 0), 1)
            row.append(im)
        rows.append(np.hstack(row))
    Image.fromarray(np.vstack(rows)).save(f"build/check/sheet_{first:02}.png")


def render(first, last, path):
    S = Stage()
    pipe = sp.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.w}x{S.h}", "-r", str(FPS), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-g", str(FPS * 2), path], stdin=sp.PIPE)
    begin = time.time()
    for f in range(first, last):
        paint(S, f / FPS)
        pipe.stdin.write(S.pixels().tobytes())
        if f % 1800 == 0 and f > first:
            print(f"{f / FPS:6.1f} s  {(f - first) / (time.time() - begin):5.1f} frames a second", flush=True)
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("encoding failed")


def whole(jobs=4):
    """Draw the film in parts, side by side, each beginning with a shot, and join them."""
    edges = [0] + [round(min(STARTS, key=lambda s: abs(s - TOTAL * k / jobs)) * FPS) for k in range(1, jobs)] + [round(TOTAL * FPS)]
    names = [f"build/part{k}.mp4" for k in range(jobs)]
    runs = [sp.Popen([sys.executable, __file__, "part", str(a), str(b), name]) for a, b, name in zip(edges, edges[1:], names)]
    if any([r.wait() for r in runs]):
        raise SystemExit("drawing failed")
    Path("build/parts.txt").write_text("".join(f"file '{Path(n).name}'\n" for n in names), encoding="utf8")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", "build/parts.txt", "-c", "copy", "build/picture.mp4"], check=True)
    for name in names + ["build/parts.txt"]:
        Path(name).unlink()


def cover(S, wide):
    """The collision, with the seventeen particles and the title."""
    t = when("e_four|3", 0.5)
    S.begin(0, (0.45, 0.62, 0.80), t)
    tracks, electrons, towers, vertices = event()
    near = 4.6 if wide else 5.6
    turn = 2.25
    S.camera((near * np.sin(turn), 1.0, near * np.cos(turn)), (0, 0, 0), 42 if wide else 52, near, 0.0016, shift=(0.36, 0.02) if wide else (0.0, 0.02))
    tone = np.array([mix(np.array(IVORY), np.array(AMBER), 0.05 * ((i * 37) % 11)) for i in range(len(tracks))])
    S.lines(list(tracks), tone, 0.012, 0.85, bub=0.6, cell=0.030)
    S.lines([np.array([a, b]) for (a, b), _, _ in towers], [AQUA if em else CORAL for *_, em in towers], 0.030, 0.40)
    for path, charge, pt in electrons:
        tip = path[-1] / np.linalg.norm(path[-1])
        S.lines([path], AQUA, 0.030, 1.8, bub=0.4, cell=0.05)
        S.lines([np.array([path[-1], path[-1] + tip * 0.8])], AQUA, 0.09, 1.1)
    S.beads(np.zeros((1, 3)), 0.22, (1, 0.92, 0.75), 2.0)
    S.flat()
    if wide:  # a soft shadow keeps the title clear of the tracks
        x, y = np.meshgrid(np.linspace(0, 1, 192), np.linspace(0, 1, 108))
        dark = np.clip(1.45 - 2.35 * x - 0.35 * (2 * y - 1) ** 4, 0, 1) ** 0.8 * 0.90
        S.sprite(S.texture(("shadow",), lambda: np.dstack([0 * dark, 0 * dark, 0 * dark, dark]).astype("f4")), (0, 0, S.w, S.h))
        S.text(110, 330, "The Standard", 168, "title", (1, 0.96, 0.88), 1, "l", gain=1.5)
        S.text(110, 500, "Model", 168, "title", (1, 0.96, 0.88), 1, "l", gain=1.5)
        S.text(118, 640, "标准模型", 96, "han", AMBER, 1, "l", spacing=12, gain=1.3)
        S.text(120, 725, "seventeen particles, three forces, one page", 34, "serif", IVORY, 1, "l", gain=1.1)
        for k, name in enumerate(PARTICLES):
            particle(S, Now(t, 0, 1), name, 150 + (k % 9) * 103 + (51 if k > 8 else 0), 838 + 104 * (k // 9), 44)
    else:
        S.text(540, 260, "The Standard", 162, "title", (1, 0.96, 0.88), 1, "m", gain=1.5)
        S.text(540, 420, "Model", 162, "title", (1, 0.96, 0.88), 1, "m", gain=1.5)
        S.text(540, 560, "标准模型", 104, "han", AMBER, 1, "m", spacing=14, gain=1.3)
        for k, name in enumerate(PARTICLES):
            row, col = (0, k) if k < 6 else (1, k - 6) if k < 12 else (2, k - 12)
            many = 6 if row < 2 else 5
            particle(S, Now(t, 0, 1), name, 540 + (col - (many - 1) / 2) * 160, 1410 + 160 * row, 66)
        S.text(540, 1858, "seventeen particles, three forces, one page", 40, "serif", IVORY, 1, "m", gain=1.1)
    S.finish(1.0, 1.15, t)
    Image.fromarray(S.pixels()).save("out/cover.jpg" if wide else "out/cover-vertical.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "film"
    if what == "covers":
        cover(Stage(1920, 1080), True)
        cover(Stage(1080, 1920), False)
    elif what == "still":
        S = Stage()
        for t in sys.argv[2:]:
            still(S, float(t), f"build/check/{float(t):06.1f}.png")
    elif what == "sheet":
        S = Stage()
        first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(SHOTS))
        for i in range(first, last, 4):
            sheet(S, i, min(i + 4, last))
    elif what == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        whole()
