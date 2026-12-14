#version 330
// A photograph as a chamber plate: graded, edged and marked with fiducial crosses.
in vec2 uv; out vec4 color;
uniform sampler2D image; uniform vec4 view, box; uniform vec3 tint; uniform float alpha, mono, gain, feather, marks, time, invert, light;
#include common.glsl
void main() {
    vec2 p = view.xy + (uv - .5) * view.zw;
    vec3 c = texture(image, p).rgb; if (invert > 0.) c = 1. - c;
    float g = dot(c, vec3(.3, .59, .11));
    c = mix(c, vec3(g), mono); c = pow(c, vec3(2.)) * gain;
    c = mix(c, c * tint * 1.12, mono);
    vec2 px = uv * box.zw, e = min(px, box.zw - px);
    float edge = feather > 0. ? smoothstep(0., feather, e.x) * smoothstep(0., feather, e.y) : smoothstep(0., 1.5, min(e.x, e.y));
    c *= .96 + .08 * hash(px + floor(time * 12.));
    if (marks > 0.) {
        vec2 cellp = box.zw / vec2(4., 3.), k = abs(mod(px + cellp * .5, cellp) - cellp * .5);
        float cross_ = max(step(k.x, .8) * step(k.y, 9.), step(k.y, .8) * step(k.x, 9.));
        vec2 rim = step(vec2(30.), e); c += cross_ * rim.x * rim.y * marks * .55 * vec3(1., .95, .85);
    }
    color = vec4(c * edge * alpha, edge * alpha * (1. - light));
}
