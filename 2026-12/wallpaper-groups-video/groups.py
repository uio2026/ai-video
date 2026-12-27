"""The 17 wallpaper (plane crystallographic) groups, as data.

Operations are coset representatives of the translation subgroup, in fractional
(lattice) coordinates: an op is (A, t) with A a 2x2 integer matrix and t a
2-vector, mapping x -> A x + t.  Centred groups (cm, cmm) list the centring
translation (1/2, 1/2) as ops too.  Hexagonal axes are at 120 degrees.
Source: International Tables for Crystallography, Vol. A.
"""
import itertools
from collections import namedtuple
from fractions import Fraction

import numpy as np

Group = namedtuple("Group", "iuc conway lattice ops rot_order")

SQ3 = 3 ** 0.5

# Columns are the lattice vectors, in Cartesian coordinates.
BASIS = {
    "obl": np.array([[1.0, 0.3], [0.0, 0.9]]),
    "rect": np.array([[1.0, 0.0], [0.0, 0.72]]),
    "crect": np.array([[1.0, 0.0], [0.0, 1.25]]),
    "sq": np.array([[1.0, 0.0], [0.0, 1.0]]),
    "hex": np.array([[1.0, -0.5], [0.0, SQ3 / 2]]),
}


def _op(a, b, c, d, tx=0.0, ty=0.0):
    return np.array([[a, b], [c, d]], dtype=int), np.array([tx, ty], dtype=float)


def _build():
    I, M = _op(1, 0, 0, 1), _op(-1, 0, 0, -1)
    p2 = [I, M]
    pmm = [I, M, _op(-1, 0, 0, 1), _op(1, 0, 0, -1)]
    p4 = [I, M, _op(0, -1, 1, 0), _op(0, 1, -1, 0)]
    p3 = [I, _op(0, -1, 1, -1), _op(-1, 1, -1, 0)]
    p6 = p3 + [M, _op(0, 1, -1, 1), _op(1, -1, 1, 0)]

    def cen(ops):
        return ops + [(A, t + 0.5) for A, t in ops]

    def shifted(ops, tx, ty):
        return [(A, t + np.array([tx, ty])) for A, t in ops]

    m4 = [_op(-1, 0, 0, 1), _op(1, 0, 0, -1), _op(0, 1, 1, 0), _op(0, -1, -1, 0)]
    # The two ways to add mirrors to p3 (hexagonal cell, a and b at 120 degrees; ITA Nos. 14 and 15):
    # m3a (-y,-x; -x+y,y; x,x-y) mirrors run along the long diagonal a-b and its turns, perpendicular to
    # a, b and a+b, so they pass through all three classes of 3-fold centre (0,0), (1/3,2/3), (2/3,1/3): p3m1.
    # m3b (y,x; x-y,-y; -x,-x+y) mirrors run parallel to a, b and a+b through the origin; y,x swaps
    # (1/3,2/3) and (2/3,1/3), so that class of centres lies between mirrors: p31m.
    m3a = [_op(0, -1, -1, 0), _op(-1, 1, 0, 1), _op(1, 0, 1, -1)]   # p3m1
    m3b = [_op(0, 1, 1, 0), _op(1, -1, 0, -1), _op(-1, 0, -1, 1)]   # p31m
    return [
        ("p1", "o", "obl", [I], 1),
        ("p2", "2222", "obl", p2, 2),
        ("pm", "**", "rect", [I, _op(-1, 0, 0, 1)], 1),
        ("pg", "××", "rect", [I, _op(-1, 0, 0, 1, 0, 0.5)], 1),
        ("cm", "*×", "crect", cen([I, _op(-1, 0, 0, 1)]), 1),
        ("pmm", "*2222", "rect", pmm, 2),
        ("pmg", "22*", "rect", [I, M, _op(-1, 0, 0, 1, 0.5, 0), _op(1, 0, 0, -1, 0.5, 0)], 2),
        ("pgg", "22×", "rect", [I, M, _op(-1, 0, 0, 1, 0.5, 0.5), _op(1, 0, 0, -1, 0.5, 0.5)], 2),
        ("cmm", "2*22", "crect", cen(pmm), 2),
        ("p4", "442", "sq", p4, 4),
        ("p4m", "*442", "sq", p4 + m4, 4),
        ("p4g", "4*2", "sq", p4 + shifted(m4, 0.5, 0.5), 4),
        ("p3", "333", "hex", p3, 3),
        ("p3m1", "*333", "hex", p3 + m3a, 3),
        ("p31m", "3*3", "hex", p3 + m3b, 3),
        ("p6", "632", "hex", p6, 6),
        ("p6m", "*632", "hex", p6 + m3a + m3b, 6),
    ]


GROUPS = {iuc: Group(iuc, con, lat, ops, rot) for iuc, con, lat, ops, rot in _build()}


def apply(op, xy_frac):
    """Apply op to fractional point(s); the last axis of xy_frac has length 2."""
    A, t = op
    return np.asarray(xy_frac, dtype=float) @ A.T + t


# ------------------------------------------------------------------ elements
_EPS = 1e-9


def _order(A):
    M, n = A.copy(), 1
    while not np.array_equal(M, np.eye(2, dtype=int)):
        M, n = M @ A, n + 1
    return n


def _wrap(x):
    x = np.round(np.asarray(x, dtype=float) % 1.0, 9) % 1.0
    return x


def elements(name):
    """Symmetry elements meeting one unit cell, in fractional coordinates.

    rotations: [(centre, n)] with the centres in [0,1)^2 (highest order at each).
    mirrors / glides: [(p, dir)], p a point on the axis and dir its direction
    (both fractional).  Axes are reduced modulo the lattice translations of the
    conventional cell, so each lattice-class of line appears once: its offset c
    along the unit normal is taken in [0, P), P being the spacing of that
    class's translates, and p is the point of the line nearest the origin.  An
    axis line is a mirror if the group has a pure reflection in it, otherwise a
    glide (glide-only).  The renderer tiles the lines itself.
    """
    g = GROUPS[name]
    B = BASIS[g.lattice]
    Binv = np.linalg.inv(B)
    shifts = [np.array(k, dtype=float) for k in itertools.product(range(-2, 3), repeat=2)]
    I2 = np.eye(2, dtype=int)

    centres = {}
    lines = {}
    for A, t in g.ops:
        det = round(np.linalg.det(A))
        for k in shifts:
            s = t + k
            if det == 1 and not np.array_equal(A, I2):
                x = np.linalg.solve(A - I2, -s)
                key = tuple(_wrap(x))
                centres[key] = max(centres.get(key, 1), _order(A))
            elif det == -1:
                Ac = B @ A @ Binv
                w, v = np.linalg.eig(Ac)
                u = np.real(v[:, np.argmin(abs(w - 1))])
                u /= np.linalg.norm(u)
                if u[0] < -_EPS or (abs(u[0]) < _EPS and u[1] < 0):
                    u = -u
                n = np.array([-u[1], u[0]])
                sc = B @ s
                par = float(sc @ u)
                c = float(sc @ n) / 2                   # offset of the axis along n
                proj = [abs(float(n @ (B @ np.array(m, dtype=float))))
                        for m in itertools.product(range(-3, 4), repeat=2)]
                P = min(v for v in proj if v > 1e-6)     # spacing of the line's translates
                c = round(c, 9) % P
                if abs(c - P) < 1e-7:
                    c = 0.0
                key = (round(u[0], 6), round(u[1], 6), round(c, 6))
                kind = "mirror" if abs(par) < 1e-7 else "glide"
                prev = lines.get(key)
                if prev is None or (kind == "mirror" and prev[0] == "glide"):
                    lines[key] = (kind, c * n, u)

    rotations = [(np.array(k), n) for k, n in sorted(centres.items())]
    out = {"rotations": rotations, "mirrors": [], "glides": []}
    for key in sorted(lines):
        kind, p, u = lines[key]
        out["mirrors" if kind == "mirror" else "glides"].append((Binv @ p, Binv @ u))
    return out


# ------------------------------------------------------------------ orbifolds
def crystallographic(n):
    """Only 1, 2, 3, 4 and 6 are rotation orders of a lattice."""
    return n in (1, 2, 3, 4, 6)


def orbifold_cost(conway):
    """Conway's cost: o = 2, x = 1, * = 1, gyration n before * = (n-1)/n,
    corner n after * = (n-1)/(2n).  A wallpaper group has cost exactly 2."""
    if conway == "o":
        return Fraction(2)
    cost, starred = Fraction(0), False
    for ch in conway:
        if ch == "*":
            cost, starred = cost + 1, True
        elif ch == "×":
            cost += 1
        elif ch.isdigit():
            n = int(ch)
            cost += Fraction(n - 1, 2 * n) if starred else Fraction(n - 1, n)
        else:
            raise ValueError(f"bad orbifold symbol {conway!r}")
    return cost


def enumerate_signatures(max_order=6):
    """Every orbifold signature of cost exactly 2 built from o, ×, *, gyrations
    (before the first *) and corners (after it), with orders 2..max_order."""
    orders = range(2, max_order + 1)

    def multisets(maxlen):
        for r in range(maxlen + 1):
            for c in itertools.combinations_with_replacement(sorted(orders, reverse=True), r):
                yield "".join(map(str, c))

    found = {"o"}
    for gyr in multisets(4):
        for stars in (0, 1, 2):
            for corners in (multisets(8) if stars == 1 else [""]):
                for crosses in (0, 1, 2):
                    sym = gyr + "*" * (1 if stars else 0) + corners + "*" * (stars - 1 if stars == 2 else 0) + "×" * crosses
                    if sym and orbifold_cost(sym) == 2:
                        found.add(sym)
    return sorted(found, key=lambda s: (orbifold_cost(s), s))
