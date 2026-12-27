"""Chapter III · Why never five: the crystallographic restriction, the
shortest-centre argument and the trace equation."""
from manim import (
    Arc, Create, FadeIn, FadeOut, GrowArrow, Arrow, Indicate, LaggedStart, MoveAlongPath,
    Rotate, SurroundingRectangle, Transform, Write, rate_functions, ReplacementTransform, IntegerMatrix,
)

from manim_scenes.common import *  # noqa: F401,F403
from manim_scenes.common import _op

EASE = rate_functions.ease_in_out_sine


def outline(n, r=0.55, color=DIM):
    """Outline of the rotation symbol of order n (lens for 2)."""
    if n == 2:
        m = centre_marker(2, r / 1.45 * 1.0, color)
    else:
        m = RegularPolygon(n, radius=r, start_angle=np.pi / 2)
    m.set_fill(GOLD, 0).set_stroke(color, 3)
    return m


class FiveRule(Shot):
    shot = "five_rule"

    def construct(self):
        orders = [2, 3, 4, 5, 6, 7, 8]
        xs = np.linspace(-5.4, 5.4, len(orders))
        y = 0.55
        shapes = VGroup(*[outline(n).move_to(to3((x, y))) for n, x in zip(orders, xs)])
        nums = VGroup(*[T(str(n), 34, IVORY).set_opacity(0.6).move_to(to3((x, y - 1.05))) for n, x in zip(orders, xs)])
        self.go(LaggedStart(*[Create(s_) for s_ in shapes], lag_ratio=0.12), FadeIn(nums), dur=1.8)
        good = [0, 1, 2, 4]
        self.hold("f_rule|2")
        for k in good:
            n = orders[k]
            self.go(Rotate(shapes[k], 2 * np.pi / n), nums[k].animate.set_opacity(1).set_color(GOLD),
                    dur=0.6, rate_func=EASE)
            self.go(shapes[k].animate.set_fill(GOLD, 0.95).set_stroke(GOLD, 3), dur=0.3)
        bad = [3, 5, 6]
        strikes = VGroup(*[Line(to3((xs[k] - 0.6, y - 0.6)), to3((xs[k] + 0.6, y + 0.6)), color=ROSE, stroke_width=5)
                           for k in bad])
        self.go(*[shapes[k].animate.set_stroke(ROSE, 3) for k in bad],
                *[nums[k].animate.set_color(ROSE).set_opacity(1) for k in bad],
                LaggedStart(*[Create(s_) for s_ in strikes], lag_ratio=0.3), at="f_rule|4", dur=1.4)
        title = T("the crystallographic restriction", 42, GOLD).move_to(UP * 3.2)
        rule = M(r"n \in \{1,\ 2,\ 3,\ 4,\ 6\}", 46, IVORY).move_to(DOWN * 1.75)
        self.go(Write(title), at="f_rule|5", dur=1.2)
        self.go(FadeIn(rule, shift=UP * 0.1), dur=0.8)
        self.finish()


def rot_about(p, c, ang):
    return rot_matrix(ang) @ (np.asarray(p) - c) + c


class FiveShortest(Shot):
    shot = "five_shortest"

    def construct(self):
        head = T("a proof in a picture", 30, IVORY).set_opacity(0.7).move_to(UP * 3.45)
        self.go(FadeIn(head), dur=0.8)
        A, B = np.array([-2.0, -1.55]), np.array([2.0, -1.55])
        ang = 2 * np.pi / 5
        Bp = rot_about(B, A, ang)            # B turned about A by a fifth
        Ap = rot_about(A, B, -ang)           # A turned about B the other way
        dot = lambda p, c=GOLD: Dot(to3(p), 0.08, color=c)  # noqa: E731
        ring = lambda p: Circle(radius=0.2, color=IVORY, stroke_width=2.5).move_to(to3(p))  # noqa: E731
        dA, dB = dot(A), dot(B)
        lA = M("A", 40, GOLD).next_to(to3(A), LEFT, buff=0.3)
        lB = M("B", 40, GOLD).next_to(to3(B), RIGHT, buff=0.3)
        rA, rB = ring(A), ring(B)
        self.go(FadeIn(VGroup(dA, dB, lA, lB, rA, rB), scale=0.8), at="f_shortest|1", dur=1.0)
        ab = Line(to3(A), to3(B), color=GOLD, stroke_width=4)
        lab = T("as close as any two centres", 28, GOLD).next_to(ab, DOWN, buff=0.3)
        self.go(Create(ab), FadeIn(lab), at="f_shortest|2", dur=1.2)
        pA, pB = centre_marker(5, 0.2, GOLD).move_to(to3(A)), centre_marker(5, 0.2, GOLD).move_to(to3(B))
        five = T("suppose they are five-fold", 30, IVORY).move_to(to3((-4.3, 2.4)))
        self.go(ReplacementTransform(rA, pA), ReplacementTransform(rB, pB), FadeOut(dA), FadeOut(dB),
                FadeIn(five), at="f_shortest|3", dur=1.0)

        # turn B about A by a fifth of a turn
        arc1 = Arc(radius=4.0, start_angle=0, angle=ang, arc_center=to3(A), color=TEAL, stroke_width=2.5)
        arm = Line(to3(A), to3(B), color=TEAL, stroke_width=2.5)
        mover = centre_marker(5, 0.2, TEAL).move_to(to3(B))
        self.hold("f_shortest|4")
        self.add(arm, mover)
        self.go(Create(arc1), Rotate(arm, ang, about_point=to3(A)), MoveAlongPath(mover, arc1),
                dur=2.0, rate_func=EASE)
        lBp = M("B'", 40, TEAL).next_to(to3(Bp), UP + LEFT * 0.3, buff=0.2)
        ang1 = Arc(radius=0.7, start_angle=0, angle=ang, arc_center=to3(A), color=TEAL, stroke_width=2)
        t1 = M(r"72^\circ", 28, TEAL).move_to(to3(A + 1.05 * np.array([np.cos(ang / 2), np.sin(ang / 2)])))
        self.go(FadeIn(lBp), Create(ang1), FadeIn(t1), Indicate(mover, color=TEAL, scale_factor=1.4),
                at="f_shortest|5", dur=1.0)

        # turn A about B the other way
        arc2 = Arc(radius=4.0, start_angle=np.pi, angle=-ang, arc_center=to3(B), color=TEAL, stroke_width=2.5)
        arm2 = Line(to3(B), to3(A), color=TEAL, stroke_width=2.5)
        mover2 = centre_marker(5, 0.2, TEAL).move_to(to3(A))
        self.hold("f_shortest|6")
        self.add(arm2, mover2)
        self.go(Create(arc2), Rotate(arm2, -ang, about_point=to3(B)), MoveAlongPath(mover2, arc2),
                dur=2.0, rate_func=EASE)
        lAp = M("A'", 40, TEAL).next_to(to3(Ap), UP + RIGHT * 0.3, buff=0.2)
        ang2 = Arc(radius=0.7, start_angle=np.pi, angle=-ang, arc_center=to3(B), color=TEAL, stroke_width=2)
        t2 = M(r"72^\circ", 28, TEAL).move_to(to3(B + 1.05 * np.array([-np.cos(ang / 2), np.sin(ang / 2)])))
        self.go(FadeIn(lAp), Create(ang2), FadeIn(t2), Indicate(mover2, color=TEAL, scale_factor=1.4),
                at="f_shortest|7", dur=1.0)

        # the new pair is closer: contradiction
        new = Line(to3(Bp), to3(Ap), color=ROSE, stroke_width=5)
        closer = T("closer!", 30, ROSE).next_to(new, UP, buff=0.55)
        self.go(Create(new), FadeIn(closer), at="f_contradiction", dur=1.2)
        ratio = VGroup(M(r"|A'B'| = (1 - 2\cos 72^\circ)\,|AB|", 30, ROSE),
                       M(r"\approx 0.38\,|AB|", 30, ROSE)).arrange(DOWN, buff=0.2).move_to(to3((4.45, 0.9)))
        self.go(FadeIn(ratio), dur=1.0)
        self.go(Indicate(ab, color=GOLD, scale_factor=1.05), Indicate(lab, color=GOLD), at="f_contradiction|1", dur=1.4)
        no5 = T("contradiction: no five-fold centres", 34, ROSE).move_to(to3((0, 3.0)))
        self.go(FadeOut(head), FadeOut(five), FadeOut(closer), FadeIn(no5, shift=DOWN * 0.1),
                *[p.animate.set_fill(ROSE, 0.9) for p in (pA, pB, mover, mover2)], at="f_contradiction|2", dur=1.2)

        # orders above six: the same trick in a small picture
        main = VGroup(*[m for m in self.mobjects if isinstance(m, VMobject) and m is not no5])
        self.go(main.animate.scale(0.72, about_point=to3((-6.6, -1.9))).fade(0.6), at="f_contradiction|3",
                dur=1.0)
        c0, r0 = np.array([3.05, -1.4]), 2.9
        P0, Q0 = c0, c0 + [r0, 0]
        a8 = 2 * np.pi / 8
        Q1 = rot_about(Q0, P0, a8)
        g = VGroup(
            Line(to3(P0), to3(Q0), color=GOLD, stroke_width=3),
            Arc(radius=r0, start_angle=0, angle=a8, arc_center=to3(P0), color=TEAL, stroke_width=2.5),
        )
        pts = VGroup(*[RegularPolygon(8, radius=0.17, fill_color=c, fill_opacity=1, stroke_width=0).move_to(to3(p))
                       for p, c in [(P0, GOLD), (Q0, GOLD), (Q1, TEAL)]])
        short = Line(to3(Q0), to3(Q1), color=ROSE, stroke_width=5)
        pts.add(M("A", 34, GOLD).next_to(to3(P0), LEFT, buff=0.25), M("B", 34, GOLD).next_to(to3(Q0), DOWN, buff=0.25),
                M("B'", 34, TEAL).next_to(to3(Q1), LEFT, buff=0.25))
        tag = T("eight-fold: again a closer pair", 26, IVORY).move_to(to3((4.4, 1.35)))
        self.go(FadeIn(g), FadeIn(pts), FadeIn(tag), dur=1.2)
        self.go(Create(short), dur=0.8)
        self.finish()


class FiveTrace(Shot):
    shot = "five_trace"

    def construct(self):
        B = groups.BASIS["hex"]
        s, O = 1.0, np.array([-3.9, 0.55])
        R0 = 2.85                                  # a round window, so the turned copy stays inside it

        def alpha(p):
            u = np.clip((R0 - np.linalg.norm(np.asarray(p)[:2] - O)) / 0.7, 0, 1)
            return u * u * (3 - 2 * u)
        dots = lattice_dots(B, s, O, (-9, 1, -5, 6), r=0.065)
        for d in dots:
            d.set_opacity(alpha(d.get_center()))
        self.go(FadeIn(dots), dur=1.2)
        a = Arrow(to3(O), to3(O + s * B[:, 0]), buff=0, color=TEAL, stroke_width=6, max_tip_length_to_length_ratio=0.2)
        b = Arrow(to3(O), to3(O + s * B[:, 1]), buff=0, color=ROSE, stroke_width=6, max_tip_length_to_length_ratio=0.2)
        la = M(r"\mathbf a", 40, TEAL).next_to(a, DOWN, buff=0.1)
        lb = M(r"\mathbf b", 40, ROSE).next_to(b.get_end(), LEFT, buff=0.12)
        self.go(GrowArrow(a), GrowArrow(b), FadeIn(la), FadeIn(lb), at="f_trace|1", dur=1.2)

        # a rotation (a sixth of a turn) maps the lattice onto itself
        Rc = rot_matrix(np.pi / 3)
        Rf = np.linalg.inv(B) @ Rc @ B
        R = np.rint(Rf).astype(int)
        assert np.allclose(Rf, R)
        ghost = VGroup(*[Dot(d.get_center(), 0.05, color=TEAL).set_opacity(0.8 * _op(d.get_fill_opacity()))
                         for d in dots])
        self.add(ghost)
        self.go(Rotate(ghost, np.pi / 3, about_point=to3(O)), at="f_trace|2", dur=2.0, rate_func=EASE)
        self.go(FadeOut(ghost), dur=0.5)
        Ra = Arrow(to3(O), to3(O + s * (B @ R[:, 0])), buff=0, color=TEAL, stroke_width=4,
                   max_tip_length_to_length_ratio=0.2).set_opacity(0.6)
        Rb = Arrow(to3(O), to3(O + s * (B @ R[:, 1])), buff=0, color=ROSE, stroke_width=4,
                   max_tip_length_to_length_ratio=0.2).set_opacity(0.6)
        img = M(r"R\mathbf a = \mathbf a + \mathbf b,\qquad R\mathbf b = -\mathbf a", 40, IVORY).move_to(to3((2.9, 2.3)))
        self.go(GrowArrow(Ra), GrowArrow(Rb), FadeIn(img), at="f_trace|3", dur=1.0)
        grid = IntegerMatrix(R.tolist(), element_to_mobject_config={"font_size": 52}, h_buff=1.0)
        grid.set_color(IVORY)
        mat = VGroup(M("R =", 52, IVORY), grid).arrange(RIGHT, buff=0.25).move_to(to3((2.9, 0.6)))
        whole = T("whole numbers only", 28, GOLD).next_to(mat, DOWN, buff=0.3)
        self.go(FadeIn(mat), FadeIn(whole), dur=1.0)
        ent = grid.get_entries()
        diag = VGroup(*[SurroundingRectangle(ent[i], color=GOLD, buff=0.1, stroke_width=2.5) for i in (0, 3)])
        tr = M(r"\operatorname{tr} R = %d + %d = %d" % (R[0, 0], R[1, 1], R[0, 0] + R[1, 1]), 44, GOLD)
        tr.move_to(to3((2.9, -1.25)))
        self.go(Create(diag), FadeOut(whole), FadeIn(tr), at="f_trace|4", dur=1.0)
        eq = M(r"\operatorname{tr} R = 2\cos\frac{360^\circ}{n} \in \mathbb{Z}", 56, GOLD).move_to(to3((2.9, -1.2)))
        note = T("(the trace is the same in any coordinates)", 24, IVORY).set_opacity(0.6).next_to(eq, DOWN, buff=0.18)
        self.go(ReplacementTransform(tr, eq), FadeIn(note), at="f_trace|5", dur=1.4)

        # which whole numbers?
        others = VGroup(dots, a, b, la, lb, Ra, Rb, img, mat, diag, note)
        self.go(FadeOut(others), eq.animate.scale(0.9).move_to(UP * 3.15), at="f_values", dur=1.2)
        u, y0 = 2.5, 0.3
        X = lambda v: to3((u * v, y0))  # noqa: E731
        axis = Line(X(-2.45), X(2.45), color=IVORY, stroke_width=2.5, stroke_opacity=0.7)
        ticks = VGroup(*[VGroup(Line(X(k) + DOWN * 0.12, X(k) + UP * 0.12, color=IVORY, stroke_width=2.5),
                                M(str(k), 36, IVORY).move_to(X(k) + UP * 0.55)) for k in range(-2, 3)])
        self.go(Create(axis), FadeIn(ticks), dur=1.0)
        spots = VGroup(*[Dot(X(k), 0.11, color=GOLD) for k in range(-2, 3)])
        self.go(LaggedStart(*[FadeIn(d, scale=2) for d in spots], lag_ratio=0.25), dur=2.0)
        rows = {-2: 2, -1: 3, 0: 4, 1: 6, 2: 1}
        below = {}
        for k, n in rows.items():
            mk = (centre_marker(n, 0.2, GOLD) if n > 1 else Dot(radius=0.0001).set_opacity(0))
            lab = M(r"n = %d" % n, 40, GOLD)
            g = VGroup(mk, lab).arrange(DOWN, buff=0.25).move_to(X(k) + DOWN * 1.25)
            below[k] = g
        self.go(LaggedStart(*[FadeIn(below[k], shift=UP * 0.1) for k in (-2, -1, 0, 1)], lag_ratio=0.35),
                at="f_values|1", dur=2.0)
        none = T("no turn", 24, IVORY).set_opacity(0.7).next_to(below[2][1], DOWN, buff=0.12)
        self.go(FadeIn(below[2]), FadeIn(none), at="f_values|2", dur=0.8)
        v5 = 2 * np.cos(2 * np.pi / 5)
        pin = VGroup(Line(X(v5) + DOWN * 0.18, X(v5) + UP * 0.18, color=ROSE, stroke_width=5),
                     centre_marker(5, 0.17, ROSE).move_to(X(v5) + UP * 1.25))
        lab5 = M(r"n = 5:\ 2\cos 72^\circ \approx %.3f" % v5, 36, ROSE).move_to(X(v5) + UP * 1.95)
        self.go(FadeIn(pin), FadeIn(lab5), at="f_values|3", dur=1.0)
        nope = T("not a whole number", 28, ROSE).next_to(pin[1], RIGHT, buff=0.35)
        self.go(FadeIn(nope), dur=0.6)
        self.finish()
