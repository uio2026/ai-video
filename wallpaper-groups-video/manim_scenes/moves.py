"""Chapter I · Moves that change nothing: the four isometries, why only four,
and how symmetries combine into a group."""
from manim import (
    Arc, ApplyMatrix, Arrow, Create, CurvedArrow, DashedLine, FadeIn, FadeOut,
    GrowArrow, GrowFromCenter, Indicate, LaggedStart, Line, Rotate, RoundedRectangle,
    Transform, ValueTracker, Write, rate_functions,
)

from manim_scenes.common import *  # noqa: F401,F403

EASE = rate_functions.ease_in_out_sine
FLOOR = (-6.7, 6.7, -2.2, 2.95)      # where the endless floor shows


def reflect(mob, p, theta):
    """Animation: reflect mob in the line through p at angle theta."""
    return ApplyMatrix(reflect_matrix(theta), mob, about_point=to3(p), rate_func=EASE)


def reflect_point(x, p, theta):
    x, p = np.asarray(x, float)[:2], np.asarray(p, float)[:2]
    return reflect_matrix(theta) @ (x - p) + p


def mirror_line(p, theta, box, color=GOLD, width=3):
    a, b = clip_line(p, (np.cos(theta), np.sin(theta)), box)
    return Line(a, b, color=color, stroke_width=width)


def panel(x, w=3.2, y0=-2.0, y1=2.45):
    return RoundedRectangle(width=w, height=y1 - y0, corner_radius=0.18, stroke_color=DIM,
                            stroke_width=1.5, stroke_opacity=0.6).move_to(to3((x, (y0 + y1) / 2)))


def floor_of_flags(color=GOLD, tiles=False):
    f = flag(0.5, color=color)
    pat = pattern("p1", f, scale=1.35, origin=(0.25, 0.15), region=(-8.5, 8.5, -4.5, 4.5),
                  anchor=(0.3, 0.1), reach=9)
    if tiles:                                  # faint tile edges, one rhomb per flag
        B = groups.BASIS["obl"] * 1.35
        for c in list(pat.submobjects):
            o = c.anchor_pt - B @ np.array([0.3, 0.1])
            edges = VGroup(*[Line(to3(o + B @ u), to3(o + B @ w_), color=DIM, stroke_width=1.5, stroke_opacity=0.55)
                             for u, w_ in [((0, 0), (1, 0)), ((0, 0), (0, 1))]])
            c.add(edges)
    remember_opacity(pat)
    pat._level = 1.0
    pat.add_updater(fade_updater(FLOOR, margin=1.3))
    pat.update()
    return pat


class MovesFour(Shot):
    shot = "moves_four"

    def construct(self):
        # --- a floor that goes on forever; pick it up, move it, put it down
        floor = floor_of_flags(tiles=True)
        floor._level = 0.0
        floor.update()
        self.add(floor)
        lvl = ValueTracker(0.0)
        floor.add_updater(lambda m: setattr(m, "_level", lvl.get_value()))
        self.go(lvl.animate.set_value(1.0), dur=2.5, rate_func=EASE)

        ghost = floor_of_flags(color=TEAL)
        for leaf in ghost.get_family():
            if hasattr(leaf, "_base_fill"):
                leaf._base_fill *= 0.75
                leaf._base_stroke *= 0.75
        ghost._level = 0.0
        glvl = ValueTracker(0.0)
        ghost.add_updater(lambda m: setattr(m, "_level", glvl.get_value()))
        ghost.update()
        self.add(ghost)
        B = groups.BASIS["obl"] * 1.35
        lift = 0.22
        self.go(glvl.animate.set_value(0.9), ghost.animate.shift(UP * lift).scale(1.015),
                at="m_move|1", dur=0.7, rate_func=EASE)
        self.go(ghost.animate.shift(to3(B @ [1, 1])), dur=1.4, rate_func=EASE)
        self.go(ghost.animate.shift(DOWN * lift).scale(1 / 1.015), dur=0.6, rate_func=EASE)
        # nobody can tell: the copy disappears into the floor
        self.go(glvl.animate.set_value(0.0), at="m_move|2", dur=1.4, rate_func=EASE)
        self.remove(ghost)
        word = T("a symmetry: the pattern lands on itself", 34, GOLD).move_to(UP * 3.42)
        self.go(FadeIn(word, shift=DOWN * 0.15), at="m_move|3", dur=1.0)

        # --- rigid moves keep every distance
        self.go(lvl.animate.set_value(0.0), FadeOut(word), at="m_rigid", dur=1.2, rate_func=EASE)
        self.remove(floor)
        P = to3((-3.9, -1.75))
        f0 = flag(2.6).shift(P)
        Q = f0[1].get_vertices()[1]
        d0 = VGroup(DashedLine(P, Q, color=IVORY, stroke_width=2, dash_length=0.08),
                    Dot(P, 0.06, color=IVORY), Dot(Q, 0.06, color=IVORY))
        dl = M("d", 40).next_to(d0[0].get_center(), RIGHT + DOWN * 0.2, buff=0.12)
        self.go(FadeIn(f0), Create(d0), FadeIn(dl), dur=1.2)
        # a stretch changes distances: not allowed
        S = np.array([[1.5, 0.0], [0.0, 0.66]])
        st = VGroup(f0.copy(), d0.copy()).set_color(ROSE)
        self.add(st)
        self.go(st.animate.apply_matrix(S, about_point=P).shift(RIGHT * 5.6 + UP * 0.25), dur=1.4, rate_func=EASE)
        stl = T("stretched: distances change", 30, ROSE).move_to(to3((2.6, -2.15)))
        self.go(FadeIn(stl), dur=0.6)
        # a rigid move keeps them
        rg = VGroup(f0.copy(), d0.copy(), dl.copy())
        self.add(rg)
        self.go(FadeOut(st), FadeOut(stl), rg.animate.rotate(-0.5, about_point=P).shift(RIGHT * 5.6 + UP * 0.1),
                at="m_rigid|1", dur=1.4, rate_func=EASE)
        self.go(rg[0].animate.set_color(TEAL), rg[1].animate.set_color(TEAL), dur=0.3)
        same = T("rigid: every distance stays the same", 30, TEAL).move_to(to3((2.6, -2.15)))
        self.go(FadeIn(same), dur=0.5)
        iso = T("isometry", 50, GOLD).move_to(UP * 3.3)
        self.go(Write(iso), at="m_rigid|2", dur=1.2)

        # --- four kinds: four panels
        names = ["translation", "rotation", "reflection", "glide reflection"]
        xs = [-5.1, -1.7, 1.7, 5.1]
        heads = VGroup(*[T(n, 30, IVORY).move_to(to3((x, 2.85))) for n, x in zip(names, xs)])
        boxes = VGroup(*[panel(x) for x in xs])
        self.go(FadeOut(VGroup(f0, d0, dl, rg, same)), FadeOut(iso), at="m_rigid|3", dur=0.9)
        heads.set_opacity(0.35)
        self.go(LaggedStart(*[FadeIn(VGroup(b, h)) for b, h in zip(boxes, heads)], lag_ratio=0.25), dur=1.6)

        def light(i):
            return heads[i].animate.set_opacity(1).set_color(GOLD)

        # translation
        x0 = xs[0]
        ft = flag(1.15).shift(to3((x0 - 1.15, -1.25)))
        v = np.array([1.35, 1.25])
        tr = ft.copy().set_color(TEAL)
        self.add(ft)
        self.go(light(0), FadeIn(ft), at="m_translation", dur=0.6)
        arr = Arrow(to3((x0 - 1.15, -1.25)), to3(np.array((x0 - 1.15, -1.25)) + v), buff=0, color=IVORY,
                    stroke_width=3, max_tip_length_to_length_ratio=0.12)
        self.add(tr)
        self.go(GrowArrow(arr), tr.animate.shift(to3(v)), dur=1.4, rate_func=EASE)
        tip = ft[1].get_vertices()[1]
        arr2 = Arrow(tip, tip + to3(v), buff=0, color=IVORY, stroke_width=3, max_tip_length_to_length_ratio=0.12)
        top = ft[0].get_end()
        arr3 = Arrow(top, top + to3(v), buff=0, color=IVORY, stroke_width=3, max_tip_length_to_length_ratio=0.12)
        self.go(GrowArrow(arr2), GrowArrow(arr3), at="m_translation|1", dur=1.0)

        # rotation about a centre; a quarter turn; four-fold
        c = to3((xs[1], 0.35))
        fr = flag(0.85).shift(c + to3((0.18, 0.12)))
        self.go(light(1), FadeIn(fr), FadeIn(Dot(c, 0.06, color=IVORY)), at="m_rotation", dur=0.6)
        rr = fr.copy().set_color(TEAL)
        self.add(rr)
        arc = Arc(radius=1.25, start_angle=0.75, angle=np.pi / 2, arc_center=c, color=IVORY, stroke_width=2.5)
        arc.add_tip(tip_length=0.15)
        self.go(Rotate(rr, np.pi / 2, about_point=c), Create(arc), dur=1.6, rate_func=EASE)
        wheel = VGroup(*[fr.copy().rotate(k * np.pi / 2, about_point=c) for k in range(4)])
        self.go(FadeOut(rr), FadeIn(wheel[1:]), at="m_rotation|1", dur=0.8)
        self.go(Rotate(wheel, np.pi / 2, about_point=c), dur=1.6, rate_func=EASE)
        sq = centre_marker(4, 0.17, GOLD).move_to(c)
        lab4 = T("four-fold centre", 26, GOLD).move_to(to3((xs[1], -1.6)))
        self.go(FadeIn(sq, scale=0.5), FadeIn(lab4), at="m_rotation|2", dur=0.8)

        # reflection
        xm = xs[2]
        mir = Line(to3((xm, -1.75)), to3((xm, 2.2)), color=GOLD, stroke_width=3)
        fm = flag(1.05).shift(to3((xm - 1.15, -0.4)))
        self.go(light(2), Create(mir), FadeIn(fm), at="m_reflection", dur=0.8)
        im = fm.copy().set_color(TEAL)
        self.add(im)
        self.go(reflect(im, (xm, 0), np.pi / 2), dur=1.6)
        labm = T("mirror", 26, GOLD).move_to(to3((xm, -1.6))).shift(RIGHT * 0.75)

        self.go(FadeIn(labm), dur=0.5)

        # glide reflection; footprints
        xg, yg = xs[3], 0.35
        ax = dashed((xg - 1.45, yg), (xg + 1.45, yg), color=TEAL, width=3)
        fg = flag(0.8).shift(to3((xg - 1.15, yg + 0.12)))
        self.go(light(3), Create(ax), FadeIn(fg), at="m_glide", dur=0.8)
        ig = fg.copy().set_color(TEAL)
        self.add(ig)
        self.go(reflect(ig, (xg, yg), 0.0), dur=1.0)
        self.go(ig.animate.shift(RIGHT * 1.5), dur=1.0, rate_func=EASE)
        self.go(fg.animate.set_opacity(0.0), ig.animate.set_opacity(0.0), at="m_glide|2", dur=0.6)
        steps = VGroup()
        for k in range(5):
            left = k % 2 == 0
            fp = footprint(0.62, IVORY, left=left).rotate(-np.pi / 2, about_point=ORIGIN)
            fp.move_to(to3((xg - 1.15 + 0.58 * k, yg + (0.36 if left else -0.36))))
            steps.add(fp)
        self.go(FadeIn(steps[0], scale=0.9), dur=0.5)
        self.go(FadeIn(steps[1], scale=0.9), dur=0.5)
        rest = self.t("end") - self.frame / FPS - 0.3
        gap = max(0.3, min(0.5, rest / 3))
        for k in range(2, 5):
            self.go(FadeIn(steps[k], scale=0.9), at="m_glide|3" if k == 2 else None, dur=gap)
        self.finish()


class MovesWhy(Shot):
    shot = "moves_why"

    def construct(self):
        title = T("Why only these four?", 40, GOLD).move_to(UP * 3.4)
        self.go(FadeIn(title, shift=DOWN * 0.15), dur=1.0)

        h = 2.0
        foot = np.array([-4.6, -1.7])
        F = flag(h).shift(to3(foot))
        pts = [foot, foot + [0, h], foot + [0.62 * h, 0.86 * h]]           # A, B, C
        c_mirror, dx = 0.0, 7.0

        def f(x):                                                           # a glide reflection
            x = np.asarray(x, float)[:2]
            return np.array([x[0] + dx, 2 * c_mirror - x[1]])
        img = [f(p) for p in pts]
        names = "ABC"
        dots = VGroup(*[Dot(to3(p), 0.075, color=GOLD) for p in pts])
        labs = VGroup(*[M(n, 34, GOLD).next_to(to3(p), d, buff=0.12)
                        for n, p, d in zip(names, pts, [LEFT, LEFT, RIGHT])])
        self.go(FadeIn(F), at="m_why|1", dur=0.6)
        self.go(FadeIn(dots), FadeIn(labs), dur=0.6)
        idots = VGroup(*[Dot(to3(p), 0.075, color=TEAL) for p in img])
        ilabs = VGroup(*[M(n + "'", 34, TEAL).next_to(to3(p), d, buff=0.12)
                         for n, p, d in zip(names, img, [LEFT, LEFT, RIGHT])])
        arrows = VGroup(*[CurvedArrow(to3(p) + RIGHT * 0.15, to3(q) + LEFT * 0.15, angle=-0.35, color=DIM,
                                      stroke_width=2, stroke_opacity=0.7, tip_length=0.15) for p, q in zip(pts, img)])
        self.go(LaggedStart(*[Create(a) for a in arrows], lag_ratio=0.2), FadeIn(idots), FadeIn(ilabs), dur=1.6)
        tri = Polygon(*[to3(p) for p in pts], color=GOLD, stroke_width=2, fill_opacity=0)
        itri = Polygon(*[to3(p) for p in img], color=TEAL, stroke_width=2, fill_opacity=0)
        self.go(Create(tri), Create(itri), FadeOut(arrows), at="m_why|2", dur=1.0)

        # a fourth point is fixed by its distances to A, B, C
        Ppt = foot + np.array([0.44 * h, 0.2 * h])
        Pimg = f(Ppt)
        pdot = Dot(to3(Ppt), 0.07, color=ROSE)
        spokes = VGroup(*[Line(to3(Ppt), to3(p), color=ROSE, stroke_width=1.5, stroke_opacity=0.7) for p in pts])
        circles = VGroup(*[Circle(radius=np.linalg.norm(Ppt - p), arc_center=to3(q), color=ROSE,
                                  stroke_width=1.5, stroke_opacity=0.55) for p, q in zip(pts, img)])
        self.go(FadeIn(pdot), Create(spokes), FadeOut(title), at="m_why|3", dur=0.6)
        self.go(Create(circles), dur=0.9)
        pimg = Dot(to3(Pimg), 0.08, color=ROSE)
        Fimg = flag(h, color=TEAL).apply_matrix([[1, 0], [0, -1]], about_point=ORIGIN).shift(to3(f(foot)))
        self.go(FadeIn(pimg, scale=2), FadeIn(Fimg), dur=0.6)

        # ...and built from at most three reflections
        self.go(FadeOut(VGroup(circles, spokes, pdot, pimg, tri, itri)), at="m_why|4", dur=0.5)
        box = (-6.9, 6.9, -2.45, 3.0)
        cur = [np.array(p) for p in pts]
        mover = VGroup(F.copy(), *[d.copy() for d in dots]).set_color(IVORY)
        self.add(mover)
        mirrors = VGroup()
        k = 0
        for i in range(3):
            if np.allclose(cur[i], img[i]):
                continue
            a, b = cur[i], img[i]
            mid, d = (a + b) / 2, b - a
            theta = np.arctan2(d[1], d[0]) + np.pi / 2
            ln = mirror_line(mid, theta, box, ROSE, 2.5)
            num = T(str(k + 1), 24, ROSE).move_to(ln.get_end() + to3((-0.25 if ln.get_end()[0] > 0 else 0.25, -0.25)))
            mirrors.add(VGroup(ln, num))
            self.go(Create(ln), FadeIn(num), dur=0.4)
            self.go(reflect(mover, mid, theta), dur=0.7)
            cur = [reflect_point(p, mid, theta) for p in cur]
            k += 1
        self.go(mover.animate.set_color(TEAL), dur=0.4)

        # compositions of reflections
        self.go(FadeOut(VGroup(F, dots, labs, idots, ilabs, Fimg, mover, mirrors)),
                at="m_compose", dur=0.6)
        xs = [-4.6, 0.0, 4.6]
        heads = VGroup(*[T(s, 30, IVORY).move_to(to3((x, 2.85)))
                         for s, x in zip(["parallel mirrors", "crossing mirrors", "three mirrors"], xs)])
        boxes = VGroup(*[panel(x, w=4.2, y0=-1.9) for x in xs])
        self.go(FadeIn(boxes[0]), FadeIn(heads[0]), dur=0.5)

        # parallel: a translation by twice the gap
        m1, m2, yb = -5.2, -4.4, -0.9
        L1 = Line(to3((m1, -1.15)), to3((m1, 2.2)), color=GOLD, stroke_width=3)
        L2 = L1.copy().set_x(m2)
        fa = flag(1.0).shift(to3((-6.25, yb)))
        self.go(Create(L1), Create(L2), FadeIn(fa), dur=0.7)
        s1 = fa.copy().set_color(IVORY).set_opacity(0.6)
        self.add(s1)
        self.go(reflect(s1, (m1, 0), np.pi / 2), dur=0.9)
        s2 = s1.copy().set_color(TEAL).set_opacity(1)
        self.add(s2)
        self.go(reflect(s2, (m2, 0), np.pi / 2), s1.animate.set_opacity(0.25), dur=0.9)
        ar = Arrow(to3((-6.25, yb - 0.35)), to3((-6.25 + 2 * (m2 - m1), yb - 0.35)), buff=0, color=IVORY,
                   stroke_width=3, max_tip_length_to_length_ratio=0.2)
        r1 = T("= translation", 28, TEAL).move_to(to3((xs[0], -1.6)))
        self.go(GrowArrow(ar), FadeIn(r1), dur=0.6)

        # crossing: a rotation by twice the angle
        self.go(FadeIn(boxes[1]), FadeIn(heads[1]), at="m_compose|1", dur=0.4)
        c = np.array([xs[1], 0.35])
        th1, th2 = np.pi / 2, np.pi / 2 + np.radians(36)
        K1, K2 = (mirror_line(c, th, (xs[1] - 1.9, xs[1] + 1.9, -1.2, 1.9), GOLD) for th in (th1, th2))
        fb = flag(0.9).shift(to3(c + (0.25, -0.15)))
        self.go(Create(K1), Create(K2), FadeIn(fb), dur=0.6)
        t1 = fb.copy().set_color(IVORY).set_opacity(0.6)
        self.add(t1)
        self.go(reflect(t1, c, th1), dur=0.8)
        t2 = t1.copy().set_color(TEAL).set_opacity(1)
        self.add(t2)
        self.go(reflect(t2, c, th2), t1.animate.set_opacity(0.25), dur=0.8)
        arc = Arc(radius=1.05, start_angle=-0.1, angle=np.radians(72), arc_center=to3(c), color=IVORY, stroke_width=2.5)
        arc.add_tip(tip_length=0.14)
        r2 = T("= rotation", 28, TEAL).move_to(to3((xs[1], -1.6)))
        self.go(Create(arc), FadeIn(r2), dur=0.6)

        # three: a glide (or a reflection)
        yh, n1, n2 = 0.35, 4.3, 5.0
        H = Line(to3((xs[2] - 1.95, yh)), to3((xs[2] + 1.95, yh)), color=GOLD, stroke_width=3)
        V1 = Line(to3((n1, -1.15)), to3((n1, 2.1)), color=GOLD, stroke_width=3)
        V2 = V1.copy().set_x(n2)
        fc = flag(0.85).shift(to3((3.05, yh + 0.15)))
        self.go(FadeIn(boxes[2]), FadeIn(heads[2]), Create(H), Create(V1), Create(V2), FadeIn(fc),
                at="m_compose|2", dur=0.6)
        u = fc.copy().set_color(IVORY).set_opacity(0.6)
        self.add(u)
        self.go(reflect(u, (0, yh), 0.0), dur=0.5)
        self.go(reflect(u, (n1, 0), np.pi / 2), dur=0.5)
        self.go(reflect(u, (n2, 0), np.pi / 2), dur=0.5)
        self.go(u.animate.set_color(TEAL).set_opacity(1), dur=0.3)
        H2 = dashed((xs[2] - 1.95, yh), (xs[2] + 1.95, yh), color=TEAL, width=3)
        r3 = T("= glide reflection", 28, TEAL).move_to(to3((xs[2], -1.6)))
        self.go(FadeIn(H2), FadeIn(r3), dur=0.4)

        line = T("translation  ·  rotation  ·  reflection  ·  glide reflection", 32, GOLD).move_to(DOWN * 2.27)
        self.go(FadeIn(line, shift=UP * 0.1), at="m_compose|3", dur=1.0)
        self.finish()


class MovesGroup(Shot):
    shot = "moves_group"

    def construct(self):
        title = T("Symmetries combine", 40, GOLD).move_to(UP * 3.4)
        self.go(FadeIn(title, shift=DOWN * 0.15), dur=1.0)
        sub = T("do one, then another: the result is a symmetry too", 28, IVORY).move_to(UP * 2.75)
        self.go(FadeIn(sub), at="m_combine|1", dur=1.0)
        xs = [-4.6, 0.0, 4.6]
        boxes = VGroup(*[panel(x, w=4.2, y1=2.2) for x in xs])

        # two quarter-turns
        c = to3((xs[0], 0.25))
        f1 = flag(0.85).shift(c + to3((0.18, 0.12)))
        self.go(FadeIn(boxes[0]), FadeIn(f1), FadeIn(Dot(c, 0.06, color=IVORY)), FadeIn(centre_marker(4, 0.15).move_to(c)),
                at="m_combine|2", dur=0.6)
        q1 = f1.copy().set_color(IVORY).set_opacity(0.55)
        self.add(q1)
        self.go(Rotate(q1, np.pi / 2, about_point=c), dur=0.7, rate_func=EASE)
        q2 = q1.copy().set_color(TEAL).set_opacity(1)
        self.add(q2)
        self.go(Rotate(q2, np.pi / 2, about_point=c), q1.animate.set_opacity(0.25), dur=0.7, rate_func=EASE)
        e1 = M(r"\tfrac14 + \tfrac14 = \tfrac12 \text{ turn}", 34, TEAL).move_to(to3((xs[0], -1.45)))
        self.go(FadeIn(e1), dur=0.5)

        # two glides along one axis
        yg = 0.3
        ax = dashed((xs[1] - 1.9, yg), (xs[1] + 1.9, yg), TEAL, 3)
        g0 = flag(0.75).shift(to3((xs[1] - 1.6, yg + 0.12)))

        def glide(m):
            return m.copy().apply_matrix([[1, 0], [0, -1]], about_point=to3((0, yg))).shift(RIGHT * 1.25)
        self.go(FadeIn(boxes[1]), Create(ax), FadeIn(g0), at="m_combine|3", dur=0.6)
        g1 = g0.copy().set_color(IVORY).set_opacity(0.55)
        self.add(g1)
        self.go(Transform(g1, glide(g1)), dur=0.8, rate_func=EASE)
        g2 = g1.copy().set_color(TEAL).set_opacity(1)
        self.add(g2)
        self.go(Transform(g2, glide(g2)), g1.animate.set_opacity(0.25), dur=0.8, rate_func=EASE)
        tr = Arrow(to3((xs[1] - 1.6, yg + 1.3)), to3((xs[1] + 0.9, yg + 1.3)), buff=0, color=IVORY,
                   stroke_width=3, max_tip_length_to_length_ratio=0.1)
        e2 = T("= translation", 28, TEAL).move_to(to3((xs[1], -1.45)))
        self.go(GrowArrow(tr), FadeIn(e2), dur=0.6)

        # one mirror, twice
        xm = xs[2]
        mir = Line(to3((xm, -1.0)), to3((xm, 1.95)), color=GOLD, stroke_width=3)
        h0 = flag(0.95).shift(to3((xm - 1.25, -0.5)))
        self.go(FadeIn(boxes[2]), Create(mir), FadeIn(h0), at="m_combine|4", dur=0.6)
        h1 = h0.copy().set_color(TEAL)
        self.add(h1)
        self.go(reflect(h1, (xm, 0), np.pi / 2), dur=0.9)
        self.go(reflect(h1, (xm, 0), np.pi / 2), dur=0.9)
        e3 = T("= no move at all", 28, TEAL).move_to(to3((xs[2], -1.45)))
        self.go(FadeIn(e3), dur=0.5)

        # the symmetry group
        everything = [m for m in self.mobjects]
        self.go(*[FadeOut(m) for m in everything], at="m_group", dur=0.9)
        key = T("the symmetry group", 42, GOLD).move_to(UP * 3.52)
        key_in = FadeIn(key, shift=DOWN * 0.15)
        regions = [(-6.6, -0.7, -1.5, 2.6), (0.7, 6.6, -1.5, 2.6)]
        motifs = [flag(0.36), leaf_motif(0.34)]
        pats, marks = [], []
        for (x0, x1, y0, y1), mo in zip(regions, motifs):
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            pat = pattern("p4", mo, scale=1.25, origin=(cx, cy), region=(x0, x1, y0, y1),
                          anchor=(0.12, 0.08), reach=5)
            pats.append(pat)
            mk = VGroup()
            for xy, n in groups.elements("p4")["rotations"]:
                for i in range(-4, 5):
                    for j in range(-4, 5):
                        p = 1.25 * (np.asarray(xy) + [i, j]) + [cx, cy]
                        if x0 + 0.1 <= p[0] <= x1 - 0.1 and y0 + 0.1 <= p[1] <= y1 - 0.1:
                            mk.add(centre_marker(n, 0.11 if n == 4 else 0.085, GOLD if n == 4 else TEAL).move_to(to3(p)))
            marks.append(mk)
        self.go(key_in, FadeIn(pats[0], lag_ratio=0.02), at="m_group|1", dur=1.0)
        expl = T("every move that leaves the pattern unchanged", 28, IVORY).move_to(UP * 3.02)
        self.go(FadeIn(expl), LaggedStart(*[GrowFromCenter(m) for m in marks[0]], lag_ratio=0.03),
                at="m_group|2", dur=1.6)
        self.go(FadeIn(pats[1], lag_ratio=0.02), at="m_group|3", dur=1.0)
        self.go(LaggedStart(*[GrowFromCenter(m) for m in marks[1]], lag_ratio=0.03), at="m_group|4", dur=1.2)
        eq = M("=", 64, GOLD).move_to(to3((0, 0.62)))
        self.go(FadeIn(eq), Indicate(marks[0], color=GOLD, scale_factor=1.15),
                Indicate(marks[1], color=GOLD, scale_factor=1.15), dur=1.4)
        inf = T("infinitely many patterns", 32, IVORY).move_to(to3((-2.3, -2.05)))
        self.go(FadeIn(inf), at="m_group|5", dur=0.8)
        seventeen = VGroup(T("only", 32, IVORY), T("17", 54, GOLD), T("groups", 32, IVORY)).arrange(RIGHT, buff=0.18)
        seventeen[1].align_to(seventeen[0], DOWN)
        seventeen.move_to(to3((3.0, -2.0)))
        self.go(FadeIn(seventeen, shift=LEFT * 0.2), at="m_group|6", dur=1.0)
        self.finish()
