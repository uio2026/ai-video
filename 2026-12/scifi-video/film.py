"""Draw the film: python film.py [still SECONDS ... | sheet [FIRST LAST] | covers | part FIRST LAST PATH | redo PART]"""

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
import kit
import scenes_a as A
import scenes_b as B
from engine import AMBER, IVORY, Stage, ease, mix
from script import CHAPTERS
from timeline import CAPTIONS, FPS, TOTAL, when

NAMES = {key: (en, zh, years) for _, key, en, zh, years in CHAPTERS}


def card(key):
    en, zh, years = NAMES[key]
    return lambda S, n: kit.card(S, n, key, en, zh, years)


# Each shot starts at a spoken moment, a little before or after it, and lasts until the next; the last field is its era's look.
SHOTS = [
    ("#open", 0.0, A.opening, "night"),
    ("o_lucian", -0.4, A.lucian_whirl, "night"),
    ("o_lucian|2", -0.3, A.lucian_war, "worlds"),
    ("o_lies", -0.4, A.what_if, "night"),
    ("o_this", -0.4, A.questions, "night"),
    ("#title", 0.0, A.title, "night"),
    ("#worlds", 0.0, card("worlds"), "worlds"),
    ("w_kepler", -0.4, A.kepler, "worlds"),
    ("w_godwin", -0.4, A.godwin, "worlds"),
    ("w_cavendish", -0.4, A.cavendish, "worlds"),
    ("w_future", -0.4, A.mercier, "worlds"),
    ("#prometheus", 0.0, card("prometheus"), "prometheus"),
    ("s_summer", -0.4, A.summer, "prometheus"),
    ("s_mary", -0.4, A.mary, "prometheus"),
    ("s_monster", -0.4, A.monster, "prometheus"),
    ("s_first", -0.4, A.owe, "prometheus"),
    ("s_last", -0.4, A.lastman, "prometheus"),
    ("#voyages", 0.0, card("voyages"), "voyages"),
    ("v_verne", -0.4, A.verne, "voyages"),
    ("v_voyages", -0.4, A.voyages3, "voyages"),
    ("v_moon", -0.4, A.verne_moon, "voyages"),
    ("v_real", -0.4, A.verne_real, "voyages"),
    ("v_robida", -0.4, A.robida, "voyages"),
    ("v_wells", -0.4, A.wells, "voyages"),
    ("v_time", -0.4, A.timemachine, "voyages"),
    ("v_martians", -0.4, A.martians, "voyages"),
    ("v_paths", -0.4, A.two_roads, "voyages"),
    ("#machines", 0.0, card("machines"), "machines"),
    ("m_melies", -0.4, A.melies, "machines"),
    ("m_rokeya", -0.4, A.rokeya, "machines"),
    ("m_forster", -0.4, A.forster, "machines"),
    ("m_robot", -0.4, A.robots, "machines"),
    ("m_we", -0.4, A.glass_city, "machines"),
    ("m_rockets", -0.4, A.rockets, "machines"),
    ("m_luxun", -0.4, A.luxun, "machines"),
    ("#golden", 0.0, card("golden"), "golden"),
    ("g_gernsback", -0.4, B.gernsback, "golden"),
    ("g_pulps", -0.4, B.pulps, "golden"),
    ("g_campbell", -0.4, B.campbell, "golden"),
    ("g_asimov", -0.4, B.asimov_laws, "golden"),
    ("g_clarke", -0.4, B.clarke_orbit, "golden"),
    ("g_atom", -0.4, B.atom, "many"),
    ("g_fears", -0.4, B.fears, "golden"),
    ("g_sputnik", -0.4, B.sputnik, "golden"),
    ("#inner", 0.0, card("inner"), "inner"),
    ("i_newwave", -0.4, B.inner, "inner"),
    ("i_dune", -0.4, B.dune, "inner"),
    ("i_east", -0.4, B.solaris, "inner"),
    ("i_trek", -0.4, B.trek, "inner"),
    ("i_2001", -0.4, B.odyssey, "inner"),
    ("i_moon", -0.4, B.moonwalk, "inner"),
    ("i_human", -0.4, B.human, "inner"),
    ("i_starwars", -0.4, B.starwars, "inner"),
    ("#cyber", 0.0, card("cyber"), "cyber"),
    ("c_screens", -0.4, B.screens, "cyber"),
    ("c_gibson", -0.4, B.gibson, "cyber"),
    ("c_punk", -0.4, B.punk, "cyber"),
    ("c_japan", -0.4, B.japan, "cyber"),
    ("c_butler", -0.4, B.butler, "cyber"),
    ("c_web", -0.4, B.web, "cyber"),
    ("#many", 0.0, card("many"), "many"),
    ("n_world", -0.4, B.many_world, "many"),
    ("n_liu", -0.4, B.liu, "many"),
    ("n_hugo", -0.4, B.hugo, "many"),
    ("n_voices", -0.4, B.voices, "many"),
    ("n_now", -0.4, B.now, "many"),
    ("#close", 0.0, B.rehearse, "many"),
    ("x_moon", -0.4, B.ending, "many"),
    ("x_credit", -0.6, B.credit, "night"),
]

STARTS = [round(when(spot, shift) * FPS) / FPS for spot, shift, *_ in SHOTS]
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


def draw(S, k, t):
    SHOTS[k][2](S, kit.Now(t, STARTS[k], ENDS[k]))


def blend_look(a, b, f):
    la, lb = kit.LOOKS[a], kit.LOOKS[b]
    return {k: mix(la.get(k, 0.0), lb.get(k, 0.0), f) for k in set(la) | set(lb)}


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
        look = blend_look(SHOTS[i - 1][3], SHOTS[i][3], blend)
    else:
        S.begin()
        draw(S, i, t)
        look = kit.LOOKS[SHOTS[i][3]]
    d = dusk(t) if speech else 0.0
    light = look.get("paper", 0.0)  # pale pages need a deeper shade beneath the captions
    fade = ease(t / 1.2) * ease((TOTAL - 0.05 - t) / 2.5)
    return S.finish(fade, words(t) if speech else None, look=look, shade=0.55 * d * (1 + 0.5 * light),
                    shade_color=(0.10 * light, 0.065 * light, 0.04 * light))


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
         "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
         "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-g", str(FPS * 2), path], stdin=sp.PIPE)
    begin = time.time()
    for f in range(first, last):
        pipe.stdin.write(paint(S, f / FPS).tobytes())
        if f % 900 == 0 and f > first:
            print(f"{f / FPS:6.1f} s  {(f - first) / (time.time() - begin):5.1f} frames a second", flush=True)
    pipe.stdin.close()
    if pipe.wait():
        raise SystemExit("encoding failed")


def edges_of(first, last, jobs):
    """Frames at which to split a stretch of film into parts, each beginning with a shot."""
    inner = [round(min(STARTS, key=lambda s: abs(s - mix(first, last, k / jobs) / FPS)) * FPS) for k in range(1, jobs)]
    return [first] + sorted(set(e for e in inner if first < e < last)) + [last]


def draw_parts(edges, stem):
    """Draw the parts side by side and join them into one file; every part begins with a keyframe."""
    names = [f"build/{stem}{k}.mp4" for k in range(len(edges) - 1)]
    runs = [sp.Popen([sys.executable, __file__, "part", str(a), str(b), name]) for a, b, name in zip(edges, edges[1:], names)]
    if any([r.wait() for r in runs]):
        raise SystemExit("drawing failed")
    Path("build/parts.txt").write_text("".join(f"file '{Path(n).name}'\n" for n in names), encoding="utf8")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", "build/parts.txt", "-c", "copy", f"build/{stem}.mp4"], check=True)
    for name in names + ["build/parts.txt"]:
        Path(name).unlink()


def whole(jobs=5):
    draw_parts(edges_of(0, round(TOTAL * FPS), jobs), "picture")


def redo(k, jobs=5, splice_only=False):
    """Draw part k of the film again, in pieces side by side, and splice it into build/picture.mp4 without
    re-encoding the other parts (each part of the first drawing began with a keyframe)."""
    edges = edges_of(0, round(TOTAL * FPS), jobs)
    if not splice_only:
        draw_parts(edges_of(edges[k], edges[k + 1], jobs), "redo")
    times = ",".join(f"{(e - 0.5) / FPS:.6f}" for e in edges[1:-1])  # half a frame early, so each cut lands on its keyframe
    sp.run(["ffmpeg", "-v", "error", "-y", "-i", "build/picture.mp4", "-c", "copy", "-f", "segment", "-segment_times", times,
            "-reset_timestamps", "1", "build/seg%d.mp4"], check=True)
    segs = [f"seg{j}.mp4" for j in range(jobs)]
    segs[k] = "redo.mp4"
    Path("build/parts.txt").write_text("".join(f"file '{n}'\n" for n in segs), encoding="utf8")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", "build/parts.txt", "-c", "copy", "build/picture_new.mp4"], check=True)
    frames = int(sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets",
                                  "-of", "csv=p=0", "build/picture_new.mp4"], text=True))
    assert frames == round(TOTAL * FPS), frames
    Path("build/picture_new.mp4").replace("build/picture.mp4")
    for name in [f"build/{n}" for n in segs] + [f"build/seg{k}.mp4", "build/parts.txt"]:
        Path(name).unlink(missing_ok=True)


def cover(wide):
    """One Moon cut into eight strips, each drawn as an age of science fiction drew it, under the title."""
    w, h = (1920, 1080) if wide else (1080, 1920)
    S = Stage(w, h)
    cx, cy, r = (w * 0.5, h * 0.37, 300) if wide else (w * 0.5, h * 0.30, 360)
    layers = []
    for style in kit.ERAS + ["sky"]:
        S.begin()
        kit.stars(S, 3.0, seed=11, count=900 if wide else 1100, alpha=0.9)
        if style != "sky":
            kit.moon(S, style, cx, cy, r, 3.0, 1.0)
        look = kit.LOOKS[{"engraved": "worlds", "storm": "prometheus", "victorian": "voyages", "melies": "machines", "pulp": "golden",
                          "photo": "inner", "wire": "cyber", "modern": "many", "sky": "many"}[style]]
        layers.append(S.finish(1.0, grain=0.0, look=look).astype("f4"))
    sky = layers.pop()
    yy, xx = np.mgrid[0:h, 0:w]
    inside = np.clip(r + 0.5 - np.hypot(xx - cx, yy - cy), 0, 1)[..., None]  # the Moon's disc, with a soft edge
    along = (xx - (cx - r)) / (2 * r) if wide else (yy - (cy - r)) / (2 * r)
    strip = np.clip((along * 8).astype(int), 0, 7)
    moon = np.zeros_like(sky)
    for k, im in enumerate(layers):
        moon[strip == k] = im[strip == k]
    out = (sky * (1 - inside) + moon * inside).round().astype("u1")
    rgba = np.dstack([out, np.full(out.shape[:2], 255, "u1")])
    S.begin()
    S.image(S.picture("cover_base", rgba), w / 2, h / 2, w, h)
    if wide:
        S.gradient(h * 0.66, h, (0, 0, 0), 0.0, 0.9)
        S.text(w / 2, 860, "Tomorrow, Imagined", 128, "title", IVORY, 1.0, spacing=0.01, shadow=0.8)
        S.text(w / 2, 962, "想 象 明 天", 54, "hanlight", AMBER, 1.0, spacing=0.15, shadow=0.8)
        S.text(w / 2, 1032, "A HISTORY OF SCIENCE FICTION  ·  科幻简史", 26, "sans", IVORY, 1.0, spacing=0.22, shadow=0.8)
    else:
        S.gradient(h * 0.56, h, (0, 0, 0), 0.0, 0.92)
        S.text(w / 2, 1250, "Tomorrow,", 136, "title", IVORY, 1.0, shadow=0.8)
        S.text(w / 2, 1400, "Imagined", 136, "title", IVORY, 1.0, shadow=0.8)
        S.text(w / 2, 1530, "想 象 明 天", 60, "hanlight", AMBER, 1.0, spacing=0.15, shadow=0.8)
        S.line([(w / 2 - 200, 1600), (w / 2 + 200, 1600)], AMBER, 1.4, 0.8)
        S.text(w / 2, 1655, "A HISTORY OF SCIENCE FICTION", 28, "sans", IVORY, 1.0, spacing=0.2, shadow=0.8)
        S.text(w / 2, 1712, "科幻简史", 34, "hansans", AMBER, 1.0, spacing=0.3, shadow=0.8)
    # the eight years beside their strips
    for k, year in enumerate(kit.ERA_YEARS):
        if wide:
            x = mix(cx - r, cx + r, (k + 0.5) / 8)
            S.text(x, cy + r + 44, year, 19, "sans", AMBER, 0.85, spacing=0.12, shadow=0.8)
        else:
            y = mix(cy - r, cy + r, (k + 0.5) / 8)
            S.text(cx + r + 64, y, year, 22, "sans", AMBER, 0.85, spacing=0.15, shadow=0.8)
    img = S.finish(1.0, grain=0.005, vignette=0.4)
    Image.fromarray(img).save("out/cover.jpg" if wide else "out/cover-vertical.jpg", quality=94, subsampling=0)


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
    elif what == "redo":
        redo(int(sys.argv[2]), splice_only="--splice" in sys.argv)
    else:
        whole()
