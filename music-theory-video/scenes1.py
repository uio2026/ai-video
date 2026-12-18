"""Scenes: opening, sound, the harmonic series, the keyboard, notation, intervals, scales."""
import glob
import math
import os

import numpy as np
import skia
from scipy.io import wavfile

from music import EX, INTERVALS, hz
from stage import *  # noqa

KB = Keyboard(160, 722, 1600, 36, 84, h=168)
QUARTER_UP, HALF_UP, EIGHTH_UP, WHOLE = "", "", "", ""


# ------------------------------------------------------------------ shared pieces
def header(c, t, sc, card):
    if card is None:
        return
    a = ramp(t, card["t1"] - 0.2, card["t1"] + 0.5) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))
    if a <= 0:
        return
    w = text(c, f"{card['num']:02d}", 80, 82, font("serif-i", 34, 400, soft=100), GOLD, a * 0.95)
    w2 = text(c, card["en"], 80 + w + 18, 82, font("serif", 34, 460, soft=100), INK, a * 0.95)
    text(c, card["zh"], 80 + w + 18 + w2 + 16, 81, font("zh-serif", 27, 600), GOLD, a * 0.9)


def draw_card(c, t, st):
    a = ramp(t, st["t0"], st["t0"] + 0.55) * (1 - ramp(t, st["t1"] - 0.75, st["t1"] - 0.15))
    if a <= 0:
        return
    rise = (1 - ease_out((t - st["t0"]) / 0.9)) * 18
    text(c, f"{st['num']:02d}", W / 2, 400 + rise, font("serif-i", 64, 300, soft=100), GOLD, a * 0.85, "center")
    text(c, st["en"], W / 2, 520 + rise, font("serif", 92, 400, soft=100, wonk=0), INK, a, "center",
         glow=((255, 230, 190), 0.12, 18))
    text(c, st["zh"], W / 2, 600 + rise, font("zh-serif", 48, 500), GOLD, a * 0.95, "center")
    # the chapter chimes climb the circle of fifths: show where this one stands
    from music import CIRCLE
    n = st["num"] % 12
    cx, cy, r = W / 2, 738, 38
    t_on = st["t0"] + 0.15
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
        pc = COF[i]
        on = i == n
        k = ramp(t, t_on, t_on + 0.3) if on else 0
        c.drawCircle(x, y, 3.2 + 2.5 * k, paint(PC_RGB[pc] if on else FAINT, a * (0.55 + 0.45 * k)))
        if on:
            c.drawCircle(x, y, 13, paint(PC_RGB[pc], a * 0.35 * k, blur=8))
    name = CIRCLE[n].replace("#", "♯").replace("b", "♭")
    text(c, name, cx, cy + 8, font("sans", 20, 600), PC_RGB[COF[n]], a * 0.9, "center")


def roll(c, notes, t, box, ta, tb, mlo, mhi, a=1.0, roles=None, playhead=True, mark=None, past_a=0.72,
         future_a=0.5, radius=5.0, glow=True, rgb_fn=None, role_k=None):
    """Static piano roll: time ta..tb across box (x0, y0, x1, y1), pitch mlo..mhi upward."""
    x0, y0, x1, y1 = box
    rh = (y1 - y0) / (mhi - mlo + 1)
    bh = max(7.0, rh * 0.9)
    for e in notes:
        if e.get("m") is None or (roles and e.get("role") not in roles):
            continue
        if e["t"] > tb or e["t"] + e["d"] < ta:
            continue
        xa = x0 + (e["t"] - ta) / (tb - ta) * (x1 - x0)
        xb = x0 + (e["t"] + e["d"] - ta) / (tb - ta) * (x1 - x0)
        xa, xb = max(x0, xa), min(x1, xb)
        y = y1 - (e["m"] - mlo + 0.5) * rh
        rgb = (rgb_fn or pc_rgb)(e["m"])
        on = e["t"] <= t < e["t"] + e["d"]
        k = 1.0 if on else past_a if t >= e["t"] + e["d"] else future_a
        bh = max(7.0, rh * 0.9)
        if role_k:
            ka, kh = role_k.get(e.get("role"), (1.0, 1.0))
            k *= ka
            bh *= kh
        if mark and mark(e):
            c.drawRoundRect(skia.Rect.MakeLTRB(xa - 3, y - bh / 2 - 3, xb + 3, y + bh / 2 + 3), radius + 2, radius + 2,
                            paint((255, 255, 255), a * 0.85, stroke=2))
        if on and glow:
            c.drawRoundRect(skia.Rect.MakeLTRB(xa, y - bh / 2, xb, y + bh / 2), radius, radius,
                            paint(rgb, a * 0.8, blur=14))
        c.drawRoundRect(skia.Rect.MakeLTRB(xa, y - bh / 2, xb, y + bh / 2), radius, radius, paint(rgb, a * k))
    if playhead and ta <= t <= tb:
        x = x0 + (t - ta) / (tb - ta) * (x1 - x0)
        c.drawLine(x, y0 - 8, x, y1 + 8, paint(INK, a * 0.55, stroke=1.6))


def flow_roll(c, notes, t, now_x, speed, y0, y1, mlo, mhi, a=1.0, x_min=80, x_max=1840):
    """Notes travel right to left and light up as they cross the now-line."""
    rh = (y1 - y0) / (mhi - mlo + 1)
    bh = max(9.0, rh * 0.94)
    for e in notes:
        if e.get("m") is None:
            continue
        xa = now_x + (e["t"] - t) * speed
        xb = now_x + (e["t"] + e["d"] - t) * speed
        if xb < x_min or xa > x_max:
            continue
        xa2, xb2 = max(x_min, xa), min(x_max, xb)
        y = y1 - (e["m"] - mlo + 0.5) * rh
        rgb = pc_rgb(e["m"])
        on = e["t"] <= t < e["t"] + e["d"]
        edge = min(ramp(xa2, x_min, x_min + 160), 1 - ramp(xb2, x_max - 160, x_max))
        k = (1.0 if on else 0.6 if xa > now_x else 0.45) * (0.25 + 0.75 * edge)
        if on:
            c.drawRoundRect(skia.Rect.MakeLTRB(xa2, y - bh / 2, xb2, y + bh / 2), 5, 5, paint(rgb, a * 0.85, blur=16))
        c.drawRoundRect(skia.Rect.MakeLTRB(xa2, y - bh / 2, xb2, y + bh / 2), 5, 5, paint(rgb, a * k))
    c.drawLine(now_x, y0 - 20, now_x, y1 + 20, paint(INK, a * 0.25, stroke=1.4))


def wave(c, x0, x1, yc, amp, cycles, phase, rgb, a=1.0, width=3.0, glow=0.0, n=600, fn=None, fill=0.32):
    pts = []
    for i in range(n + 1):
        u = i / n
        v = fn(u) if fn else math.sin(2 * math.pi * (cycles * u) + phase)
        pts.append((x0 + (x1 - x0) * u, yc - amp * v))
    if fill:
        # the swing filled as a ribbon of the note's colour
        path = skia.Path()
        path.moveTo(x0, yc)
        for p in pts:
            path.lineTo(*p)
        path.lineTo(x1, yc)
        path.close()
        pf = skia.Paint(AntiAlias=True)
        pf.setShader(skia.GradientShader.MakeLinear([(0, yc - amp), (0, yc + amp)],
                                                    [skia.Color(*rgb, int(255 * a * fill)), skia.Color(*rgb, int(255 * a * fill * 0.25)),
                                                     skia.Color(*rgb, int(255 * a * fill))], [0.0, 0.5, 1.0]))
        c.drawPath(path, pf)
    if glow:
        polyline(c, pts, rgb, a * glow * 0.8, width * 4, blur=10)
    string_line(c, pts, rgb, a, width * 1.25)


_EXWAV = {}


def ex_audio(name):
    if name not in _EXWAV:
        f = sorted(glob.glob(os.path.join(B, "examples", name + ".*.wav")))[-1]
        sr, x = wavfile.read(f)
        _EXWAV[name] = x.astype(np.float64).mean(1)
    return _EXWAV[name]


def env_of(notes, t, attack=0.04, release=0.25):
    """Loudness envelope (0..1, scaled by velocity) of the given notes at time t."""
    best = 0.0
    for e in notes:
        if e["t"] - 0.01 <= t <= e["t"] + e["d"] + release:
            k = ramp(t, e["t"], e["t"] + attack) * (1 - ramp(t, e["t"] + e["d"], e["t"] + e["d"] + release))
            best = max(best, k * e["v"])
    return best


def label2(c, en, zh, x, y, a=1.0, size=30, align="center", rgb=INK, zrgb=GOLD, gap=None, wght=500):
    text(c, en, x, y, font("sans", size, wght), rgb, a, align)
    text(c, zh, x, y + (gap or size * 1.25), font("zh", size * 0.86, wght), zrgb, a * 0.95, align)


def bracket(c, x0, x1, y, rgb, a=1.0, up=True, h=12, width=2.0):
    d = -h if up else h
    path = skia.Path()
    path.moveTo(x0, y)
    path.lineTo(x0, y + d)
    path.lineTo(x1, y + d)
    path.lineTo(x1, y)
    c.drawPath(path, paint(rgb, a, stroke=width))


def card_of(sc):
    for st in sc["steps"]:
        if st["type"] == "card":
            return st
    return None


def after_card(t, sc):
    cd = card_of(sc)
    return 1.0 if cd is None else ramp(t, cd["t1"] - 0.2, cd["t1"] + 0.4)


# ------------------------------------------------------------------ opening
TOPICS = [("Pitch", "音高"), ("Intervals", "音程"), ("Scales and keys", "音阶与调"), ("Chords", "和弦"),
          ("Rhythm", "节奏"), ("Form", "曲式")]


def topic_icon(c, i, cx, cy, rgb, a, t):
    if i == 0:
        wave(c, cx - 46, cx + 46, cy, 16, 2, t * 2, rgb, a, 2.4, n=120)
    elif i == 1:
        c.drawCircle(cx - 22, cy + 14, 8, paint(rgb, a))
        c.drawCircle(cx + 22, cy - 14, 8, paint(rgb, a))
        c.drawLine(cx - 22, cy + 14, cx + 22, cy - 14, paint(rgb, a * 0.5, stroke=2))
    elif i == 2:
        for k in range(5):
            c.drawRect(skia.Rect.MakeXYWH(cx - 45 + k * 18, cy + 18 - k * 9, 14, 6), paint(rgb, a))
    elif i == 3:
        for k in range(3):
            c.drawCircle(cx, cy + 18 - k * 18, 8, paint(rgb, a))
    elif i == 4:
        for k in range(6):
            hgt = 34 if k % 3 == 0 else 18
            c.drawRect(skia.Rect.MakeXYWH(cx - 44 + k * 16, cy + 17 - hgt, 8, hgt), paint(rgb, a))
    else:
        for k, w in enumerate((30, 22, 30)):
            c.drawRoundRect(skia.Rect.MakeXYWH(cx - 48 + k * 33, cy - 14, 29, 28), 4, 4,
                            paint(rgb, a * (1.0 if k != 1 else 0.6)))


def draw_open(c, t, X, sc):
    motif = X.k("motif")
    notes = X.notes("open_motif")
    # the opening phrase flows across, lighting the keyboard
    a_roll = vis(t, motif["t0"] - 0.6, motif["t1"] + 1.4, 0.8, 1.2)
    if a_roll > 0:
        flow_roll(c, notes, t, 1180, 230, 150, 640, 40, 78, a_roll)
        for tt, k, v in X.marks("open_motif", "chord"):
            x = 1180 + (tt - t) * 230
            if 80 < x < 1840:
                on = tt <= t < tt + 2.857
                text(c, v, x + 6, 128, font("sans", 26, 600), INK, a_roll * (0.95 if on else 0.4))
    kb_a = vis(t, motif["t0"] - 0.6, X.t1("title") - 0.2, 0.8, 1.0)
    lit = lit_from(notes + X.notes("title_chord"), t)
    KB.draw(c, lit, kb_a * 0.95)
    # line 1-2: the ideas this film is made of
    l1 = sc["steps"][1]
    l3 = sc["steps"][3]
    a_top = vis(t, l1["t0"], l3["t0"] + 0.3, 0.5, 0.6)
    if a_top > 0:
        for i, (en, zh) in enumerate(TOPICS):
            ai = a_top * ramp(t, l1["t0"] + 0.35 * i, l1["t0"] + 0.35 * i + 0.6)
            cx = 260 + i * 280
            cy = 330
            rgb = PC_RGB[COF[i * 2 % 12]]
            rrect(c, cx - 132, cy - 160, 264, 330, 20, mix(rgb, (40, 22, 14), 0.78), ai * 0.95)
            rrect(c, cx - 132, cy - 160, 264, 330, 20, rgb, ai * 0.9, stroke=3)
            c.save()
            c.translate(cx, cy - 55)
            c.scale(1.6, 1.6)
            topic_icon(c, i, 0, 0, rgb, ai, t)
            c.restore()
            text(c, en, cx, cy + 70, font("sans", 32, 650), INK, ai, "center")
            text(c, zh, cx, cy + 114, font("zh", 30, 600), GOLD, ai, "center")
    # line 3: one note, three ways: as sound, as notation, as a key
    a3 = vis(t, l3["t0"], X.t0("title") + 0.2, 0.5, 0.5)
    if a3 > 0:
        cy = 360
        wave(c, 200, 620, cy, 70, 3, t * 3, PC_RGB[9], a3, 3, glow=0.4)
        label2(c, "sound", "声音", 410, 540, a3, 26)
        st = Staff(780, cy - 66, 360, gap=30)
        st.lines(c, a3)
        st.clef(c, 790, a3)
        st.note(c, 1000, 4 * 7 + 5 + 7, "whole", PC_RGB[9], a3, glow=0.6)
        label2(c, "notation", "记谱", 960, 540, a3, 26)
        kb = Keyboard(1300, cy - 110, 420, 60, 72, h=220)
        kb.draw(c, {69: (PC_RGB[9], 1.0)}, a3)
        label2(c, "keyboard", "键盘", 1510, 540, a3, 26)
    # title
    ti = X.k("title")
    at = vis(t, ti["t0"], ti["t1"], 0.9, 0.8)
    if at > 0:
        for e in X.notes("title_chord"):
            age = t - e["t"]
            if 0 <= age < 4.5:
                r = 60 + age * 210
                c.drawCircle(W / 2, 330, r, paint(pc_rgb(e["m"]), at * 0.5 * (1 - age / 4.5), stroke=2.2))
        text(c, "Music Theory, Heard", W / 2, 360, font("serif", 128, 380, soft=100, wonk=1), INK, at, "center",
             glow=((255, 225, 180), 0.18, 24))
        text(c, "听见乐理", W / 2, 470, font("zh-serif", 66, 600), GOLD, at, "center")
        text(c, "every idea played as it is shown  ·  每个概念，边看边听", W / 2, 560, font("sans", 24, 400),
             (170, 178, 196), at * 0.9, "center")


# ------------------------------------------------------------------ sound and pitch
def ear(c, x, y, s, rgb, a):
    path = skia.Path()
    path.moveTo(x - 0.25 * s, y + 0.55 * s)
    path.cubicTo(x - 0.6 * s, y + 0.2 * s, x - 0.6 * s, y - 0.7 * s, x + 0.05 * s, y - 0.75 * s)
    path.cubicTo(x + 0.6 * s, y - 0.78 * s, x + 0.62 * s, y - 0.05 * s, x + 0.2 * s, y + 0.2 * s)
    path.cubicTo(x, y + 0.35 * s, x + 0.12 * s, y + 0.75 * s, x - 0.25 * s, y + 0.55 * s)
    c.drawPath(path, paint(rgb, a, stroke=5))
    p2 = skia.Path()
    p2.moveTo(x - 0.12 * s, y + 0.05 * s)
    p2.cubicTo(x - 0.25 * s, y - 0.45 * s, x + 0.35 * s, y - 0.5 * s, x + 0.25 * s, y - 0.1 * s)
    c.drawPath(p2, paint(rgb, a * 0.85, stroke=4))


def draw_sound(c, t, X, sc):
    air = X.k("air")
    l_freq = sc["steps"][2]
    f220, f440, loud, timbre, tp, over = (X.k(k) for k in ("f220", "f440", "loud", "timbre", "timbre_play", "overtones"))
    # pressure waves from a string to an ear
    a_air = vis(t, air["t0"] - 0.2, l_freq["t0"] + 0.6, 0.6, 0.6)
    if a_air > 0:
        sx = 220
        bow = 34 * math.sin(2 * math.pi * 2.2 * t)
        pts = [(sx + bow * math.sin(math.pi * u / 60), 170 + 460 * u / 60) for u in range(61)]
        string_line(c, pts, GOLD, a_air, 6)
        bridge(c, sx, 170, a_air, 4)
        bridge(c, sx, 630, a_air, 4)
        rgb = PC_RGB[9]
        for col in range(40):
            x0 = 330 + col * 30
            ph = 2 * math.pi * (x0 / 240.0 - 1.1 * t)
            dens = 0.5 + 0.5 * math.cos(ph)
            fade = ramp(x0, 310, 480)
            # compressions glow: a band of light where the air is squeezed
            c.drawRect(skia.Rect.MakeLTRB(x0 - 15, 180, x0 + 15, 620), paint(rgb, a_air * fade * 0.16 * dens ** 3))
        for row in range(15):
            y = 190 + row * 30
            for col in range(40):
                x0 = 330 + col * 30
                ph = 2 * math.pi * (x0 / 240.0 - 1.1 * t)
                dx = 13 * math.sin(ph)
                dens = 0.5 + 0.5 * math.cos(ph)
                c.drawCircle(x0 + dx, y, 4.5 + 4.0 * dens, paint(mix(rgb, (255, 250, 236), 0.4 * dens),
                                                                a_air * (0.3 + 0.7 * dens) * ramp(x0, 310, 480)))
        ear(c, 1660, 410, 170, INK, a_air)
        label2(c, "vibration", "振动", sx, 690, a_air, 32)
        label2(c, "pressure waves", "压力波", 960, 690, a_air, 32)
        label2(c, "ear", "耳朵", 1660, 690, a_air, 32)
    # the wave itself: frequency, pitch and loudness
    a_w = vis(t, l_freq["t0"] - 0.3, timbre["t0"] + 0.4, 0.6, 0.6)
    if a_w > 0:
        sines = X.notes("sine_220", "sine_440", "sine_loud")
        e_on = env_of(sines, t)
        # frequency shown: 220 until the 440 line begins, then a glide to 440
        fr = 220 + 220 * ramp(t, f440["t0"] + 0.2, f440["t0"] + 1.2)
        cycles = fr * 0.02                     # a 20 ms window
        amp = 175
        if t < f220["t0"]:
            amp_k = 0.6
        else:
            amp_k = 0.35 + 0.9 * e_on
        if t >= loud["t0"]:
            amp_k = 0.35 if t < X.exstart["sine_loud"] else 0.12 + 1.0 * e_on
        x0, x1, yc = 170, 1500, 440
        wave(c, x0, x1, yc, amp * min(amp_k, 1.15), cycles, -t * 1.5, PC_RGB[9], a_w, 4.5, glow=0.25 + 0.6 * e_on,
             fill=0.4 + 0.3 * e_on)
        c.drawLine(x0, yc, x1, yc, paint(FAINT, a_w * 0.6, stroke=1))
        # scale bar
        c.drawLine(x0, 680, x1, 680, paint(DIM, a_w * 0.8, stroke=2))
        for xx in (x0, x1):
            c.drawLine(xx, 670, xx, 690, paint(DIM, a_w * 0.8, stroke=2))
        text(c, "0.02 s", (x0 + x1) / 2, 720, font("sans", 26, 500), DIM, a_w * 0.9, "center")
        a_hz = ramp(t, f220["t0"] - 0.3, f220["t0"] + 0.2)
        text(c, f"{fr:.0f} Hz", 1690, 440, font("serif", 92, 520), PC_RGB[9], a_w * max(a_hz, 0.0), "center")
        text(c, f"{cycles:.1f} cycles in 0.02 s", 1690, 492, font("sans", 24, 500), DIM, a_w * a_hz, "center")
        a_def = vis(t, l_freq["t0"] + 0.2, f220["t0"] + 0.2, 0.5, 0.5)
        label2(c, "frequency = vibrations per second", "频率 = 每秒振动的次数", 900, 190, a_w * a_def, 34)
        label2(c, "hertz (Hz)", "赫兹", 1690, 440, a_w * a_def, 40)
        a_x2 = vis(t, f440["t0"] + 0.4, loud["t0"], 0.5, 0.5)
        label2(c, "twice as fast: higher", "快一倍：更高", 900, 190, a_w * a_x2, 34)
        a_l = vis(t, loud["t0"] + 0.1, timbre["t0"], 0.5, 0.4)
        if a_l > 0:
            label2(c, "bigger swing: louder", "振幅更大：更响", 900, 190, a_w * a_l, 34)
            # amplitude bracket
            hgt = amp * min(amp_k, 1.15)
            c.drawLine(130, yc - hgt, 130, yc + hgt, paint(GOLD, a_w * a_l, stroke=3))
            for yy in (yc - hgt, yc + hgt):
                c.drawLine(118, yy, 142, yy, paint(GOLD, a_w * a_l, stroke=3))
            for e, (en, zh) in zip(X.notes("sine_loud"), (("soft", "弱"), ("loud", "强"))):
                k = vis(t, e["t"], e["t"] + e["d"] + 0.3, 0.1, 0.3)
                label2(c, en, zh, 80, yc + 10, a_w * a_l * k, 26, "center")
    # timbre: the same A on three instruments, drawn from the film's own audio
    a_t = vis(t, timbre["t0"] - 0.1, sc["t1"] - 0.2, 0.6, 0.5)
    if a_t > 0:
        evs = X.notes("timbre_three")
        names = [("pure tone", "纯音"), ("piano", "钢琴"), ("plucked string", "拨弦")]
        audio = ex_audio("timbre_three")
        exe = EX["timbre_three"].events
        a_sp = ramp(t, over["t0"] - 0.2, over["t0"] + 0.6)
        for i, (e, ee, (en, zh)) in enumerate(zip(evs, exe, names)):
            cx = 400 + i * 560
            on = env_of([e], t, 0.02, 0.4)
            rgb = (PC_RGB[9], (236, 170, 120), (150, 200, 240))[i]
            rrect(c, cx - 240, 150, 480, 250, 16, mix(rgb, (40, 22, 14), 0.75), a_t * (0.75 + 0.2 * on))
            rrect(c, cx - 240, 150, 480, 250, 16, rgb, a_t * (0.5 + 0.5 * on), stroke=2.5)
            i0 = int((ee["t"] + 0.35) * 48000)
            per = 48000 / 440.0
            n = int(per * 3)
            seg = audio[i0:i0 + n]
            # start at an upward zero crossing so the three shapes line up
            zc = np.where((seg[:-1] < 0) & (seg[1:] >= 0))[0]
            j = int(zc[0]) if len(zc) else 0
            seg = audio[i0 + j:i0 + j + int(per * 2.5)]
            seg = seg / (np.abs(seg).max() + 1e-9)
            wave(c, cx - 210, cx + 210, 275, 95, 0, 0, rgb, a_t * (0.75 + 0.25 * on), 3.5, glow=0.5 * on,
                 n=len(seg) - 1, fn=lambda u, s=seg: s[min(len(s) - 1, int(u * (len(s) - 1)))])
            label2(c, en, zh, cx, 450, a_t, 26)
            if a_sp > 0:
                # partials 1-10 of this note, measured from the audio
                seg2 = audio[int((ee["t"] + 0.1) * 48000):int((ee["t"] + 0.6) * 48000)]
                spec = np.abs(np.fft.rfft(seg2 * np.hanning(len(seg2)), 1 << 16))
                fr = np.fft.rfftfreq(1 << 16, 1 / 48000)
                amps = []
                for k in range(1, 11):
                    lo, hi = np.searchsorted(fr, [440 * k * 0.97, 440 * k * 1.03])
                    amps.append(spec[lo:hi].max())
                amps = np.array(amps) / max(amps)
                db = np.clip(1 + 20 * np.log10(amps + 1e-9) / 60, 0, 1)
                for k in range(10):
                    bx = cx - 200 + k * 41
                    hgt = 150 * db[k]
                    c.drawRoundRect(skia.Rect.MakeLTRB(bx, 680 - hgt, bx + 26, 680), 3, 3,
                                    paint(rgb, a_t * a_sp * (0.85 if k == 0 else 0.6)))
                    text(c, f"{k + 1}", bx + 13, 712, font("sans", 20, 500), DIM, a_t * a_sp, "center")
                text(c, "overtones · 泛音", cx, 518, font("sans", 24, 500), DIM, a_t * a_sp, "center")


# ------------------------------------------------------------------ octave and harmonic series
HS_NAMES = ["C2", "C3", "G3", "C4", "E4", "G4", "B♭4", "C5"]
HS_CENTS = {5: "−14¢", 7: "−31¢"}


def standing(c, x0, x1, y, n, amp, t, rgb, a, width=2.6, speed=0.9, nodes=True):
    """A real string vibrating in its n-th mode: the blur of its swing, the string itself, and still nodes."""
    k = math.cos(2 * math.pi * speed * t + n * 0.7)
    up = [(x0 + (x1 - x0) * i / 200, y - amp * math.sin(n * math.pi * i / 200)) for i in range(201)]
    # the blurred envelope a fast string leaves in the eye
    env = skia.Path()
    env.moveTo(*up[0])
    for p in up[1:]:
        env.lineTo(*p)
    for xx, yy in reversed(up):
        env.lineTo(xx, 2 * y - yy)
    env.close()
    c.drawPath(env, paint(rgb, a * 0.16))
    c.drawPath(env, paint(rgb, a * 0.22, blur=10))
    pts = [(xx, y - (y - yy) * k) for xx, yy in up]
    string_line(c, pts, rgb, a, width * 1.5)
    bridge(c, x0, y, a, width)
    bridge(c, x1, y, a, width)
    if nodes:
        for j in range(1, n):
            c.drawCircle(x0 + (x1 - x0) * j / n, y, width * 1.9, paint((255, 248, 232), a * 0.9))


def string_line(c, pts, rgb, a, width=4.0):
    """A wound metal string: shadow on the wood, dark core, coloured body, and a highlight from the lamp."""
    sh = [(x + width * 0.8, y + width * 2.2) for x, y in pts]
    polyline(c, sh, (0, 0, 0), a * 0.45, width * 1.4, blur=width * 0.9)
    polyline(c, pts, mix(rgb, (40, 24, 14), 0.55), a, width * 1.35)
    polyline(c, pts, rgb, a, width)
    hl = [(x, y - width * 0.28) for x, y in pts]
    polyline(c, hl, mix(rgb, (255, 255, 255), 0.65), a * 0.85, max(1.0, width * 0.3))


def bridge(c, x, y, a, width=3.0):
    """A brass bridge pin where the string is held."""
    r = max(5.0, width * 2.6)
    c.drawCircle(x + 2, y + 3, r, paint((0, 0, 0), a * 0.5, blur=3))
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x - r * 0.35, y - r * 0.35), r * 1.4,
                                               [skia.Color(255, 236, 186), skia.Color(176, 128, 60), skia.Color(90, 60, 30)],
                                               [0.0, 0.55, 1.0]))
    p.setAlphaf(a)
    c.drawCircle(x, y, r, p)


def lissajous(c, cx, cy, size, p, q, t, rgb, a, width=2.6):
    pts = []
    ph = 0.6 * t
    for i in range(1201):
        th = 2 * math.pi * i / 1200
        pts.append((cx + size * math.sin(p * th + ph), cy - size * math.sin(q * th)))
    polyline(c, pts, rgb, a * 0.35, width * 3, blur=7)
    polyline(c, pts, rgb, a, width)


def draw_harmonic(c, t, X, sc):
    oi, op = X.k("oct_intro"), X.k("oct_play")
    same = sc["steps"][3]
    string, ladder, lp = X.k("string"), X.k("ladder"), X.k("ladder_play")
    r32, r43, r54 = X.k("r32"), X.k("r43"), X.k("r54")
    cons = sc["steps"][-1]
    allnotes = X.notes("octave_pair", "harmonic_series", "ratio_fifth", "ratio_fourth", "ratio_third")
    kb_a = after_card(t, sc) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))
    KB.draw(c, lit_from(allnotes, t), kb_a)
    # octave: two waves, one twice as fast
    a_o = vis(t, oi["t0"] - 0.2, string["t0"] + 0.3, 0.5, 0.5)
    if a_o > 0:
        evs = X.notes("octave_pair")
        lo_on = env_of([e for e in evs if e["m"] == 57], t)
        hi_on = env_of([e for e in evs if e["m"] == 69], t)
        for yc, cyc, on, nm, hzs, mul in ((260, 2, lo_on, "A3", "220 Hz", "×1"), (470, 4, hi_on, "A4", "440 Hz", "×2")):
            wave(c, 420, 1500, yc, 80, cyc, -t * 1.2 * cyc / 2, PC_RGB[9], a_o * (0.45 + 0.55 * min(1, on * 1.6)), 3,
                 glow=on)
            text(c, nm, 300, yc - 4, font("sans", 40, 600), PC_RGB[9], a_o, "center")
            text(c, hzs, 300, yc + 32, font("sans", 22, 500), DIM, a_o, "center")
            text(c, mul, 1600, yc + 12, font("sans", 36, 600), INK, a_o * 0.9, "center")
        for k in range(3):
            x = 420 + k * 540
            c.drawLine(x, 160, x, 570, paint(DIM, a_o * 0.35, stroke=1.2))
        a_s = vis(t, same["t0"], string["t0"] + 0.3, 0.5, 0.5)
        if a_s > 0:
            text(c, "2 : 1", 960, 640, font("serif", 56, 450, soft=100), GOLD, a_o * a_s, "center")
            text(c, "octave · 八度", 960, 690, font("zh", 26, 500), INK, a_o * a_s * 0.9, "center")
    # one string, many vibrations
    a_str = vis(t, string["t0"] - 0.1, ladder["t0"] + 0.5, 0.5, 0.6)
    if a_str > 0:
        pts = []
        x0, x1, y = 320, 1600, 390
        for i in range(301):
            u = i / 300
            v = sum((70 / n) * math.cos(2 * math.pi * 0.8 * n * t + n) * math.sin(n * math.pi * u) for n in range(1, 7))
            pts.append((x0 + (x1 - x0) * u, y - v))
        polyline(c, pts, GOLD, a_str * 0.35, 16, blur=12)
        string_line(c, pts, GOLD, a_str, 6)
        for xx in (x0, x1):
            bridge(c, xx, y, a_str, 5)
        frac = ["whole", "halves", "thirds", "quarters"]
        ks = ramp(t, string["t0"] + 2.5, string["t0"] + 3.2)
        for n in range(1, 5):
            standing(c, 620, 1300, 520 + (n - 1) * 44, n, 14, t, PC_RGB[COF[n]], a_str * ks * 0.8, 2, nodes=False)
            text(c, ["1", "1/2", "1/3", "1/4"][n - 1], 590, 527 + (n - 1) * 44, font("sans", 18, 500), DIM,
                 a_str * ks, "right")
    # the ladder
    a_l = vis(t, ladder["t0"] - 0.1, sc["t1"] - 0.3, 0.5, 0.4)
    if a_l > 0:
        f1 = hz(36)
        hs = X.notes("harmonic_series")
        ratio_rows = None
        for st_, rows in ((r32, (2, 3)), (r43, (3, 4)), (r54, (4, 5))):
            if st_["t0"] - 0.2 <= t < st_["t0"] + 999:
                ratio_rows = rows
        if t >= cons["t0"] - 0.2:
            ratio_rows = None
        for n in range(1, 9):
            y = 650 - (n - 1) * 68
            enter = ladder["t0"] + 0.4 + (n - 1) * 0.45
            k_in = ramp(t, enter, enter + 0.5)
            e = hs[n - 1]
            on = env_of([e], t, 0.06, 0.4)
            rgb = pc_rgb(e["m"])
            hi = 1.0
            if ratio_rows is not None:
                hi = 1.0 if n in ratio_rows else 0.25
            aa = a_l * k_in * hi
            standing(c, 330, 1080, y, n, 20, t, rgb, aa * (0.55 + 0.45 * min(1, on * 1.6)), 2.4)
            text(c, f"×{n}", 270, y + 9, font("sans", 26, 600), INK, aa, "right")
            text(c, HS_NAMES[n - 1], 1120, y + 9, font("sans", 26, 600), rgb, aa)
            text(c, f"{f1 * n:.0f} Hz", 1220, y + 9, font("sans", 20, 500), DIM, aa)
            if n in HS_CENTS:
                text(c, HS_CENTS[n], 1325, y + 9, font("sans", 20, 600), RED, aa * 0.9)
        if ratio_rows is not None or t >= r32["t0"] - 0.2:
            pass
        # ratio pictures
        for st_, p, q, lab, en, zh in ((r32, 3, 2, "3 : 2", "perfect fifth", "纯五度"),
                                       (r43, 4, 3, "4 : 3", "perfect fourth", "纯四度"),
                                       (r54, 5, 4, "5 : 4", "major third", "大三度")):
            nxt = {"r32": r43, "r43": r54, "r54": cons}[st_["k"]]
            ar = vis(t, st_["t0"] - 0.1, nxt["t0"] + 0.1, 0.4, 0.4)
            if ar > 0:
                exn = {"r32": "ratio_fifth", "r43": "ratio_fourth", "r54": "ratio_third"}[st_["k"]]
                on = env_of(X.notes(exn), t)
                lissajous(c, 1630, 330, 150, p, q, t, GOLD, a_l * ar * (0.6 + 0.4 * min(1, on * 2)))
                text(c, lab, 1630, 560, font("serif", 54, 450, soft=100), INK, a_l * ar, "center")
                label2(c, en, zh, 1630, 604, a_l * ar, 24)
        ac = vis(t, cons["t0"] - 0.1, sc["t1"], 0.5, 0.4)
        if ac > 0:
            for i, (p, q, lab) in enumerate(((3, 2, "3:2"), (4, 3, "4:3"), (5, 4, "5:4"))):
                cy = 190 + i * 175
                lissajous(c, 1630, cy, 62, p, q, t, GOLD, a_l * ac, 2)
                text(c, lab, 1740, cy + 8, font("sans", 22, 600), INK, a_l * ac)
            label2(c, "consonant", "协和", 1630, 690, a_l * ac, 28)


# ------------------------------------------------------------------ notes and the keyboard
BIG = Keyboard(210, 330, 1500, 60, 84, h=300)


def draw_keys(c, t, X, sc):
    tw, ch, semi, lett, sharp, enh = (X.k(k) for k in ("twelve", "chromatic", "semitone", "letters", "sharps", "enh"))
    a = after_card(t, sc) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))
    if a <= 0:
        return
    notes = X.notes("chromatic")
    lit = lit_from(notes, t)
    # highlight the repeating pattern of black keys during the first line
    k_pat = vis(t, tw["t0"] + 2.0, ch["t0"] + 0.2, 0.5, 0.5)
    dim = None
    BIG.draw(c, lit, a, names=t >= lett["t0"] + 0.3, glow=True)
    if k_pat > 0:
        for lo, hi in ((61, 63), (66, 70), (73, 75), (78, 82)):
            r0, r1 = BIG.rect(lo), BIG.rect(hi)
            rrect(c, r0.left() - 6, r0.top() - 6, r1.right() - r0.left() + 12, r0.height() + 12, 10, GOLD,
                  a * k_pat * 0.9, stroke=2.5)
    # one octave = twelve steps
    k_oct = vis(t, tw["t0"] + 0.5, semi["t0"], 0.5, 0.5)
    if k_oct > 0:
        r0, r1 = BIG.rect(60), BIG.rect(71)
        bracket(c, r0.left() + 4, r1.right() - 4, 222, INK, a * k_oct)
        label2(c, "12 steps = 1 octave", "十二步 = 一个八度", (r0.left() + r1.right()) / 2, 150, a * k_oct, 30)
    # step numbers during the chromatic run
    for i, e in enumerate(notes[:12]):
        k = vis(t, e["t"], ch["t1"] + 1.0, 0.1, 0.5)
        if k > 0:
            x, _ = BIG.center(e["m"])
            r = BIG.rect(e["m"])
            yy = r.top() - 22 if not is_black(e["m"]) else r.top() - 52
            text(c, str(i + 1), x, yy, font("sans", 26, 600), pc_rgb(e["m"]), a * k, "center")
    # semitone and whole tone
    k_s = vis(t, semi["t0"], lett["t0"] + 0.2, 0.4, 0.5)
    if k_s > 0:
        for (m0, m1, en, zh, yy) in ((64, 65, "semitone", "半音", 250), (60, 62, "whole tone", "全音", 250)):
            x0, _ = BIG.center(m0)
            x1, _ = BIG.center(m1)
            kk = k_s * (1.0 if en == "semitone" else ramp(t, semi["t0"] + 1.5, semi["t0"] + 2.0))
            arrow(c, x0, 300, x1, 300, GOLD, a * kk, 3, 12, curve=-0.35)
            label2(c, en, zh, (x0 + x1) / 2, yy - 60, a * kk, 26)
            for m in (m0, m1):
                r = BIG.rect(m)
                c.drawRect(skia.Rect.MakeLTRB(r.left() + 4, r.bottom() - 10, r.right() - 4, r.bottom() - 4),
                           paint(GOLD, a * kk))
    # letters
    k_l = vis(t, lett["t0"], sharp["t0"] + 0.2, 0.4, 0.5)
    if k_l > 0:
        label2(c, "seven letters: A B C D E F G", "七个字母：A B C D E F G", 960, 200, a * k_l, 32)
    # sharps and flats
    k_sh = vis(t, sharp["t0"] + 0.3, sc["t1"], 0.4, 0.5)
    if k_sh > 0:
        r = BIG.rect(61)
        x, _ = BIG.center(61)
        c.drawRoundRect(skia.Rect.MakeLTRB(r.left() - 3, r.top(), r.right() + 3, r.bottom() + 3), 6, 6,
                        paint(PC_RGB[1], a * k_sh * 0.9))
        xc, _ = BIG.center(60)
        xd, _ = BIG.center(62)
        k1 = ramp(t, sharp["t0"] + 1.4, sharp["t0"] + 1.9)
        k2 = ramp(t, sharp["t0"] + 2.6, sharp["t0"] + 3.1)
        arrow(c, xc - 10, 300, x - 6, 288, PC_RGB[1], a * k_sh * k1, 3, 12, curve=-0.4)
        arrow(c, xd + 10, 300, x + 6, 288, PC_RGB[1], a * k_sh * k2, 3, 12, curve=0.4)
        label2(c, "♯ sharp: raise", "升号：升高", xc - 120, 190, a * k_sh * k1, 26, "center")
        label2(c, "♭ flat: lower", "降号：降低", xd + 140, 190, a * k_sh * k2, 26, "center")
        k3 = ramp(t, enh["t0"], enh["t0"] + 0.5)
        text(c, "C♯ = D♭", x, 140, font("serif", 60, 450, soft=100), INK, a * k_sh * k3, "center")
        text(c, "升 C = 降 D", x, 184, font("zh", 26, 500), GOLD, a * k_sh * k3, "center")


# ------------------------------------------------------------------ notation
ODE_BAR = 4


def draw_staff(c, t, X, sc):
    stf, clef, oi, ode, rd = (X.k(k) for k in ("staff", "clef", "ode_intro", "ode", "ode_read"))
    a = after_card(t, sc) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))
    if a <= 0:
        return
    notes = X.notes("ode_to_joy")
    lit = lit_from(notes, t)
    from music import midi
    for i, nm in enumerate(["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]):
        ti = stf["t0"] + 3.2 + i * 0.35
        if ti <= t < clef["t0"]:
            lit[midi(nm)] = (pc_rgb(midi(nm)), 0.55 * ramp(t, ti, ti + 0.3))
    KB.draw(c, lit, a * 0.95)
    # part 1: a single big staff
    a1 = vis(t, stf["t0"], oi["t0"] + 0.8, 0.4, 0.6)
    if a1 > 0:
        st = Staff(330, 250, 1260, gap=30)
        grow = ramp(t, stf["t0"] + 0.2, stf["t0"] + 1.6)
        st.lines(c, a * a1, 330, 330 + 1260 * grow)
        k_cl = ramp(t, clef["t0"], clef["t0"] + 0.6)
        st.clef(c, 350, a * a1 * k_cl)
        names = ["C4", "D4", "E4", "F4", "G4", "A4", "B4", "C5"]
        for i, nm in enumerate(names):
            ti = stf["t0"] + 3.2 + i * 0.35
            k = ramp(t, ti, ti + 0.3)
            from music import midi
            m = midi(nm)
            hl = i == 0 and t >= clef["t0"] + 3.0
            rgb = pc_rgb(m) if (hl or t < clef["t0"]) else INK
            st.note(c, 560 + i * 120, dnum(nm), "whole", rgb, a * a1 * k, glow=0.6 if hl else 0)
        # G line and middle C
        k_g = vis(t, clef["t0"] + 1.0, oi["t0"], 0.4, 0.4)
        if k_g > 0:
            yg = st.y(32)
            c.drawLine(330, yg, 1590, yg, paint(GOLD, a * a1 * k_g, stroke=3))
            text(c, "G", 1610, yg + 10, font("sans", 30, 700), GOLD, a * a1 * k_g)
        k_c = vis(t, clef["t0"] + 3.0, oi["t0"], 0.4, 0.4)
        if k_c > 0:
            label2(c, "middle C", "中央 C", 600, st.y(28) + 90, a * a1 * k_c, 26)
            r = KB.rect(60)
            c.drawRoundRect(skia.Rect.MakeLTRB(r.left() - 3, r.top() - 3, r.right() + 3, r.bottom() + 3), 6, 6,
                            paint(GOLD, a * a1 * k_c, stroke=3))
        k_hi = vis(t, stf["t0"] + 3.4, clef["t0"], 0.4, 0.4)
        if k_hi > 0:
            arrow(c, 1560, st.y(28) + 10, 1560, st.y(35) - 10, DIM, a * a1 * k_hi, 2.5, 12)
            label2(c, "higher", "更高", 1640, st.y(33), a * a1 * k_hi, 24)
    # part 2: the Ode to Joy, two lines of four bars
    a2 = vis(t, oi["t0"] + 0.6, sc["t1"], 0.6, 0.4)
    if a2 > 0:
        systems = [Staff(230, 170, 1460, gap=22), Staff(230, 420, 1460, gap=22)]
        for si, st in enumerate(systems):
            st.lines(c, a * a2)
            st.clef(c, 240, a * a2)
            if si == 0:
                st.timesig(c, 330, "4", "4", a * a2)
            bx0 = 400
            bw = (1690 - bx0) / 4
            for b in range(1, 5):
                st.barline(c, bx0 + b * bw, a * a2, final=(si == 1 and b == 4))
        cur = None
        for e in notes:
            if e["t"] <= t < e["t"] + EX["ode_to_joy"].beat * e["beats"]:
                cur = e["idx"]
        for e in notes:
            beat = e["at"]
            si = int(beat // 16)
            st = systems[si]
            bar = int((beat % 16) // 4)
            bx = 400 + bar * ((1690 - 400) / 4) + 26 + (beat % 4) * 72
            n = e["beats"]
            kind = {0.5: "eighth", 1: "quarter", 1.5: "quarter", 2: "half"}[n]
            dn = dnum(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"][int(e["m"]) % 12][0] + str(int(e["m"]) // 12 - 1))
            on = e["idx"] == cur
            played = t >= e["t"]
            rgb = pc_rgb(e["m"]) if on else INK
            st.note(c, bx, dn, kind, rgb, a * a2 * (1.0 if on else 0.85 if played else 0.55), dot=(n == 1.5),
                    glow=0.9 if on else 0)
        k_r = vis(t, rd["t0"], sc["t1"], 0.5, 0.4)
        if k_r > 0:
            arrow(c, 150, 480, 150, 190, GOLD, a * k_r, 3, 14)
            label2(c, "pitch", "音高", 150, 540, a * k_r, 24)
            arrow(c, 420, 590, 1650, 590, GOLD, a * k_r, 3, 14)  # time runs left to right
            text(c, "time · 时间", 1668, 598, font("zh", 22, 500), GOLD, a * k_r)
            items = [(QUARTER_UP, "1 beat", "一拍"), (QUARTER_UP + " ", "1½ beats", "一拍半"),
                     (EIGHTH_UP, "½ beat", "半拍"), (HALF_UP, "2 beats", "两拍")]
            for i, (g, en, zh) in enumerate(items):
                x = 520 + i * 300
                text(c, g, x, 668, font("music", 64), INK, a * k_r, "center")
                text(c, en, x + 40, 650, font("sans", 22, 500), INK, a * k_r)
                text(c, zh, x + 40, 680, font("zh", 20, 500), GOLD, a * k_r)


# ------------------------------------------------------------------ intervals
IKB = Keyboard(170, 500, 1580, 60, 72, h=390)        # one octave, keys the size of a hand
CALM = {7, 12, 5}
TENSE = {1, 6, 10}


def draw_intervals(c, t, X, sc):
    intro, ip, feel = X.k("iv_intro"), X.k("iv_play"), X.k("iv_feel")
    a = after_card(t, sc) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))
    if a <= 0:
        return
    notes = X.notes("intervals")
    IKB.draw(c, lit_from(notes, t), a, names=True)
    marks = X.marks("intervals", "interval")
    cur = None
    for tt, _, v in marks:
        if tt <= t < tt + 1.95:
            cur = v
    k_feel = ramp(t, feel["t0"] + 0.2, feel["t0"] + 0.8)
    # chips
    for i, (s, en, zh) in enumerate(INTERVALS):
        x = 168 + i * 176
        on = cur == i
        played = t >= marks[i][0]
        base = INK
        if k_feel > 0:
            base = mix(INK, BLUE if s in CALM else RED if s in TENSE else INK, k_feel)
        al = a * (1.0 if on else 0.75 if played or k_feel > 0 else 0.4) * ramp(t, intro["t0"], intro["t0"] + 0.8)
        col = pc_rgb(60 + s)
        rrect(c, x - 82, 100, 164, 104, 14, mix(col, (40, 22, 14), 0.1 if on else 0.6), al * 0.95)
        rrect(c, x - 82, 100, 164, 104, 14, base, al * (1.0 if on else 0.5), stroke=2.5)
        text(c, str(s), x, 150, font("sans", 40, 700), (34, 18, 12) if on else base, al, "center")
        text(c, en, x, 186, font("sans", 21, 600), (34, 18, 12) if on else base, al, "center")
    # the current interval in large type, with its span over the keys
    if cur is not None:
        s, en, zh = INTERVALS[cur]
        k = vis(t, marks[cur][0], marks[cur][0] + 1.95, 0.12, 0.25)
        text(c, en, 960, 300, font("serif", 84, 460, soft=100), pc_rgb(60 + s), a * k, "center")
        text(c, f"{zh} · {s} 个半音" if s > 1 else f"{zh} · 1 个半音", 960, 356, font("zh", 34, 500), GOLD, a * k, "center")
        text(c, f"{s} semitone" + ("s" if s > 1 else ""), 960, 400, font("sans", 28, 500), DIM, a * k, "center")
        x0, _ = IKB.center(60)
        x1, _ = IKB.center(60 + s)
        arrow(c, x0, 480, x1, 480, pc_rgb(60 + s), a * k, 6, 18, curve=-0.08 if s > 2 else -0.3)
    elif t < ip["t0"]:
        k = vis(t, intro["t0"] + 0.6, ip["t0"], 0.5, 0.3)
        # an example: C to G is seven semitones
        for i in range(8):
            x, _ = IKB.center(60 + i)
            kk = ramp(t, intro["t0"] + 1.0 + i * 0.18, intro["t0"] + 1.2 + i * 0.18)
            c.drawCircle(x, 484, 9, paint(GOLD, a * k * kk))
            if i:
                text(c, str(i), x, 468, font("sans", 26, 650), GOLD, a * k * kk, "center")
        text(c, "C → G: 7 semitones", 960, 310, font("serif", 60, 500), INK, a * k, "center")
        text(c, "C 到 G：7 个半音", 960, 370, font("zh", 34, 500), GOLD, a * k, "center")
    if k_feel > 0:
        kf = a * k_feel * (1 - ramp(t, sc["t1"] - 0.8, sc["t1"] - 0.3))
        label2(c, "open, calm: 4th, 5th, octave", "开阔平静：四度、五度、八度", 560, 300, kf, 38, rgb=BLUE)
        label2(c, "clash, want to move: m2, tritone, m7", "冲突、想要移动：小二度、三全音、小七度", 1360, 300, kf, 38, rgb=RED)


# ------------------------------------------------------------------ scales and keys
SKB = Keyboard(110, 560, 1700, 48, 77, h=330)
DEG = ["1", "2", "3", "4", "5", "6", "7", "8"]
PENTA = {66: "宫 gong", 68: "商 shang", 70: "角 jue", 73: "徵 zhi", 75: "羽 yu"}


def scale_pattern(c, kb, start, steps, a, y, label=True):
    ms = [start]
    for s in steps:
        ms.append(ms[-1] + s)
    for i in range(len(steps)):
        x0, _ = kb.center(ms[i])
        x1, _ = kb.center(ms[i + 1])
        s = steps[i]
        rgb = GOLD if s == 2 else RED
        arrow(c, x0 + 6, y, x1 - 6, y, rgb, a, 4.5, 14, curve=-0.3)
        if label:
            text(c, "W" if s == 2 else "H", (x0 + x1) / 2, y - 42, font("sans", 30, 750), rgb, a, "center")
            text(c, "全" if s == 2 else "半", (x0 + x1) / 2, y - 76, font("zh", 26, 600), rgb, a, "center")
    return ms


def degree_marks(c, kb, ms, a, t=None, hl=None):
    for i, m in enumerate(ms):
        r = kb.rect(m)
        x = r.centerX()
        y = r.bottom() - 44 if not is_black(m) else r.bottom() - 30
        on = hl is not None and i in hl
        rgb = pc_rgb(m)
        rad = min(26.0, kb.kw * 0.3)
        c.drawCircle(x, y, rad * 1.5, paint(rgb, a * 0.5, blur=10))
        c.drawCircle(x, y, rad, paint(rgb, a))
        text(c, DEG[i], x, y + rad * 0.42, font("sans", rad * 1.2, 750), (34, 18, 12), a, "center")


def draw_scales(c, t, X, sc):
    K = {k: X.k(k) for k in ("major_intro", "c_major", "g_major_intro", "g_major", "tonic", "lead_intro", "lead_play",
                              "lead_wait", "home_play", "minor_intro", "a_minor", "twinkle_intro", "tw_major",
                              "tw_minor_intro", "tw_minor", "tw_diff", "penta", "penta_names", "penta_play")}
    a = after_card(t, sc) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))
    if a <= 0:
        return
    allnotes = X.notes("c_major_scale", "g_major_scale", "scale_to_seven", "scale_home", "a_minor_scale",
                       "twinkle_major", "twinkle_minor", "pentatonic_tune")
    pen_k = vis(t, K["penta"]["t0"] + 1.6, sc["t1"], 0.5, 0.4)
    dim = None
    if pen_k > 0.5:
        dim = {m for m in range(48, 85) if not is_black(m)}
    tw_phase = K["twinkle_intro"]["t0"] - 0.3 <= t < K["penta"]["t0"] + 0.3
    kb_a = a * (1 - 0.0 * tw_phase)
    SKB.draw(c, lit_from(allnotes, t), kb_a, dim=dim)
    # major scale on C
    k1 = vis(t, K["major_intro"]["t0"] + 1.2, K["g_major_intro"]["t0"] + 0.3, 0.6, 0.4)
    if k1 > 0:
        ms = scale_pattern(c, SKB, 60, [2, 2, 1, 2, 2, 2, 1], a * k1, 534)
        degree_marks(c, SKB, ms, a * k1)
        label2(c, "C major", "C 大调音阶", 960, 250, a * k1, 64)
    k2 = vis(t, K["g_major_intro"]["t0"] + 0.2, K["tonic"]["t0"] + 0.3, 0.5, 0.4)
    if k2 > 0:
        ms = scale_pattern(c, SKB, 55, [2, 2, 1, 2, 2, 2, 1], a * k2, 534)
        degree_marks(c, SKB, ms, a * k2)
        label2(c, "G major", "G 大调音阶", 960, 250, a * k2, 64)
        kf = ramp(t, K["g_major_intro"]["t0"] + 2.6, K["g_major_intro"]["t0"] + 3.2)
        r = SKB.rect(66)
        c.drawRoundRect(skia.Rect.MakeLTRB(r.left() - 4, r.top() - 4, r.right() + 4, r.bottom() + 4), 6, 6,
                        paint(GOLD, a * k2 * kf, stroke=3))
        text(c, "F → F♯", r.centerX(), 400, font("sans", 48, 750), GOLD, a * k2 * kf, "center")
        # key signature
        st = Staff(1440, 300, 320, gap=22)
        st.lines(c, a * k2 * kf * 0.9)
        st.clef(c, 1452, a * k2 * kf * 0.9)
        glyph(c, SHARP, 1530, st.y(38), 88, INK, a * k2 * kf)
        text(c, "key signature · 调号", 1600, 452, font("zh", 26, 600), DIM, a * k2 * kf, "center")
    # tonic, leading tone, home
    k3 = vis(t, K["tonic"]["t0"], K["minor_intro"]["t0"] + 0.3, 0.5, 0.4)
    if k3 > 0:
        ms = [60, 62, 64, 65, 67, 69, 71, 72]
        hl = None
        degree_marks(c, SKB, ms, a * k3)
        r = SKB.rect(60)
        pulse = 0.5 + 0.5 * math.sin(t * 3)
        c.drawCircle(r.centerX(), r.bottom() - 34, 24 + 4 * pulse, paint(GOLD, a * k3 * 0.8, stroke=2.5))
        label2(c, "tonic: home", "主音：家", r.centerX(), 360, a * k3 * vis(t, K["tonic"]["t0"], K["lead_intro"]["t0"], 0.4, 0.3), 30)
        kq = vis(t, X.exstart["scale_to_seven"] + 6 * 0.34, K["home_play"]["t0"], 0.2, 0.2)
        if kq > 0:
            rb = SKB.rect(71)
            text(c, "7 ?", rb.centerX(), 400, font("serif", 72, 450, soft=100), PC_RGB[11], a * k3 * kq, "center")
            label2(c, "leading tone", "导音", rb.centerX(), 455, a * k3 * kq, 24)
            x0 = rb.centerX()
            x1 = SKB.rect(72).centerX()
            arrow(c, x0 + 6, 505, x1 - 6, 505, PC_RGB[11], a * k3 * kq, 3, 12, curve=-0.6)
        kh = vis(t, K["home_play"]["t0"], K["minor_intro"]["t0"] + 0.3, 0.2, 0.4)
        if kh > 0:
            rc = SKB.rect(72)
            text(c, "home", rc.centerX(), 400, font("serif", 60, 450, soft=100), GOLD, a * k3 * kh, "center")
            text(c, "回家", rc.centerX(), 448, font("zh", 28, 500), GOLD, a * k3 * kh, "center")
    # natural minor on A
    k4 = vis(t, K["minor_intro"]["t0"] + 1.0, K["twinkle_intro"]["t0"] + 0.2, 0.5, 0.4)
    if k4 > 0:
        ms = scale_pattern(c, SKB, 57, [2, 1, 2, 2, 1, 2, 2], a * k4, 534)
        degree_marks(c, SKB, ms, a * k4)
        label2(c, "A natural minor", "A 自然小调音阶", 960, 250, a * k4, 64)
    # one tune in major and in minor
    k5 = vis(t, K["twinkle_intro"]["t0"], K["penta"]["t0"] + 0.2, 0.5, 0.5)
    if k5 > 0:
        maj, mnr = X.notes("twinkle_major"), X.notes("twinkle_minor")
        L = EX["twinkle_major"].length
        tm0, tn0 = X.exstart["twinkle_major"], X.exstart["twinkle_minor"]
        changed = lambda e: int(e["m"]) % 12 in (3, 8) and e["role"] == "mel"
        roll(c, maj, t, (300, 120, 1650, 290), tm0, tm0 + L - 0.5, 58, 70, a * k5, roles=("mel",))
        km = ramp(t, K["tw_minor_intro"]["t0"], K["tw_minor_intro"]["t0"] + 0.5)
        roll(c, mnr, t, (300, 320, 1650, 490), tn0, tn0 + L - 0.5, 58, 70, a * k5 * km, roles=("mel",),
             mark=(changed if t >= K["tw_diff"]["t0"] else None))
        label2(c, "major", "大调", 200, 210, a * k5, 30)
        label2(c, "minor", "小调", 200, 410, a * k5 * km, 30)
        kd = ramp(t, K["tw_diff"]["t0"] + 1.6, K["tw_diff"]["t0"] + 2.2)
        if kd > 0:
            for m, lab in ((64, "3"), (69, "6")):
                r = SKB.rect(m)
                rb = SKB.rect(m - 1)
                text(c, lab, (r.centerX() + rb.centerX()) / 2, 540, font("sans", 34, 750), GOLD, a * k5 * kd, "center")
                c.drawRoundRect(skia.Rect.MakeLTRB(rb.left() - 3, rb.top() - 3, r.right() + 3, r.bottom() + 3), 6, 6,
                                paint(GOLD, a * k5 * kd, stroke=2.5))
    # pentatonic on the black keys
    if pen_k > 0:
        kn = ramp(t, K["penta_names"]["t0"] + 2.2, K["penta_names"]["t0"] + 2.8)
        for m in range(SKB.lo, SKB.hi + 1):
            if is_black(m):
                r = SKB.rect(m)
                c.drawRoundRect(skia.Rect.MakeLTRB(r.left() - 2, r.top() - 2, r.right() + 2, r.bottom() + 2), 5, 5,
                                paint(pc_rgb(m), a * pen_k * 0.85, stroke=2))
        for m, lab in PENTA.items():
            r = SKB.rect(m)
            zh, py = lab.split()
            text(c, zh, r.centerX(), 430, font("zh-serif", 54, 700), pc_rgb(m), a * pen_k * kn, "center")
            text(c, py, r.centerX(), 474, font("sans", 26, 600), DIM, a * pen_k * kn, "center")
        label2(c, "pentatonic: five notes", "五声音阶：五个音", 960, 250, a * pen_k, 64)
