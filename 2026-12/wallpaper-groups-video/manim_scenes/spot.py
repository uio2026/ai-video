"""Chapter VI · Spot the group: a recognition chart in four questions, after
Doris Schattschneider's (1978)."""
from manim import Create, FadeIn, Indicate, LaggedStart, rate_functions

from manim_scenes.common import *  # noqa: F401,F403

EASE = rate_functions.ease_in_out_sine

# Each question node is (row, [(answer, child), ...]); a leaf is a group name.
#   row 1: smallest turn   row 2: mirrors?   row 3: glides not on mirrors?
#   row 4: rotation centres on the mirrors (all / some / none)?
TREE = ("turn", [
    ("1", ("mir", [("no", ("gli", [("no", "p1"), ("yes", "pg")])),
                   ("yes", ("gli", [("no", "pm"), ("yes", "cm")]))])),
    ("2", ("mir", [("no", ("gli", [("no", "p2"), ("yes", "pgg")])),
                   ("yes", ("gli", [("no", "pmm"), ("yes", ("cen", [("none", "pmg"), ("some", "cmm")]))]))])),
    ("3", ("mir", [("no", "p3"), ("yes", ("cen", [("all", "p3m1"), ("some", "p31m")]))])),
    ("4", ("mir", [("no", "p4"), ("yes", ("cen", [("all", "p4m"), ("some", "p4g")]))])),
    ("6", ("mir", [("no", "p6"), ("yes", "p6m")])),
])
ROWS = {"turn": 3.3, "ord": 2.35, "mir": 1.3, "gli": 0.25, "cen": -0.8}
LEAF_Y = (-1.85, -2.2)
X0, X1 = -3.55, 6.55
ROW_LABELS = [("turn", "1  smallest turn?"), ("mir", "2  mirrors?"), ("gli", "3  glides off mirrors?"),
              ("cen", "4  centres on mirrors?")]


def leaves_of(node):
    if isinstance(node, str):
        return [node]
    return [x for _, c in node[1] for x in leaves_of(c)]


def layout():
    """Positions: list of nodes (kind, pos, label, parent_pos, answer, depth)."""
    names = leaves_of(TREE)
    assert sorted(names) == sorted(g for g in groups.GROUPS), names
    dx = (X1 - X0) / (len(names) - 1)
    leaf_x = {n: X0 + k * dx for k, n in enumerate(names)}
    out = []

    def walk(node, parent=None, answer=None, row_kind=None):
        if isinstance(node, str):
            k = names.index(node)
            p = np.array([leaf_x[node], LEAF_Y[k % 2]])
            out.append(("leaf", p, node, parent, answer))
            return p
        kind, kids = node
        xs = []
        child_specs = []
        for ans, child in kids:
            child_specs.append((ans, child))
            xs.append(np.mean([leaf_x[n] for n in leaves_of(child)]))
        p = np.array([np.mean(xs), ROWS[kind]])
        out.append((kind, p, None, parent, answer))
        for ans, child in child_specs:
            if kind == "turn":            # the orders: a node of their own on the next row
                ox = np.mean([leaf_x[n] for n in leaves_of(child)])
                op = np.array([ox, ROWS["ord"]])
                out.append(("ord", op, ans, p, None))
                walk(child, op, None)
            else:
                walk(child, p, ans)
        return p
    walk(TREE)
    return out


class SpotChart(Shot):
    shot = "spot_chart"

    def construct(self):
        nodes = layout()
        labels = {k: T(s_, 23, IVORY).move_to(to3((-6.95, ROWS[k])), aligned_edge=LEFT) for k, s_ in ROW_LABELS}
        for k, s_ in ROW_LABELS:
            labels[k].align_to(to3((-6.95, 0)), LEFT)

        def edge(a, b, ans):
            ln = Line(to3(a), to3(b), color=DIM, stroke_width=2.2)
            g = VGroup(ln)
            if ans:
                t = T(ans, 18, IVORY).set_opacity(0.75)
                d = (b - a) / np.linalg.norm(b - a)
                side = 1 if b[0] >= a[0] - 1e-6 else -1
                t.move_to(to3(a + 0.42 * d) + RIGHT * side * (0.12 + t.width / 2))
                g.add(t)
            return g

        def dot(kind, p, lab):
            if kind == "turn":
                return Circle(radius=0.17, color=GOLD, stroke_width=3).set_fill(BG, 1).move_to(to3(p))
            if kind == "ord":
                n = int(lab)
                mk = centre_marker(n, 0.17, GOLD) if n > 1 else Circle(radius=0.12, color=GOLD, stroke_width=3)
                return VGroup(mk.move_to(to3(p)), T(lab, 22, GOLD).next_to(to3(p), RIGHT, buff=0.22))
            if kind == "leaf":
                return T(lab, 26, GOLD).move_to(to3(p))
            return Circle(radius=0.11, color=TEAL, stroke_width=3).set_fill(BG, 1).move_to(to3(p))

        def top(kind, p):
            return p + np.array([0, 0.26]) if kind == "leaf" else p   # edges stop above a name

        groups_by_kind = {}
        for kind, p, lab, parent, ans in nodes:
            e = edge(parent, top(kind, p), ans) if parent is not None else VGroup()
            groups_by_kind.setdefault(kind, []).append((e, dot(kind, p, lab), p, lab))
        # edges are drawn before the dots so that the dots sit on top
        def show(kinds, spot, label_key, dur):
            items = [it for k in kinds for it in groups_by_kind.get(k, [])]
            anims = [Create(e) for e, *_ in items if len(e)] + [FadeIn(d) for _, d, *_ in items]
            if label_key:
                anims.append(FadeIn(labels[label_key], shift=RIGHT * 0.1))
            self.go(*anims, at=spot, dur=dur)
            for e, d, *_ in items:
                self.bring_to_front(d)

        show(["turn", "ord"], None, "turn", 1.6)
        show(["mir"], "p_steps|1", "mir", 1.2)
        show(["gli"], "p_steps|2", "gli", 1.2)
        show(["cen"], "p_steps|3", "cen", 1.2)
        leaves = groups_by_kind["leaf"]
        leaves.sort(key=lambda it: it[2][0])
        self.hold("p_steps|4")
        self.go(LaggedStart(*[FadeIn(VGroup(e, d)) for e, d, *_ in leaves], lag_ratio=0.08), dur=1.6)
        # one route through the chart: half-turns, mirrors, glides off them, some centres on them -> cmm
        route = []
        name = "cmm"
        by_pos = {tuple(np.round(p, 6)): (k, p, lab, parent) for k, p, lab, parent, _ in nodes}
        cur = next((k, p, lab, parent) for k, p, lab, parent, _ in nodes if k == "leaf" and lab == name)
        while cur[3] is not None:
            route.append(Line(to3(cur[3]), to3(top(cur[0], cur[1])), color=GOLD, stroke_width=5))
            cur = by_pos[tuple(np.round(cur[3], 6))]
        route = route[::-1]
        self.go(LaggedStart(*[Create(r) for r in route], lag_ratio=0.9), dur=1.4, rate_func=EASE)
        for kind in ("turn", "ord", "mir", "gli", "cen"):
            for _, d, *_ in groups_by_kind[kind]:
                self.bring_to_front(d)
        target = next(d for _, d, p, lab in leaves if lab == name)
        self.go(Indicate(target, color=GOLD, scale_factor=1.5), dur=0.8)
        self.finish()
