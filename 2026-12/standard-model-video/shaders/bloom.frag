#version 330
in vec2 uv; out vec4 color; uniform sampler2D image; uniform float level; uniform vec2 px;
void main() {
    vec3 s = vec3(0.); float n = 0.;
    for (int x = -2; x <= 2; x++) for (int y = -2; y <= 2; y++) {
        float w = exp(-float(x * x + y * y) * .35); s += w * textureLod(image, vec2(uv.x, 1. - uv.y) + vec2(x, y) * px, level).rgb; n += w; }
    color = vec4(s / n, 1.);
}
