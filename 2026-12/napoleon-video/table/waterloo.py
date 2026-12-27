"""Waterloo, played on a modelled field."""

import math

from play import Set, T, ease, mix
from staging import EAST, SOUTH, fog, volley


def waterloo(stills):
    import math as m

    g = Set("waterloo", "waterloo", 30, 1.5, 0.66)
    g.table(), g.sheet(700), g.board(), g.props(), g.room(0.42, 160)
    P = lambda lon, lat: tuple(float(v) for v in g.at(lon, lat))
    path = lambda *rows: [(q[0], *P(q[1], q[2])) for q in rows]
    sun = g.lamp((-26, 6, 16), (0, 0, 0), 3, m.radians(6), (1, 0.93, 0.84), "SUN")
    sky = g.lamp((12, 10, 18), (0, 0, 0), 12000, 10, (0.62, 0.74, 1.0))
    haze = fog(g, -0.1, 4.0, 30, g.high)
    wa1, wa2, wa3, wa4, wa5, wa6 = (T(f"wa{k}") for k in range(1, 7))
    reille, lobau = g.add("fr", 13), g.add("fr", 8)
    erlon = [g.add("fr", 5), g.add("fr", 4), g.add("fr", 4), g.add("fr", 4)]
    heavy, light = g.add("cuirassier", 10, 0.82), g.add("chasseur", 5, 0.82)
    old, garde = g.add("garde", 12), g.add("garde", 8)
    chief = g.add("empereur", 1, 0.95)
    reds = [g.add("anglais", 8) for _ in range(5)]
    blues = [g.add("allie", 8), g.add("allie", 8), g.add("allie", 6)]
    greys = g.add("dragon_anglais", 6, 0.82)
    prus = [g.add("prussien", 18), g.add("prussien", 17), g.add("prussien", 15)]
    fguns, aguns = g.add("canon", 8, 0.85), g.add("canon", 5, 0.85)
    g.smoke(volley(T("wa2|1", 0.4), wa5, P(4.4180, 50.6720), 42, (2.6, 0.3), 1.2, (0.2, 0.3)) + volley(wa3, wa5, P(4.4150, 50.6788), 34, (2.8, 0.3), 1.2, (0.2, -0.1))
            + volley(wa3, wa5 + 6, P(4.3950, 50.6715), 26, (0.7, 0.7), 1.1) + volley(wa5, wa5 + 11, P(4.4330, 50.6640), 30, (1.2, 1.0), 1.4)
            + volley(T("wa5|1", 2), wa6, P(4.4085, 50.6775), 22, (1.0, 0.5), 1.3))
    up, down, ch, gd = T("wa3|2", 0.2), T("wa3|3", 0.9), wa4 + 2.6, T("wa5|1", 1.8)

    def act(now):
        day, dusk = float(ease((now - wa2) / 12)), float(ease((now - T("wa5|1", -2)) / 10))
        sun.data.energy = mix(mix(1.2, 3.4, day), 3.0, dusk)
        sun.data.color = (1.0, mix(0.93, 0.62, dusk), mix(0.84, 0.36, dusk))
        sky.data.energy = mix(mix(14000, 9000, day), 5000, dusk)
        haze(0.05 + 0.16 * (1 - day) + 0.10 * float(ease((now - wa4) / 10)), 1.0, now)
        g.block(reille, now, path((0, 4.4000, 50.6672), (wa3 - 2, 4.4000, 50.6672), (wa3 + 2.5, 4.3972, 50.6693), (wa5, 4.3970, 50.6698)), 5, face=0.15, falls=(wa3 + 2, wa5 + 5, 0.55))
        for k, unit in enumerate(erlon):
            x = 4.4185 + k * 0.0050
            g.block(unit, now, path((0, x, 50.6700), (up, x, 50.6700), (up + 3.4, x, 50.6783), (down + 0.4, x, 50.6790), (down + 3.2, x + 0.001, 50.6722), (wa6 + 2, x + 0.001, 50.6718)),
                    2, face=0.0, falls=(up + 1.8, down + 2.6, 0.45))
        g.block(greys, now, path((0, 4.4230, 50.6822), (down - 0.5, 4.4230, 50.6822), (down + 2.8, 4.4260, 50.6745), (wa4 + 2, 4.4290, 50.6815)), 3, (0.75, 1.5),
                falls=(down + 2.0, wa4 + 2, 0.5), face=lambda q: SOUTH if q < wa4 else 0.0)
        waves = ((0, 4.4120, 50.6690), (ch, 4.4120, 50.6690), (ch + 2.6, 4.4040, 50.6800), (ch + 4.4, 4.4050, 50.6740), (ch + 6.6, 4.4030, 50.6802), (ch + 8.6, 4.4060, 50.6735),
                 (wa5 + 2, 4.4070, 50.6725))
        g.block(heavy, now, path(*waves), 5, (0.75, 1.5), falls=(ch + 2.2, wa5 + 2, 0.60),
                face=lambda q: 0.35 if (q < ch + 2.8 or ch + 4.4 < q < ch + 6.8) else 2.7)
        g.block(light, now, path((0, 4.4090, 50.6672), (ch + 0.8, 4.4090, 50.6672), (ch + 3.4, 4.4010, 50.6795), (ch + 5.4, 4.4040, 50.6735), (wa5, 4.4050, 50.6722)), 5, (0.75, 1.5),
                falls=(ch + 3, wa5, 0.4), face=lambda q: 0.35 if q < ch + 3.6 else 2.7)
        g.block(old, now, path((0, 4.4158, 50.6630), (gd, 4.4150, 50.6650), (gd + 4.2, 4.4065, 50.6786), (T("wa5|2", 0.6), 4.4060, 50.6790), (wa6 + 2, 4.4120, 50.6720)), 4,
                falls=(T("wa5|2", -0.6), wa6 + 1, 0.6), face=lambda q: 0.3 if q < T("wa5|2", 1.2) else 2.6)
        g.block(garde, now, path((0, 4.4190, 50.6618), (wa5, 4.4190, 50.6618), (wa5 + 3, 4.4285, 50.6627)), 4, falls=(wa5 + 3, wa6 + 2, 0.4), face=EAST)
        g.block(lobau, now, path((0, 4.4215, 50.6650), (wa5 - 4, 4.4215, 50.6650), (wa5, 4.4320, 50.6660)), 4, falls=(wa5, wa6 + 2, 0.4), face=EAST)
        g.pose(chief, 0, *P(4.4165, 50.6660), 0.1)
        sq = float(ease((now - wa4) / 2.4))  # the line forms squares
        for k, unit in enumerate(reds):
            px, py = P(4.3930 + k * 0.0052, 50.6812 + 0.0006 * (k % 2))
            for i in range(8):
                a = i / 8 * 2 * math.pi
                turn = -a if a < math.pi else 2 * math.pi - a
                fall = float(ease((now - ch - 3 - k) / 0.5)) if unit["jit"][i, 2] > 0.55 else 0.0
                g.pose(unit, i, mix(px + (i - 3.5) * 0.34, px + 0.62 * math.sin(a), sq), mix(py, py + 0.62 * math.cos(a), sq), mix(SOUTH, turn, sq), fall)
        for k, unit in enumerate(blues):
            g.block(unit, now, path((0, 4.4185 + k * 0.0065, 50.6815)), 4, face=SOUTH, falls=(up + 2, wa5, 0.3))
        for k, unit in enumerate(prus):
            late, y = k * 1.4, k * 0.004
            g.block(unit, now, path((0, 4.4700 - k * 0.002, 50.6735 + y), (wa1 + 12, 4.4690 - k * 0.002, 50.6735 + y), (wa3, 4.4640, 50.6715 + y), (wa5 - 3 + late, 4.4560, 50.6690 + y),
                                    (wa5 + 3 + late, 4.4395, 50.6652 + k * 0.0052), (wa6 + 3, 4.4330, 50.6655 + k * 0.0052)), 5, face=1.75, falls=(wa5 + 2, wa6 + 2, 0.15))
        for i in range(8):
            g.pose(fguns, i, *P(4.4105 + i * 0.0030, 50.6722), 0.05)
        for i in range(5):
            g.pose(aguns, i, *P(4.3960 + i * 0.0078, 50.6795), SOUTH)

    z = lambda lon, lat, up_=0.3: (*P(lon, lat), float(g.floor(*P(lon, lat))) + up_)
    keys = [(wa1 - 1, *z(4.4120, 50.6745), 27, 26, 30, 40, 0.5), (T("wa1|1"), *z(4.4140, 50.6710), 15, 18, 22, 42, 0.28), (T("wa1|2", -0.1), *z(4.4150, 50.6680), 9.5, 30, 17, 42, 0.18),
            (T("wa1|2", 2.0), *z(4.4070, 50.6808), 9.5, -24, 18, 42, 0.18), (T("wa1|3", -0.2), *z(4.4110, 50.6808), 9.5, -14, 18, 42, 0.18), (T("wa1|3", 2.0), *z(4.4640, 50.6745), 9.0, -56, 20, 42, 0.18),
            (T("wa1>"), *z(4.4600, 50.6735), 8.0, -62, 17, 42, 0.16), (T("wa2|1"), *z(4.4185, 50.6700), 8.5, 34, 16, 42, 0.17), (T("wa2>"), *z(4.4200, 50.6720), 11.0, 18, 20, 42, 0.22),
            (wa3 + 1.0, *z(4.3955, 50.6705), 7.0, 14, 24, 44, 0.16), (T("wa3|1", 2), *z(4.3960, 50.6705), 6.2, 2, 22, 44, 0.14), (T("wa3|2", 1.4), *z(4.4260, 50.6755), 9.5, 18, 22, 42, 0.20),
            (T("wa3|3", 0.6), *z(4.4260, 50.6785), 8.0, 34, 18, 42, 0.17), (wa4, *z(4.4200, 50.6765), 10.0, 20, 22, 42, 0.22), (T("wa4|1", 1.0), *z(4.4070, 50.6760), 9.5, 24, 19, 42, 0.20),
            (T("wa4|2", 0.8), *z(4.4035, 50.6800), 6.8, 30, 17, 44, 0.15), (T("wa4|3"), *z(4.4035, 50.6808), 5.4, -14, 22, 44, 0.13), (wa5 + 0.4, *z(4.4400, 50.6675), 10.0, -42, 22, 42, 0.22),
            (T("wa5|1", 1.0), *z(4.4130, 50.6690), 8.2, 18, 15, 44, 0.16), (T("wa5|2"), *z(4.4065, 50.6782), 7.0, 26, 14, 44, 0.14), (wa6 + 1, *z(4.4075, 50.6765), 10.5, 12, 22, 42, 0.22)]
    for text, lon, lat, over, s0, d0, s1, d1, style in (
            ("73 000", 4.4150, 50.6690, 1.3, "wa1|1", 0.2, "wa1|2", 0.2, "count"), ("68 000", 4.4085, 50.6812, 1.4, "wa1|2", 1.4, "wa1|3", 0.3, "count"),
            ("50 000", 4.4640, 50.6755, 1.5, "wa1|3", 1.6, "wa2", -0.1, "count"), ("Hougoumont", 4.3948, 50.6710, 0.7, "wa3", 0.3, "wa3|2", 0, "place"),
            ("Les Prussiens", 4.4430, 50.6680, 1.3, "wa5", 0.4, "wa5|1", 0.4, "side"), ("La Garde", 4.4130, 50.6690, 1.3, "wa5|1", 1.6, "wa5|2", -0.3, "side")):
        g.tag(text, *P(lon, lat), over, T(s0, d0), T(s1, d1), style)
    g.clear(keys)
    g.play([(wa1 - 0.6, T("wa1>", 0.7)), (T("wa2|1", -0.4), T("wa3|3", 1.2)), (wa4 - 0.4, T("wa5>", 0.8))], act, keys, stills)
