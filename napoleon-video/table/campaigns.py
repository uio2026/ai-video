"""The scenes played on the maps of Italy and Europe."""

import math

import bpy
import numpy as np
from play import FPS, OUT, Set, T, ease, mix, picture, rng, run
from staging import WEST, SOUTH, along, lit, snowfall, volley


def italie(stills):
    g = Set("italie", "italie", 40, 0.9, 0.80)
    g.table(), g.sheet(600), lit(g, 4800, 2800, (13.0, 12.2, 1.5, 2600))
    P = lambda lon, lat: tuple(float(v) for v in g.at(lon, lat))
    path = lambda *rows: [(q[0], *P(q[1], q[2])) for q in rows]
    fr = [g.add("fr", 13), g.add("fr", 12), g.add("fr", 10)]
    horse, chief = g.add("chasseur", 3, 0.82), g.add("empereur", 1, 0.95)
    au, pi = g.add("autrichien", 30), g.add("allie", 22)
    i3, i4, s = T("i3"), T("i4"), T("i2|2", 0.2)
    g.smoke(volley(s + 1.2, s + 5, P(8.34, 44.47), 16, (0.7, 0.7), 1.3) + volley(i3 + 0.8, i3 + 3, P(7.95, 44.47), 12, (0.8, 0.6), 1.2)
            + volley(T("i4|2", 0.4), T("i4>", 1), P(10.75, 45.50), 22, (0.9, 0.8), 1.4))

    def act(now):
        late = T("i3|1", -1.6)
        for n, unit in enumerate(fr):
            a = (n - 1) * 0.36
            g.block(unit, now, path(
                (0, 8.22 + a, 44.20 + abs(a) * 0.05), (s - 0.6, 8.22 + a, 44.20 + abs(a) * 0.05), (s + 2.6, 8.26 + a * 0.45, 44.44),
                (i3 + 0.6, 8.17 + a * 0.45, 44.47), (i3 + 3.2, 7.98 + a * 0.5, 44.60), (late + 0.4, 8.65 + a * 0.5, 45.02),
                (late + 3.0, 9.16 + a * 0.6, 45.34), (i4 + 0.6, 9.16 + a * 0.6, 45.34),
                (T("i4|1", 1.2), 10.15 + a * 1.3, 45.36 + 0.10 * (1 - abs(n - 1))), (T("i4|2", 1.2), 10.62 + a * 0.5, 45.44)), 4)
        g.block(horse, now, path((0, 8.2, 44.06), (s, 8.2, 44.06), (s + 3, 8.22, 44.30), (late, 8.5, 44.9), (late + 3, 9.12, 45.18), (i4 + 0.6, 9.12, 45.18),
                                 (T("i4|1", 1), 10.1, 45.2), (T("i4|2", 1), 10.5, 45.28)), 3, (0.75, 1.5))
        q = run(path((0, 8.5, 44.10), (s, 8.5, 44.10), (s + 3, 8.45, 44.30), (late, 8.8, 44.9), (late + 3, 9.42, 45.18), (i4 + 1, 9.42, 45.18), (T("i4|2", 1), 10.4, 45.22)), now)
        g.pose(chief, 0, *q, 0.25)
        g.block(au, now, path((0, 8.72, 44.78), (s + 1.4, 8.60, 44.66), (s + 4, 8.78, 44.86), (late + 1, 9.5, 45.30), (late + 2.6, 10.3, 45.40), (i4, 10.95, 45.48),
                              (T("i4|2", 0.8), 10.92, 45.50), (T("i4>", 1), 11.15, 45.62)), 6, face=2.6, falls=(s + 1.6, T("i4>", 1), 0.42))
        g.block(pi, now, path((0, 7.78, 44.55), (i3 + 0.4, 7.82, 44.55), (i3 + 3, 7.72, 44.80), (late, 7.69, 44.97)), 5, face=-2.5, falls=(i3 + 0.6, late + 0.8, 1.0))

    z = lambda lon, lat, up=0.4: (*P(lon, lat), up)
    keys = [(T("i1", -1), *z(8.22, 44.24), 4.4, 18, 14, 50, 0.16), (T("i1|1"), *z(8.24, 44.24), 5.6, 24, 17, 48, 0.18), (T("i1|2", 1.0), *z(8.24, 44.24), 11.0, 10, 34, 42, 0.34),
            (T("i1>"), *z(8.25, 44.30), 12.5, 6, 36, 42, 0.34), (T("i2", 2.6), *z(8.28, 44.50), 17.0, -2, 42, 42, 0.45), (T("i2|2"), *z(8.28, 44.47), 13.0, 4, 34, 42, 0.36),
            (T("i3", 0.6), *z(8.10, 44.52), 12.0, 12, 33, 42, 0.36), (T("i3|1", 0.2), *z(8.85, 45.05), 14.0, 6, 34, 42, 0.40), (T("i3>"), *z(9.22, 45.36), 11.5, -6, 30, 42, 0.34),
            (T("i4|1", 1.0), *z(10.0, 45.36), 14.5, -10, 36, 42, 0.42), (T("i4|2", 1.0), *z(10.72, 45.46), 10.0, -16, 25, 44, 0.28), (T("i4>", 1), *z(10.85, 45.50), 9.0, -22, 23, 44, 0.26)]
    for text, lon, lat, up, s0, d0, s1, d1, style in (
            ("38 000 hommes", 8.24, 44.24, 1.5, "i1|2", 0.3, "i1>", 0.5, "count"), ("Autrichiens", 8.75, 44.80, 1.6, "i2", 0.6, "i2|2", 0.4, "side"),
            ("Piémontais", 7.78, 44.57, 1.5, "i2", 0.9, "i2|2", 0.4, "side"), ("Milan, 15 mai 1796", 9.19, 45.50, 1.5, "i3|1", 0.8, "i4", 0.4, "place")):
        g.tag(text, *P(lon, lat), up, T(s0, d0), T(s1, d1), style)
    g.play([(T("i1", -0.7), T("i4>", 0.9))], act, keys, stills)


def inked(g):
    """Lay the spreading ink of the Empire, the great signature and the closed coasts over the map of Europe."""
    t, b, l, color = g.paper
    reign, sign, coast = (picture(t, OUT / f"europe_{n}.png", True) for n in ("reign", "sign", "coast"))
    gates = {}

    def opened(name, order, soft):
        sub, span = t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMapRange")
        sub.operation = "SUBTRACT"
        l.new(order, sub.inputs[1])
        gates[name] = sub.inputs[0]
        span.inputs["From Max"].default_value = soft
        l.new(sub.outputs[0], span.inputs["Value"])
        return span.outputs[0]

    def times(*socks):
        out = socks[0]
        for s in socks[1:]:
            m = t.nodes.new("ShaderNodeMath")
            m.operation = "MULTIPLY"
            l.new(out, m.inputs[0])
            l.new(s, m.inputs[1])
            out = m.outputs[0]
        return out

    def over(base, factor, tint, how="MULTIPLY"):
        m = t.nodes.new("ShaderNodeMix")
        m.data_type, m.blend_type = "RGBA", how
        l.new(base, m.inputs["A"])
        l.new(factor, m.inputs["Factor"])
        if isinstance(tint, tuple):
            m.inputs["B"].default_value = (*tint, 1)
        else:
            l.new(tint, m.inputs["B"])
        return m.outputs["Result"]

    def split(image):
        n = t.nodes.new("ShaderNodeSeparateColor")
        l.new(image.outputs["Color"], n.inputs[0])
        return n.outputs["Red"], n.outputs["Green"], n.outputs["Blue"]

    order, dependent, frontier = split(reign)
    wash = t.nodes.new("ShaderNodeMix")
    wash.data_type = "RGBA"
    wash.inputs["A"].default_value, wash.inputs["B"].default_value = (0.52, 0.10, 0.075, 1), (0.46, 0.40, 0.20, 1)
    l.new(dependent, wash.inputs["Factor"])
    now = opened("reign", order, 0.05)
    c = over(color.outputs["Color"], now, wash.outputs["Result"])
    c = over(c, times(now, frontier), (0.10, 0.03, 0.02))
    order, where, _ = split(coast)
    c = over(c, times(opened("coast", order, 0.02), where), (0.42, 0.02, 0.015), "MIX")
    order, where, _ = split(sign)
    strong = t.nodes.new("ShaderNodeValue")
    c = over(c, times(opened("sign", order, 0.012), where, strong.outputs[0]), (0.030, 0.014, 0.008), "MIX")
    gates["ink"] = strong.outputs[0]
    l.new(c, b.inputs["Base Color"])

    def put(**values):
        for k, v in {"reign": 0.0, "coast": 0.0, "sign": 0.0, "ink": 0.9, **values}.items():
            gates[k].default_value = float(v)

    return put


def empire(stills):
    g = Set("empire", "europe", 40, 0.55, 0.8)
    g.table(), g.sheet(700)
    lit(g, 4600, 2900, (-17.2, 11.5, 1.5, 3000))
    put = inked(g)
    P = lambda lon, lat: tuple(float(v) for v in g.at(lon, lat))
    chief = g.add("empereur", 1, 1.0)

    def act(now):
        if now < T("k5"):
            put(coast=0.03 + 1.0 * ease((now - T("k4|1", 0.2)) / 6.0))
            g.pose(chief, 0, *P(13.0, 52.1), 0.2)
            return
        put(reign=0.05 + 0.97 * float(np.clip((now - T("k9|1", -0.4)) / (T("k9>") - T("k9|1") + 1.2), 0, 1)) ** 0.9,
            sign=1.03 * float(np.clip((now - T("k9|1", -0.2)) / 5.2, 0, 1)), ink=0.92 - 0.55 * ease((now - T("k9|2", 2.4)) / 3))
        g.pose(chief, 0, *P(3.1, 48.35), -0.3)

    z = lambda lon, lat, up=0.1: (*P(lon, lat), up)
    keys = [(T("k4|1", -1), *z(11.0, 53.0), 15, 8, 46, 42, 0.5), (T("k4|2"), *z(5.0, 50.5), 23, 0, 56, 42, 0.8), (T("k4|2", 2.4), *z(0.5, 45.0), 23, -2, 54, 42, 0.8),
            (T("k4|3", 0.15), *z(-8.0, 39.2), 7.5, -14, 34, 46, 0.30), (T("k4|3", 1.05), *z(-7.7, 39.2), 7.3, -14, 34, 46, 0.30),
            (T("k4|3", 1.75), *z(-3.4, 40.5), 7.3, -4, 34, 46, 0.30), (T("k4|3", 2.55), *z(-3.2, 40.5), 7.1, -2, 34, 46, 0.30),
            (T("k4|3", 3.75), *z(37.2, 55.8), 7.6, 10, 34, 46, 0.30), (T("k5", -0.4), *z(37.4, 55.8), 7.0, 14, 33, 46, 0.30),
            (T("k9", -1), *z(3.1, 48.4, 0.5), 5.0, -22, 19, 48, 0.20), (T("k9|1", -0.3), *z(3.2, 48.5, 0.4), 7.0, -16, 24, 46, 0.25), (T("k9|2", 0.6), *z(7.5, 47.6), 26.0, 0, 58, 42, 0.9),
            (T("k9>"), *z(8.2, 47.0), 25.0, 3, 56, 42, 0.9), (T("k10", 1.8), *z(11.0, 42.0), 14.5, 4, 46, 42, 0.5), (T("k10|1", -0.5), *z(2.0, 42.5), 18.0, -4, 48, 42, 0.6),
            (T("k10|1", 1.6), *z(6.5, 50.5), 14.0, 0, 46, 42, 0.5), (T("k10|2", 0.8), *z(11.6, 44.2), 14.5, 6, 46, 42, 0.5), (T("k11", 0.5), *z(12.5, 46.5), 20, 4, 52, 42, 0.7),
            (T("k11|1", 1.6), *z(18.5, 51.2), 12.5, 10, 42, 44, 0.45), (T("k11|1", 4.4), *z(11.5, 46.5), 14.5, 2, 45, 44, 0.5), (T("k11|3"), *z(9.0, 47.5), 21.0, -4, 53, 42, 0.75),
            (T("k11>", 1), *z(8.0, 47.3), 24.0, -6, 56, 42, 0.9)]
    for text, lon, lat, up, s0, d0, s1, d1, style in (
            ("Lisbonne", -9.14, 38.72, 0.5, "k4|3", -0.1, "k4|3", 1.4, "place"), ("Madrid", -3.7, 40.42, 0.5, "k4|3", 1.4, "k4|3", 3.0, "place"), ("Moscou", 37.62, 55.75, 0.5, "k4|3", 3.3, "k5", -0.1, "place"),
            ("Rome", 12.5, 41.9, 0.4, "k9|3", 0.0, "k10", 0.2, "place"), ("Amsterdam", 4.9, 52.37, 0.4, "k9|3", 0.6, "k10", 0.2, "place"), ("Hambourg", 9.99, 53.55, 0.4, "k9|3", 1.2, "k10", 0.2, "place"),
            ("joseph", 14.25, 40.85, 0.3, "k10", 0.6, "k10|1", -1.0, "medal"), ("joseph", -3.7, 40.42, 0.3, "k10|1", -1.3, "k10|1", 0.9, "medal"),
            ("louis", 4.9, 52.37, 0.3, "k10|1", 0.1, "k10|2", 0.2, "medal"), ("jerome", 9.48, 51.31, 0.3, "k10|1", 1.8, "k10|2", 0.3, "medal"),
            ("caroline", 14.25, 40.85, 0.3, "k10|2", 0.1, "k11", 0.3, "medal"), ("elisa", 11.25, 43.77, 0.3, "k10|2", 2.2, "k11", 0.4, "medal")):
        g.tag(text, *P(lon, lat), up, T(s0, d0), T(s1, d1), style)
    g.play([(T("k4|1", -0.5), T("k5", 0.1)), (T("k9", -0.6), T("k11>", 0.8))], act, keys, stills)


MARCH = [(23.0, 54.86), (23.9, 54.92), (25.28, 54.72), (28.2, 55.05), (30.2, 55.15), (31.2, 54.80), (32.05, 54.80), (33.4, 55.0), (34.3, 55.28), (35.82, 55.55), (37.2, 55.76)]
BACK = [(36.75, 55.30), (36.46, 55.02), (35.75, 55.30), (34.3, 55.05), (33.2, 54.80), (32.05, 54.55), (30.42, 54.40), (28.9, 54.35), (28.35, 54.25), (26.9, 54.30), (25.28, 54.50),
        (24.1, 54.75), (23.2, 54.72)]


def russie(stills):
    g = Set("russie", "europe", 40, 0.35, 0.34, 30)
    g.table(), g.sheet(700)
    warm, blue = lit(g, 4600, 2900, (17.6, 15.6, 1.4, 2600))
    P = lambda lon, lat: tuple(float(v) for v in g.at(lon, lat))
    at, reach = along([P(*q) for q in MARCH + BACK])
    turn = reach[len(MARCH) - 1]
    place = lambda i: reach[i]
    back = lambda i: reach[len(MARCH) + i]
    # Minard's figures for the main column, in thousands
    out_n = [(0, 422), (place(1) + 0.4, 422), (place(2), 400), (place(4), 175), (place(6), 145), (place(8), 127), (place(9), 115), (turn, 100)]
    home_n = [(turn, 100), (back(1), 96), (back(3), 55), (back(5), 37), (back(6), 20)]
    tail_n = [(back(7), 50), (back(8) - 0.1, 45), (back(8) + 0.5, 28), (back(10), 10), (back(11), 4)]
    count = lambda s, table: np.interp(s, *zip(*table))
    n = 422
    men = g.add("fr", n)
    rank = rng.permutation(n)
    u, v = rng.permutation(np.linspace(0, 1, n)), np.zeros(n)
    for k, i in enumerate(np.argsort(u)):  # an even weave of ranks
        u[i], v[i] = (k // 11) / (n // 11), ((k % 11) / 10 - 0.5) * 0.94 + rng.normal() * 0.012
    res = [int(i) for i in np.where((rank >= 180) & (rank < 216))[0]]
    joins, six = res[:30], res[30:]
    again = {i: k for k, i in enumerate([*[int(i) for i in np.where(rank < 20)[0]], *joins])}
    shuffle = rng.permutation(50)
    fate = rng.random(n)
    last = [i for i, k in again.items() if shuffle[k] < 4]  # with the six, the ten who come back
    lost = {}
    put = snowfall(g)
    ru3, ru4, ru5, ru6, ru7, ru8, ru9, ru10 = (T(f"ru{k}") for k in (3, 4, 5, 6, 7, 8, 9, 10))
    lead = [(0, 0.55), (ru3 + 0.8, 0.55), (ru4, place(2) - 0.2), (T("ru4|1"), place(3)), (T("ru4|2", 0.8), place(6)), (ru5 + 2, place(6) + 0.5), (ru6, place(8)),
            (ru7, turn - 0.5), (T("ru7|1", 1), turn + 0.1), (ru8 - 1.0, turn + 0.2), (ru8 + 4, back(2)), (ru9 - 1.5, back(4)), (ru9 + 1, back(6) + 0.2), (T("ru9|2", -0.8), back(8) - 0.30),
            (T("ru9|2", 3.2), back(8) + 0.75), (ru10 - 1.2, back(10)), (ru10 + 1.3, back(11) + 0.55), (ru10 + 99, back(11) + 0.56)]
    size = [(0, 3.5, 2.35), (ru4, 3.7, 2.3), (T("ru4|2"), 2.9, 2.0), (ru7, 2.2, 1.9), (ru8, 2.0, 1.8), (ru9, 2.3, 2.4), (ru10, 1.5, 4.6)]
    state = {"t": 0.0}

    def alive(i, s, now):
        if i in again and s > back(6) + 0.1 and now > ru9:
            return shuffle[again[i]] < count(s, tail_n)
        return rank[i] < count(s, out_n if s <= turn else home_n)

    def step(now):
        s0 = float(run(lead, now)[0])
        long, wide = run(size, now)
        moving = abs(float(run(lead, now + 0.05)[0]) - s0) > 0.002
        for i in range(n):
            s = s0 - u[i] * long
            if i in last:
                s = mix(s, s0 - 0.19 * last.index(i), float(ease((now - ru10 + 4) / 3)))
            if i in lost:
                a, b, h, when, kind = lost[i]
                if kind == "reserve" and i in joins and now > ru9 + 0.3:
                    q = float(ease((now - ru9 - 0.3) / 5.0))
                    if q >= 1:
                        del lost[i]
                    else:
                        goal = at(s)
                        g.pose(men, i, mix(a, goal[0], q), mix(b, goal[1], q), 2.2, lift=abs(math.sin(now * 7 + i)) * 0.015)
                        continue
                else:
                    fall = 0.0
                    if kind == "dead":
                        fall = float(np.clip((now - when) / 0.5, 0, 1)) ** 2
                    elif kind == "guard":  # left on the road; the winter takes them
                        fall = float(np.clip((now - (ru8 + 2 + 14 * fate[i])) / 0.6, 0, 1)) ** 2
                    g.pose(men, i, a, b, h, fall)
                    continue
            p, q = at(s), at(s + 0.08)
            d = (q - p) / (np.linalg.norm(q - p) + 1e-9)
            share = count(s, out_n) / 422 if s <= turn else 0.22
            side = v[i] * wide * (0.25 + 0.75 * share if now < ru9 else 0.30)
            x, y, h = p[0] - d[1] * side, p[1] + d[0] * side, math.atan2(-d[0], d[1])
            if not alive(i, s, now):
                if i in joins or i in six:
                    kind, k = "reserve", res.index(i)
                    spot = P(28.8, 55.55) if i in joins else P(23.45, 54.98)
                    x, y, h = spot[0] + (k % 6 - 2.5) * 0.21, spot[1] + (k % 30 // 6 - 2) * 0.21, WEST
                else:
                    kind, off = "dead" if fate[i] < 0.68 or now > ru7 else "guard", 1 + 0.6 * fate[i]
                    x, y = p[0] - d[1] * side * off, p[1] + d[0] * side * off
                lost[i] = (x, y, h + (fate[i] - 0.5) * 1.2, now, kind)
            g.pose(men, i, x, y, h, lift=abs(math.sin(now * 8 + i * 1.3)) * 0.016 * moving)
        for k, i in enumerate(six):  # six thousand who had stayed behind come in at the end
            if i in lost and now > ru10 - 1:
                a, b, h, _, _ = lost[i]
                goal = at(back(11) + 0.15 - 0.16 * k)
                q = float(ease((now - ru10 + 1) / 2.0))
                g.pose(men, i, mix(a, goal[0] + 0.15 * (-1) ** k, q), mix(b, goal[1] + 0.1, q), h)

    def act(now):
        while state["t"] < now - 1 / FPS - 1e-6:  # play every moment once, whatever is being drawn
            state["t"] = max(state["t"], ru3 - 1) + 1 / FPS
            if state["t"] < now:
                step(state["t"])
        step(now)
        state["t"] = now
        winter = float(ease((now - T("ru8|1", -0.5)) / 5))
        put(winter * (0.55 + 0.35 * float(ease((now - ru9) / 14))))
        warm.data.energy, blue.data.energy = mix(4600, 1500, winter), mix(2900, 6500, winter)

    z = lambda lon, lat, up=0.12: (*P(lon, lat), up)
    keys = [(ru3 - 1, *z(23.0, 54.8), 4.2, -38, 22, 42, 0.13), (ru3 + 2.6, *z(23.5, 54.85), 6.2, -18, 32, 42, 0.20), (T("ru3>"), *z(24.2, 54.9), 7.4, -8, 36, 42, 0.24),
            (ru4 + 3, *z(26.2, 54.9), 6.8, 4, 30, 42, 0.20), (T("ru4|1", 2), *z(29.0, 55.0), 6.4, 14, 27, 42, 0.18), (T("ru4|2", 1.5), *z(31.3, 54.85), 5.2, 22, 24, 44, 0.15),
            (ru5 + 0.4, *z(30.6, 54.9), 5.0, 8, 24, 44, 0.15), (ru6, *z(27.6, 54.95), 5.6, -32, 22, 44, 0.16),
            (ru7 - 0.5, *z(36.2, 55.65), 4.8, -50, 20, 44, 0.14), (T("ru7|1", 1), *z(36.8, 55.72), 4.2, -60, 19, 44, 0.13),
            (ru8 - 0.5, *z(36.4, 55.3), 4.6, 44, 22, 44, 0.14), (ru8 + 4, *z(35.4, 55.1), 4.4, 36, 20, 44, 0.13), (T("ru8>", 0.5), *z(33.4, 54.85), 4.0, 26, 19, 46, 0.12),
            (T("ru9|2", -0.6), *z(28.5, 54.25), 3.6, 20, 24, 46, 0.16), (T("ru9>", 0.6), *z(28.2, 54.22), 4.0, 6, 28, 46, 0.18),
            (ru10 - 0.3, *at(back(10) + 0.3), 0.12, 4.2, 18, 26, 46, 0.18), (ru10 + 2.0, *at(back(11) - 0.05), 0.14, 3.1, 26, 22, 48, 0.15), (ru10 + 9, *at(back(11) - 0.02), 0.14, 2.5, 34, 19, 48, 0.13)]
    for text, lon, lat, up, s0, d0, s1, d1, style in (
            ("422 000", 23.9, 55.05, 0.9, "ru3|1", 0.0, "ru4", 1.0, "count"), ("145 000", 31.6, 54.95, 0.8, "ru4|3", 0.0, "ru5", 1.0, "count"),
            ("Smolensk", 32.05, 54.78, 0.45, "ru4|2", 0.2, "ru5", 0.6, "place"), ("100 000", 36.9, 55.85, 0.7, "ru7", 0.8, "ru7|1", 0.8, "count"),
            ("Bérézina", 28.35, 54.25, 0.45, "ru9|2", 0.0, "ru9>", 0.3, "place"), ("10 000", 24.05, 54.86, 0.62, "ru10|1", -0.1, "ru11", -0.2, "count")):
        g.tag(text, *P(lon, lat), up, T(s0, d0), T(s1, d1), style)
    g.play([(ru3 - 0.6, ru6 + 0.4), (ru7 - 0.4, T("ru7|1", 0.9)), (ru8 - 0.4, T("ru8>", 0.8)), (T("ru9|2", -0.5), T("ru11", 0.3))], act, keys, stills)


def retour(stills):
    g = Set("retour", "europe", 40, 0.45, 0.46)
    g.table(), g.sheet(700), lit(g, 4400, 2800, (-17.2, 11.5, 1.5, 3000))
    P = lambda lon, lat: tuple(float(v) for v in g.at(lon, lat))
    at, reach = along([P(*q) for q in ((7.07, 43.62), (6.2, 44.1), (5.75, 45.0), (4.95, 45.8), (4.6, 46.8), (3.6, 47.8), (2.65, 48.62))])
    first, more = g.add("garde", 1), g.add("fr", 34)
    start, end = T("l10", 0.6), T("l10|2", 0.8)

    def act(now):
        s = reach[-1] * float(ease((now - start) / (end - start)))
        p, d = at(s), at(min(s + 0.1, reach[-1])) - at(min(s, reach[-1] - 0.1))
        d = d / (np.linalg.norm(d) + 1e-9)
        h = math.atan2(-d[0], d[1])
        hop = abs(math.sin(now * 8)) * 0.02 * (start < now < end)
        g.pose(first, 0, *p, h, lift=hop)
        for i in range(34):
            joins = reach[2] + (reach[-2] - reach[2]) * i / 34
            spot = at(joins)
            e = at(joins + 0.1) - spot
            e /= np.linalg.norm(e)
            row, col = divmod(i, 5)
            behind = s - 0.32 - row * 0.26
            home = spot + np.array([-e[1], e[0]]) * (0.55 + 0.1 * (i % 3)) * (1 if i % 2 else -1)
            if behind < joins:
                g.pose(more, i, *home, h + 2.8)
            else:
                k = float(ease((behind - joins) / 0.5))
                to = at(behind) + np.array([-d[1], d[0]]) * (col - 2) * 0.25
                g.pose(more, i, *(home * (1 - k) + to * k), h, lift=hop)

    z = lambda lon, lat, up=0.25: (*P(lon, lat), up)
    keys = [(T("l7", -1), *z(7.3, 43.75), 7.0, 30, 26, 44, 0.24), (T("l7|1"), *z(7.10, 43.63, 0.26), 2.6, 14, 14, 50, 0.085), (T("l8"), *z(7.07, 43.62, 0.28), 2.0, 4, 11, 52, 0.07),
            (T("l10", -0.6), *z(5.9, 44.9), 5.0, 24, 30, 44, 0.18), (T("l10|1", 0.4), *z(4.6, 46.6), 6.4, 12, 34, 44, 0.22), (T("l10>", 0.6), *z(2.7, 48.5), 5.2, -6, 28, 46, 0.17)]
    for text, lon, lat, up, s0, d0, s1, d1, style in (
            ("1 000", 7.07, 43.62, 0.80, "l7|1", 0.3, "l8", 0.2, "count"), ("Grenoble", 5.72, 45.19, 0.3, "l10", 0.4, "l10|1", 1.5, "place"),
            ("Paris, 20 mars", 2.35, 48.86, 0.55, "l10|1", 1.2, "l11", 0, "place")):
        g.tag(text, *P(lon, lat), up, T(s0, d0), T(s1, d1), style)
    g.play([(T("l7", -0.6), T("l8", 0.4)), (T("l10", -0.4), T("l11", 0.4))], act, keys, stills)


def trois_mille(stills):
    g = Set("trois_mille", "europe", 40, 0.0, 1.0, 30)
    g.table(0.04)
    g.room(0.10, 120)
    kinds = ["fr", "fr", "fr", "russe", "russe", "autrichien", "prussien", "anglais", "allie", "capote"]
    cols, rows, side = 60, 50, 1.05
    per = {k: [] for k in kinds}
    for i in range(cols * rows):
        per[kinds[int(rng.integers(0, len(kinds)))]].append(i)
    for k, spots in per.items():
        unit = g.add(k, len(spots))
        for j, i in enumerate(spots):
            r, c = divmod(i, cols)
            g.pose(unit, j, (c - (cols - 1) / 2) * side + rng.normal() * 0.05, (r - 3) * side + rng.normal() * 0.05, SOUTH, z=-0.30)
    key = g.lamp((-9, -8, 12), (0, 6, 0), 5200, 2.2, (1.0, 0.70, 0.42))
    rim = g.lamp((14, 42, 20), (0, 18, 0), 42000, 12, (0.46, 0.62, 1.0))
    far = g.lamp((-26, 30, 22), (-4, 20, 0), 36000, 9, (1.0, 0.74, 0.48))
    g9, g10, g11, g12, end = T("g9"), T("g10"), T("g11"), T("g12"), T("g12>", 3.0)

    def act(now):
        up = float(ease((now - g11 + 1.5) / 5))
        out = 1 - 0.75 * float(ease((now - T("g12|2", 0.5)) / 4))
        rim.data.energy, far.data.energy = (3000 + 60000 * up) * out, (800 + 52000 * up) * out
        key.data.energy = 5200 * (0.75 + 0.25 * up)

    keys = [(g9 - 1, 0.5, -3.1, 0.35, 2.1, 12, 8, 60, 0.09), (g10, 0.6, -3.0, 0.40, 3.0, 16, 9, 56, 0.11), (T("g10|2"), 0.4, -1.5, 0.45, 5.2, 12, 12, 50, 0.17),
            (g11, 0.2, 1.0, 0.45, 10.0, 6, 16, 44, 0.36), (T("g11>", 1.2), 0.0, 12.0, 0.3, 34.0, 0, 27, 38, 1.4), (g12 + 2, 0.0, 15.0, 0.3, 39.0, -4, 29, 38, 1.6),
            (T("g12|2", -0.4), 1.2, 4.0, 0.4, 14.0, -10, 17, 44, 0.5), (T("g12|2", 2.2), 2.62, -3.15, 0.46, 2.7, -8, 8, 60, 0.10), (end + 1, 2.62, -3.15, 0.50, 2.1, -4, 7, 60, 0.08)]
    g.play([(g9 - 0.5, end + 0.6)], act, keys, stills)
