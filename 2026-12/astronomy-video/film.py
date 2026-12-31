"""Draw the film: python film.py [still SECONDS ... | sheet [FIRST LAST] | covers | part FIRST LAST PATH]"""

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
import scenes as sc
import sky
from engine import Stage, ease, mix
from timeline import CAPTIONS, FPS, TOTAL, when


def card(numeral, en, zh, ra, dec, spin=0.0):
    return lambda S, n: sc.card(S, n, numeral, en, zh, ra, dec, spin)


# Each shot starts at a spoken moment, a little before or after it, and lasts until the next.
SHOTS = [
    ("#open", 0.0, sc.opening),
    ("o_ask", -0.5, sc.stargazer),
    ("o_ask|2", -0.3, sc.cliffs_reveal),
    ("#title", 0.0, sc.title),
    ("t_plan", -0.4, sc.journey),
    ("#sky", 0.0, card("I", "The turning sky", "转动的天空", 11.0, 55, 0.2)),
    ("s_turn", -0.4, sc.turning),
    ("s_earth", -0.4, sc.earth_axis),
    ("s_polaris", -0.4, sc.trails),
    ("s_sphere", -0.4, sc.celestial_sphere),
    ("s_const", -0.4, sc.orion_sky),
    ("s_depth", -0.4, sc.orion_depth),
    ("s_year", -0.4, sc.year_orbit),
    ("s_wander", -0.4, sc.mars_loop),
    ("s_moon", -0.4, sc.moon_phases),
    ("#place", 0.0, card("II", "Finding our place", "找到我们的位置", 10.2, 14, -0.1)),
    ("p_ptolemy", -0.4, sc.ptolemy),
    ("p_copernicus", -0.4, sc.copernicus),
    ("p_kepler", -0.4, sc.kepler),
    ("p_galileo", -0.4, sc.galileo),
    ("p_newton", -0.4, sc.newton),
    ("p_orbit", -0.4, sc.cannon),
    ("#light", 0.0, card("III", "Messages in light", "光里的信息", 5.5, -4, 0.1)),
    ("l_light", -0.4, sc.starlight),
    ("l_bucket", -0.4, sc.mirror),
    ("l_prism", -0.4, sc.prism),
    ("l_payne", -0.4, sc.payne),
    ("l_shift", -0.4, sc.doppler),
    ("l_bands", -0.4, sc.bands),
    ("l_far", -0.4, sc.light_travel),
    ("l_past", -0.4, sc.andromeda),
    ("#family", 0.0, card("IV", "The Sun's family", "太阳的家族", 16.5, -22, 0.3)),
    ("f_sun", -0.4, sc.sun_scale),
    ("f_rocky", -0.4, sc.rocky),
    ("f_belt", -0.4, sc.belt),
    ("f_giants", -0.4, sc.giants),
    ("f_ice", -0.4, sc.ice),
    ("f_scale", -0.4, sc.scale_walk),
    ("f_dot", -0.4, sc.pale_dot),
    ("#stars", 0.0, card("V", "The lives of stars", "恒星的一生", 17.8, -29, -0.2)),
    ("st_cloud", -0.4, lambda S, n: sc.nebula(S, n, "rho_oph", 1.0, 1.18, (0.5, 0.5), (0.47, 0.42), ("Rho Ophiuchi · Webb", "蛇夫座ρ星云 · 韦布"))),
    ("st_nursery", -0.4, lambda S, n: sc.nebula(S, n, "cliffs", 1.5, 1.2, (0.35, 0.6), (0.45, 0.55), ("the Carina Nebula · Webb", "船底座星云 · 韦布"))),
    ("st_colour", -0.4, sc.hr),
    ("st_mass", -0.4, sc.lifetimes),
    ("st_sun", -0.4, sc.sun_future),
    ("st_boom", -0.4, sc.supernova),
    ("st_crab", -0.4, sc.crab),
    ("st_core", -0.4, sc.remnant),
    ("st_eht", -0.4, sc.eht),
    ("st_dust", -0.4, sc.stardust),
    ("#galaxies", 0.0, card("VI", "Island universes", "宇宙岛", 0.71, 41.3, 0.4)),
    ("g_band", -0.4, sc.mw_band),
    ("g_shape", -0.4, sc.milky_way),
    ("g_centre", -0.3, sc.sgra),
    ("g_leavitt", -0.4, sc.leavitt),
    ("g_hubble", -0.4, sc.hubble_andromeda),
    ("g_deep", -0.4, sc.deep_field),
    ("g_expand", -0.4, sc.expansion),
    ("#universe", 0.0, card("VII", "The whole universe", "整个宇宙", 12.9, 28, 0.0)),
    ("u_bang", -0.4, sc.big_bang),
    ("u_cmb", -0.4, sc.cmb),
    ("u_dark", -0.4, sc.rotation_curve),
    ("u_dark|3", -0.3, sc.bullet),
    ("u_energy", -0.4, sc.budget),
    ("u_worlds", -0.4, sc.worlds),
    ("u_open", -0.4, sc.open_questions),
    ("#tonight", 0.0, card("VIII", "Your turn", "轮到你了", 20.7, 42, 0.2)),
    ("y_go", -0.4, sc.tonight),
    ("y_bino", -0.4, sc.binoculars),
    ("y_end", -0.4, sc.ending),
    ("y_credit", -0.6, sc.credit),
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
    sc_n = sc.Now(t, STARTS[k], ENDS[k])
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
    S.load_stars(sky.catalogue())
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
    """The Cosmic Cliffs under the title, set for each shape."""
    S = Stage(1920, 1080) if wide else Stage(1080, 1920)
    S.begin()
    from engine import GOLD, IVORY

    if wide:
        S.cover("cliffs", (0.5, 0.56), 1.0, 1.0)
        S.gradient(0, 1080, (0, 0, 0), 0.55, 0.1)
        S.text(960, 300, "Looking Up", 190, "title", IVORY, 1.0, spacing=0.03, shadow=0.7)
        S.text(960, 445, "仰  望  星  空", 76, "hanlight", GOLD, 1.0, spacing=0.1, shadow=0.7)
        S.line([(960 - 250, 520), (960 + 250, 520)], GOLD, 1.4, 0.8)
        S.text(960, 570, "AN INTRODUCTION TO ASTRONOMY  ·  天文学入门", 28, "sans", IVORY, 1.0, spacing=0.22, shadow=0.7)
    else:
        S.cover("pillars", (0.715, 0.52), 1.22, 1.0)
        S.gradient(0, 1920, (0, 0, 0), 0.75, 0.0)
        S.text(540, 330, "Looking", 170, "title", IVORY, 1.0, shadow=0.7)
        S.text(540, 500, "Up", 170, "title", IVORY, 1.0, shadow=0.7)
        S.text(540, 650, "仰  望  星  空", 72, "hanlight", GOLD, 1.0, spacing=0.1, shadow=0.7)
        S.line([(540 - 200, 730), (540 + 200, 730)], GOLD, 1.4, 0.8)
        S.text(540, 780, "AN INTRODUCTION TO ASTRONOMY", 26, "sans", IVORY, 1.0, spacing=0.2, shadow=0.7)
        S.text(540, 830, "天文学入门", 30, "hansans", GOLD, 1.0, spacing=0.3, shadow=0.7)
    out = S.finish(1.0, grain=0.006)
    Image.fromarray(out).save("out/cover.jpg" if wide else "out/cover-vertical.jpg", quality=94, subsampling=0)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "film"
    if what == "covers":
        cover(True)
        cover(False)
    elif what == "still":
        S = Stage()
        S.load_stars(sky.catalogue())
        Path("build/check").mkdir(parents=True, exist_ok=True)
        for t in sys.argv[2:]:
            Image.fromarray(paint(S, float(t))).save(f"build/check/{float(t):06.1f}.png")
    elif what == "sheet":
        S = Stage()
        S.load_stars(sky.catalogue())
        first, last = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, len(SHOTS))
        for i in range(first, last, 8):
            sheet(S, i, min(i + 8, last))
    elif what == "part":
        render(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        whole()
