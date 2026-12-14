#version 330
// A sheet of old paper on a desk, lit from one side by a candle.
#include common.glsl
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform vec4 view;     // centre and half size on the sheet
uniform float time, light, cold;
uniform vec2 spot;
void main() {
    vec2 at = view.xy + (uv * 2.0 - 1.0) * view.zw;
    vec2 e = 1.0 / vec2(textureSize(image, 0));
    vec3 c = texture(image, at).rgb;
    float gx = dot(texture(image, at + vec2(e.x * 1.5, 0)).rgb - texture(image, at - vec2(e.x * 1.5, 0)).rgb, vec3(0.33));
    float gy = dot(texture(image, at + vec2(0, e.y * 1.5)).rgb - texture(image, at - vec2(0, e.y * 1.5)).rgb, vec3(0.33));
    c *= 1.0 + (gx * 1.6 + gy * 1.1);
    vec2 s = (uv - spot) * vec2(1.35, 1.0);
    float pool = exp(-dot(s, s) * 1.9);
    vec3 tone = mix(vec3(1.03, 0.945, 0.82), vec3(0.80, 0.90, 1.04), cold);
    c *= tone * (0.10 + 1.00 * pool) * mix(flame(time), 1.0, cold) * light;
    color = vec4(c, 1.0);
}
