#version 330
// A gallery wall in Empire green silk, with bees woven into it.
#include common.glsl
in vec2 uv;
out vec4 color;
uniform vec3 view;   // offset and zoom in pixels
uniform vec2 page;
uniform float time, light;
uniform vec2 spot;
uniform vec3 silk;
float bee(vec2 p) {
    float body = length(p * vec2(1.9, 1.0)) - 0.30;
    float head = length(p - vec2(0.0, -0.34)) - 0.10;
    vec2 w = vec2(abs(p.x), p.y);
    w = mat2(0.80, 0.60, -0.60, 0.80) * (w - vec2(0.24, 0.04));
    float wing = length(w * vec2(2.1, 0.95)) - 0.27;
    float stripes = 0.05 * smoothstep(0.2, 0.0, abs(sin(p.y * 22.0)) - 0.3) * step(length(p * vec2(1.9, 1.0)), 0.30);
    return min(min(body, head), wing) + stripes;
}
void main() {
    vec2 p = ((uv - 0.5) * page - view.xy) / view.z;
    vec2 cell = p / 118.0;
    float row = floor(cell.y);
    cell.x += 0.5 * mod(row, 2.0);
    vec2 q = fract(cell) - 0.5;
    float b = smoothstep(0.03, -0.03, bee(q * 2.15));
    float weave = 0.5 + 0.5 * sin(p.x * 2.4) * sin(p.y * 2.4);
    float folds = fbm(p * 0.0035) * 0.16 + fbm(p * 0.02) * 0.07;
    vec3 c = silk * (0.86 + folds) * (0.94 + 0.08 * weave);
    c = mix(c, c * 1.55 + vec3(0.030, 0.026, 0.008), b * 0.75);
    vec2 s = (uv - spot) * vec2(1.5, 1.0);
    c *= (0.14 + 1.15 * exp(-dot(s, s) * 2.6)) * flame(time) * light;
    color = vec4(c, 1.0);
}
