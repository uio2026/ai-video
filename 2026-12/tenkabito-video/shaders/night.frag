#version 330
// A moonlit valley in silver and indigo on silk.
in vec2 uv;
out vec4 color;
uniform vec2 page;
uniform vec4 moon;    // centre, radius, brightness
uniform float time, dawn;
#include common.glsl
float ridge(float x, float s, float h) { return h + .16 * (fbm(vec2(x * 1.7 + s, s)) - .5) + .035 * (fbm(vec2(x * 9. + s, s)) - .5); }
void main() {
    float wide = page.x / page.y;
    vec2 p = vec2(uv.x * wide, uv.y);
    float silk = .965 + .035 * sin(p.x * 1150.) * sin(p.y * 1150.);
    vec3 top = mix(vec3(.028, .040, .085), vec3(.10, .12, .20), dawn), low = mix(vec3(.16, .21, .30), vec3(.52, .42, .38), dawn);
    vec3 c = mix(top, low, pow(uv.y, 1.35));
    c *= .90 + .22 * fbm(p * vec2(1.5, 5.) + 3.);
    float d = length(p - moon.xy);
    float disc = smoothstep(moon.z + .0016, moon.z - .0016, d);
    float maria = fbm((p - moon.xy) / moon.z * 1.5 + 5.);
    vec3 gold = vec3(.98, .88, .62) * (.93 + .12 * smoothstep(.62, .35, maria));
    c += vec3(.62, .58, .46) * exp(-max(d - moon.z, 0.) * 4.2) * .34 * moon.w;
    c += vec3(.50, .46, .36) * exp(-max(d - moon.z, 0.) * 22.) * .25 * moon.w;
    c = mix(c, gold, disc * moon.w);
    for (int i = 0; i < 4; i++) {
        float k = float(i), h = ridge(p.x + k * 3.1, k * 5.7 + 1., .60 + k * .095);
        float m = smoothstep(h - .0025, h + .0025, uv.y);
        float depth = uv.y - h;
        vec3 ink = mix(vec3(.15, .20, .29), vec3(.020, .026, .048), k / 3.);
        vec3 fog = mix(vec3(.26, .32, .42), vec3(.10, .13, .20), k / 3.);
        fog = mix(fog, vec3(.50, .40, .36), dawn * .55);
        float wisps = fbm(vec2(p.x * 1.3 - time * .012 * (1. + k), uv.y * 5. + k * 4.));
        c = mix(c, mix(ink, fog, smoothstep(.0, .22, depth * (.7 + wisps))), m);
    }
    float band = fbm(vec2(p.x * 1.1 + time * .018, uv.y * 9. + 11.));
    c = mix(c, vec3(.33, .38, .47) * (1. + .5 * dawn), smoothstep(.50, .80, band) * .34 * smoothstep(.30, .62, uv.y) * smoothstep(1., .72, uv.y));
    c += .012 * (fbm(p * 60.) - .5);
    color = vec4(c * silk, 1.);
}
