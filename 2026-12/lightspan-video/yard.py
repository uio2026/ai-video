"""Local-space construction kits. One unit is approximately one kilometre."""

import math
from itertools import product

import numpy as np


def v(*a):
    return np.array(a, dtype=float)


X, Y, Z = np.eye(3)
O = v(0, 0, 0)


def unit(a):
    return a / np.linalg.norm(a)


def turn(axis, a):
    x, y, z = unit(axis)
    c, s = math.cos(a), math.sin(a)
    return (
        c * np.eye(3)
        + (1 - c) * np.outer((x, y, z), (x, y, z))
        + s * np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    )


def frame(d, up=Y):
    f = unit(d)
    r = unit(np.cross(up if abs(up @ f) < 0.98 else Z, f))
    return np.array([r, np.cross(f, r), f]).T


# Ceramic, iron, brass, graphite, glass, ice, amber, induction strip, red beacon
W, I, G, B, H, L, A, E, R = range(9)


class Kit:
    def __init__(self, seed):
        self.rng = np.random.default_rng(seed)
        self.v = []
        self.i = []

    def face(self, pts, m, tint, n=None):
        k = len(self.v)
        if n is None:
            n = unit(np.cross(pts[1] - pts[0], pts[2] - pts[0]))
        for p in pts:
            self.v.append((*p, *n, m, tint))
        for j in range(2, len(pts)):
            self.i.extend([k, k + j - 1, k + j])

    def box(self, p, size, m=I, b=0, rot=None):
        p = np.array(p)
        d = np.array(size) * 0.5
        a = d - min(b, 0.79 * min(d))
        tint = self.rng.uniform(0.7, 1.12)
        r = np.eye(3) if rot is None else rot

        def poly(pts, n):
            self.face([p + r @ q for q in pts], m, tint, r @ unit(n))

        for i in range(3):
            j, k = (i + 1) % 3, (i + 2) % 3
            x, y, z = np.eye(3)[[i, j, k]]
            for s in (-1, 1):
                poly(
                    [
                        x * s * d[i] + y * u * a[j] + z * w * a[k]
                        for u, w in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
                    ],
                    x * s,
                )
                if b:
                    for t in (-1, 1):
                        poly(
                            [
                                x * s * dx + y * t * dy + z * u * a[k]
                                for dx, dy, u in [
                                    (d[i], a[j], 1),
                                    (d[i], a[j], -1),
                                    (a[i], d[j], -1),
                                    (a[i], d[j], 1),
                                ]
                            ],
                            x * s + y * t,
                        )
        if b:
            for signs in product((-1, 1), repeat=3):
                poly([signs * (a + n * (d - a)) for n in np.eye(3)], np.array(signs))

    def beam(self, p, q, w, m=I):
        p, q = np.array(p), np.array(q)
        self.box(0.5 * (p + q), (w, w, np.linalg.norm(p - q)), m, rot=frame(q - p))

    def tube(self, p, rad, lenz, m=I, n=12, rot=np.eye(3)):
        t = self.rng.uniform(0.78, 1.12)
        circ = [
            rot @ v(rad * math.cos(a), rad * math.sin(a), 0) for a in np.arange(n) * 2 * math.pi / n
        ]
        for s in (-1, 1):
            self.face([p + q + s * rot[:, 2] * lenz / 2 for q in circ], m, t, s * rot[:, 2])
        for u, w in zip(circ, circ[1:] + circ[:1]):
            self.face(
                [p + q + s * rot[:, 2] * lenz / 2 for q, s in [(u, 1), (u, -1), (w, -1), (w, 1)]],
                m,
                t,
                unit(u + w),
            )

    def sector(self, style):
        box = self.box
        rand = self.rng.uniform
        box(O, (12.8, 6.5, 9.6), B, 0.5)
        for s in [-1, 1]:
            box((0, 0, s * 4.75), (12.5, 5.2, 0.8), I, 0.22)
            box((0, 3.16, s * 4.3), (13.1, 1, 2), G, 0.19)
            box((0, -3.2, s * 4.5), (12.7, 0.65, 1.5), W, 0.18)
            for x in [-5.25, 0, 5.25]:
                box((x, 0, s * 5.36), (1.38, 7.95, 2.15), W, 0.3)
                box((x, 0.45, s * 6.38), (0.82, 4.35, 0.23), B, 0.07)
                box((x, 1.1, s * 6.52), (0.28, 2.65, 0.06), G)
                box((x, -1.5, s * 6.54), (0.54, 0.15, 0.065), L)
            for j in (-1, 1):
                x = j * 2.62
                box((x, 0.15, s * 5.61), (3.64, 2.15, 1.38), H, 0.2)
                box((x, 2.35, s * 5.65), (3.6, 1.8, 1.7), W if style != 1 else G, 0.19)
                box((x, -2, s * 5.46), (3.54, 1.53, 1.56), I, 0.19)
                for h in range(6):
                    box((x + j * (h - 2.5) * 0.55, 2.5, s * 6.53), (0.3, 1.02, 0.09), B)
                for h in range(4):
                    box((x, -2.54 + 0.32 * h, s * 6.26), (3, 0.12, 0.07), G if h else A)
                for h in range(9):
                    box(
                        (x + rand(-1.55, 1.55), rand(-0.67, 0.81), s * 6.36),
                        (0.09, rand(0.12, 0.54), 0.12),
                        I,
                    )
            for j in range(8):
                x = -6.6 + j * 1.65
                a = v(x, 3.6 + (j % 2) * 1.25, s * 4.5)
                self.beam(a, (x + 1.65, 4.85 - (j % 2) * 1.25, s * 4.5), 0.16, W)
            box((0, 4.85, s * 4.5), (13.5, 0.23, 0.42), I)
            box((0, -4.08, s * 3), (12.45, 1.28, 2.35), B, 0.2)
            box((0, -4.25, s * 4.16), (12.38, 0.32, 0.16), E)
            box((0, -4.78, s * 3), (12.32, 0.2, 1.45), E)
            for x in [-5, 5]:
                box((x, -4.43, s * 2.94), (0.43, 1.46, 2.8), G, 0.11)
            for x in np.arange(-5.6, 6, 1.25):
                box((x, -3.54, s * 0.84), (1.06, 0.8, 1.2), I, 0.12)
            for z in [1.4, 2.2, 3]:
                self.tube(
                    v(0, 3.6, z * s), 0.31, 13.43, G if z == 1.4 else I, 8, turn(Y, math.pi / 2)
                )
        for j in range(32):
            x, z = rand(-5.6, 5.6), rand(-3.4, 3.4)
            h = rand(0.47, 2.35)
            box(
                (x, 3.57 + h / 2, z),
                (rand(0.21, 1.06), h, rand(0.3, 1.54)),
                self.rng.choice([H, I, W, B, G]),
            )
        if style == 2:
            box((0, 6, 0), (5, 6, 6), I, 0.85)
            for j in [-1, 1]:
                box((0, 7.3, j * 2.72), (3.8, 8, 2.4), W, 0.46)
                box((0, 9.05, j * 3.93), (2.6, 2.5, 0.2), H)
                box((0, 8, j * 4.09), (2.55, 0.21, 0.16), A)
                self.beam((j * 5, 3, 0), (j * 1, 11, 0), 0.76, G)
            for i in range(13):
                x, z = rand(-1.6, 1.6), rand(-1.65, 1.65)
                h = rand(4, 10)
                box((x, 8 + h * 0.5, z), (0.58, h, 0.62), H if i % 2 else I)
                box((x, h + 8, z), (0.1, 4, 0.1), G)
                box((x, h + 10, z), (0.18, 0.16, 0.18), R)
        return self

    def rim(self):
        for j in [-1, 1]:
            self.box((0, j * 0.95, 0), (11.5, 0.52, 1.6), W, 0.09)
            self.box((0, j * 0.88, 0), (11.48, 0.25, 1.8), E)
        for i in range(8):
            x = -5.7 + 1.425 * i
            self.beam((x, -0.86 + i % 2 * 1.72, 0), (x + 1.425, 0.86 - i % 2 * 1.72, 0), 0.25, G)
        self.box((0, 0, 0), (2.58, 3.6, 2.8), I, 0.43)
        self.box((0, 0, 0), (0.66, 3.72, 2.97), E, 0.12)
        self.box((0, -2.1, 0), (1.55, 1.24, 2.1), G, 0.16)
        return self

    def sail(self):
        # A folding, tapered photovoltaic leaf with a load-bearing keel.
        for j in range(11):
            y = j * 5.0
            width = 2.42 + 0.277 * y
            if j > 8:
                width -= (j - 8) ** 2 * 2.2
            z = -y * y * 0.0021
            rot = turn(X, -0.0042 * y)
            self.box((0, y, z), (width, 4.95, 0.42), B, 0.11, rot)
            for s in [-1, 1]:
                self.box((s * width * 0.254, y, z + 0.29), (width * 0.47, 4.79, 0.26), 9, 0.07, rot)
                self.box((s * width * 0.49, y, z + 0.12), (0.15, 5, 0.56), G, rot=rot)
                self.box((s * width * 0.49, y, z + 0.45), (0.08, 4.9, 0.09), A, rot=rot)
                self.beam((s * width * 0.47, y - 2.4, z - 0.22), (0, y + 2.48, z - 1.34), 0.19, W)
            self.box((0, y, z - 0.57), (0.52, 5.24, 1.97), I, 0.14, rot)
            self.box((0, y, z + 0.47), (0.25, 5.06, 0.24), G, rot=rot)
        return self

    def tower(self):
        for z, r, h, m in [
            (-17, 3, 48, I),
            (-39, 4, 6, G),
            (-42, 2.7, 2, L),
            (-18, 5, 14, H),
            (-6, 8, 5, W),
            (-2, 9, 3, G),
            (1, 7, 3, I),
            (3, 6, 1, A),
            (5, 4, 4, B),
            (8, 3, 2, L),
            (14, 1.2, 12, W),
            (21, 1, 4, E),
        ]:
            self.tube(v(0, 0, z), r, h, m, 32)
        for j in range(16):
            r = turn(Z, j * math.pi / 8)
            self.box(r @ v(0, 6, -10), (1.1, 1.4, 19), I, 0.16, r)
            self.box(r @ v(0, 7, -10), (0.36, 0.38, 18), G, rot=r)
            self.box(r @ v(0, 7, -1), (1.7, 4, 4), W, 0.38, r)
            self.beam(r @ v(0, 6, 1), r @ v(0, 1, 17), 0.29, G)
            self.beam(r @ v(0, 6, -17), r @ v(0, 2, -34), 0.36, W)
        return self

    def ship(self):
        box = self.box
        box(O, (1, 1.16, 5.9), B, 0.29)
        box((0, 0.41, 0.96), (1.12, 0.73, 4.7), W, 0.3)
        box((0, 0.72, 1.56), (0.88, 0.41, 1.38), H, 0.17)
        for s in (-1, 1):
            self.beam((s * 0.4, 0.2, 1.37), (s * 1.62, 0, -1.88), 0.48, I)
            box((s * 1.54, 0.1, -1.51), (0.75, 0.93, 3.35), W, 0.27)
            for j in range(6):
                box((s * 0.56, -0.21, 2.52 - 0.72 * j), (0.44, 0.82, 0.65), G if j == 1 else W, 0.105)
                box((s * 0.79, -0.15, 2.52 - 0.72 * j), (0.05, 0.11, 0.37), A)
            box((s * 1.54, 0.85, -2.28), (0.15, 1.41, 1.08), G, 0.07, turn(X, -0.31))
            box((s * 1.54, 1.55, -2.49), (0.16, 0.08, 0.35), R)
        for x in [-1.54, 0, 1.54]:
            for z, r, l, m in [
                (-3, 0.51, 0.74, I),
                (-3.25, 0.46, 0.44, G),
                (-3.5, 0.38, 0.4, B),
                (-3.72, 0.32, 0.09, L),
            ]:
                self.tube(v(x, 0, z), r, l, m)
        return self
