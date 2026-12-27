// Rope, ground and shoe in soft window light. Every shadow is worked out from the rope itself: each point asks all the nodes of the rope whether they are in the way.
uniform vec3 eye, L; uniform int count; uniform float px, shoeon, fadein, postr; uniform vec4 post; uniform vec3 g0, g1;
layout(std430, binding = 0) buffer B { vec4 node[]; };
const float PI = 3.14159265;
float h2(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
uniform vec4 small;      // a smaller shoe that faces the first: x, y, size, there or not
float shoe1(vec2 p){ float w = 31. + 3. * sin((p.y - 5.) * .03); if (p.y > 28.) w *= pow(max(1. - pow((p.y - 28.) / 56., 2.6), 0.), .42); float a = abs(p.x) / max(w, .01); if (a >= 1.) return -16.;
  float top = 15. - 6. * clamp((p.y - 12.) / 70., 0., 1.), z = -16. + top * sqrt(1. - pow(a, 3.2)), q = clamp((5.8 - abs(p.x)) / 1.2, 0., 1.) * clamp((34. - p.y) / 3., 0., 1.); return z - 1.1 * q * q * (3. - 2. * q); }
vec2 own(vec2 p){ return -(p - small.xy) / small.z; }
bool second(vec2 p){ return small.w > .5 && p.y > small.y - 100. * small.z; }
float shoe(vec2 p){ return second(p) ? -16. + small.z * (shoe1(own(p)) + 16.) : shoe1(p); }
vec2 light(vec3 p, vec3 n, float own){                      // (open sky, how much of the window can be seen)
  float ao = 0., s = 1.; for (int i = 0; i < count; i++){ vec3 v = node[i].xyz - p; float d2 = dot(v, v); if (own > .5 && d2 < 1.9) continue; float d = sqrt(d2); ao += max(dot(n, v) / d + .12, 0.) / (d2 + .35) * exp(-d * .05);
    float t = dot(v, L); if (t > .15){ vec3 a = v - L * t, b = a; if (i + 1 < count){ vec3 u = node[i + 1].xyz - node[i].xyz; if (dot(u, u) < 9.){ u -= L * dot(u, L); b = a + u * clamp(-dot(a, u) / max(dot(u, u), 1e-5), 0., 1.); } } float q = length(b), w = .06 + t * .19; s = min(s, smoothstep(1. - w, 1. + w, q)); } }
  if (postr > 0.){ vec2 v = post.xy - p.xy; float d = length(v) - postr; ao += (p.z < post.w ? 1. : 0.) * 1.6 / (1. + d * d * .12) * (d > .3 ? 1. : 0.); vec2 l = normalize(L.xy); float t = dot(v, l), q = abs(v.x * l.y - v.y * l.x); float z = p.z + t * L.z / length(L.xy); if (t > 0. && d > .05 && z < post.w) s = min(s, smoothstep(postr - .1 - t * .1, postr + .1 + t * .1, q)); }
  return vec2(exp(-ao * .20), s); }
vec3 lit(vec3 c, vec3 n, vec2 o, float wrap){ float k = clamp((dot(n, L) + wrap) / (1. + wrap), 0., 1.) * o.y, up = .5 + .5 * n.z; return c * (vec3(1.02, .98, .92) * k * .82 + mix(vec3(.30, .29, .31), vec3(.50, .54, .60), up) * o.x * .86 + c * .10 * (1. - o.x)); }
