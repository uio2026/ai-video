#version 330
// A picture filling the frame: the camera moves, near things slide over far ones, candlelight breathes.
#include common.glsl
in vec2 uv;
out vec4 color;
uniform sampler2D image, depth;
uniform vec4 view;    // centre and half size
uniform vec3 push;    // sideways, upwards, forwards
uniform vec4 grade;   // warmth, saturation, gain, candle
uniform vec2 spot;    // where the light falls
uniform float time;
void main() {
    vec2 p = uv * 2.0 - 1.0;
    vec2 q = view.xy + p * view.zw, at = q;
    for (int i = 0; i < 6; i++) {
        float d = texture(depth, at).r - 0.45;
        at = q - (push.xy * view.zw + p * view.zw * push.z) * d;
    }
    vec3 c = texture(image, at).rgb;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    c = mix(vec3(l), c, grade.y) * grade.z;
    c *= mix(vec3(1.0), vec3(1.10, 1.0, 0.82), grade.x);
    vec2 s = (uv - spot) * vec2(1.25, 1.0);
    float pool = exp(-dot(s, s) * 2.2);
    c *= mix(1.0, (0.50 + 0.75 * pool) * flame(time), grade.w);
    color = vec4(c, 1.0);
}
