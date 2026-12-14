#version 330
// Dissolve from one shot to the next before the glow is made.
out vec4 color; uniform sampler2D now, last; uniform float blend;
void main() {
    ivec2 p = ivec2(gl_FragCoord.xy);
    color = vec4(mix(texelFetch(last, p, 0).rgb, texelFetch(now, p, 0).rgb, blend), 1.);
}
