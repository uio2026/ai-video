layout(local_size_x = 4, local_size_y = 4, local_size_z = 4) in;
layout(rgba16f, binding = 0) writeonly uniform image3D dst; uniform sampler3D src;
uniform ivec3 n; uniform vec3 lo; uniform float cell; uniform int x0, rays, bounce; uniform float seed;
const vec3 AX[6] = vec3[6](vec3(1,0,0), vec3(-1,0,0), vec3(0,1,0), vec3(0,-1,0), vec3(0,0,1), vec3(0,0,-1));
vec3 fetch(vec3 p, vec3 nn){ vec3 q = (p - lo) / cell; if (any(lessThan(q, vec3(.5))) || any(greaterThan(q, vec3(n) - .5))) return vec3(0); vec3 w = nn * nn, c = vec3(0); float s = 0.; for (int a = 0; a < 3; a++){ int f = a * 2 + (nn[a] < 0. ? 1 : 0); vec4 t = texture(src, vec3(q.xy, q.z + float(f * n.z)) / vec3(n.xy, n.z * 6)); c += w[a] * t.rgb; s += w[a] * t.a; } return s > .02 ? c / s : vec3(0); }
vec2 trace(vec3 a, vec3 d, float far){ float t = .03; for (int i = 0; i < 70; i++){ vec2 h = map(a + d * t); if (h.x < .004) return vec2(t, h.y); t += h.x; if (t > far) break; } return vec2(-1., 0.); }
vec3 nrm(vec3 p){ vec2 e = vec2(.004, 0.); return normalize(vec3(mapd(p + e.xyy) - mapd(p - e.xyy), mapd(p + e.yxy) - mapd(p - e.yxy), mapd(p + e.yyx) - mapd(p - e.yyx))); }
uint S; float rnd(){ S = S * 747796405u + 2891336453u; uint w = ((S >> ((S >> 28u) + 4u)) ^ S) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967295.; }
void main(){ ivec3 g = ivec3(gl_GlobalInvocationID); g.x += x0; int f = g.z / n.z; ivec3 v = ivec3(g.xy, g.z - f * n.z); vec3 p = lo + (vec3(v) + .5) * cell; float d0 = mapd(p); if (d0 < .012 || (air(p) > .3 && d0 > 1.6)){ imageStore(dst, g, vec4(0)); return; }
  S = uint(g.x * 73856093) ^ uint(g.y * 19349663) ^ uint(g.z * 83492791) ^ uint(seed * 7919.); vec3 N = AX[f], T1 = abs(N.z) < .5 ? vec3(0, 0, 1) : vec3(1, 0, 0), B = cross(N, T1), c = vec3(0);
  for (int i = 0; i < rays; i++){ float u = (float(i) + rnd()) / float(rays), a = 6.2831853 * rnd(); float r = sqrt(u); vec3 d = normalize(T1 * r * cos(a) + B * r * sin(a) + N * sqrt(max(1. - u, .0004))); vec2 h = trace(p, d, 45.);
    if (h.x < 0.){ c += beyond(d); continue; } if (h.y > 20.5 && h.y < 21.5){ c += vec3(9., 4.6, 1.7) * 1.6; continue; } vec3 q = p + d * h.x, nn = nrm(q); if (h.y > 21.5){ c += sky(d) * .9; continue; } vec3 al = tint(h.y), l = bounce > 0 ? fetch(q + nn * .09, nn) : vec3(0); float s = dot(nn, sund); if (s > 0. && dot(sunc, sunc) > 0.){ if (trace(q + nn * .012, sund, 40.).x < 0.) l += sunc * s; } c += al * l; }
  imageStore(dst, g, vec4(c / float(rays), 1.)); }
