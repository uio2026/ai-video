#version 330
// A folding screen or hanging scroll by lamplight: lacquer or silk mount, painting and gold.
in vec2 uv;
in vec3 world, n;
out vec4 color;
uniform sampler2D image;
uniform vec4 mount;   // left, top, right, bottom margins in panel heights
uniform vec2 size;    // whole width and height
uniform vec3 eye, lamp, silk;
uniform float flip, scroll, time;
#include common.glsl

void main() {
    vec2 p = uv * size;
    vec2 a = mount.xy, b = size - mount.zw;
    vec2 q = (p - a) / (b - a);
    float edge = min(min(p.x, size.x - p.x), min(p.y, size.y - p.y));
    vec3 toLamp = lamp - world, v = normalize(eye - world), m = normalize(n);
    float far = length(toLamp);
    vec3 l = toLamp / far;
    float lit = max(dot(m, l), 0.) * 1.72 / (.55 + far * far * .42);
    float spec = pow(max(dot(m, normalize(l + v)), 0.), 26.);
    vec3 c;
    if (all(greaterThan(q, vec2(0.))) && all(lessThan(q, vec2(1.)))) {
        c = texture(image, q).rgb;
        c = pow(c, vec3(1.12));
        float gold = smoothstep(.12, .30, c.r - c.b) * (1. - smoothstep(.22, .36, c.r - c.g)) * smoothstep(.28, .5, c.g);
        float g = hash(floor(p * 26.));
        c = c * lit + gold * vec3(1., .80, .42) * spec * (.30 + .35 * g);
        vec2 e = min(q, 1. - q) * (b - a);
        c *= .72 + .28 * smoothstep(0., .012, min(e.x, e.y));
    } else if (scroll > .5) {
        float weave = .5 + .5 * sin(p.x * 620.) * sin(p.y * 620.);
        vec2 r = fract(p * vec2(11., 11.)) - .5;
        float flower = smoothstep(.20, .17, length(r) + .05 * cos(atan(r.y, r.x) * 5.));
        c = silk * (.80 + .12 * weave + .30 * flower) * lit;
        float strip = step(abs(p.x - a.x + .006), .004) + step(abs(p.x - b.x - .006), .004);
        c += strip * .06 * lit;
    } else {
        float lacquer = smoothstep(.034, .030, edge);
        float w = .5 + .5 * sin(p.x * 300.) * sin(p.y * 300.);
        c = mix(silk * (.75 + .35 * w), vec3(.035, .022, .020), lacquer) * lit + lacquer * vec3(.5, .42, .35) * spec * .4;
    }
    if (flip < 0.) c *= .26 * exp(world.y * 2.6);
    color = vec4(c, 1.);
}
