"""Camera, orbital assembly, fleet paths and light cues. Times in 90 bpm beats."""

import math
from math import cos, pi, sin

import numpy as np

from assembly import assemble
from frontier import SHOTS as NEW_SHOTS
from frontier import TIMES
from yard import O, X, Y, Z, frame, turn, unit, v

BRIDGE = 16 / 1.5
DURATION = 64 + BRIDGE
FPS = 24
CUTS = [0, 12, 22, 32, 40, 48, 56, 64, 72, 80, 96]
N = 48
TAU = 2 * pi


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    return a + (b - a) * t


# eye, final eye, aim, final aim, vertical field, roll, final roll,
# planet screen offset and angular radius (in half heights), sun, shadow extent
SHOTS = [
    (
        (-68, 120, 158),
        (8, 103, 140),
        (10, 30, 0),
        (17, 35, 0),
        54,
        -0.35,
        -0.14,
        (-0.45, -3.64, 3.77),
        (1.36, 0.49),
        150,
    ),
    (
        (-58, 117, 19),
        (23, 112, 15),
        (-6, 103, 1),
        (62, 85, 0),
        54,
        0.21,
        -0.27,
        (0.6, -4, 4.21),
        (-1.29, 0.68),
        58,
    ),
    (
        (220, -130, 325),
        (108, -33, 305),
        (8, 0, 0),
        (-6, -1, 0),
        48,
        -0.32,
        0.11,
        (2.25, 0.79, 1.54),
        (1.17, -0.52),
        190,
    ),
    (
        (-26, 86, 45),
        (21, 90, 36),
        (0, 113, 0),
        (0, 101, 0),
        47,
        -0.41,
        0.04,
        (-2.8, -0.13, 2.62),
        (-1.45, 0.62),
        54,
    ),
    (
        (-15, 111, 23),
        (15, 108, 20),
        (0, 104, 2),
        (0, 100, 3),
        49,
        0.12,
        -0.18,
        (2.7, -1.65, 2.53),
        (1.14, 0.84),
        38,
    ),
    (
        (-53, 73, 13),
        (26, 69, 8),
        (9, 98, 0),
        (64, 74, 0),
        59,
        -0.57,
        0.24,
        (0.4, -3.9, 3.84),
        (-1.55, -0.08),
        80,
    ),
    (
        (188, 81, 90),
        (128, 40, 176),
        (17, 0, 0),
        (4, 0, 0),
        53,
        0.58,
        0.16,
        (-2.3, -1.05, 1.72),
        (-1.39, 0.57),
        146,
    ),
    (
        (19, -39, 271),
        (-18, 0, 224),
        (0, 0, 0),
        (0, 0, 0),
        51,
        0.11,
        -0.11,
        (-2.78, -1.06, 1.87),
        (-1.55, 0.62),
        150,
    ),
    (
        (-19, -29, 152),
        (6, 2, 1),
        (0, 0, 0),
        (8, 3, -30),
        61,
        -0.21,
        0.48,
        (2, -1, 1.1),
        (1.58, 0.63),
        150,
    ),
    (
        (23, -12, 161),
        (-124, 44, 352),
        (0, 0, 0),
        (112, 0, 0),
        48,
        0.25,
        -0.09,
        (1.99, 0.33, 1.42),
        (1.39, 0.67),
        156,
    ),
    (
        (-46, -17, 54),
        (-79, 30, 47),
        (0, 0, 18),
        (0, 4, 16),
        58,
        -0.28,
        0.23,
        (2.76, -0.85, 2.51),
        (-1.35, 0.47),
        85,
    ),
    (
        (76, -24, 88),
        (26, 24, 213),
        (1, 1, 0),
        (-6, 0, 0),
        53,
        0.29,
        -0.24,
        (2.66, 0.95, 1.72),
        (-1.23, 0.53),
        160,
    ),
]


SHOTS.extend(NEW_SHOTS)


def camera(i, u):
    a, b, c, d, fov, r, s, world, sun, extent = SHOTS[i]
    eye = mix(v(*a), v(*b), u)
    focus = mix(v(*c), v(*d), u)
    basis = frame(eye - focus) @ turn(Z, mix(r, s, u))
    k = math.tan(fov * pi / 360)
    if i == 14:
        spin = turn(Z, 0.113 * (84 + u * 6 - 81.5))
        eye, focus, basis = spin @ eye, spin @ focus, spin @ basis
    return eye, focus, basis, k, extent


def settings(t):
    if t >= TIMES[0]:
        j = min(len(TIMES) - 2, np.searchsorted(TIMES, t, side="right") - 1)
        return view(12 + j, (t - TIMES[j]) / (TIMES[j + 1] - TIMES[j]))
    if 32 <= t < 32 + BRIDGE:
        step = (t - 32) * 1.5 / 8
        i = 10 + int(step)
        u = step % 1
    else:
        return standard_shot(t if t < 32 else t - BRIDGE)
    return view(i, u)


def standard_shot(t):
    beat = t * 1.5
    i = min(len(SHOTS) - 1, max(0, np.searchsorted(CUTS, beat, side="right") - 1))
    u = (beat - CUTS[i]) / (CUTS[i + 1] - CUTS[i])
    return view(i, u)


def view(i, u):
    eye, focus, basis, k, extent = camera(i, u)
    anchor = camera(i, 0.5)[2]
    (x, y, r), (sx, sy) = SHOTS[i][-3:-1]
    # Place the planet by its nearest limb and its apparent size.
    d = math.hypot(x, y)
    radius = math.atan(r * k)
    offset = radius + math.atan((d - r) * k)
    planet = anchor @ v(x / d * sin(offset), y / d * sin(offset), -cos(offset))
    sun = anchor @ unit(v(sx * k, sy * k, -1))
    key = unit(sun + 0.86 * anchor[:, 0] * np.sign(sx) + 0.54 * anchor[:, 1] + 0.58 * anchor[:, 2])
    return i, u, eye, focus, basis, k, extent, planet, sin(radius), sun, key


def layout(t, i, u):
    items = {j: [] for j in range(14)}
    lights = []
    beams = []

    def part(kind, p, r, hot=0, flash=0):
        items[kind].append([*r.T.flatten(), *p, hot, flash])

    def point(p, r, c):
        lights.append([*p, r, *c])

    def line(p, q, r, c):
        beams.append([*p, *q, r, *c])

    ice = v(0.16, 1.36, 3.62)
    fire = v(5, 1.58, 0.29)

    def tug(p, d, size, tail=1, bank=0, up=Y):
        r = frame(d, up) @ turn(Z, bank) * size
        part(4, p, r)
        if tail:
            for x in [-1.54, 0, 1.54]:
                a = p + r @ v(x, 0, -3.76)
                point(a, size * 1.27, ice * 2)
                line(a, a - r[:, 2] * tail * 3, size * 0.58, ice * 1.4)
                line(a, a - r[:, 2] * tail * 11, size * 0.38, ice * 0.26)

    def weld(p, r, age, seed):
        if age < 0 or age > 1.1:
            return
        rng = np.random.default_rng(seed)
        point(p, 3.7 * math.exp(-4 * age) + 0.24, fire * 4)
        for j in range(71):
            vel = r @ unit(rng.normal(size=3)) * rng.uniform(1, 10)
            life = rng.uniform(0.26, 1.1)
            if age < life:
                h = p + vel * age
                line(h, h - vel * min(0.052, age), 0.055, fire * (1 - age / life) * 3.2)

    if i >= 12:
        assemble(t, i, u, ease, part, tug, line, point, weld)
        return items, lights, beams
    if i >= 10:
        stage = (i - 10) + u
        for j in range(13):
            if j == 0:
                pivot = O
                a = 1.0
            else:
                alpha = j * 2.4 + 1.23
                rad = 130 + 19 * (j % 4)
                pivot = v(rad * cos(alpha), rad * sin(alpha), -65 - 12 * (j % 6))
                a = 0.53
            base = turn(Z, 0.145 * stage + 0.7 * j) @ turn(Y, 0.31 * sin(j * 4))
            charge = ease((stage - 1.45 - j * 0.015) * 5.0)
            part(6, pivot, base * a, charge)
            for k in range(16):
                theta = k * TAU / 16
                r = base @ turn(Z, theta)
                opening = ease((stage - 0.16 * (1 + cos(2 * theta)) - 0.04 * j + 0.08) / 0.84)
                tilt = 1.40 - opening * 1.21
                hinge = pivot + r @ v(0, 9 * a, 0)
                leaf = r @ turn(X, tilt)
                part(
                    5, hinge, leaf @ np.diag([0.46 + 0.54 * opening, 1.0, 1.0]) * a, 0, charge * 0.32
                )
                tip = hinge + leaf @ v(0, 51 * a, -5 * a)
                if j == 0 and k % 2 == 0:
                    tug(tip + leaf[:, 1] * 3, leaf[:, 0], 0.45, 0.81, theta)
                if charge:
                    line(tip, pivot + base[:, 2] * 22 * a, 0.16 * a * charge, fire * 0.63)
            tip = pivot + base[:, 2] * 22 * a
            if charge:
                point(tip, 16 * a * charge, fire * 2.0)
                line(tip, tip + base[:, 2] * 610, 1.26 * a * charge, fire * 1.6)
                line(tip, tip + base[:, 2] * 610, 3.8 * a * charge, fire * 0.14)
        return items, lights, beams
    rng = np.random.default_rng(721)
    for j in range(-24, 24):
        theta = j * TAU / N
        rot = turn(Z, -theta)
        axis = rot[:, 1]
        town = j % 4 == 2
        style = 2 if town else j % 2
        radius = 100
        shift = O
        twist = 0
        hot = 0
        age = 99
        if i == 0:
            radius += max(0, abs(j + 2) - 12 - u * 5) ** 1.18 * 7
            if not -19 <= j <= 15:
                continue
            twist = 0.015 * (radius - 100)
        if i == 1:
            age = (u * 9 - j - 1) * 0.78
            radius += 22 * ease(-age / 2.9)
            twist = (radius - 100) * 0.027
        if i == 2:
            age = (u - 0.39 - 0.37 * rng.random() - 0.21 * cos(theta * 3)) * 6
            if abs(j) <= 2:
                age = min(age, -1.65 + 0.22 * abs(j))
            radius += rng.uniform(44, 122) * ease(-age / 4.35)
            twist = (radius - 100) * 0.011
            shift = Z * rng.uniform(-0.51, 0.51) * (radius - 100)
            rot = turn(Z, 0.003 * (radius - 100)) @ rot
            axis = rot[:, 1]
        if i == 3 and abs(j) <= 2:
            age = (u - 0.70 + 0.19 * abs(j)) * 5
            radius += 34 * ease(-age / 2.9)
            twist = (radius - 100) * 0.025
        if i == 4 and j == 0:
            age = (u - 0.61) * 5
            radius += 19 * ease(-age / 3.25)
            shift = Z * (radius - 100) * 0.41
        if 5 <= i <= 8:
            hot = ease((t - 32 - abs(j) * 0.22) * 3)
        if i == 9:
            hot = 1
        p = axis * radius + shift
        r = rot @ turn(Y, twist)
        flash = math.exp(-abs(age) * 6)
        part(style, p, r, hot, flash)
        if age < 1.1:
            for s in [-1, 1]:
                for h in [-1, 1]:
                    weld(
                        p + r @ v(s * 6.36, -2.2 + min(1, age * 1.55) * 5, h * 6.63),
                        r,
                        age,
                        1000 + j * 4 + s + 2 * h,
                    )
        if i in (1, 2, 3, 4) and age < 6.5 and (i != 1 or -7 < j < 14):
            for s in [-1, 1]:
                a = p + r @ v(s * 3.68, 4.6, 1.8)
                h = 9 if town else 3
                q = a + r @ v(s * (0.6 + max(age, 0) ** 2 * 4), h + 2 + max(age, 0) ** 2 * 6, 0.8)
                tug(q, r[:, 2], 0.48, 0.4, -s * 0.2, axis)
                if age < 0.25:
                    for k in [-1, 1]:
                        line(
                            q - r[:, 1] * 0.25,
                            a + r[:, 2] * k * 1.7,
                            0.053,
                            ice * (0.76 - ease(age * 4) * 0.76),
                        )
        if town:
            point(p + r @ v(0, 17, 0), 0.57, v(4, 0.07, 0.02) * (0.64 + 0.35 * cos(5 * t + j)))
        for s in [-1, 1]:
            a = max(0, t - 32) if i < 9 else t - 48
            ang = s * (0.037 * a + 0.0045 * a * a) if i >= 5 else 0.013 * s * t
            rr = turn(Z, ang - theta)
            h = 4 + ease(a * 0.21) * 10 if i >= 5 else 4
            part(3, rr @ v(0, 87, s * h), rr, hot)
    # Ship convoys and work lights
    if i == 0:
        for j in range(7):
            p = mix(v(-65, 93, 116), v(52, 50, -21), u) + v(5 * j, 2.2 * j, (-1) ** j * 3 * j)
            tug(p, v(106, -39, -137), 1.56 if not j else 0.72, 1.9, 0.24)
    if i in (0, 1, 2, 3, 5, 6, 7, 9):
        for j in range(38):
            a = j * 2.4 + 0.13 * t
            r = turn(Z, -a)
            rad = 113 + (j * 7 % 23)
            z = 12 + 11 * sin(j * 17)
            p = r @ v(0, rad, z)
            tug(p, r[:, 0], 0.23 * (1 + j % 3 * 0.44), 1.45, 0.24, r[:, 1])
    if i in (7, 8, 9):
        for j in range(21):
            x = 11 * ((j + 2) % 5 - 2)
            y = (j // 5 - 2) * 9
            if i == 8:
                p = v(x, y, (abs(x) + abs(y)) * 1.09 + 93 - 159 * u)
                if p[2] < 0:
                    continue
                tug(p, v(-x * 0.007, -y * 0.007, -1), 1.23, 2.85, 0.21)
            elif i == 7:
                p = v(x, y, 231 + abs(x) * 2.2 + abs(y) * 2.1 - 142 * u)
                tug(p, -Z, 1.23, 2.25, 0.21)
            else:
                d = v(-0.76 + 0.04 * (j % 4), 0.17 + 0.04 * (j % 6), 1)
                z = 308 * u - abs(x) * 2 - abs(y) * 2.6
                if z > 0:
                    p = v(x, y, 0) + z * d
                    tug(p, d, 1.46, 3.5, -0.34)
                    line(p, p - d * min(z, 78), 0.34, ice * 0.41)
    return items, lights, beams
