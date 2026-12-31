"""Draw the film.

    python film.py                     the whole picture, in parallel parts, into build/picture.mp4
    python film.py still 12.5 300      single frames into build/check
    python film.py sheet [FIRST LAST]  three frames of every shot, as contact sheets in build/check
    python film.py covers              out/cover.jpg and out/cover-vertical.jpg
    python film.py part F0 F1 PATH     frames F0..F1-1 into one file (used by the whole-film run)
"""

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
import shots as sc
from engine import AMBER, CYAN, GREY, H, IVORY, N, W, Stage, clamp, ease, ease_arr, mix
from script import CHAPTERS
from timeline import CAPTIONS, FPS, SPEC, TOTAL, when

HEADS = {key: (num, en, zh) for _, key, num, en, zh in CHAPTERS}


def card(key):
    num, en, zh = HEADS[key]
    return ("#" + key, 0.0, lambda S, n: sc.heading(S, n, num, en, zh), {})


# (spoken moment, shift in seconds, scene, options). A shot lasts until the next one starts.
SHOTS = [
    ("#open", 0.0, sc.greet_globe, {}),
    ("o_does", -0.6, sc.four_uses, {}),
    ("o_ask", -0.4, sc.three_times, {}),
    ("#title", 0.0, sc.title, {}),
    card("ideas"),
    ("h_loom", -0.4, sc.lovelace, {"year": "1843"}),
    ("h_loom|1", -0.2, sc.loom, {"year": "1843"}),
    ("h_order", -0.3, sc.order, {"year": "1843"}),
    ("h_turing", -0.4, sc.turing, {"year": "1950"}),
    ("h_child", -0.4, sc.child, {"year": "1950"}),
    ("h_two", -0.4, sc.two_ideas, {}),
    card("rules"),
    ("r_dart", -0.4, sc.dartmouth, {"year": "1956"}),
    ("r_symbols", -0.4, sc.symbols, {"year": "1956–80s"}),
    ("r_promise", -0.4, sc.promise, {"year": "1950s–60s"}),
    ("r_promise|1", -0.3, sc.promise, {"year": "1965"}),
    ("r_winter", -0.2, sc.winter1, {"year": "1970s"}),
    ("r_expert", -0.4, sc.experts, {"year": "1980s"}),
    ("r_break", -0.4, sc.broken, {"year": "1980s", "keep": True}),
    ("r_break|1", -0.3, sc.broken, {"year": "1987", "keep": True}),
    ("r_break|2", -0.2, sc.winter2, {"year": "1987–90s"}),
    card("learning"),
    ("l_percept", -0.4, sc.perceptron, {"year": "1958"}),
    ("l_backprop", -0.4, sc.backprop, {"year": "1986"}),
    ("l_cheque", -0.4, sc.cheque, {"year": "1990s"}),
    ("l_missing", -0.4, sc.missing, {}),
    ("l_imagenet", -0.4, sc.imagenet, {"year": "2009–12"}),
    ("l_imagenet|1", -0.3, sc.imagenet, {"year": "2012"}),
    ("l_deep", -0.4, sc.deep, {"year": "2012–16"}),
    ("l_deep|1", -0.3, sc.deep, {"year": "2016"}),
    ("l_attention", -0.4, sc.attention, {"year": "2017"}),
    ("l_scale", -0.4, sc.scaling, {"year": "2020"}),
    card("talk"),
    ("b_gpt3", -0.4, sc.gpt3, {"year": "2020"}),
    ("b_gpt3|1", -0.3, sc.gpt3, {"year": "2020"}),
    ("b_chat", -0.4, sc.chatgpt, {"year": "2022"}),
    ("b_chat|1", -0.3, sc.chatgpt, {"year": "2022–23"}),
    ("b_weekly", -0.4, sc.weekly, {"year": "2025"}),
    ("b_weekly|1", -0.3, sc.weekly, {"year": "2023–26"}),
    card("scale"),
    ("s_compute", -0.4, sc.compute_chart, {}),
    ("s_cost", -0.4, sc.cost, {"year": "2022–24"}),
    ("s_deepseek", -0.4, sc.deepseek, {"year": "2025"}),
    ("s_deepseek|2", -0.3, sc.deepseek, {"year": "2025"}),
    ("s_reason", -0.4, sc.reasoning, {"year": "2024–25"}),
    card("media"),
    ("w_noise", -0.4, sc.diffusion, {}),
    ("w_video", -0.4, sc.video, {"year": "2024–25"}),
    card("agents"),
    ("a_tools", -0.4, sc.agent, {}),
    ("a_code", -0.4, sc.coding, {"year": "2025"}),
    ("a_metr", -0.4, sc.metr, {"year": "2019–26"}),
    card("money"),
    ("m_invest", -0.4, sc.invest, {"year": "2025"}),
    ("m_capex", -0.4, sc.capex, {"year": "2025–26"}),
    ("m_capex|3", -0.4, sc.capex, {"year": "2025"}),
    ("m_energy", -0.4, sc.energy, {"year": "2024–30"}),
    ("m_bubble", -0.4, sc.bubble, {}),
    card("everyday"),
    ("d_use", -0.4, sc.adoption, {"year": "2025"}),
    ("d_uneven", -0.4, sc.uneven, {}),
    ("d_strange", -0.4, sc.strange, {}),
    card("next"),
    ("n_mark", -0.4, sc.mark, {}),
    ("j_exposed", -0.4, sc.exposure, {"year": "2024"}),
    ("j_evidence", -0.4, sc.evidence, {"year": "2023–26"}),
    ("j_evidence|2", -0.3, sc.evidence, {"year": "2023–26", "extra": True}),
    ("j_future", -0.4, sc.two_speeds, {}),
    card("science"),
    ("x_fold", -0.4, sc.fold, {}),
    ("x_nobel", -0.4, sc.nobel, {"year": "2024"}),
    ("x_med", -0.4, sc.medicine, {}),
    ("x_hope", -0.4, sc.hope, {}),
    card("school"),
    ("e_tutor", -0.4, sc.tutor, {"year": "2024"}),
    ("e_tutor|1", -0.3, sc.tutor, {"year": "2024"}),
    ("e_risk", -0.4, sc.thinking, {"year": "2026"}),
    ("c_tools", -0.4, sc.artists, {}),
    ("c_tools|1", -0.3, sc.artists, {}),
    ("c_rights", -0.4, sc.court, {}),
    card("risk"),
    ("k_now", -0.4, sc.harms, {}),
    ("k_misuse", -0.4, sc.misuse, {"year": "2026"}),
    ("k_power", -0.4, sc.concentration, {}),
    ("k_control", -0.4, sc.control, {}),
    card("rulesai"),
    ("g_safety", -0.4, sc.safety, {}),
    ("g_eu", -0.4, sc.eu, {"year": "2024–27"}),
    ("g_world", -0.4, sc.world_rules, {"year": "2023–26"}),
    ("g_world|2", -0.4, sc.world_rules, {"year": "2023–26"}),
    card("futures"),
    ("f_paths", -0.4, sc.paths, {}),
    ("f_choice", -0.4, sc.choices, {}),
    ("#close", 0.0, sc.finale, {"year": "1950"}),
    ("z_credit", -0.6, sc.credit, {}),
]
STARTS = [round(when(spot, shift) * FPS) / FPS for spot, shift, *_ in SHOTS]
assert all(b - a > 2.0 for a, b in zip(STARTS, STARTS[1:])), [(SHOTS[i][0], round(b - a, 2)) for i, (a, b) in enumerate(zip(STARTS, STARTS[1:])) if b - a <= 2.0]
ENDS = STARTS[1:] + [TOTAL]

# Every point has its own timing and path, fixed for the whole film.
R = np.random.default_rng(1)
DELAY = (R.random(N) ** 1.4 * 0.9).astype("f4")
FLIGHT = (1.1 + 0.5 * R.random(N)).astype("f4")
SWIRL_A = (30 + 140 * R.random(N) ** 2).astype("f4")
SWIRL_ANG = (R.random(N) * 2 * math.pi).astype("f4")
SWIRL_SPIN = R.normal(0, 1.6, N).astype("f4")
PHASE = (R.random(N) * 2 * math.pi).astype("f4")
WOBBLE = (0.5 + R.random(N)).astype("f4")
DUST0 = (R.random((N, 2)) * (W + 200, H + 200) - 100).astype("f4")
DUST_C = (np.array(IVORY, "f4") * (0.025 + 0.05 * R.random((N, 1)) ** 3)).astype("f4")
# Seeds count only the original shots, so a shot added later ("extra") leaves every other shot's points as they were.
_SEEDS, _c = [], 0
for _s in SHOTS:
    _SEEDS.append(100 + _c if not _s[3].get("extra") else 5000 + len(_SEEDS))
    _c += 0 if _s[3].get("extra") else 1
PERMS = [np.random.default_rng(seed).permutation(N) for seed in _SEEDS]
for k in range(1, len(SHOTS)):
    if SHOTS[k][3].get("keep"):  # the picture carries on: every point keeps its place
        PERMS[k] = PERMS[k - 1]
SETTLE = 0.9 + 1.6 + 0.1  # seconds after an entry by which every point has landed


def dust(t):
    x = DUST0[:, 0] + 26 * np.sin(t * 0.06 * WOBBLE + PHASE) + t * 3.0
    y = DUST0[:, 1] + 18 * np.cos(t * 0.05 * WOBBLE + PHASE * 1.3) - t * 1.2
    return np.stack([x % (W + 200) - 100, y % (H + 200) - 100], 1).astype("f4")


def target(S, k, t, alpha, hold=False):
    """Where shot k wants every point at time t, and when each point's current journey began.
    hold: the shot is ending; its scene keeps the look of its last moment while its points fly on."""
    S.alpha = alpha
    _, _, scene, _ = SHOTS[k]
    ts = min(t, ENDS[k] - 1.0 / FPS) if hold else t
    parts = scene(S, sc.Now(ts, STARTS[k], ENDS[k])) or []
    pos, col = dust(t), DUST_C.copy()
    entry = np.full(N, STARTS[k], "f4")
    waiting = np.zeros(N, bool)
    off = 0
    for p in parts:
        pts, cols = p.eval(ts)
        m = len(pts)
        assert off + m <= N, (SHOTS[k][0], off + m)
        idx = PERMS[k][off:off + m]
        off += m
        at = STARTS[k] if p.at is None else max(STARTS[k], p.at)
        entry[idx] = at
        if ts >= at:
            pos[idx] = pts
            col[idx] = cols * p.gain
        else:
            waiting[idx] = True
    return pos, col, entry, waiting


def progress(t, t0):
    return ease_arr((t - t0 - DELAY) / FLIGHT)


def points(S, t):
    k = max(0, bisect_right(STARTS, t + 1e-6) - 1)
    a = STARTS[k]
    S.under, S.over = [], []
    late = t - a < SETTLE
    if late and k:
        prev, pcol, _, _ = target(S, k - 1, t, 1 - ease((t - a) / 0.5), hold=True)
    pos, col, entry, waiting = target(S, k, t, ease((t - a - 0.2) / 0.8))
    d = dust(t)
    # leg 1: from the previous shot (or from dust in the first shot) to this shot's target, or to dust for parts not yet in
    src = prev if late and k else d
    scol = pcol if late and k else DUST_C
    s1 = progress(t, a)
    first = entry <= a + 1e-4
    dest = np.where((first & ~waiting)[:, None], pos, d)
    dcol = np.where((first & ~waiting)[:, None], col, DUST_C)
    out = src + (dest - src) * s1[:, None]
    ocol = scol + (dcol - scol) * s1[:, None]
    fly = s1
    # leg 2: parts entering later fly in from the dust
    later = (~first) & (~waiting)
    if later.any():
        s2 = progress(t, entry)
        out[later] = out[later] + (pos[later] - out[later]) * s2[later, None]
        ocol[later] = ocol[later] + (col[later] - ocol[later]) * s2[later, None]
        fly = np.where(later, s2, s1 if late else 1.0)
    elif not late:
        fly = np.ones(N, "f4")
    bump = np.sin(np.pi * fly) * (0.12 if SHOTS[k][3].get("keep") and late else 1.0)
    ang = SWIRL_ANG + SWIRL_SPIN * t
    out = out + np.stack([np.cos(ang), np.sin(ang)], 1) * (SWIRL_A * bump)[:, None]
    ocol = ocol * (1 + 0.8 * bump)[:, None]
    # a faint shimmer, so that nothing is ever quite still
    out = out + np.stack([np.sin(t * 1.3 * WOBBLE + PHASE), np.cos(t * 1.1 * WOBBLE + PHASE)], 1) * 0.45
    ocol = ocol * (0.88 + 0.12 * np.sin(t * 2.0 * WOBBLE + PHASE * 3))[:, None]
    return out, ocol, k


def year_label(S, t, k):
    """The period shown at the top left, crossfading when it changes."""
    y = SHOTS[k][3].get("year")
    py = SHOTS[k - 1][3].get("year") if k else None
    a = STARTS[k]
    if y == py:
        S.alpha = 1.0
        if y:
            S.text(90, 92, y, 40, "serif", AMBER, 0.95, "l")
        return
    S.alpha = 1.0
    if py:
        S.text(90, 92, py, 40, "serif", AMBER, 0.95 * (1 - ease((t - a) / 0.5)), "l")
    if y:
        S.text(90, 92, y, 40, "serif", AMBER, 0.95 * ease((t - a - 0.3) / 0.7), "l")


def words(t):
    for i, (a, b, en, zh, _) in enumerate(CAPTIONS):
        if a - 0.06 <= t < b:
            joined = i and CAPTIONS[i - 1][1] > a - 0.02
            follows = i + 1 < len(CAPTIONS) and CAPTIONS[i + 1][0] < b + 0.02
            return en, zh, (1 if joined else ease((t - a + 0.06) / 0.2)) * (1 if follows else ease((b - t) / 0.2))
    return None


def dusk(t):
    return max([0.0] + [min(ease((t - a + 0.6) / 0.5), ease((b + 0.6 - t) / 0.5)) for a, b, *_ in CAPTIONS if a - 0.6 < t < b + 0.6])


def paint(S, t, speech=True):
    pos, col, k = points(S, t)
    year_label(S, t, k)
    spec = max([0.0] + [window(t, a, b, 0.5, 0.6) for a, b in SPEC])
    if spec > 0:
        S.alpha = 1.0
        S.tag(1700, 86, "SPECULATION", "推测", AMBER, spec)
    fade = ease(t / 1.2) * ease((TOTAL - t - 0.05) / 2.5)
    return S.render(pos, col, t, words(t) if speech else None, dusk(t) if speech else 0.0, fade)


def window(t, a, b, rise, fall):
    return ease((t - a) / rise) * ease((b - t) / fall)


def sheet(first, last):
    S = Stage()
    Path("build/check").mkdir(parents=True, exist_ok=True)
    for g in range(first, last, 6):
        rows = []
        for i in range(g, min(g + 6, last, len(SHOTS))):
            row = []
            for f in (0.3, 0.65, 0.97):
                t = mix(STARTS[i], ENDS[i], f)
                im = cv2.resize(paint(S, t), (640, 360), interpolation=cv2.INTER_AREA)
                cv2.putText(im, f"{i} {SHOTS[i][0]} {t:.1f}", (6, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                row.append(im)
            rows.append(np.hstack(row))
        Image.fromarray(np.vstack(rows)).save(f"build/check/sheet_{g:02}.png")
        print("sheet", g, flush=True)


def render(f0, f1, path):
    S = Stage()
    enc = sp.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-g", str(FPS * 2), path], stdin=sp.PIPE)
    begin = time.time()
    for f in range(f0, f1):
        enc.stdin.write(paint(S, f / FPS).tobytes())
        if (f - f0) % 900 == 0 and f > f0:
            print(f"{path}: {f / FPS:6.1f} s, {(f - f0) / (time.time() - begin):4.1f} fps", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("encoding failed")


def whole(jobs):
    frames = round(TOTAL * FPS)
    cuts = [0] + [round(min(STARTS, key=lambda s: abs(s - TOTAL * j / jobs)) * FPS) for j in range(1, jobs)] + [frames]
    names = [f"build/part{j}.mp4" for j in range(jobs)]
    runs = [sp.Popen([sys.executable, __file__, "part", str(a), str(b), nm]) for a, b, nm in zip(cuts, cuts[1:], names)]
    if any([r.wait() for r in runs]):
        raise SystemExit("drawing failed")
    Path("build/parts.txt").write_text("".join(f"file '{Path(nm).name}'\n" for nm in names), encoding="utf8")
    sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "build/parts.txt", "-c", "copy", "build/picture.mp4"], check=True)
    for nm in names + ["build/parts.txt"]:
        Path(nm).unlink()


def cover(wide):
    """The title over a globe of points and a field of attention arcs."""
    from engine import globe, text_points, Part

    w, h = (1920, 1080) if wide else (1080, 1920)
    S = Stage(w, h)
    t = 10.0
    S.under, S.over = [], []
    if wide:
        g = globe(1500, 540, 420, 52000, 25.0, 0.35, CYAN)
        title = text_points("The Age of AI", "serif", 140, 540, 520, 12000, IVORY)
    else:
        g = globe(540, 1400, 430, 52000, 25.0, 0.35, CYAN)
        title = text_points("The Age", "serif", 150, 540, 430, 7000, IVORY)
    pos, col = g
    rr = np.random.default_rng(3)
    dustp = rr.random((N, 2)).astype("f4") * (w, h)
    allp = np.concatenate([pos, title[0], dustp[: N - len(pos) - len(title[0])]])
    allc = np.concatenate([col * 0.9, title[1], np.tile(np.array(IVORY, "f4") * 0.04, (N - len(pos) - len(title[0]), 1))])
    if wide:
        S.text(540, 640, "智能时代", 70, "zhserif", (0.95, 0.80, 0.52), 1, spacing=14)
        S.text(540, 740, "seventy years of ideas · four years of boom", 32, "italic", IVORY, 0.92)
        S.text(540, 786, "and the questions they leave us", 32, "italic", IVORY, 0.92)
        S.text(540, 900, "history · the boom · the future", 26, "sans", AMBER, 0.95, spacing=2)
    else:
        t2 = text_points("of AI", "serif", 150, 540, 600, 6000, IVORY)
        allp = np.concatenate([allp[: N - len(t2[0])], t2[0]])
        allc = np.concatenate([allc[: N - len(t2[0])], t2[1]])
        S.text(540, 730, "智能时代", 72, "zhserif", (0.95, 0.80, 0.52), 1, spacing=14)
        S.text(540, 830, "seventy years of ideas", 36, "italic", IVORY, 0.92)
        S.text(540, 880, "four years of boom", 36, "italic", IVORY, 0.92)
        S.text(540, 930, "and the questions they leave us", 36, "italic", IVORY, 0.92)
        S.text(540, 1820, "history · the boom · the future", 28, "sans", AMBER, 0.95, spacing=2)
    out = S.render(allp, allc, t, None, 0.0, 1.0)
    Image.fromarray(out).save("out/cover.jpg" if wide else "out/cover-vertical.jpg", quality=93, subsampling=0)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "film"
    if what == "still":
        S = Stage()
        Path("build/check").mkdir(parents=True, exist_ok=True)
        for t in sys.argv[2:]:
            Image.fromarray(paint(S, float(t))).save(f"build/check/still_{float(t):07.2f}.png")
    elif what == "sheet":
        a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(SHOTS))
        sheet(a, b)
    elif what == "covers":
        cover(True)
        cover(False)
    elif what == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        whole(int(os.environ.get("WORKERS", "6")))
