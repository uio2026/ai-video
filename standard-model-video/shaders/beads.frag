#version 330
in vec4 ink; in float soft; out vec4 color;
void main() {
    float r = length(gl_PointCoord * 2. - 1.) * 3.;
    float core = exp(-r * r * 1.5), disc = smoothstep(1.5, 1.1, r) * .5;
    color = vec4(ink.rgb * mix(core, disc, soft), 0.);
}
