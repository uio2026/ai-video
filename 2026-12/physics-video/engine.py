"""The GPU stage: a small raymarched studio for objects, a rippling water surface, photographs and footage,
hairline drawing, formulas and type, composed in a float buffer and finished with bloom, vignette and grain.
Pixel coordinates throughout, origin at the top left, y down."""

import io
import math
import os
import subprocess as sp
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
AMBER = (1.0, 0.70, 0.34)
DIMAMBER = (0.66, 0.50, 0.32)
CYAN = (0.42, 0.78, 1.0)
RED = (1.0, 0.38, 0.30)
GREEN = (0.45, 0.92, 0.62)
VIOLET = (0.72, 0.56, 1.0)
INK = (0.006, 0.010, 0.020)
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

FS_GLOW = """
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


FS_STUDIO = """
#version 330
uniform vec2 screen;
uniform vec3 cam_pos; uniform vec3 cam_tgt; uniform float cam_fov;
uniform int ns; uniform int nc; uniform int nb; uniform int nt;
uniform vec4 SP[24]; uniform vec4 SM[24];                 // sphere: centre, radius | colour, material
uniform vec4 CA[32]; uniform vec4 CB[32]; uniform vec4 CM[32];  // capsule: end a, radius | end b | colour, material
uniform vec4 BP[12]; uniform vec4 BS[12]; uniform vec4 BM[12];  // box: centre, turn about z | half size, rounding | colour, material
uniform vec4 TP[20]; uniform vec4 TQ[20]; uniform vec4 TM[20];  // torus: centre, big radius | small radius, axis | colour, material
uniform float floor_y; uniform vec3 floor_col; uniform float grid; uniform float floor_refl; uniform float floor_on;
uniform vec3 key_dir; uniform vec3 key_col; uniform vec3 fill_col; uniform vec3 rim_col; uniform vec3 bg; uniform float fog;
uniform vec4 spot; uniform int spp; uniform float exposure; uniform float alpha;
in vec2 v_px; out vec4 color;

float sdBox(vec3 p, vec3 b, float r){ vec3 q = abs(p) - b + r; return length(max(q, 0.0)) + min(max(q.x, max(q.y, q.z)), 0.0) - r; }
float sdCap(vec3 p, vec3 a, vec3 b, float r){ vec3 pa = p - a, ba = b - a; float h = clamp(dot(pa, ba) / max(dot(ba, ba), 1e-9), 0.0, 1.0); return length(pa - ba * h) - r; }
float sdTorus(vec3 p, float R, float r, float ax){
  vec2 q = ax < 0.5 ? vec2(length(p.yz) - R, p.x) : (ax < 1.5 ? vec2(length(p.xz) - R, p.y) : vec2(length(p.xy) - R, p.z));
  return length(q) - r;
}
vec2 map(vec3 p){
  vec2 res = vec2(1e9, -1.0);
  for (int i = 0; i < ns; i++){ float d = length(p - SP[i].xyz) - SP[i].w; if (d < res.x) res = vec2(d, float(i)); }
  for (int i = 0; i < nc; i++){ float d = sdCap(p, CA[i].xyz, CB[i].xyz, CA[i].w); if (d < res.x) res = vec2(d, 100.0 + float(i)); }
  for (int i = 0; i < nb; i++){
    vec3 q = p - BP[i].xyz; float c = cos(BP[i].w), s = sin(BP[i].w);
    q.xy = vec2(c * q.x + s * q.y, -s * q.x + c * q.y);
    float d = sdBox(q, BS[i].xyz, BS[i].w); if (d < res.x) res = vec2(d, 200.0 + float(i)); }
  for (int i = 0; i < nt; i++){ float d = sdTorus(p - TP[i].xyz, TP[i].w, TQ[i].x, TQ[i].y); if (d < res.x) res = vec2(d, 300.0 + float(i)); }
  return res;
}
vec4 matof(float id){
  int i = int(id + 0.5);
  if (i < 100) return SM[i];
  if (i < 200) return CM[i - 100];
  if (i < 300) return BM[i - 200];
  return TM[i - 300];
}
vec3 normal(vec3 p){
  const vec2 k = vec2(1.0, -1.0); float e = 0.0004;
  return normalize(k.xyy * map(p + k.xyy * e).x + k.yyx * map(p + k.yyx * e).x + k.yxy * map(p + k.yxy * e).x + k.xxx * map(p + k.xxx * e).x);
}
vec2 march(vec3 ro, vec3 rd, float tmax, int steps){
  float t = 0.002;
  for (int i = 0; i < steps; i++){
    vec2 h = map(ro + rd * t);
    if (h.x < 0.0003 * t + 0.00005) return vec2(t, h.y);
    t += h.x * 0.92;
    if (t > tmax) break;
  }
  return vec2(-1.0);
}
float shadow(vec3 ro, vec3 rd){
  float res = 1.0, t = 0.01;
  for (int i = 0; i < 48; i++){
    float h = map(ro + rd * t).x;
    res = min(res, 9.0 * h / t);
    t += clamp(h, 0.01, 0.4);
    if (res < 0.002 || t > 12.0) break;
  }
  return clamp(res, 0.0, 1.0);
}
float occlusion(vec3 p, vec3 n){
  float o = 0.0, s = 1.0;
  for (int i = 1; i <= 5; i++){ float h = 0.02 + 0.06 * float(i); o += (h - map(p + n * h).x) * s; s *= 0.7; }
  return clamp(1.0 - 2.2 * o, 0.0, 1.0);
}
vec3 backdrop(vec3 d){ return bg * (1.0 + 2.2 * exp(-abs(d.y - 0.02) * 5.0)); }
vec3 env(vec3 d){
  vec3 c = backdrop(d) + fill_col * 0.10 * smoothstep(-0.1, 0.9, d.y);
  vec3 k = normalize(key_dir);
  float s = dot(d, k);
  c += key_col * (smoothstep(0.94, 0.975, s) * 3.2 + pow(max(s, 0.0), 16.0) * 0.18);
  c += rim_col * smoothstep(0.05, 0.0, abs(d.y - 0.16)) * smoothstep(-0.1, 0.7, -d.z) * 1.6;
  c += fill_col * smoothstep(0.08, 0.0, abs(d.x + 0.75)) * smoothstep(-0.2, 0.3, d.y) * 0.9;
  c += rim_col * smoothstep(0.08, 0.0, abs(d.x - 0.8)) * smoothstep(-0.2, 0.3, d.y) * 0.7;
  return c;
}
float pool(vec3 p){ return spot.w > 0.0 ? exp(-pow(length(p.xz - spot.xz) / spot.w, 2.0)) : 1.0; }
vec3 floorshade(vec3 p, out vec3 n){
  n = vec3(0.0, 1.0, 0.0);
  vec3 a = floor_col;
  if (grid > 0.0){
    vec2 g = abs(fract(p.xz / grid + 0.5) - 0.5) * grid;
    float w = fwidth(p.x) + fwidth(p.z) + 0.002;
    float line = 1.0 - smoothstep(0.0, w * 1.2, min(g.x, g.y));
    a += vec3(0.05, 0.07, 0.09) * line;
  }
  return a;
}
float hash13(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 p){
  vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash13(i), hash13(i + vec3(1, 0, 0)), f.x), mix(hash13(i + vec3(0, 1, 0)), hash13(i + vec3(1, 1, 0)), f.x), f.y),
             mix(mix(hash13(i + vec3(0, 0, 1)), hash13(i + vec3(1, 0, 1)), f.x), mix(hash13(i + vec3(0, 1, 1)), hash13(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
vec3 albedo(vec3 p, vec4 m){
  float kind = floor(m.w + 0.01);
  if (abs(kind - 5.0) < 0.5){            // wood: long grain along x
    float g = vnoise(vec3(p.x * 2.0, p.y * 60.0, p.z * 60.0)) * 0.6 + vnoise(vec3(p.x * 0.6, p.y * 14.0, p.z * 14.0)) * 0.4;
    float ring = 0.5 + 0.5 * sin(g * 18.0);
    return m.rgb * mix(0.65, 1.1, ring);
  }
  return m.rgb;
}
vec3 light(vec3 p, vec3 n, vec3 rd, vec4 m, float sh, float ao, vec3 refl){
  float kind = floor(m.w + 0.01);
  vec3 a = albedo(p, m);
  if (abs(kind - 3.0) < 0.5) return a;
  vec3 k = normalize(key_dir);
  float dif = max(dot(n, k), 0.0) * sh;
  float sky = 0.5 + 0.5 * n.y;
  float bounce = clamp(-n.y, 0.0, 1.0) * 0.4;
  vec3 h = normalize(k - rd);
  float nv = clamp(dot(n, -rd), 0.0, 1.0);
  float lit = pool(p);
  vec3 amb = (fill_col * sky * 0.55 + floor_col * bounce * 2.0) * ao;
  if (abs(kind - 2.0) < 0.5){            // metal
    vec3 F = a + (1.0 - a) * pow(1.0 - nv, 5.0);
    float spec = pow(max(dot(n, h), 0.0), 220.0) * 6.0 * sh;
    return F * refl * mix(0.6, 1.0, ao) + a * spec * key_col + a * amb * 0.15;
  }
  float F = 0.04 + 0.96 * pow(1.0 - nv, 5.0);
  float shine = abs(kind - 1.0) < 0.5 ? 1.0 : (abs(kind - 5.0) < 0.5 ? 0.25 : 0.0);
  vec3 col = a * (key_col * dif * lit + amb);
  col += key_col * pow(max(dot(n, h), 0.0), 90.0) * 2.0 * sh * shine;
  col = mix(col, refl, F * shine * 0.9);
  return col;
}
vec3 simple(vec3 p, vec3 n, vec3 rd, vec4 m){
  vec3 k = normalize(key_dir);
  float kind = floor(m.w + 0.01);
  vec3 a = albedo(p, m);
  if (abs(kind - 3.0) < 0.5) return a;
  float dif = max(dot(n, k), 0.0);
  vec3 c = a * (key_col * dif * pool(p) + fill_col * (0.5 + 0.5 * n.y) * 0.35);
  if (abs(kind - 2.0) < 0.5) c = a * env(reflect(rd, n)) * 0.9 + a * pow(max(dot(n, normalize(k - rd)), 0.0), 200.0) * 4.0 * key_col;
  return c;
}
vec3 trace(vec3 ro, vec3 rd){
  float tp = (floor_on > 0.5 && rd.y < 0.0) ? (floor_y - ro.y) / rd.y : 1e9;
  vec2 h = march(ro, rd, min(tp, 60.0), 160);
  vec3 col; float t;
  if (h.x > 0.0){
    t = h.x;
    vec3 p = ro + rd * t, n = normal(p);
    vec4 m = matof(h.y);
    float kind = floor(m.w + 0.01);
    float sh = shadow(p + n * 0.002, normalize(key_dir));
    float ao = occlusion(p, n);
    vec3 refl = vec3(0.0);
    if (kind < 2.5 || kind > 4.5){
      vec3 r = reflect(rd, n);
      float tp2 = (floor_on > 0.5 && r.y < 0.0) ? (floor_y - p.y) / r.y : 1e9;
      vec2 g = march(p + n * 0.003, r, min(tp2, 30.0), 72);
      if (g.x > 0.0){ vec3 q = p + n * 0.003 + r * g.x; refl = simple(q, normal(q), r, matof(g.y)); }
      else if (tp2 < 1e8){ vec3 q = p + r * tp2, fn; vec3 a = floorshade(q, fn); refl = a * (key_col * max(dot(fn, normalize(key_dir)), 0.0) * pool(q) + fill_col * 0.3); refl = mix(refl, backdrop(r), 1.0 - exp(-fog * tp2)); }
      else refl = env(r);
    }
    col = light(p, n, rd, m, sh, ao, refl);
  } else if (tp < 1e8){
    t = tp;
    vec3 p = ro + rd * t, n;
    vec3 a = floorshade(p, n);
    float sh = shadow(p + n * 0.002, normalize(key_dir));
    float ao = occlusion(p, n);
    col = a * (key_col * max(dot(n, normalize(key_dir)), 0.0) * sh * pool(p) + fill_col * 0.25 * ao) * mix(0.35, 1.0, ao);
    vec3 r = reflect(rd, n);
    vec2 g = march(p + n * 0.002, r, 30.0, 72);
    vec3 refl = g.x > 0.0 ? simple(p + r * g.x, normal(p + r * g.x), r, matof(g.y)) : env(r) * 0.25;
    float F = 0.04 + 0.96 * pow(1.0 - clamp(dot(n, -rd), 0.0, 1.0), 5.0);
    col += refl * floor_refl * mix(0.35, 1.0, F) * (g.x > 0.0 ? exp(-g.x * 1.2) : 0.3);
  } else {
    return backdrop(rd);
  }
  return mix(col, backdrop(rd), 1.0 - exp(-fog * t));
}
void main(){
  vec3 f = normalize(cam_tgt - cam_pos);
  vec3 r = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
  vec3 u = cross(r, f);
  float focal = (screen.y * 0.5) / tan(cam_fov * 0.5);
  vec3 c = vec3(0.0);
  for (int i = 0; i < spp; i++) for (int j = 0; j < spp; j++){
    vec2 o = (vec2(float(i), float(j)) + 0.5) / float(spp) - 0.5;
    vec2 q = v_px + o - screen * 0.5;
    vec3 rd = normalize(f * focal + r * q.x - u * q.y);
    c += trace(cam_pos, rd);
  }
  c /= float(spp * spp);
  color = vec4(c * exposure * alpha, alpha);
}
"""

FS_WATER = """
#version 330
uniform vec2 screen;
uniform vec3 cam_pos; uniform vec3 cam_tgt; uniform float cam_fov;
uniform int nw; uniform vec4 WA[24]; uniform vec4 WB[24];   // x, z, start, kind | amplitude, wavenumber, speed, width
uniform float time; uniform vec3 deep; uniform vec3 shallow; uniform vec3 sky; uniform vec3 key_dir; uniform vec3 key_col;
uniform float extent; uniform float tiles; uniform float caustic; uniform float alpha; uniform float relief;
uniform vec4 drop; uniform vec4 wall; uniform float wall_gap;  // wall: x centre, half thickness, slit z a, slit z b
in vec2 v_px; out vec4 color;

float height(vec2 p){
  float h = 0.0;
  for (int i = 0; i < nw; i++){
    vec4 a = WA[i], b = WB[i];
    float tau = time - a.z;
    if (tau <= 0.0) continue;
    int kind = int(a.w + 0.5);
    if (kind == 2){                       // a plane wave moving in +x from x = a.x
      float x = p.x - a.x; float front = b.z * tau - x;
      float side = wall.y > 0.0 ? smoothstep(wall.x + wall.y, wall.x - wall.y, p.x) : 1.0;
      h += b.x * sin(b.y * front) * smoothstep(0.0, 6.2832 / b.y, front) * side * step(0.0, x);
      continue;
    }
    vec2 d = p - a.xy; float r = length(d);
    if (kind == 0){                       // a drop: a spreading ring that fades
      float s = r - b.z * tau;
      float env = exp(-s * s / (b.w * b.w)) * exp(-tau * 0.55) / (1.0 + r * 1.2);
      h += b.x * env * cos(b.y * s);
    } else {                              // a steady source; kind 3 only beyond the wall
      float front = b.z * tau - r;
      float side = kind == 3 ? smoothstep(wall.x - wall.y * 0.5, wall.x + wall.y, p.x) : 1.0;
      h += b.x * sin(b.y * front) * smoothstep(0.0, 6.2832 / b.y, front) / sqrt(1.0 + r * b.y * 0.35) * side;
    }
  }
  return h;
}
float onwall(vec2 p){
  if (wall.y <= 0.0) return 0.0;
  float inx = step(abs(p.x - wall.x), wall.y);
  float gap = step(abs(p.y - wall.z), wall_gap) + step(abs(p.y - wall.w), wall_gap);
  return inx * (1.0 - clamp(gap, 0.0, 1.0));
}
vec3 skyc(vec3 d){
  vec3 c = mix(sky * 2.0, sky * 0.45, smoothstep(0.0, 0.6, d.y));
  c += key_col * 0.10 * exp(-max(d.y, 0.0) * 9.0);
  float s = max(dot(d, normalize(key_dir)), 0.0);
  c += key_col * (pow(s, 2500.0) * 12.0 + pow(s, 80.0) * 0.05);
  return c;
}
void main(){
  vec3 f = normalize(cam_tgt - cam_pos);
  vec3 r = normalize(cross(f, vec3(0.0, 1.0, 0.0)));
  vec3 u = cross(r, f);
  float focal = (screen.y * 0.5) / tan(cam_fov * 0.5);
  vec3 total = vec3(0.0);
  for (int si = 0; si < 2; si++) for (int sj = 0; sj < 2; sj++){
  vec2 q = v_px + (vec2(float(si), float(sj)) - 0.5) * 0.5 - screen * 0.5;
  vec3 rd = normalize(f * focal + r * q.x - u * q.y);
  vec3 col = vec3(0.0);
  float t = rd.y < 0.0 ? -cam_pos.y / rd.y : -1.0;
  bool drew = false;
  if (drop.w > 0.0){                       // a falling drop, as a small lens of water
    vec3 oc = cam_pos - drop.xyz; float b = dot(oc, rd), c = dot(oc, oc) - drop.w * drop.w, h = b * b - c;
    if (h > 0.0){
      float td = -b - sqrt(h);
      if (td > 0.0 && (t < 0.0 || td < t)){
        vec3 n = normalize(cam_pos + rd * td - drop.xyz);
        float F = 0.04 + 0.96 * pow(1.0 - clamp(dot(n, -rd), 0.0, 1.0), 5.0);
        float rim = pow(1.0 - clamp(dot(n, -rd), 0.0, 1.0), 2.0);
        vec3 body = shallow * (0.10 + 0.5 * pow(clamp(dot(refract(rd, n, 0.75), -n), 0.0, 1.0), 6.0));
        col = body + skyc(reflect(rd, n)) * (F + rim * 0.5) + key_col * pow(max(dot(reflect(rd, n), normalize(key_dir)), 0.0), 300.0) * 10.0;
        drew = true;
      }
    }
  }
  if (!drew && t > 0.0){
    vec2 p = (cam_pos + rd * t).xz;
    float e = 0.004 + t * 0.0009;
    float h0 = height(p);
    float hx = height(p + vec2(e, 0.0)), hz = height(p + vec2(0.0, e));
    float hxm = height(p - vec2(e, 0.0)), hzm = height(p - vec2(0.0, e));
    vec3 n = normalize(vec3(-(hx - hxm) / (2.0 * e) * relief, 1.0, -(hz - hzm) / (2.0 * e) * relief));
    float lap = (hx + hxm + hz + hzm - 4.0 * h0) / (e * e);
    float F = 0.02 + 0.98 * pow(1.0 - clamp(dot(n, -rd), 0.0, 1.0), 5.0);
    vec3 refl = skyc(reflect(rd, n));
    vec3 tr = refract(rd, n, 0.75);
    vec2 bed = p + tr.xz / max(-tr.y, 0.2) * 0.35;
    vec3 under = deep;
    if (tiles > 0.0){
      vec2 g = abs(fract(bed / tiles + 0.5) - 0.5) * tiles;
      under += shallow * 0.06 * (1.0 - smoothstep(0.0, 0.010 + t * 0.0010, min(g.x, g.y)));
    }
    under += shallow * clamp(-lap * caustic, -0.4, 3.0) + shallow * 0.08;
    col = mix(under, refl, F);
    float w = onwall(p);
    if (w > 0.0){
      vec2 dw = vec2(abs(p.x - wall.x) / wall.y, 0.0);
      col = mix(col, vec3(0.10, 0.11, 0.13) + key_col * 0.12 * (1.0 - dw.x), w);
    }
    col *= smoothstep(extent, extent * 0.55, length(p - cam_tgt.xz));
  }
  total += col;
  }
  color = vec4(total * 0.25 * alpha, alpha);
}
"""

# ------------------------------------------------------------------ type

FONTS = {"title": ("Spectral-ExtraLight", None), "serif": ("Spectral-Light", None), "italic": ("Spectral-LightItalic", None),
         "regular": ("Spectral-Regular", None), "sans": ("PlexSans", 400), "sanslight": ("PlexSans", 300), "sansbold": ("PlexSans", 560),
         "han": ("NotoSerifSC", 400), "hanlight": ("NotoSerifSC", 300), "hansans": ("NotoSansSC", 400), "hansansbold": ("NotoSansSC", 500)}
LATIN = ("title", "serif", "italic", "regular", "sans", "sanslight", "sansbold")


@lru_cache(None)
def font(name, size):
    file, weight = FONTS[name]
    f = ImageFont.truetype(f"build/fonts/{file}.ttf", size)
    if weight:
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
    han = {"title": "hanlight", "serif": "han", "italic": "han", "regular": "han", "sans": "hansans", "sanslight": "hansans", "sansbold": "hansansbold"}.get(face, face)
    latin = face if face in LATIN else "sans"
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


def lettering(text, face, size, spacing=0.0):
    """White type on transparency as float alpha (h, w). spacing: tracking in ems."""
    parts = runs(text, face)
    asc = max(font(f, size).getmetrics()[0] for f, _ in parts)
    desc = max(font(f, size).getmetrics()[1] for f, _ in parts)
    width = 0
    for f, s in parts:
        for ch in s:
            width += font(f, size).getlength(ch) + spacing * size
    width -= spacing * size
    pad = 6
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


@lru_cache(None)
def _mathparser():
    import matplotlib

    matplotlib.rcParams["mathtext.fontset"] = "cm"
    from matplotlib.mathtext import MathTextParser

    return MathTextParser("agg")


def mathtext(tex, size):
    """A formula in Computer Modern as float alpha, with its height above the baseline."""
    from matplotlib.font_manager import FontProperties

    got = _mathparser().parse(f"${tex}$", dpi=72, prop=FontProperties(size=size))
    a = np.pad(np.asarray(got.image, "f4") / 255, 8)
    return a, got.height - got.depth + 8


# ------------------------------------------------------------------ cameras


class Camera:
    """A pinhole camera shared by the studio, the water and the overlays drawn on them."""

    def __init__(self, pos, target, fov_deg=35.0, w=W, h=H):
        self.pos, self.target = np.asarray(pos, "f8"), np.asarray(target, "f8")
        self.fov = math.radians(fov_deg)
        self.w, self.h = w, h
        f = self.target - self.pos
        self.f = f / np.linalg.norm(f)
        r = np.cross(self.f, [0, 1, 0])
        self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.focal = (h / 2) / math.tan(self.fov / 2)

    def project(self, pts):
        """Screen positions of world points (n, 3); points behind the camera are NaN."""
        q = np.atleast_2d(np.asarray(pts, "f8")) - self.pos
        z = q @ self.f
        x = self.w / 2 + (q @ self.r) / np.maximum(z, 1e-6) * self.focal
        y = self.h / 2 - (q @ self.u) / np.maximum(z, 1e-6) * self.focal
        out = np.stack([x, y], 1)
        out[z < 0.05] = np.nan
        return out

    def scale(self, at):
        """Pixels per world unit at a point."""
        return self.focal / max(1e-6, float((np.asarray(at) - self.pos) @ self.f))


def orbit_cam(target, dist, yaw, pitch, fov=35.0):
    """A camera at a distance from a target, turned by yaw (about y) and raised by pitch, both in degrees."""
    y, p = math.radians(yaw), math.radians(pitch)
    t = np.asarray(target, "f8")
    pos = t + dist * np.array([math.sin(y) * math.cos(p), math.sin(p), math.cos(y) * math.cos(p)])
    return Camera(pos, t, fov)


class Scene:
    """Objects for the studio. Materials: 0 matte, 1 gloss, 2 metal, 3 glowing, 5 wood."""

    def __init__(self):
        self.s, self.c, self.b, self.t = [], [], [], []

    def sphere(self, p, r, col, mat=1):
        self.s.append(((*p, r), (*col, mat)))
        return self

    def capsule(self, a, b, r, col, mat=0):
        self.c.append(((*a, r), (*b, 0.0), (*col, mat)))
        return self

    def box(self, p, half, col, mat=0, turn=0.0, round_=0.004):
        self.b.append(((*p, turn), (*half, round_), (*col, mat)))
        return self

    def torus(self, p, R, r, col, mat=2, axis=1):
        self.t.append(((*p, R), (r, axis, 0, 0), (*col, mat)))
        return self


CHROME = (0.86, 0.88, 0.90)
GOLDMETAL = (1.0, 0.76, 0.42)
COPPER = (0.96, 0.58, 0.40)
STEEL = (0.55, 0.58, 0.62)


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
        self.p_image, self.p_sphere = prog(FS_IMAGE), prog(FS_SPHERE)
        self.p_studio, self.p_water = prog(FS_STUDIO), prog(FS_WATER)
        self.p_cover, self.p_disc, self.p_bright, self.p_blur, self.p_post = prog(FS_COVER), prog(FS_DISC), prog(FS_BRIGHT), prog(FS_BLUR), prog(FS_POST)
        self.p_copy = prog(FS_COPY)
        self.p_line = prog(FS_LINE, VS_LINE)
        self.p_points = prog(FS_GLOW, VS_POINTS)
        self.point_buf = ctx.buffer(reserve=1 << 22)
        self.point_vao = ctx.vertex_array(self.p_points, [(self.point_buf, "2f 1f 3f 1f", "pos", "size", "col", "bright")])
        self.quad_buf = ctx.buffer(reserve=4 * 4 * 4)
        self.vaos = {}
        self.line_buf = ctx.buffer(reserve=1 << 22)
        self.line_vao = ctx.vertex_array(self.p_line, [(self.line_buf, "2f 1f 1f 1f", "pos", "edge", "half_w", "along")])
        self.textures = OrderedDict()
        self.budget = 1.3e9
        self.used = 0
        self.films = {}
        self.frame_no = 0
        self.textcache = OrderedDict()
        self.white = ctx.texture((1, 1), 4, np.full(4, 255, "u1").tobytes())
        for p in (self.p_image, self.p_sphere, self.p_studio, self.p_water, self.p_cover, self.p_disc, self.p_bright, self.p_blur, self.p_post, self.p_line, self.p_points, self.p_copy):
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
        tex.repeat_x = str(name).startswith("tex_")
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
    def lines(self, polylines, color=AMBER, width=1.6, alpha=1.0, dash=None, closed=False, add=False):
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

    def line(self, pts, color=AMBER, width=1.6, alpha=1.0, **kw):
        self.lines([pts], color, width, alpha, **kw)

    def circle(self, cx, cy, r, color=AMBER, width=1.6, alpha=1.0, n=None, **kw):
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
        cap = size * (0.66 if face in ("title", "serif", "italic", "regular") else 0.70)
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

    # -------------------------------------------------- studio and water
    def studio(self, cam, scene, key_dir=(-0.5, 0.9, 0.6), key_col=(2.0, 1.88, 1.70), fill_col=(0.38, 0.48, 0.66), rim_col=(0.55, 0.66, 0.85),
               bg=(0.014, 0.018, 0.030), fog=0.05, floor_y=0.0, floor_col=(0.045, 0.05, 0.06), grid=0.0, floor_refl=0.5, floor_on=True,
               spot=(0, 0, 0, 0), spp=2, exposure=1.0, alpha=1.0):
        """Raymarch the scene through the camera into the frame. spot: x, y, z and radius of the pool of light on the floor."""
        if alpha <= 0.002:
            return
        p = self.p_studio
        p["cam_pos"].value = tuple(cam.pos)
        p["cam_tgt"].value = tuple(cam.target)
        p["cam_fov"].value = cam.fov

        def put(names, rows, n):
            for k, name in enumerate(names):
                data = np.zeros((n, 4), "f4")
                for i, r in enumerate(rows[:n]):
                    data[i] = r[k]
                p[name].write(data.tobytes())

        assert len(scene.s) <= 24 and len(scene.c) <= 32 and len(scene.b) <= 12 and len(scene.t) <= 20
        put(("SP", "SM"), scene.s, 24)
        put(("CA", "CB", "CM"), scene.c, 32)
        put(("BP", "BS", "BM"), scene.b, 12)
        put(("TP", "TQ", "TM"), scene.t, 20)
        p["ns"].value, p["nc"].value, p["nb"].value, p["nt"].value = len(scene.s), len(scene.c), len(scene.b), len(scene.t)
        k = np.asarray(key_dir, "f8")
        p["key_dir"].value = tuple(k / np.linalg.norm(k))
        p["key_col"].value, p["fill_col"].value, p["rim_col"].value, p["bg"].value = key_col, fill_col, rim_col, bg
        p["fog"].value, p["floor_y"].value, p["floor_col"].value = fog, floor_y, floor_col
        p["grid"].value, p["floor_refl"].value, p["floor_on"].value = grid, floor_refl, 1.0 if floor_on else 0.0
        p["spot"].value = spot
        p["spp"].value = spp
        p["exposure"].value = exposure
        p["alpha"].value = alpha
        self._blend(False)
        self._full(p)

    def water(self, cam, sources, t, deep=(0.004, 0.012, 0.022), shallow=(0.25, 0.55, 0.75), sky=(0.05, 0.08, 0.12),
              key_dir=(0.2, 0.5, -1.0), key_col=(1.0, 0.92, 0.80), extent=6.0, tiles=0.0, caustic=0.0008, relief=1.0,
              drop=(0, 0, 0, 0), wall=(0, 0, 0, 0), wall_gap=0.0, alpha=1.0):
        """A water surface at y = 0. sources: (x, z, start, kind, amplitude, wavenumber, speed, width);
        kinds 0 drop, 1 steady source, 2 plane wave moving in +x, 3 steady source beyond the wall."""
        if alpha <= 0.002:
            return
        p = self.p_water
        p["cam_pos"].value = tuple(cam.pos)
        p["cam_tgt"].value = tuple(cam.target)
        p["cam_fov"].value = cam.fov
        a = np.zeros((24, 4), "f4")
        b = np.zeros((24, 4), "f4")
        for i, s in enumerate(sources[:24]):
            a[i], b[i] = s[:4], s[4:]
        p["WA"].write(a.tobytes())
        p["WB"].write(b.tobytes())
        p["nw"].value = min(24, len(sources))
        p["time"].value = t
        p["deep"].value, p["shallow"].value, p["sky"].value = deep, shallow, sky
        k = np.asarray(key_dir, "f8")
        p["key_dir"].value = tuple(k / np.linalg.norm(k))
        p["key_col"].value = key_col
        p["extent"].value, p["tiles"].value, p["caustic"].value, p["relief"].value = extent, tiles, caustic, relief
        p["drop"].value, p["wall"].value, p["wall_gap"].value = drop, wall, wall_gap
        p["alpha"].value = alpha
        self._blend(False)
        self._full(p)

    # -------------------------------------------------- formulas, footage, shapes
    def formula(self, x, y, tex, size, color=IVORY, alpha=1.0, anchor="m", glow=0.0, scale=1.0):
        """A formula whose middle sits at y; anchor l, m or r places x. Returns its width."""
        if alpha <= 0.002:
            return 0
        key = ("math", tex, size)
        if key not in self.textcache:
            a, _ = mathtext(tex, size)
            rgba = np.zeros(a.shape + (4,), "u1")
            rgba[..., :3] = 255
            rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype("u1")
            t = self.ctx.texture((a.shape[1], a.shape[0]), 4, rgba.tobytes())
            t.build_mipmaps()
            t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            self.textcache[key] = (t, 8, 0)
        t, pad, _ = self.textcache[key]
        tw, th = t.width * scale, t.height * scale
        w = tw - 2 * pad * scale
        cx = {"l": x + w / 2, "m": x, "r": x - w / 2}[anchor]
        self.image(t, cx + 1.5, y + 2.5, tw, th, alpha * 0.6, tint=(0, 0, 0))
        if glow:
            self.image(t, cx, y, tw * 1.02, th * 1.02, alpha * glow, tint=color, add=True)
        self.image(t, cx, y, tw, th, alpha, tint=color)
        return w

    def film(self, name, t):
        """The frame of a clip at t seconds, as a texture; clips are read forward and reopened on a jump."""
        path = Path(f"build/video/{name}.mp4")
        st = self.films.get(name)
        if st is None:
            info = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,nb_frames",
                                    "-of", "csv=p=0", str(path)], text=True).strip().split(",")
            w, h, n = int(info[0]), int(info[1]), int(info[2])
            st = self.films[name] = {"w": w, "h": h, "n": n, "pipe": None, "at": -10, "tex": self.ctx.texture((w, h), 3)}
            st["tex"].filter = (moderngl.LINEAR, moderngl.LINEAR)
        k = int(np.clip(round(t * 30), 0, st["n"] - 1))
        if k == st["at"]:
            return st["tex"]
        if st["pipe"] is None or k < st["at"] or k > st["at"] + 30:
            if st["pipe"]:
                st["pipe"].kill()
            st["pipe"] = sp.Popen(["ffmpeg", "-v", "error", "-ss", f"{k / 30:.4f}", "-i", str(path), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=sp.PIPE, stderr=sp.DEVNULL, bufsize=st["w"] * st["h"] * 3 * 2)
            st["at"] = k - 1
        size = st["w"] * st["h"] * 3
        frame = None
        while st["at"] < k:
            data = st["pipe"].stdout.read(size)
            if len(data) < size:
                break
            frame = data
            st["at"] += 1
        if frame is not None:
            st["tex"].write(frame)
        st["at"] = k
        return st["tex"]

    def picture(self, key, rgba):
        """A texture made from an array (h, w, 4) of bytes, kept under a key."""
        if ("pic", key) not in self.textcache:
            t = self.ctx.texture((rgba.shape[1], rgba.shape[0]), 4, np.ascontiguousarray(rgba).tobytes())
            t.build_mipmaps()
            t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
            self.textcache[("pic", key)] = (t, 0, 0)
        return self.textcache[("pic", key)][0]

    def fill(self, polygon, color=IVORY, alpha=1.0, add=False):
        """Fill a simple polygon given in order (fan triangulated from its first point, so keep it convex or star-shaped)."""
        pts = np.asarray(polygon, "f8")
        pts = pts[~np.isnan(pts).any(1)]
        if len(pts) < 3 or alpha <= 0.002:
            return
        verts = []
        for i in range(1, len(pts) - 1):
            for q in (pts[0], pts[i], pts[i + 1]):
                verts.append((q[0], q[1], 0.0, 4.0, 0.0))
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
        self._blend(add)
        self.mask.use(0)
        self.p_cover["tex"].value = 0
        self.p_cover["tint"].value = (*color, alpha)
        self._full(self.p_cover)
        self._blend(False)

    def arrow(self, a, b, color=AMBER, width=2.0, alpha=1.0, head=14.0, add=False):
        a, b = np.asarray(a, "f8"), np.asarray(b, "f8")
        d = b - a
        L = np.hypot(*d)
        if L < 1e-3 or alpha <= 0.002:
            return
        u = d / L
        n = np.array([-u[1], u[0]])
        h = min(head, L * 0.6)
        self.line([a, b - u * h * 0.6], color, width, alpha, add=add)
        self.fill([b, b - u * h + n * h * 0.42, b - u * h * 0.72, b - u * h - n * h * 0.42], color, alpha, add=add)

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
    a_en, pad_en, _ = lettering(en, "sans", round(34 * s))
    a_zh, pad_zh, _ = lettering(zh, "hansans", round(31 * s)) if zh else (np.zeros((0, 1), "f4"), 0, 0)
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
