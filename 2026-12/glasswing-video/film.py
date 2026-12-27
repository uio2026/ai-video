import os
import sys
from math import cos, pi, sin
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

os.chdir(Path(__file__).resolve().parent)
bands = np.load("build/bands.npy")
ctx = gl.create_standalone_context()
common = "#version 330\n" + Path("common.glsl").read_text() + "\n"


def src(file):
    return common + Path(file).read_text()


def put(prog, **kw):
    for k, v in kw.items():
        if k not in prog:
            continue
        if isinstance(v, np.ndarray):
            prog[k].write(v.T.astype("f").tobytes())
        else:
            prog[k].value = v


def plane(fs):
    p = ctx.program(
        vertex_shader="""#version 330
 out vec2 uv;
 void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,1.,1.);}""",
        fragment_shader=fs,
    )
    return p, ctx.vertex_array(p, [])


sky, back = plane(src("air.frag"))
grade, post = plane(src("grade.frag"))
bp, bloom = plane("""#version 330
in vec2 uv;out vec4 frag;uniform sampler2D img;
void main(){vec3 c=textureLod(img,uv,0.7).rgb;frag=vec4(min(vec3(6.),c)*smoothstep(.24,.94,max(c.x,max(c.y,c.z))),1.);}""")
dust = ctx.program(vertex_shader=src("dust.vert"), fragment_shader=src("dust.frag"))
dots = ctx.vertex_array(dust, [])
cv = ctx.program(vertex_shader=src("curve.vert"), fragment_shader=src("surface.frag"))
ob = ctx.program(vertex_shader=src("object.vert"), fragment_shader=src("surface.frag"))
grids = {}


def grid(n, m):
    if (n, m) not in grids:
        i = (np.arange(n)[:, None] * (m + 1) + np.arange(m)).flatten()
        idx = (i[:, None] + np.array([0, 1, m + 1, m + 1, 1, m + 2])).astype("u4")
        grids[n, m] = ctx.vertex_array(cv, [], ctx.buffer(idx))
    return grids[n, m]


def curve(kind, n, m, r, a=(0, 0, 0, 0), b=(0, 0, 0), steps=192, sides=1):
    put(cv, kind=kind, count=n, mat=m, A=a, B=(*b, r), steps=steps, sides=sides)
    grid(steps, sides).render(instances=n)


def mesh(kind):
    verts = []

    def face(a, b, c):
        n = np.cross(np.subtract(b, a), np.subtract(c, a))
        n = n / max(1e-7, np.linalg.norm(n))
        for p in [a, b, c]:
            verts.append([*p, *n])

    if kind == 0:

        def ring(j, z, r, off):
            return (r * cos((j + off) * pi / 5), r * sin((j + off) * pi / 5), z)

        for j in range(10):
            for s in (-1, 1):
                a, b = [ring(k, 0, 1, 0) for k in [j, j + 1]]
                c, d = [ring(k, 0.57 * s, 0.57, 0.5) for k in [j, j + 1]]
                face(a, b, c)
                face(b, d, c)
                face(d, c, (0, 0, s))
    elif kind == 1:
        for i in range(3):
            for s in (-1, 1):
                a, b, c, d = [np.roll([s, x, y], i) for x, y in [(-1, -1), (-1, 1), (1, 1), (1, -1)]]
                face(a, b, c)
                face(a, c, d)
    else:
        for j in range(84):
            for k in range(16):
                a, b, c, d = [
                    ((j + x + 0.01) / 84.02, (k + y) / 8 - 1, 0)
                    for x, y in [(0, 0), (1, 0), (1, 1), (0, 1)]
                ]
                face(a, b, c)
                face(a, c, d)
    return ctx.vertex_array(ob, [(ctx.buffer(np.array(verts, "f")), "3f 3f", "pos", "norm")])


meshes = [mesh(j) for j in range(3)]


def obj(kind, n, m=6, a=(0, 0, 0, 0), b=(0, 0, 0, 0)):
    put(ob, kind=kind, mat=m, count=n, A=a, B=b)
    meshes[2 if kind == 9 else int(kind in [2, 5, 6, 8])].render(instances=n)


noise = np.random.default_rng(22).integers(0, 256, (256, 256), dtype="u1")
randoms = ctx.texture(
    (256, 256), 2, np.stack((noise, np.roll(noise, (-17, -37), (0, 1))), axis=2).tobytes()
)


def norm(p):
    return p / np.linalg.norm(p)


def ease(x):
    x = min(1, max(0, x))
    return x * x * (3 - 2 * x)


# Each entry is two bars. Angles and travel are independent of the score envelopes.
order = [
    0,
    0,
    1,
    1,
    3,
    3,
    5,
    5,
    2,
    2,
    7,
    3,
    4,
    2,
    7,
    5,
    1,
    10,
    8,
    3,
    5,
    8,
    11,
    5,
    10,
    7,
    2,
    4,
    4,
    11,
    4,
    2,
    6,
    6,
    9,
    6,
    2,
    3,
    8,
    5,
    10,
    2,
    8,
    8,
    5,
    11,
    8,
    1,
]


def shot(t, poster):
    beat = t * 2.4
    j = min(47, int(beat / 8))
    u = beat / 8 - j
    act = order[j]
    gold = ease((t - 119.7) * 2.3)
    if poster:
        act = 8
        gold = 0.21
    v = 1 - u if j % 2 else u
    ang = 0.33 * t
    roll = 0.24 * sin(t * 0.92)
    target = np.zeros(3)
    fov = 47
    ap = 4
    if act in (2, 4, 9):
        eye = np.array([0.0, 0.0, 0.0])
        target = np.array([0.54 * cos(t * 1.56), -0.38 * sin(t * 1.22), -2.5])
        roll = t * (0.56 if act == 2 else -0.85) + 0.27 * sin(2 * t)
        fov = 79 + 9 * v
        ap = 0
    elif act == 10:
        eye = np.array([cos(ang) * 4.54, sin(ang) * 4.54, 3.63 + 1.7 * v])
        target = np.array([0.0, 0.0, 1.42])
        roll = 0.24 * sin(t)
        ap = 6
    elif act == 11:
        eye = np.array([0.34, 0.41, 6.4 + v * 2.3])
        roll = t * 0.23
    elif act == 0:
        eye = np.array([3.2 - 5 * u, 1.05 + v * 0.98, 2.51 + 1.38 * v])
        ap = 17
        target = np.array([sin(t) * 0.97, 0.0, 0.0])
    elif act == 1:
        eye = np.array([0.0, 0.0, 9.3])
        roll = 0
    elif act == 3:
        a = 0.57 + v * 0.83
        eye = np.array([cos(ang) * cos(a), sin(ang) * cos(a), sin(a)]) * (5.6 + 5.9 * v)
        roll = t * 0.34
        ap = 9
    elif act == 5:
        eye = np.array([3.4 * cos(ang), 3.2 * sin(ang), 4.72 + 5.6 * v])
        roll = t * 0.29
    elif act == 7:
        eye = np.array([2.35 * sin(ang), -3.6, 2.4 + 4.7 * v])
        target = np.array([1.65 * cos(t), 0.24, 0.0])
        roll = t * 0.21
        ap = 14
    elif act == 6:
        eye = np.array([0.73 * sin(t), 1.1 * cos(t), 7.2 + 0.9 * v])
        roll = t * 0.4
    else:
        eye = np.array([3.35 * sin(t * 0.87), 0.71 * cos(t), 6.34 + 3.5 * v])
        if j in (21, 42):
            eye *= 0.7
            target = np.array([0.68, 0.5, 0.36])
            ap = 6
        if poster:
            eye = np.array([0.0, 0.0, 10.8])
            roll = 0
    z = norm(eye - target)
    x = norm(np.cross([0.0, 1.0, 0.0], z))
    y = np.cross(z, x)
    cam = np.stack([x * cos(roll) + y * sin(roll), y * cos(roll) - x * sin(roll), z], axis=1)
    shock = np.exp(-5.5 * (beat % 1))
    burst = (
        (0.06 + 0.69 * (0.5 + 0.5 * sin(beat * pi * 0.5 - 1.3)) ** 2) if j != 35 else 1.0 - ease(u)
    )
    if j == 32:
        burst = ease((u - 0.34) * 2.4)
    if act == 9:
        act = 6
    return act, j, u, eye, cam, np.linalg.norm(eye - target), ap, fov, gold, float(shock), burst


def clock(simple=False):
    for r, w, m in [
        (1.03, 0.04, 0),
        (1.17, 0.022, 1),
        (2.74, 0.054, 0),
        (2.83, 0.013, 4),
        (3.31, 0.113, 2),
        (3.43, 0.029, 1),
        (3.91, 0.06, 0),
        (4.37, 0.044, 1),
        (4.46, 0.019, 3),
        (5.46, 0.012, 1),
    ]:
        curve(0, 1, m, w, (r, 0, -0.38, 0), sides=7)
    for r in (1.33, 3.6, 4.64):
        curve(1, 192, 1, 0.009, (r, 0.147, -0.35, 0.19 if r > 4 else -0.18), steps=1, sides=4)
    obj(8, 112, 0, (3.12, 0.22, -0.37, 0.23))
    if simple:
        return
    curve(2, 8, 1, 0.018, (1.92, 0.66, -0.16, 0.16), (9, 18, 0), 480, 5)
    curve(2, 6, 4, 0.008, (2.02, 0.61, -0.21, -0.15), (9, 18, 0.35), 480)
    obj(1, 84, 6, (4.13, 0.27, 0.07, -0.22), (0.32, 0, 0, 0))
    curve(11, 168, 0, 0.014, (4.94, 0, -0.37, 0.27), steps=1, sides=4)


def scene(act, j):
    modes = [0]
    if act == 10:
        clock(True)
        for n, r, z in [(54, 3.15, 1.76), (84, 5.76, 3.29), (30, 2.14, 1.77)]:
            obj(1, n, 6, (r, 0.32, z, 0.15), (0.83, 0, 0, 0))
            curve(11, n, 1, 0.004, (r, 0, z + 0.81, 0.15), steps=1)
        obj(0, 1, 6, (0.75, 0.75, 1.24, 0), (0, 0, 1.42, 0))
        modes += [3]
    if act == 11:
        curve(12, 18, 0, 0.009, (3.64, 0, 0, 0.63), sides=4)
        curve(2, 24, 3, 0.003, (2.13, 1.43, 0.02, 0.81), (6, 12, 1.2), steps=448)
        curve(2, 4, 1, 0.018, (1.96, 1.24, 0.07, -0.57), (6, 12, 0.7), steps=448, sides=6)
        obj(0, 1, 6, (0.48, 0.48, 0.72, 0))
        obj(10, 330)
        modes += [3]
    if act == 0:
        curve(4, 82, 0, 0.011, (0, 0, 0, 1.71), steps=144, sides=5)
        curve(4, 23, 3, 0.004, (0, 0, 0, 1.71))
        obj(10, 210)
    if act == 1:
        curve(13, 18, 3, 0.003)
        curve(13, 4, 1, 0.013, sides=5)
        modes += [2]
    if act in (3, 7):
        clock()
        if act == 7:
            obj(1, 86, 6, (5.02, 0.53, 1.56, 0.26), (0.71, 0, 0, 0))
            curve(11, 86, 1, 0.01, (5.02, 0, 1.1, 0.26), (0, 0, 0), 1, 4)
        obj(0, 1, 6, (0.57, 0.57, 1.03, 0), (0, 0, 0.54, 0))
        curve(12, 7, 0, 0.011, (1.24, 0, 0, 0.73), sides=5)
        modes += [3]
    if act == 5:
        curve(3, 36, 3, 0.003, steps=480)
        curve(3, 4, 1, 0.023, steps=480, sides=6)
        obj(0, 1, 6, (0.67, 0.67, 1.12, 0))
        if j % 2:
            obj(7, 310)
        curve(12, 4, 1, 0.009, (4.32, 0, 0, 0.36), sides=5)
        modes += [1]
    if act == 8:
        clock(True)
        obj(9, 4, 7)
        obj(4, 13, 1)
        obj(3, 132, 6)
        curve(8, 48, 3, 0.004, steps=90)
        curve(8, 8, 1, 0.022, steps=90, sides=5)
        curve(9, 2, 1, 0.014, steps=28, sides=4)
        modes += [4, 3]
    if act in (2, 4) or j == 34:
        speed = 9.4 if act == 2 else 15.2
        curve(5, 28 if act == 2 else 6, 0, 0.034, (2.27, 0, 0, 0.51), steps=210, sides=5)
        curve(5, 12, 3, 0.009, (2.2, 0, 0, 0.51), steps=210)
        curve(
            10 if act == 4 or j == 34 else 6, 38, 1, 0.063, (2.48, 1.47, 0, speed), steps=88, sides=5
        )
        curve(7, 260, 4, 0.009, (1.92, 1.34, 0, speed), steps=6)
        if act == 2:
            obj(2, 780, 0, (2.14, 0, 0, speed))
        else:
            obj(5, 530)
        modes = [5]
    if act == 6 and j != 34:
        obj(6, 2197, 8)
        obj(10, 310, 1)
        if j == 35:
            curve(12, 13, 4, 0.014, (3.96, 0, 0, 1.67), sides=4)
    return modes


class Film:
    def __init__(self, w, h, factor=1):
        self.w = w
        self.h = h
        size = (int(w * factor), int(h * factor))
        self.image = ctx.texture(size, 4, dtype="f2")
        self.depth = ctx.depth_texture(size)
        self.depth.compare_func = ""
        self.scene = ctx.framebuffer(self.image, self.depth)
        self.blur = ctx.texture((w // 2, h // 2), 4, dtype="f2")
        self.low = ctx.framebuffer(self.blur)
        self.out = ctx.simple_framebuffer((w, h))
        for a in [self.image, self.depth, self.blur]:
            a.repeat_x = a.repeat_y = False

    def draw(self, t, poster=False):
        act, j, u, eye, cam, focus, ap, fov, gold, shock, burst = shot(t, poster)
        aspect = self.w / self.h
        if poster and aspect < 1:
            eye *= 1.63
            focus *= 1.63
        k = np.tan(fov * pi / 360)
        view = np.eye(4)
        view[:3, :3] = cam.T
        view[:3, 3] = -cam.T @ eye
        p = np.diag([1 / (k * aspect), 1 / k, -1.00005, 0])
        p[3, 2] = -1
        p[2, 3] = -0.05
        b = bands[min(4799, int(t * 30))]
        common = dict(
            t=t,
            beat=t * 2.4,
            band=b,
            u=u,
            act=act,
            eye=eye,
            cam=cam,
            vp=p @ view,
            lens=(k * aspect, k),
            pixel=1.53 * k / self.scene.size[1],
            gold=gold,
            shock=shock,
            burst=burst,
        )
        for prog in [cv, ob, dust, sky, grade]:
            put(prog, **common)
        self.scene.use()
        ctx.enable_only(0)
        self.scene.clear()
        randoms.use(0)
        back.render(vertices=3)
        ctx.enable_only(gl.DEPTH_TEST)
        modes = scene(act, j)
        ctx.enable(gl.BLEND)
        ctx.blend_func = gl.ONE, gl.ONE
        self.scene.depth_mask = False
        for m in modes:
            put(dust, mode=m)
            dots.render(gl.TRIANGLE_STRIP, vertices=4, instances=13200 if m else 9400)
        self.scene.depth_mask = True
        ctx.enable_only(0)
        self.low.use()
        self.image.build_mipmaps(max_level=4)
        self.image.use(0)
        bloom.render(vertices=3)
        self.out.use()
        self.blur.build_mipmaps()
        self.image.use(0)
        self.blur.use(1)
        self.depth.use(2)
        flash = sum(0.56 * np.exp(-abs(t - b * 5 / 3) * 10) for b in [8, 16, 32, 56, 64, 72, 88])
        put(
            grade,
            image=0,
            blur=1,
            depthMap=2,
            focus=focus,
            aperture=ap,
            flash=float(flash) if not poster else 0.0,
            fade=ease(t / 0.59) * ease((160 - t) / 2.25) if not poster else 1.0,
        )
        post.render(vertices=3)
        return Image.frombytes("RGB", (self.w, self.h), self.out.read(components=3)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )


def proof(times):
    c = Film(560, 315, 1.5)
    im = Image.new("RGB", (1120, 315 * ((len(times) + 1) // 2)))
    for j, t in enumerate(times):
        pic = c.draw(t)
        ImageDraw.Draw(pic).text((5, 5), str(t))
        im.paste(pic, (j % 2 * 560, j // 2 * 315))
    im.save("build/proof.jpg", quality=94)


if __name__ == "__main__":
    proof(list(map(float, sys.argv[1:])))
