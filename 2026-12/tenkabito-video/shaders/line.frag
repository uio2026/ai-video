#version 330
in vec2 way;
out vec4 color;
uniform float wide, alpha;
uniform vec3 ink;
void main() {
    float d = abs(way.x) * wide;
    float core = 1. - smoothstep(4.2, 5.6, d);
    float casing = 1. - smoothstep(7.4, 8.8, d);
    float dark = exp(-pow(d / 12., 2.)) * .42;
    vec4 c = vec4(0., 0., 0., dark);
    c = mix(c, vec4(.98, .93, .80, 1.), casing);
    c = mix(c, vec4(ink, 1.), core);
    color = vec4(c.rgb * c.a, c.a) * alpha;
}
