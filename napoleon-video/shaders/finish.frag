#version 330
// Joins two shots, adds weather, darkens the edges and lays film grain.
#include common.glsl
in vec2 uv;
out vec4 color;
uniform sampler2D now, last;
uniform float blend, fade, time, low, flash;
uniform vec4 weather;   // snow, embers, dust, smoke
uniform float rain;
uniform int join;       // 0 dissolve, 1 ink soaking through
vec3 air(vec3 c, vec2 p) {
    float shape = 1.7778;
    if (weather.w > 0.0) {
        vec2 q = p * vec2(shape, 1.0);
        float s = fbm(q * 2.2 + vec2(time * 0.10, time * 0.05) + fbm(q * 3.0 - time * 0.06) * 0.9);
        float body = smoothstep(0.42, 0.85, s) * weather.w * smoothstep(0.0, 0.5, p.y + 0.15);
        c = mix(c, vec3(0.52, 0.48, 0.43) * (0.7 + 0.5 * s), body * 0.62);
    }
    if (weather.z > 0.0) {
        for (int i = 0; i < 3; i++) {
            float k = float(i), z = 9.0 + k * 7.0;
            vec2 q = p * vec2(shape, 1.0) * z + vec2(time * (0.10 + 0.05 * k), time * 0.07 + 7.0 * k);
            vec2 id = floor(q), f = fract(q) - 0.5;
            vec2 o = vec2(hash(id + k), hash(id + 9.0 + k)) - 0.5;
            float tw = 0.5 + 0.5 * sin(time * (0.6 + hash(id)) + 40.0 * hash(id + 3.0));
            c += vec3(1.0, 0.84, 0.56) * smoothstep(0.055, 0.0, length(f - o * 0.8)) * step(0.72, hash(id + 5.0)) * tw * weather.z * 0.30;
        }
    }
    if (weather.y > 0.0) {
        for (int i = 0; i < 3; i++) {
            float k = float(i), z = 6.0 + k * 4.0;
            vec2 q = p * vec2(shape, 1.0) * z;
            q += vec2(sin(time * 0.7 + q.y * 0.9 + k) * 0.35 - time * 0.22, time * (0.75 + 0.3 * k));
            vec2 id = floor(q), f = fract(q) - 0.5;
            vec2 o = vec2(hash(id + k * 3.0), hash(id + 4.0)) - 0.5;
            float live = step(0.80, hash(id + 2.0)) * (0.5 + 0.5 * sin(time * 9.0 * hash(id + 1.0) + 20.0 * hash(id)));
            float r = length((f - o * 0.7) * vec2(1.0, 0.75));
            c += (vec3(1.0, 0.50, 0.14) * smoothstep(0.050, 0.0, r) * 1.6 + vec3(1.0, 0.30, 0.06) * exp(-r * 26.0) * 0.4) * live * weather.y;
        }
    }
    if (weather.x > 0.0) {
        for (int i = 0; i < 6; i++) {
            float k = float(i), z = 4.0 + k * 3.6;
            vec2 q = p * vec2(shape, 1.0) * z;
            q += vec2(-time * (0.9 - 0.07 * k) + sin(time * 0.5 + q.y * 0.6 + k) * 0.35, -time * (1.55 - 0.10 * k));
            vec2 id = floor(q), f = fract(q) - 0.5;
            vec2 o = vec2(hash(id + k * 7.0), hash(id + 11.0)) - 0.5;
            float r = length(f - o * 0.75);
            float blur = k < 1.5 ? 0.22 : 0.11;
            c = mix(c, vec3(0.90, 0.93, 0.98), smoothstep(blur, 0.0, r) * step(0.45, hash(id + 6.0)) * weather.x * (k < 1.5 ? 0.32 : 0.62));
        }
    }
    if (rain > 0.0) {
        for (int i = 0; i < 3; i++) {
            float k = float(i);
            vec2 q = vec2(p.x * shape * (34.0 + 22.0 * k) + p.y * 5.0, p.y * (2.2 + k) - time * (5.5 - k));
            float h = hash(vec2(floor(q.x), floor(q.y) + 31.0 * k));
            float s = smoothstep(0.16, 0.0, abs(fract(q.x) - 0.5)) * smoothstep(0.0, 0.5, fract(q.y)) * smoothstep(1.0, 0.8, fract(q.y));
            c += vec3(0.62, 0.68, 0.76) * s * step(0.80, h) * 0.20 * rain;
        }
    }
    return c;
}
void main() {
    vec2 up = vec2(uv.x, 1.0 - uv.y);
    vec3 a = texture(now, up).rgb;
    if (blend < 1.0) {
        vec3 b = texture(last, up).rgb;
        float m = blend;
        if (join == 1) {
            float n = fbm(uv * vec2(1.78, 1.0) * 5.0) * 0.75 + fbm(uv * vec2(1.78, 1.0) * 22.0) * 0.25;
            float e = blend * 1.35 - 0.18;
            m = smoothstep(n - 0.09, n + 0.09, e + 0.15);
            float edge = exp(-pow((n - e - 0.15) * 14.0, 2.0)) * (1.0 - blend) * 0.8;
            a = mix(b, a, m) * (1.0 - edge * 0.75);
        } else a = mix(b, a, m);
    }
    a = air(a, uv);
    a += vec3(1.0, 0.86, 0.66) * flash;
    vec2 v = (uv - 0.5) * vec2(1.06, 1.0);
    a *= 1.0 - 0.52 * smoothstep(0.30, 0.95, dot(v, v) * 2.1);
    a *= 1.0 - low * smoothstep(0.72, 1.0, uv.y) * 0.62;
    float g = hash(uv * vec2(1920.0, 1080.0) + fract(time) * 917.0) - 0.5;
    a += g * 0.026 * (0.4 + sqrt(max(dot(a, vec3(0.33)), 0.0)));
    color = vec4(clamp(a, 0.0, 1.0) * fade, 1.0);
}
