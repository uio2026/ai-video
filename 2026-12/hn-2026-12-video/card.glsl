// An Advent calendar on a wall: printed card, twelve doors that fold, and behind them trays with moulded chocolate. Centimetres; z towards the viewer; the card lies in z = 0.
out vec4 o; uniform vec2 res; uniform vec3 eye, fwd; uniform float fov, roll; uniform int live, samples; uniform sampler2D hiA, hiB, loA, loB, front, inside, fib;
const int N = 13; uniform vec4 R[N]; uniform vec4 F[N];          // rect; angle, unit, depth (in units), hinge (0 left, 1 right, 2 top)
uniform vec3 CD[N], CT[N]; uniform vec2 card; uniform vec3 L, keyc, ambc, wallc; uniform float dark[N], glow[N]; uniform float insideA, wallA; uniform sampler2D wallt; uniform vec2 walls;
const float PI = 3.14159265;
float cl(float x){ return clamp(x, 0., 1.); }
float smax(int i){ return max(R[i].z - R[i].x, R[i].w - R[i].y) / F[i].y; }
vec2 uvc(int i, vec2 p){ vec2 q = clamp(p / smax(i), 0., 1.); return (vec2(i % 4, i / 4) + q * .984 + .008) / vec2(4., 4.); }
vec4 A(int i, vec2 p, float l){ return i == live ? textureLod(hiA, p / smax(i), l) : textureLod(loA, uvc(i, p), max(l - 1.3, 0.)); }
vec4 B(int i, vec2 p){ return i == live ? textureLod(hiB, p / smax(i), 0.) : textureLod(loB, uvc(i, p), 0.); }
float hg(int i, vec2 p){ return A(i, p, 0.).r; }
vec3 env(vec3 d, float rough){                    // the room as a shiny thing sees it: one window with four panes, a pale ceiling, a warm floor
  vec3 c = mix(vec3(.10, .085, .08), vec3(.34, .36, .40), smoothstep(-.6, .8, d.y)) * (.55 + .45 * smoothstep(-.3, .9, d.z)); vec3 r = normalize(cross(vec3(0, 1, 0), L)), u = cross(L, r); float f = dot(d, L);
  if (f > .05){ vec2 q = vec2(dot(d, r), dot(d, u)) / f; float s = .012 + rough * .5; vec2 a = smoothstep(vec2(s), vec2(-s), abs(q) - vec2(.30, .40)); vec2 m = mix(vec2(1.), smoothstep(vec2(.012 - s), vec2(.012 + s), abs(q)), 1. - rough); c += keyc * 3.4 * a.x * a.y * m.x * m.y / (1. + rough * 5.); }
  vec2 g = vec2(d.x + .72, d.y - .1); c += vec3(.55, .62, .75) * .55 * smoothstep(.16 + rough * .3, .02, abs(g.x)) * smoothstep(.6, .2, abs(g.y)) * step(0., d.z); return c; }
// ---- the doors, folded out
bool flap(int i, vec3 ro, vec3 rd, out float t, out vec2 s, out bool outer, out vec3 n){
  float a = F[i].x; if (a < .012) return false; vec4 r = R[i]; vec3 h, d; vec2 wh; int k = int(F[i].w + .5);
  if (k == 0){ h = vec3(r.x, r.y, 0.); d = vec3(cos(a), 0., sin(a)); n = vec3(-sin(a), 0., cos(a)); wh = vec2(r.z - r.x, r.w - r.y); }
  else if (k == 1){ h = vec3(r.z, r.y, 0.); d = vec3(-cos(a), 0., sin(a)); n = vec3(sin(a), 0., cos(a)); wh = vec2(r.z - r.x, r.w - r.y); }
  else { h = vec3(r.x, r.w, 0.); d = vec3(0., -cos(a), sin(a)); n = vec3(0., sin(a), cos(a)); wh = vec2(r.w - r.y, r.z - r.x); }
  float q = dot(rd, n); if (abs(q) < 1e-5) return false; t = dot(h - ro, n) / q; if (t < 1e-3) return false; vec3 p = ro + rd * t - h; s = vec2(dot(p, d), k == 2 ? p.x : p.y); outer = q < 0.; 
  s = vec2(s.x, s.y); if (s.x < 0. || s.y < 0. || s.x > wh.x || s.y > wh.y){ s = vec2(min(min(s.x, wh.x - s.x), min(s.y, wh.y - s.y)), -1.); return false; } return true; }
float flapshade(vec3 p, int skip){
  float sh = 1.; for (int i = 0; i < N; i++){ if (F[i].x < .012 || i == skip) continue; float t; vec2 s; bool ou; vec3 n; vec4 r = R[i]; bool in_ = flap(i, p, L, t, s, ou, n); if (t < .02 || t > 60.) continue; float d;
    if (in_){ vec2 wh = int(F[i].w + .5) == 2 ? vec2(r.w - r.y, r.z - r.x) : vec2(r.z - r.x, r.w - r.y); d = min(min(s.x + .5, wh.x - s.x), min(s.y, wh.y - s.y)); } else d = s.y < -.5 ? s.x : -9.; float k = .05 + t * .10; sh *= 1. - (i == live ? 1. : .42) * smoothstep(-k, k, d); }
  return sh; }
// ---- a tray and what lies in it: q in units, from the lower left corner of the door
vec3 chamber(int i, vec3 ro, vec3 rd, float pix, out float tt){
  float u = F[i].y, D = F[i].z; vec2 S = vec2(R[i].z - R[i].x, R[i].w - R[i].y) / u; vec3 a = (ro - vec3(R[i].xy, 0.)) / u; a.z = 0.; float tx = rd.x > 0. ? (S.x - a.x) / rd.x : -a.x / rd.x, ty = rd.y > 0. ? (S.y - a.y) / rd.y : -a.y / rd.y, tw = min(abs(rd.x) < 1e-5 ? 1e9 : tx, abs(rd.y) < 1e-5 ? 1e9 : ty), tf = (-D - 1.3) / rd.z, te = min(tw, tf);
  float t = 0., dt = te / 44., t0 = 0.; bool hit = false; for (int k = 0; k < 44; k++){ t += dt; vec3 p = a + rd * t; if (p.z < -D + hg(i, p.xy)){ hit = true; break; } t0 = t; }
  vec3 p, n, base; float gloss = .0, rough = .3, met = 0., mat = 3., sss = 0.; float ao = 1.;
  if (hit){ float lo = t0, hi = t; for (int k = 0; k < 9; k++){ float m = .5 * (lo + hi); vec3 q = a + rd * m; if (q.z < -D + hg(i, q.xy)) hi = m; else lo = m; } t = hi; p = a + rd * t;
    float e = max(pix / u * .7, smax(i) / 2560. * 1.2); float hx = hg(i, p.xy + vec2(e, 0)) - hg(i, p.xy - vec2(e, 0)), hy = hg(i, p.xy + vec2(0, e)) - hg(i, p.xy - vec2(0, e)); vec4 b = B(i, p.xy), aa = A(i, p.xy, 0.); mat = aa.g; base = b.rgb;
    vec2 g = vec2(hx, hy) / (2. * e); if (mat < .5){ g += (texture(fib, p.xy * .11).rg - .5) * .10; } else if (mat < 1.5){ g += (texture(fib, p.xy * .16).rg - .5) * .42 + (texture(fib, p.xy * .05 + .3).rg - .5) * .6; } else if (mat > 2.5) g += (texture(fib, p.xy * .05).rg - .5) * .10; else g += (texture(fib, p.xy * .8).rg - .5) * .12;
    n = normalize(vec3(-g, 1.)); float h0 = hg(i, p.xy); float o1 = A(i, p.xy, 4.).r - h0, o2 = A(i, p.xy, 5.5).r - h0, o3 = A(i, p.xy, 7.).r - h0; ao = 1. / (1. + 1.3 * max(o1, 0.) + 1.1 * max(o2, 0.) + .8 * max(o3, 0.)); }
  else { t = tw; p = a + rd * t; n = tx < ty ? vec3(-sign(rd.x), 0., 0.) : vec3(0., -sign(rd.y), 0.); base = p.z > -.10 ? vec3(.86, .83, .78) : mix(CT[i], vec3(.8), .10); mat = p.z > -.10 ? 2. : 3.; float h0 = -D + hg(i, clamp(p.xy, vec2(.02), S - .02)); ao = .45 + .55 * smoothstep(0., 1.6, p.z - h0); }
  // the light, past the chocolates and over the edge of the card
  float sh = 1.; { float zz = -p.z, k = zz / L.z; vec3 q0 = p + n * .03; for (int s = 1; s <= 26; s++){ float f = float(s) / 26.; f = f * f * k; vec3 q = q0 + L * (f + .03); if (q.z > 0.) break; float gap = q.z + D - hg(i, clamp(q.xy, vec2(0.), S)); sh = min(sh, .5 + gap / (.03 + f * .16)); if (sh < 0.) break; } sh = smoothstep(0., 1., cl(sh)); vec2 e = p.xy + L.xy * k; float d = min(min(e.x, S.x - e.x), min(e.y, S.y - e.y)), w = .03 + k * .10; sh *= smoothstep(-w, w, d); sh *= flapshade(vec3(R[i].xy + e * u, 0.), -1); }
  vec2 ed = min(p.xy, S - p.xy); float deep = -p.z / D; ao *= mix(1., .42 + .58 * smoothstep(0., 1.9, min(ed.x, ed.y)), .75 * deep);
  float nl = dot(n, L); vec3 c, V = -rd, Rr = reflect(rd, n); float fr = pow(1. - cl(dot(V, n)), 5.);
  if (mat < .5){ float lum = dot(base, vec3(.3, .6, .1)); float w = .22; float dif = cl((nl + w) / (1. + w)); vec3 warm = base * (1. + vec3(.55, .12, -.1) * (1. - cl(nl)) * .8); c = warm * (keyc * dif * mix(.10, 1., sh) + ambc * ao); vec3 e = env(Rr, .055); c += e * (.075 + .60 * fr) * mix(.30, 1., sh) * mix(.45, 1., ao) * 1.25; }
  else if (mat < 1.5){ vec3 e = env(Rr, .16); c = base * (e * 1.25 * mix(.35, 1., sh) + keyc * cl(nl) * sh * .35 + ambc * ao * .5) ; }
  else if (mat < 2.5){ c = base * (keyc * cl(nl) * sh + ambc * ao); c += env(Rr, .5) * .02; }
  else { c = base * (keyc * cl(nl) * sh + ambc * ao); c += env(Rr, .13) * (.035 + .4 * fr) * mix(.25, 1., sh) * ao; }
  c *= 1. - dark[i]; c += base * vec3(1.35, .82, .42) * glow[i] * (.45 + .55 * ao) * 1.6; tt = t * u; return c; }
vec3 paperlit(vec3 p, vec3 n, vec3 base, float sh, float ao, vec3 rd, float satin){ float nl = cl(dot(n, L)); vec3 c = base * (keyc * nl * sh + ambc * ao); vec3 Rr = reflect(rd, n); return c + env(Rr, .55) * satin * (.03 + .3 * pow(1. - cl(dot(-rd, n)), 5.)) * mix(.4, 1., sh); }
vec3 look(vec3 ro, vec3 rd, float pix1, out float T){
  float tb = 1e9; int bi = -1; vec2 bs; bool bo; vec3 bn; for (int i = 0; i < N; i++){ float t; vec2 s; bool ou; vec3 n; if (flap(i, ro, rd, t, s, ou, n) && t < tb){ tb = t; bi = i; bs = s; bo = ou; bn = n; } }
  float tc = -ro.z / rd.z; vec3 p = ro + rd * tc; bool on = abs(p.x) < card.x && abs(p.y) < card.y;
  if (bi >= 0 && tb < (on ? tc : 1e8) ){ vec3 q = ro + rd * tb; vec3 n = bo ? bn : -bn; float w = R[bi].z - R[bi].x, h = R[bi].w - R[bi].y; int k = int(F[bi].w + .5); vec3 base; float px = tb * pix1;
    vec2 ed = k == 2 ? min(bs, vec2(h, w) - bs) : min(bs, vec2(w, h) - bs); 
    if (bo){ vec2 f = k == 0 ? vec2(R[bi].x + bs.x, R[bi].y + bs.y) : k == 1 ? vec2(R[bi].z - bs.x, R[bi].y + bs.y) : vec2(R[bi].x + bs.y, R[bi].w - bs.x); base = pow(texture(front, f / (2. * card) + .5).rgb, vec3(2.2)); }
    else { base = vec3(.83, .80, .75); if (bi == live && insideA > 0.){ vec2 f = k == 0 ? vec2(1. - bs.x / w, bs.y / h) : k == 1 ? vec2(bs.x / w, bs.y / h) : vec2(bs.y / w, bs.x / h); vec4 m = texture(inside, f); base = mix(base, pow(m.rgb, vec3(2.2)), m.a * insideA); } }
    vec2 fb = texture(fib, q.xy * .23 + q.z).rg - .5; n = normalize(n + vec3(fb * .10, 0.)); float sh = flapshade(q + n * .03, bi); float ao = .80 + .20 * smoothstep(0., 3., bs.x); if (dot(n, L) < 0.) sh = 0.; vec3 c = paperlit(q, n, base, sh, ao, rd, bo ? 1. : .3); if (!bo && min(ed.x, ed.y) < .05) c *= 1.12; T = tb; return c * (1. - dark[bi] * .6); }
  if (on){ int d = -1; for (int i = 0; i < N; i++) if (p.x > R[i].x && p.x < R[i].z && p.y > R[i].y && p.y < R[i].w) d = i; float px = tc * pix1;
    if (d >= 0 && F[d].x > .012){ float tt; vec3 c = chamber(d, p, rd, px, tt); T = tc + tt; return c; }
    vec3 base = pow(texture(front, p.xy / (2. * card) + .5).rgb, vec3(2.2)); vec2 fb = texture(fib, p.xy * .23).rg - .5; vec3 n = normalize(vec3(fb * .10, 1.)); float sh = flapshade(p + vec3(0, 0, .02), -1); float ao = 1.;
    for (int i = 0; i < N; i++){ vec2 a = max(max(R[i].xy - p.xy, p.xy - R[i].zw), vec2(-9.)); float e = max(a.x, a.y); bool op = F[i].x > .012;         // the cut round a closed door, and its slight cushion
      if (!op){ float w = max(.045, px * .8); vec2 ab = p.xy - R[i].xy; float along = abs(a.x) < abs(a.y) ? p.y : p.x; float bridge = smoothstep(.40, .34, abs(fract(along / 1.9) - .5) * 2. * .62 + .12); int k = int(F[i].w + .5); float hinge = k == 0 ? step(p.x, R[i].x + .1) : k == 1 ? step(R[i].z - .1, p.x) : step(R[i].w - .1, p.y); float cutl = smoothstep(w, w * .3, abs(e)) * mix(1., .35, hinge); base *= 1. - .62 * cutl; if (e < 0.){ float b = smoothstep(.55, 0., -e); vec2 dir = a.x > a.y ? vec2(sign(p.x - .5 * (R[i].x + R[i].z)), 0.) : vec2(0., sign(p.y - .5 * (R[i].y + R[i].w))); n = normalize(n + vec3(dir * b * .16, 0.)); } }
      else { ao *= 1. - .10 * smoothstep(.5, 0., e) * step(0., e); int k = int(F[i].w + .5); } }
    vec2 cr = card - abs(p.xy); float r = smoothstep(.22, 0., min(cr.x, cr.y)); n = normalize(n + vec3(sign(p.xy) * vec2(step(cr.x, cr.y), step(cr.y, cr.x)) * r * .5, 0.)); T = tc; return paperlit(p, n, base, sh, ao, rd, 1.); }
  float tw = (-2.6 - ro.z) / rd.z; vec3 q = ro + rd * tw; vec2 e = q.xy + L.xy * (2.6 / L.z); vec2 a = card - abs(e); float d = min(a.x, a.y); float sh = 1. - smoothstep(-.55, .55, d); vec2 a2 = abs(q.xy) - card; float ao = .55 + .45 * smoothstep(0., 5., length(max(a2, 0.))); sh *= flapshade(q, -1); vec2 fb = texture(fib, q.xy * .05).rg - .5; vec3 n = normalize(vec3(fb * .10, 1.)); vec4 wt = texture(wallt, q.xy / walls + .5); vec3 wc = mix(wallc, pow(wt.rgb, vec3(2.2)), wt.a * wallA); T = tw; return wc * (keyc * cl(dot(n, L)) * sh + ambc * ao); }
void main(){ vec3 r = normalize(cross(fwd, vec3(0, 1, 0))), u = cross(r, fwd); float cr = cos(roll), sr = sin(roll); vec3 r2 = r * cr + u * sr, u2 = u * cr - r * sr; float k = tan(fov * .5) * 2. / res.y; vec3 s = vec3(0.); float z = 0.; const vec2 J[4] = vec2[](vec2(-.125, -.375), vec2(.375, -.125), vec2(-.375, .125), vec2(.125, .375));
  for (int i = 0; i < samples; i++){ vec2 q = (gl_FragCoord.xy - .5 * res + (samples > 1 ? J[i] : vec2(0.))) * k; vec3 rd = normalize(fwd + r2 * q.x + u2 * q.y); float t; vec3 c = look(eye, rd, k, t); s += min(max(c, 0.), vec3(6.)); z += t * dot(rd, fwd); } o = vec4(s / float(samples), z / float(samples)); }
