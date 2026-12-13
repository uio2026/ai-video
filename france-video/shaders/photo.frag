#version 330
// A photograph with depth: walk from the nearest layer to the farthest and stop at
// the first surface the shifted camera would see.
in vec2 uv;
out vec4 color;
uniform sampler2D image, depth;
uniform vec4 view;    // centre and half size, in image coordinates
uniform vec3 push;    // sideways, vertical and forward camera travel
uniform vec3 grade;   // warmth, saturation, gain
const float FOCUS = .30;

vec2 layer(vec2 p, float d) {
    d -= FOCUS;
    return view.xy + (p - push.xy * d - view.xy) / (1. + push.z * d);
}

void main() {
    vec2 p = view.xy + (uv * 2. - 1.) * view.zw;
    float d = 1., before = 1., gap = 1.;
    vec2 q = layer(p, 1.);
    for (int i = 0; i <= 56; i++) {
        d = 1. - float(i) / 56.;
        q = layer(p, d);
        float now = d - texture(depth, q).r;
        if (now <= 0.) {
            q = layer(p, mix(d, before, now / min(now - gap, -1e-5)));
            break;
        }
        before = d;
        gap = now;
    }
    vec3 c = texture(image, q).rgb;
    c = mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, grade.y) * grade.z;
    c *= vec3(1. + grade.x, 1., 1. - grade.x);
    color = vec4(clamp(c, 0., 1.), 1.);
}
