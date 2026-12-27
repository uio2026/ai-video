#version 330
// Gold clouds of the folding screens. They frame a scene, and close over it between chapters.
in vec2 uv;
out vec4 color;
uniform vec2 page;
uniform float cover, rim, time, seed, dim;
#include common.glsl

float bar(vec2 p, float x, float side, float y, float r) {
    // A bank with a round end at x, running off the page on one side.
    vec2 d = vec2(max((p.x - x) * -side, 0.), p.y - y);
    return length(d) - r;
}
float join(float a, float b, float k) {
    float h = max(k - abs(a - b), 0.) / k;
    return min(a, b) - h * h * k * .25;
}
float field(vec2 p, float wide) {
    float s = 9.;
    for (int i = 0; i < 11; i++) {
        float k = float(i), y = -.02 + k * .102;
        float a = hash(vec2(k, seed)), b = hash(vec2(k, seed + 9.)), r = .066 + .016 * hash(vec2(k, seed + 3.));
        float edge = smoothstep(.36, .50, .5 - y) * rim;   // only along the top, clear of the captions
        float drift = sin(time * .16 + a * 40.) * .014;
        float reach = pow(cover, mix(.55, 2.6, a)) * wide * 1.02 - .16;
        float other = max(edge * (.20 + .70 * b) - .16 * (1. - edge), pow(cover, mix(.55, 2.6, b)) * wide * 1.02 - .16);
        s = join(s, bar(p, reach + drift, -1., y + .010 * sin(k * 7.), r), .016);
        s = join(s, bar(p, wide - other - drift, 1., y + .045 + .010 * cos(k * 5.), r), .016);
    }
    return s;
}
void main() {
    float wide = page.x / page.y;
    vec2 p = vec2(uv.x * wide, uv.y);
    float d = field(p, wide), e = .0016;
    float under = field(p - vec2(.006, .013), wide);
    float shade = smoothstep(.016, -.016, under) * .55;
    float body = smoothstep(.0011, -.0011, d);
    vec2 g = vec2(field(p + vec2(e, 0.), wide) - d, field(p + vec2(0., e), wide) - d) / e;
    float ridge = exp(-pow((d + .0085) / .0042, 2.)) * smoothstep(.2, .7, length(g));
    float slope = dot(normalize(g + 1e-5), normalize(vec2(-.6, -.8)));
    float light = sin(p.x * 1.6 - p.y * .9 + time * .35 + seed) * 1.2;
    vec3 c = leaf(p + seed * .37, light);
    c *= 1. + ridge * slope * sign(d + .0085) * -.34;
    c *= .93 + .10 * smoothstep(-.09, 0., d);
    c = mix(c, vec3(.42, .25, .09), smoothstep(-.0042, -.0012, d) * .65);
    c *= dim;
    float a = max(body, shade);
    color = vec4(c * body, a);
}
