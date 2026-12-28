// Hills, a walker, sheep and a few things that got in the way, all of felt. Metres; y runs ahead, z is up.
// What a scene doesn't need is left out by the #defines that look.py puts in front.
out vec4 o; uniform sampler2D hgt, alb, near, fib, ovl; uniform vec4 box, obox; uniform float ovon; uniform vec2 res; uniform vec3 eye, fwd; uniform float fov, T, spp;
uniform vec3 sun, sunc, skyt, skyb, hazec; uniform float amb, haze, sunr;
uniform vec4 wpos; uniform vec3 walk; uniform float sit;                       // walker: place and heading; phase, swing, turn of the head
uniform vec4 flags[12]; uniform int nflag; uniform vec4 sheep[8]; uniform float look[8], tuck[8]; uniform int nsheep;
uniform vec4 clouds[4]; uniform float rain[4]; uniform int ncloud; uniform vec4 robe, printer, tea, opera; uniform float sails, kettle;
const float PI = 3.14159265;
bool inshade = false;                                                           // thread that rains throws no shadow
float h1(float n){ return fract(sin(n * 127.1) * 43758.5453); }
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float h3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }
float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float curls(vec3 p){ vec3 i = floor(p), f = fract(p); float m = 1.; for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++){ vec3 g = vec3(x, y, z); vec3 k = i + g; vec3 r = g + vec3(h3(k), h3(k + 7.1), h3(k + 13.7)) - f; m = min(m, dot(r, r)); } return sqrt(m); }
float smin(float a, float b, float k){ float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float cap(vec3 p, vec3 a, vec3 b, float r){ vec3 u = p - a, v = b - a; return length(u - v * clamp(dot(u, v) / dot(v, v), 0., 1.)) - r; }
float cone(vec3 p, vec3 a, vec3 b, float r, float q){ vec3 u = p - a, v = b - a; float k = clamp(dot(u, v) / dot(v, v), 0., 1.); return length(u - v * k) - mix(r, q, k); }
float rbox(vec3 p, vec3 b, float r){ vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float ell(vec3 p, vec3 r){ float k = length(p / r); return k * (k - 1.) / max(length(p / (r * r)), 1e-4); }
mat2 rot(float a){ float c = cos(a), s = sin(a); return mat2(c, s, -s, c); }
vec2 uvb(vec2 p, vec4 b){ return vec2((p.x - b.x) / (b.y - b.x), (p.y - b.z) / (b.w - b.z)); }
vec4 over(vec2 p){ if (ovon < .5) return vec4(0); vec2 u = uvb(p, obox); if (u.x < 0. || u.y < 0. || u.x > 1. || u.y > 1.) return vec4(0); return textureLod(ovl, vec2(u.x, 1. - u.y), 0.); }
float ground(vec2 p){ float h = textureLod(hgt, uvb(p, box), 0.).r; return h + .07 * over(p).a; }
#define U(d_, m_) { float q_ = (d_); if (q_ < r.x) r = vec2(q_, m_); }
vec2 walker(vec3 p){
  vec2 r = vec2(1e3, 0.); float ph = walk.x, sw = walk.y; p.z -= abs(sin(ph)) * .035 * sw; vec3 g = p; p.z += .58 * sit; float hip = .82 - .58 * sit;
  for (int i = 0; i < 2; i++){ float s = i == 0 ? 1. : -1., a = ph + (i == 0 ? 0. : PI); vec3 h = vec3(.095 * s, 0., hip), f = mix(vec3(.10 * s, sin(a) * .34 * sw, .09 + max(cos(a), 0.) * .17 * sw), vec3(.16 * s, .72, .10), sit), k = (h + f) * .5 + vec3(0., .07 + .05 * max(cos(a), 0.) * sw, .02 + .20 * sit);
    U(smin(cone(g, h, k, .10, .085), cone(g, k, f, .085, .07), .05), 5.) U(ell(g - f - vec3(0., .06, -.01), vec3(.085, .17, .085)), 6.) }
  float coat = cone(p, vec3(0., 0., .70), vec3(0., .02, 1.24), .27, .165); coat = max(coat, .60 - p.z + .02 * sin(atan(p.y, p.x) * 5.)); coat = smin(coat, cap(p, vec3(-.15, .0, 1.235), vec3(.15, .0, 1.235), .085), .10);
  for (int i = 0; i < 2; i++){ float s = i == 0 ? 1. : -1., a = ph + (i == 0 ? PI : 0.); vec3 q = vec3(.19 * s, .02, 1.24), e = vec3(.30 * s, -.02 + .12 * sin(a) * sw, .98), h = vec3(.30 * s, .20 + .16 * sin(a) * sw, .86); coat = smin(coat, smin(cap(p, q, e, .072), cap(p, e, h, .062), .04), .045); U(length(p - h) - .065, 7.)
    if (i == 0) U(cap(p, h + vec3(0., 0., .16), h + vec3(.05, .12 - .1 * sin(a) * sw, -.86), mix(.017, -.1, sit)), 8.) }
  U(coat, 4.)
  U(rbox(p - vec3(0., -.27, 1.02), vec3(.20, .12, .25), .09), 9.) U(rbox(p - vec3(0., -.385, .94), vec3(.13, .05, .11), .05), 9.5) U(cap(p, vec3(-.21, -.27, 1.335), vec3(.21, -.27, 1.335), .085), 10.)
  vec3 q = p - vec3(0., .02, 1.50); q.xy = rot(walk.z) * q.xy; U(ell(q, vec3(.135, .145, .165)), 7.) float hat = max(ell(q - vec3(0., -.01, .045), vec3(.160, .170, .175)), .02 - q.z); U(hat, 11.) U(length(vec2(length(q.xy) - .155, q.z - .035)) - .036, 11.5) U(length(q - vec3(0., -.02, .25)) - .072, 11.5)
  U(length(vec2(length((p.xy - vec2(0., .02)) * vec2(1., .95)) - .115, p.z - 1.345)) - .055, 12.) U(cone(p, vec3(-.10, -.10, 1.32), vec3(-.17, -.20 - .05 * sin(ph * 2.), 1.02 + .03 * sin(ph * 2.)), .045, .05), 12.)
  return r; }
vec2 onesheep(vec3 p, float lk, float down){
  vec2 r = vec2(1e3, 0.); p.z += .36 * down; float w = ell(p - vec3(0., 0., .74), vec3(.40, .58, .38)); if (w < .2) w += (curls(p * 6.5) - .55) * .085; U(w * .8, 13.)
  if (down < .9) for (int i = 0; i < 4; i++){ vec2 s = vec2(i % 2 == 0 ? 1. : -1., i < 2 ? 1. : -1.); U(cap(p, vec3(.18 * s.x, .30 * s.y, .5), vec3(.18 * s.x, .32 * s.y, .06), .055), 14.) }
  vec3 q = p - vec3(0., .56, 1.02); q.xy = rot(lk) * q.xy; U(ell(q - vec3(0., .10, -.02), vec3(.125, .225, .15)), 14.) vec3 e = vec3(abs(q.x), q.yz); e.xz = rot(-.35) * e.xz; U(ell(e - vec3(.20, -.02, .10), vec3(.13, .045, .055)), 14.) float t = ell(q - vec3(0., -.05, .13), vec3(.15, .15, .11)); if (t < .1) t += (curls(q * 9.) - .5) * .05; U(t * .85, 13.)
  U(length(vec3(abs(q.x), q.yz) - vec3(.088, .19, .055)) - .030, 15.) U(length(vec3(abs(q.x), q.yz) - vec3(.097, .212, .055)) - .014, 14.) return r; }
vec2 oneflag(vec3 p, float k){ vec2 r = vec2(1e3, 0.); float w = sin(p.x * 2.2 - T * 5.) * .16 * smoothstep(0., 1.6, p.x), d = sin(p.x * 1.1 - T * 3.1) * .10 * smoothstep(0., 1.6, p.x); U(cap(p, vec3(0), vec3(0., 0., 3.9), .055), 8.) U(length(p - vec3(0., 0., 3.95)) - .10, 8.) vec3 q = p - vec3(1.02, w, 3.18 + d); U(rbox(q, vec3(1.0, .045, .60), .04) * .75, 3.) return r; }
#ifdef OPERA
// one shell: two pieces of the same sphere that meet in a ridge, cut off in front by a leaning plane; it opens towards +y
float sail(vec3 p, float R){ float a = R * .5, r = R * .866; vec3 q = vec3(abs(p.x) + a, p.yz); float s = length(q) - R, i = length(q) - R + .22; float f = dot(p, vec3(0., 1., -.38)) / 1.07 + .60 * r; return max(max(s, -i), max(f, -p.z)); }
vec2 house(vec3 p){ vec2 r = vec2(1e3, 0.); U(rbox(p - vec3(0., 0., .5), vec3(13., 6.6, .8), .3), 16.) U(rbox(p - vec3(0., -7.2, .15), vec3(6., 1.4, .5), .2), 16.)
  for (int g = 0; g < 2; g++) for (int i = 0; i < 4; i++){ float z = g == 0 ? 1. : .80, up = clamp(sails * 8. - float(g * 4 + i), 0., 1.); if (up <= 0.) continue; float R = (i == 0 ? 10.6 : i == 1 ? 8.6 : i == 2 ? 6.4 : 5.6) * z, r_ = R * .866, pk = (i == 0 ? 8.4 : i == 1 ? 3.0 : i == 2 ? -1.6 : -8.6) * z; vec3 q = p - vec3(g == 0 ? 1.2 : -.6, g == 0 ? 2.6 : -3.4, 1.2 + (up - 1.) * 9.); vec3 u = vec3(q.y, i == 3 ? -(q.x - pk) : q.x - pk, q.z); u.y -= .24 * r_; U(max(sail(u, R), 1.2 - p.z) * .85, 17.) }
  return r; }
#endif
#ifdef TEA
vec2 party(vec3 p){ vec2 r = vec2(1e3, 0.); U(rbox(p - vec3(0., 0., .04), vec3(1.55, 1.15, .045), .03), 18.) vec3 q = p - vec3(-.35, .12, .36); float b = ell(q, vec3(.30, .30, .26)); b = smin(b, cap(q, vec3(.24, 0., -.02), vec3(.48, 0., .19), .045), .08); vec3 t = q - vec3(-.32, 0., .03); b = smin(b, length(vec2(length(t.xz) - .14, t.y)) - .035, .03); U(b, 19.) U(length(q - vec3(0., 0., .29)) - .055, 3.) U(ell(q - vec3(0., 0., .215), vec3(.17, .17, .055)), 19.)
  for (int i = 0; i < 3; i++){ vec3 c = p - (i == 0 ? vec3(.42, -.30, .17) : i == 1 ? vec3(.62, .42, .17) : vec3(-.95, -.38, .17)); float k = max(abs(length(c * vec3(1., 1., .75)) - .135) - .018, c.z - .09); k = min(k, length(vec2(length(c.xz - vec2(.17, -.01)) - .055, c.y)) - .018); U(k * .9, 19.) U(max(length(c.xy) - .115, abs(c.z - .03) - .012), 20.) }
  if (kettle > .01){ vec3 v = q - vec3(.50, 0., .30); float g = .17, k = floor((v.z - T * .22) / g); for (int i = 0; i < 2; i++){ float n = k + float(i), h = (n + .5) * g + T * .22; if (h < .02 || h > 1.25) continue; vec3 c = vec3(.06 * sin(n * 2.4) * (.3 + h) + .12 * h, .05 * cos(n * 1.7) * h, h); float w = length((v - c) * vec3(1., 1., 1.15)) - kettle * (.035 + .085 * h) * smoothstep(1.25, .75, h) * smoothstep(0., .12, h); U(w * .7, 21.) } } return r; }
#endif
vec2 things(vec3 p){
  vec2 r = vec2(1e3, 0.);
#ifdef WALKER
  { vec3 q = p - wpos.xyz; float b = length(q - vec3(0., 0., .95)) - 1.25; if (b > .3) U(b, 0.) else { q.xy = rot(-wpos.w) * q.xy; vec2 w = walker(q); U(w.x * .82, w.y) } }
#endif
  for (int i = 0; i < nflag; i++){ float k = flags[i].w; vec3 q = (p - flags[i].xyz) / k; float b = length(q - vec3(.9, 0., 2.2)) - 2.9; if (b > .3) U(b * k, 0.) else { vec2 w = oneflag(q, k); U(w.x * k, w.y) } }
  for (int i = 0; i < nsheep; i++){ vec3 q = p - sheep[i].xyz; float b = length(q - vec3(0., .1, .75)) - 1.15; if (b > .3) U(b, 0.) else { q.xy = rot(-sheep[i].w) * q.xy; vec2 w = onesheep(q, look[i], tuck[i]); U(w.x, w.y) } }
#ifdef CLOUD
  for (int i = 0; i < ncloud; i++){ float k = clouds[i].w; vec3 q = (p - clouds[i].xyz) / k; float b = length(q * vec3(.8, 1., 1.)) - 2.6; if (b > .4) U(b * k, 0.) else { float d = length(q) - 1.1; d = smin(d, length(q - vec3(1.3, .1, -.15)) - .85, .35); d = smin(d, length(q - vec3(-1.35, -.1, -.2)) - .80, .35); d = smin(d, length(q - vec3(.55, .2, .55)) - .75, .35); d = smin(d, length(q - vec3(-2.15, 0., -.40)) - .48, .3); d = smin(d, length(q - vec3(2.1, 0., -.38)) - .5, .3); d = max(d, -q.z - .75); d += (n3(q * 5.) - .5) * .10; U(d * k * .75, 22.) }
    if (rain[i] > 0. && !inshade){ vec3 s = p - clouds[i].xyz; float g = .8; vec2 c = floor(s.xy / g); if (length(c * g / k * vec2(.42, .9)) < 1.05){ vec2 l = s.xy - (c + .5) * g - (vec2(h2(c), h2(c + 9.)) - .5) * .4; float z = mod(s.z + T * 7. + h2(c + 3.) * 9., 1.9) - .95; float d = max(length(l) - .028, abs(z) - .42); if (h2(c + 5.) < rain[i] && s.z < -.4 * k) U(d * .8, 23.) else U(.35, 0.) } else U(max(length(s.xy) - 2.4 * k, .3), 0.) } }
#endif
#ifdef ROBE
  { vec3 q = p - robe.xyz; q.xy = rot(-robe.w) * q.xy; float b = length(q - vec3(0., 0., 1.4)) - 2.1; if (b > .3) U(b, 0.) else { float d = rbox(q - vec3(0., 0., 1.50), vec3(1.02, .46, 1.32), .08); d = max(d, -(rbox(q - vec3(0., -.46, 1.45), vec3(.012, .06, 1.15), .005))); U(d, 24.) U(rbox(q - vec3(0., 0., 2.86), vec3(1.14, .56, .09), .05), 25.) U(length(vec3(abs(q.x) - .11, q.y + .50, q.z - 1.45)) - .05, 25.) vec3 f = vec3(abs(q.x) - .85, abs(q.y) - .32, q.z - .1); U(cap(f, vec3(0), vec3(0., 0., .12), .08), 25.) vec3 e = vec3(abs(q.x) - .52, q.y + .47, q.z - 1.45); U(abs(rbox(e, vec3(.36, .03, 1.05), .02)) - .012, 25.) } }
#endif
#ifdef PRINTER
  { vec3 q = p - printer.xyz; q.xy = rot(-printer.w) * q.xy; float b = length(q - vec3(0., 0., .9)) - 1.9; if (b > .3) U(b, 0.) else { float d = rbox(q - vec3(0., 0., .62), vec3(1.05, .72, .52), .14); d = max(d, -rbox(q - vec3(0., -.70, .62), vec3(.78, .22, .10), .03)); U(d, 26.) U(rbox(q - vec3(0., .42, 1.42), vec3(.62, .03, .55), .02), 27.) vec3 s = q - vec3(0., -1.05, .56); s.z += .35 * s.y * s.y - .06 * sin(s.y * 9.); U(rbox(s, vec3(.60, .50, .015), .01) * .7, 27.) U(length(q - vec3(.72, -.70, .95)) - .07, 3.) } }
#endif
#ifdef OPERA
  { vec3 q = (p - opera.xyz); float b = length(q - vec3(0., 0., 3.)) - 16.; if (b > .5) U(b, 0.) else { vec2 w = house(q); U(w.x, w.y) } }
#endif
#ifdef TEA
  { vec3 q = p - tea.xyz; q.xy = rot(-tea.w) * q.xy; float b = length(q - vec3(0., 0., .5)) - 2.2; if (b > .3) U(b, 0.) else { vec2 w = party(q); U(w.x, w.y) } }
#endif
  return r; }
vec2 tree(vec3 p){ vec4 n = textureLod(near, uvb(p.xy, box), 0.); if (n.z < .1) return vec2(1e3, 0.); vec3 q = p - vec3(n.xy, ground(n.xy)); float s = n.z, l = length(q.xy); if (l > s * .9 + .6) return vec2(max(l - s * .9 - .3, .3) * .7, 0.); vec2 r = vec2(1e3, 0.); U(cap(q, vec3(0), vec3(0., 0., s * .6), .10 * s * .5), 8.)
  float d = n.w < 1. ? ell(q - vec3(0., 0., s * 1.0), vec3(.46, .46, .56) * s) : max(cone(q, vec3(0., 0., s * .42), vec3(0., 0., s * 1.65), .44 * s, .05 * s), s * .36 - q.z); if (d < .3) d += (n3(q * 3.2 + n.x) - .5) * .16; U(d * .8, 30. + fract(n.w)) return r; }
vec2 map(vec3 p){ vec2 r = vec2((p.z - ground(p.xy)) * .62, 1.); vec2 q = things(p); if (q.x < r.x) r = q; q = tree(p); if (q.x < r.x) r = q; return r; }
vec3 lin(vec3 c){ return pow(c, vec3(2.2)); }
float fibre(vec3 p, vec3 n, float s){ vec3 w = pow(abs(n), vec3(4.)); w /= w.x + w.y + w.z; return (w.x > .02 ? texture(fib, p.yz * s).r * w.x : 0.) + (w.y > .02 ? texture(fib, p.xz * s + .37).r * w.y : 0.) + (w.z > .02 ? texture(fib, p.xy * s + .71).r * w.z : 0.); }
vec3 colour(vec3 p, float m){
  if (m < 1.5){ if (box.x > p.x || p.x > box.y || p.y < box.z || p.y > box.w) return vec3(.3, .4, .25); vec3 c = lin(texture(alb, uvb(p.xy, box)).rgb); vec4 v = over(p.xy); return mix(c, lin(v.rgb), v.a); }
  int k = int(m); if (k == 3) return lin(vec3(.83, .16, .13)); if (k == 4) return lin(vec3(.17, .24, .37)); if (k == 5) return lin(vec3(.33, .30, .30)); if (k == 6) return lin(vec3(.36, .22, .14)); if (k == 7) return lin(vec3(.86, .64, .50)); if (k == 8) return lin(vec3(.50, .36, .24));
  if (k == 9) return lin(m > 9.2 ? vec3(.60, .42, .26) : vec3(.68, .48, .30)); if (k == 10) return lin(vec3(.55, .66, .62)); if (k == 11) return lin(m > 11.2 ? vec3(.97, .86, .62) : vec3(.90, .66, .22)); if (k == 12) return lin(vec3(.92, .87, .77)); if (k == 13) return lin(vec3(.93, .90, .83)); if (k == 14) return lin(vec3(.16, .14, .15)); if (k == 15) return vec3(.85);
  if (k == 16) return lin(vec3(.80, .66, .56)); if (k == 17) return lin(vec3(.96, .94, .88)); if (k == 18){ vec2 q = rot(-tea.w) * (p.xy - tea.xy); float g = min(abs(abs(q.y) - .92), abs(abs(q.x) - 1.32)); return lin(g < .055 ? vec3(.30, .45, .56) : vec3(.93, .90, .82)); } if (k == 19) return lin(vec3(.36, .52, .62)); if (k == 20) return lin(vec3(.55, .28, .10)); if (k == 21) return lin(vec3(.97)); if (k == 22) return lin(vec3(.74, .77, .82)); if (k == 23) return lin(vec3(.33, .52, .72));
  if (k == 24) return lin(vec3(.58, .38, .25)); if (k == 25) return lin(vec3(.45, .28, .18)); if (k == 26) return lin(vec3(.72, .73, .74)); if (k == 27) return lin(vec3(.97, .96, .93)); float f = m - 30.; return lin(mix(vec3(.27, .42, .28), vec3(.40, .49, .28), f)); }
vec3 sky(vec3 d){ float u = clamp(d.z * 1.7 + .08, 0., 1.); vec3 c = mix(skyb, skyt, pow(u, .7)); float s = max(dot(d, sun), 0.); return c + sunc * (.05 * pow(s, 8.) + .10 * pow(s, 60.)) ; }
float shadow(vec3 p){ inshade = true; float r = 1., t = .10; for (int i = 0; i < 44; i++){ vec3 q = p + sun * t; vec2 k = map(q); float d = k.x; if (k.y > .5) r = min(r, d * sunr / t); if (r < .01 || t > 60. || q.z > 34.) break; t += clamp(d, .06, 3.2); } inshade = false; return smoothstep(0., 1., r); }
vec3 normal(vec3 p, float e){ vec2 k = vec2(1, -1) * e; return normalize(k.xyy * map(p + k.xyy).x + k.yyx * map(p + k.yyx).x + k.yxy * map(p + k.yxy).x + k.xxx * map(p + k.xxx).x); }
vec3 lit(vec3 p, vec3 rd, float m, float t){
  float e = clamp(t * .0024, .006, .40); vec3 n = normal(p, e); float s = m < 1.5 ? .42 : m > 29. ? .55 : m > 15.5 && m < 17.5 ? .30 : 1.25; float f0 = fibre(p, n, s), k = .07 / s; float f1 = m < 1.5 ? fibre(p + 3., n, .085) : .5; vec3 a = normalize(cross(n, abs(n.z) > .9 ? vec3(1, 0, 0) : vec3(0, 0, 1))), b = cross(n, a); float g = 1. / (1. + t * .012 * s); float fx = fibre(p + a * k * .25, n, s) - f0, fy = fibre(p + b * k * .25, n, s) - f0; vec3 nn = normalize(n - (a * fx + b * fy) * 1.5 * g);
  vec3 c = colour(p, m); float big = n3(p * (m < 1.5 ? .9 : 5.)); c *= .66 + .34 * f0 + .26 * big + .34 * (f1 - .5) + .06; c = mix(c, vec3(dot(c, vec3(.3, .55, .15))), .10); c = mix(c, c * vec3(1.10, 1.02, .86), n3(p * 2.3 + 4.) * .4);
  float ao = 1., st = m < 1.5 ? .5 : .14; { float s1 = 0., w = 1.; for (int i = 1; i <= 4; i++){ float h = st * float(i); vec2 k_ = map(p + n * h); if (k_.y > .5) s1 += (h - min(k_.x / .8, h)) * w; w *= .62; } ao = clamp(1. - s1 * (m < 1.5 ? .55 : 1.7), .22, 1.); }
  float w = m > 12.5 && m < 13.5 || m > 21.5 && m < 22.5 ? .35 : .16; float df = clamp((dot(nn, sun) + w) / (1. + w), 0., 1.); float sh = df > .001 ? shadow(p + n * (.05 + t * .001)) : 0.; float up = .5 + .5 * nn.z; vec3 am = mix(vec3(.42, .46, .30) * .6, mix(skyb, skyt, .6) * 1.05, up) * amb; vec3 v = -rd; float fr = pow(1. - clamp(dot(n, v), 0., 1.), 3.);
  vec3 r = c * (sunc * df * sh + am * ao); r += (c * .5 + .5 * dot(c, vec3(.33))) * fr * (.30 * am * ao + .42 * sunc * sh * (.3 + .7 * df)); return r; }
vec4 shoot(vec2 px){
  vec2 u = (px - res * .5) / res.y * 2. * tan(fov * .5); vec3 rt = normalize(cross(fwd, vec3(0, 0, 1))), up = cross(rt, fwd), rd = normalize(fwd + rt * u.x + up * u.y); float t = .05, m = 0., best = 1e3, bt = 0., bm = 0.; bool hit = false; vec2 q; float pix = 2. * tan(fov * .5) / res.y;
  for (int i = 0; i < 190; i++){ vec3 p = eye + rd * t; q = map(p); float lim = max(pix * t * .5, .0008); if (q.x < lim){ hit = true; m = q.y; for (int k = 0; k < 5; k++) t += map(eye + rd * t).x; break; } if (q.y > 1.5 && q.x < best * t){ best = q.x / t; bt = t; bm = q.y; } t += q.x; if (t > 330. || (p.z > 42. && rd.z > 0.)) break; }
  vec3 c = sky(rd); float z = 340.;
  if (hit){ vec3 p = eye + rd * t; c = lit(p, rd, m, t); float f = 1. - exp(-pow(t * haze, 1.5)); c = mix(c, hazec, f); z = t; }
  if (bm > 1.5 && (!hit || t > bt * 1.08 + .4)){ float hair = best / pix, w = clamp(.028 / (pix * bt), .6, 9.); if (hair < w){ vec3 p = eye + rd * bt; float f = texture(fib, (rt * dot(p, rt) + up * dot(p, up)).xz * 2.1 + p.y * .3).r; float a = smoothstep(w, 0., hair) * smoothstep(.25, .75, f + .25 * (1. - hair / w)); vec3 k = colour(p, bm) * (sunc * .27 + mix(skyb, skyt, .5) * amb * .55); c = mix(c, mix(k, hazec, 1. - exp(-pow(bt * haze, 1.5))), a * .8); z = mix(z, bt, step(.5, a)); } }
  return vec4(c, z); }
void main(){ vec4 s = vec4(0); int n = int(spp); float zs = 0.; for (int i = 0; i < n; i++){ vec2 j = n == 1 ? vec2(0) : n == 2 ? (i == 0 ? vec2(-.25, -.12) : vec2(.25, .12)) : vec2(i % 2, i / 2) * .5 - .25; vec4 c = shoot(gl_FragCoord.xy + j); s.rgb += c.rgb / (1. + max(c.r, max(c.g, c.b)) * .3); zs = i == 0 ? c.a : min(zs, c.a); } s.rgb /= float(n); s.rgb /= max(1. - max(s.r, max(s.g, s.b)) * .3, .1); o = vec4(s.rgb, zs); }
