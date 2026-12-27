#version 330
// A picture filling the page, with lamplight moving over its gold. With a depth map the
// shifted camera stops at the first surface it would meet.
in vec2 uv;
out vec4 color;
uniform sampler2D image, depth;
uniform vec4 view;    // centre and half size, in image coordinates
uniform vec3 push;    // camera travel through the depth map; zero for a flat picture
uniform vec4 grade;   // warmth, saturation, gain, gold
uniform float time;
#include common.glsl
const float FOCUS = .30;

vec2 layer(vec2 p, float d) {
    d -= FOCUS;
    return view.xy + (p - push.xy * d - view.xy) / (1. + push.z * d);
}

void main() {
    vec2 p = view.xy + (uv * 2. - 1.) * view.zw, q = p;
    if (dot(push, push) > 0.) {
        float before = 1., gap = 1.;
        q = layer(p, 1.);
        for (int i = 0; i <= 56; i++) {
            float d = 1. - float(i) / 56.;
            q = layer(p, d);
            float now = d - texture(depth, q).r;
            if (now <= 0.) { q = layer(p, mix(d, before, now / min(now - gap, -1e-5))); break; }
            before = d; gap = now;
        }
    }
    vec3 c = texture(image, q).rgb;
    float l = dot(c, vec3(.2126, .7152, .0722));
    c = mix(vec3(l), c, grade.y) * grade.z;
    c *= vec3(1. + grade.x, 1., 1. - grade.x);
    if (grade.w > 0.) {
        float gold = smoothstep(.10, .26, c.r - c.b) * smoothstep(-.02, .06, c.g - c.b)
                   * (1. - smoothstep(.20, .34, c.r - c.g)) * smoothstep(.32, .55, l);
        vec2 g = q * vec2(view.z / view.w * 16. / 9. > 0. ? 1. : 1., 1.);
        vec2 cell = floor(q * vec2(textureSize(image, 0)) / 46.);
        float lamp = sin((q.x - view.x) / view.z * 1.4 + (q.y - view.y) / view.w * .5 - time * .55);
        float glint = exp(-pow((lamp + (hash(cell) - .5) * .30) * 1.6, 2.));
        c += gold * grade.w * vec3(1., .82, .46) * glint * (.10 + .10 * noise(q * vec2(textureSize(image, 0)) / 5.));
    }
    color = vec4(clamp(c, 0., 1.), 1.);
}
