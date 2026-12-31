"""Draw the film: python film.py [still SECONDS ... | sheet [FIRST LAST] | covers | part FIRST LAST PATH]"""

import math
import os
import subprocess as sp
import sys
import time
from bisect import bisect_right
from pathlib import Path

import numpy as np
from PIL import Image

__file__ = str(Path(__file__).resolve())
os.chdir(Path(__file__).parent)
import cues
import kit
import scenes_a as A
import scenes_b as B
import scenes_c as C
from engine import AMBER, IVORY, Camera, Stage, ease, mix
from timeline import CAPTIONS, FPS, TOTAL, when


def card(key, numeral, en, zh):
    return lambda S, n: kit.card(S, n, key, numeral, en, zh)


# Each shot starts at a spoken moment, a little before or after it, and lasts until the next.
SHOTS = [
    ("#open", 0.0, A.opening),
    ("o_ask|2", -0.4, A.sun_shine),
    ("o_ask|3", -0.3, A.equations),
    ("o_works", -0.4, A.earth_whole),
    ("o_works|1", -0.3, A.solvay),
    ("o_works|2", -0.3, A.night_earth),
    ("#title", 0.0, A.title),
    ("t_plan", -0.4, A.plan),
    ("#motion", 0.0, card("motion", "I", "Motion", "运动")),
    ("m_aristotle", -0.4, A.aristotle),
    ("m_galileo", -0.4, A.galileo),
    ("m_galileo|3", -0.3, A.galileo_square),
    ("m_feather", -0.4, A.feather),
    ("m_inertia", -0.4, A.inertia),
    ("m_newton", -0.4, A.newton),
    ("m_rocket", -0.4, A.rocket),
    ("#gravity", 0.0, card("gravity", "II", "Gravity", "引力")),
    ("g_apple", -0.4, A.apple_moon),
    ("g_cannon", -0.4, A.cannon),
    ("g_law", -0.4, A.gravity_law),
    ("g_neptune", -0.4, A.neptune),
    ("#energy", 0.0, card("energy", "III", "Energy", "能量")),
    ("e_swing", -0.4, lambda S, n: B.pendulum(S, n, bars=True)),
    ("e_forms", -0.4, B.energy_forms),
    ("e_cradle", -0.6, B.cradle),
    ("e_noether", -0.4, B.noether),
    ("#heat", 0.0, card("heat", "IV", "Heat", "热")),
    ("h_where", -0.4, B.heat_where),
    ("h_brown", -0.4, B.brownian),
    ("h_gas", -0.4, B.gas_box),
    ("h_entropy", -0.4, B.mixing),
    ("h_arrow", -0.3, B.arrow_of_time),
    ("#fields", 0.0, card("fields", "V", "Electricity and magnetism", "电与磁")),
    ("f_charge", -0.4, B.charges),
    ("f_field", -0.4, B.faraday),
    ("f_induction", -0.4, B.induction),
    ("f_maxwell", -0.4, B.maxwell),
    ("f_maxwell|1", -0.3, B.em_wave),
    ("f_spectrum", -0.4, B.spectrum),
    ("#light", 0.0, card("light", "VI", "Waves and light", "波与光")),
    ("l_waves", -0.4, C.two_sources),
    ("l_young", -0.4, C.young),
    ("l_speed", -0.4, C.light_speed),
    ("#relativity", 0.0, card("relativity", "VII", "Relativity", "相对论")),
    ("r_puzzle", -0.4, C.light_puzzle),
    ("r_einstein", -0.4, C.einstein),
    ("r_clock", -0.4, C.light_clock),
    ("r_emc2", -0.4, C.emc2),
    ("r_general", -0.4, C.spacetime),
    ("r_gps", -0.4, C.gps),
    ("r_ligo", -0.4, C.ligo),
    ("#quantum", 0.0, card("quantum", "VIII", "The quantum", "量子")),
    ("q_planck", -0.4, C.planck),
    ("q_planck|3", -0.3, C.photons),
    ("q_atom", -0.4, C.atom_levels),
    ("q_slit", -0.4, C.double_slit),
    ("q_chance", -0.4, C.chance),
    ("q_tech", -0.4, C.tech),
    ("#matter", 0.0, card("matter", "IX", "Inside matter", "物质深处")),
    ("a_rutherford", -0.4, C.rutherford),
    ("a_scale", -0.4, C.stadium),
    ("a_quarks", -0.4, C.nucleus),
    ("a_forces", -0.4, C.forces),
    ("a_model", -0.4, C.standard_model),
    ("a_model|2", -0.3, C.atlas),
    ("#unknown", 0.0, card("unknown", "X", "What we don't know", "未解之谜")),
    ("x_dark", -0.4, C.dark),
    ("x_end", -0.4, C.ending),
    ("x_credit", -0.6, C.credit),
]

STARTS = [round(when(spot, shift) * FPS) / FPS for spot, shift, _ in SHOTS]
assert all(b - a > 1.0 for a, b in zip(STARTS, STARTS[1:])), [(SHOTS[i][0], round(b - a, 2)) for i, (a, b) in enumerate(zip(STARTS, STARTS[1:])) if b - a <= 1.0]
ENDS = STARTS[1:] + [TOTAL]
JOIN = 0.8  # seconds over which one shot dissolves into the next


def words(t):
    for i, (a, b, en, zh) in enumerate(CAPTIONS):
        if a - 0.05 <= t < b:
            joined = i and CAPTIONS[i - 1][1] > a - 0.02
            follows = i + 1 < len(CAPTIONS) and CAPTIONS[i + 1][0] < b + 0.02
            return en, zh, (1 if joined else ease((t - a + 0.05) / 0.18)) * (1 if follows else ease((b - t) / 0.18))
    return None


def dusk(t):
    return max([0.0] + [min(ease((t - a + 0.7) / 0.6), ease((b + 0.7 - t) / 0.6)) for a, b, *_ in CAPTIONS if a - 0.7 < t < b + 0.7])


def draw(S, k, t, alpha=1.0):
    """Draw shot k into the stage; when alpha < 1 it is laid over what is there with that opacity."""
    sc_n = kit.Now(t, STARTS[k], ENDS[k])
    SHOTS[k][2](S, sc_n)


def paint(S, t, speech=True):
    i = max(0, bisect_right(STARTS, t + 1e-6) - 1)
    blend = ease((t - STARTS[i]) / JOIN) if i else 1.0
    if blend < 1:
        S.begin()
        draw(S, i - 1, t)
        S.snapshot()
        S.begin()
        draw(S, i, t)
        S.dissolve(blend)
    else:
        S.begin()
        draw(S, i, t)
    d = dusk(t) if speech else 0.0
    if d > 0:
        S.gradient(H_ - 300, H_, (0, 0, 0), 0.0, 0.55 * d)
    fade = ease(t / 1.2) * ease((TOTAL - 0.05 - t) / 2.5)
    return S.finish(fade, words(t) if speech else None)


H_ = 1080


def sheet(S, first, last):
    Path("build/check").mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(first, min(last, len(SHOTS))):
        row = []
        for f in (0.2, 0.55, 0.92):
            t = mix(STARTS[i], ENDS[i], f)
            im = np.asarray(Image.fromarray(paint(S, t)).resize((640, 360), Image.LANCZOS)).copy()
            row.append(im)
        rows.append(np.hstack(row))
        print(i, SHOTS[i][0], flush=True)
    im = Image.fromarray(np.vstack(rows))
    from PIL import ImageDraw

    d = ImageDraw.Draw(im)
    for r, i in enumerate(range(first, min(last, len(SHOTS)))):
        d.text((6, r * 360 + 4), f"{i} {SHOTS[i][0]} {STARTS[i]:.1f}", fill=(255, 255, 0))
    im.save(f"build/check/sheet_{first:02}.jpg", quality=88)


def render(first, last, path):
    S = Stage()
    pipe = sp.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{S.w}x{S.h}", "-r", str(FPS), "-i", "-",
         "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-g", str(FPS * 2), path], stdin=sp.PIPE)
    begin = time.time()
    for f in range(first, last):
        pipe.stdin.write(paint(S, f / FPS).tobytes())
        if f % 900 == 0 and f > first:
            print(f"{f / FPS:6.1f} s  {(f - first) / (time.time() - begin):5.1f} frames a second", flush=True)
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("encoding failed")


def whole(jobs=5):
    """Draw the film in parts side by side, each beginning with a shot, and join them."""
    edges = [0] + [round(min(STARTS, key=lambda s: abs(s - TOTAL * k / jobs)) * FPS) for k in range(1, jobs)] + [round(TOTAL * FPS)]
    names = [f"build/part{k}.mp4" for k in range(jobs)]
    runs = [sp.Popen([sys.executable, __file__, "part", str(a), str(b), name]) for a, b, name in zip(edges, edges[1:], names)]
    if any([r.wait() for r in runs]):
        raise SystemExit("drawing failed")
    Path("build/parts.txt").write_text("".join(f"file '{Path(n).name}'\n" for n in names), encoding="utf8")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", "build/parts.txt", "-c", "copy", "build/picture.mp4"], check=True)
    for name in names + ["build/parts.txt"]:
        Path(name).unlink()


def cover(wide):
    """Rings on dark water under the title, set for each shape."""
    S = Stage(1920, 1080) if wide else Stage(1080, 1920)
    S.begin()
    drops = [(10.0, 0.0, 0.0, 1.0), (10.9, 0.5, -0.4, 0.8), (11.5, -0.55, -0.2, 0.7), (11.9, 0.2, 0.35, 0.6)]
    t = 12.4
    if wide:
        cam = Camera((0.0, 1.05, 2.5), (0.0, 0.0, -0.25), 40, 1920, 1080)
    else:
        cam = Camera((0.0, 2.2, 1.6), (0.0, 0.0, -0.15), 58, 1080, 1920)
    S.water(cam, kit.drops_to_sources(drops, t, amp=0.05), t, tiles=0.22, caustic=0.0016, extent=6.0, **kit.DUSK)
    if wide:
        S.gradient(0, 1080, (0, 0, 0), 0.65, 0.0)
        S.text(960, 300, "How the World Works", 132, "title", IVORY, 1.0, spacing=0.02, shadow=0.7)
        S.text(960, 430, "万  物  之  理", 64, "hanlight", AMBER, 1.0, spacing=0.1, shadow=0.7)
        S.line([(960 - 260, 505), (960 + 260, 505)], AMBER, 1.4, 0.8)
        S.text(960, 552, "AN INTRODUCTION TO PHYSICS  ·  物理学入门", 27, "sans", IVORY, 1.0, spacing=0.22, shadow=0.7)
    else:
        S.gradient(0, 1920, (0, 0, 0), 0.75, 0.0)
        for k, word in enumerate(("How the", "World", "Works")):
            S.text(540, 300 + k * 150, word, 138, "title", IVORY, 1.0, shadow=0.7)
        S.text(540, 745, "万  物  之  理", 66, "hanlight", AMBER, 1.0, spacing=0.1, shadow=0.7)
        S.line([(540 - 200, 820), (540 + 200, 820)], AMBER, 1.4, 0.8)
        S.text(540, 870, "AN INTRODUCTION TO PHYSICS", 26, "sans", IVORY, 1.0, spacing=0.2, shadow=0.7)
        S.text(540, 920, "物理学入门", 30, "hansans", AMBER, 1.0, spacing=0.3, shadow=0.7)
    out = S.finish(1.0, grain=0.006)
    Image.fromarray(out).save("out/cover.jpg" if wide else "out/cover-vertical.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "film"
    if what == "covers":
        cover(True)
        cover(False)
    elif what == "still":
        S = Stage()
        Path("build/check").mkdir(parents=True, exist_ok=True)
        for t in sys.argv[2:]:
            Image.fromarray(paint(S, float(t))).save(f"build/check/{float(t):06.1f}.png")
    elif what == "sheet":
        S = Stage()
        first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(SHOTS))
        for i in range(first, last, 8):
            sheet(S, i, min(i + 8, last))
    elif what == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        whole()
