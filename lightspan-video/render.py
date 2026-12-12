"""Lightspan GPU renderer and offline film recorder."""

import math
import os
import sys
import time
from math import cos, pi, sin
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw

from cut import BRIDGE, TAU, camera, ease, layout, settings, standard_shot
from frontier import model
from yard import Kit, Z, frame, turn, v

os.chdir(Path(__file__).resolve().parent)
for path in ["build", "out"]:
    Path(path).mkdir(exist_ok=True)
ctx = gl.create_standalone_context(require=330)
ctx.depth_func = "<="


def data(x):
    return np.asarray(x, "f").tobytes()


def put(program, **values):
    for key, value in values.items():
        if key not in program:
            continue
        if isinstance(value, np.ndarray):
            program[key].write(data(value.T))
        else:
            program[key].value = value


def shader(f):
    return Path(f).read_text(encoding="utf8")


def plane(f):
    p = ctx.program(
        vertex_shader="""#version 330
out vec2 uv;
void main(){
 uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
 gl_Position=vec4(uv*2.-1.,1.,1.);
}""",
        fragment_shader=f,
    )
    return p, ctx.vertex_array(p, [])


sky, space = plane(shader("space.frag"))
finish, grade = plane(shader("finish.frag"))
high, highpass = plane("""#version 330
in vec2 uv;
uniform sampler2D source;
out vec4 frag;
void main(){
 vec3 c=texture(source,uv).rgb;
 frag=vec4(min(vec3(11.),c*smoothstep(.48,1.5,max(c.x,max(c.y,c.z)))),1.);
}""")
hull = ctx.program(vertex_shader=shader("hull.vert"), fragment_shader=shader("hull.frag"))
shadow = ctx.program(vertex_shader=shader("hull.vert"), fragment_shader="#version 330\nvoid main(){}")
spark = ctx.program(
    vertex_shader="""#version 330
uniform mat4 vp;
uniform mat3 cam;
uniform vec3 eye;
uniform float px;
in vec3 p,q,color;
in float size;
out vec2 coords;
out vec3 rgb;
void main(){
 vec2 st=vec2(gl_VertexID%2,gl_VertexID/2);
 vec3 a=mix(p,q,st.x);
 float w=length(eye-a)*px;
 float r=max(size,w);
 vec3 l=q-p;
 bool dotlight=length(l)<.00001;
 vec3 y=dotlight?cam[1]:normalize(cross(eye-a,l));
 if(dotlight)a+=cam[0]*(st.x-.5)*r*2.;
 a+=y*(st.y-.5)*r*2.;
 gl_Position=vp*vec4(a,1.);
 coords=vec2(dotlight?(st.x*2.-1.):st.x,st.y*2.-1.);
 rgb=color*size/r;
}""",
    fragment_shader="""#version 330
in vec2 coords;
in vec3 rgb;
out vec4 frag;
void main(){
 float v=dot(coords,coords);
 frag=vec4(rgb*(exp(-v*5.)+2.*exp(-v*39.)),1.);
}""",
)
vb = ctx.buffer(reserve=4000000, dynamic=True)
bill = ctx.vertex_array(spark, [(vb, "3f 3f 1f 3f /i", "p", "q", "size", "color")])
parts = []
for j in range(14):
    kit = Kit(j)
    if j < 3:
        kit.sector(j)
    elif j == 3:
        kit.rim()
    elif j == 4:
        kit.ship()
    elif j == 5:
        kit.sail()
    elif j == 6:
        kit.tower()
    else:
        model(kit, j)
    geo = ctx.buffer(data(kit.v))
    idx = ctx.buffer(np.array(kit.i, "u4").tobytes())
    inst = ctx.buffer(reserve=65536, dynamic=True)
    front = ctx.vertex_array(
        hull,
        [
            (geo, "3f 3f 2f", "pos", "normal", "mat"),
            (inst, "3f 3f 3f 3f 2f /i", "a", "b", "c", "p", "energy"),
        ],
        idx,
    )
    cast = ctx.vertex_array(
        shadow, [(geo, "3f 20x", "pos"), (inst, "3f 3f 3f 3f 8x /i", "a", "b", "c", "p")], idx
    )
    parts.append((inst, front, cast))

noise = np.random.default_rng(52).integers(0, 256, (256, 256), dtype=np.uint8)
rand = ctx.texture(
    (256, 256), 2, np.stack([noise, np.roll(noise, (-17, -37), (0, 1))], axis=2).tobytes()
)
depth = ctx.depth_texture((4096, 4096))
depth.repeat_x = depth.repeat_y = False
depth.compare_func = "<="
atlas = ctx.framebuffer(depth_attachment=depth)


def target(w, h, dtype, z=False):
    tex = ctx.texture((w, h), 4, dtype=dtype)
    tex.repeat_x = tex.repeat_y = False
    return ctx.framebuffer(tex, ctx.depth_renderbuffer((w, h)) if z else None), tex


def matrix(r, p):
    m = np.eye(4)
    m[:3, :3] = r.T
    m[:3, 3] = -r.T @ p
    return m


def discharge(t, i, beams, lights):
    if i not in (6, 7, 8, 9):
        return
    amt = ease((t - 37.33) / 3.0) * (1 - ease((t - 43) / 1.7))
    if amt <= 0:
        return
    rng = np.random.default_rng(100)
    for j in range(24):
        a = j * TAU / 24 + t * 0.21
        f = amt * (0.58 + 0.42 * sin(j * 5.1 + t * 8.0) ** 2)
        p = v(84 * cos(a), 84 * sin(a), 0)
        lights.append([*p, 5 * f, 0.35, 2, 6])
        for k in range(1, 76):
            z = k / 75
            r = 84 * (1 - z * amt)
            b = a + 1.55 * amt * z * z + 0.014 * sin(z * 51 + t * 13 + j) * z
            q = v(r * cos(b), r * sin(b), sin(z * pi) * sin(4 * a + t) * 11)
            q += rng.normal(size=3) * sin(pi * z) * 0.37
            beams.append([*p, *q, 0.54 * f, 0.32, 1.16, 3.9])
            p = q
    lights.append([0, 0, 0, 33 * amt**6, 2, 6, 12])


class Camera:
    def __init__(self, w, h, scale=1):
        self.w, self.h = w, h
        self.full, self.scene = target(int(w * scale), int(h * scale), "f2", True)
        self.glow, self.bright = target(w // 2, h // 2, "f2")
        self.output, self.image = target(w, h, "f1")

    def draw(self, t, poster=False, read=True, extended=True):
        w, h = self.w, self.h
        i, u, eye, focus, cam, k, ext, planet, radius, sun, key = (
            settings(t) if extended or t < 72 else standard_shot(t - BRIDGE)
        )
        if i < 10 and t >= 32:
            t -= BRIDGE
        if poster and h > w:
            eye = eye * 1.84
            cam = frame(eye - v(0, 26, 0)) @ turn(Z, -0.27)
        aspect = w / h
        vp = np.diag([1 / (aspect * k), 1 / k, -1.00001, 0.0])
        vp[2, 3] = -0.06
        vp[3, 2] = -1
        vp = vp @ matrix(cam, eye)
        lp = np.diag([1 / ext, 1 / ext, -1 / 400, 1]) @ matrix(frame(key), focus)
        items, lights, beams = layout(t, i, u)
        discharge(t, i, beams, lights)
        ctx.enable_only(gl.DEPTH_TEST)
        atlas.use()
        atlas.clear()
        put(shadow, vp=lp)
        for j, group in items.items():
            if group:
                parts[j][0].write(data(group))
                parts[j][2].render(instances=len(group))
        self.full.use()
        self.full.clear()
        gate = ease((t - 42.64) / 1.05) if i < 10 else 0.0
        burst = math.exp(-abs(t - 42.68) * 2.2)
        rand.use(0)
        put(
            sky,
            anchor=camera(i, 0.5)[2],
            cam=cam,
            eye=eye,
            planet=planet,
            sun=sun,
            lens=(k * aspect, k),
            radius=radius,
            red=int(i in [2, 3, 9, 12, 13, 15]),
            shot=int(i),
            time=t,
            gate=gate,
            burst=burst,
            vp=vp,
        )
        space.render(vertices=3)
        depth.use(1)
        put(
            hull,
            shot=int(i),
            eye=eye,
            key=key,
            light=lp,
            vp=vp,
            depth=1,
            time=t,
            gate=gate,
            burst=burst,
        )
        for j, group in items.items():
            if group:
                parts[j][1].render(instances=len(group))
        beams.extend([[*p[:3], *p] for p in lights])
        if beams:
            ctx.enable(gl.BLEND)
            ctx.blend_func = gl.ONE, gl.ONE
            self.full.depth_mask = False
            put(spark, vp=vp, eye=eye, cam=cam, px=3 * k / h)
            vb.write(data(beams))
            bill.render(gl.TRIANGLE_STRIP, vertices=4, instances=len(beams))
            self.full.depth_mask = True
        ctx.enable_only(0)
        self.glow.use()
        self.scene.use(0)
        highpass.render(vertices=3)
        self.bright.build_mipmaps()
        self.bright.use(1)
        self.output.use()
        self.scene.use(0)
        x, y, z = cam.T @ sun
        sx, sy = 0.5 - 0.5 * x / (k * aspect * z), 0.5 - 0.5 * y / (k * z)
        sunlit = ease((math.sqrt(max(0, 1 - (sun @ planet) ** 2)) - radius) * 80)
        flash = 1.87 * math.exp(-abs(t - 42.68) * 6) + 4 * math.exp(-abs(t - 53.33) * 6.0)
        if i >= 10:
            flash = 0.009 * ease((t - 40.2) * 1.8)
        fade = ease(t / 0.92) * ease((64 - t) / 1.85)
        if i >= 12:
            fade = ease((120 - t) / 2.34)
            flash = 0.08 * math.exp(-abs(t - 83.5) * 2.7) + 0.13 * math.exp(-abs(t - 112.7) * 2)
            if i >= 16 or i == 14:
                sunlit = 0.0
        if poster:
            fade = 1
        put(
            finish,
            scene=0,
            glow=1,
            sunxy=(sx, sy),
            time=t,
            flash=flash,
            fade=fade,
            sunlit=sunlit,
            resolution=(w, h),
        )
        grade.render(vertices=3)
        if read:
            return self.output.read(components=3, alignment=1)

    def still(self, t, poster=False):
        return Image.frombytes("RGB", (self.w, self.h), self.draw(t, poster)).transpose(
            Image.Transpose.FLIP_TOP_BOTTOM
        )


def proof(times):
    c = Camera(640, 360)
    img = Image.new("RGB", (1280, 360 * math.ceil(len(times) / 2)))
    start = time.time()
    for j, t in enumerate(times):
        pic = c.still(t)
        ImageDraw.Draw(pic).text((10, 9), str(t))
        img.paste(pic, (640 * (j % 2), 360 * (j // 2)))
    img.save("build/proof.jpg", quality=94)
    print(time.time() - start)


if __name__ == "__main__":
    proof([float(t) for t in sys.argv[1:]])
