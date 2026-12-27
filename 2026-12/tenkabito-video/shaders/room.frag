#version 330
// The dark room behind the screen.
in vec2 uv;
out vec4 color;
uniform vec2 page;
uniform float horizon;
uniform vec2 glow;
#include common.glsl
void main() {
    vec2 p = vec2(uv.x * page.x / page.y, uv.y);
    float d = length((p - glow) * vec2(.62, 1.));
    vec3 wall = vec3(.105, .070, .048) * exp(-d * d * 1.5) + vec3(.016, .012, .014);
    vec3 floorc = vec3(.060, .036, .022) * exp(-d * d * 1.1) + vec3(.010, .007, .007);
    float grain = fbm(vec2(p.x * 3., (uv.y - horizon) * 70.));
    floorc *= .75 + .5 * grain;
    vec3 c = mix(wall * (.9 + .2 * fbm(p * 7.)), floorc, smoothstep(-.004, .004, uv.y - horizon));
    color = vec4(c, 1.);
}
