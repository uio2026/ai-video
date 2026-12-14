#version 330
// One particle: a ripple held in place. kind: 0 quark, 1 charged lepton, 2 neutrino, 3 carrier, 4 Higgs.
in vec2 uv; out vec4 color;
uniform vec3 tint; uniform float kind, time, rings, alpha, lit, phase;
#include common.glsl
void main() {
    vec2 p = (uv - .5) * 2. * 1.6; float r = length(p), a = atan(p.y, p.x);
    float bend = 0., q = r;
    if (kind < .5) q *= 1. + .055 * cos(3. * a + time * .7 + phase);
    if (kind > 2.5 && kind < 3.5) bend = a * (phase < 0. ? -1. : 1.);
    float w = q * rings * 6.2832 - time * 1.6 + bend;
    float env = exp(-pow(r / .74, 4.)) * smoothstep(.0, .25, r), wave = pow(.5 + .5 * cos(w), 3.);
    if (kind > 1.5 && kind < 2.5) wave *= smoothstep(-.2, .5, sin(a * 9. + time * .5));
    float rim = exp(-pow((r - 1. - .012 * sin(a * 5. + time)) * 34., 2.));
    float grain = .72 + .56 * hash(floor((uv * 1.) * 190.));
    float halo = exp(-r * r * 1.7) * .16, core = exp(-r * r * 9.) * .10;
    float v = (wave * env * .62 * grain + core * lit + halo * lit) * mix(.0, 1., lit) + rim * mix(.20, 1.0, lit);
    vec3 c = mix(tint, vec3(1.), .18 * wave * env) * v;
    if (kind > 3.5) c += tint * .22 * exp(-r * r * 2.6) * lit * (1. + .3 * sin(time * 2.));
    float ink = smoothstep(1.02, .9, r) * .55;
    color = vec4(c * alpha * 1.15, ink * alpha);
}
