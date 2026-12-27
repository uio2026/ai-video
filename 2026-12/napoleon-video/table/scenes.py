"""Austerlitz, played on a modelled field."""

import math

from play import OUT, Set, T, ease, mix, picture
from staging import EAST, SOUTH, WEST, fog, volley


def austerlitz(stills):
    g = Set("austerlitz", "austerlitz", 30, 1.7, 0.78)
    g.table(), g.sheet(700), g.board(), g.props(), g.room(0.4, 200)
    P = lambda lon, lat: tuple(float(v) for v in g.at(lon, lat))
    t, b, l, color = g.paper  # the ponds: ice, then drained mud
    pond = picture(t, OUT / "austerlitz_pond.png", True)
    ice, mud = t.nodes.new("ShaderNodeMix"), t.nodes.new("ShaderNodeMix")
    for n in (ice, mud):
        n.data_type = "RGBA"
    ice.inputs["B"].default_value, mud.inputs["B"].default_value = (0.50, 0.58, 0.62, 1), (0.060, 0.045, 0.032, 1)
    l.new(pond.outputs["Color"], ice.inputs["Factor"])
    l.new(color.outputs["Color"], ice.inputs["A"])
    gate = t.nodes.new("ShaderNodeMath")
    gate.operation = "MULTIPLY"
    l.new(pond.outputs["Color"], gate.inputs[0])
    l.new(ice.outputs["Result"], mud.inputs["A"])
    l.new(gate.outputs[0], mud.inputs["Factor"])
    frost = t.nodes.new("ShaderNodeMix")  # a little frost on the fields
    frost.data_type = "RGBA"
    frost.inputs["Factor"].default_value, frost.inputs["B"].default_value = 0.16, (0.62, 0.64, 0.66, 1)
    l.new(mud.outputs["Result"], frost.inputs["A"])
    l.new(frost.outputs["Result"], b.inputs["Base Color"])
    rough = t.nodes.new("ShaderNodeMapRange")
    rough.inputs["To Min"].default_value, rough.inputs["To Max"].default_value = 0.85, 0.16
    l.new(pond.outputs["Color"], rough.inputs["Value"])
    l.new(rough.outputs[0], b.inputs["Roughness"])

    sun = g.lamp((30, -6, 9), (0, 0, 0), 2, math.radians(1.2), (1, 0.8, 0.55), "SUN")
    moon = g.lamp((-14, 10, 16), (0, 0, 0), 1600, 9, (0.50, 0.66, 1.0))
    mist = fog(g, -0.1, 4.0, 30, g.high)
    a2, a3, a4, a5, a6, a7, a8 = (T(k) for k in ("a2", "a3", "a4", "a5", "a6", "a7", "a8"))

    lannes, murat = g.add("fr", 13), g.add("cuirassier", 6, 0.82)
    bern, guard, soult1, soult2 = g.add("fr", 12), g.add("garde", 9), g.add("fr", 9), g.add("fr", 8)
    legrand, davout = g.add("fr", 8), g.add("fr", 8)
    chief = g.add("empereur", 1, 0.9)
    c1, c2, c3, kien = g.add("russe", 13), g.add("russe", 11), g.add("russe", 8), g.add("autrichien", 5)
    kol, liech, bag, rguard = g.add("autrichien", 17), g.add("cavalier_russe", 8, 0.82), g.add("russe", 13), g.add("russe", 10)
    guns = g.add("canon", 7, 0.9)
    wreck = g.add("canon", 11, 0.46)
    horses = g.add("cavalier_russe", 8, 0.42)
    lost = g.add("russe", 2, 0.62)

    for unit in g.units:
        unit["until"] = a8 - 0.2
    path = lambda *rows: [(q[0], *P(q[1], q[2])) for q in rows]
    down = a4 + 1.0
    smoke = []
    for when, till, lon, lat, n, sx, sy in ((a4 + 7, a6 + 7, 16.722, 49.110, 26, 0.9, 1.5), (a5 + 3.5, a6 + 4, 16.772, 49.141, 34, 1.2, 1.2),
                                            (a5 + 4, a7, 16.772, 49.171, 24, 1.4, 1.2), (a6 + 2, a7, 16.752, 49.108, 26, 1.4, 1.0)):
        smoke += volley(when, till, P(lon, lat), n, (sx, sy), 1.35)
    g.smoke(smoke)

    def act(now):
        rise = ease((now - (a5 - 1.5)) / 5.0)
        dusk = ease((now - a7 - 1) / 6)
        sun.data.energy = float(mix(mix(0.5, 5.5, rise), 2.6, dusk))
        sun.data.color = (1.0, float(mix(0.62, 0.80, rise) - 0.22 * dusk), float(mix(0.45, 0.58, rise) - 0.28 * dusk))
        moon.data.energy = float(mix(mix(15000, 5000, rise), 6000, dusk)) + (9000 if now > a8 - 0.2 else 0)
        g.air.inputs["Strength"].default_value = float(mix(0.42, 0.50, rise))
        thick = 0.10 + 0.75 * ease((now - a4 + 2.5) / 3.0)
        thick *= 1 - ease((now - a5 - 2.5) / 7.0)
        mist(thick if now < a8 - 1 else 0.0, 1.0 + 0.35 * ease((now - a4) / 4) - 0.3 * ease((now - a5) / 6), now)
        gate.inputs[1].default_value = float(ease((now - T("a8|2", 0.2)) / 2.2))

        g.block(lannes, now, path((0, 16.748, 49.1765), (a5 + 3, 16.748, 49.1765), (a6 + 6, 16.778, 49.174)), 5, face=EAST, falls=(a6, a7, 0.13))
        g.block(murat, now, path((0, 16.738, 49.1700), (a5 + 3, 16.738, 49.1700), (a6 + 4, 16.775, 49.168)), 3, (0.75, 1.5), EAST)
        g.block(bern, now, path((0, 16.728, 49.1640), (a5 + 1, 16.728, 49.1640), (a6 + 5, 16.764, 49.160)), 4, face=EAST)
        g.block(guard, now, path((0, 16.719, 49.1690), (a5 + 4, 16.719, 49.1690), (a6 + 7, 16.757, 49.150)), 3, face=EAST)
        g.pose(chief, 0, *P(16.7335, 49.1745), EAST, 0, now < a8 - 0.2)
        # Soult's two divisions leave the heights, wait in the mist, then climb
        for unit, d in ((soult1, 0.0), (soult2, 0.0078)):
            g.block(unit, now, path((0, 16.770, 49.138 + d), (a3 + 0.8, 16.770, 49.138 + d), (a3 + 5.0, 16.7435, 49.146 + d), (a5 + 0.6, 16.7435, 49.146 + d),
                                    (a5 + 6.5, 16.766, 49.137 + d), (a6 + 2.6, 16.770, 49.133 + d), (a6 + 7, 16.757, 49.113 + d * 0.8)), 3,
                    face=lambda q: EAST if q < a6 + 2.6 else mix(EAST, SOUTH * -0.86, ease((q - a6 - 2.6) / 1.5)), falls=(a5 + 4, a7, 0.15))
        g.block(legrand, now, path((0, 16.7145, 49.1150)), 4, face=EAST, falls=(a4 + 7, a7, 0.25))
        g.block(davout, now, path((0, 16.690, 49.092), (a4 + 5, 16.690, 49.092), (a5 + 5, 16.7105, 49.1035)), 4, falls=(a5 + 4, a7, 0.12), face=EAST)
        # the allies take the plateau, then three columns go down into the trap
        for unit, lon, lat, cols, goal, late, share in (
            (c1, 16.790, 49.136, 4, (16.7265, 49.1010), 0.0, 0.55), (c2, 16.792, 49.144, 4, (16.7285, 49.1085), 0.9, 0.55),
            (c3, 16.794, 49.152, 3, (16.7290, 49.1160), 1.8, 0.65), (kien, 16.788, 49.128, 3, (16.7330, 49.0990), -0.6, 0.4)):
            g.block(unit, now, path((0, lon + 0.032, lat), (a3 + 2.2, lon + 0.032, lat), (a3 + 7.5, lon - 0.019, lat - 0.004), (down + late, lon - 0.019, lat - 0.004),
                                    (down + 6.5 + late, goal[0] + 0.004, goal[1] + 0.003), (a6 + 3.5, *goal), (a7 + 1.5, goal[0] + 0.011, goal[1] - 0.005)), cols,
                    falls=(a6 + 2.5, a7 + 2, share))
        g.block(kol, now, path((0, 16.826, 49.146), (a3 + 3, 16.826, 49.146), (a4 + 2, 16.784, 49.141), (a5 + 3.8, 16.778, 49.141), (a6 + 4, 16.789, 49.142), (a7, 16.803, 49.142)), 6,
                face=WEST, falls=(a5 + 4.2, a6 + 5, 0.52))
        g.block(liech, now, path((0, 16.832, 49.158), (a4, 16.800, 49.160), (a6, 16.790, 49.161), (a7, 16.806, 49.160)), 4, (0.75, 1.5), WEST, falls=(a6, a7, 0.3))
        g.block(bag, now, path((0, 16.815, 49.174), (a5 + 4, 16.798, 49.173), (a7, 16.812, 49.171)), 5, face=WEST, falls=(a6, a7, 0.2))
        g.block(rguard, now, path((0, 16.845, 49.150), (a5, 16.812, 49.150), (a6 + 2.5, 16.792, 49.149), (a7, 16.812, 49.149)), 5, face=WEST, falls=(a6 + 2, a7, 0.25))
        for i, (lon, lat) in enumerate(((16.746, 49.172), (16.748, 49.169), (16.744, 49.1795), (16.713, 49.1085), (16.737, 49.158), (16.7385, 49.139), (16.7295, 49.160))):
            g.pose(guns, i, *P(lon, lat), EAST, 0, now < a8 - 1)
        dry = ease((now - T("a8|2", 0.9)) / 1.6)
        for unit, n, size in ((wreck, 11, 0.50), (horses, 8, 0.0), (lost, 2, 0.0)):
            for i in range(n):
                j = unit["jit"][i]
                if unit is lost:
                    x, y = P(16.7385 + i * 0.0030, 49.09235 - i * 0.0002)
                    start = T("a8|4", 0.1 + i * 0.35)
                else:
                    x, y = P(16.738 + j[0] * 0.0092, 49.0950 + j[1] * 0.0017)
                    start = T("a8|3", (0.1 if unit is wreck else 1.5) + i * 0.16)
                up = ease((now - start) / 0.7)
                g.pose(unit, i, x, y, 1.45 + 0.35 * i if unit is lost else j[2] * 3.1, 0.28 * j[3] if unit is wreck else 1.0, up > 0.01 and dry > 0.2, lift=-0.45 * (1 - up))

    z = lambda lon, lat, up=0.4: (*P(lon, lat), float(g.floor(*P(lon, lat))) + up)
    keys = [
        (T("a1", -1), *z(16.775, 49.135, 0.2), 34, -24, 34, 38, 0.45), (T("a1>"), *z(16.772, 49.137, 0.2), 25, -14, 30, 38, 0.35),
        (T("a2", 1.6), *z(16.737, 49.166), 9.0, 62, 17, 42, 0.16), (T("a2|1", -0.2), *z(16.742, 49.163), 8.2, 54, 16, 42, 0.16),
        (T("a2|1", 1.8), *z(16.818, 49.148), 9.0, -48, 18, 42, 0.16), (T("a2|2", -0.1), *z(16.812, 49.148), 8.6, -42, 18, 42, 0.16),
        (T("a2|2", 1.6), *z(16.770, 49.142, 0.3), 14.5, -6, 22, 40, 0.24), (T("a3"), *z(16.768, 49.142, 0.3), 12.5, 4, 22, 40, 0.22),
        (T("a3|1"), *z(16.752, 49.140, 0.3), 12.0, 10, 23, 40, 0.22), (T("a3|2", -0.2), *z(16.7145, 49.1140), 6.2, 40, 15, 46, 0.11),
        (T("a3|3"), *z(16.720, 49.1150), 7.4, 46, 16, 46, 0.13), (T("a4", 0.6), *z(16.757, 49.125, 0.2), 15.5, -34, 22, 42, 0.26),
        (T("a4|2", -0.4), *z(16.752, 49.121, 0.2), 13.5, -24, 19, 42, 0.24), (T("a4|2", 1.6), *z(16.7435, 49.150, 0.4), 7.5, -76, 11, 46, 0.22),
        (T("a5", 0.4), *z(16.7435, 49.150, 0.4), 6.8, -70, 10, 46, 0.20), (T("a5|1", 1.8), *z(16.757, 49.145, 0.5), 7.2, -58, 12, 42, 0.20),
        (T("a6", 0.5), *z(16.771, 49.141, 0.4), 9.5, -30, 18, 40, 0.22), (T("a6|1"), *z(16.772, 49.137, 0.3), 12.0, -16, 24, 40, 0.22),
        (T("a6|2", 0.6), *z(16.744, 49.105, 0.2), 10.5, 10, 24, 42, 0.2), (T("a7", 1.0), *z(16.742, 49.103, 0.2), 8.0, -8, 18, 42, 0.15),
        (T("a7>"), *z(16.765, 49.128, 0.2), 17.0, -24, 25, 40, 0.30), (T("a8|1"), *z(16.744, 49.097, 0.1), 11, -16, 27, 42, 0.2),
        (T("a8|2"), *z(16.7385, 49.0945, 0.1), 7.4, -8, 30, 44, 0.16), (T("a8|3", 1), *z(16.738, 49.0942, 0.1), 5.6, 0, 26, 46, 0.13),
        (T("a8|4", 0.8), *z(16.7398, 49.0930, 0.06), 4.4, 8, 36, 50, 0.24), (T("a9"), *z(16.7400, 49.0927, 0.05), 3.5, 12, 36, 50, 0.22)]
    tags = [("Les Français", 16.737, 49.168, 1.9, "a2", 0.9, "a2|1", 0, "side"), ("73 000", 16.737, 49.168, 1.25, "a2", 0.3, "a2|1", 0, "count"),
            ("Russes et Autrichiens", 16.820, 49.149, 1.9, "a2|1", 1.6, "a2|2", 0, "side"), ("85 000", 16.820, 49.149, 1.25, "a2|1", 1.0, "a2|2", 0, "count"),
            ("Plateau de Pratzen", 16.769, 49.1405, 0.9, "a2|2", 0.9, "a3|1", -0.3, "place"), ("Sokolnitz", 16.7235, 49.1125, 0.7, "a3|1", 0.8, "a4", 0, "place"),
            ("Étang de Satschan", 16.740, 49.0935, 0.35, "a6|2", 0.5, "a7|1", 0, "place"), ("Étang de Satschan", 16.740, 49.0935, 0.6, "a8|1", 0.3, "a8|3", 0, "place")]
    for text, lon, lat, up, s0, d0, s1, d1, style in tags:
        g.tag(text, *P(lon, lat), up, T(s0, d0), T(s1, d1), style)
    g.clear(keys)
    g.play([(T("a1", -0.7), T("a9", 0.4))], act, keys, stills)
