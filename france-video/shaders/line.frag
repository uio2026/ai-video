#version 330
in float across;
out vec4 color;
uniform float wide;
void main() {
    float d = abs(across) * wide;
    float core = 1. - smoothstep(3.6, 4.8, d);
    float casing = 1. - smoothstep(6.6, 7.8, d);
    float dark = exp(-pow(d / 11., 2.)) * .42;
    vec4 c = vec4(0., 0., 0., dark);
    c = mix(c, vec4(1., .99, .96, 1.), casing);
    c = mix(c, vec4(.84, .13, .22, 1.), core);
    color = vec4(c.rgb * c.a, c.a);
}
