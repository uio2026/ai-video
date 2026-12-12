"""Tug and construction choreography for the final eight shots."""

from math import cos, pi, sin

import numpy as np

from frontier import facets
from yard import O, X, Y, Z, turn, unit, v


def assemble(t, i, u, ease, part, tug, line, point, weld):
    blue = v(0.23, 1.1, 3.5)
    gold = v(4.2, 1.39, 0.19)
    if i < 16:
        spin = 0.113 * (t - 81.5)
        core = turn(Z, spin)
        power = ease((t - 81.6) * 0.86)
        part(12, O, core, power)
        for j in range(16):
            r = turn(Z, spin + pi * j / 8)
            for z in (-100, -50, 0, 50, 100):
                part(11, r @ v(0, 34, z), r, power)
            for k in range(8):
                z = (k - 3.5) * 25
                style = 3 if j % 4 == 2 else (j + k) % 3
                dock = 72.3 + k * 0.69 + 1.8 * cos(j * 1.7 + 0.64 * k) + 0.45 * sin(j * 2.9)
                if j == 0 and k == 4:
                    dock = 81.56
                age = t - dock
                lift = ease(-age / 4.98)
                if j == 0 and k == 4:
                    lift = ease(-age / 4.35) * 0.59
                p = r @ v(0, 32 + lift * (52 + 9 * sin(7 * j + k)), z)
                m = r @ turn(Z, lift * 0.71) @ turn(Y, 0.35 * lift)
                part(
                    7 + style,
                    p,
                    m,
                    ease((t - 81.6 - abs(z) * 0.017) * 2),
                    0.5 * np.exp(-abs(age) * 6),
                )
                if age < 3.5 and style != 3:
                    for s in (-1, 1):
                        a = p + m @ v(0, 1.94, 8 * s)
                        q = a + m @ v(0, 4 + max(0, age) ** 2 * 9, s * 1.2)
                        tug(q, m[:, 2] * s, 0.39, 0.78, 0, m[:, 1])
                        if age < 0.38:
                            for w in (-1, 1):
                                line(q, a + w * m[:, 0] * 3, 0.078, blue * (1 - ease(age / 0.38)))
                if 0 <= age < 1.12 and (i == 12 or dock > 81):
                    for s in [-1, 1]:
                        weld(p + m @ v(s * 6.25, 1.64, 10 - age * 16), m, age, 32 * k + j * 2 + s + 1)
        if i == 14:
            for j in range(14):
                z = -76 + 12 * j - 6 * (t - 84)
                p = core @ v(4 * sin(j * 2.5), -16 + 3 * cos(j), z)
                tug(p, -Z, 0.155, 0.81, 0.36 * sin(j), core[:, 1])
        else:
            for j in range(23):
                a = 0.24 * t + 2.4 * j
                p = v(48 * cos(a), 48 * sin(a), j * 9 - 103)
                tug(p, v(-sin(a), cos(a), 0), 0.34 + 0.12 * cos(j), 1.55, 0.24)
        return
    # A wave of triangular mirrors falls into formation from south to north.
    rotation = turn(Y, (t - 105) * 0.089) @ turn(Z, 0.34 + 0.019 * (t - 96))
    for j, (p, m, n) in enumerate(facets()):
        dock = 105.2 + n[1] * 6.28 + sin(j * 19.17) * 0.92
        age = t - dock
        lift = ease(-age / 5.4)
        axis = rotation @ n
        center = rotation @ p + axis * (lift * (51 + 16 * sin(j)))
        r = rotation @ m @ turn(X, lift * 1.32) @ turn(Z, lift * 0.54)
        charge = ease((t - 111.38 - 1.85 * n[1] - 0.7 * n[2]) * 2.05)
        part(13, center, r, charge, np.exp(-abs(age) * 5) * 0.68)
        if 0 < age < 1.0:
            point(center + r @ v(0.84, 0, 0.08), 5.8 * (1.0 - age), gold)
        if 0.001 < charge < 1:
            point(center + r @ v(0.84, 0, 0.08), 4 * sin(pi * charge), blue * 2)
        if j % 5 == 0 and age < 4:
            q = center + axis * (7 + max(0, age) ** 2 * 4)
            tug(q, unit(r[:, 0]), 0.66, 1.1, 0, axis)
            if age < 0.3:
                for a in [0, 2 * pi / 3, 4 * pi / 3]:
                    line(
                        q,
                        center + r @ v(0.82 * cos(a), 0.82 * sin(a), 0.04),
                        0.087,
                        blue * (1 - ease(age / 0.3)),
                    )
    # The charged collectors converge on two polar relays and send out light.
    if t > 112:
        for sign in (-1, 1):
            pole = rotation @ Y * sign
            hub = pole * 133
            power = ease((t - 112.32) / 1.18)
            for j in range(14):
                a = 2 * pi * j / 14
                spoke = rotation @ v(cos(a), 0, sin(a))
                p = pole * 91 + spoke * 59
                line(p, p + (hub - p) * power, 0.66, blue * 0.47)
            point(hub, 17 * power, blue * 3)
            if t > 113.5:
                duration = t - 113.5
                length = 565 * ease(duration / 1.79)
                target = hub + pole * length
                line(hub, target, 1.62, blue * 2.2)
                line(hub, target, 6.33, blue * 0.34)
                line(hub, target, 18.6, blue * 0.052)
                for j in range(24):
                    a = j * 2.4
                    d = (duration * 94 + 9 * j) % 226
                    if d < length:
                        p = hub + pole * d + rotation @ v(cos(a), 0, sin(a)) * (4 + d * 0.073)
                        line(p, p - pole * 9, 0.38, blue * 0.66)
    # Curved prominences anchored to the photosphere.
    for j in range(18):
        rr = turn(Y, j * 2.4 + 0.038 * t) @ turn(X, sin(j * 43) * 1.15)
        height = 3.5 + 10 * (0.5 + 0.5 * sin(t * 0.92 + j)) ** 2
        p = rr @ v(-8, 0, 40.7)
        for k in range(1, 41):
            a = pi * k / 40
            q = rr @ v(
                -8 * cos(a),
                0.83 * sin(3 * a + j),
                40.7 + height * sin(a) + 0.21 * sin(23 * a + t * 7),
            )
            line(p, q, 0.17 + 0.08 * cos(11 * a), gold * 0.65)
            line(p, q, 0.83, gold * 0.074)
            p = q
