// One sheet of heavy paper, pressed from behind, and one lamp. Millimetres; z towards the reader.
out vec4 o; uniform sampler2D hgt, low, fib, ink; uniform vec3 rect; uniform vec2 res; uniform vec3 eye, fwd; uniform float fov; uniform vec3 lamp, lampc, amb; uniform float dist0, flatk, inked; uniform vec4 pool; uniform vec3 poolk; uniform vec4 sheet; uniform float grain;
uniform float TOP;                                                 // nothing on the sheet is higher
vec2 uvo(vec2 p){ return vec2((p.x - rect.x) / rect.z + .5, (p.y - rect.y) / (rect.z * .5625) + .5); }
bool inside(vec2 p){ return p.x > sheet.x && p.x < sheet.y && p.y > sheet.z && p.y < sheet.w; }
float hq(vec2 p){ return inside(p) ? textureLod(hgt, uvo(p), 0.).r : -.45; }
float fine(vec2 p){ return (texture(fib, p / 19.).r - .5) * .020 + (texture(fib, p.yx / 61. + .3).r - .5) * .045; }
vec3 lit(vec3 p, float t){
  bool on = inside(p.xy); float e = max(t * .00028, .035); float g = grain * (on ? 1. : .4); vec2 q = p.xy; float hx = hq(q + vec2(e, 0)) - hq(q - vec2(e, 0)), hy = hq(q + vec2(0, e)) - hq(q - vec2(0, e)); float f = .10; hx = hx / (2. * e) + g * (fine(q + vec2(f, 0)) - fine(q - vec2(f, 0))) / (2. * f); hy = hy / (2. * e) + g * (fine(q + vec2(0, f)) - fine(q - vec2(0, f))) / (2. * f); vec3 n = normalize(vec3(-hx, -hy, 1.));
  vec3 L = lamp - p; float d = length(L); L /= d; float fall = clamp(pow(dist0 / d, 1.5), .35, 1.55); float ndl = dot(n, L), base = L.z;
  float sh = 1.; { float hz = length(L.xy) / max(L.z, .02), reach = min((TOP - p.z) * hz, 40.), h0 = p.z + .012; vec2 dir = normalize(L.xy + 1e-6); float slope = 1. / max(hz, 1e-3), j = fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584)))); for (int i = 0; i < 46; i++){ float u = (float(i) + .35 + .5 * j) / 46.; float s = .06 + reach * u * u; float b = hq(q + dir * s); float gap = h0 + s * slope - b; sh = min(sh, .5 + gap / (.035 + s * .045)); if (sh < 0.) break; } sh = smoothstep(0., 1., clamp(sh, 0., 1.)); }
  float ao = on ? clamp(1. - (textureLod(low, uvo(q), 0.).r - p.z) * 1.1, .55, 1.12) : 1.; float edge = on ? 1. : 1.; if (!on){ vec2 c = max(max(vec2(sheet.x, sheet.z) - q, q - vec2(sheet.y, sheet.w)), 0.); edge = mix(.35, 1., smoothstep(0., 3.5, length(c))); }
  vec2 k = (q - pool.xy) / pool.zw; float r = length(k); float in_ = mix(1., mix(poolk.y, 1., smoothstep(1. + poolk.x, 1. - poolk.x, r)), poolk.z);
  float lo = max(ndl, 0.) / max(base, .10) * mix(.62, 1., smoothstep(.05, .6, base)); vec3 c = on ? vec3(.80, .765, .70) : vec3(.20, .125, .085) * (.8 + .5 * texture(fib, vec2(q.x / 90., q.y / 14.)).r); c *= 1. + (texture(fib, q / 34.).r - .5) * .10;
  if (inked > 0. && on){ vec2 u = uvo(q); vec4 v = texture(ink, vec2(u.x, 1. - u.y)); float bleed = v.a * inked * (.82 + .3 * texture(fib, q / 9.).r); c = mix(c, vec3(.022, .055, .23), clamp(bleed, 0., 1.)); }
  vec3 raked = c * (lampc * lo * sh * fall * in_ + amb * ao * (.72 + .28 * n.z + .25 * n.y)); vec3 even = c * (lampc * .78 + amb * .9) * (1. + (n.z - 1.) * .25); return mix(raked, even, flatk) * edge; }
vec4 shoot(vec2 px){
  vec2 u = (px - res * .5) / res.y * 2. * tan(fov * .5); vec3 up0 = abs(fwd.z) > .999 ? vec3(0, 1, 0) : vec3(0, 0, 1); vec3 rt = normalize(cross(fwd, up0)); if (abs(fwd.z) > .999) rt = vec3(1, 0, 0); vec3 up = cross(rt, fwd), rd = normalize(fwd + rt * u.x + up * u.y); if (rd.z > -.02) return vec4(0, 0, 0, 900.);
  float t0 = (TOP - eye.z) / rd.z, t1 = (-.6 - eye.z) / rd.z, t = t0, a = t0; for (int i = 0; i < 40; i++){ vec3 p = eye + rd * t; if (p.z < hq(p.xy)){ float b = t; for (int k = 0; k < 6; k++){ float m = (a + b) * .5; vec3 q = eye + rd * m; if (q.z < hq(q.xy)) b = m; else a = m; } t = b; break; } a = t; t += (t1 - t0) / 40.; } vec3 p = eye + rd * t; p.z = hq(p.xy); return vec4(lit(p, t), t); }
void main(){ vec4 a = shoot(gl_FragCoord.xy + vec2(-.25, -.12)), b = shoot(gl_FragCoord.xy + vec2(.25, .12)); o = vec4((a.rgb + b.rgb) * .5, min(a.a, b.a)); }
