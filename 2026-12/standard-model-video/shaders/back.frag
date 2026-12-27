#version 330
in vec2 uv; out vec4 color;
uniform vec3 tint; uniform float time, marks; uniform vec2 page;
#include common.glsl
void main() {
    vec2 p = vec2(uv.x * page.x / page.y, uv.y);
    float g = fbm(p * 1.5 + vec2(time * .012, -time * .008)), v = 1. - .8 * dot(uv - .5, uv - .5);
    vec3 c = mix(vec3(.0020, .0035, .0060), tint * .025, g * g * v * 1.5) * v;
    vec2 px = uv * page, k = abs(mod(px + vec2(0., 0.), 240.) - 120.);
    float x = max(step(k.x, .6) * step(k.y, 6.), step(k.y, .6) * step(k.x, 6.));
    c += x * marks * vec3(.055, .058, .06);
    color = vec4(c, 1.);
}
