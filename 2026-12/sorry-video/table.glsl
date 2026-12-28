// The kitchen table and what is on it. Centimetres; the table top is z = 0, y runs away from the chair, x to the right.
// A feature that a scene doesn't need is left out by the #defines that look.py puts in front.
uniform vec3 fpos[6]; uniform mat3 frot[6]; uniform vec3 fmid[6]; uniform float frad[6], fon[6]; uniform sampler2DArray cracks; uniform int whole; uniform float broken;
uniform float T, tedge, matx, lump, glue, tape, flip; uniform vec3 newp, bottle, mug; uniform vec4 mugtilt; uniform vec4 tail[12]; uniform float tailon;
const float PI = 3.14159265, R0 = 13., TH = .20, HALF = 13.6;
float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fb2(vec2 p){ float s = 0., a = .5; for (int i = 0; i < 5; i++){ s += a * n2(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.1; a *= .5; } return s; }
float smin(float a, float b, float k){ float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float cap(vec3 p, vec3 a, vec3 b, float r){ vec3 u = p - a, v = b - a; return length(u - v * clamp(dot(u, v) / dot(v, v), 0., 1.)) - r; }
float rbox(vec3 p, vec3 b, float r){ vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
// ---- the plate
float hgt(float r){ float s = clamp((r - 7.2) / 2.2, 0., 1.); return .40 + 1.15 * s * s * (3. - 2. * s) + .13 * max(r - 9., 0.); }
float slp(float r){ float s = clamp((r - 7.2) / 2.2, 0., 1.); return 1.15 * 6. * s * (1. - s) / 2.2 + (r > 9. ? .13 : 0.); }
float china(vec3 p){ float r = length(p.xy), s = slp(min(r, 12.8)), dz = (p.z - hgt(min(r, 12.8))) / sqrt(1. + s * s); float a = length(vec2(max(r - 12.8, 0.), dz)) - TH; vec2 g = abs(vec2(r - 6.9, p.z - .16)) - vec2(.22, .16); return smin(a, length(max(g, 0.)) + min(max(g.x, g.y), 0.) - .02, .22); }
float region(vec3 q, int i){ return texture(cracks, vec3((q.xy + .10 * (q.z - .8) * vec2(sin(q.y * 1.7), cos(q.x * 1.3)) + HALF) / (2. * HALF), float(i))).r; }
float shrink = .008;                                                           // a hair's breadth between two pieces; none for the shadow, or the lamp shines through
float piece(vec3 p, int i){ return max(china(p), region(p, i) + shrink); }
vec2 plates(vec3 p){                                                           // distance, which piece
  if (whole == 1){ vec3 q = frot[0] * (p - fpos[0]); float b = length(q - vec3(0, 0, 1.)) - 14.; if (b > 2.) return vec2(b - .5, 0.); return vec2(china(q), 6.); }
  vec2 o = vec2(1e5, 0.); for (int i = 0; i < 6; i++){ if (fon[i] < .5) continue; vec3 q = frot[i] * (p - fpos[i]); float b = length(q - fmid[i]) - frad[i]; if (b > o.x) continue; float d = b > 1.5 ? b : piece(q, i); if (d < o.x) o = vec2(d, float(i)); } return o; }
// ---- cloth over whatever is under it
float cloth(vec2 p){ float h = 0.; for (int i = 0; i < 6; i++){ vec3 c = fpos[i] + transpose(frot[i]) * fmid[i]; vec2 v = p - c.xy; float r = frad[i] * .86; float a = h1(float(i) + 3.) * 6.; v = mat2(cos(a), -sin(a), sin(a), cos(a)) * v; float d = length(v * vec2(1., 1.35)) / r; h = max(h, (1.5 + 1.5 * h1(float(i) * 7.)) * pow(clamp(1. - d * d * .62, 0., 1.), 1.5) * lump + (.35 * sin(v.x * .9 + v.y * .5) * clamp(1. - d * .8, 0., 1.)) * lump); } return h; }
vec2 inmat(vec2 p){ return p - vec2(matx, 1.); }
// ---- the glue
float blobs(vec2 p){ float s = 0.; for (int i = 0; i < 9; i++){ float a = float(i) * 2.4 + 1., r = 5. + 14. * h1(float(i) + .5); vec2 c = vec2(-6., -3.) + vec2(cos(a) * 1.35, sin(a) * .8) * r; float k = (2.2 + 2.8 * h1(float(i) * 3.3)) * smoothstep(float(i) * .07, float(i) * .07 + .4, glue); s += k * k / (dot(p - c, p - c) + .3); } return s; }
#ifdef BOTTLE
float bott(vec3 p){ vec3 q = p - bottle; float c = cos(.5), s = sin(.5); q.xy = mat2(c, -s, s, c) * q.xy; float r = length(q.yz - vec2(0., 0.)); float a = max(abs(q.x + 6.) - 6., r - 2.7); a = length(max(vec2(abs(q.x + 6.) - 5.4, r - 2.2), 0.)) - .5; float n = q.x > 0. ? max(r - mix(2.0, .45, clamp(q.x / 4.6, 0., 1.)), q.x - 4.6) * .85 : 1e3; return smin(a, n, .3); }
#endif
#ifdef BREAKFAST
float toastd(vec3 p){ vec3 q = p - vec3(3.6, 1.6, 1.30); float c = cos(.35), s = sin(.35); q.xy = mat2(c, -s, s, c) * q.xy; q.z -= .02 * q.y; vec2 u = abs(q.xy) - vec2(3.2, 3.5); u.x -= .45 * smoothstep(.8, 2.6, q.y) - .10; float d2 = length(max(u + .9, 0.)) + min(max(u.x, u.y) + .9, 0.) - .9; vec2 w = vec2(d2, abs(q.z) - .62); return length(max(w + .22, 0.)) + min(max(w.x, w.y) + .22, 0.) - .22 + .05 * (n2(q.xy * 2.2) - .5); }
vec2 egg(vec3 p){ vec3 q = p - vec3(-4.3, -1.2, .62); float a = atan(q.y, q.x), r = length(q.xy), R = 3.7 + .35 * sin(a * 3. + 1.) + .22 * sin(a * 5.) + .1 * sin(a * 11.); float h = .42 * pow(clamp(1. - pow(r / R, 5.), 0., 1.), .5) + .20 * exp(-r * r * .22) + .03 * sin(q.x * 3.) * sin(q.y * 2.6); float w = max(q.z - h, -q.z - .1) * .55; w = max(w, (r - R) * .7); vec3 y = q - vec3(.25, .1, .62); float k = (length(y * vec3(1., 1., 1.75)) - 1.45) * .6; return k < w ? vec2(k, 12.) : vec2(w, 11.); }
#endif
#ifdef TAIL
float fur;
float tailbase(vec3 p){ float d = 1e5; fur = 0.; for (int i = 0; i < 11; i++){ vec3 a = tail[i].xyz, v = tail[i + 1].xyz - a, u = p - a; float k = clamp(dot(u, v) / dot(v, v), 0., 1.), e = length(u - v * k) - mix(tail[i].w, tail[i + 1].w, k); if (e < d){ d = e; fur = float(i) + k; } } return d; }
float taild(vec3 p){ float d = tailbase(p); if (d > 1.) return d * .8; return (d - .34 * n3(p * vec3(4., 4., 1.6)) + .06) * .6; }
#endif
vec2 map(vec3 p){
  vec2 o;
#ifdef FLOOR
  { float g = p.z; vec2 c = vec2(30.); vec2 e = abs(fract(p.xy / c + .23) - .5) * c; float j = min(c.x * .5 - e.x, c.y * .5 - e.y); o = vec2(g + .10 * smoothstep(.45, .05, j) - .015 * n2(p.xy * .6), 14.); }
#else
  { vec3 q = p - vec3(tedge - 100., -7., -2.); float e = rbox(q, vec3(100., 53., 2.), .7); if (p.z < .6 && p.z > -.6){ float k = abs(fract((p.y + 5.) / 13.5) - .5) * 13.5; k = 6.75 - k; e += .10 * smoothstep(.16, .02, k); } o = vec2(e, 1.); }
#endif
  vec2 a = plates(p); 
#ifdef CLOTH
  { vec2 q = inmat(p.xy); vec2 e = abs(q) - vec2(23., 16.5); float b = max(e.x, e.y); float z = p.z - 4.5; if (max(b, z) < 1.5){ float h = .16 + cloth(p.xy) + .05 * sin(q.x * .5 + 1.) * sin(q.y * .3) ; float d = max(abs(p.z - h) - .13, b) * .62; if (d < o.x) o = vec2(d, 3.); } else o.x = min(o.x, max(b, z) - .8); }
#endif
  if (a.x < o.x) o = vec2(a.x, 2.);
#ifdef MUG
  { vec3 q = p - mug; float b = length(q - vec3(1.2, 0, 4.5)) - 8.2; if (b < o.x){ if (b > 1.) o = vec2(b, 4.); else { q = q - vec3(0, 0, mugtilt.w); q.xz = mat2(cos(mugtilt.x), sin(mugtilt.x), -sin(mugtilt.x), cos(mugtilt.x)) * q.xz; q.yz = mat2(cos(mugtilt.y), sin(mugtilt.y), -sin(mugtilt.y), cos(mugtilt.y)) * q.yz; float r = length(q.xy); vec2 w = vec2(r, q.z - 4.6); float R = 4.1 + .012 * (q.z - 4.) * (q.z - 4.); float out_ = length(max(vec2(r - R + .5, abs(w.y) - 4.1), 0.)) - .5, in_ = max(r - R + .38, .7 - q.z); float d = max(out_, -in_); vec2 t = vec2(length(max(abs(vec3(q.x - 5., 0., q.z - 4.8)) - vec3(.1, 0., 1.1), 0.)) - 1.9, q.y); vec2 tz = vec2(length(vec2(max(abs(q.x - 4.4) - .5, 0.), max(abs(q.z - 4.8) - .9, 0.))) - 1.6, q.y); d = smin(d, max(length(tz) - .42, R - .3 - r), .35); if (d < o.x) o = vec2(d * .9, 4.);
    float z = p.z - mug.z - mugtilt.w - 6.1; float k = max(max(z, r - R + .3), -z - 1.); if (k < o.x) o = vec2(k, 5.); } } }
#endif
#ifdef GLUE
  if (glue > 0. && p.z < 1.2){ float s = blobs(p.xy); float h = .42 * smoothstep(.55, 1.8, s); float d = (p.z - h + .02) * .75; d = max(d, (.70 - s) * .8); if (d < o.x) o = vec2(d, 8.); }
#endif
#ifdef BOTTLE
  { float d = bott(p); if (d < o.x) o = vec2(d, 9.); }
#endif
#ifdef NEWP
  { vec3 q = p - newp; float d = china(q); if (d < o.x) o = vec2(d, 7.); }
#endif
#ifdef TAPE
  if (tape > 0.){ vec3 q = frot[3] * (p - fpos[3]); for (int i = 0; i < 2; i++){ float s = float(i); vec3 b = i == 0 ? vec3(4.4, 6.8, .75) : vec3(5.4, -1.9, .75); vec3 u = q - b; float a = i == 0 ? 2.9 : -2.1; u.xy = mat2(cos(a), sin(a), -sin(a), cos(a)) * u.xy; float x = clamp(u.x, 0., 7.); float bend = -.10 * x * x * (.55 + .25 * s) + .3 * sin(x * .9 + T * 3. + s) * x * .1; float d = length(vec3(u.x - x, max(abs(u.y) - .85, 0.), u.z - bend)) * .55 - .03; if (d < o.x) o = vec2(d, 6.); } }
#endif
#ifdef BREAKFAST
  { vec3 q = frot[0] * (p - fpos[0]); if (length(q) < 11.){ float d = toastd(q); if (d < o.x) o = vec2(d * .85, 10.); vec3 b = q - vec3(3.3, 1.9, 2.05); float c = cos(.7), s = sin(.7); b.xy = mat2(c, -s, s, c) * b.xy; float f = rbox(b, vec3(.85, .85, .28), .16); if (f < o.x) o = vec2(f, 15.); vec2 e = egg(q); if (e.x < o.x) o = e; } }
#endif
#ifdef TAIL
  if (tailon > .5){ float d = taild(p); if (d < o.x) o = vec2(d, 13.); }
#endif
  return o; }
float mapd(vec3 p){ return map(p).x; }
