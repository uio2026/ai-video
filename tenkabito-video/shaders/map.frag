#version 330
// The painted relief map. Each province takes the colour of its ruler, spreading like ink.
in vec2 plate;
in float far;
out vec4 color;
uniform sampler2D image, province;
uniform vec4 tint[80];   // colour and how far the ink has spread
uniform float haze, time;
#include common.glsl

int who(vec2 p) { return int(textureLod(province, p, 0.).r * 255. + .5); }

void main() {
    vec2 size = vec2(textureSize(province, 0));
    vec3 c = texture(image, plate).rgb;
    float l = dot(c, vec3(.2126, .7152, .0722));
    vec2 p = plate * size;
    vec2 bend = (vec2(noise(p / 13.), noise(p / 13. + 40.)) - .5) * 5.;
    int me = who((p + bend) / size);
    vec4 t = tint[clamp(me, 0, 79)];
    if (me > 0) {
        float n = fbm(p / 170.) * .9 + .05;
        float a = smoothstep(n - .02, n + .10, t.a * 1.15);
        float wet = smoothstep(n - .02, n + .02, t.a * 1.15) - smoothstep(n + .04, n + .13, t.a * 1.15);
        vec3 ink = t.rgb * (.30 + .98 * l);
        c = mix(c, ink, a * .64);
        c *= 1. - wet * .30;
    }
    float w = max(1.6, length(fwidth(p)) * .9);
    float line = 0.;
    for (int i = 0; i < 4; i++) {
        vec2 o = (i < 2 ? vec2(1, 0) : vec2(0, 1)) * (i % 2 == 0 ? w : -w);
        line += float(who((p + bend + o) / size) != me && me > 0 && who((p + bend + o) / size) > 0);
    }
    c = mix(c, vec3(.13, .085, .055), min(line, 1.) * .50);
    vec2 e = smoothstep(0., .05, plate) * smoothstep(0., .05, 1. - plate);
    float f = 1. - exp(-pow(max(far / haze - .74, 0.), 1.5) * 1.3);
    f = max(f, 1. - e.x * e.y);
    color = vec4(mix(c * 1.05, vec3(.055, .105, .18), f), 1.);
}
