#version 330
// A painting in a gilded frame, with its shadow on the silk.
#include common.glsl
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform vec4 box, crop;    // crop: the part of the picture shown
uniform vec2 page, spot;
uniform float rim, pad, time, light, alpha;
void main() {
    vec2 size = box.zw - box.xy, px = uv * size;
    vec2 lo = vec2(pad), hi = size - pad;
    vec2 d2 = max(lo + vec2(10, 20) - px, px - hi - vec2(10, 20));
    float shadow = 0.62 * smoothstep(pad * 0.85, 0.0, length(max(d2, 0.0)));
    vec2 in1 = min(px - lo, hi - px);
    float d = min(in1.x, in1.y);
    vec2 s = (mix(box.xy, box.zw, uv) / page - spot) * vec2(1.5, 1.0);
    float pool = (0.20 + 1.10 * exp(-dot(s, s) * 2.2)) * flame(time) * light;
    vec4 c = vec4(0, 0, 0, shadow);
    if (d > 0.0) {
        if (d < rim) {
            float t = d / rim;
            vec2 side = in1.x < in1.y ? vec2(px.x < size.x * 0.5 ? -1.0 : 1.0, 0.0) : vec2(0.0, px.y < size.y * 0.5 ? -1.0 : 1.0);
            float slope = cos(t * 6.2832 * 1.5) * 0.9 + 0.35 * cos(t * 40.0);
            vec3 n = normalize(vec3(side * slope, 0.75));
            float l = max(dot(n, normalize(vec3(-0.45, -0.75, 0.62))), 0.0);
            float along = in1.x < in1.y ? px.y : px.x;
            float carve = t > 0.30 && t < 0.62 ? 0.5 + 0.5 * cos(along * 0.36) * cos((t - 0.46) * 18.0) : 0.5;
            float worn = fbm(px * 0.05);
            vec3 g = mix(vec3(0.30, 0.16, 0.045), vec3(1.0, 0.76, 0.34), pow(l, 1.4) * 0.95 + carve * 0.16 - worn * 0.14);
            g += vec3(1.0, 0.88, 0.6) * pow(l, 14.0) * 0.5;
            g *= 0.62 + 0.38 * smoothstep(0.0, 0.06, t) ;
            c = vec4(g * pool * 0.82, 1.0);
        } else {
            vec2 q = (px - lo - rim) / (hi - lo - 2.0 * rim);
            vec3 p = texture(image, mix(crop.xy, crop.zw, q)).rgb;
            float lip = min(1.0, 0.45 + (d - rim) / 18.0);
            c = vec4(p * lip * mix(1.0, pool * 0.95, 0.72), 1.0);
        }
    }
    color = c * alpha;
}
