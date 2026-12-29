// Rice, enamel, wood and wire under one window. Centimetres; z upwards. VS / FS parts are chosen with a #define.
uniform mat4 view, sunm; uniform vec3 eye, sun; uniform float flip;
#ifdef GRAIN_V
layout(location=0) in vec3 v; layout(location=1) in vec3 nn; layout(location=2) in vec4 a; layout(location=3) in vec4 b;   // a: x y z angle; b: tilt, roll, red, seed
out vec3 wp, wn, op; flat out vec2 kind; uniform float plain; uniform vec2 shift;
void main(){ float c = cos(a.w), s = sin(a.w), ct = cos(b.x), st = sin(b.x); vec3 X = vec3(c * ct, s * ct, st), Y = vec3(-s, c, 0.), Z = cross(X, Y); float r = b.y, big = 1. + .10 * (fract(b.w * 7.7) - .5); vec3 Yr = Y * cos(r) + Z * sin(r), Zr = -Y * sin(r) + Z * cos(r); vec3 q = v * vec3(big * (1. + .1 * (fract(b.w * 3.1) - .5)), big, big);
  wp = vec3(a.xy + shift, a.z) + X * q.x + Yr * q.y + Zr * q.z; wn = X * nn.x + Yr * nn.y + Zr * nn.z; op = v; kind = b.zw; if (flip > .5) { wp.z = -wp.z; wn.z = -wn.z; } gl_Position = plain > .5 ? sunm * vec4(wp, 1.) : view * vec4(wp, 1.); }
#endif
#ifdef SOLID_V
layout(location=0) in vec3 v; layout(location=1) in vec3 nn; layout(location=2) in vec3 cc; out vec3 wp, wn, col; uniform float plain; uniform vec3 move; uniform vec2 tilt;
void main(){ vec3 q = v; float a = tilt.x; q.xz = mat2(cos(a), sin(a), -sin(a), cos(a)) * q.xz; vec3 n2 = nn; n2.xz = mat2(cos(a), sin(a), -sin(a), cos(a)) * n2.xz; wp = q + move; wn = n2; col = cc; if (flip > .5) { wp.z = -wp.z; wn.z = -wn.z; } gl_Position = plain > .5 ? sunm * vec4(wp, 1.) : view * vec4(wp, 1.); }
#endif
#ifdef TABLE_V
out vec3 wp; uniform vec4 floor_; void main(){ vec2 c = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 2. - 1.; wp = vec3(floor_.xy + c * floor_.zw, 0.); gl_Position = view * vec4(wp, 1.); }
#endif
#ifdef FRAG
out vec4 o; uniform sampler2D shade, above, mirror, words; uniform vec3 sunc, sky; uniform vec2 res; uniform vec4 region, sheet; uniform float inkk, soft, dim, crowd; uniform mat4 mview;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float h3(vec3 p){ p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float ns(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
uniform vec2 cm;                                                    // how many centimetres the shadow map is wide and deep
float light(vec3 p, vec3 n){                                        // the window is wide: near things throw sharp shadows and far ones soft
  vec4 q = sunm * vec4(p + n * .02, 1.); vec3 u = q.xyz * .5 + .5; if (u.x < 0. || u.x > 1. || u.y < 0. || u.y > 1.) return 1.; float tx = 1. / float(textureSize(shade, 0).x), rot = 6.283 * h1(gl_FragCoord.xy), bias = (.018 + 1.4 * tx * cm.x) / cm.y; float zr = soft / cm.x; float bl = 0., bn = 0.;
  for (int i = 0; i < 12; i++){ float a = rot + float(i) * 2.4, r = sqrt((float(i) + .5) / 12.) * zr; float d = texture(shade, u.xy + vec2(cos(a), sin(a)) * r).r; if (d < u.z - bias) { bl += d; bn += 1.; } }
  if (bn < .5) return 1.; float w = min((u.z - bl / bn) * cm.y * .07 / cm.x, zr) + tx * .8; float s = 0.; for (int i = 0; i < 20; i++){ float a = rot + float(i) * 2.4, r = sqrt((float(i) + .5) / 20.) * w; s += texture(shade, u.xy + vec2(cos(a), sin(a)) * r).r < u.z - bias ? 0. : 1.; } return s / 20.; }
float room(vec3 p){ vec2 u = (p.xy - region.xy) / region.zw * .5 + .5; float a = textureLod(above, u, 2.5).r, b = textureLod(above, u, 4.).r, c = textureLod(above, u, 5.5).r; return a * .4 + b * .35 + c * .25; }     // how much rice stands round this place
vec3 window(vec3 r, float rough){                                   // the room as the enamel sees it: one tall window with a cross, and a pale wall
  vec3 s = normalize(vec3(sun.xy, 0.)), t = vec3(-s.y, s.x, 0.); float x = dot(r, t) / max(dot(r, s), .01), y = r.z / max(dot(r, s), .01), e = .02 + rough; float in_ = dot(r, s) > 0. ? smoothstep(.42 + e, .42 - e, abs(x)) * smoothstep(.62 + e, .62 - e, abs(y - 1.02)) * (1. - .85 * smoothstep(.035 + e, .035 - e * .5, abs(x)) * step(rough, .3)) * (1. - .85 * smoothstep(.035 + e, .035 - e * .5, abs(y - 1.12)) * step(rough, .3)) : 0.;
  return sky * (.20 + .32 * max(r.z, 0.) + .30 * max(dot(r, s), 0.)) + sunc * in_ * 1.25; }
in vec3 wp;
#ifdef GRAIN
in vec3 wn, op; flat in vec2 kind;
#endif
#ifdef SOLID
in vec3 wn, col;
#endif
void main(){ vec3 V = normalize(eye - wp); float dist = length(eye - wp); vec3 p = wp; if (flip > .5) p.z = -p.z;
#ifdef GRAIN
  vec3 n = normalize(wn); if (flip > .5) n.z = -n.z; vec3 VV = flip > .5 ? vec3(V.xy, -V.z) : V; float near_ = smoothstep(130., 25., dist); float g1 = ns(op * vec3(9., 60., 60.) + kind.y * 31.), g2 = ns(op * 34. + kind.y * 17.); n = normalize(n + near_ * ((g1 - .5) * .75 + (g2 - .5) * .45) * normalize(vec3(g2 - .5, g1 - .5, .3)));
  float chalk = smoothstep(.42, .75, ns(op * vec3(5., 9., 9.) + kind.y * 57.)); float edge = clamp(1. - abs(dot(n, VV)), 0., 1.); vec3 white = mix(vec3(.74, .69, .56), vec3(.90, .88, .81), chalk) * (.86 + .20 * fract(kind.y * 5.3)) * mix(vec3(1.), vec3(.95, .84, .64), edge * edge * (1. - chalk)); white *= mix(1., .80, smoothstep(.24, .33, abs(op.x)) * g2); vec3 redc = vec3(.86, .024, .016) * (.85 + .3 * g1); vec3 c = mix(white, redc, kind.x);
  float sh = light(p, n), nl = dot(n, sun), wrap = clamp((nl + .38) / 1.38, 0., 1.); float occ = mix(1., clamp(1.15 - crowd * room(p) * (1. - smoothstep(.0, .34, p.z) * .75), .30, 1.), 1.) * mix(.62, 1., smoothstep(-.6, .5, n.z)); 
  vec3 glow = c * mix(vec3(1., .78, .5), vec3(1., .3, .2), kind.x) * sunc * .30 * pow(clamp(dot(-VV, sun) * .5 + .5, 0., 1.), 2.) * (.35 + .65 * sh);     // light that goes through the grain
  float bounce = clamp(.35 - .5 * n.z, 0., 1.); vec3 L = c * (sunc * wrap * mix(.10, 1., sh) + sky * occ * (.62 + .38 * n.z) + vec3(.05, .13, .30) * bounce * .35) + glow; float f = .035 + .5 * pow(clamp(1. - dot(n, VV), 0., 1.), 5.); vec3 H = normalize(sun + VV); L += sunc * sh * pow(max(dot(n, H), 0.), 46.) * .55 + window(reflect(-VV, n), .5) * f * occ * .7; o = vec4(L * dim, dist);
#endif
#ifdef SOLID
  vec3 n = normalize(wn); if (flip > .5) n.z = -n.z; vec3 VV = flip > .5 ? vec3(V.xy, -V.z) : V; if (dot(n, VV) < 0.) n = -n; float sh = light(p, n), nl = max(dot(n, sun), 0.); bool metal = col.r > 1.5; vec3 c = metal ? vec3(.62, .62, .60) : col * (.72 + .5 * ns(vec3(atan(p.y, p.x) * 9., p.z * 14., length(p.xy) * 9.)) * ns(vec3(atan(p.y, p.x) * 60., p.z * 70., 1.))) * 1.5; vec3 H = normalize(sun + VV);
  vec3 L = metal ? c * (sunc * (nl * .35 + pow(max(dot(n, H), 0.), 30.) * 1.6) * sh + window(reflect(-VV, n), .35) * .9) : c * (sunc * nl * sh + sky * (.6 + .4 * n.z)) + sunc * sh * pow(max(dot(n, H), 0.), 40.) * .18; o = vec4(L * dim, dist);
#endif
#ifdef TABLE
  vec3 n = vec3(0, 0, 1); float w1 = ns(p * .22), w2 = ns(p * .9 + 5.); n = normalize(vec3(.0035 * sin(p.x * .31 + 1.7 * sin(p.y * .17)) + .0010 * sin(p.y * 1.3 + p.x * .7), .0035 * sin(p.y * .27 + 1.9 * sin(p.x * .21)) + .0010 * sin(p.x * 1.1 - p.y * .6), 1.)); vec3 c = vec3(.0060, .036, .150) * (.92 + .16 * w1);
  { vec2 u = (p.xy - sheet.xy) / sheet.zw + .5, m = step(vec2(.004), u) * step(u, vec2(.996)); float a = texture(words, vec2(u.x, 1. - u.y)).a * m.x * m.y; c = mix(c, vec3(.80, .79, .74), a * inkk); }
  float sh = light(p, vec3(0, 0, 1)), rm = room(p), occ = clamp(1.08 - crowd * .95 * rm, .22, 1.); vec3 R = reflect(-V, n); vec2 uv = gl_FragCoord.xy / res; vec4 m = texture(mirror, uv + n.xy * .25); vec3 env = window(R, .015); float hit = clamp(m.a > 0. ? 1. : 0., 0., 1.); vec3 refl = mix(env, m.rgb / max(dim, .01), hit); float f = .040 + .72 * pow(clamp(1. - V.z, 0., 1.), 5.);
  vec3 L = c * (sunc * max(sun.z, 0.) * mix(.07, 1., sh) + sky * occ) + refl * f;  o = vec4(L * dim, dist);
#endif
  if (!(dot(o, o) < 1e12)) o = vec4(vec3(.01, .03, .10) * dim, dist);      // never hand a broken number to the lens
}
#endif
