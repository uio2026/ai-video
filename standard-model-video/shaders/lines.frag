#version 330
in vec4 ink; in float across, along, half_px; out vec4 color;
uniform float cell, bub;   // length of one bubble, how bubbly the line is
#include common.glsl
void main() {
    float body = exp(-across * across * 3.2), k = 1.;
    if (bub > 0.) {
        float i = floor(along / cell), f = fract(along / cell) - .5, h = hash(vec2(i, 7.)), j = hash(vec2(i, 3.)) - .5;
        float y = across - j * .7, x = (f - (h - .5) * .3) * 2.6;
        k = mix(1., .12 + 1.55 * exp(-x * x * 3. - y * y * .8) * (.55 + .9 * h), bub);
    }
    color = vec4(ink.rgb * ink.a * body * k, 0.);
}
