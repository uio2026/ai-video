#version 430
// The church: floor, piers, arches, a chair, and one patch of sunlight that comes through a hole 27.07 m up.
// x runs north along the line, y points west, z up; metres. The hole is above the origin.
out vec4 o;
uniform vec2 res; uniform vec3 eye, look; uniform float fov, roll, gain, amb, time; uniform vec3 sun; uniform vec4 rect; uniform float has;
uniform vec4 chair; uniform vec2 slide; uniform float turn, beam; uniform sampler2D inlay; uniform int spp;
const float H = 27.07, PI = 3.14159265;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float ns(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fb(vec3 p){ float a = .5, s = 0.; for (int i = 0; i < 5; i++){ s += a * ns(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
float box(vec3 p, vec3 b, float r){ vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float cap(vec3 p, vec3 a, vec3 b, float r){ vec3 q = p - a, d = b - a; return length(q - d * clamp(dot(q, d) / dot(d, d), 0., 1.)) - r; }
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, -s, s, c); }
// church coordinates of a point: at the end the church slides and turns under the light
vec3 ch(vec3 p){ p.xy = rot(turn) * p.xy + slide; return p; }
float dchair(vec3 p){
  if (chair.w < .5) return 1e3;
  p.xy = rot(chair.z) * (p.xy - chair.xy); float b = box(p - vec3(0, 0, .5), vec3(.3, .3, .55), 0.); if (b > .4) return b;
  vec3 q = vec3(p.x, abs(p.y), p.z); float d = cap(q, vec3(-.20, .19, 0.), vec3(-.19, .18, .45), .019);          // front legs
  d = min(d, cap(q, vec3(.21, .17, 0.), vec3(.18, .16, .45), .019)); d = min(d, cap(q, vec3(.18, .16, .45), vec3(.25, .165, .98), .018));   // back posts
  d = min(d, box(p - vec3(-.005, 0, .455), vec3(.20, .20, .018), .014));                                            // rush seat
  for (int i = 0; i < 3; i++){ float z = .62 + .135 * float(i); d = min(d, box(p - vec3(.18 + (z - .45) * .132 + .012 * cos(p.y * 9.), 0, z), vec3(.007, .165, .030), .006)); }
  d = min(d, cap(q, vec3(-.197, .185, .20), vec3(.197, .165, .20), .010)); d = min(d, cap(p, vec3(-.198, -.185, .27), vec3(-.198, .185, .27), .011)); d = min(d, cap(p, vec3(.196, -.165, .24), vec3(.196, .165, .24), .010));
  return d; }
float dpier(vec3 p){                       // piers every ten metres, on both sides of the line, with pointed arches between them
  float cell = 10.; vec3 q = p; q.x = mod(p.x + 1.5, cell) - cell * .5; q.y = abs(p.y + .6) - 6.2; vec2 a = abs(q.xy);
  float sh = max(max(a.x, a.y) - .72, (a.x + a.y) * .7071 - .80); sh = min(sh, length(vec2(max(a.x, a.y), min(a.x, a.y)) - vec2(.78, 0.)) - .24);
  float base = max(max(a.x, a.y) - 1.12, (a.x + a.y) * .7071 - 1.22); float d = max(sh, p.z - 13.);
  d = min(d, max(base, p.z - .55)); d = min(d, max(base + .13, p.z - .85)); d = min(d, max(sh - .16, abs(p.z - 10.4) - .42));
  float x = abs(mod(p.x + 1.5, cell) - cell * .5); vec2 w = vec2(cell * .5 - x, p.z - 10.6); float ar = length(vec2(w.x + 2.1, max(w.y, 0.))) - 6.15;   // pointed arch
  float wall = max(abs(q.y) - .62, 10.7 - p.z); wall = max(wall, -ar); return min(d, wall); }
float dwalls(vec3 p){ float d = 11.8 - p.y; d = min(d, p.y + 25.); d = min(d, 71.5 - p.x); d = min(d, p.x + 24.); return min(d, 27.3 - p.z); }
float map(vec3 w){ vec3 p = ch(w); return min(min(dpier(p), dwalls(p)), dchair(p)); }
vec3 nrm(vec3 p, float t){ vec2 e = vec2(.0012 + .0004 * t, 0.); return normalize(vec3(map(p + e.xyy) - map(p - e.xyy), map(p + e.yxy) - map(p - e.yxy), map(p + e.yyx) - map(p - e.yyx))); }
float march(vec3 a, vec3 d, float far, int n){ float t = .02; for (int i = 0; i < n; i++){ float h = map(a + d * t); if (h < .0006 * t + .0004) return t; t += h * .92; if (t > far) break; } return -1.; }
float ao(vec3 p, vec3 n){ float s = 0., k = 1.; for (int i = 1; i < 6; i++){ float h = .05 * float(i * i); s += k * max(h - map(p + n * h), 0.) / h; k *= .72; } return clamp(1. - .42 * s, 0., 1.); }
// how much of the Sun can be seen through the hole from here
float patchlight(vec3 p){ vec3 v = vec3(0, 0, H) - p; float D = length(v); v /= D; if (dot(v, sun) < .99) return 0.; float a = length(cross(v, sun)), R = .004643, w = .0135 / D; float e = smoothstep(R + w, R - w, a); if (e <= 0.) return 0.;
  float l = mix(.72, 1., sqrt(max(1. - a * a / (R * R), 0.))); float s = 1.; vec3 q = ch(p); if (chair.w > .5 && length(q.xy - chair.xy) < 3.){ float t = .01; for (int i = 0; i < 40; i++){ float h = dchair(ch(p + v * t)); s = min(s, 60. * h / t); t += clamp(h, .006, .2); if (t > 2.5 || s < 0.) break; } s = clamp(s, 0., 1.); } return e * l * s; }
vec3 centre(){ return vec3(-sun.xy / sun.z * H, 0.); }
const vec3 SUN = vec3(1.0, .83, .58);
vec3 bounce(vec3 p, vec3 n){ vec3 v = centre() + vec3(0, 0, .02) - p; float r = dot(v, v); v /= sqrt(r + 1e-4); return SUN * vec3(1., .86, .78) * gain * max(dot(n, v), 0.) * max(-v.z + .12, 0.) / (r + .25) * .85; }
vec3 ambient(vec3 p, vec3 n){ vec3 q = ch(p); float s = .5 + .5 * n.z, w = .5 + .5 * dot(n, normalize(vec3(-.25, .8, .45))); vec3 c = mix(vec3(.50, .47, .56), vec3(.92, .95, 1.08), .55 * s + .45 * w); c *= .60 + .30 * smoothstep(-4., 66., q.x); c *= mix(1., .38, smoothstep(1., 24., q.z)); c *= .82 + .30 * smoothstep(-9., 9., q.y); return c * amb; }
vec4 lay(vec2 q){ if (has < .5) return vec4(0); vec2 u = vec2((rect.w - q.y) / (rect.w - rect.y), (rect.z - q.x) / (rect.z - rect.x)); if (any(lessThan(u, vec2(0.))) || any(greaterThan(u, vec2(1.)))) return vec4(0); vec2 m = min(u, 1. - u); return texture(inlay, u) * smoothstep(0., .01, min(m.x, m.y)); }
struct Mat { vec3 c; float g; float metal; vec3 glow; vec3 n; };
Mat floorm(vec3 w){ vec3 p = ch(w); Mat m; m.metal = 0.; m.g = .20; m.glow = vec3(0); m.n = vec3(0, 0, 1);
  float v = fb(vec3(p.xy * 1.7, 1.)), v2 = fb(vec3(p.xy * 5. + v * 3., 4.)); float vein = pow(1. - abs(2. * fb(vec3(p.xy * 1.3 + v * 1.8, 9.)) - 1.), 14.);
  float side = abs(p.y); vec2 sl = vec2(2.4, 1.6); vec2 id, f; float joint;
  if (side < 3.2){ id = floor(vec2(p.x / sl.x, p.y / sl.y + .5 * mod(floor(p.x / sl.x), 2.))); f = fract(vec2(p.x / sl.x, p.y / sl.y + .5 * mod(floor(p.x / sl.x), 2.))); vec2 e = min(f, 1. - f) * sl; joint = min(e.x, e.y);
    m.c = mix(vec3(.122, .100, .101), vec3(.176, .147, .144), v) * (.90 + .20 * h1(id)) + vec3(.030, .026, .026) * vein + (v2 - .5) * .030; }
  else if (side < 3.42){ m.c = vec3(.27, .245, .23) * (.8 + .4 * v); joint = min(abs(side - 3.2), abs(side - 3.42)); }
  else { vec2 t = vec2(p.x, side - 3.42) * .7071 / 1.0; t = vec2(t.x + t.y, t.x - t.y); id = floor(t); f = fract(t); vec2 e = min(f, 1. - f); joint = min(e.x, e.y); float k = mod(id.x + id.y, 2.);
    m.c = k < .5 ? mix(vec3(.150, .052, .044), vec3(.205, .082, .066), v2) + vec3(.03, .02, .02) * vein : mix(vec3(.190, .165, .160), vec3(.245, .215, .205), v) - vec3(.03) * vein; m.c *= .88 + .24 * h1(id + 3.); }
  float px = length(w - eye) * .0011; m.c *= mix(.45, 1., smoothstep(.0015 - px, .0045 + px, joint)); 
  if (side < .14){ m.c = vec3(.33, .305, .285) * (.82 + .36 * v) - vein * .05; m.c *= mix(.6, 1., smoothstep(0., .006 + px, abs(side - .14))); }                    // white marble beside the brass
  vec4 L = lay(p.xy); float br = (1. - smoothstep(.0125 - px * .5, .0125 + px, side)) * (1. - max(L.r, L.g)); float dark = min(L.r, L.g); L.rg -= dark; br = max(br, L.g);
  m.c = mix(m.c, vec3(.74, .675, .585) * (.90 + .20 * v2), L.r); m.c = mix(m.c, vec3(.030, .022, .026), dark);
  m.c = mix(m.c, vec3(.56, .345, .115) * (.86 + .28 * v2), br); m.c = mix(m.c, vec3(1.55, 1.02, .36) * (.9 + .2 * v2), L.g); m.metal = br; m.g = mix(m.g, .32, br);
  m.glow = SUN * L.b * gain * .30; m.g *= .8 + .5 * v2; return m; }
Mat wallm(vec3 w, vec3 n){ vec3 p = ch(w); Mat m; m.metal = 0.; m.glow = vec3(0); m.g = 0.; m.n = n; float v = fb(p * 1.3);
  if (dchair(p) < .012){ vec3 q = p; q.xy = rot(chair.z) * (q.xy - chair.xy); bool seat = q.z > .43 && q.z < .48 && max(abs(q.x), abs(q.y)) < .197; float a = atan(q.x, q.y), r = max(abs(q.x), abs(q.y)); m.c = seat ? vec3(.40, .27, .12) * (.72 + .4 * smoothstep(-.6, .6, sin(r * 330.)) ) : vec3(.17, .072, .030) * (.7 + .6 * fb(q * vec3(30., 30., 6.))); return m; }
  if (dpier(p) < .02 + .0){ float stone = step(p.z, .87) + step(abs(p.z - 10.4), .45); vec3 bk = mix(vec3(.205, .088, .066), vec3(.29, .140, .104), v); vec2 b = vec2((p.x + p.y) / .30, p.z / .075); b.x += .5 * mod(floor(b.y), 2.); vec2 f = fract(b); float fade = exp(-length(w - eye) * .09); float j = step(.94, f.x) + step(.86, f.y); bk *= mix(1., .86 + .3 * h1(floor(b)), fade); bk = mix(bk, vec3(.36, .30, .26), min(j, 1.) * .55 * fade); m.c = mix(bk, vec3(.33, .285, .255) * (.75 + .5 * v), min(stone, 1.)); return m; }
  m.c = mix(vec3(.21, .160, .150), vec3(.29, .230, .205), v); 
  if (p.x > 71.3 && abs(p.y + 3.) < 2.1 && p.z < 6.){ m.c = vec3(.10, .045, .022) * (.7 + .6 * fb(p * vec3(1., 14., 1.2))); m.c *= .5 + .5 * smoothstep(.02, .05, min(abs(fract((p.y + 3.) / 1.05) - .5), abs(fract(p.z / 1.5) - .5))); }
  if (p.z > 27. && length(p.xy) < .30) m.glow = vec3(26., 23., 18.) * smoothstep(.30, .10, length(p.xy));
  if (p.y > 11.6){ float cx = abs(mod(p.x + 1.5, 10.) - 5.); float win = step(cx, 4.99) * smoothstep(1.15, 1.05, abs(cx - 5.)) * step(6., p.z) * step(p.z, 15.); m.glow = vec3(.80, .92, 1.1) * win * 1.1 * amb; }
  return m; }
vec3 shade(vec3 p, vec3 n, Mat m, vec3 d){ float a = ao(p, n); vec3 l = ambient(p, n) * a + bounce(p, n) * mix(1., a, .5); float s = patchlight(p + n * .003); l += SUN * gain * s * max(dot(n, sun), 0.) * 1.35; return m.c * (1. - .55 * m.metal) * l + m.glow * (.25 + m.c * 2.2); }
vec3 air(vec3 a, vec3 d, float t){                                      // the beam, seen because of the dust in it
  if (beam <= 0.) return vec3(0); vec3 h = vec3(0, 0, H), u = -sun; float b = dot(d, u), dn = 1. - b * b; vec3 w = a - h; float e = dot(d, w), f = dot(u, w); float s = (b * f - e) / max(dn, 1e-4), k = (f - b * e) / max(dn, 1e-4);
  float L = H / sun.z; if (s < 0. || s > t + .3 || k < 0. || k > L) return vec3(0); vec3 q = a + d * s; float r = .0135 + k * .00464, x = length(q - (h + u * k)) / r; float g = exp(-x * x * 1.6) * r / sqrt(max(dn, .02));
  float du = .55 + .9 * fb(vec3(q.xy * 1.4, q.z * 1.1 - time * .05) + time * .03); return SUN * gain * beam * g * du * .034 * smoothstep(0., .5, t + .3 - s) * smoothstep(0., 2.2, s); }
vec3 trace(vec3 a, vec3 d, vec2 seed){
  float tf = d.z < -1e-4 ? -a.z / d.z : 1e4; float t = march(a, d, min(tf, 120.), 110); vec3 c;
  if (t > 0. && t < tf){ vec3 p = a + d * t, n = nrm(p, t); c = shade(p, n, wallm(p, n), d); }
  else if (tf < 200.){ t = tf; vec3 p = a + d * t; Mat m = floorm(p); c = shade(p, vec3(0, 0, 1), m, d);
    vec3 r = reflect(d, vec3(0, 0, 1)); vec2 j = vec2(h1(seed), h1(seed + 17.3)) - .5; r = normalize(r + vec3(j, abs(j.x) * .3) * m.g * .34 + vec3(fb(vec3(ch(p).xy * 6., 2.)) - .5, fb(vec3(ch(p).xy * 6., 8.)) - .5, 0.) * .035); if (r.z < .01) r.z = .01;
    float F = mix(.045, .45, m.metal) + (1. - mix(.045, .45, m.metal)) * pow(1. - max(-d.z, 0.), 5.) * .62; float u = march(p + vec3(0, 0, .004), r, 70., 56); vec3 q; if (u > 0.){ vec3 g = p + r * u, n = nrm(g, u + t); Mat w = wallm(g, n); q = w.c * (ambient(g, n) * .9 + bounce(g, n)) + w.glow * .5; } else q = vec3(.14, .12, .13) * amb;
    q += air(p, r, u > 0. ? u : 70.); c += q * F * mix(vec3(1.), vec3(1., .72, .36) * 1.5, m.metal); }
  else { t = 200.; c = vec3(.2) * amb; }
  float fog = 1. - exp(-t * .0065); c = mix(c, vec3(.115, .092, .105) * amb, fog); return c + air(a, d, t); }
void main(){ vec3 f = normalize(look - eye), r = normalize(cross(f, vec3(0, 0, 1))), u = cross(r, f); float cr = cos(roll), sr = sin(roll); vec3 R = r * cr + u * sr, U = u * cr - r * sr; vec3 c = vec3(0);
  for (int i = 0; i < spp; i++){ vec2 j = vec2(fract(.5 + float(i) * .7549), fract(.5 + float(i) * .5698)); vec2 q = (gl_FragCoord.xy + j - res * .5) / res.y * 2.; vec3 d = normalize(f + tan(fov * .5) * (q.x * R + q.y * U)); vec3 k = trace(eye, d, gl_FragCoord.xy + float(i) * 31.7); c += min(k, vec3(14.)); }
  o = vec4(c / float(spp), 1.); }
