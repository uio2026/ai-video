#version 330
in vec2 uv; out vec4 color;
uniform sampler2D image; uniform float alpha, wipe, gain;   // wipe: 0 hidden .. 1 shown, left to right
#include common.glsl
void main() {
    vec4 c = texture(image, uv);
    float edge = uv.x - wipe * 1.25 + .10 * (hash(floor(gl_FragCoord.xy / 3.)) - .5);
    float on = wipe >= 1. ? 1. : smoothstep(0., -.22, edge);
    color = c * alpha * on * vec4(vec3(gain), 1.);
    color.rgb += c.a * alpha * exp(-pow((edge + .1) * 14., 2.)) * step(wipe, .999) * .7 * c.rgb;
}
