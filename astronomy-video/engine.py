"""The GPU stage: photographs, the real night sky, lit planets, hairline drawing and type, composed in a float buffer
and finished with bloom, vignette and grain. Pixel coordinates throughout, origin at the top left, y down."""

import math
import os
from collections import OrderedDict
from functools import lru_cache
from pathlib import Path

import moderngl
import numpy as np
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFilter, ImageFont

os.chdir(Path(__file__).resolve().parent)
from assets import path_of

Image.MAX_IMAGE_PIXELS = None
W, H = 1920, 1080
IVORY = (1.0, 0.96, 0.89)
GOLD = (0.93, 0.74, 0.42)
DIMGOLD = (0.62, 0.50, 0.32)
BLUE = (0.48, 0.70, 1.0)
RED = (1.0, 0.42, 0.32)


def clamp(x, a=0.0, b=1.0):
    return min(b, max(a, x))


def ease(x):
    x = clamp(x)
    return x * x * x * (x * (6 * x - 15) + 10)


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def mix(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ shaders

VS_QUAD = """
#version 330
uniform vec2 screen;
in vec2 pos; in vec2 uv;
out vec2 v_uv; out vec2 v_px;
void main(){ v_uv = uv; v_px = pos; gl_Position = vec4(pos / screen * 2.0 - 1.0, 0.0, 1.0); }
"""

FS_IMAGE = """
#version 330
uniform sampler2D tex; uniform vec4 tint; uniform float exposure; uniform float gamma; uniform float sat;
uniform vec4 crop;   // u0 v0 u1 v1 outside which the picture fades out (soft edge in uv units)
uniform float soft; uniform vec3 clipc;
in vec2 v_uv; in vec2 v_px; out vec4 color;
void main(){
  vec4 c = texture(tex, v_uv);
  vec3 rgb = pow(max(c.rgb, 0.0), vec3(gamma)) * exposure;
  float l = dot(rgb, vec3(0.2126, 0.7152, 0.0722));
  rgb = mix(vec3(l), rgb, sat) * tint.rgb;
  float e = 1.0;
  if (soft > 0.0) {
    vec2 a = smoothstep(crop.xy, crop.xy + soft, v_uv) * smoothstep(crop.zw, crop.zw - soft, v_uv);
    e = a.x * a.y;
  }
  if (clipc.z > 0.0) e *= clamp(clipc.z + 0.5 - length(v_px - clipc.xy), 0.0, 1.0);
  float al = c.a * tint.a * e;
  color = vec4(rgb * al, al);
}
"""

FS_SKY = """
#version 330
uniform sampler2D pano; uniform mat3 view; uniform float focal; uniform vec2 centre; uniform float gain;
uniform mat3 gal; uniform vec3 up; uniform float horizon; uniform float lod; uniform float shift; uniform vec3 clipc;
in vec2 v_px; out vec4 color;
const float PI = 3.14159265;
void main(){
  vec2 p = (v_px - centre) / focal;
  float r = length(p); float th = 2.0 * atan(r * 0.5);
  vec2 dirxy = r > 0.0 ? p / r : vec2(0.0);
  vec3 cam = vec3(sin(th) * dirxy.x, sin(th) * dirxy.y, cos(th));
  vec3 w = transpose(view) * cam;
  vec3 g = gal * w;
  float l = atan(g.y, g.x); float b = asin(clamp(g.z, -1.0, 1.0));
  vec2 uv = vec2(0.5 - l / (2.0 * PI) + shift, 0.5 - b / PI);
  vec3 c = textureLod(pano, uv, lod).rgb;
  float alt = dot(w, up);
  float ext = horizon > 0.5 ? smoothstep(-0.02, 0.35, alt) : 1.0;
  c = c * gain * mix(0.25, 1.0, ext);
  // a faint airglow over the horizon
  if (horizon > 0.5) c += vec3(0.05, 0.07, 0.10) * exp(-max(alt, 0.0) * 9.0) * gain * 0.6;
  float k = clipc.z > 0.0 ? clamp(clipc.z + 0.5 - length(v_px - clipc.xy), 0.0, 1.0) : 1.0;
  color = vec4(c * k, 0.0);
}
"""

VS_STARS = """
#version 330
uniform mat3 view; uniform float focal; uniform vec2 centre; uniform vec2 screen;
uniform float mlim; uniform float gain; uniform float scale; uniform vec3 up; uniform float horizon; uniform float time;
in vec3 dir; in float mag; in vec3 col; in float seed;
out vec3 v_col; out float v_core; out float v_size; out vec2 v_px;
void main(){
  vec3 c = view * dir;
  float th = acos(clamp(c.z, -1.0, 1.0));
  float rr = length(c.xy);
  vec2 p = rr > 1e-6 ? c.xy / rr * 2.0 * tan(th * 0.5) : vec2(0.0);
  vec2 px = centre + p * focal;
  v_px = px;
  gl_Position = vec4(px / screen * 2.0 - 1.0, 0.0, 1.0);
  float f = pow(10.0, -0.4 * (mag - 1.0));
  float fb = pow(f, 0.55);
  float fade = smoothstep(mlim, mlim - 1.2, mag);
  float alt = dot(dir, up);
  float ext = horizon > 0.5 ? smoothstep(-0.01, 0.12, alt) * mix(0.55, 1.0, smoothstep(0.0, 0.4, alt)) : 1.0;
  float tw = horizon > 0.5 ? 1.0 + 0.18 * sin(time * (5.0 + seed * 7.0) + seed * 40.0) * (1.0 - smoothstep(0.1, 0.7, alt)) : 1.0;
  float b = fb * 1.9 * gain * fade * ext * tw;
  float size = (2.6 + 11.0 * pow(clamp(f, 0.0, 30.0), 0.38)) * scale;
  gl_PointSize = c.z < -0.2 ? 0.0 : size;
  v_size = size;
  v_core = b;
  v_col = col;
}
"""

FS_STARS = """
#version 330
uniform vec3 clipc;
in vec3 v_col; in float v_core; in float v_size; in vec2 v_px; out vec4 color;
void main(){
  if (clipc.z > 0.0 && length(v_px - clipc.xy) > clipc.z) discard;
  vec2 q = gl_PointCoord * 2.0 - 1.0;
  float d2 = dot(q, q);
  if (d2 > 1.0) discard;
  float rp2 = d2 * v_size * v_size * 0.25;          // squared distance in pixels
  float sig = 0.72 + 0.045 * v_size;
  float core = exp(-rp2 / (2.0 * sig * sig));
  float halo = exp(-d2 * 5.0) * 0.16;
  float i = min(v_core, 4.0) * (core + halo * clamp(v_core - 0.3, 0.0, 2.0));
  vec3 c = mix(vec3(1.0), v_col, 0.75) * i;
  color = vec4(c, 0.0);
}
"""

VS_POINTS = """
#version 330
uniform vec2 screen;
in vec2 pos; in float size; in vec3 col; in float bright;
out vec3 v_col; out float v_core; out float v_size; out vec2 v_px;
void main(){ gl_Position = vec4(pos / screen * 2.0 - 1.0, 0.0, 1.0); gl_PointSize = size; v_col = col; v_core = bright; v_size = size; v_px = pos; }
"""

FS_SPHERE = """
#version 330
uniform sampler2D surf; uniform sampler2D night; uniform sampler2D clouds; uniform sampler2D ringtex;
uniform vec2 centre; uniform float radius; uniform mat3 body;      // body -> camera
uniform vec3 sun; uniform vec3 atmos; uniform float thick; uniform float alpha;
uniform float has_night; uniform float has_clouds; uniform float cloud_turn; uniform float emissive; uniform float limb;
uniform float ring_in; uniform float ring_out; uniform float ambient; uniform float exposure;
in vec2 v_px; out vec4 color;
const float PI = 3.14159265;
float lodfor(sampler2D t){ return max(0.0, log2(float(textureSize(t, 0).x) / (6.2832 * radius) * 1.1)); }
vec2 sphuv(vec3 n){ return vec2(0.5 + atan(n.x, n.z) / (2.0 * PI), 0.5 - asin(clamp(n.y, -1.0, 1.0)) / PI); }
vec4 ring_at(vec3 q){
  float rho = length(q);
  if (ring_out <= 0.0 || rho < ring_in || rho > ring_out) return vec4(0.0);
  vec4 t = texture(ringtex, vec2((rho - ring_in) / (ring_out - ring_in), 0.5));
  // planet's shadow on the ring
  vec3 sb = transpose(body) * sun;
  float s = dot(-q, sb); vec3 c = q + sb * max(s, 0.0);
  float shadow = (s > 0.0 && length(c) < 1.0) ? 0.08 : 1.0;
  float lit = 0.35 + 0.65 * abs(dot(transpose(body) * sun, vec3(0.0, 1.0, 0.0)));
  return vec4(t.rgb * lit * shadow * exposure, t.a);
}
void main(){
  vec2 p = (v_px - centre) / radius; p.y = -p.y;
  float r2 = dot(p, p);
  vec4 outc = vec4(0.0);
  vec3 pole = body * vec3(0.0, 1.0, 0.0);
  // ring hit (orthographic view along -z)
  vec4 ringc = vec4(0.0); float ringz = -1e9;
  if (ring_out > 0.0 && abs(pole.z) > 1e-4) {
    float zr = -(pole.x * p.x + pole.y * p.y) / pole.z;
    vec3 q = vec3(p, zr);
    vec4 rc = ring_at(transpose(body) * q);
    if (rc.a > 0.0) { ringc = rc; ringz = zr; }
  }
  if (r2 < 1.0) {
    vec3 n = vec3(p, sqrt(1.0 - r2));
    vec3 nb = transpose(body) * n;
    vec3 base = textureLod(surf, sphuv(nb), lodfor(surf)).rgb;
    float d = dot(n, sun);
    vec3 col;
    if (emissive > 0.5) {
      col = base * mix(0.45, 1.15, pow(n.z, 0.45)) * exposure;
    } else {
      float light = smoothstep(-0.08, 0.35, d) * mix(1.0 - limb, 1.0, pow(n.z, 0.5));
      // the ring's shadow on the planet
      if (ring_out > 0.0) {
        vec3 sb = transpose(body) * sun; float k = -nb.y / (abs(sb.y) > 1e-4 ? sb.y : 1e-4);
        if (k > 0.0) { vec3 hit = nb + sb * k; float rho = length(hit.xz);
          if (rho > ring_in && rho < ring_out) light *= 1.0 - 0.75 * texture(ringtex, vec2((rho - ring_in) / (ring_out - ring_in), 0.5)).a; }
      }
      col = base * (light * 0.9 + ambient) * exposure;
      if (has_clouds > 0.5) {
        vec3 nc = nb; float a = cloud_turn; nc = vec3(cos(a) * nb.x + sin(a) * nb.z, nb.y, -sin(a) * nb.x + cos(a) * nb.z);
        float cl = textureLod(clouds, sphuv(nc), lodfor(clouds)).r;
        col = mix(col, vec3(0.95) * (light * 0.92 + ambient) * exposure, cl * 0.9);
      }
      if (has_night > 0.5) {
        vec3 nl = textureLod(night, sphuv(nb), lodfor(night)).rgb;
        col += nl * vec3(1.0, 0.82, 0.55) * smoothstep(0.05, -0.18, d) * 1.4;
      }
      float rim = pow(1.0 - n.z, 2.5);
      col += atmos * rim * smoothstep(-0.25, 0.45, d) * 1.2;
    }
    outc = vec4(col, 1.0);
    if (ringc.a > 0.0 && ringz > n.z) outc = vec4(mix(outc.rgb, ringc.rgb, ringc.a), 1.0);
  } else {
    if (ringc.a > 0.0) outc = vec4(ringc.rgb * ringc.a, ringc.a);
    if (thick > 0.0) {
      float rr = sqrt(r2);
      vec3 nn = vec3(p / rr, 0.0);
      float lit = emissive > 0.5 ? 1.0 : smoothstep(-0.35, 0.5, dot(nn, sun));
      float g = exp(-(rr - 1.0) / thick) * lit;
      outc.rgb += atmos * g; outc.a = max(outc.a, 0.0);
    }
  }
  color = vec4(outc.rgb * alpha, outc.a * alpha);
}
"""

FS_COVER = """
#version 330
uniform sampler2D tex; uniform vec4 tint;
in vec2 v_uv; out vec4 color;
void main(){ float a = texture(tex, v_uv).r * tint.a; color = vec4(tint.rgb * a, a); }
"""

VS_LINE = """
#version 330
uniform vec2 screen;
in vec2 pos; in float edge; in float half_w; in float along;
out float v_edge; out float v_half; out float v_along;
void main(){ v_edge = edge; v_half = half_w; v_along = along; gl_Position = vec4(pos / screen * 2.0 - 1.0, 0.0, 1.0); }
"""

FS_LINE = """
#version 330
uniform vec2 dash;  // on, off in pixels; zero for solid
in float v_edge; in float v_half; in float v_along; out vec4 color;
void main(){
  float a = clamp(v_half + 0.5 - abs(v_edge), 0.0, 1.0);
  if (dash.x > 0.0) { float m = mod(v_along, dash.x + dash.y); a *= clamp(min(m, dash.x - m) + 0.5, 0.0, 1.0); }
  color = vec4(a, 0.0, 0.0, a);
}
"""

FS_DISC = """
#version 330
uniform vec2 centre; uniform float radius; uniform vec4 tint; uniform float ring; uniform float glow;
in vec2 v_px; out vec4 color;
void main(){
  float d = length(v_px - centre);
  float a;
  if (glow > 0.0) { a = exp(-pow(d / radius, 2.0) * 2.2); }
  else if (ring > 0.0) { a = clamp(ring * 0.5 + 0.5 - abs(d - radius), 0.0, 1.0); }
  else { a = clamp(radius + 0.5 - d, 0.0, 1.0); }
  a *= tint.a;
  color = vec4(tint.rgb * a, glow > 0.0 ? 0.0 : a);
}
"""

FS_COPY = """
#version 330
uniform sampler2D src; uniform float alpha;
in vec2 v_uv; out vec4 color;
void main(){ color = vec4(texture(src, v_uv).rgb * alpha, alpha); }
"""

FS_BRIGHT = """
#version 330
uniform sampler2D src; uniform vec2 texel; uniform float threshold;
in vec2 v_uv; out vec4 color;
void main(){
  vec3 c = vec3(0.0);
  for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) c += texture(src, v_uv + vec2(i, j) * texel).rgb;
  c /= 9.0;
  float l = max(c.r, max(c.g, c.b));
  color = vec4(c * smoothstep(threshold, threshold + 0.5, l), 1.0);
}
"""

FS_BLUR = """
#version 330
uniform sampler2D src; uniform vec2 step;
in vec2 v_uv; out vec4 color;
const float w[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
void main(){
  vec3 c = texture(src, v_uv).rgb * w[0];
  for (int i = 1; i < 5; i++) { c += texture(src, v_uv + step * float(i)).rgb * w[i]; c += texture(src, v_uv - step * float(i)).rgb * w[i]; }
  color = vec4(c, 1.0);
}
"""

FS_POST = """
#version 330
uniform sampler2D hdr; uniform sampler2D b1; uniform sampler2D b2; uniform sampler2D b3;
uniform float bloom; uniform float fade; uniform float grain; uniform float frame; uniform float vignette; uniform vec2 screen;
in vec2 v_uv; out vec4 color;
float hash(vec2 p){ p = fract(p * vec2(443.897, 441.423)); p += dot(p, p.yx + 19.19); return fract((p.x + p.y) * p.x); }
vec3 shoulder(vec3 x){ return mix(x, 0.82 + 0.18 * (1.0 - exp(-(x - 0.82) / 0.18)), step(0.82, x)); }
void main(){
  vec3 c = texture(hdr, v_uv).rgb;
  vec3 b = texture(b1, v_uv).rgb * 0.5 + texture(b2, v_uv).rgb * 0.8 + texture(b3, v_uv).rgb * 1.0;
  c += b * bloom;
  vec2 q = v_uv - 0.5; q.x *= screen.x / screen.y;
  c *= mix(1.0, smoothstep(1.25, 0.25, length(q)), vignette);
  c = shoulder(max(c, 0.0)) * fade;
  float n = hash(v_uv * screen + frame * 13.7) + hash(v_uv * screen * 1.37 - frame * 7.1) - 1.0;
  c += n * grain * (0.35 + 0.65 * (1.0 - c));
  color = vec4(clamp(c, 0.0, 1.0), 1.0);
}
"""

GAL = np.array([[-0.0548755604, -0.8734370902, -0.4838350155],
                [0.4941094279, -0.4448296300, 0.7469822445],
                [-0.8676661490, -0.1980763734, 0.4559837762]], "f8")
# The ESO panorama sits about 3.2 degrees east of exact galactic axes and is tilted by 1 to 2 degrees: measured on sixteen bright stars.
PANO_TILT = math.radians(-2.0)
PANO_SHIFT = 3.2 / 360
PANO_ROLL = math.radians(-0.95)
GAL = (np.array([[1, 0, 0], [0, math.cos(PANO_ROLL), -math.sin(PANO_ROLL)], [0, math.sin(PANO_ROLL), math.cos(PANO_ROLL)]])
       @ np.array([[math.cos(PANO_TILT), 0, math.sin(PANO_TILT)], [0, 1, 0], [-math.sin(PANO_TILT), 0, math.cos(PANO_TILT)]]) @ GAL).astype("f4")


# ------------------------------------------------------------------ type

FONTS = {"title": ("Cormorant", 300), "serif": ("Cormorant", 500), "italic": ("Cormorant-Italic", 400), "sans": ("PlexSans", 400),
         "sanslight": ("PlexSans", 300), "sansbold": ("PlexSans", 560), "han": ("NotoSerifSC", 400), "hanlight": ("NotoSerifSC", 300),
         "hansans": ("NotoSansSC", 400), "hansansbold": ("NotoSansSC", 500)}


@lru_cache(None)
def font(name, size):
    file, weight = FONTS[name]
    f = ImageFont.truetype(f"build/fonts/{file}.ttf", size)
    try:
        axes = f.get_variation_axes()
        f.set_variation_by_axes([weight if b"eight" in (a["name"] if isinstance(a["name"], bytes) else a["name"].encode()) else 100 for a in axes])
    except OSError:
        pass
    return f


@lru_cache(None)
def glyphs(name):
    return set(map(chr, TTFont(f"build/fonts/{FONTS[name][0]}.ttf").getBestCmap()))


def runs(text, face):
    """Split text into runs a single font can draw: Chinese to the Chinese face, the rest to the Latin one."""
    han = {"title": "hanlight", "serif": "han", "italic": "han", "sans": "hansans", "sanslight": "hansans", "sansbold": "hansansbold"}.get(face, face)
    latin = face if face in ("title", "serif", "italic", "sans", "sanslight", "sansbold") else "sans"
    parts = []
    for c in text:
        f = han if (ord(c) > 0x2E7F or c in "“”‘’·—…") and any(ord(z) > 0x2E7F for z in text) else latin
        if c not in glyphs(f):
            f = "sans" if c in glyphs("sans") else "hansans"
            assert c in glyphs(f), (c, text)
        if parts and parts[-1][0] == f:
            parts[-1][1] += c
        else:
            parts.append([f, c])
    return parts


def lettering(text, face, size, spacing=0.0, shadow=0):
    """White type on transparency as float alpha (h, w), with room for a shadow. spacing: tracking in ems."""
    parts = runs(text, face)
    asc = max(font(f, size).getmetrics()[0] for f, _ in parts)
    desc = max(font(f, size).getmetrics()[1] for f, _ in parts)
    width = 0
    for f, s in parts:
        for ch in s:
            width += font(f, size).getlength(ch) + spacing * size
    width -= spacing * size
    pad = 6 + shadow * 3
    im = Image.new("L", (int(width) + 2 * pad + 2, asc + desc + 2 * pad), 0)
    d = ImageDraw.Draw(im)
    x = pad
    for f, s in parts:
        ft = font(f, size)
        if spacing == 0:
            d.text((x, pad), s, font=ft, fill=255)
            x += ft.getlength(s)
        else:
            for ch in s:
                d.text((x, pad), ch, font=ft, fill=255)
                x += ft.getlength(ch) + spacing * size
    return np.asarray(im, "f4") / 255.0, pad, asc


# ------------------------------------------------------------------ stage


class Stage:
    def __init__(self, w=W, h=H):
        self.w, self.h = w, h
        self.ctx = ctx = moderngl.create_standalone_context(require=330)
        self.screen = (w, h)
        self.hdr = ctx.texture((w, h), 4, dtype="f2")
        self.fbo = ctx.framebuffer([self.hdr])
        self.prev = ctx.texture((w, h), 4, dtype="f2")
        self.prev_fbo = ctx.framebuffer([self.prev])
        self.mask = ctx.texture((w, h), 1, dtype="f2")
        self.mask_fbo = ctx.framebuffer([self.mask])
        self.ldr = ctx.texture((w, h), 4)
        self.ldr_fbo = ctx.framebuffer([self.ldr])
        self.levels = []
        for k in (2, 4, 8):
            a = ctx.texture((w // k, h // k), 4, dtype="f2")
            b = ctx.texture((w // k, h // k), 4, dtype="f2")
            for t in (a, b):
                t.repeat_x = t.repeat_y = False
            self.levels.append((a, b, ctx.framebuffer([a]), ctx.framebuffer([b])))
        for t in (self.hdr, self.mask):
            t.repeat_x = t.repeat_y = False
        prog = lambda fs, vs=VS_QUAD: ctx.program(vertex_shader=vs, fragment_shader=fs)
        self.p_image, self.p_sky, self.p_sphere = prog(FS_IMAGE), prog(FS_SKY), prog(FS_SPHERE)
        self.p_cover, self.p_disc, self.p_bright, self.p_blur, self.p_post = prog(FS_COVER), prog(FS_DISC), prog(FS_BRIGHT), prog(FS_BLUR), prog(FS_POST)
        self.p_stars = prog(FS_STARS, VS_STARS)
        self.p_copy = prog(FS_COPY)
        self.p_line = prog(FS_LINE, VS_LINE)
        self.p_points = prog(FS_STARS, VS_POINTS)
        self.point_buf = ctx.buffer(reserve=1 << 22)
        self.point_vao = ctx.vertex_array(self.p_points, [(self.point_buf, "2f 1f 3f 1f", "pos", "size", "col", "bright")])
        self.quad_buf = ctx.buffer(reserve=4 * 4 * 4)
        self.vaos = {}
        self.line_buf = ctx.buffer(reserve=1 << 22)
        self.line_vao = ctx.vertex_array(self.p_line, [(self.line_buf, "2f 1f 1f 1f", "pos", "edge", "half_w", "along")])
        self.textures = OrderedDict()
        self.budget = 1.3e9
        self.used = 0
        self.star_vao = None
        self.frame_no = 0
        self.textcache = OrderedDict()
        self.white = ctx.texture((1, 1), 4, np.full(4, 255, "u1").tobytes())
        for p in (self.p_image, self.p_sky, self.p_sphere, self.p_cover, self.p_disc, self.p_bright, self.p_blur, self.p_post, self.p_stars, self.p_line, self.p_points, self.p_copy):
            if "screen" in p:
                p["screen"].value = (w, h)

    # -------------------------------------------------- plumbing
    def _quad(self, prog, corners, uvs=((0, 0), (1, 0), (0, 1), (1, 1))):
        data = np.array([[*c, *u] for c, u in zip(corners, uvs)], "f4")
        self.quad_buf.write(data.tobytes())
        if prog not in self.vaos:
            self.vaos[prog] = self.ctx.vertex_array(prog, [(self.quad_buf, "2f 2f", "pos", "uv")])
        self.vaos[prog].render(moderngl.TRIANGLE_STRIP)

    def _full(self, prog):
        self._quad(prog, ((0, 0), (self.w, 0), (0, self.h), (self.w, self.h)))

    def texture(self, name, mip=True):
        """A picture by its asset name (or a file path) as a texture, kept while memory allows."""
        if name in self.textures:
            self.textures.move_to_end(name)
            return self.textures[name]
        path = Path(name) if str(name).startswith(("build/", "build\\")) else path_of(name)
        with Image.open(path) as im:
            im = im.convert("RGBA")
            data = np.asarray(im)
        tex = self.ctx.texture((data.shape[1], data.shape[0]), 4, data.tobytes())
        if mip:
            tex.build_mipmaps()
            tex.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            tex.anisotropy = 16.0
        tex.repeat_x = name == "mw_pano" or (str(name).startswith("tex_") and name != "tex_rings")
        tex.repeat_y = False
        self.textures[name] = tex
        self.used += data.nbytes * (1.34 if mip else 1)
        while self.used > self.budget and len(self.textures) > 1:
            old, t = self.textures.popitem(last=False)
            self.used -= t.width * t.height * 4 * 1.34
            t.release()
        return tex

    def size(self, name):
        t = self.texture(name)
        return t.width, t.height

    # -------------------------------------------------- frame
    def begin(self, color=(0, 0, 0)):
        self.fbo.use()
        self.fbo.clear(*color, 1.0)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        self.ctx.blend_equation = moderngl.FUNC_ADD

    def snapshot(self):
        """Keep the picture drawn so far, to dissolve from."""
        self.ctx.copy_framebuffer(self.prev_fbo, self.fbo)

    def dissolve(self, amount):
        """Lay the kept picture over the new one with 1 - amount opacity."""
        self.fbo.use()
        self.prev.use(0)
        self.p_copy["src"].value = 0
        self.p_copy["alpha"].value = 1.0 - amount
        self._blend(False)
        self._full(self.p_copy)

    def _blend(self, add):
        self.ctx.blend_func = (moderngl.ONE, moderngl.ONE) if add else (moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA)

    # -------------------------------------------------- pictures
    def image(self, name, cx, cy, width=None, height=None, alpha=1.0, angle=0.0, uv=(0, 0, 1, 1), tint=(1, 1, 1),
              exposure=1.0, gamma=1.0, sat=1.0, soft=0.0, add=False, clip=None):
        """Draw (part of) a picture centred at cx, cy. Give width or height; the other follows the picture's shape."""
        if alpha <= 0.002:
            return
        tex = self.texture(name) if isinstance(name, str) else name
        u0, v0, u1, v1 = uv
        aspect = (tex.width * (u1 - u0)) / (tex.height * (v1 - v0))
        if width is None:
            width = height * aspect
        if height is None:
            height = width / aspect
        c, s = math.cos(angle), math.sin(angle)
        pts = [(cx + c * x - s * y, cy + s * x + c * y) for x, y in ((-width / 2, -height / 2), (width / 2, -height / 2), (-width / 2, height / 2), (width / 2, height / 2))]
        p = self.p_image
        tex.use(0)
        p["tex"].value = 0
        p["tint"].value = (*tint, alpha)
        p["exposure"].value = exposure
        p["gamma"].value = gamma
        p["sat"].value = sat
        p["soft"].value = soft
        p["crop"].value = uv
        p["clipc"].value = clip or (0.0, 0.0, 0.0)
        self._blend(add)
        self._quad(p, pts, ((u0, v0), (u1, v0), (u0, v1), (u1, v1)))
        self._blend(False)

    def cover(self, name, focus=(0.5, 0.5), zoom=1.0, alpha=1.0, box=None, **kw):
        """Fill the frame (or box x0, y0, x1, y1) with a picture, zoomed about a focus point given in picture units."""
        tw, th = self.size(name)
        x0, y0, x1, y1 = box or (0, 0, self.w, self.h)
        bw, bh = x1 - x0, y1 - y0
        s = max(bw / tw, bh / th) * zoom
        vw, vh = bw / s / tw, bh / s / th
        fx = clamp(focus[0], vw / 2, 1 - vw / 2)
        fy = clamp(focus[1], vh / 2, 1 - vh / 2)
        self.image(name, (x0 + x1) / 2, (y0 + y1) / 2, bw, bh, alpha, uv=(fx - vw / 2, fy - vh / 2, fx + vw / 2, fy + vh / 2), **kw)

    # -------------------------------------------------- sky
    def load_stars(self, catalogue):
        """catalogue: (n, 8) float32 rows of x, y, z, magnitude, r, g, b, seed."""
        buf = self.ctx.buffer(catalogue.astype("f4").tobytes())
        self.star_vao = self.ctx.vertex_array(self.p_stars, [(buf, "3f 1f 3f 1f", "dir", "mag", "col", "seed")])
        self.star_count = len(catalogue)

    def focal(self, fov):
        """Stereographic focal length that puts fov (radians) across the width."""
        return (self.w / 2) / (2 * math.tan(fov / 4))

    def sky(self, view, fov, gain=0.7, centre=None, up=None, pano=True, stars=True, mlim=6.5, star_gain=1.0, star_scale=1.0, t=0.0, alpha=1.0, clip=None):
        """The night sky through a camera. view: world (J2000 equatorial) to camera, camera looking along +z, x right, y down."""
        f = self.focal(fov)
        centre = centre or (self.w / 2, self.h / 2)
        view = np.asarray(view, "f4")
        horizon = up is not None
        upv = tuple(np.asarray(up, "f4")) if horizon else (0.0, 0.0, 1.0)
        if pano and gain > 0:
            tex = self.texture("mw_pano")
            p = self.p_sky
            tex.use(0)
            p["pano"].value = 0
            p["view"].write(view.T.copy().tobytes())  # GLSL is column-major
            p["gal"].write(GAL.T.copy().tobytes())
            p["focal"].value = f
            p["centre"].value = centre
            p["gain"].value = gain * alpha
            p["up"].value = upv
            p["horizon"].value = 1.0 if horizon else 0.0
            p["lod"].value = max(0.0, math.log2(max(1e-3, tex.width / (2 * math.pi) / f * 1.3))) + 1.2
            p["shift"].value = PANO_SHIFT
            p["clipc"].value = clip or (0.0, 0.0, 0.0)
            self._blend(True)
            self._full(p)
        if stars and self.star_vao is not None:
            self.ctx.enable(moderngl.PROGRAM_POINT_SIZE)
            p = self.p_stars
            p["view"].write(view.T.copy().tobytes())
            p["focal"].value = f
            p["centre"].value = centre
            p["mlim"].value = mlim
            p["gain"].value = star_gain * alpha
            p["scale"].value = star_scale
            p["up"].value = upv
            p["horizon"].value = 1.0 if horizon else 0.0
            p["time"].value = t
            p["clipc"].value = clip or (0.0, 0.0, 0.0)
            self._blend(True)
            self.star_vao.render(moderngl.POINTS)
        self._blend(False)

    def project(self, view, fov, dirs, centre=None):
        """Screen positions of unit vectors (n, 3) in the same camera; points behind are NaN."""
        f = self.focal(fov)
        centre = centre or (self.w / 2, self.h / 2)
        c = np.asarray(dirs, "f8") @ np.asarray(view, "f8").T
        th = np.arccos(np.clip(c[:, 2], -1, 1))
        rr = np.hypot(c[:, 0], c[:, 1]) + 1e-12
        k = 2 * np.tan(th / 2) / rr * f
        out = np.stack([centre[0] + c[:, 0] * k, centre[1] + c[:, 1] * k], 1)
        out[c[:, 2] < -0.1] = np.nan
        return out

    # -------------------------------------------------- planets
    def sphere(self, tex, cx, cy, r, body, sun, atmos=(0, 0, 0), thick=0.0, alpha=1.0, night=None, clouds=None, cloud_turn=0.0,
               emissive=False, limb=0.0, ring=None, ambient=0.02, exposure=1.0):
        """A lit globe. body: 3x3 rotation from the body's frame (pole +y) to the camera (x right, y up, z towards us).
        sun: unit vector towards the light in camera axes. ring: (inner, outer) in planet radii, using the ring texture."""
        if alpha <= 0.002 or r < 0.5:
            return
        p = self.p_sphere
        self.texture(tex).use(0)
        p["surf"].value = 0
        if night:
            self.texture(night).use(1)
            p["night"].value = 1
        if clouds:
            self.texture(clouds).use(2)
            p["clouds"].value = 2
        if ring:
            self.texture("tex_rings").use(3)
            p["ringtex"].value = 3
        p["has_night"].value = 1.0 if night else 0.0
        p["has_clouds"].value = 1.0 if clouds else 0.0
        p["cloud_turn"].value = cloud_turn
        p["centre"].value = (cx, cy)
        p["radius"].value = r
        p["body"].write(np.asarray(body, "f4").T.copy().tobytes())
        sun = np.asarray(sun, "f4")
        p["sun"].value = tuple(sun / np.linalg.norm(sun))
        p["atmos"].value = atmos
        p["thick"].value = thick
        p["alpha"].value = alpha
        p["emissive"].value = 1.0 if emissive else 0.0
        p["limb"].value = limb
        p["ring_in"].value = ring[0] if ring else 0.0
        p["ring_out"].value = ring[1] if ring else 0.0
        p["ambient"].value = ambient
        p["exposure"].value = exposure
        reach = r * max(1 + 6 * thick, ring[1] + 0.05 if ring else 1.0) + 2
        self._quad(p, ((cx - reach, cy - reach), (cx + reach, cy - reach), (cx - reach, cy + reach), (cx + reach, cy + reach)))

    # -------------------------------------------------- drawing
    def lines(self, polylines, color=GOLD, width=1.6, alpha=1.0, dash=None, closed=False, add=False):
        """Hairlines that overlap without doubling: coverage is gathered first, then tinted once."""
        if alpha <= 0.002:
            return
        verts = []
        hw = width / 2
        for pts in polylines:
            pts = np.asarray(pts, "f8")
            if closed:
                pts = np.vstack([pts, pts[:1]])
            ok = ~np.isnan(pts).any(1)
            run = 0.0
            for i in range(len(pts) - 1):
                if not (ok[i] and ok[i + 1]):
                    continue
                a, b = pts[i], pts[i + 1]
                d = b - a
                L = math.hypot(*d)
                if L < 1e-6:
                    continue
                n = np.array([-d[1], d[0]]) / L * (hw + 1)
                t = d / L * 0.5
                a2, b2 = a - t, b + t
                q = [(a2 + n, hw + 1, run), (a2 - n, -hw - 1, run), (b2 + n, hw + 1, run + L), (b2 - n, -hw - 1, run + L)]
                for k in (0, 1, 2, 1, 3, 2):
                    (x, y), e, s = q[k]
                    verts.append((x, y, e, hw, s))
                run += L
        if not verts:
            return
        data = np.array(verts, "f4")
        self.mask_fbo.use()
        self.mask_fbo.clear(0.0)
        self.ctx.blend_equation = moderngl.MAX
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE
        self.p_line["dash"].value = dash or (0.0, 0.0)
        for i in range(0, len(data), 200000):
            chunk = data[i : i + 200000]
            self.line_buf.orphan(max(chunk.nbytes, 64))
            self.line_buf.write(chunk.tobytes())
            self.line_vao.render(moderngl.TRIANGLES, vertices=len(chunk))
        self.ctx.blend_equation = moderngl.FUNC_ADD
        self.fbo.use()
        self._blend(add)
        self.mask.use(0)
        p = self.p_cover
        p["tex"].value = 0
        p["tint"].value = (*color, alpha)
        self._full(p)
        self._blend(False)

    def points(self, xy, colors, sizes, bright, alpha=1.0):
        """Glowing points in screen space (additive): xy (n, 2), colours (n, 3), sizes (n,) in pixels, brightness (n,)."""
        n = len(xy)
        if n == 0 or alpha <= 0.002:
            return
        data = np.zeros((n, 7), "f4")
        data[:, :2] = xy
        data[:, 2] = np.broadcast_to(sizes, n)
        data[:, 3:6] = np.broadcast_to(colors, (n, 3))
        data[:, 6] = np.broadcast_to(bright, n) * alpha
        data = data[~np.isnan(data).any(1)]
        self.point_buf.orphan(max(data.nbytes, 64))
        self.point_buf.write(data.tobytes())
        self.ctx.enable(moderngl.PROGRAM_POINT_SIZE)
        self._blend(True)
        self.point_vao.render(moderngl.POINTS, vertices=len(data))
        self._blend(False)

    def ground(self, ridge, color=(0.006, 0.008, 0.014), alpha=1.0, rim=(0.10, 0.12, 0.17)):
        """Fill everything below a left-to-right ridge line with a dark ground, its edge lit faintly by the sky."""
        ridge = np.asarray(ridge, "f8")
        ridge = ridge[~np.isnan(ridge).any(1)]
        if len(ridge) < 2:
            return
        verts = []
        bottom = self.h + 10
        for (x0, y0), (x1, y1) in zip(ridge, ridge[1:]):
            q = [(x0, y0), (x0, bottom), (x1, y1), (x1, bottom)]
            for k in (0, 1, 2, 1, 3, 2):
                verts.append((*q[k], 0.0, 4.0, 0.0))
        data = np.array(verts, "f4")
        self.mask_fbo.use()
        self.mask_fbo.clear(0.0)
        self.ctx.blend_equation = moderngl.MAX
        self.ctx.blend_func = moderngl.ONE, moderngl.ONE
        self.p_line["dash"].value = (0.0, 0.0)
        self.line_buf.orphan(max(data.nbytes, 64))
        self.line_buf.write(data.tobytes())
        self.line_vao.render(moderngl.TRIANGLES, vertices=len(data))
        self.ctx.blend_equation = moderngl.FUNC_ADD
        self.fbo.use()
        self._blend(False)
        self.mask.use(0)
        self.p_cover["tex"].value = 0
        self.p_cover["tint"].value = (*color, alpha)
        self._full(self.p_cover)
        self.lines([ridge], color, 1.5, alpha)
        self.lines([ridge], rim, 1.2, alpha * 0.6, add=True)

    def line(self, pts, color=GOLD, width=1.6, alpha=1.0, **kw):
        self.lines([pts], color, width, alpha, **kw)

    def circle(self, cx, cy, r, color=GOLD, width=1.6, alpha=1.0, n=None, **kw):
        n = n or max(24, int(r * 0.8))
        a = np.linspace(0, 2 * np.pi, n + 1)
        self.lines([np.stack([cx + r * np.cos(a), cy + r * np.sin(a)], 1)], color, width, alpha, **kw)

    def disc(self, cx, cy, r, color=IVORY, alpha=1.0, ring=0.0, glow=False, add=False):
        if alpha <= 0.002:
            return
        p = self.p_disc
        p["centre"].value = (cx, cy)
        p["radius"].value = r
        p["tint"].value = (*color, alpha)
        p["ring"].value = ring
        p["glow"].value = 1.0 if glow else 0.0
        e = r * (2.2 if glow else 1.0) + ring + 2
        self._blend(add or glow)
        self._quad(p, ((cx - e, cy - e), (cx + e, cy - e), (cx - e, cy + e), (cx + e, cy + e)))
        self._blend(False)

    def glow(self, cx, cy, r, color, alpha=1.0):
        self.disc(cx, cy, r, color, alpha, glow=True)

    def rect(self, x0, y0, x1, y1, color=(0, 0, 0), alpha=1.0):
        p = self.p_image
        self.white.use(0)
        p["tex"].value = 0
        p["tint"].value = (*color, alpha)
        p["exposure"].value = 1.0
        p["gamma"].value = 1.0
        p["sat"].value = 1.0
        p["soft"].value = 0.0
        p["clipc"].value = (0.0, 0.0, 0.0)
        self._quad(p, ((x0, y0), (x1, y0), (x0, y1), (x1, y1)))

    def gradient(self, y0, y1, color=(0, 0, 0), a0=0.0, a1=0.8, vertical=True):
        """A darkening band, for legibility over pictures."""
        g = np.linspace(a0, a1, 256, dtype="f4")
        key = ("grad", a0, a1)
        if key not in self.textcache:
            im = np.repeat(np.repeat(g[:, None], 4, 1)[:, None, :], 2, 1)
            im[..., :3] = 1.0
            t = self.ctx.texture((2, 256), 4, (im * 255).astype("u1").tobytes())
            self.textcache[key] = (t, 0, 0)
        t = self.textcache[key][0]
        self.image(t, self.w / 2, (y0 + y1) / 2, self.w, abs(y1 - y0), 1.0, uv=(0, 0, 1, 1) if y1 > y0 else (0, 1, 1, 0), tint=color)

    def text(self, x, y, s, size, face="serif", color=IVORY, alpha=1.0, anchor="m", spacing=0.0, add=False, shadow=0.0):
        """Type whose capitals are centred on y; anchor l, m or r places x at the left, middle or right. Returns the width."""
        if alpha <= 0.002 or not s:
            return 0
        key = (s, face, size, spacing)
        if key not in self.textcache:
            a, pad, asc = lettering(s, face, size, spacing)
            rgba = np.zeros(a.shape + (4,), "u1")
            rgba[..., :3] = 255
            rgba[..., 3] = (a * 255).astype("u1")
            t = self.ctx.texture((a.shape[1], a.shape[0]), 4, rgba.tobytes())
            t.build_mipmaps()
            t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            self.textcache[key] = (t, pad, asc)
            if len(self.textcache) > 400:
                self.textcache.popitem(last=False)[1][0].release()
        t, pad, asc = self.textcache[key]
        w, h = t.width, t.height
        cap = size * (0.63 if face in ("title", "serif", "italic") else 0.70)
        if any(ord(c) > 0x2E7F for c in s):
            cap = size * 0.80
        cx = {"l": x - pad + w / 2, "m": x, "r": x + pad - w / 2}[anchor]
        cy = y - (pad + asc - cap / 2) + h / 2
        if shadow:
            self.image(t, cx + 1.5, cy + 2.5, w, h, alpha * shadow, tint=(0, 0, 0))
        self.image(t, cx, cy, w, h, alpha, tint=color, add=add)
        return w - 2 * pad

    def measure(self, s, size, face="serif", spacing=0.0):
        a, pad, _ = lettering(s, face, size, spacing)
        return a.shape[1] - 2 * pad

    # -------------------------------------------------- finishing
    def finish(self, fade=1.0, caption=None, bloom=0.4, grain=0.010, vignette=0.5, threshold=0.78):
        ctx = self.ctx
        ctx.disable(moderngl.BLEND)
        src = self.hdr
        for i, (a, b, fa, fb) in enumerate(self.levels):
            fa.use()
            src.use(0)
            p = self.p_bright if i == 0 else self.p_blur
            if i == 0:
                p["src"].value = 0
                p["texel"].value = (1 / self.w, 1 / self.h)
                p["threshold"].value = threshold
                self._full_sized(p, a.width, a.height)
            else:
                p["src"].value = 0
                p["step"].value = (0.0, 0.0)
                self._full_sized(p, a.width, a.height)
            for direction in ((1 / a.width, 0), (0, 1 / a.height)):
                (fb if direction[0] else fa).use()
                (a if direction[0] else b).use(0)
                self.p_blur["src"].value = 0
                self.p_blur["step"].value = (direction[0] * 1.6, direction[1] * 1.6)
                self._full_sized(self.p_blur, a.width, a.height)
            src = a
        self.ldr_fbo.use()
        p = self.p_post
        self.hdr.use(0)
        for i, (a, *_) in enumerate(self.levels):
            a.use(i + 1)
            p[f"b{i + 1}"].value = i + 1
        p["hdr"].value = 0
        p["bloom"].value = bloom
        p["fade"].value = fade
        p["grain"].value = grain
        p["frame"].value = float(self.frame_no % 977)
        p["vignette"].value = vignette
        self._full(p)
        self.frame_no += 1
        ctx.enable(moderngl.BLEND)
        ctx.blend_func = moderngl.ONE, moderngl.ONE_MINUS_SRC_ALPHA
        if caption:
            self._caption(*caption)
        data = np.frombuffer(self.ldr_fbo.read(components=3), "u1").reshape(self.h, self.w, 3)
        return data

    def _full_sized(self, prog, w, h):
        """A full-viewport pass into a smaller target: positions in that target's pixels."""
        if "screen" in prog:
            prog["screen"].value = (w, h)
        self.ctx.viewport = (0, 0, w, h)
        self._quad(prog, ((0, 0), (w, 0), (0, h), (w, h)))
        self.ctx.viewport = (0, 0, self.w, self.h)
        if "screen" in prog:
            prog["screen"].value = (self.w, self.h)

    def _caption(self, en, zh, alpha):
        key = ("cap", en, zh)
        if key not in self.textcache:
            im = caption_image(en, zh, self.w)
            t = self.ctx.texture((im.shape[1], im.shape[0]), 4, im.tobytes())
            self.textcache[key] = (t, 0, 0)
            if len(self.textcache) > 400:
                self.textcache.popitem(last=False)[1][0].release()
        t = self.textcache[key][0]
        scale = self.w / W
        self.image(t, self.w / 2, self.h - 44 * scale - t.height / 2, t.width, t.height, alpha)


def caption_image(en, zh, width=W):
    """English over Chinese, warm white over soft gold, with a soft shadow and no panel."""
    s = width / W
    a_en, pad_en, _ = lettering(en, "sans", round(33 * s))
    a_zh, pad_zh, _ = lettering(zh, "hansans", round(30 * s)) if zh else (np.zeros((0, 1), "f4"), 0, 0)
    gap = round(4 * s)
    wmax = max(a_en.shape[1], a_zh.shape[1])
    h = a_en.shape[0] + gap + a_zh.shape[0]
    cov_en = np.zeros((h, wmax), "f4")
    cov_zh = np.zeros((h, wmax), "f4")
    x = (wmax - a_en.shape[1]) // 2
    cov_en[: a_en.shape[0], x : x + a_en.shape[1]] = a_en
    if zh:
        x = (wmax - a_zh.shape[1]) // 2
        cov_zh[a_en.shape[0] + gap :, x : x + a_zh.shape[1]] = a_zh
    both = np.maximum(cov_en, cov_zh)
    sh = np.asarray(Image.fromarray((both * 255).astype("u1")).filter(ImageFilter.GaussianBlur(3.2 * s)), "f4") / 255
    sh = np.clip(sh * 1.9, 0, 0.88)
    en_col, zh_col = np.array([1.0, 0.97, 0.92]), np.array([0.96, 0.82, 0.55])
    rgb = cov_en[..., None] * en_col + cov_zh[..., None] * zh_col
    a = np.clip(both + sh * (1 - both), 0, 1)
    out = np.zeros((h, wmax, 4), "f4")
    out[..., :3] = rgb  # premultiplied by coverage already; the shadow is black
    out[..., 3] = a
    # the image shader premultiplies, so store straight colour
    straight = np.where(a[..., None] > 1e-4, out[..., :3] / np.maximum(a[..., None], 1e-4), 0)
    out[..., :3] = straight
    return (np.clip(out, 0, 1) * 255).astype("u1")
