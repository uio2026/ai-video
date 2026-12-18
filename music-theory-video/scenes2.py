"""Scenes: circle of fifths, chords, harmony, rhythm, melody and form, modes, tension, tunings, closing."""
import math

import numpy as np
import skia
from scipy.signal import butter, sosfiltfilt, hilbert

from music import EX, DIATONIC, PIECE_CHORDS, PIECE_FORM, PIECE_TENSION, RAST, SLENDRO, YAMAN, hz
from scenes1 import (KB, after_card, arrow, bracket, card_of, env_of, ex_audio, flow_roll, label2, lissajous, roll,
                     scale_pattern, degree_marks, wave)
from stage import *  # noqa


def scene_alpha(t, sc):
    return after_card(t, sc) * (1 - ramp(t, sc["t1"] - 0.6, sc["t1"] - 0.2))


def phrase_t(X, key, i):
    """Start time of the i-th caption phrase of a narration line."""
    st = X.k(key)
    cs = [c for c in X.cues if st["t0"] - 0.01 <= c["t0"] < st["t1"] + 0.01]
    return cs[min(i, len(cs) - 1)]["t0"]


def cur_mark(X, name, t, kind, dur=None):
    v = None
    for tt, k, val in X.marks(name, kind):
        if tt <= t:
            v = val
    return v


# ------------------------------------------------------------------ circle of fifths
CIRC = ["C", "G", "D", "A", "E", "B", "F♯", "D♭", "A♭", "E♭", "B♭", "F"]
CIRC_CLIMB = ["C", "G", "D", "A", "E", "B", "F♯", "C♯", "G♯", "D♯", "A♯", "F", "C"]
SIGS = ["0", "1♯", "2♯", "3♯", "4♯", "5♯", "6♯/6♭", "5♭", "4♭", "3♭",
        "2♭", "1♭"]
MINORS = ["Am", "Em", "Bm", "F♯m", "C♯m", "G♯m", "E♭m", "B♭m", "Fm", "Cm", "Gm", "Dm"]
CKB = Keyboard(1170, 520, 680, 60, 72, h=300)


def draw_circle(c, t, X, sc):
    climb, cp, sig, neigh, rel = (X.k(k) for k in ("climb", "climb_play", "sig", "neigh", "relative"))
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    cx, cy, R = 620, 480, 330
    notes = X.notes("fifths_climb")
    CKB.draw(c, lit_from(notes, t), a * vis(t, climb["t0"], sig["t0"] + 1.0, 0.5, 0.6))
    step_t = [e["t"] for e in notes]
    reached = sum(1 for tt in step_t if tt <= t)
    full = t >= cp["t1"]
    pos = []
    for i in range(12):
        ang = -math.pi / 2 + i * math.pi / 6
        pos.append((cx + R * math.cos(ang), cy + R * math.sin(ang)))
    # the wheel: twelve coloured segments, glowing as their notes sound
    RI, RO = R - 52, R + 50
    box_o = skia.Rect.MakeLTRB(cx - RO, cy - RO, cx + RO, cy + RO)
    box_i = skia.Rect.MakeLTRB(cx - RI, cy - RI, cx + RI, cy + RI)
    c.drawCircle(cx, cy + 12, RO + 6, paint((0, 0, 0), a * 0.5, blur=22))
    c.drawCircle(cx, cy, (RO + RI) / 2, paint((40, 22, 14), a * 0.9, stroke=RO - RI + 8))
    for i in range(12):
        pc = COF[i]
        rgb = PC_RGB[pc]
        k_on = 1.0 if (full or i < reached or t < climb["t0"]) else 0.35
        active = env_of([e for e in notes if int(e["m"]) % 12 == pc], t, 0.03, 0.5)
        seg = skia.Path()
        a0 = -90 + i * 30 - 14.2
        seg.arcTo(box_o, a0, 28.4, True)
        seg.arcTo(box_i, a0 + 28.4, -28.4, False)
        seg.close()
        base = mix((70, 44, 30), rgb, 0.5 + 0.5 * k_on)
        fill = mix(base, (255, 248, 232), 0.35 * active)
        g = skia.Paint(AntiAlias=True)
        g.setShader(skia.GradientShader.MakeRadial((cx, cy), RO, [skia.Color(*mix(fill, (0, 0, 0), 0.25)),
                                                                   skia.Color(*fill)], [RI / RO, 1.0]))
        g.setAlphaf(a)
        c.drawPath(seg, g)
        if active > 0.02:
            gp = paint(rgb, a * 0.8 * active, blur=26)
            c.drawPath(seg, gp)
    for i in range(12):
        x, y = pos[i]
        pc = COF[i]
        k_on = 1.0 if (full or i < reached or t < climb["t0"]) else 0.35
        name = CIRC_CLIMB[i] if t < sig["t0"] else CIRC[i]
        text(c, name, x, y + 18, font("serif", 54, 640, soft=100), (34, 18, 12), a * (0.55 + 0.45 * k_on), "center")
    c.drawCircle(cx, cy, RI - 2, paint((255, 236, 200), a * 0.25, stroke=1.4))
    # the climb traced inside the wheel
    if reached > 1:
        path = skia.Path()
        n = min(reached - 1, 12)
        rr_ = RI - 16
        path.addArc(skia.Rect.MakeLTRB(cx - rr_, cy - rr_, cx + rr_, cy + rr_), -90, n * 30)
        c.drawPath(path, paint(GOLD, a * 0.6, stroke=10, blur=6))
        c.drawPath(path, paint(GOLD, a * 0.95, stroke=4))
    # before the climb: one fifth, C to G
    k0 = vis(t, climb["t0"] + 0.3, cp["t0"], 0.4, 0.3)
    if k0 > 0:
        label2(c, "up a perfect fifth:", "上行纯五度：7 个半音", cx, cy - 10, a * k0, 34)
        text(c, "7 semitones", cx, cy + 75, font("sans", 34, 600), GOLD, a * k0, "center")
    # key signatures around the outside
    ks = vis(t, sig["t0"] + 0.8, neigh["t0"] + 0.2, 0.5, 0.5) + 0.35 * ramp(t, neigh["t0"], neigh["t0"] + 0.4)
    ks = min(ks, 1.0)
    if ks > 0:
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            x, y = cx + (R + 74) * math.cos(ang), cy + (R + 74) * math.sin(ang)
            text(c, SIGS[i], x, y + 9, font("serif", 27, 560), INK, a * ks * 0.95, "center")
        k_cw = vis(t, phrase_t(X, "sig", 2), neigh["t0"] + 0.2, 0.4, 0.4)
        k_ccw = vis(t, phrase_t(X, "sig", 3), neigh["t0"] + 0.2, 0.4, 0.4)
        for k_, a0, sweep, rgb in ((k_cw, -62, 40, GOLD), (k_ccw, -118, -40, BLUE)):
            if k_ <= 0:
                continue
            rr = R + 104
            p1 = skia.Path()
            p1.addArc(skia.Rect.MakeLTRB(cx - rr, cy - rr, cx + rr, cy + rr), a0, sweep)
            c.drawPath(p1, paint(rgb, a * k_, stroke=3))
            ae = math.radians(a0 + sweep)
            ex_, ey_ = cx + rr * math.cos(ae), cy + rr * math.sin(ae)
            d = 1 if sweep > 0 else -1
            tx, ty = -math.sin(ae) * d, math.cos(ae) * d
            arrow(c, ex_ - tx * 14, ey_ - ty * 14, ex_ + tx * 2, ey_ + ty * 2, rgb, a * k_, 3, 14)
        label2(c, "clockwise: one more ♯ each step", "顺时针：每走一步多一个升号", 1170, 330, a * k_cw, 30, align="left",
               rgb=GOLD)
        label2(c, "counter-clockwise: one more ♭", "逆时针：每走一步多一个降号", 1170, 470, a * k_ccw, 30, align="left",
               rgb=BLUE)
    # neighbours share six notes; opposite keys are far apart
    kn = vis(t, neigh["t0"] + 0.2, rel["t0"] + 0.3, 0.5, 0.5)
    if kn > 0:
        for i in (11, 0, 1):
            x, y = pos[i]
            c.drawCircle(x, y, 46, paint((255, 246, 226), a * kn, stroke=4))
        rows = [("C major", ["C", "D", "E", "F", "G", "A", "B"]), ("G major", ["G", "A", "B", "C", "D", "E", "F♯"])]
        for r_, (nm, ns) in enumerate(rows):
            y = 250 + r_ * 110
            text(c, nm, 1150, y + 10, font("sans", 26, 600), INK, a * kn)
            order = sorted(ns, key=lambda q: "CDEFGAB".index(q[0]))
            for j, q in enumerate(order):
                x = 1330 + j * 70
                diff = q.startswith("F")
                rgb = RED if diff else GREEN
                c.drawCircle(x, y, 26, paint(rgb, a * kn * (0.9 if diff else 0.25)))
                text(c, q, x, y + 9, font("sans", 24, 650), (20, 22, 30) if diff else INK, a * kn, "center")
        label2(c, "6 of 7 notes shared", "七个音中有六个相同", 1560, 470, a * kn, 28)
        kf = ramp(t, phrase_t(X, "neigh", 2), phrase_t(X, "neigh", 2) + 0.5)
        if kf > 0:
            c.drawLine(pos[0][0], pos[0][1] + 40, pos[6][0], pos[6][1] - 40, paint(RED, a * kn * kf, stroke=2.5))
            label2(c, "far", "遥远", cx + 60, cy + 10, a * kn * kf, 26, rgb=RED)
    # relative minors
    kr = vis(t, rel["t0"] + 0.2, sc["t1"], 0.6, 0.4)
    if kr > 0:
        r2 = R - 110
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            x, y = cx + r2 * math.cos(ang), cy + r2 * math.sin(ang)
            hl = i == 0
            c.drawCircle(x, y, 30, paint(PC_RGB[(COF[i] + 9) % 12], a * kr * (0.95 if hl else 0.55)))
            text(c, MINORS[i], x, y + 9, font("serif", 25, 640), (34, 18, 12), a * kr, "center")
        x0, y0 = pos[0]
        c.drawLine(x0, y0 + 50, x0, cy - r2 - 30, paint(GOLD, a * kr, stroke=3))
        label2(c, "relative minor: same notes", "关系小调：同样的音", 1460, 300, a * kr, 30)
        text(c, "C major  =  A minor", 1460, 420, font("serif", 46, 450, soft=100), INK, a * kr, "center")
        text(c, "C D E F G A B", 1460, 480, font("sans", 26, 500), DIM, a * kr, "center")


# ------------------------------------------------------------------ chords
CHKB = Keyboard(120, 590, 1680, 60, 81, h=300)       # the chords chapter plays C4-G5 only: big keys
QUAL = [("major", "大三和弦", (4, 3), ["C4", "E4", "G4"], [None, None, None], "maj", "chord_major"),
        ("minor", "小三和弦", (3, 4), ["C4", "E4", "G4"], [None, FLAT, None], "min", "chord_minor"),
        ("diminished", "减三和弦", (3, 3), ["C4", "E4", "G4"], [None, FLAT, FLAT], "dim", "chord_dim"),
        ("augmented", "增三和弦", (4, 4), ["C4", "E4", "G4"], [None, None, SHARP], "aug", "chord_aug")]


def draw_chords(c, t, X, sc):
    K = {k: X.k(k) for k in ("triad", "triad_play", "maj", "min", "dim", "aug", "diatonic", "diatonic_play", "caps")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    allnotes = X.notes("triad_c", "chord_major", "chord_minor", "chord_dim", "chord_aug", "diatonic_chords")
    CHKB.draw(c, lit_from(allnotes, t), a)
    a1 = vis(t, K["triad"]["t0"], K["diatonic"]["t0"] + 0.3, 0.4, 0.5)
    if a1 > 0:
        st = Staff(130, 250, 600, gap=34)
        st.lines(c, a * a1)
        st.clef(c, 146, a * a1)
        cur_q = None
        for i, q in enumerate(QUAL):
            if t >= K[q[5]]["t0"] - 0.1:
                cur_q = i
        names = ["C4", "E4", "G4"]
        accs = [None, None, None]
        if cur_q is not None:
            accs = QUAL[cur_q][4]
        for j, nm in enumerate(names):
            tj = K["triad"]["t0"] + 0.6 + j * 0.9
            k = ramp(t, tj, tj + 0.4)
            from music import midi
            m = midi(nm) + {None: 0, FLAT: -1, SHARP: 1}[accs[j]]
            on = any(e["t"] <= t < e["t"] + e["d"] and int(e["m"]) == m for e in allnotes)
            st.note(c, 420, dnum(nm), "whole", pc_rgb(m) if on else INK, a * a1 * k, acc=accs[j], glow=0.7 if on else 0)
        k3 = ramp(t, K["triad"]["t0"] + 2.2, K["triad"]["t0"] + 2.8)
        for j, (lo, hi) in enumerate(((28 + 2, 28 + 4), (28 + 4, 28 + 6))):
            y0, y1 = st.y(lo), st.y(hi)
            c.drawLine(560, y0 - 4, 560, y1 + 4, paint(GOLD, a * a1 * k3, stroke=4))
            text(c, "3rd", 578, (y0 + y1) / 2 + 9, font("sans", 28, 650), GOLD, a * a1 * k3)
        text(c, "triad · 三和弦", 430, 180, font("zh", 34, 600), INK, a * a1 * k3, "center")
        # table of qualities
        for i, (en, zh, parts, _, _, key, exn) in enumerate(QUAL):
            ki = ramp(t, K[key]["t0"] - 0.1, K[key]["t0"] + 0.4)
            if ki <= 0:
                continue
            on = cur_q == i
            y = 170 + i * 92
            rrect(c, 840, y - 42, 960, 84, 16, (92, 56, 30) if on else (44, 24, 16), a * a1 * ki * 0.92)
            if on:
                rrect(c, 840, y - 42, 960, 84, 16, GOLD, a * a1 * ki, stroke=3)
            text(c, en, 870, y + 6, font("sans", 36, 650), INK, a * a1 * ki)
            text(c, zh, 1110, y + 6, font("zh", 28, 500), GOLD, a * a1 * ki)
            x = 1290
            for p, rgb in zip(parts, (BLUE, GREEN)):
                rgb = BLUE if p == 4 else GREEN
                c.drawRoundRect(skia.Rect.MakeXYWH(x, y - 26, p * 56 - 8, 52), 10, 10, paint(rgb, a * a1 * ki))
                text(c, str(p), x + (p * 56 - 8) / 2, y + 11, font("sans", 32, 750), (34, 18, 12), a * a1 * ki, "center")
                x += p * 56 + 10
            text(c, "+", 0, 0, font("sans", 1), INK, 0)
        kleg = ramp(t, K["maj"]["t0"], K["maj"]["t0"] + 0.5)
        text(c, "4 = major third 大三度   3 = minor third 小三度", 1320, 500, font("zh", 28, 500), DIM,
             a * a1 * kleg, "center")
    # seven chords in a key
    a2 = vis(t, K["diatonic"]["t0"] + 0.2, sc["t1"], 0.5, 0.4)
    if a2 > 0:
        st = Staff(130, 250, 1660, gap=28)
        st.lines(c, a * a2)
        st.clef(c, 146, a * a2)
        cur = cur_mark(X, "diatonic_chords", t, "chord")
        if t > X.k("diatonic_play")["t1"] + 0.3:
            cur = None
        kc = ramp(t, K["caps"]["t0"], K["caps"]["t0"] + 0.5)
        from music import midi
        for i, (rn, sym, ps) in enumerate(DIATONIC):
            x = 330 + i * 190
            ki = ramp(t, K["diatonic"]["t0"] + 0.5 + i * 0.25, K["diatonic"]["t0"] + 0.8 + i * 0.25)
            on = cur == i
            for p in ps:
                m = midi(p)
                st.note(c, x, dnum(p), "whole", pc_rgb(m) if on else INK, a * a2 * ki, glow=0.6 if on else 0)
            text(c, sym, x + 18, 196, font("sans", 32, 650), INK, a * a2 * ki, "center")
            rgb = INK
            if kc > 0:
                rgb = mix(INK, GOLD if rn[0].isupper() else RED if "°" in rn else BLUE, kc)
            text(c, rn, x + 18, 452, font("serif", 54, 560, soft=100), rgb, a * a2 * ki, "center")
        if kc > 0:
            label2(c, "UPPER CASE = major", "大写 = 大三和弦", 960, 108, a * a2 * kc, 28, rgb=GOLD)
            label2(c, "lower case = minor", "小写 = 小三和弦", 1320, 108, a * a2 * kc, 28, rgb=BLUE)
            label2(c, "° = diminished", "° = 减三和弦", 1640, 108, a * a2 * kc, 28, rgb=RED)


# ------------------------------------------------------------------ harmony and cadences
FUNC = [("I", "Tonic", "主和弦", "home", "家", GREEN), ("IV", "Subdominant", "下属和弦", "away", "离开", AMBER),
        ("V", "Dominant", "属和弦", "tension", "紧张", RED)]
CADS = [("authentic", "正格终止", "V → I", ".", "full stop · 句号", "cad_auth", "cad_authentic"),
        ("plagal", "变格终止", "IV → I", "Amen", "“阿们”", "cad_plag", "cad_plagal"),
        ("half", "半终止", "… → V", ",", "comma · 逗号", "cad_half", "cad_half"),
        ("deceptive", "阻碍终止", "V → vi", "?", "a different room · 另一个房间", "cad_dec", "cad_deceptive")]


def draw_harmony(c, t, X, sc):
    K = {k: X.k(k) for k in ("func", "func_names", "func_play", "v7", "tritone", "v7_play", "cad", "cad_auth",
                              "cad_plag", "cad_half", "cad_dec", "cad_dec_play", "prog", "pop_intro", "pop_play",
                              "jazz_intro", "jazz_play")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    allnotes = X.notes("i_iv_v_i", "v7_i", "cad_authentic", "cad_plagal", "cad_half", "cad_deceptive",
                       "pop_progression", "ii_v_i_jazz")
    lit = lit_from(allnotes, t)
    if K["v7"]["t0"] <= t < X.exstart["v7_i"]:
        kk = 0.4 * ramp(t, K["v7"]["t0"], K["v7"]["t0"] + 0.5)
        for m in (43, 59, 65, 74):           # the G7 about to be played: G2 B3 F4 D5
            lit.setdefault(m, (pc_rgb(m), kk))
    KB.draw(c, lit, a)
    # tonic, subdominant, dominant
    a1 = vis(t, K["func"]["t0"], K["v7"]["t0"] + 0.2, 0.4, 0.5)
    if a1 > 0:
        cur = cur_mark(X, "i_iv_v_i", t, "chord") if K["func_play"]["t0"] <= t <= K["func_play"]["t1"] + 0.3 else None
        for i, (rn, en, zh, w_en, w_zh, rgb) in enumerate(FUNC):
            ki = max(0.8 * ramp(t, K["func"]["t0"], K["func"]["t0"] + 0.6),
                     ramp(t, phrase_t(X, "func_names", i), phrase_t(X, "func_names", i) + 0.5))
            x = 560 + i * 400
            on = cur == rn
            if on:
                rrect(c, x - 170, 160, 340, 420, 22, rgb, a * a1 * 0.4, stroke=None)
            rrect(c, x - 170, 160, 340, 420, 22, mix(rgb, (50, 28, 18), 0.55), a * a1 * ki * (0.75 if not on else 0.95))
            rrect(c, x - 170, 160, 340, 420, 22, rgb, a * a1 * ki * 0.7, stroke=2)
            text(c, rn, x, 330, font("serif", 130, 400, soft=100), rgb, a * a1 * ki, "center")
            text(c, en, x, 410, font("sans", 32, 650), INK, a * a1 * ki, "center")
            text(c, zh, x, 450, font("zh", 26, 500), GOLD, a * a1 * ki, "center")
            text(c, f"{w_en} · {w_zh}", x, 530, font("zh", 26, 500), rgb, a * a1 * ki, "center")
    # the dominant seventh and its tritone
    a2 = vis(t, K["v7"]["t0"], K["cad"]["t0"] + 0.2, 0.4, 0.5)
    if a2 > 0:
        t_res = X.exstart["v7_i"] + 2.0
        resolved = t >= t_res - 0.05
        text(c, "G7  →  C", 960, 240, font("serif", 84, 420, soft=100), INK, a * a2, "center")
        text(c, "V7 → I", 960, 300, font("sans", 30, 600), DIM, a * a2, "center")
        kt = ramp(t, K["tritone"]["t0"], K["tritone"]["t0"] + 0.5)
        names = {43: "G", 59: "B", 65: "F", 74: "D"}
        for m, nm in names.items():
            r = KB.rect(m)
            k = 1 - ramp(t, t_res, t_res + 0.3) if m in (59, 65) else 1
            text(c, nm, r.centerX(), r.top() - 40, font("sans", 28, 700), pc_rgb(m), a * a2 * max(k, 0.35), "center")
        if kt > 0:
            x0, x1 = KB.rect(59).centerX(), KB.rect(65).centerX()
            bracket(c, x0, x1, 650, RED, a * a2 * kt, up=True, h=16, width=3)
            label2(c, "tritone", "三全音", (x0 + x1) / 2, 560, a * a2 * kt, 26, rgb=RED)
            kr = ramp(t, t_res - 0.6, t_res)
            for m0, m1 in ((59, 60), (65, 64)):
                xa, xb = KB.rect(m0).centerX(), KB.rect(m1).centerX()
                arrow(c, xa, 690, xb, 690, GOLD, a * a2 * max(kr, 0.25 * kt), 3, 11, curve=-1.2 if m1 > m0 else 1.2)
            if resolved:
                for m, nm in ((60, "C"), (64, "E")):
                    r = KB.rect(m)
                    text(c, nm, r.centerX(), r.top() - 40, font("sans", 28, 700), pc_rgb(m),
                         a * a2 * ramp(t, t_res, t_res + 0.3), "center")
    # cadences
    a3 = vis(t, K["cad"]["t0"], K["prog"]["t0"] + 0.2, 0.4, 0.5)
    if a3 > 0:
        for i, (en, zh, rns, punct, pdesc, key, exn) in enumerate(CADS):
            ki = max(0.8 * ramp(t, K["cad"]["t0"], K["cad"]["t0"] + 0.6), ramp(t, K[key]["t0"] - 0.1, K[key]["t0"] + 0.4))
            nxt = CADS[i + 1][5] if i < 3 else "prog"
            on = K[key]["t0"] - 0.1 <= t < K[nxt]["t0"] - 0.1
            x = 300 + i * 440
            rrect(c, x - 200, 150, 400, 430, 22, (52, 28, 18) if not on else (92, 56, 30), a * a3 * ki * 0.85)
            rrect(c, x - 200, 150, 400, 430, 22, GOLD if on else FAINT, a * a3 * ki * 0.8, stroke=2)
            if punct == ".":
                c.drawCircle(x, 282, 13, paint(GOLD, a * a3 * ki))
            else:
                text(c, punct, x, 300 if punct != "Amen" else 290, font("serif", 120 if len(punct) == 1 else 64, 400, soft=100),
                     GOLD, a * a3 * ki, "center")
            text(c, en, x, 380, font("sans", 32, 650), INK, a * a3 * ki, "center")
            text(c, zh, x, 420, font("zh", 26, 500), GOLD, a * a3 * ki, "center")
            text(c, rns, x, 480, font("sans", 30, 600), INK, a * a3 * ki * 0.9, "center")
            text(c, pdesc, x, 532, font("zh", 24, 500), DIM, a * a3 * ki, "center")
            if on:
                # the chords as they sound
                seq = [v for _, _, v in X.marks(exn, "chord")]
                cur = cur_mark(X, exn, t, "chord")
                ts = [tt for tt, _, _ in X.marks(exn, "chord")]
                for j, (tt, v) in enumerate(zip(ts, seq)):
                    xx = x - (len(seq) - 1) * 40 + j * 80
                    lit = tt <= t
                    text(c, v, xx, 620, font("sans", 26, 650), GOLD if (lit and t < ts[-1] + 3) else DIM, a * a3 * ki * (1 if lit else 0.5), "center")
    # progressions: each chord filled with the colour of its root
    a4 = vis(t, K["prog"]["t0"], sc["t1"], 0.4, 0.4)
    if a4 > 0:
        kp = max(0.88 * ramp(t, K["prog"]["t0"], K["prog"]["t0"] + 0.6), ramp(t, K["pop_intro"]["t0"], K["pop_intro"]["t0"] + 0.5))
        cur = cur_mark(X, "pop_progression", t, "chord") if K["pop_play"]["t0"] <= t <= K["pop_play"]["t1"] else None
        nums = [("I", "C", 0), ("V", "G", 7), ("vi", "Am", 9), ("IV", "F", 5)]
        cx, cy, r = 560, 405, 200
        c.drawCircle(cx, cy, r, paint(GOLD, a * a4 * kp * 0.6, stroke=3))
        for i, (rn, sym, pc) in enumerate(nums):
            ang = -math.pi / 2 + i * math.pi / 2
            x, y = cx + r * math.cos(ang), cy + r * math.sin(ang)
            on = cur == rn
            rgb = PC_RGB[pc]
            if on:
                c.drawCircle(x, y, 96, paint(rgb, a * a4 * 0.7, blur=26))
            c.drawCircle(x, y + 6, 72, paint((0, 0, 0), a * a4 * kp * 0.5, blur=10))
            c.drawCircle(x, y, 72, paint(mix(rgb, (60, 34, 22), 0.05 if on else 0.35), a * a4 * kp))
            c.drawCircle(x, y, 72, paint((255, 246, 226), a * a4 * kp * (0.95 if on else 0.35), stroke=3))
            text(c, rn, x, y + 10, font("serif", 56, 560, soft=100), (34, 18, 12), a * a4 * kp, "center")
            text(c, sym, x, y + 44, font("sans", 24, 650), (52, 30, 20), a * a4 * kp, "center")
        label2(c, "pop", "流行", cx, cy - 34, a * a4 * kp, 36, rgb=INK)
        text(c, "I – V – vi – IV", cx, cy + 66, font("sans", 30, 600), GOLD, a * a4 * kp, "center")
        kj = max(0.88 * ramp(t, K["prog"]["t0"], K["prog"]["t0"] + 0.6), ramp(t, K["jazz_intro"]["t0"], K["jazz_intro"]["t0"] + 0.5))
        curj = cur_mark(X, "ii_v_i_jazz", t, "chord") if K["jazz_play"]["t0"] <= t else None
        for i, (rn, sym, pc) in enumerate((("ii7", "Dm9", 2), ("V7", "G13", 7), ("Imaj7", "Cmaj9", 0))):
            x = 1130 + i * 265
            on = curj == rn
            rgb = PC_RGB[pc]
            if on:
                rrect(c, x - 125, 205, 250, 290, 24, rgb, a * a4 * 0.6, stroke=None)
                c.drawRoundRect(skia.Rect.MakeXYWH(x - 125, 205, 250, 290), 24, 24, paint(rgb, a * a4 * 0.7, blur=24))
            c.drawRoundRect(skia.Rect.MakeXYWH(x - 115, 225, 230, 260), 20, 20, paint((0, 0, 0), a * a4 * kj * 0.5, blur=12))
            rrect(c, x - 115, 215, 230, 260, 20, mix(rgb, (60, 34, 22), 0.05 if on else 0.35), a * a4 * kj)
            rrect(c, x - 115, 215, 230, 260, 20, (255, 246, 226), a * a4 * kj * (0.95 if on else 0.35), stroke=3)
            text(c, rn, x, 360, font("serif", 62, 560, soft=100), (34, 18, 12), a * a4 * kj, "center")
            text(c, sym, x, 420, font("sans", 28, 650), (52, 30, 20), a * a4 * kj, "center")
        label2(c, "jazz: ii – V – I", "爵士：二 – 五 – 一", 1395, 560, a * a4 * kj, 34)


# ------------------------------------------------------------------ rhythm
ROW_RGB = [PC_RGB[0], PC_RGB[2], PC_RGB[4], PC_RGB[8]]     # one colour per instrument row


def beat_grid(c, x0, y0, cols, rows, cw, rh, a, lit_fn, labels, beat_every, t_frac=None):
    for r, lab in enumerate(labels):
        y = y0 + r * rh
        text(c, lab, x0 - 20, y + rh / 2 + 8, font("zh", 24, 500), ROW_RGB[r % 4], a, "right")
        for j in range(cols):
            x = x0 + j * cw
            k = lit_fn(r, j)
            strong = j % beat_every == 0
            c.drawRoundRect(skia.Rect.MakeXYWH(x + 3, y + 3, cw - 6, rh - 6), 6, 6,
                            paint((34, 18, 12), a * (0.55 if not strong else 0.75)))
            if k > 0:
                c.drawRoundRect(skia.Rect.MakeXYWH(x + 3, y + 3, cw - 6, rh - 6), 6, 6, paint(mix(ROW_RGB[r % 4], (255, 250, 236), 0.35 * k), a * (0.55 + 0.45 * k)))
                if k > 0.6:
                    c.drawRoundRect(skia.Rect.MakeXYWH(x + 3, y + 3, cw - 6, rh - 6), 6, 6, paint(ROW_RGB[r % 4], a * (k - 0.6) * 2, blur=12))
    if t_frac is not None and 0 <= t_frac <= 1:
        x = x0 + t_frac * cols * cw
        c.drawLine(x, y0 - 10, x, y0 + len(labels) * rh + 10, paint(INK, a * 0.7, stroke=2))


def draw_rhythm(c, t, X, sc):
    K = {k: X.k(k) for k in ("beat", "tempo", "t60", "t120_say", "t120", "meter", "m44", "m44_play", "m34", "m34_play",
                              "values", "values_play", "timesig", "straight_intro", "straight_play", "sync_intro",
                              "sync_play")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    # the beat and tempo
    a1 = vis(t, K["beat"]["t0"], K["meter"]["t0"] + 0.2, 0.4, 0.5)
    if a1 > 0:
        clicks = X.notes("tempo_60", "tempo_120")
        last = None
        for e in clicks:
            if e["t"] <= t:
                last = e
        flash = 0.0 if last is None else max(0.0, 1 - (t - last["t"]) / 0.25)
        if t < K["tempo"]["t0"]:
            ph = (t - K["beat"]["t0"]) % 1.0
            flash = max(0.0, 1 - ph / 0.25)
        # metronome
        px, py = 560, 600
        if K["t60"]["t0"] <= t < K["t120"]["t1"] + 0.3 and last is not None:
            per = 1.0 if last["ex"] == "tempo_60" else 0.5
            ph = (t - last["t"]) / per
            idx = sum(1 for e in clicks if e["t"] <= t and e["ex"] == last["ex"]) - 1
            ang = 0.42 * math.cos(math.pi * (idx + min(ph, 1)))
        else:
            ang = 0.42 * math.cos(math.pi * t)
        tipx, tipy = px + 330 * math.sin(ang), py - 330 * math.cos(ang)
        path = skia.Path()
        path.moveTo(px - 140, py + 30)
        path.lineTo(px - 60, py - 360)
        path.lineTo(px + 60, py - 360)
        path.lineTo(px + 140, py + 30)
        path.close()
        c.drawPath(path, paint((60, 32, 20), a * a1 * 0.85))
        c.drawPath(path, paint(GOLD, a * a1 * 0.8, stroke=3))
        c.drawLine(px, py, tipx, tipy, paint(GOLD, a * a1, stroke=10))
        c.drawCircle(px + 220 * math.sin(ang), py - 220 * math.cos(ang), 30, paint(GOLD, a * a1))
        c.drawCircle(px, py, 10, paint(INK, a * a1))
        # beat dots and the tempo figure
        bpm = None
        if t >= K["t60"]["t0"] - 0.3:
            bpm = 60
        if t >= K["t120_say"]["t0"]:
            bpm = 120
        c.drawCircle(1300, 330, 150 + 40 * flash, paint(PC_RGB[4], a * a1 * 0.8 * flash, blur=40))
        c.drawCircle(1300, 330, 115 + 22 * flash, paint(PC_RGB[4], a * a1 * (0.55 + 0.45 * flash)))
        if bpm:
            text(c, f"{bpm}", 1300, 610, font("serif", 150, 500, soft=100), INK, a * a1, "center")
            label2(c, "beats per minute (BPM)", "每分钟拍数", 1300, 670, a * a1, 34)
        else:
            label2(c, "the beat", "拍子", 1300, 560, a * a1, 48)
    # meter
    a2 = vis(t, K["meter"]["t0"], K["values"]["t0"] + 0.2, 0.4, 0.5)
    if a2 > 0:
        km = vis(t, K["meter"]["t0"], K["m44"]["t0"] + 0.2, 0.4, 0.4)
        if km > 0:
            for g in range(3):
                for j in range(4):
                    x = 330 + g * 470 + j * 105
                    strong = j == 0
                    pulse = max(0.0, 1 - ((t - K["meter"]["t0"]) * 2 - (g * 4 + j)) % 12 / 1.0) if t > K["meter"]["t0"] else 0
                    c.drawCircle(x, 380, (52 if strong else 32) + 10 * pulse, paint(PC_RGB[0] if strong else PC_RGB[4], a * a2 * km * (0.7 + 0.3 * pulse)))
            label2(c, "strong  weak  weak  weak", "强　弱　弱　弱", 960, 540, a * a2 * km, 44)
        k44 = vis(t, K["m44"]["t0"], K["m34"]["t0"] + 0.2, 0.4, 0.4)
        if k44 > 0:
            ex = EX["beat_44"]
            t0 = X.exstart["beat_44"]
            evs = X.notes("beat_44")
            step = ex.beat / 2

            def lit44(r, j):
                ins = ["piano", "hat", "snare", "kick"][r]
                for e in evs:
                    if e["ins"] == ins and abs((e["t"] - t0) - j * step) < 0.01:
                        return 1.0 if e["t"] <= t < e["t"] + max(0.18, step) else 0.25
                return 0
            frac = (t - t0) / (ex.beat * 8) if t0 <= t <= t0 + ex.beat * 8 else None
            beat_grid(c, 520, 190, 16, 4, 70, 70, a * a2 * k44, lit44, ["chord 和弦", "hi-hat 踩镲", "snare 军鼓", "kick 底鼓"], 2, frac)
            for j in range(8):
                text(c, str(j % 4 + 1), 520 + j * 140 + 35, 510, font("sans", 28 if j % 4 == 0 else 22, 700 if j % 4 == 0 else 500),
                     GOLD if j % 4 == 0 else DIM, a * a2 * k44, "center")
            glyph(c, TS["4"], 300, 330, 120, INK, a * a2 * k44)
            glyph(c, TS["4"], 300, 390, 120, INK, a * a2 * k44)
        k34 = vis(t, K["m34"]["t0"], K["values"]["t0"] + 0.2, 0.4, 0.4)
        if k34 > 0:
            ex = EX["waltz_34"]
            t0 = X.exstart["waltz_34"]
            evs = X.notes("waltz_34")

            def lit34(r, j):
                role = ["mel", "acc", "bass"][r]
                for e in evs:
                    if e["role"] == role and abs((e["t"] - t0) - j * ex.beat) < 0.01:
                        return 1.0 if e["t"] <= t < e["t"] + ex.beat else 0.25
                return 0
            frac = (t - t0) / (ex.beat * 12) if t0 <= t <= t0 + ex.beat * 12 else None
            beat_grid(c, 520, 220, 12, 3, 93, 76, a * a2 * k34, lit34, ["melody 旋律", "chords 和弦", "bass 低音"], 3, frac)
            for j in range(12):
                text(c, str(j % 3 + 1), 520 + j * 93 + 46, 490, font("sans", 28 if j % 3 == 0 else 22, 700 if j % 3 == 0 else 500),
                     GOLD if j % 3 == 0 else DIM, a * a2 * k34, "center")
            label2(c, "oom  pah  pah", "嘭　嚓　嚓", 1080, 580, a * a2 * k34, 26)
            glyph(c, TS["3"], 300, 330, 120, INK, a * a2 * k34)
            glyph(c, TS["4"], 300, 390, 120, INK, a * a2 * k34)
    # note values
    a3 = vis(t, K["values"]["t0"], K["timesig"]["t0"] + 0.2, 0.4, 0.5)
    if a3 > 0:
        rows = [("whole", "全音符", "", 1), ("half", "二分音符", "", 2), ("quarter", "四分音符", "", 4),
                ("eighth", "八分音符", "", 8)]
        evs = X.notes("note_values")
        for r, (en, zh, g, n) in enumerate(rows):
            kr = ramp(t, phrase_t(X, "values", min(r, 3)) if r else K["values"]["t0"] + 0.3,
                      (phrase_t(X, "values", min(r, 3)) if r else K["values"]["t0"] + 0.3) + 0.5)
            y = 200 + r * 125
            text(c, en, 330, y + 8, font("sans", 28, 600), ROW_RGB[r % 4], a * a3 * kr, "right")
            text(c, zh, 330, y + 40, font("zh", 22, 500), GOLD, a * a3 * kr, "right")
            for j in range(n):
                x = 420 + (j + 0.5) * (1180 / n)
                on = any(e["row"] == r and e["t"] <= t < e["t"] + e["d"] and
                         abs((e["t"] - X.exstart["note_values"]) - (r * 4 + j * 4 / n) * EX["note_values"].beat) < 0.01
                         for e in evs if e.get("m") is not None)
                rgb = mix(ROW_RGB[r % 4], (255, 250, 236), 0.5 if on else 0.0)
                if on:
                    c.drawCircle(x, y, 40, paint(GOLD, a * a3 * 0.35, blur=14))
                glyph(c, g, x, y + 30, 92, rgb, a * a3 * kr, "center")
                if r < 3:
                    for q in range(2):
                        cx2 = 420 + (j * 2 + q + 0.5) * (1180 / (n * 2))
                        c.drawLine(x, y + 44, cx2, y + 80, paint(FAINT, a * a3 * kr * 0.8, stroke=1.4))
    # time signature
    a4 = vis(t, K["timesig"]["t0"], K["straight_intro"]["t0"] + 0.2, 0.4, 0.5)
    if a4 > 0:
        glyph(c, TS["4"], 560, 330, 200, INK, a * a4)
        glyph(c, TS["4"], 560, 430, 200, INK, a * a4)
        k1 = ramp(t, phrase_t(X, "timesig", 1), phrase_t(X, "timesig", 1) + 0.5)
        k2 = ramp(t, phrase_t(X, "timesig", 2), phrase_t(X, "timesig", 2) + 0.5)
        arrow(c, 900, 300, 700, 300, GOLD, a * a4 * k1, 3, 12)
        label2(c, "beats in each bar", "每小节的拍数", 1180, 300, a * a4 * k1, 30)
        arrow(c, 900, 405, 700, 405, BLUE, a * a4 * k2, 3, 12)
        text(c, "which note gets the beat:   = 1", 920, 418, font("sans", 30, 500), INK, a * a4 * k2)
        glyph(c, "", 1300, 430, 70, BLUE, a * a4 * k2, "center")
        text(c, "以哪种音符为一拍（4 = 四分音符）", 920, 460, font("zh", 26, 500), BLUE, a * a4 * k2)
    # straight and syncopated
    a5 = vis(t, K["straight_intro"]["t0"] + 0.3, sc["t1"], 0.4, 0.4)
    if a5 > 0:
        for row, (exn, en, zh, key) in enumerate((("rhythm_straight", "plain", "平直", "straight_play"),
                                                   ("rhythm_syncopated", "syncopated", "切分", "sync_play"))):
            kr = ramp(t, K["straight_intro"]["t0"] + 0.3, K["straight_intro"]["t0"] + 0.8) if row == 0 else \
                ramp(t, K["sync_intro"]["t0"], K["sync_intro"]["t0"] + 0.5)
            if kr <= 0:
                continue
            ex = EX[exn]
            t0 = X.exstart[exn]
            evs = [e for e in X.notes(exn) if e.get("role") == "bass"]
            steps = {e["step"]: e for e in evs}
            y = 220 + row * 230
            text(c, en, 300, y + 40, font("sans", 28, 600), INK, a * a5 * kr, "right")
            text(c, zh, 300, y + 74, font("zh", 24, 500), GOLD, a * a5 * kr, "right")
            cw = 82
            for j in range(16):
                x = 360 + j * cw
                on_beat = j % 2 == 0
                if on_beat:
                    text(c, str(j // 2 % 4 + 1), x + cw / 2, y - 12, font("sans", 20, 600), DIM, a * a5 * kr, "center")
                e = steps.get(j)
                k = 0
                if e:
                    k = 1.0 if e["t"] <= t < e["t"] + 0.25 else 0.35
                c.drawRoundRect(skia.Rect.MakeXYWH(x + 4, y, cw - 8, 110), 8, 8, paint((34, 18, 12), a * a5 * kr * (0.75 if on_beat else 0.5)))
                if e:
                    rgb = PC_RGB[0] if (j % 2 == 0) else PC_RGB[10]
                    c.drawRoundRect(skia.Rect.MakeXYWH(x + 4, y, cw - 8, 110), 8, 8, paint(rgb, a * a5 * kr * (0.35 + 0.65 * k)))
            if t0 <= t <= t0 + ex.beat * 8:
                x = 360 + (t - t0) / (ex.beat * 8) * 16 * cw
                c.drawLine(x, y - 6, x, y + 116, paint(INK, a * a5 * kr * 0.8, stroke=2))
            if row == 1:
                kb = ramp(t, K["sync_intro"]["t0"] + 1.2, K["sync_intro"]["t0"] + 1.7)
                for s0, s1, lab in ((0, 3, "3"), (3, 6, "3"), (6, 8, "2")):
                    bracket(c, 360 + s0 * cw + 6, 360 + s1 * cw - 6, y + 130, RED, a * a5 * kr * kb, up=False, h=12)
                    text(c, lab, 360 + (s0 + s1) / 2 * cw, y + 172, font("sans", 24, 700), RED, a * a5 * kr * kb, "center")
                text(c, "3 + 3 + 2", 1700, y + 172, font("sans", 24, 700), RED, a * a5 * kr * kb, "center")


# ------------------------------------------------------------------ melody and form
def draw_melody(c, t, X, sc):
    K = {k: X.k(k) for k in ("contour", "steps", "motif_intro", "motif_play", "motif_grow", "question", "q_play",
                              "answer", "a_play", "form", "forms")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    allnotes = X.notes("beethoven5", "phrase_question", "phrase_answer")
    KB.draw(c, lit_from(allnotes, t), a * vis(t, K["motif_intro"]["t0"], K["form"]["t0"] + 0.3, 0.5, 0.5))
    # contour of a melody: steps and leaps
    a1 = vis(t, K["contour"]["t0"], K["motif_intro"]["t0"] + 0.2, 0.4, 0.5)
    if a1 > 0:
        mel = [e for e in EX["piece"].events if e["role"] == "mel"][:15]
        x0, x1 = 200, 1720
        T = mel[-1]["t"] + mel[-1]["d"]
        pts = []
        draw_k = ramp(t, K["contour"]["t0"] + 0.3, K["contour"]["t0"] + 2.8)
        ks = ramp(t, K["steps"]["t0"] + 0.3, K["steps"]["t0"] + 0.9)
        mlo, mhi = min(e["m"] for e in mel), max(e["m"] for e in mel)
        for i, e in enumerate(mel):
            x = x0 + (e["t"] + e["d"] * 0.5) / T * (x1 - x0)
            y = 800 - (e["m"] - mlo) / max(1, mhi - mlo) * 560
            pts.append((x, y, e["m"]))
        n = max(1, int(draw_k * len(pts)))
        # the melody drawn as light: a wide glow, then a bright core, coloured note to note
        for i in range(1, n):
            xa, ya, ma = pts[i - 1]
            xb, yb, mb = pts[i]
            leap = abs(mb - ma) > 2
            rgb = mix(pc_rgb(mb), AMBER if leap else GREEN, ks)
            c.drawLine(xa, ya, xb, yb, paint(rgb, a * a1 * 0.55, stroke=26, blur=14))
            c.drawLine(xa, ya, xb, yb, paint(rgb, a * a1, stroke=9))
            c.drawLine(xa, ya, xb, yb, paint((255, 250, 236), a * a1 * 0.7, stroke=2.5))
        for i in range(n):
            x, y, m = pts[i]
            c.drawCircle(x, y, 34, paint(pc_rgb(m), a * a1 * 0.6, blur=16))
            c.drawCircle(x, y, 19, paint(pc_rgb(m), a * a1))
            c.drawCircle(x, y, 19, paint((255, 250, 236), a * a1 * 0.8, stroke=3))
        label2(c, "a line with a shape", "一条有形状的线", 960, 150, a * a1 * (1 - ks), 40)
        if ks > 0:
            label2(c, "steps", "级进", 700, 150, a * a1 * ks, 40, rgb=GREEN)
            label2(c, "leaps", "跳进", 1220, 150, a * a1 * ks, 40, rgb=AMBER)
    # Beethoven's motif
    a2 = vis(t, K["motif_intro"]["t0"], K["question"]["t0"] + 0.2, 0.4, 0.5)
    if a2 > 0:
        st = Staff(260, 230, 1400, gap=24)
        st.lines(c, a * a2)
        st.clef(c, 274, a * a2)
        glyph(c, FLAT, 350, st.y(34), 96, INK, a * a2)       # B flat (middle line)
        glyph(c, FLAT, 380, st.y(37), 96, INK, a * a2)       # E flat (top space)
        glyph(c, FLAT, 410, st.y(33), 96, INK, a * a2)       # A flat (second space)
        st.timesig(c, 466, "2", "4", a * a2)
        evs = [e for e in X.notes("beethoven5") if e["role"] == "mel"]
        xs = [620, 700, 780, 900, 1180, 1260, 1340, 1460]
        dns = [dnum("G4")] * 3 + [dnum("E4")] + [dnum("F4")] * 3 + [dnum("D4")]
        for half in range(2):
            rx = 520 if half == 0 else 1080
            glyph(c, REST_8, rx, st.y(34), 96, INK, a * a2)
            idx = range(half * 4, half * 4 + 4)
            for j in idx:
                e = evs[j]
                on = e["t"] <= t < e["t"] + max(e["d"], 0.14)
                kind = "half" if j % 4 == 3 else "quarter"
                st.note(c, xs[j], dns[j], kind, pc_rgb(e["m"]) if on else INK, a * a2, stem=True, glow=0.8 if on else 0)
            # beam the three eighths
            g = st.gap
            xa = xs[half * 4] + g * 1.18 - 1
            xb = xs[half * 4 + 2] + g * 1.18 + 1
            yb = st.y(dns[half * 4]) - g * 3.4
            c.drawRect(skia.Rect.MakeLTRB(xa - 1, yb, xb, yb + g * 0.5), paint(INK, a * a2))
            glyph(c, FERMATA, xs[half * 4 + 3] - 6, st.y(41), 96, INK, a * a2)
            st.barline(c, (1040 if half == 0 else 1600), a * a2)
        label2(c, "short  short  short  LONG", "短　短　短　长", 960, 520, a * a2, 32)
        kg = ramp(t, K["motif_grow"]["t0"], K["motif_grow"]["t0"] + 0.6)
        if kg > 0:
            for j in range(9):
                kj = ramp(t, K["motif_grow"]["t0"] + j * 0.25, K["motif_grow"]["t0"] + 0.3 + j * 0.25)
                x = 300 + j * 150
                y = 620 - (j % 3) * 18
                s = 0.6 + 0.1 * (j % 4)
                for q in range(3):
                    c.drawRect(skia.Rect.MakeXYWH(x + q * 18 * s, y - 10 * s, 12 * s, 10 * s), paint(PC_RGB[COF[j % 12]], a * a2 * kj))
                c.drawRect(skia.Rect.MakeXYWH(x + 56 * s, y - 10 * s, 50 * s, 10 * s), paint(PC_RGB[COF[j % 12]], a * a2 * kj))
            text(c, "motif → movement · 动机 → 乐章", 960, 690, font("zh", 26, 500), GOLD, a * a2 * kg, "center")
    # question and answer
    a3 = vis(t, K["question"]["t0"], K["form"]["t0"] + 0.2, 0.4, 0.5)
    if a3 > 0:
        for row, (exn, en, zh, mk, end_rgb, key) in enumerate((
                ("phrase_question", "question: ends open, on V", "问句：开放结尾，停在 V", "?", RED, "question"),
                ("phrase_answer", "answer: comes home to I", "答句：回到 I", ".", GREEN, "answer"))):
            kr = ramp(t, K[key]["t0"], K[key]["t0"] + 0.5)
            if kr <= 0:
                continue
            t0 = X.exstart[exn]
            L = EX[exn].length
            y0 = 128 + row * 256
            roll(c, X.notes(exn), t, (200, y0, 1620, y0 + 190), t0, t0 + L - 0.2, 47, 76, a * a3 * kr)
            label2(c, en, zh, 910, y0 + 226, a * a3 * kr, 30)
            if mk == ".":
                c.drawCircle(1740, y0 + 100, 34, paint(end_rgb, a * a3 * kr))
            else:
                text(c, mk, 1740, y0 + 140, font("serif", 160, 500, soft=100), end_rgb, a * a3 * kr, "center")
            for tt, _, v in X.marks(exn, "chord"):
                x = 200 + (tt - t0) / (L - 0.2) * 1420
                text(c, v, x + 4, y0 - 8, font("sans", 30, 700), GOLD, a * a3 * kr)
    # form
    a4 = vis(t, K["form"]["t0"], sc["t1"], 0.4, 0.4)
    if a4 > 0:
        rows = [(["A", "B", "A"], None), (["A", "A", "B", "A"], None),
                (["verse", "chorus", "verse", "chorus", "bridge", "chorus"], ["主歌", "副歌", "主歌", "副歌", "桥段", "副歌"])]
        cols = {"A": BLUE, "B": AMBER, "verse": BLUE, "chorus": AMBER, "bridge": GREEN}
        for r, (blocks, zh) in enumerate(rows):
            kr = ramp(t, phrase_t(X, "forms", r), phrase_t(X, "forms", r) + 0.5) if t >= K["forms"]["t0"] else 0
            if r == 0 and t < K["forms"]["t0"]:
                kr = 0
            y = 150 + r * 190
            bw = 1560 / len(blocks)
            for j, b in enumerate(blocks):
                kj = ramp(t, phrase_t(X, "forms", r) + j * 0.18, phrase_t(X, "forms", r) + j * 0.18 + 0.3) if kr > 0 else 0
                x = 180 + j * bw
                rrect(c, x + 6, y, bw - 12, 140, 18, cols[b], a * a4 * kj)
                text(c, b, x + bw / 2, y + 88 if not zh else y + 66, font("serif" if len(b) == 1 else "sans",
                                                                         76 if len(b) == 1 else 34, 600),
                     (20, 22, 30), a * a4 * kj, "center")
                if zh:
                    text(c, zh[j], x + bw / 2, y + 108, font("zh", 30, 600), (34, 18, 12), a * a4 * kj, "center")
        if t < K["forms"]["t0"]:
            kf = ramp(t, K["form"]["t0"] + 0.4, K["form"]["t0"] + 0.9)
            for j, (lab, w) in enumerate((("phrase", 1), ("phrase", 1), ("section", 2), ("form", 4))):
                pass
            label2(c, "phrases → sections → form", "乐句 → 段落 → 曲式", 960, 400, a * a4 * kf, 76)


# ------------------------------------------------------------------ modes
MKB = Keyboard(110, 480, 1700, 60, 84, h=380)
MODES = [("Dorian", "多利亚", 62, 71, "♮6  brighter sixth", "明亮的六级", "dorian", "mode_dorian"),
         ("Phrygian", "弗里几亚", 64, 65, "♭2  dark half step", "暗淡的半音", "phrygian", "mode_phrygian"),
         ("Lydian", "利底亚", 65, 71, "♯4  raised fourth", "升高的四级", "lydian", "mode_lydian"),
         ("Mixolydian", "混合利底亚", 67, 77, "♭7  lowered seventh", "降低的七级", "mixo", "mode_mixolydian")]
WHITE = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77, 79, 81, 83, 84]


def window(c, kb, start, a, rgb=GOLD):
    i = WHITE.index(start)
    r0 = kb.rect(WHITE[i])
    r1 = kb.rect(WHITE[i + 7])
    rrect(c, r0.left() - 6, r0.top() - 8, r1.right() - r0.left() + 12, r0.height() + 16, 12, rgb, a * 0.10)
    rrect(c, r0.left() - 6, r0.top() - 8, r1.right() - r0.left() + 12, r0.height() + 16, 12, rgb, a, stroke=4.5)


def draw_modes(c, t, X, sc):
    K = {k: X.k(k) for k in ("modes_intro", "dorian", "phrygian", "lydian", "mixo", "aeol")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    allnotes = X.notes(*[m[7] for m in MODES])
    MKB.draw(c, lit_from(allnotes, t), a, names=True, dim={m for m in range(60, 85) if is_black(m)} and None)
    ki = vis(t, K["modes_intro"]["t0"], K["dorian"]["t0"] + 0.1, 0.4, 0.3)
    if ki > 0:
        k2 = ramp(t, phrase_t(X, "modes_intro", 2), phrase_t(X, "modes_intro", 2) + 0.4)
        window(c, MKB, 60, a * ki * (1 - k2 * 0.6))
        label2(c, "C to C: major (Ionian)", "从 C 到 C：大调（伊奥尼亚）", 960, 230, a * ki * (1 - k2), 36)
        if k2 > 0:
            # windows slide along the white keys
            u = (t - phrase_t(X, "modes_intro", 2)) * 1.3
            j = int(u) % 6 + 1
            window(c, MKB, WHITE[j], a * ki * k2, BLUE)
            label2(c, "same notes, new home", "同样的音，新的家", 960, 230, a * ki * k2, 36)
    for i, (en, zh, start, char, cen, czh, key, exn) in enumerate(MODES):
        nxt = MODES[i + 1][6] if i < 3 else "aeol"
        km = vis(t, K[key]["t0"], K[nxt]["t0"] + 0.1, 0.35, 0.3)
        if km <= 0:
            continue
        window(c, MKB, start, a * km)
        text(c, en, 960, 210, font("serif", 72, 420, soft=100), INK, a * km, "center")
        text(c, zh, 960, 262, font("zh", 32, 500), GOLD, a * km, "center")
        r = MKB.rect(char)
        kc = ramp(t, phrase_t(X, key, 1), phrase_t(X, key, 1) + 0.4)
        c.drawCircle(r.centerX(), r.bottom() - 80, 40, paint(RED, a * km * kc, stroke=6))
        text(c, cen, 960, 330, font("sans", 36, 650), RED, a * km * kc, "center")
        text(c, czh, 960, 374, font("zh", 30, 600), RED, a * km * kc, "center")
        drone = [e for e in X.notes(exn) if e["role"] == "drone"]
        kd = env_of(drone, t)
        nm = NAMES_SHARP[start % 12]
        text(c, f"drone {nm} · 持续音 {nm}", 1790, 380, font("zh", 28, 600), DIM, a * km * (0.6 + 0.4 * min(1, kd * 3)), "right")
    ka = vis(t, K["aeol"]["t0"], sc["t1"], 0.35, 0.3)
    if ka > 0:
        k2 = ramp(t, phrase_t(X, "aeol", 1), phrase_t(X, "aeol", 1) + 0.4)
        window(c, MKB, 69, a * ka * (1 - k2))
        window(c, MKB, 71, a * ka * k2, RED)
        label2(c, "Aeolian = natural minor", "爱奥利亚 = 自然小调", 960, 220, a * ka * (1 - k2), 36)
        label2(c, "Locrian: unstable, rarely used", "洛克里亚：不稳定，很少使用", 960, 220, a * ka * k2, 36, rgb=RED)


# ------------------------------------------------------------------ tension and the piece
def draw_tension(c, t, X, sc):
    K = {k: X.k(k) for k in ("idea", "sus", "sus_play", "delay", "piece_intro", "piece")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    allnotes = X.notes("sus4", "piece")
    KB.draw(c, lit_from(allnotes, t), a * (1 - vis(t, K["idea"]["t0"], K["sus"]["t0"] + 0.2, 0.3, 0.4)))
    a1 = vis(t, K["idea"]["t0"], K["sus"]["t0"] + 0.2, 0.4, 0.5)
    if a1 > 0:
        pts = []
        dk = ramp(t, K["idea"]["t0"] + 0.3, K["idea"]["t0"] + 2.5)
        for i in range(401):
            u = i / 400
            v = (0.5 - 0.5 * math.cos(2 * math.pi * u)) ** 1.6
            pts.append((200 + 1520 * u, 800 - 560 * v))
        n = max(2, int(dk * len(pts)))
        # the arc filled with warm light, hottest at the top
        area = skia.Path()
        area.moveTo(pts[0][0], 800)
        for p in pts[:n]:
            area.lineTo(*p)
        area.lineTo(pts[n - 1][0], 800)
        area.close()
        pf = skia.Paint(AntiAlias=True)
        pf.setShader(skia.GradientShader.MakeLinear([(0, 240), (0, 800)], [skia.Color(*RED, 200), skia.Color(*GOLD, 60)]))
        pf.setAlphaf(a * a1)
        c.drawPath(area, pf)
        polyline(c, pts[:n], RED, a * a1 * 0.6, 26, blur=14)
        polyline(c, pts[:n], mix(GOLD, RED, 0.5), a * a1, 8)
        label2(c, "tension", "紧张", 960, 170, a * a1 * ramp(t, K["idea"]["t0"] + 1.2, K["idea"]["t0"] + 1.6), 34, rgb=RED)
        label2(c, "release", "释放", 1640, 700, a * a1 * ramp(t, K["idea"]["t0"] + 2.3, K["idea"]["t0"] + 2.8), 34, rgb=GREEN)
    a2 = vis(t, K["sus"]["t0"], K["piece_intro"]["t0"] + 0.2, 0.4, 0.5)
    if a2 > 0:
        st = Staff(300, 230, 700, gap=28)
        st.lines(c, a * a2)
        st.clef(c, 316, a * a2)
        t_res = X.exstart["sus4"] + 1.7
        res = t >= t_res
        for nm in ("C4", "G4"):
            st.note(c, 560, dnum(nm), "whole", INK, a * a2)
            st.note(c, 800, dnum(nm), "whole", INK, a * a2)
        on_f = X.exstart["sus4"] <= t < t_res
        st.note(c, 560, dnum("F4"), "whole", pc_rgb(65) if on_f else INK, a * a2, glow=0.7 if on_f else 0)
        st.note(c, 800, dnum("E4"), "whole", pc_rgb(64) if res and t < t_res + 2.2 else INK, a * a2,
                glow=0.7 if res and t < t_res + 2.2 else 0)
        arrow(c, 610, st.y(dnum("F4")), 790, st.y(dnum("E4")), GOLD, a * a2 * ramp(t, t_res - 0.4, t_res), 3, 12, curve=-0.2)
        text(c, "Csus4", 580, 200, font("sans", 28, 650), INK, a * a2, "center")
        text(c, "C", 820, 200, font("sans", 28, 650), INK, a * a2, "center")
        label2(c, "suspended 4th falls to the 3rd", "挂留四度落到三度", 650, 560, a * a2, 26)
        kd = ramp(t, K["delay"]["t0"], K["delay"]["t0"] + 0.5)
        items = [("leading tone: B → C", "导音：B → C", 0), ("dominant: V → I", "属和弦：V → I", 1),
                 ("delay: the waiting", "推迟：等待", 2)]
        for en, zh, i in items:
            kk = ramp(t, phrase_t(X, "delay", i), phrase_t(X, "delay", i) + 0.4)
            label2(c, en, zh, 1440, 240 + i * 130, a * a2 * kd * kk, 30, rgb=[PC_RGB[11], RED, GOLD][i])
    a3 = vis(t, K["piece_intro"]["t0"], sc["t1"], 0.5, 0.4)
    if a3 > 0:
        t0 = X.exstart["piece"]
        ex = EX["piece"]
        L = ex.b(48) + 2.4
        box = (160, 200, 1760, 520)
        roll(c, X.notes("piece"), t, box, t0, t0 + L, 40, 82, a * a3,
             role_k={"mel": (1.0, 1.7), "acc": (0.5, 0.8), "bass": (0.6, 0.9)})
        # sections
        for sec, b0, b1, en, zh in PIECE_FORM:
            xa = 160 + ex.b(b0 * 4) / L * 1600
            xb = 160 + (ex.b(b1 * 4) if b1 < 12 else L) / L * 1600
            on = t0 + ex.b(b0 * 4) <= t < t0 + (ex.b(b1 * 4) if b1 < 12 else L)
            rgb = BLUE if sec.startswith("A") else AMBER
            rrect(c, xa + 3, 112, xb - xa - 6, 44, 10, rgb, a * a3 * (0.85 if on else 0.35))
            text(c, sec, xa + 22, 146, font("serif", 32, 500), (20, 22, 30), a * a3)
            text(c, f"{en} · {zh}", xa + 60, 142, font("zh", 19, 500), (20, 22, 30), a * a3 * 0.9)
        # chords
        for b, n, rn, sym in PIECE_CHORDS:
            x = 160 + ex.b(b) / L * 1600
            on = t0 + ex.b(b) <= t < t0 + ex.b(b + n)
            text(c, rn, x + 4, 186, font("sans", 18, 700), GOLD if on else DIM, a * a3)
        # tension curve
        pts = []
        for b, n, rn, sym in PIECE_CHORDS:
            for q in range(int(n * 4)):
                bb = b + q / 4
                pts.append((160 + ex.b(bb) / L * 1600, 640 - 90 * PIECE_TENSION[rn]))
        pts.append((160 + ex.b(48) / L * 1600, 640 - 90 * PIECE_TENSION["I"]))
        pts.append((1760, 640 - 90 * PIECE_TENSION["I"]))
        polyline(c, pts, RED, a * a3 * 0.85, 3)
        text(c, "tension · 张力", 160, 660, font("zh", 18, 500), RED, a * a3 * 0.8)
        if t0 <= t <= t0 + L:
            x = 160 + (t - t0) / L * 1600
            c.drawLine(x, 110, x, 650, paint(INK, a * a3 * 0.6, stroke=1.6))
        text(c, "C major · 4/4 · 96 BPM", 1760, 92, font("sans", 20, 500), DIM, a * a3, "right")


# ------------------------------------------------------------------ beyond twelve equal notes
_BEATS = {}


def beat_env(name):
    if name not in _BEATS:
        x = ex_audio(name)
        sos = butter(4, [1270, 1360], btype="band", fs=48000, output="sos")
        y = sosfiltfilt(sos, x[:int(3.0 * 48000)])
        env = np.abs(hilbert(y))
        env = env[::48]                      # 1 kHz
        env = env / (env[300:2700].max() + 1e-9)
        _BEATS[name] = env
    return _BEATS[name]


def cents_x(cents, x0=260, x1=1660):
    return x0 + (x1 - x0) * cents / 1200


def cents_ruler(c, y, a, x0=260, x1=1660, names=True):
    c.drawLine(x0, y, x1, y, paint(DIM, a * 0.8, stroke=2))
    for k in range(13):
        x = cents_x(k * 100, x0, x1)
        c.drawLine(x, y - 12, x, y + 12, paint(DIM, a * 0.8, stroke=2))
        if names:
            text(c, NAMES_SHARP[k % 12], x, y + 44, font("sans", 20, 500), DIM, a, "center")


def draw_beyond(c, t, X, sc):
    K = {k: X.k(k) for k in ("secret", "comma", "et", "et_cost", "pure_intro", "pure_play", "et_intro", "et_play",
                              "others", "maqam", "maqam_play", "slendro", "slendro_play", "raga", "raga_play",
                              "one_answer")}
    a = scene_alpha(t, sc)
    if a <= 0:
        return
    # the spiral of pure fifths
    a1 = vis(t, K["secret"]["t0"], K["et_cost"]["t0"] + 0.2, 0.4, 0.5)
    if a1 > 0:
        cx, cy = 640, 450
        kd = ramp(t, K["comma"]["t0"] + 0.3, K["comma"]["t0"] + 4.5)
        ke = ramp(t, K["et"]["t0"] + 0.2, K["et"]["t0"] + 1.4)
        names = ["C", "G", "D", "A", "E", "B", "F♯", "C♯", "G♯", "D♯", "A♯", "E♯", "B♯"]
        pts = []
        for i in range(13):
            cents_pure = (i * 701955 / 1000) % 1200
            cents_et = (i * 700) % 1200
            cents = lerp(cents_pure, cents_et if i < 12 else 0, ke)
            rad = lerp(225 + i * 15, 360, ke)
            ang = -math.pi / 2 + 2 * math.pi * cents / 1200
            pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang), i))
        if t < K["comma"]["t0"]:
            for i in range(12):
                x, y, _ = pts[i]
                c.drawCircle(x, y, 16, paint(PC_RGB[COF[i]], a * a1 * 0.9))
        n = int(kd * 12) if t >= K["comma"]["t0"] else 0
        for i in range(1, n + 1):
            xa, ya, _ = pts[i - 1]
            xb, yb, _ = pts[i]
            c.drawLine(xa, ya, xb, yb, paint(PC_RGB[COF[i % 12]], a * a1 * 0.5, stroke=12, blur=8))
            c.drawLine(xa, ya, xb, yb, paint(PC_RGB[COF[i % 12]], a * a1 * 0.9, stroke=4))
        for i in range(min(n + 1, 13)):
            x, y, _ = pts[i]
            rgb = PC_RGB[COF[i % 12]]
            c.drawCircle(x, y, 30, paint(rgb, a * a1 * 0.5, blur=12))
            c.drawCircle(x, y, 18, paint(rgb, a * a1))
            nm = names[i] if ke < 0.5 else (names[i] if i < 12 else "C")
            text(c, nm, x + (x - cx) * 0.15, y + (y - cy) * 0.15 + 10, font("sans", 30, 650), rgb, a * a1 * (1 - (ke if i == 12 else 0)), "center")
        if n >= 12 and ke < 0.99:
            x0, y0, _ = pts[0]
            x1, y1, _ = pts[12]
            kk = 1 - ke
            c.drawLine(x0, y0, x1, y1, paint(RED, a * a1 * kk, stroke=3))
            text(c, "23.5 cents", x1 + 40, y1 - 6, font("sans", 40, 700), RED, a * a1 * kk)
            text(c, "≈ ¼ semitone · 约四分之一个半音", x1 + 40, y1 + 34, font("zh", 26, 500), RED, a * a1 * kk)
            text(c, "(3/2)¹² ÷ 2⁷ = 1.0136", 1150, 380, font("sans", 46, 500), INK, a * a1 * kk)
            label2(c, "Pythagorean comma", "毕达哥拉斯音差", 1150, 460, a * a1 * kk, 38, align="left")
        if ke > 0:
            c.drawCircle(cx, cy, 360, paint(GOLD, a * a1 * ke * 0.7, stroke=3))
            text(c, "× 1.0595 = ¹²√2", 1150, 380, font("sans", 60, 600), GOLD, a * a1 * ke)
            label2(c, "12 equal semitones", "十二平均律：十二个相等的半音", 1150, 460, a * a1 * ke, 38,
                   align="left")
    # the cost: cents off pure
    a2 = vis(t, K["et_cost"]["t0"], K["pure_intro"]["t0"] + 0.3, 0.4, 0.5)
    if a2 > 0:
        rows = [("octave", "八度", 1200.0, 1200), ("perfect fifth", "纯五度", 701.955, 700), ("perfect fourth", "纯四度", 498.045, 500),
                ("major third", "大三度", 386.314, 400), ("minor third", "小三度", 315.641, 300)]
        text(c, "pure", 1040, 190, font("sans", 28, 600), DIM, a * a2, "center")
        text(c, "equal", 1200, 190, font("sans", 28, 600), DIM, a * a2, "center")
        text(c, "difference (cents)", 1500, 190, font("sans", 28, 600), DIM, a * a2, "center")
        for i, (en, zh, p, e) in enumerate(rows):
            ki = ramp(t, K["et_cost"]["t0"] + 0.4 + i * 0.3, K["et_cost"]["t0"] + 0.8 + i * 0.3)
            y = 260 + i * 92
            text(c, en, 860, y, font("sans", 34, 600), INK, a * a2 * ki, "right")
            text(c, zh, 860, y + 36, font("zh", 26, 500), GOLD, a * a2 * ki, "right")
            text(c, f"{p:.1f}", 1040, y + 12, font("sans", 32, 500), INK, a * a2 * ki, "center")
            text(c, f"{e}", 1200, y + 12, font("sans", 32, 500), INK, a * a2 * ki, "center")
            d = e - p
            c.drawLine(1500, y - 20, 1500, y + 30, paint(DIM, a * a2 * ki, stroke=1.5))
            rgb = GREEN if abs(d) < 0.5 else AMBER if abs(d) < 5 else RED
            c.drawRect(skia.Rect.MakeLTRB(min(1500, 1500 + d * 14), y - 14, max(1500, 1500 + d * 14) + (3 if d == 0 else 0), y + 26),
                       paint(rgb, a * a2 * ki))
            text(c, f"{d:+.1f}", 1500 + (d * 14 + (14 if d >= 0 else -14)), y + 12, font("sans", 28, 700), rgb, a * a2 * ki,
                 "left" if d >= 0 else "right")
    # pure and tempered thirds: the beats measured from the film's own audio
    a3 = vis(t, K["pure_intro"]["t0"], K["others"]["t0"] + 0.2, 0.4, 0.5)
    if a3 > 0:
        for row, (exn, en, zh, key, info) in enumerate((("third_pure", "pure third 5 : 4", "纯律大三度", "pure_intro",
                                                         "386 cents · steady · 平稳"),
                                                        ("third_et", "equal-tempered third", "平均律大三度", "et_intro",
                                                         "400 cents · beats ≈ 10 per second · 每秒约 10 次拍音"))):
            kr = ramp(t, K[key]["t0"], K[key]["t0"] + 0.4)
            if kr <= 0:
                continue
            env = beat_env(exn)
            t0 = X.exstart[exn]
            y = 300 + row * 260
            label2(c, en, zh, 260, y - 118, a * a3 * kr, 28, align="left")
            text(c, info, 1660, y - 118, font("zh", 22, 500), DIM, a * a3 * kr, "right")
            seg = env[300:1800]
            prog = clamp((t - t0 - 0.3) / 1.5) if t >= t0 else 0
            nshow = int(len(seg) * prog)
            pts = [(260 + 1400 * i / len(seg), y - 58 * seg[i]) for i in range(0, max(nshow, 2), 2)]
            pts2 = [(x, 2 * y - yy) for x, yy in pts]
            if nshow > 2:
                band = skia.Path()
                band.moveTo(*pts[0])
                for p_ in pts[1:]:
                    band.lineTo(*p_)
                for p_ in pts2[::-1]:
                    band.lineTo(*p_)
                band.close()
                c.drawPath(band, paint(GOLD, a * a3 * kr * 0.55))
                polyline(c, pts, GOLD, a * a3 * kr, 2.4)
                polyline(c, pts2, GOLD, a * a3 * kr * 0.5, 2)
            c.drawLine(260, y, 1660, y, paint(FAINT, a * a3 * kr, stroke=1))
            text(c, "1.5 s", 1660, y + 88, font("sans", 18, 500), DIM, a * a3 * kr, "right")
    # other systems on a ruler of cents
    a4 = vis(t, K["others"]["t0"], sc["t1"], 0.4, 0.4)
    if a4 > 0:
        km = vis(t, K["others"]["t0"], K["slendro"]["t0"] + 0.1, 0.4, 0.4)
        if km > 0:
            cents_ruler(c, 470, a * a4 * km)
            label2(c, "the piano's 12 notes, in cents (100 per semitone)", "钢琴的十二个音（每个半音 100 音分）", 960, 610,
                   a * a4 * km * (1 - ramp(t, K["maqam"]["t0"], K["maqam"]["t0"] + 0.4)), 24)
            kq = ramp(t, K["maqam"]["t0"] + 0.2, K["maqam"]["t0"] + 0.7)
            if kq > 0:
                evs = X.notes("maqam_rast")
                for cents, nm in RAST:
                    x = cents_x(cents)
                    on = any(e["t"] <= t < e["t"] + e["d"] and e.get("cents") is not None and abs(e["cents"] - cents) < 1 for e in evs)
                    half = cents in (350, 1050)
                    rgb = RED if half else GOLD
                    if on:
                        c.drawCircle(x, 390, 62, paint(rgb, a * a4 * km * 0.6, blur=18))
                    c.drawCircle(x, 390, 42, paint(rgb, a * a4 * km * kq))
                    if half:
                        text(c, nm.replace(" ", " "), x, 326, font("sans", 28, 650), RED, a * a4 * km * kq, "center")
                        text(c, f"{cents} ¢", x, 290, font("sans", 26, 500), RED, a * a4 * km * kq, "center")
                label2(c, "Maqam Rast", "拉斯特木卡姆", 960, 200, a * a4 * km * kq, 40)
                label2(c, "neutral third: between E♭ and E", "中立三度：介于降 E 与 E 之间", 960, 620, a * a4 * km * kq, 24, rgb=RED)
        ks = vis(t, K["slendro"]["t0"], K["raga"]["t0"] + 0.1, 0.4, 0.4)
        if ks > 0:
            cx, cy, R = 900, 450, 330
            for k in range(12):
                ang = -math.pi / 2 + k * math.pi / 6
                c.drawLine(cx + (R - 10) * math.cos(ang), cy + (R - 10) * math.sin(ang), cx + (R + 10) * math.cos(ang),
                           cy + (R + 10) * math.sin(ang), paint(DIM, a * a4 * ks, stroke=3))
            c.drawCircle(cx, cy, R, paint(DIM, a * a4 * ks * 0.6, stroke=2))
            evs = X.notes("slendro")
            labels = ["1", "2", "3", "5", "6"]
            path = skia.Path()
            for s in range(5):
                ang = -math.pi / 2 + 2 * math.pi * SLENDRO[s] / 1200
                x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
                (path.moveTo if s == 0 else path.lineTo)(x, y)
            path.close()
            pf = skia.Paint(AntiAlias=True)
            pf.setShader(skia.GradientShader.MakeRadial((cx, cy), R, [skia.Color(240, 200, 128, 30), skia.Color(240, 200, 128, 110)], [0, 1]))
            pf.setAlphaf(a * a4 * ks)
            c.drawPath(path, pf)
            c.drawPath(path, paint(GOLD, a * a4 * ks * 0.9, stroke=4))
            for s in range(5):
                ang = -math.pi / 2 + 2 * math.pi * SLENDRO[s] / 1200
                x, y = cx + R * math.cos(ang), cy + R * math.sin(ang)
                k = env_of([e for e in evs if e.get("step") is not None and e["step"] % 5 == s], t, 0.02, 0.5)
                if k > 0:
                    c.drawCircle(x, y, 70, paint(GOLD, a * a4 * ks * 0.8 * k, blur=22))
                c.drawCircle(x, y, 38, paint(mix(GOLD, (255, 250, 236), 0.5 * k), a * a4 * ks))
                text(c, labels[s], x, y + 13, font("sans", 36, 700), (34, 18, 12), a * a4 * ks, "center")
            gk = env_of([e for e in evs if e["role"] == "gong"], t, 0.05, 1.5)
            if gk > 0:
                c.drawCircle(cx, cy, 80 + 180 * (1 - gk), paint(AMBER, a * a4 * ks * gk, stroke=6))
            label2(c, "Slendro", "斯连德罗", 1560, 380, a * a4 * ks, 56)
            label2(c, "5 steps ≈ 240 cents each", "五步，每步约 240 音分", 1560, 500, a * a4 * ks, 30)
            text(c, "(idealised · 理想化)", 1560, 590, font("sans", 24, 500), DIM, a * a4 * ks, "center")
            label2(c, "ticks: 12 piano steps", "刻度：钢琴的十二步", 1560, 680, a * a4 * ks, 24, rgb=DIM, zrgb=DIM)
        kr = vis(t, K["raga"]["t0"], K["one_answer"]["t0"] + 0.1, 0.4, 0.4)
        if kr > 0:
            # pitch over time, against the drone
            x0, x1, ylo, yhi = 330, 1640, 640, 170
            cmin, cmax = -250, 800

            def yc(cents):
                return ylo + (yhi - ylo) * (cents - cmin) / (cmax - cmin)
            for sw, ratio in YAMAN.items():
                cents = 1200 * math.log2(ratio)
                if cmin <= cents <= cmax:
                    is_drone = sw in ("S", "P")
                    c.drawLine(x0, yc(cents), x1, yc(cents), paint(GOLD if is_drone else FAINT, a * a4 * kr * (0.8 if is_drone else 0.5),
                                                                   stroke=3 if is_drone else 1))
                    lab = {"N.": "Ni", "S": "Sa", "R": "Re", "G": "Ga", "M": "Ma♯", "P": "Pa", "D": "Dha", "N": "Ni"}[sw]
                    frac = {"N.": "15/16", "S": "1", "R": "9/8", "G": "5/4", "M": "45/32", "P": "3/2", "D": "5/3"}.get(sw, "")
                    text(c, lab, x0 - 20, yc(cents) + 7, font("sans", 22, 650), GOLD if is_drone else INK, a * a4 * kr, "right")
                    text(c, frac, x1 + 16, yc(cents) + 8, font("sans", 24, 500), DIM, a * a4 * kr)
            t0 = X.exstart["raga"]
            L = EX["raga"].length
            evs = [e for e in X.notes("raga") if e["role"] == "mel"]
            pts = []
            sa = hz(60)
            tt = t0 + 0.9
            while tt <= min(t, t0 + L):
                f = None
                for i, e in enumerate(evs):
                    if e["t"] <= tt < e["t"] + e["d"] + 0.03:
                        g = e.get("glide", 0)
                        prev = evs[i - 1]["f"] if i > 0 else e["f"]
                        if g > 0 and tt < e["t"] + g:
                            u = 0.5 - 0.5 * math.cos(math.pi * (tt - e["t"]) / g)
                            f = prev * (e["f"] / prev) ** u
                        else:
                            f = e["f"]
                        break
                if f is not None:
                    pts.append((x0 + (tt - t0) / L * (x1 - x0), yc(1200 * math.log2(f / sa))))
                elif len(pts) > 1:
                    polyline(c, pts, PC_RGB[6], a * a4 * kr * 0.5, 26, blur=12)
                    polyline(c, pts, PC_RGB[6], a * a4 * kr, 9)
                    polyline(c, pts, (255, 250, 236), a * a4 * kr * 0.7, 2.5)
                    pts = []
                tt += 1 / 60
            if len(pts) > 1:
                polyline(c, pts, PC_RGB[6], a * a4 * kr * 0.5, 26, blur=12)
                polyline(c, pts, PC_RGB[6], a * a4 * kr, 9)
                polyline(c, pts, (255, 250, 236), a * a4 * kr * 0.7, 2.5)
            label2(c, "Raga Yaman over a drone", "雅曼拉格与持续音", 960, 110, a * a4 * kr, 38)
        ko = vis(t, K["one_answer"]["t0"], sc["t1"], 0.4, 0.4)
        if ko > 0:
            systems = [("12 equal", "十二平均律", [k * 100 for k in range(13)]),
                       ("Maqam Rast", "拉斯特木卡姆", [cc for cc, _ in RAST]),
                       ("Slendro", "斯连德罗", SLENDRO),
                       ("Raga Yaman", "雅曼拉格", [1200 * math.log2(r) for k, r in YAMAN.items() if k != "N."])]
            for r_, (en, zh, cs) in enumerate(systems):
                y = 220 + r_ * 120
                kk = ramp(t, K["one_answer"]["t0"] + r_ * 0.3, K["one_answer"]["t0"] + 0.4 + r_ * 0.3)
                c.drawLine(420, y, 1660, y, paint(DIM, a * a4 * ko * kk * 0.6, stroke=2.5))
                text(c, en, 390, y + 2, font("sans", 24, 600), INK, a * a4 * ko * kk, "right")
                text(c, zh, 390, y + 34, font("zh", 24, 500), GOLD, a * a4 * ko * kk, "right")
                for cc in cs:
                    c.drawCircle(420 + 1240 * cc / 1200, y, 17, paint([INK, RED, GOLD, PC_RGB[6]][r_], a * a4 * ko * kk))


# ------------------------------------------------------------------ closing
def draw_close(c, t, X, sc):
    K = {k: X.k(k) for k in ("names", "learn", "finale", "credit")}
    a = 1 - ramp(t, sc["t1"] - 1.2, sc["t1"] - 0.1)
    a1 = vis(t, K["names"]["t0"], K["learn"]["t0"] + 0.3, 0.5, 0.5)
    if a1 > 0:
        items = [("the pull of the dominant", "属和弦的拉力"), ("the brightness of major", "大调的明亮"),
                 ("the lift of a syncopated beat", "切分的轻盈")]
        for i, (en, zh) in enumerate(items):
            ki = ramp(t, phrase_t(X, "names", i + 1), phrase_t(X, "names", i + 1) + 0.5)
            x = 400 + i * 560
            y = 380
            if i == 0:
                c.drawCircle(x - 110, y - 40, 110, paint(PC_RGB[7], a * a1 * ki * 0.35, blur=30))
                c.drawCircle(x + 110, y - 40, 110, paint(PC_RGB[0], a * a1 * ki * 0.35, blur=30))
                text(c, "V", x - 110, y + 10, font("serif", 150, 500, soft=100), PC_RGB[7], a * a1 * ki, "center")
                arrow(c, x - 45, y - 40, x + 45, y - 40, GOLD, a * a1 * ki, 6, 18)
                text(c, "I", x + 110, y + 10, font("serif", 150, 500, soft=100), PC_RGB[0], a * a1 * ki, "center")
            elif i == 1:
                for j, m in enumerate((60, 64, 67)):
                    c.drawCircle(x - 100 + j * 100, y - 20 - j * 45, 80, paint(pc_rgb(m), a * a1 * ki * 0.4, blur=24))
                    c.drawCircle(x - 100 + j * 100, y - 20 - j * 45, 50, paint(pc_rgb(m), a * a1 * ki))
            else:
                for j in range(8):
                    hit = j in (0, 3, 6)
                    c.drawRoundRect(skia.Rect.MakeXYWH(x - 232 + j * 58, y - 150, 48, 150), 8, 8,
                                    paint(PC_RGB[10] if hit and j else PC_RGB[0] if hit else (52, 28, 18), a * a1 * ki * (1.0 if hit else 0.85)))
            label2(c, en, zh, x, y + 130, a * a1 * ki, 34)
    a2 = vis(t, K["learn"]["t0"], K["finale"]["t0"] + 0.3, 0.5, 0.5)
    if a2 > 0:
        # a small gallery of the film's pictures
        st = Staff(140, 330, 470, gap=32)
        st.lines(c, a * a2)
        st.clef(c, 150, a * a2)
        for j, nm in enumerate(("C4", "E4", "G4")):
            st.note(c, 420, dnum(nm), "whole", pc_rgb([60, 64, 67][j]), a * a2)
        for i in range(12):
            ang = -math.pi / 2 + i * math.pi / 6
            c.drawCircle(960 + 190 * math.cos(ang), 420 + 190 * math.sin(ang), 60, paint(PC_RGB[COF[i]], a * a2 * 0.35, blur=20))
            c.drawCircle(960 + 190 * math.cos(ang), 420 + 190 * math.sin(ang), 38, paint(PC_RGB[COF[i]], a * a2))
        kb = Keyboard(1260, 290, 560, 60, 72, h=280)
        kb.draw(c, {60: (pc_rgb(60), 1), 64: (pc_rgb(64), 1), 67: (pc_rgb(67), 1)}, a * a2)
    af = vis(t, K["finale"]["t0"] - 0.4, sc["t1"], 0.8, 0.8)
    if af > 0:
        notes = X.notes("finale")
        tf = X.exstart["finale"] + EX["finale"].b(16)          # the final chord
        flow_roll(c, notes, t, 1180, 230, 150, 600, 36, 80, a * af * (1 - ramp(t, tf - 0.3, tf + 0.5)))
        KB.draw(c, lit_from(notes, t), a * af)
        kt = ramp(t, tf + 0.2, tf + 1.4)
        text(c, "Music Theory, Heard", W / 2, 330, font("serif", 112, 380, soft=100, wonk=1), INK, a * kt, "center",
             glow=((255, 225, 180), 0.16, 22))
        text(c, "听见乐理", W / 2, 430, font("zh-serif", 58, 600), GOLD, a * kt, "center")
        text(c, "Uio  ·  Claude Code", W / 2, 520, font("sans", 30, 500), DIM, a * kt, "center")
