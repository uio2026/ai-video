"""The Orison cylinder and the stellar swarm. Each sequence uses its own scale."""

from functools import lru_cache
from math import cos, pi, sin, sqrt

import numpy as np
from scipy.spatial import ConvexHull

from yard import A, B, E, G, H, I, L, O, W, Z, turn, unit, v

TIMES = (72, 78, 84, 90, 96, 102, 108, 114, 120)
SHOTS = [
    (
        (173, 97, 193),
        (183, 22, 98),
        (0, 8, 0),
        (0, 0, 7),
        47,
        0.29,
        -0.08,
        (2.44, -0.65, 1.85),
        (-1.48, 0.6),
        163,
    ),
    (
        (-32, 67, 56),
        (28, 57, 18),
        (0, 45, 15),
        (0, 31, 13),
        53,
        -0.27,
        0.23,
        (-2.5, -0.87, 2.26),
        (1.54, 0.38),
        64,
    ),
    (
        (0, -27, 74),
        (0, -23, -55),
        (2, -21, 32),
        (4, -6, -100),
        72,
        -0.18,
        0.23,
        (0, 3, 1.5),
        (1.9, 0.76),
        80,
    ),
    (
        (84, 33, 147),
        (211, 64, 178),
        (0, 0, 47),
        (0, 0, -2),
        48,
        -0.38,
        0.08,
        (-2.47, -1.23, 2.05),
        (1.29, 0.38),
        148,
    ),
    (
        (-52, 0, 65),
        (36, 27, 81),
        (16, 17, 0),
        (-9, 0, -10),
        68,
        -0.42,
        0.15,
        (0, 4, 1),
        (-1.4, 0.5),
        154,
    ),
    (
        (-49, 49, 183),
        (51, 16, 153),
        (7, 13, 93),
        (-16, -11, 86),
        56,
        -0.47,
        0.33,
        (0, 4, 1),
        (-1.4, 0.5),
        110,
    ),
    (
        (113, -59, 219),
        (25, 50, 285),
        (3, -6, 0),
        (0, 0, 0),
        56,
        0.18,
        -0.24,
        (0, 4, 1),
        (-1.4, 0.5),
        200,
    ),
    (
        (25, 50, 285),
        (-131, 41, 367),
        (0, 0, 0),
        (182, 0, 50),
        47,
        -0.24,
        0.04,
        (0, 4, 1),
        (-1.4, 0.5),
        240,
    ),
]


def district(k, style):
    # The inside of the hull is the ground. Towers grow toward the axis.
    box = k.box
    if style != 3:
        box(O, (12.59, 1.47, 24.91), I, 0.31)
        box((0, -0.74, 0), (12.61, 0.074, 25.02), 10)
        for a in [-1, 1]:
            box((a * 2.95, 0.93, 0), (5.53, 0.66, 21.6), W, 0.24)
            box((a * 2.95, 1.29, 0), (4.13, 0.08, 20.7), B)
            for b in range(-4, 5):
                box((a * 2.95, 1.41, b * 2.24), (3.81, 0.25, 2.08), G if b % 3 == 1 else H, 0.083)
            box((a * 5.34, 1.32, 0), (0.13, 0.06, 19.77), E)
        rand = k.rng.uniform
        for _ in range(52):
            side = k.rng.choice([-1, 1])
            x = side * rand(2.55, 5.94)
            z = rand(-11.97, 11.97)
            width = rand(0.16, 0.82)
            h = rand(0.23, 1.28) + rand(0, 5) ** 2 * 0.17 * (0.6 + 0.4 * cos(z * 0.4))
            if style == 2:
                h *= 0.46
            box((x, -0.74 - h / 2, z), (width, h, width * 1.06), H if rand() < 0.72 else W)
            box((x, -0.79 - h, z), (width * 1.08, 0.11, width * 1.13), W)
            if h > 2.11:
                box((x, -h - 1.12, z), (0.05, 0.93, 0.05), G)
                box((x, -h - 1.61, z), (0.077, 0.07, 0.077), A)
                for s in (-1, 1):
                    box((x + width * 0.47 * s, -0.74 - h / 2, z + width * 0.52), (0.071, h, 0.082), W)
        for side in [-1, 1]:
            for lane in [3.08, 5.04]:
                box((lane * side, -0.789, 0), (0.16, 0.026, 25), I)
                box((lane * side, -0.808, 0), (0.015, 0.01, 25), A)
            for j in range(5):
                box((side * 4.31, -0.786, (j - 2) * 5), (3.71, 0.036, 0.12), W)
        if style == 1:
            for j in [-1, 1]:
                k.beam((3 * j, -0.86, 0), (2 * j, -2.15, 0), 0.16, W)
                k.beam((2 * j, -2.15, 0), (0, -2.15, 0), 0.16, G)
                k.beam((2 * j, -2.25, 0), (0, -2.25, 0), 0.041, L)
    else:
        for s in [-1, 1]:
            box((0, 0, s * 6), (12.65, 0.17, 0.23), W)
            box((s * 2.1, 0, 0), (0.24, 0.44, 25), I)
        for j in range(-4, 5):
            box((0, 0, j * 2.66), (12.65, 0.09, 0.09), G)
    for s in [-1, 1]:
        box((s * 6.01, 0.51, 0), (0.58, 1.92, 25), W, 0.16)
        box((s * 6.01, 1.49, 0), (0.21, 0.09, 24.35), A)
        box((0, 0.45, s * 11.78), (12.96, 2.28, 1.31), I, 0.23)
        box((0, 1.63, s * 11.9), (12.98, 0.15, 0.27), G)
        for x in [-4, 0, 4]:
            box((x, 1.76, s * 11.71), (1.41, 0.55, 0.91), W, 0.11)
            box((x, 2.06, s * 11.71), (0.91, 0.07, 0.36), E)


def collar(k):
    for a in [-1, 1]:
        k.box((0, a * 1.6, 0), (13.75, 0.73, 3.65), W, 0.18)
        k.box((0, a * 1.54, 0), (13.73, 0.32, 3.82), A)
        k.box((0, 0, a * 1.58), (13.62, 2.5, 0.22), H)
    for n in range(8):
        x = -6.8 + 1.7 * n
        k.beam((x, 1.31 * (-1) ** n, 1.82), (x + 1.7, -1.31 * (-1) ** n, 1.82), 0.23, G)
    k.box((0, 0, 0), (3.5, 4.61, 4.46), I, 0.32)
    k.box((0, 0, 0), (1.47, 4.85, 4.73), E, 0.11)


def axle(k):
    k.tube(O, 0.74, 203, 11, 24)
    for z in range(-90, 91, 15):
        k.tube(v(0, 0, z), 1.26, 0.76, G, 18)
    for s in [-1, 1]:
        for z, r, h, m in [
            (99, 7, 5, I),
            (102, 6, 6, W),
            (105, 5, 2, G),
            (106, 3.75, 2, H),
            (107, 2.1, 1, E),
            (108, 1.2, 3, G),
        ]:
            k.tube(v(0, 0, s * z), r, h, m, 32)
        for j in range(16):
            a = turn(Z, j * pi / 8)
            k.beam(a @ v(0, 5, 104 * s), a @ v(0, 33, 100 * s), 0.62, W)
            k.beam(a @ v(0, 5, 104.4 * s), a @ v(0, 33, 100.4 * s), 0.16, E)
            k.beam(a @ v(0, 7, 97 * s), a @ v(0, 27, 101 * s), 0.32, G)


def prism(k):
    # Unit equilateral mirror in XY. Each orbital instance maps it to its
    # own geodesic triangle using an affine transform and exact corner positions.
    pts = [v(cos(a), sin(a), 0) for a in [0, 2 * pi / 3, 4 * pi / 3]]
    for j, p in enumerate(pts):
        q = pts[(j + 1) % 3]
        for a, b, z, m in [(0.99, 0.79, 0, B), (0.79, 0.43, 0.018, 12), (0.43, 0.33, 0, G)]:
            for s in [-1, 1]:
                k.face(
                    [p * a + Z * z * s, q * a + Z * z * s, q * b + Z * z * s, p * b + Z * z * s],
                    m,
                    0.94,
                    Z * s,
                )
        for f, r, z, m in [
            (0.98, 0.019, 0.01, W),
            (0.94, 0.011, 0.023, A),
            (0.82, 0.022, 0.024, G),
            (0.37, 0.025, 0.023, I),
            (0.34, 0.012, 0.034, E),
        ]:
            k.beam(p * f + Z * z, q * f + Z * z, r, m)
        k.beam(p * 0.37, p * 0.94, 0.046, I)
        k.beam(p * 0.38 + Z * 0.032, p * 0.84 + Z * 0.032, 0.014, E)
        k.tube(0.84 * p, 0.073, 0.092, I, 8)
        k.tube(0.84 * p + Z * 0.056, 0.04, 0.036, E, 8)
        for w in (0.48, 0.58, 0.68, 0.78):
            k.beam(p * w + Z * 0.023, q * w + Z * 0.023, 0.006, G)


def model(k, j):
    if j < 11:
        district(k, j - 7)
    elif j == 11:
        collar(k)
    elif j == 12:
        axle(k)
    else:
        prism(k)


@lru_cache(None)
def facets():
    phi = (1 + sqrt(5)) / 2
    points = np.array(
        [unit(np.roll(v(0, a, b * phi), j)) for j in range(3) for a in [-1, 1] for b in [-1, 1]]
    )
    faces = list(points[ConvexHull(points).simplices])
    for _ in range(2):
        pieces = []
        for a, b, c in faces:
            d, e, f = unit(a + b), unit(b + c), unit(c + a)
            pieces.extend([(a, d, f), (b, e, d), (c, f, e), (d, e, f)])
        faces = pieces
    out = []
    for a, b, c in faces:
        mid = (a + b + c) / 3
        x = a - mid
        y = (b - c) / sqrt(3)
        if np.cross(x, y) @ mid < 0:
            y = -y
        n = unit(np.cross(x, y))
        basis = np.array([x, y, n * np.linalg.norm(x)]).T * 108
        out.append((mid * 108, basis, n))
    return out
