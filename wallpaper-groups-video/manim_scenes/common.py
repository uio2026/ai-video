"""Shared pieces of the Manim shots: shot clock, beats, palette, motifs, patterns.

Every shot is a `Shot` scene. Its length is fixed by the narration: it runs
from the time of its start spot to the time of its end spot (see
`render_manim.SHOTS` and `timeline.when`). Scenes place their animations on
*beats*, the times (seconds from the shot start) at which each caption of the
narration begins, so that the picture shows what is said when it is said.
"""
import os
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

FILM = Path(__file__).resolve().parent.parent
if str(FILM) not in sys.path:
    sys.path.insert(0, str(FILM))

import groups  # noqa: E402
import timeline  # noqa: E402  (chdirs to the film folder)
from script import LINES  # noqa: E402
from style import PALETTE, SAFE_BOTTOM  # noqa: E402

from manim import (  # noqa: E402
    DOWN, LEFT, ORIGIN, RIGHT, UP, Circle, DashedVMobject, Dot, Line,
    MathTex, Polygon, RegularPolygon, Scene, Text, VGroup, VMobject, ArcBetweenPoints,
    config,
)

FPS = timeline.FPS
BG = PALETTE["indigo"]
GOLD = PALETTE["gold"]
TEAL = PALETTE["teal"]
ROSE = PALETTE["rose"]
IVORY = PALETTE["ivory"]
DIM = "#59607e"          # quiet grey-blue for guides and faded marks
FONT = "Source Serif 4"  # family name of style.FONT_EN, registered by render_manim

# Manim's frame is 8 units tall; captions own the bottom SAFE_BOTTOM of it.
FRAME_H = 8.0
SAFE_Y = -FRAME_H / 2 + FRAME_H * SAFE_BOTTOM   # nothing visible below this line
TOP_Y = FRAME_H / 2


# ------------------------------------------------------------------ timing
def shot_span(shot_id):
    """(start, end) of a shot in film seconds."""
    from render_manim import SHOTS

    _, _, a, b = SHOTS[shot_id]
    return timeline.when(a), timeline.when(b)


def shot_frames(shot_id):
    a, b = shot_span(shot_id)
    return round((b - a) * FPS)


def beats(shot_id):
    """{spot: seconds from shot start} for every caption start and line end
    ("key", "key|n", "key>") that falls inside the shot, plus "end"."""
    a, b = shot_span(shot_id)
    dur = shot_frames(shot_id) / FPS
    out = {}
    for x in LINES:
        key = x["key"]
        n = len(x["en"].split("|"))
        for spot in [key] + [f"{key}|{k}" for k in range(1, n)] + [key + ">"]:
            t = timeline.when(spot)
            if a - 1e-6 <= t <= b + 1e-6:
                out[spot] = min(max(t - a, 0.0), dur)
    out["end"] = dur
    return out


class Shot(Scene):
    """A scene whose length equals its shot, to the frame.

    `go(...)` plays animations for a whole number of frames; `hold(beat)` waits
    (a frozen frame) until a beat; `finish()` pads to the exact shot length.
    The scene keeps its own frame count from the renderer clock, so small
    rounding never accumulates.
    """

    shot = None

    def setup(self):
        self.camera.background_color = BG
        self.b = beats(self.shot)
        self.total = shot_frames(self.shot)

    # clock
    @property
    def frame(self):
        return round(self.renderer.time * FPS)

    def t(self, spot, shift=0.0):
        """Beat time in seconds (accepts a number too)."""
        return (self.b[spot] if isinstance(spot, str) else spot) + shift

    def hold(self, spot, shift=0.0):
        """Freeze until the beat (no-op if we are already past it)."""
        target = min(round(self.t(spot, shift) * FPS), self.total)
        k = target - self.frame
        if k < -9:                      # more than 0.3 s late for a beat
            print(f"[{self.shot}] {spot} at {target / FPS:.2f} s reached late, at {self.frame / FPS:.2f} s",
                  file=sys.stderr)
        if k > 0:
            self.wait((k + 0.25) / FPS, frozen_frame=True)   # int((k+.25)) == k frames
        self.check_safe()

    def go(self, *anims, dur=1.0, at=None, by=None, **kw):
        """Optionally hold until `at`, then play for `dur` s (snapped to frames),
        cut short so as to end by `by` and never past the shot."""
        if at is not None:
            self.hold(at)
        k = max(1, round(dur * FPS))
        limit = self.total if by is None else min(self.total, round(self.t(by) * FPS))
        want = k
        k = min(k, limit - self.frame)
        if k < want:
            print(f"[{self.shot}] animation at {self.frame / FPS:.2f} s cut from {want} to {max(k, 0)} frames",
                  file=sys.stderr)
        if k > 0:
            self.play(*anims, run_time=(k - 0.5) / FPS, **kw)  # arange(0, k-.5) -> k frames
        else:
            self.jump(*anims)            # no time left: show the end state at once
        self.check_safe()

    def jump(self, *anims):
        """Apply animations instantly, without spending a frame."""
        from manim.animation.animation import prepare_animation

        for a in anims:
            a = prepare_animation(a)
            a._setup_scene(self)
            a.begin()
            a.interpolate(1)
            a.finish()
            a.clean_up_from_scene(self)

    def finish(self):
        self.hold("end")
        if self.frame != self.total:
            raise RuntimeError(f"{self.shot}: {self.frame} frames, expected {self.total}")

    def check_safe(self):
        """Nothing visible may sit in the caption band or off the frame."""
        hw = config.frame_width / 2
        for m in self.mobjects:
            for leaf in m.get_family():
                if not isinstance(leaf, VMobject) or not leaf.has_points():
                    continue
                vis = max(_op(leaf.get_stroke_opacity()) * (leaf.get_stroke_width() > 0),
                          _op(leaf.get_fill_opacity()))
                if vis < 0.03:
                    continue
                lo = leaf.get_bottom()[1]
                l, r = leaf.get_left()[0], leaf.get_right()[0]
                top = leaf.get_top()[1]
                if lo < SAFE_Y - 0.02 or top > TOP_Y + 0.02 or l < -hw - 0.02 or r > hw + 0.02:
                    raise RuntimeError(
                        f"{self.shot} @frame {self.frame}: {type(leaf).__name__} at "
                        f"x[{l:.2f},{r:.2f}] y[{lo:.2f},{top:.2f}] leaves the safe area")


def _op(v):
    try:
        return float(v)
    except TypeError:
        return float(np.max(v)) if len(v) else 0.0


# ------------------------------------------------------------------ type
def T(s, size=30, color=IVORY, **kw):
    """Text in the film's serif."""
    return Text(s, font=FONT, font_size=size, color=color, **kw)


def M(tex, size=40, color=IVORY, **kw):
    return MathTex(tex, font_size=size, color=color, **kw)


# ------------------------------------------------------------------ motifs
def flag(h=1.0, color=GOLD, mast=IVORY):
    """An asymmetric flag (no isometry but the identity maps it to itself).
    Foot of the mast at the origin; it points up and its pennant flies right."""
    stick = Line(ORIGIN, UP * h, color=mast, stroke_width=4)
    pen = Polygon(UP * h, np.array([0.62 * h, 0.86 * h, 0]), np.array([0.44 * h, 0.74 * h, 0]),
                  UP * 0.56 * h, color=color, fill_color=color, fill_opacity=0.9, stroke_width=2)
    return VGroup(stick, pen)


def footprint(h=0.6, color=IVORY, left=True):
    """A bare footprint pointing up; the right foot is the mirror image of the left."""
    pts = np.array([(0.0, -0.47), (0.11, -0.41), (0.12, -0.2), (0.06, 0.0), (0.12, 0.17), (0.16, 0.3),
                    (0.08, 0.37), (-0.04, 0.35), (-0.13, 0.25), (-0.14, 0.05), (-0.12, -0.2), (-0.11, -0.41)])
    pts = np.vstack([pts, pts[:1]]) * h
    sole = VMobject(stroke_width=0).set_fill(color, 0.85)
    sole.set_points_smoothly(np.c_[pts, np.zeros(len(pts))])
    toes = VGroup(*[Circle(radius=r * h, stroke_width=0).set_fill(color, 0.85).move_to(np.array([x * h, y * h, 0]))
                    for x, y, r in [(0.11, 0.455, 0.055), (0.015, 0.47, 0.038), (-0.055, 0.45, 0.033),
                                    (-0.11, 0.415, 0.029), (-0.155, 0.36, 0.025)]])
    foot = VGroup(sole, toes)
    if not left:
        foot.flip(UP, about_point=ORIGIN)
    return foot


def centre_marker(n, r=0.13, color=GOLD):
    """Lens, triangle, square or hexagon for a 2-, 3-, 4- or 6-fold centre."""
    if n == 2:
        w, hh = r * 1.45, r * 0.75
        xs = np.linspace(-w, w, 24)
        top = [(x, hh * (1 - (x / w) ** 2), 0) for x in xs]
        bot = [(x, -hh * (1 - (x / w) ** 2), 0) for x in xs[::-1]]
        m = VMobject().set_points_as_corners(top + bot[1:] + top[:1])
        m.set_fill(color, 1).set_stroke(BG, 1.5)
        return m
    if n == 5:
        return RegularPolygon(5, radius=r * 1.2, color=color, fill_opacity=1, stroke_color=BG,
                              stroke_width=1.5).rotate(np.pi / 2 - np.pi / 2)
    return RegularPolygon(n, radius=r * (1.25 if n == 3 else 1.1), fill_color=color, fill_opacity=1,
                          stroke_color=BG, stroke_width=1.5).rotate(np.pi / 4 if n == 4 else 0)


# ------------------------------------------------------------------ geometry
def to3(p):
    p = np.asarray(p, dtype=float)
    return np.array([p[0], p[1], 0.0])


def place(mob, M2, offset):
    """Copy of mob under x -> M2 x + offset (Cartesian, 2x2)."""
    c = mob.copy()
    c.apply_matrix(np.asarray(M2, dtype=float), about_point=ORIGIN)
    c.shift(to3(offset))
    return c


def pattern(group, motif, scale=1.0, origin=(0, 0), region=None, anchor=(0.15, 0.1), reach=8):
    """Copies of `motif` (built with its anchor at the origin, in lattice units)
    under every operation of `group` and lattice translation, scaled by `scale`
    and shifted to `origin`. Only copies whose anchor falls inside `region`
    (x0, x1, y0, y1) are kept. Returns a VGroup; each copy gets `.anchor_pt`."""
    g = groups.GROUPS[group]
    B = groups.BASIS[g.lattice]
    Binv = np.linalg.inv(B)
    out = VGroup()
    a0 = B @ np.asarray(anchor, dtype=float)         # where the motif sits in its cell
    base = motif.copy().shift(to3(a0))
    seen = []
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            for A, t in g.ops:
                Mc = B @ A @ Binv
                off = B @ (t + np.array([i, j]))
                pt = Mc @ a0 + off
                world = scale * pt + np.asarray(origin)
                if region is not None:
                    x0, x1, y0, y1 = region
                    if not (x0 <= world[0] <= x1 and y0 <= world[1] <= y1):
                        continue
                if any(np.allclose(world, s, atol=1e-6) for s in seen):
                    continue
                seen.append(world)
                c = place(base, Mc, off)
                c.scale(scale, about_point=ORIGIN).shift(to3(origin))
                c.anchor_pt = world
                out.add(c)
    return out


def remember_opacity(group):
    for leaf in group.get_family():
        leaf._base_fill = _op(leaf.get_fill_opacity())
        leaf._base_stroke = _op(leaf.get_stroke_opacity())
    return group


def soft_window(region, margin=0.9):
    """Opacity falls smoothly to 0 towards the edges of region (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = region

    def alpha(p):
        d = min(p[0] - x0, x1 - p[0], p[1] - y0, y1 - p[1])
        u = np.clip(d / margin, 0, 1)
        return u * u * (3 - 2 * u)
    return alpha


def fade_updater(region, margin=0.9, level=1.0):
    """Updater for a VGroup of copies: each copy's opacity follows its centre."""
    alpha = soft_window(region, margin)

    def upd(group):
        lv = group._level if hasattr(group, "_level") else level
        for c in group.submobjects:
            a = alpha(c.get_center()) * lv
            for leaf in c.get_family():
                if hasattr(leaf, "_base_fill"):
                    leaf.set_fill(opacity=leaf._base_fill * a)
                    leaf.set_stroke(opacity=leaf._base_stroke * a)
    return upd


def lattice_dots(B, scale, origin, region, r=0.05, color=IVORY, reach=12):
    """Dots at the lattice points m*a + n*b inside region."""
    x0, x1, y0, y1 = region
    out = VGroup()
    for i in range(-reach, reach + 1):
        for j in range(-reach, reach + 1):
            p = scale * (B @ np.array([i, j])) + np.asarray(origin)
            if x0 <= p[0] <= x1 and y0 <= p[1] <= y1:
                d = Dot(to3(p), radius=r, color=color)
                d.ij = (i, j)
                out.add(d)
    return out


def reflect_matrix(theta):
    """2x2 reflection in a line through the origin at angle theta."""
    c, s = np.cos(2 * theta), np.sin(2 * theta)
    return np.array([[c, s], [s, -c]])


def rot_matrix(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s], [s, c]])


def frac_str(f):
    f = Fraction(f)
    return str(f.numerator) if f.denominator == 1 else f"{f.numerator}/{f.denominator}"


def dashed(a, b, color=TEAL, width=3, n=None):
    line = Line(to3(a) if len(a) == 2 else a, to3(b) if len(b) == 2 else b, color=color, stroke_width=width)
    return DashedVMobject(line, num_dashes=n or max(4, int(line.get_length() / 0.18)), dashed_ratio=0.55)




def clip_line(p, d, box):
    """Endpoints of the line p + s*d inside box (x0, x1, y0, y1)."""
    p, d = np.asarray(p, float)[:2], np.asarray(d, float)[:2]
    d = d / np.linalg.norm(d)
    lo, hi = -1e9, 1e9
    for k, (a, b) in enumerate([(box[0], box[1]), (box[2], box[3])]):
        if abs(d[k]) < 1e-12:
            if not a <= p[k] <= b:
                return None
            continue
        s1, s2 = (a - p[k]) / d[k], (b - p[k]) / d[k]
        lo, hi = max(lo, min(s1, s2)), min(hi, max(s1, s2))
    if lo >= hi:
        return None
    return to3(p + lo * d), to3(p + hi * d)


def leaf_motif(h=1.0, color=TEAL):
    """A second asymmetric motif: a curled leaf."""
    ts = np.linspace(0, 2 * np.pi, 60)
    r = 0.5 * h * (0.55 + 0.45 * np.sin(ts / 2) ** 2)
    pts = np.stack([r * np.cos(ts) * 0.7 + 0.12 * h * np.sin(2 * ts), r * np.sin(ts) + 0.5 * h, 0 * ts], 1)
    m = VMobject(color=color, fill_color=color, fill_opacity=0.85, stroke_width=1.5)
    m.set_points_smoothly(pts)
    eye = Dot(np.array([0.18 * h, 0.72 * h, 0]), radius=0.06 * h, color=BG)
    return VGroup(m, eye)
