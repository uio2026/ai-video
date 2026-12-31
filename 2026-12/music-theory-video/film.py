"""Draw the film. Usage:
  python film.py                 render every frame into build/picture.mp4 (parallel; WORKERS processes)
  python film.py still T [T...]  draw single frames at T seconds into build/check/still_T.png
  python film.py sheet           three frames of every step into build/check/sheet_<scene>.png
  python film.py covers          draw out/cover.jpg and out/cover-vertical.jpg
"""
import math
import os
import subprocess
import sys
import time
from multiprocessing import Process

import numpy as np
import skia

import stage
from stage import *  # noqa
from clock import Ctx
import scenes1 as S1
import scenes2 as S2

OUT = os.path.join(HERE, "out")
CHECK = os.path.join(B, "check")
DRAW = {"open": S1.draw_open, "sound": S1.draw_sound, "harmonic": S1.draw_harmonic, "keys": S1.draw_keys,
        "staff": S1.draw_staff, "intervals": S1.draw_intervals, "scales": S1.draw_scales, "circle": S2.draw_circle,
        "chords": S2.draw_chords, "harmony": S2.draw_harmony, "rhythm": S2.draw_rhythm, "melody": S2.draw_melody,
        "modes": S2.draw_modes, "tension": S2.draw_tension, "beyond": S2.draw_beyond, "close": S2.draw_close}


FX, FY = 960.0, 478.0       # the screen point the camera centres the subject on (above the captions)
REGION = (1800.0, 820.0)     # the screen area the subject may fill: 60..1860 across, 68..888 down
FRAMING = os.path.join(B, "framing.json")
_FR = {}


def content(c, t, X, cm=None, header=False):
    """Draw the picture's subject (everything but the wood, the light and the captions) under camera cm."""
    sc = X.scene_at(t)
    if cm is not None:
        s_, fx_, fy_ = cm
        c.save()
        c.translate(FX, FY)
        c.scale(s_, s_)
        c.translate(-fx_, -fy_)
    card = S1.card_of(sc)
    if card is not None:
        S1.draw_card(c, t, card)
    DRAW[sc["id"]](c, t, X, sc)
    if cm is not None:
        c.restore()


def framing():
    """Pre-pass: where the subject sits over time. For every quarter second, the box around everything drawn
    (at quarter size, without the camera); the camera then frames that box so the subject fills the screen."""
    import json
    X = Ctx()
    sw, sh = W // 4, H // 4
    surf = skia.Surface(sw, sh)
    c = surf.getCanvas()
    out = {}
    t = 0.0
    n = int(X.total * 4)
    rows = []
    for i in range(n + 1):
        t = i / 4
        stage.PAPERS.clear()
        c.clear(skia.ColorTRANSPARENT)
        c.save()
        c.scale(0.25, 0.25)
        content(c, t, X)
        c.restore()
        a = surf.toarray()[..., 3]
        ys, xs = np.nonzero(a > 40)
        if len(xs) < 20:
            rows.append(None)
        else:
            x0, x1 = xs.min() * 4.0, (xs.max() + 1) * 4.0
            y0, y1 = ys.min() * 4.0, (ys.max() + 1) * 4.0
            rows.append([round(float(x0), 1), round(float(y0), 1), round(float(x1), 1), round(float(y1), 1)])
        if i % 400 == 0:
            print(f"  framing {i}/{n}", flush=True)
    json.dump({"step": 0.25, "boxes": rows}, open(FRAMING, "w"))
    print("  wrote", FRAMING)


def _smooth(v, k):
    """Zero-phase smoothing (forward and backward exponential) with k samples' time constant."""
    v = np.array(v, float)
    al = 1.0 / (1.0 + k)
    for rng in (range(1, len(v)), range(len(v) - 2, -1, -1)):
        for i in rng:
            j = i - 1 if rng.step == 1 else i + 1
            v[i] = v[j] + al * (v[i] - v[j])
    return v


def _plan(X):
    """Per scene, the camera curve (scale, focus) that frames the subject, from the framing pre-pass."""
    import json
    if "plan" in _FR:
        return _FR["plan"]
    plan = {}
    if not os.path.exists(FRAMING):
        _FR["plan"] = plan
        return plan
    d = json.load(open(FRAMING))
    st, boxes = d["step"], d["boxes"]
    for k, sc in enumerate(X.scenes):
        i0, i1 = int(math.ceil(sc["t0"] / st)), int(sc["t1"] / st)
        if i1 <= i0:
            continue
        idx = list(range(i0, i1 + 1))
        ss, fxs, fys = [], [], []
        for i in idx:
            # the union of what is drawn from 0.5 s before to 2.5 s after: new things arrive already in frame
            bs = [boxes[j] for j in range(max(i0, i - 2), min(i1, i + 10) + 1) if j < len(boxes) and boxes[j]]
            if not bs:
                ss.append(np.nan); fxs.append(np.nan); fys.append(np.nan)
                continue
            x0 = min(b[0] for b in bs) - 40; y0 = min(b[1] for b in bs) - 40
            x1 = max(b[2] for b in bs) + 40; y1 = max(b[3] for b in bs) + 30
            s = min(REGION[0] / (x1 - x0), REGION[1] / (y1 - y0), 1.7)
            s = max(s, 0.92)
            ss.append(s); fxs.append((x0 + x1) / 2); fys.append((y0 + y1) / 2)
        ss, fxs, fys = (np.array(v) for v in (ss, fxs, fys))
        ok = ~np.isnan(ss)
        if not ok.any():
            continue
        xi = np.arange(len(ss))
        for v in (ss, fxs, fys):
            v[~ok] = np.interp(xi[~ok], xi[ok], v[ok])
        # zoom out promptly, push in slowly: take a running minimum of scale over the next 3 s first
        ss = np.array([ss[max(0, i - 4):i + 14].min() for i in range(len(ss))])
        ss, fxs, fys = _smooth(ss, 10), _smooth(fxs, 10), _smooth(fys, 10)
        plan[sc["id"]] = (sc["t0"], st, ss, fxs, fys, i0 * st)
    _FR["plan"] = plan
    return plan


def cam(t, X):
    """The camera at time t: (scale, focus x, focus y). A picture point (x, y) lands on screen at
    (FX + (x - fx) * s, FY + (y - fy) * s). The camera frames the subject (see framing), pushes in slowly and
    drifts in every chapter; in the keyboard chapter it moves in close and travels along the keys."""
    i = next(k for k, s_ in enumerate(X.scenes) if s_ is X.scene_at(t))
    sc = X.scenes[i]
    u = clamp((t - sc["t0"]) / max(1e-6, sc["t1"] - sc["t0"]))
    e = smooth(u)
    pl = _plan(X).get(sc["id"])
    if pl is not None:
        _, st, ss, fxs, fys, ta = pl
        q = clamp((t - ta) / st, 0, len(ss) - 1)
        j = min(int(q), len(ss) - 2) if len(ss) > 1 else 0
        w = q - j if len(ss) > 1 else 0.0
        s0 = ss[j] + (ss[min(j + 1, len(ss) - 1)] - ss[j]) * w
        fx0 = fxs[j] + (fxs[min(j + 1, len(ss) - 1)] - fxs[j]) * w
        fy0 = fys[j] + (fys[min(j + 1, len(ss) - 1)] - fys[j]) * w
    else:
        s0, fx0, fy0 = 1.0, 960.0, 470.0
    s = s0 * (1.0 + 0.04 * e)                                   # the slow push-in
    fx = fx0 + (1 if i % 2 else -1) * (e - 0.5) * 30 / s       # and a gentle drift
    fy = fy0 + (e - 0.5) * 12 / s
    if sc["id"] == "keys":
        import scenes1 as S1_
        ch = X.k("chromatic")
        z = smooth(clamp((t - (ch["t0"] - 2.2)) / 2.6)) * (1 - smooth(clamp((t - (ch["t1"] + 0.4)) / 2.6)))
        if z > 0:
            ns = X.notes("chromatic")[:13]
            xs = [S1_.BIG.center(n["m"])[0] for n in ns]
            ts = [n["t"] for n in ns]
            # a steady glide along the keys: the notes' positions, averaged over 1.6 s, so the camera never stops and starts
            nx = float(np.mean(np.interp([t + d for d in np.linspace(-0.8, 0.8, 17)], ts, xs)))
            nx = min(max(nx, 620.0), 1300.0)
            s = lerp(s, 1.55, z)
            fx = lerp(fx, nx, z)
            fy = lerp(fy, S1_.BIG.y + S1_.BIG.h * 0.45, z)
    return s, fx, fy


def to_screen(x, y, cm):
    s, fx, fy = cm
    return FX + (x - fx) * s, FY + (y - fy) * s


def frame(c, t, X):
    stage.PAPERS.clear()
    background(c)
    sc = X.scene_at(t)
    note_light(c, X.sounding(t), 1.0)
    A = ramp(t, sc["t0"], sc["t0"] + 0.45) * (1 - ramp(t, sc["t1"] - 0.45, sc["t1"]))
    if sc["id"] == "close":
        A = ramp(t, sc["t0"], sc["t0"] + 0.45)
    layer = A < 0.999
    if layer:
        c.saveLayerAlpha(None, int(255 * A))
    content(c, t, X, cam(t, X))
    card = S1.card_of(sc)
    if card is not None:
        S1.header(c, t, sc, card)          # the chapter's name stays put while the camera moves
    if layer:
        c.restore()
    caption_shade(c, 0.8)
    cue, ca = X.cue_at(t)
    if cue is not None and ca > 0:
        draw_caption(c, cue, ca)


def render_range(i0, i1, path, wid):
    X = Ctx()
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    buf = np.empty((H, W, 4), np.uint8)
    info = skia.ImageInfo.Make(W, H, skia.kBGRA_8888_ColorType, skia.kPremul_AlphaType)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
           "-x264-params", "keyint=60:min-keyint=60", path]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    t_start = time.time()
    for i in range(i0, i1):
        t = i / FPS
        c.clear(skia.ColorBLACK)
        frame(c, t, X)
        surf.readPixels(info, buf, W * 4, 0, 0)
        ff.stdin.write(buf.data)
        if (i - i0) % 300 == 0 and wid == 0:
            done = i - i0 + 1
            el = time.time() - t_start
            print(f"  worker 0: {done}/{i1 - i0} frames, {done / max(el, 1e-6):.1f} fps", flush=True)
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg failed for " + path)


def render_all():
    X = Ctx()
    n = int(round(X.total * FPS))
    workers = int(os.environ.get("WORKERS", "8"))
    seg_dir = os.path.join(B, "segments")
    os.makedirs(seg_dir, exist_ok=True)
    for f in os.listdir(seg_dir):
        os.remove(os.path.join(seg_dir, f))
    bounds = [round(n * k / workers) for k in range(workers + 1)]
    # align segment boundaries to the GOP so the joined stream is clean
    bounds = [b - b % 60 if 0 < b < n else b for b in bounds]
    procs = []
    paths = []
    for k in range(workers):
        p = os.path.join(seg_dir, f"seg{k:02d}.mp4")
        paths.append(p)
        pr = Process(target=render_range, args=(bounds[k], bounds[k + 1], p, k))
        pr.start()
        procs.append(pr)
    for pr in procs:
        pr.join()
        if pr.exitcode != 0:
            raise SystemExit("a render worker failed")
    lst = os.path.join(seg_dir, "list.txt")
    with open(lst, "w") as f:
        for p in paths:
            f.write(f"file '{os.path.basename(p)}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(B, "picture.mp4")], check=True)
    print(f"picture: {n} frames")


def still(times):
    X = Ctx()
    os.makedirs(CHECK, exist_ok=True)
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    for t in times:
        c.clear(skia.ColorBLACK)
        frame(c, t, X)
        surf.makeImageSnapshot().save(os.path.join(CHECK, f"still_{t:08.2f}.png"), skia.kPNG)


def sheet(only=None):
    """For each scene, a contact sheet of frames taken in the middle of every step."""
    X = Ctx()
    os.makedirs(CHECK, exist_ok=True)
    surf = skia.Surface(W, H)
    c = surf.getCanvas()
    for sc in X.scenes:
        if only and sc["id"] not in only:
            continue
        times = []
        for st in sc["steps"]:
            for u in (0.15, 0.6, 0.95):
                times.append(st["t0"] + u * (st["t1"] - st["t0"]))
        cols = 4
        rows = math.ceil(len(times) / cols)
        tw, th = W // 4, H // 4
        big = skia.Surface(tw * cols, th * rows)
        bc = big.getCanvas()
        bc.clear(skia.ColorBLACK)
        for i, t in enumerate(times):
            c.clear(skia.ColorBLACK)
            frame(c, t, X)
            img = surf.makeImageSnapshot()
            bc.drawImageRect(img, skia.Rect.MakeXYWH((i % cols) * tw, (i // cols) * th, tw, th),
                             skia.SamplingOptions(skia.FilterMode.kLinear))
            text(bc, f"{t:.1f}", (i % cols) * tw + 8, (i // cols) * th + 22, font("sans", 18, 600), (255, 255, 0))
        big.makeImageSnapshot().save(os.path.join(CHECK, f"sheet_{sc['id']}.png"), skia.kPNG)
        print("  sheet", sc["id"], len(times))


# ------------------------------------------------------------------ covers
def wheel(c, cx, cy, R, lit=(), a=1.0, names=True, size=44):
    """The circle of fifths as a wheel of the twelve colours; pitch classes in lit glow."""
    RI, RO = R - 52 * R / 272, R + 50 * R / 272
    box_o = skia.Rect.MakeLTRB(cx - RO, cy - RO, cx + RO, cy + RO)
    box_i = skia.Rect.MakeLTRB(cx - RI, cy - RI, cx + RI, cy + RI)
    c.drawCircle(cx, cy + 14, RO + 6, paint((0, 0, 0), a * 0.5, blur=26))
    c.drawCircle(cx, cy, (RO + RI) / 2, paint((40, 22, 14), a, stroke=RO - RI + 8))
    for i in range(12):
        pc = COF[i]
        rgb = PC_RGB[pc]
        on = pc in lit
        seg = skia.Path()
        a0 = -90 + i * 30 - 14.2
        seg.arcTo(box_o, a0, 28.4, True)
        seg.arcTo(box_i, a0 + 28.4, -28.4, False)
        seg.close()
        fill = mix(mix((70, 44, 30), rgb, 0.8), (255, 248, 232), 0.3 if on else 0.0)
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeRadial((cx, cy), RO, [skia.Color(*mix(fill, (0, 0, 0), 0.25)),
                                                                   skia.Color(*fill)], [RI / RO, 1.0]))
        g.setAlphaf(a)
        c.drawPath(seg, g)
        if on:
            c.drawPath(seg, paint(rgb, a * 0.8, blur=30))
        if names:
            ang = math.radians(-90 + i * 30)
            x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
            text(c, S2.CIRC[i], x, y + size * 0.34, font("serif", size, 640, soft=100), (34, 18, 12), a, "center")
    c.drawCircle(cx, cy, RI - 2, paint((255, 236, 200), a * 0.3, stroke=1.4))


def covers():
    from PIL import Image
    chord = {48: 0.9, 60: 1.0, 64: 1.0, 67: 1.0}
    for name, (w, h) in (("out/cover.jpg", (1920, 1080)), ("out/cover-vertical.jpg", (1080, 1920))):
        surf = skia.Surface(w, h)
        c = surf.getCanvas()
        vertical = h > w
        stage._BG.pop((w, h), None)
        c.drawImage(stage._as_image(stage.wood_ground(w, h, lamp=(0.5, 0.3) if vertical else (0.62, 0.4))), 0, 0)
        # the chord's colours on the wood
        p = skia.Paint()
        p.setBlendMode(skia.BlendMode.kPlus)
        for m, (x, y) in zip((60, 64, 67), ([(w * 0.3, h * 0.25), (w * 0.7, h * 0.3), (w * 0.5, h * 0.55)] if vertical
                                            else [(w * 0.55, h * 0.3), (w * 0.85, h * 0.25), (w * 0.72, h * 0.62)])):
            rgb = pc_rgb(m)
            p.setShader(skia.GradientShader.MakeRadial((x, y), 620, [skia.Color(*rgb, 90), skia.Color(*rgb, 0)], [0, 1]))
            c.drawRect(skia.Rect(0, 0, w, h), p)
        if vertical:
            wheel(c, w * 0.5, 520, 300, lit=(0, 4, 7), size=46)
            # a vibrating string across the middle
            pts = [(80 + 920 * u / 300, 980 - 22 * math.sin(math.pi * u / 300) * math.cos(0.4)) for u in range(301)]
            S1.string_line(c, pts, GOLD, 1.0, 5)
            S1.bridge(c, 80, 980, 1.0, 4)
            S1.bridge(c, 1000, 980, 1.0, 4)
            text(c, "Music Theory,", w / 2, 1160, font("serif", 124, 420, soft=100, wonk=1), INK, 1, "center",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "Heard", w / 2, 1290, font("serif", 124, 420, soft=100, wonk=1), INK, 1, "center",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "听见乐理", w / 2, 1400, font("zh-serif", 78, 600), GOLD, 1, "center")
            kb = Keyboard(110, 1560, 860, 48, 72, h=250)
        else:
            wheel(c, 1440, 430, 280, lit=(0, 4, 7), size=42)
            pts = [(110 + 780 * u / 300, 700 - 20 * math.sin(math.pi * u / 300)) for u in range(301)]
            S1.string_line(c, pts, GOLD, 1.0, 5)
            S1.bridge(c, 110, 700, 1.0, 4)
            S1.bridge(c, 890, 700, 1.0, 4)
            text(c, "Music Theory,", 110, 300, font("serif", 132, 420, soft=100, wonk=1), INK, 1, "left",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "Heard", 110, 445, font("serif", 132, 420, soft=100, wonk=1), INK, 1, "left",
                 glow=((255, 225, 180), 0.25, 24))
            text(c, "听见乐理", 116, 575, font("zh-serif", 76, 600), GOLD, 1, "left")
            kb = Keyboard(110, 840, 1700, 36, 84, h=200)
        kb.draw(c, {m: (pc_rgb(m), k) for m, k in chord.items()}, 1.0)
        arr = surf.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
        Image.fromarray(arr).save(os.path.join(HERE, name), quality=93, subsampling=0)
        print("  wrote", name)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        render_all()
    elif args[0] == "still":
        still([float(x) for x in args[1:]])
    elif args[0] == "sheet":
        sheet(args[1:] or None)
    elif args[0] == "covers":
        covers()
    elif args[0] == "framing":
        framing()
