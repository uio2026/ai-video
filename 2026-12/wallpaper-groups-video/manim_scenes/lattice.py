"""Chapter II · The lattice: marks form a lattice, the five plane lattices,
and the unit cell."""
from manim import (
    Create, FadeIn, FadeOut, GrowArrow, Arrow, LaggedStart, Transform, ValueTracker,
    Write, rate_functions, always_redraw,
)

from manim_scenes.common import *  # noqa: F401,F403

EASE = rate_functions.ease_in_out_sine


def window_fade(group, region, margin=1.0):
    remember_opacity(group)
    group.add_updater(fade_updater(region, margin))
    group.update()
    return group


def lattice_lines(B, scale, origin, region, reach=12, color=DIM, width=1.5, opacity=0.5):
    """Segments joining neighbouring lattice points along both basis vectors."""
    x0, x1, y0, y1 = region
    out = VGroup()
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            p = scale * (B @ np.array([i, j])) + np.asarray(origin)
            for d in ((1, 0), (0, 1)):
                q = p + scale * (B @ np.array(d))
                if all(x0 <= e[0] <= x1 and y0 <= e[1] <= y1 for e in (p, q)):
                    seg = Line(to3(p), to3(q), color=color, stroke_width=width, stroke_opacity=opacity)
                    out.add(seg)
    return out


class LatticePoints(Shot):
    shot = "lattice_points"

    def construct(self):
        region = (-6.6, 6.6, -2.05, 3.55)
        B = groups.BASIS["obl"]
        s, org = 1.35, np.array([-0.35, 0.55])
        pat = pattern("p1", flag(0.55), scale=s, origin=org, region=(-9, 9, -5, 6), anchor=(0.25, 0.1), reach=9)
        window_fade(pat, region, 1.2)
        self.go(FadeIn(pat), dur=1.2)
        # two directions of repetition
        centre = min(pat.submobjects, key=lambda c: np.linalg.norm(c.anchor_pt - org - [0, 0.3]))
        p0 = centre.anchor_pt
        a = Arrow(to3(p0), to3(p0 + s * B[:, 0]), buff=0, color=TEAL, stroke_width=5,
                  max_tip_length_to_length_ratio=0.18)
        b = Arrow(to3(p0), to3(p0 + s * B[:, 1]), buff=0, color=ROSE, stroke_width=5,
                  max_tip_length_to_length_ratio=0.18)
        self.go(GrowArrow(a), dur=1.0)
        self.go(GrowArrow(b), dur=1.0)
        # one marked point, then every copy of it
        tip_of = lambda c: c[1].get_vertices()[1]  # noqa: E731
        mark = Dot(tip_of(centre), 0.09, color=IVORY)
        self.go(FadeOut(a), FadeOut(b), FadeIn(mark, scale=2.5), at="l_points|1", dur=0.8)
        alpha = soft_window(region, 1.2)
        dots = VGroup(*[Dot(tip_of(c), 0.075, color=IVORY).set_opacity(alpha(tip_of(c)))
                        for c in pat.submobjects if alpha(tip_of(c)) > 0.02])
        order = sorted(dots, key=lambda d: np.linalg.norm(d.get_center() - mark.get_center()))
        self.go(LaggedStart(*[FadeIn(d, scale=2) for d in order], lag_ratio=0.03), at="l_points|2", dur=2.0)
        # the marks form a lattice
        lines = lattice_lines(B, s, tip_of(centre)[:2], region)
        window_fade(lines, region, 1.2)
        lines.clear_updaters()
        pat.clear_updaters()
        self.add(lines)
        self.go(pat.animate.set_opacity(0.0), FadeIn(lines), at="l_points|3", dur=1.5)
        self.remove(pat)
        # it looks the same from every point
        c0 = tip_of(centre)[:2]
        nbrs = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
        star = VGroup(*[Line(to3(c0), to3(c0 + s * (B @ np.array(n))), color=TEAL, stroke_width=4) for n in nbrs])
        star.add(*[Dot(to3(c0 + s * (B @ np.array(n))), 0.09, color=TEAL) for n in nbrs], Dot(to3(c0), 0.1, color=GOLD))
        self.go(Create(star), FadeOut(mark), at="l_points|4", dur=1.0)
        for step in [(2, 0), (-3, 1)]:
            self.go(star.animate.shift(to3(s * (B @ np.array(step)))), dur=0.9, rate_func=EASE)
        self.finish()


STAGES = [  # name, second basis vector (first is (1, 0)), by lattice of groups.BASIS
    ("oblique", "obl"), ("rectangular", "rect"), ("centred rectangular", "crect"),
    ("square", "sq"), ("hexagonal", "hex"),
]


def second_vector(lat):
    B = groups.BASIS[lat]
    if lat == "crect":                       # primitive vector to the centring point
        return (B[:, 0] + B[:, 1]) / 2
    if lat == "hex":
        return B[:, 0] + B[:, 1]             # (1/2, sqrt3/2): the same lattice
    return B[:, 1]


def mini_lattice(lat, size=0.42, color=IVORY):
    """Icon: one cell with its corner points (the centred one also with its middle point)."""
    if lat == "crect":
        B = groups.BASIS["crect"] * 0.8 * size
        extra = [B @ np.array([0.5, 0.5])]
    else:
        B = np.column_stack([[1.0, 0.0], second_vector(lat)]) * size
        extra = []
    corners = [B @ np.array(v) for v in [(0, 0), (1, 0), (1, 1), (0, 1)]]
    cell = Polygon(*[to3(c) for c in corners], color=GOLD, stroke_width=2, fill_opacity=0.15)
    pts = VGroup(*[Dot(to3(c), 0.04, color=color) for c in corners + extra])
    return VGroup(cell, pts)


class LatticeFive(Shot):
    shot = "lattice_five"

    def construct(self):
        region = (-6.7, 6.7, -2.1, 2.45)
        s, org = 1.2, np.array([-0.3, 0.15])
        bx, by = ValueTracker(0.3), ValueTracker(0.9)
        idx = [(i, j) for i in range(-12, 13) for j in range(-8, 9)]
        alpha = soft_window(region, 1.1)

        def pos(i, j):
            return org + s * np.array([i + j * bx.get_value(), j * by.get_value()])

        dots = VGroup(*[Dot(radius=0.06, color=IVORY) for _ in idx])

        def upd_dots(g):
            for d, (i, j) in zip(g, idx):
                p = pos(i, j)
                d.move_to(to3(p))
                d.set_opacity(alpha(p))
        dots.add_updater(upd_dots)
        dots.update()

        def cell_poly():
            return Polygon(*[to3(pos(*v)) for v in [(0, 0), (1, 0), (1, 1), (0, 1)]],
                           color=GOLD, stroke_width=3, fill_color=GOLD, fill_opacity=0.16)
        cell = always_redraw(cell_poly)

        # strip of the five, named as they come
        xs = [-5.4, -2.7, 0.0, 2.7, 5.4]
        icons = VGroup(*[mini_lattice(lat).move_to(to3((x, 3.42))) for x, (_, lat) in zip(xs, STAGES)])
        names = VGroup(*[T(n, 24, IVORY).move_to(to3((x, 2.85))) for x, (n, _) in zip(xs, STAGES)])
        self.add(dots)
        self.go(FadeIn(dots), dur=0.8)
        self.add(cell)
        self.go(FadeIn(cell), FadeIn(icons[0]), FadeIn(names[0]), dur=1.0)
        # (beat, lead before it, morph seconds): each lattice is reached by its words and held at rest
        timing = [None, ("l_five|1", 0.3, 1.5), ("l_five|2", 0.3, 1.5), ("l_five|4", 0.9, 0.8), ("l_five|5", 0.0, 1.0)]
        for k in range(1, 5):
            lat = STAGES[k][1]
            v = second_vector(lat)
            spot, lead, dur = timing[k]
            self.hold(spot, -lead)
            prev = VGroup(icons[k - 1], names[k - 1])
            print(f"[{self.shot}] {STAGES[k - 1][0]} at rest until {self.frame / FPS:.2f} s", file=sys.stderr)
            self.go(bx.animate.set_value(v[0]), by.animate.set_value(v[1]), prev.animate.set_opacity(0.45),
                    FadeIn(icons[k]), FadeIn(names[k]), dur=dur, rate_func=EASE)
            print(f"[{self.shot}] {STAGES[k][0]} reached at {self.frame / FPS:.2f} s", file=sys.stderr)
            if lat == "crect":
                # the conventional cell: a rectangle with an extra point in the middle
                W, H = s * 1.0, s * groups.BASIS["crect"][1, 1]
                o = pos(0, 0)
                rect = Polygon(*[to3(o + p) for p in [(0, 0), (W, 0), (W, H), (0, H)]], color=ROSE,
                               stroke_width=3, fill_opacity=0)
                mid = Dot(to3(o + [W / 2, H / 2]), 0.11, color=ROSE)
                self.go(Create(rect), FadeIn(mid, scale=2.5), at="l_five|3", dur=1.0)
                self.hold("l_five|4", -1.4)
                self.go(FadeOut(rect), FadeOut(mid), dur=0.4)
            if lat == "hex":
                tri = VGroup()
                for i in range(-9, 10):
                    for j in range(-6, 7):
                        p, q, r = pos(i, j), pos(i + 1, j), pos(i, j + 1)
                        for u, w in [(p, q), (p, r), (q, r)]:
                            m = (u + w) / 2
                            a = alpha(m)
                            if a > 0.02:
                                tri.add(Line(to3(u), to3(w), color=TEAL, stroke_width=1.5, stroke_opacity=0.45 * a))
                self.go(Create(tri), dur=1.2)
        self.finish()


class LatticeCell(Shot):
    shot = "lattice_cell"

    def construct(self):
        region = (-6.7, 6.7, -2.1, 2.75)
        B = groups.BASIS["obl"]
        s, org = 1.5, np.array([-0.6, -0.3])
        lp = lambda i, j: org + s * (B @ np.array([i, j]))  # noqa: E731
        alpha = soft_window(region, 1.0)
        dots = lattice_dots(B, s, org, (-9, 9, -6, 6), r=0.06)
        for d in dots:
            d.set_opacity(alpha(d.get_center()))
        lines = lattice_lines(B, s, org, region, opacity=0.6)
        window_fade(lines, region, 1.0)
        lines.clear_updaters()
        self.go(FadeIn(lines), FadeIn(dots), dur=1.0)

        def cell_at(i, j, color=GOLD, fill=0.18, vs=((0, 0), (1, 0), (1, 1), (0, 1))):
            return Polygon(*[to3(lp(i + a, j + b)) for a, b in vs], color=color, stroke_width=3,
                           fill_color=color, fill_opacity=fill)
        one = cell_at(0, 0)
        self.go(Create(one), dur=1.0)
        lab = T("unit cell", 34, GOLD).move_to(UP * 3.4)
        self.go(FadeIn(lab), dur=0.6)

        # whatever happens in one cell happens in all
        motif = flag(0.42)
        pat = pattern("p1", motif, scale=s, origin=org, region=(-9, 9, -6, 6), anchor=(0.32, 0.12), reach=8)
        first = min(pat.submobjects, key=lambda c: np.linalg.norm(c.anchor_pt - lp(0.32, 0.12)))
        window_fade(pat, region, 1.0)
        pat.clear_updaters()
        self.go(FadeIn(first, scale=0.6), at="l_cell|1", dur=0.8)
        alpha_c = soft_window(region, 1.0)
        rest = [c for c in pat.submobjects if c is not first and alpha_c(c.get_center()) > 0.05]
        rest.sort(key=lambda c: np.linalg.norm(c.anchor_pt - first.anchor_pt))
        self.go(LaggedStart(*[FadeIn(c) for c in rest], lag_ratio=0.02), dur=2.4)

        # one cell and the rules
        others = VGroup(*rest)
        rules = T("one cell + the rules for filling it", 34, IVORY).move_to(UP * 3.4)
        self.go(others.animate.set_opacity(0.12), Transform(lab, rules), at="l_cell|2", dur=1.2)

        # many choices of cell, one area
        self.go(FadeOut(others), FadeOut(first), at="l_cell|4", dur=0.8)
        cells = [
            one,
            cell_at(2, -1, TEAL, 0.18, ((0, 0), (1, 0), (2, 1), (1, 1))),
            cell_at(-3, 0, ROSE, 0.18, ((0, 0), (1, 1), (1, 2), (0, 1))),
        ]
        self.go(*[Create(c) for c in cells[1:]], dur=1.4)
        area = T("every smallest cell has the same area", 34, IVORY).move_to(UP * 3.4)
        tags = VGroup(*[M("A", 40, c.get_color()).move_to(c.get_center()) for c in cells])
        self.go(Transform(lab, area), LaggedStart(*[FadeIn(t, scale=1.5) for t in tags], lag_ratio=0.3),
                at="l_cell|5", dur=1.4)
        self.finish()

