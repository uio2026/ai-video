out vec4 o;
uniform vec2 res; uniform vec3 eye, fwd; uniform float fov, expo, open_, colour, sunk, seaz; uniform int spp, pass; uniform sampler2D first; uniform sampler3D vol; uniform ivec3 n; uniform vec3 lo; uniform float cell;
uniform sampler2D decal; uniform vec4 rect; uniform vec2 reach; uniform float ink; uniform vec3 inkc; uniform float throwx;     // throwx: the words are thrown on from the eye, as by a lantern, and fit at this depth
float key, painted;                                                             // how much stencil paint is here
vec3 fetch(vec3 p, vec3 nn){ vec3 q = (p - lo) / cell; vec3 e = min(q, vec3(n) - q); float m = min(e.x, min(e.y, e.z)); vec3 out_ = mix(beyond(normalize(vec3(-.4, 0, -1))), beyond(normalize(nn + vec3(-.3, 0, .5))), .5 + .5 * nn.z) * .85 + sunc * .05 * (.5 - .5 * nn.z); if (m < .6 || wide > .5) return out_; vec3 w = nn * nn, c = vec3(0); float s = 0.;
  for (int a = 0; a < 3; a++){ int f = a * 2 + (nn[a] < 0. ? 1 : 0); vec4 t = textureLod(vol, vec3(q.xy, clamp(q.z, .5, float(n.z) - .5) + float(f * n.z)) / vec3(n.xy, n.z * 6), 0.); c += w[a] * t.rgb; s += w[a] * t.a; } vec3 v = s > .0005 ? c / s : vec3(0); float in_ = smoothstep(-.02, .10, p.x); v *= mix(1., mix(.015, 1., open_), in_); return mix(out_, v, max(in_, open_) * smoothstep(.6, 2.5, m)); }
vec2 trace(vec3 a, vec3 d, float far_, int N){ float t = .01; for (int i = 0; i < N; i++){ vec2 h = map(a + d * t); if (h.x < .0004 + .0005 * t) return vec2(t, h.y); t += h.x * .93; if (t > far_) break; } return vec2(-1., 0.); }
vec3 nrm(vec3 p, float t){ vec2 e = vec2(1., -1.) * (.0008 + .0005 * t); return normalize(e.xyy * mapd(p + e.xyy) + e.yyx * mapd(p + e.yyx) + e.yxy * mapd(p + e.yxy) + e.xxx * mapd(p + e.xxx)); }
float shadow(vec3 p, vec3 d){ float s = 1., t = .012; for (int i = 0; i < 64; i++){ float h = mapd(p + d * t); s = min(s, .5 + .5 * h * 90. / t); if (s < .02) return 0.; t += clamp(h, .010, 1.); if (t > (wide > .5 ? 6. : 5.)) break; } s = clamp(s, 0., 1.); return s * s * (3. - 2. * s); }
float ao(vec3 p, vec3 nn){ float s = 0., k = 1.; for (int i = 1; i < 6; i++){ float h = .012 * float(i * i); s += k * max(h - mapd(p + nn * h), 0.) / h; k *= .78; } return clamp(1. - .32 * s, 0., 1.); }
struct Mat { vec3 c; vec3 nn; float g; float f0; };
vec3 rusty(vec3 c, vec3 p, vec3 s, float amount){                                // paint that has been to sea
  float a = fb(s * 2.2), b = fb(s * vec3(26., 26., 26.)), st = fb(vec3(s.xy * 13., s.z * .9)); c *= .80 + .32 * a; c = mix(c, vec3(dot(c, vec3(.33))) * 1.25 + .02, .16 * smoothstep(.4, .8, a)); float chip = smoothstep(.70 - .13 * amount, .76 - .13 * amount, b * .55 + a * .30 + st * .20 + .10 * (fb(s * .9 + 3.) - .5) * 2.2 + .05 * smoothstep(.7, .1, p.z)); vec3 rust = mix(vec3(.20, .070, .030), vec3(.34, .14, .055), fb(s * 60.)); c = mix(c, c * .72 + rust * .10, smoothstep(.52, .72, st) * .6 * amount); return mix(c, rust, chip * min(amount * 1.3, 1.)); }
Mat mat(vec3 p, vec3 nn, float id, float t){
  Mat m; painted = 0.; m.c = tint(id); m.nn = nn; m.g = .5; m.f0 = 0.;
  if (id < 1.5 || (id > 4.5 && id < 5.5) || (id > 36.5 && id < 37.5)){ vec3 s = p; if (p.x < .03) s = vec3(p.y, p.x, p.z); else if (abs(p.y) > 1.1) s = vec3(p.x, p.y, p.z); else if (p.x > 3.5) s = vec3(p.y, p.x, p.z); m.c = rusty(m.c, p, s + paint * 40., p.x < .03 ? .62 : .45); m.f0 = .035; m.g = .42; vec3 dn = vec3(fb(p * 4.), fb(p * 4. + 9.), fb(p * 4. + 19.)) - .47; m.nn = normalize(nn + dn * .10); if (p.x > .06){ float low = smoothstep(.9, .15, p.z); m.c *= 1. - .35 * low * fb(p * vec3(5., 5., 9.)); } }
  else if (id < 2.5){ float g = fb(vec3(p.y * 30., p.x * 2.2, 1.)); m.c *= .62 + .75 * g; float se = abs(fract(p.x / 1.2 + .3) - .5); m.c *= smoothstep(.0, .004, .5 - se + .0) ; m.c *= .75 + .4 * fb(p * 3.); m.c = mix(m.c, m.c * .45, smoothstep(.62, .75, fb(vec3(p.xy * vec2(1.5, 9.), 5.)))); }
  else if (id < 3.5){ m.f0 = .22; m.g = .30; m.c *= .55 + .7 * fb(p * vec3(30., 30., 8.)); m.c = mix(m.c, vec3(.26, .11, .05), smoothstep(.56, .70, fb(p * 14.)) * .7); }
  else if (id < 4.5){ m.g = .6; m.f0 = .02; }
  else if (id < 10.5){ vec2 w = vec2(sin(p.y * 330. + p.x * 60.), sin(p.z * 330.)); m.c *= .72 + .10 * (w.x + w.y) * exp(-t * .25) + .42 * fb(p * 7.); }
  else if (id < 11.5){ m.c *= .6 + .9 * fb(vec3(p.xy * 30., p.z * 3.)); m.g = .4; m.f0 = .02; }
  else if (id < 12.5){ m.c *= .60 + .85 * fb(vec3(p.x * 9., p.y * 4., p.z * 46.)); }
  else if (id < 13.5){ m.c *= .85 + .25 * fb(p * 6.); m.c *= 1. - .25 * step(abs(fract(p.z * 1.) - .5), .0); }
  else if (id < 14.5){ m.f0 = .05; m.g = .12; m.c *= .85 + .3 * fb(p * 6.); }
  else if (id < 15.5){ m.f0 = .06; m.g = .03; }
  else if (id < 16.5){ m.f0 = .06; m.g = .05; }
  else if (id < 17.5){ m.f0 = .30; m.g = .30; m.c = vec3(.55); }
  else if (id < 18.5){ m.f0 = .025; m.g = .04; float f = smoothstep(.045, .075, waves(p.xy) + .03 * fb(vec3(p.xy * 9., T * .3))); m.c = mix(m.c, vec3(.5, .56, .55), f * .5); m.nn = normalize(nn + (vec3(ns(vec3(p.xy * 26., T * 1.2)), ns(vec3(p.xy * 26. + 9., T * 1.2)), .5) - .5) * .30); }
  else if (id < 23.5){ m.c *= .78 + .4 * fb(p * 14.); m.f0 = .03; m.g = .4; if (id > 22.5){ vec2 c = vec2(.0725, .0755); m.c *= .86 + .28 * h2(floor(p.xy * 9.)); } }
  else if (id < 24.5){ m.c = rusty(m.c, p, vec3(p.y, p.x, p.z) * .9 + 3., .30); m.f0 = .05; m.g = .32; m.nn = normalize(nn + (vec3(ns(p * 90.), ns(p * 90. + 7.), ns(p * 90. + 3.)) - .5) * .16); }
  else if (id < 25.5){ m.f0 = .45; m.g = .22; m.c = vec3(.42) * (.7 + .5 * fb(p * 20.)); }
  else if (id < 29.5 || (id > 32.5 && id < 33.5)){ m.c = rusty(m.c, p, vec3(p.y, p.x, p.z) * 2.1 + id, .28); m.f0 = .035; m.g = .4; }
  else if (id < 31.5){ m.c *= .50 + .9 * fb(vec3(p.y * 14., p.x, p.z * 1.6)); }
  else if (id < 32.5){ float w = smoothstep(.16, .20, p.z - .10); m.c *= .6 + .8 * fb(p * 12.); m.f0 = .04; m.g = mix(.04, .7, smoothstep(FLOOR + .095, FLOOR + .125, p.z)); if (p.z < FLOOR + .112) m.c *= .6; }
  else if (id < 34.5){ m.c *= .94 + .08 * sin(p.z * 700.) * exp(-t * .8) + .05 * fb(p * 30.); }
  else if (id < 36.5){ m.g = .2; m.f0 = .03; }
  else if (id < 40.5){ vec2 i = round(vec2(p.y, p.z - 1.27) / CELL_); float r = h2(i + 11.); vec3 c = PAL[int(r * 8.99)]; if (i.x == 0. && i.y == 0.) c = paint; vec3 gr = vec3(.24, .235, .23) * (.75 + .5 * r); vec3 q = vec3(p.y, p.x, p.z) + r * 30.; c = mix(gr, c * .92, colour); float tt = exp(-t * .03); m.c = mix(c * .92, rusty(c, p, q, .25 + .5 * h2(i + 5.)), tt); m.f0 = .03; m.g = .45; vec3 z = vec3(p.x, p.y - i.x * CELL_.x, p.z - 1.27 - i.y * CELL_.y); m.c *= mix(.06, 1., smoothstep(.0, .012 + .0006 * t, abs(z.y))); }
  else if (id > 41.5){ if (id < 42.5){ vec3 i = abs(nn.y) > .6 ? vec3(floor(p.x / 6.25), 3., floor((p.z + .04) / 2.62)) : vec3(floor(p.x / 6.25), floor(p.y / 2.52), 9.); m.c = PAL[int(h3(i + 7.) * 8.99)] * .92; m.c *= .85 + .15 * smoothstep(.3, .7, abs(fract(p.x / .28) - .5) * 2.); } m.g = .5; }
  else { m.c = mix(vec3(.030, .036, .05), vec3(.33, .045, .03), smoothstep(-16.6, -16.9, p.z)); m.c *= .8 + .4 * fb(p * vec3(.3, .3, .06)); m.f0 = .03; m.g = .4; }
  if (ink > 0. && p.x > reach.x && p.x < reach.y && (throwx > 0. || nn.x < -.35)){ vec3 v = p; if (throwx > 0.) v = eye + (p - eye) * ((throwx - eye.x) / (p.x - eye.x)); vec2 q = vec2(rect.x - v.y, v.z - rect.y) / vec2(rect.x - rect.z, rect.w - rect.y); if (all(greaterThan(q, vec2(0.))) && all(lessThan(q, vec2(1.)))){ float a = textureGrad(decal, q, vec2(.0006 * t, 0.), vec2(0., .0006 * t)).r; float wear = smoothstep(.70, .56, fb(p * vec3(30., 26., 26.)) * .7 + fb(p * 5.) * .3); painted = a * ink; bool pale = scene == 5 && id > 26.5 && id < 28.5; m.c = mix(m.c, (pale ? vec3(.03, .06, .10) : inkc) * (.85 + .25 * fb(p * 8.)), a * ink * (throwx > 0. ? 1. : mix(.25, 1., wear))); } }
  return m; }
vec3 lit(vec3 p, Mat m, vec3 nn){ vec3 l = fetch(p + nn * .07, m.nn) * ao(p, nn); float s = dot(m.nn, sund); if (s > 0. && dot(sunc, sunc) > 0. && dot(nn, sund) > 0.) l += sunk * sunc * s * shadow(p + nn * (.003 + .0008 * distance(p, eye)), sund); return m.c * l; }
vec3 seen(vec3 a, vec3 d){                                                      // the sky, and in the last picture the sea
  if (seaz < 0. && d.z < 0.){ float t = (seaz - a.z) / d.z; vec3 p = a + d * t; float k = exp(-t * .004); vec3 nn = normalize(vec3((fb(vec3(p.xy * .10, T * .12)) - .47) * 1.1 + (fb(vec3(p.xy * .5, T * .4)) - .47) * .7 * exp(-t * .008), (fb(vec3(p.xy * .10 + 40., T * .12)) - .47) * 1.1 + (fb(vec3(p.xy * .5 + 9., T * .4)) - .47) * .7 * exp(-t * .008), 2.6)); float F = .02 + .98 * pow(1. - max(dot(-d, nn), 0.), 5.); vec3 r = reflect(d, nn); r.z = abs(r.z); vec3 c = mix(vec3(.010, .055, .075), beyond(r), clamp(F, 0., 1.) * .8);
    float wk = smoothstep(27., 14., abs(p.y) - max(-p.x, 0.) * .06) * smoothstep(8., -4., p.x) * exp(min(p.x, 0.) * .010); c = mix(c, vec3(.62, .70, .72), clamp(wk * smoothstep(.40, .66, fb(vec3(p.x * .10, p.y * .22, T * .3)) + .10 * fb(vec3(p.xy * 1.2, T))), 0., 1.) * .8); return mix(skyh * .95, c, exp(-t * .0011)); } return beyond(vec3(d.xy, max(d.z, .0))); }
vec3 rad(vec3 a, vec3 d, vec2 seed){ key = 0.;
  vec2 h = trace(a, d, wide > .5 ? 400. : 16., 200); if (h.x < 0.) return seen(a, d);
  vec3 p = a + d * h.x, nn = nrm(p, h.x); Mat m = mat(p, nn, h.y, h.x); key = h.y * 40. + 8. * dot(nn, vec3(.61, .33, .72)) + log(h.x) * 6. + (m.f0 > .04 && m.g < .1 ? 2000. : 0.); vec3 c = lit(p, m, nn); if (throwx > 0. || inkc.x > 1.) c = mix(c, max(c, vec3(.92, .90, .82) * .80 / expo), painted);
  if (m.f0 > .015 && h.x < 40.){ vec3 hv = normalize(sund - d); if (dot(sunc, sunc) > 0. && dot(nn, sund) > 0.){ float e = mix(700., 10., sqrt(m.g)); c += sunk * sunc * m.f0 * pow(max(dot(m.nn, hv), 0.), e) * e * .035 * shadow(p + nn * .006, sund); }
    float F = m.f0 + (1. - m.f0) * pow(1. - max(dot(-d, m.nn), 0.), 5.) * (1. - m.g) * .8; vec3 r = reflect(d, m.nn); if (dot(r, nn) < .02) r = normalize(r + nn * (.04 - dot(r, nn)));
    if (m.g < .35 && wide < .5){ vec2 k = trace(p + nn * .006, r, 9., 48); vec3 q; if (k.x < 0.) q = beyond(r); else { vec3 u = p + r * k.x, un = nrm(u, k.x + h.x); q = tint(k.y) * fetch(u + un * .07, un); if (dot(sunc, sunc) > 0. && dot(un, sund) > 0.) q += sunk * tint(k.y) * sunc * dot(un, sund) * shadow(u + un * .008, sund); } c += q * F; } else c += fetch(p + nn * .07, r) * F * .8; }
  float fog = 1. - exp(-max(h.x - 20., 0.) * .0016); return mix(c, skyh * .95, fog); }
void main(){ vec3 f = fwd, r = normalize(cross(f, vec3(0, 0, 1))), u = cross(r, f); vec3 c = vec3(0);
  if (pass == 0){ vec2 q = (gl_FragCoord.xy - res * .5) / res.y * 2.; c = min(rad(eye, normalize(f + tan(fov * .5) * (q.x * r + q.y * u)), gl_FragCoord.xy) * expo, vec3(9.)); o = vec4(c, key); return; }
  ivec2 g = ivec2(gl_FragCoord.xy); vec4 m = texelFetch(first, g, 0); float e = m.a > 1999. || wide > .5 ? 1. : 0., lm = dot(m.rgb, vec3(.333)); for (int k = 0; k < 8; k++){ vec4 z = texelFetch(first, clamp(g + ivec2[8](ivec2(1,0), ivec2(-1,0), ivec2(0,1), ivec2(0,-1), ivec2(1,1), ivec2(-1,1), ivec2(1,-1), ivec2(-1,-1))[k], ivec2(0), ivec2(res) - 1), 0); float lz = dot(z.rgb, vec3(.333)); if (abs(z.a - m.a) > .45 || abs(lz - lm) > .06 * (.12 + min(lz, lm))) e = 1.; }
  if (e < .5){ o = vec4(m.rgb, 1.); return; }
  for (int i = 0; i < spp; i++){ vec2 j = vec2(fract(.5 + float(i) * .7549), fract(.5 + float(i) * .5698)); vec2 q = (gl_FragCoord.xy + j - .5 - res * .5) / res.y * 2.; vec3 d = normalize(f + tan(fov * .5) * (q.x * r + q.y * u)); c += min(rad(eye, d, gl_FragCoord.xy + float(i) * 31.7) * expo, vec3(9.)); }
  o = vec4(c / float(spp), 1.); }
