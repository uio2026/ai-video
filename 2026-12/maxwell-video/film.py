"""Draw the film: python film.py [still SECONDS ... | sheet [FIRST LAST] | covers | part FIRST LAST PATH]"""

import math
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
import scenes as sc
from gfx import BLUE, GOLD, Stage, charge, current, dipole, ease, magnet, mix, whirl
from script import CHAPTERS
from timeline import CAPTIONS, FPS, TOTAL, when

HEADS = {key: (en, zh) for _, key, en, zh in CHAPTERS}
CX, CY = sc.CX, sc.CY


def opener(num, key, srcs, tint, **kw):
    return ("#" + key, 0.0, sc.heading, dict(num=num, en=HEADS[key][0], zh=HEADS[key][1], srcs=srcs, tint=tint, **kw))


# Each shot starts at a spoken moment, a little before or after it, and lasts until the next.
SHOTS = [
    ("#open", 0.0, sc.wire_compass, dict(start=1.6)),
    ("o_three|1", -0.3, sc.balloon, {}),
    ("o_three|2", -0.3, sc.candle, {}),
    ("o_one", -0.4, sc.three_things, {}),
    ("o_maxwell", -0.4, sc.maxwell_intro, {}),
    ("#title", 0.0, sc.title, {}),
    ("t_plan", -0.4, sc.plan, {}),
    opener("1", "fields", [charge(560, 640, 1), charge(1360, 640, -1)], GOLD),
    ("f_amber", -0.4, sc.amber, {}),
    ("f_two", -0.4, sc.two_charges, {}),
    ("f_two|2", -0.3, sc.coulomb, {}),
    ("f_how", -0.4, sc.wonder, {}),
    ("f_filings", -0.4, sc.filings, {}),
    ("f_field", -0.4, sc.arrows_field, {}),
    ("f_key", -0.4, sc.key, {}),
    ("f_maxwell", -0.4, sc.two_men, {}),
    opener("2", "gauss", [charge(CX, 900, 1.5)], GOLD),
    ("g_first", -0.4, sc.big_eq, dict(i=0, name="Gauss's law", zh="高斯定律", srcs=[charge(CX, CY - 40, 1.0)], tint=GOLD)),
    ("g_bubble", -0.4, sc.bubble_empty, {}),
    ("g_law", -0.4, sc.gauss_law, {}),
    ("g_cases", -0.4, sc.cases, {}),
    ("g_empty", -0.4, sc.empty, {}),
    ("g_point", -0.4, sc.divergence, {}),
    ("g_meaning", -0.4, sc.meaning, {}),
    ("g_coulomb", -0.4, sc.inverse_square, {}),
    opener("3", "monopole", magnet(CX, 900, 700, 140), BLUE, knee=0.6),
    ("b_second", -0.4, sc.big_eq, dict(i=1, name="Gauss's law for magnetism", zh="磁场的高斯定律", srcs=magnet(CX, CY - 40, 700, 160), tint=BLUE)),
    ("b_cut", -0.4, sc.cut, {}),
    ("b_search", -0.4, sc.monopole, {}),
    ("b_closed", -0.4, sc.closed, {}),
    opener("4", "faraday", [whirl(CX, 900, 1.5, 300)], GOLD),
    ("d_ring", -0.5, sc.ring_photo, {}),
    ("d_twitch", -0.4, sc.faraday_ring, {}),
    ("d_change", -0.4, sc.magnet_coil, {}),
    ("d_law", -0.4, sc.faraday_law, {}),
    ("d_curl", -0.4, sc.curl, {}),
    ("d_minus", -0.4, sc.lenz, {}),
    ("d_power", -0.4, sc.generator, {}),
    ("d_more", -0.4, sc.devices, {}),
    opener("5", "ampere", [current(CX, 900, 1.5)], BLUE),
    ("a_oersted", -0.4, sc.oersted, {}),
    ("a_ampere", -0.4, sc.ampere, {}),
    ("a_problem", -0.4, sc.cap_problem, {}),
    ("a_loop", -0.4, sc.cap_loop, {}),
    ("a_fix", -0.4, sc.cap_fix, {}),
    ("a_displace", -0.4, sc.displacement, {}),
    ("a_mirror", -0.4, sc.mirror, {}),
    opener("6", "light", [dipole(CX, 900, 1.0, 2 * math.pi / 300, 0.0)], GOLD),
    ("l_shake", -0.4, sc.shake, {}),
    ("l_free", -0.4, sc.plane_wave, {}),
    ("l_speed", -0.4, sc.wave_speed, {}),
    ("l_bench", -0.4, sc.bench, {}),
    ("l_number", -0.4, sc.numbers, {}),
    ("l_light", -0.4, sc.light_is, {}),
    ("l_hertz", -0.4, sc.hertz, {}),
    ("l_proof", -0.4, sc.spark_gap, {}),
    ("l_radio", -0.4, sc.radio, {}),
    ("l_spectrum", -0.4, sc.spectrum, {}),
    opener("7", "four", [dipole(CX, 900, 1.0, 2 * math.pi / 300, 0.0), current(CX, 900, 0.0)], GOLD),
    ("e_twenty", -0.5, sc.twenty, {}),
    ("e_heaviside", -0.4, sc.heaviside, {}),
    ("e_read", -0.4, sc.readout, {}),
    ("e_einstein", -0.4, sc.einstein, {}),
    ("e_feynman", -0.4, sc.wall, {}),
    ("e_close", -0.3, sc.phone, {}),
    ("e_close|1", -0.5, sc.motor, {}),
    ("e_close|2", 0.1, sc.sun, {}),
    ("e_close|3", -0.3, sc.finale, {}),
    ("e_credit", -0.5, sc.credit, {}),
]
STARTS = [round(when(spot, shift) * FPS) / FPS for spot, shift, *_ in SHOTS]
assert all(b - a > 1.0 for a, b in zip(STARTS, STARTS[1:])), [(SHOTS[i][0], round(b - a, 2)) for i, (a, b) in enumerate(zip(STARTS, STARTS[1:])) if b - a <= 1.0]
ENDS = STARTS[1:] + [TOTAL]
JOIN = 0.6  # seconds over which one shot turns into the next
PUSH = 0.025


def words(t):
    for i, (a, b, en, zh) in enumerate(CAPTIONS):
        if a - 0.05 <= t < b:
            joined = i and CAPTIONS[i - 1][1] > a - 0.02
            follows = i + 1 < len(CAPTIONS) and CAPTIONS[i + 1][0] < b + 0.02
            return en, zh, (1 if joined else ease((t - a + 0.05) / 0.18)) * (1 if follows else ease((b - t) / 0.18))
    return None


def dusk(t):
    return max([0.0] + [min(ease((t - a + 0.7) / 0.6), ease((b + 0.7 - t) / 0.6)) for a, b, *_ in CAPTIONS if a - 0.7 < t < b + 0.7])


def shot(S, k, t):
    S.begin()
    _, _, scene, kw = SHOTS[k]
    scene(S, sc.Now(t, STARTS[k], ENDS[k]), **kw)
    S.settle()
    # a slow push in over every shot, so that no picture stands still while the voice goes on
    z = 1 + PUSH * (t - STARTS[k]) / (ENDS[k] - STARTS[k] + JOIN)
    M = np.array([[z, 0, (1 - z) * CX], [0, z, (1 - z) * CY]], "f4")
    S.frame = cv2.warpAffine(S.frame, M, (S.w, S.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return S.frame


def paint(S, t, speech=True):
    i = max(0, bisect_right(STARTS, t + 1e-6) - 1)
    blend = ease((t - STARTS[i]) / JOIN) if i else 1.0
    if blend < 1:
        before = shot(S, i - 1, t).copy()
        S.frame = mix(before, shot(S, i, t), blend)
    else:
        shot(S, i, t)
    return S.finish(ease(t / 1.0) * ease((TOTAL - 0.05 - t) / 2.0), words(t) if speech else None, dusk(t) if speech else 0.0)


def sheet(S, first, last):
    Path("build/check").mkdir(parents=True, exist_ok=True)
    rows = []
    for i in range(first, min(last, len(SHOTS))):
        row = []
        for f in (0.25, 0.6, 0.95):
            t = mix(STARTS[i], ENDS[i], f)
            im = cv2.resize(paint(S, t), (640, 360), interpolation=cv2.INTER_AREA)
            cv2.putText(im, f"{i} {SHOTS[i][0]} {t:.1f}", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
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
        pipe.stdin.write(paint(S, f / FPS).tobytes())
        if f % 900 == 0 and f > first:
            print(f"{f / FPS:6.1f} s  {(f - first) / (time.time() - begin):5.1f} frames a second", flush=True)
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("encoding failed")


def whole(jobs=6):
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
    """The radiating field, the four equations and the title."""
    S = Stage(1920, 1080) if wide else Stage(1080, 1920)
    S.begin()
    if wide:
        S.field([dipole(1480, 540, 1.0, 2 * math.pi / 260, 1.3)], GOLD, 0.3, gain=0.9)
        S.field([current(1480, 540, 0.7)], BLUE, 0.3, gain=0.35)
        S.settle()
        x, y = np.meshgrid(np.linspace(0, 1, S.w), np.linspace(0, 1, S.h))
        S.frame *= np.clip(0.18 + 1.3 * (x - 0.22), 0.15, 1)[..., None].astype("f4")
        S.text(110, 330, "Maxwell's", 150, "title", (1, 0.96, 0.88), 1, "l")
        S.text(110, 480, "Equations", 150, "title", (1, 0.96, 0.88), 1, "l")
        S.text(118, 600, "麦克斯韦方程组", 80, "han", (0.95, 0.76, 0.40), 1, "l", spacing=10)
        for i in range(4):
            sc.eq(S, i, 110 + (i % 2) * 520, 740 + (i // 2) * 130, 50, 1, anchor="l")
        S.text(120, 1010, "four lines that make light", 36, "italic", (0.92, 0.88, 0.80), 1, "l")
    else:
        S.field([dipole(540, 1180, 1.0, 2 * math.pi / 240, 1.3)], GOLD, 0.3, gain=0.9)
        S.field([current(540, 1180, 0.7)], BLUE, 0.3, gain=0.35)
        S.settle()
        x, y = np.meshgrid(np.linspace(0, 1, S.w), np.linspace(0, 1, S.h))
        S.frame *= np.clip(0.2 + 1.6 * (y - 0.32), 0.18, 1)[..., None].astype("f4")
        S.text(540, 250, "Maxwell's", 140, "title", (1, 0.96, 0.88), 1)
        S.text(540, 400, "Equations", 140, "title", (1, 0.96, 0.88), 1)
        S.text(540, 520, "麦克斯韦方程组", 78, "han", (0.95, 0.76, 0.40), 1, spacing=10)
        for i in range(4):
            sc.eq(S, i, 540, 660 + 120 * i, 52, 1)
        S.text(540, 1860, "four lines that make light", 40, "italic", (0.92, 0.88, 0.80), 1)
    out = S.finish(1.0)
    Image.fromarray(out).save("out/cover.jpg" if wide else "out/cover-vertical.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "film"
    if what == "covers":
        cover(True)
        cover(False)
    elif what == "still":
        S = Stage()
        for t in sys.argv[2:]:
            Path("build/check").mkdir(parents=True, exist_ok=True)
            Image.fromarray(paint(S, float(t))).save(f"build/check/{float(t):06.1f}.png")
    elif what == "sheet":
        S = Stage()
        first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(SHOTS))
        for i in range(first, last, 6):
            sheet(S, i, min(i + 6, last))
    elif what == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        whole()
