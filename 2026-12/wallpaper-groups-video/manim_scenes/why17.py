"""Chapter V · Why exactly seventeen: Conway's code, the costs of the magic
theorem, a budget of two, and the seventeen ways to spend it."""
from fractions import Fraction

from manim import (
    Create, FadeIn, FadeOut, GrowFromEdge, Indicate, LaggedStart, Rectangle, ReplacementTransform,
    Transform, Write, rate_functions,
)

from manim_scenes.common import *  # noqa: F401,F403

EASE = rate_functions.ease_in_out_sine
CORNER = "#9fe3df"
KIND_COLOR = {"o": IVORY, "*": TEAL, "x": ROSE, "gyr": GOLD, "cor": CORNER}


def tex_of(sym):
    """Conway symbol as TeX: o, *, x and digits."""
    return "".join({"o": r"\mathrm{o}", "*": r"{*}", "×": r"\times "}.get(c, c) for c in sym)


def features(sym):
    """[(kind, label tex, cost)] for each feature of an orbifold symbol."""
    out, starred = [], False
    for c in sym:
        if c == "o":
            out.append(("o", r"\mathrm{o}", Fraction(2)))
        elif c == "*":
            out.append(("*", r"{*}", Fraction(1)))
            starred = True
        elif c == "×":
            out.append(("x", r"\times", Fraction(1)))
        else:
            n = int(c)
            out.append(("cor", c, Fraction(n - 1, 2 * n)) if starred else ("gyr", c, Fraction(n - 1, n)))
    assert sum(f[2] for f in out) == groups.orbifold_cost(sym), sym
    return out


def frac_tex(f):
    f = Fraction(f)
    return str(f.numerator) if f.denominator == 1 else r"\tfrac{%d}{%d}" % (f.numerator, f.denominator)


def cost_bar(sym, x0, y, unit, h=0.55, labels=True, size=30, mark=None):
    """Segments of a cost bar for sym, starting at x0, one segment per feature."""
    segs = VGroup()
    x = x0
    for kind, lab, c in features(sym):
        w = float(c) * unit
        col = ROSE if lab == mark else KIND_COLOR[kind]
        r = Rectangle(width=w, height=h, stroke_color=BG, stroke_width=2, fill_color=col,
                      fill_opacity=0.9).move_to(to3((x + w / 2, y)))
        if labels:
            r.add(M(frac_tex(c), size, BG).move_to(r.get_center()))
        segs.add(r)
        x += w
    return segs


def budget(x0, y, unit, h=0.55, ticks=True):
    """Outline of a bar of length 2 with tick marks 0, 1, 2."""
    box = Rectangle(width=2 * unit, height=h, stroke_color=IVORY, stroke_width=2,
                    fill_opacity=0).move_to(to3((x0 + unit, y)))
    g = VGroup(box)
    if ticks:
        for k in range(3):
            g.add(M(str(k), 30, IVORY).set_opacity(0.8).move_to(to3((x0 + k * unit, y - h / 2 - 0.3))))
    return g


class Why17Cost(Shot):
    shot = "why17_cost"

    def construct(self):
        # Conway's code: 4*2 read feature by feature
        sym = MathTex(r"4", r"{*}", r"2", font_size=150, color=IVORY).move_to(UP * 1.55)
        sub = T("p4g", 30, IVORY).set_opacity(0.6).next_to(sym, DOWN, buff=0.25)
        self.go(FadeIn(sym, scale=0.9), FadeIn(sub), dur=1.2)
        star_l = T("a star: mirrors", 30, TEAL).move_to(to3((0, -0.55)))
        self.go(sym[1].animate.set_color(TEAL), FadeIn(star_l), FadeOut(sub), at="w_conway|1", dur=0.8)
        g_l = T("before the star:\nrotation centre off mirrors", 28, GOLD, line_spacing=0.8).move_to(to3((-4.3, 1.4)))
        self.go(sym[0].animate.set_color(GOLD), FadeIn(g_l, shift=RIGHT * 0.15), at="w_conway|2", dur=0.8)
        c_l = T("after the star:\ncorner where mirrors meet", 28, CORNER, line_spacing=0.8).move_to(to3((4.3, 1.4)))
        self.go(sym[2].animate.set_color(CORNER), FadeIn(c_l, shift=LEFT * 0.15), at="w_conway|3", dur=0.8)
        o_l = VGroup(M(r"\mathrm{o}", 70, IVORY), T("a handle", 30, IVORY)).arrange(RIGHT, buff=0.35)
        x_l = VGroup(M(r"\times", 70, ROSE), T("a cross: Conway's “miracle”", 30, ROSE)).arrange(RIGHT, buff=0.35)
        o_l.move_to(to3((-3.4, -1.75)))
        x_l.move_to(to3((2.6, -1.75)))
        self.go(FadeIn(o_l, shift=UP * 0.1), at="w_conway|4", dur=0.8)
        self.go(FadeIn(x_l, shift=UP * 0.1), dur=0.8)

        # the magic theorem: a cost for each feature
        self.go(*[FadeOut(m) for m in (sym, star_l, g_l, c_l, o_l, x_l)], at="w_cost", dur=0.8)
        title = T("Conway's magic theorem", 40, GOLD).move_to(UP * 3.4)
        self.go(Write(title), dur=1.0)
        rows_spec = [
            (r"\mathrm{o}", "handle", r"2", IVORY),
            (r"{*}", "star (mirrors)", r"1", TEAL),
            (r"\times", "cross (miracle)", r"1", ROSE),
            (r"n", "rotation centre", r"\tfrac{n-1}{n}", GOLD),
            (r"{*}\,n", "mirror corner", r"\tfrac{n-1}{2n}", CORNER),
        ]
        rows = VGroup()
        for k, (s_, name, c, col) in enumerate(rows_spec):
            y = 2.25 - 0.82 * k
            rows.add(VGroup(M(s_, 46, col).move_to(to3((-5.8, y))),
                            T(name, 28, IVORY).move_to(to3((-5.15, y)), aligned_edge=LEFT),
                            M(c, 44, col).move_to(to3((-0.9, y)))))
        for r_ in rows:
            r_[1].align_to(to3((-5.2, 0)), LEFT)
        head = VGroup(T("feature", 24, IVORY).set_opacity(0.6).move_to(to3((-4.6, 2.85))),
                      T("cost", 24, IVORY).set_opacity(0.6).move_to(to3((-0.9, 2.85))))
        self.go(FadeIn(head), at="w_cost|1", dur=0.6)
        self.go(LaggedStart(*[FadeIn(r_, shift=RIGHT * 0.1) for r_ in rows[:3]], lag_ratio=0.4), at="w_cost|2", dur=1.8)
        self.go(FadeIn(rows[3], shift=RIGHT * 0.1), at="w_cost|3", dur=0.8)
        self.go(FadeIn(rows[4], shift=RIGHT * 0.1), at="w_cost|4", dur=0.8)

        # a budget of exactly two
        x0, unit = 0.35, 2.6
        y1, y2 = 1.15, -1.05
        bud = budget(x0, y1, unit)
        need = T("for a wallpaper pattern, the costs add up to", 24, IVORY).move_to(to3((3.1, 2.45)))
        self.go(FadeIn(need), Create(bud[0]), FadeIn(bud[1:]), at="w_two", dur=1.2)
        two = M(r"= 2", 52, GOLD).next_to(bud[0], RIGHT, buff=0.15)
        self.go(FadeIn(two, scale=1.3), at="w_two|1", dur=0.8)
        edge = Line(to3((x0 + 2 * unit, y1 - 0.45)), to3((x0 + 2 * unit, y1 + 0.45)), color=GOLD, stroke_width=5)
        self.go(Create(edge), Indicate(two, color=GOLD, scale_factor=1.2), at="w_two|2", dur=1.2)

        # 632 and *632
        self.go(FadeOut(need), dur=0.5, at="w_example")
        lab1 = M(tex_of("632"), 46, IVORY).move_to(to3((x0 + unit, 2.25)))
        self.go(FadeIn(lab1), dur=0.6)
        bar1 = cost_bar("632", x0, y1, unit)
        for seg in bar1:
            self.go(GrowFromEdge(seg, LEFT), dur=0.8, rate_func=EASE)
        self.go(Indicate(two, color=GOLD, scale_factor=1.2), dur=0.8)
        bud2 = budget(x0, y2, unit)
        lab2 = M(tex_of("*632"), 46, IVORY).move_to(to3((x0 + unit, 0.1)))
        two2 = M(r"= 2", 52, GOLD).next_to(bud2[0], RIGHT, buff=0.15)
        bar2 = cost_bar("*632", x0, y2, unit)
        self.go(FadeIn(lab2), Create(bud2[0]), FadeIn(bud2[1:]), at="w_example|1", dur=0.8)
        self.go(GrowFromEdge(bar2[0], LEFT), dur=0.9, rate_func=EASE)
        self.hold("w_example|2")
        for seg in bar2[1:]:
            self.go(GrowFromEdge(seg, LEFT), dur=0.7, rate_func=EASE)
        self.go(FadeIn(two2, scale=1.3), dur=0.6)
        self.finish()


class Why17Count(Shot):
    shot = "why17_count"

    def construct(self):
        q = T("How many wallpaper groups?", 44, IVORY).move_to(UP * 2.6)
        self.go(FadeIn(q, shift=DOWN * 0.1), dur=1.0)
        pz = T("= how many ways can the costs make exactly 2?", 34, GOLD).move_to(UP * 1.7)
        self.go(FadeIn(pz), at="w_count|2", dur=1.0)
        x0, unit, y = -4.0, 4.0, 0.2
        bud = budget(x0, y, unit, h=0.6)
        self.go(Create(bud[0]), FadeIn(bud[1:]), dur=0.8)
        # the cheapest feature is a corner of order 2, a quarter: at most eight fit
        q4 = VGroup(*[Rectangle(width=unit / 4, height=0.6, stroke_color=BG, stroke_width=2, fill_color=CORNER,
                                fill_opacity=0.85).move_to(to3((x0 + unit / 8 + k * unit / 4, y)))
                      for k in range(8)])
        least = M(r"\text{every feature costs at least } \tfrac14 \;\Rightarrow\; \text{at most 8 features}", 36,
                  IVORY).move_to(DOWN * 1.45)
        self.go(LaggedStart(*[GrowFromEdge(b, LEFT) for b in q4], lag_ratio=0.25), FadeIn(least),
                at="w_count|3", dur=2.4)

        # every solution: seventeen
        self.go(*[FadeOut(m) for m in (q, pz, bud, q4, least)], at="w_count|4", dur=0.7)
        sigs = groups.enumerate_signatures()
        iuc = {g.conway: g.iuc for g in groups.GROUPS.values()}
        cols, dx = 6, 2.18
        cells = VGroup()
        for k, s_ in enumerate(sigs):
            r, c = divmod(k, cols)
            n_in_row = min(cols, len(sigs) - r * cols)
            cx = (c - (n_in_row - 1) / 2) * dx
            cy = 2.6 - 1.62 * r
            sym = M(tex_of(s_), 40, IVORY).move_to(to3((cx, cy + 0.28)))
            bar = cost_bar(s_, cx - 0.8, cy - 0.2, 0.8, h=0.24, labels=False)
            name = T(iuc[s_], 26, GOLD).move_to(to3((cx, cy - 0.6)))
            cells.add(VGroup(sym, bar, name))
        self.go(LaggedStart(*[FadeIn(VGroup(cl[0], cl[1]), shift=UP * 0.1) for cl in cells], lag_ratio=0.15),
                dur=3.6)
        count = VGroup(T("17", 64, GOLD), T("solutions, 17 groups", 32, IVORY)).arrange(RIGHT, buff=0.3)
        count[1].align_to(count[0], DOWN)
        count.move_to(to3((0, -1.95)))
        self.go(LaggedStart(*[FadeIn(cl[2]) for cl in cells], lag_ratio=0.1), at="w_count|5", dur=2.2)
        self.go(FadeIn(count, scale=1.4), dur=0.8)

        # no five-fold centre completes the sum
        home = cells.get_center()
        self.go(cells.animate.scale(0.58).move_to(UP * 2.55), FadeOut(count), at="w_restriction", dur=1.4)
        tries = ["532", "542", "*552"]
        xs0, un = -2.6, 2.7
        rows = VGroup()
        for k, s_ in enumerate(tries):
            yy = 0.45 - 0.95 * k
            lab = M(tex_of(s_), 40, ROSE).move_to(to3((xs0 - 1.1, yy)))
            frame = Rectangle(width=2 * un, height=0.42, stroke_color=IVORY, stroke_width=1.5,
                              fill_opacity=0).move_to(to3((xs0 + un, yy)))
            bar = cost_bar(s_, xs0, yy, un, h=0.42, labels=False, mark="5")
            tot = groups.orbifold_cost(s_)
            val = M(r"= %s %s 2" % (frac_tex(tot), "<" if tot < 2 else ">"), 36, ROSE)
            val.move_to(to3((xs0 + 2 * un + 1.55, yy)))
            rows.add(VGroup(lab, frame, bar, val))
        mark = Line(to3((xs0 + 2 * un, 0.75)), to3((xs0 + 2 * un, -2.2)), color=GOLD, stroke_width=3)
        self.go(Create(mark), at="w_restriction|1", dur=0.6)
        for r_ in rows:
            self.go(FadeIn(r_[0]), Create(r_[1]), LaggedStart(*[GrowFromEdge(b, LEFT) for b in r_[2]], lag_ratio=0.4),
                    dur=0.8)
            self.go(FadeIn(r_[3]), dur=0.3)
        self.go(FadeOut(rows), FadeOut(mark), at="w_restriction|2", dur=0.6)
        self.go(cells.animate.scale(1 / 0.58).move_to(home), dur=1.2, rate_func=EASE)
        self.go(LaggedStart(*[Indicate(cl[2], color=GOLD, scale_factor=1.25) for cl in cells], lag_ratio=0.06),
                dur=2.0)
        self.finish()
