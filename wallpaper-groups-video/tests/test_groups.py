import itertools
import os
import sys
from fractions import Fraction

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import groups  # noqa: E402
from groups import (BASIS, GROUPS, apply, crystallographic, elements,  # noqa: E402
                    enumerate_signatures, orbifold_cost)

CONWAY = {"p1": "o", "p2": "2222", "pm": "**", "pg": "××", "cm": "*×", "pmm": "*2222",
          "pmg": "22*", "pgg": "22×", "cmm": "2*22", "p4": "442", "p4m": "*442",
          "p4g": "4*2", "p3": "333", "p3m1": "*333", "p31m": "3*3", "p6": "632",
          "p6m": "*632"}


def test_seventeen():
    assert len(GROUPS) == 17
    assert list(GROUPS) == list(CONWAY)
    assert {k: g.conway for k, g in GROUPS.items()} == CONWAY
    assert all(g.iuc == k for k, g in GROUPS.items())


def test_closed():
    for name, g in GROUPS.items():
        for (A1, t1), (A2, t2) in itertools.product(g.ops, g.ops):
            A, t = A1 @ A2, A1 @ t2 + t1
            assert any(np.array_equal(A, B) and np.allclose(t - s, np.round(t - s))
                       for B, s in g.ops), name


def test_isometry():
    for name, g in GROUPS.items():
        B = BASIS[g.lattice]
        G = B.T @ B
        for A, _ in g.ops:
            assert np.allclose(A.T @ G @ A, G), name


def test_costs():
    for g in GROUPS.values():
        assert orbifold_cost(g.conway) == 2
    assert orbifold_cost("5555") == Fraction(16, 5)
    assert orbifold_cost("*×") == 2
    assert [n for n in range(1, 13) if crystallographic(n)] == [1, 2, 3, 4, 6]
    assert crystallographic(5) is False


def test_enumeration():
    sigs = enumerate_signatures()
    assert len(sigs) == 17
    assert set(sigs) == set(CONWAY.values())


def _on_a_line(p, lines, B):
    for q, d in lines:
        n = B @ d
        n = np.array([-n[1], n[0]]) / np.linalg.norm(n)
        P = min(abs(n @ (B @ np.array(m, float)))
                for m in itertools.product(range(-3, 4), repeat=2)
                if abs(n @ (B @ np.array(m, float))) > 1e-6)
        r = (n @ (B @ (np.asarray(p) - q))) % P
        if min(r, P - r) < 1e-8:
            return True
    return False


def test_p3m1_vs_p31m():
    def centres3(name):
        e = elements(name)
        B = BASIS[GROUPS[name].lattice]
        return [p for p, n in e["rotations"] if n == 3], e["mirrors"], B

    c, m, B = centres3("p3m1")
    assert len(c) == 3 and all(_on_a_line(p, m, B) for p in c)
    c, m, B = centres3("p31m")
    assert len(c) == 3
    assert any(not _on_a_line(p, m, B) for p in c)
    assert any(_on_a_line(p, m, B) for p in c)


def test_rot_order():
    assert [g.rot_order for g in GROUPS.values()] == [1, 2, 1, 1, 1, 2, 2, 2, 2, 4, 4, 4, 3, 3, 3, 6, 6]


def test_elements_kinds():
    assert elements("p1") == {"rotations": [], "mirrors": [], "glides": []}
    pg = elements("pg")
    assert pg["mirrors"] == [] and pg["glides"]
    assert elements("pm")["mirrors"] and not elements("pm")["glides"]
    assert elements("pgg")["mirrors"] == []
    assert {n for _, n in elements("p6m")["rotations"]} == {2, 3, 6}
    assert apply(GROUPS["p2"].ops[1], np.array([0.25, 0.5])).tolist() == [-0.25, -0.5]


# Expected symmetry elements per conventional cell (lattice-classes of lines), from
# ITA Vol. A / the standard diagrams: (rotation centres by order, mirror classes,
# glide-only classes).  Centred cells (cm, cmm) are counted in the conventional cell.
EXPECTED = {
    "p1": ({}, 0, 0), "p2": ({2: 4}, 0, 0), "pm": ({}, 2, 0), "pg": ({}, 0, 2),
    "cm": ({}, 2, 2), "pmm": ({2: 4}, 4, 0), "pmg": ({2: 4}, 2, 2),
    "pgg": ({2: 4}, 0, 4), "cmm": ({2: 8}, 4, 4),
    "p4": ({4: 2, 2: 2}, 0, 0), "p4m": ({4: 2, 2: 2}, 6, 2),
    "p4g": ({4: 2, 2: 2}, 2, 6),
    "p3": ({3: 3}, 0, 0), "p3m1": ({3: 3}, 3, 3), "p31m": ({3: 3}, 3, 3),
    "p6": ({6: 1, 3: 2, 2: 3}, 0, 0), "p6m": ({6: 1, 3: 2, 2: 3}, 6, 6),
}


def test_element_counts():
    for name, (rots, mirrors, glides) in EXPECTED.items():
        e = elements(name)
        got = {}
        for _, n in e["rotations"]:
            got[n] = got.get(n, 0) + 1
        assert got == rots, name
        assert len(e["mirrors"]) == mirrors, name
        assert len(e["glides"]) == glides, name


def _xs(lines, axis_dir):
    return sorted(round(float(p[0]) % 1, 6) for p, d in lines
                  if abs(d[0]) < 1e-9 and axis_dir == "y")


def test_specific_lines():
    # p4g: mirror on x+y=1/2, glide on x=y
    e = elements("p4g")
    assert any(abs(d[0] + d[1]) < 1e-9 and abs((p[0] + p[1]) % 1 - 0.5) < 1e-9
               for p, d in e["mirrors"])
    assert any(abs(d[0] - d[1]) < 1e-9 and abs((p[0] - p[1]) % 1) < 1e-9
               for p, d in e["glides"])
    # cm and cmm: glides lie half-way between the mirrors
    for name in ("cm", "cmm"):
        e = elements(name)
        assert _xs(e["mirrors"], "y") == [0.0, 0.5]
        assert _xs(e["glides"], "y") == [0.25, 0.75]
    # p3m1 and p31m both have glides
    assert elements("p3m1")["glides"] and elements("p31m")["glides"]
