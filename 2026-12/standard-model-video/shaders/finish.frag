#version 330
in vec2 uv; out vec4 color;
uniform sampler2D now, glow0, glow1, glow2; uniform float fade, time, low; uniform vec2 page;
#include common.glsl
void main() {
    vec2 p = vec2(uv.x, 1. - uv.y);
    vec3 c = texture(now, p).rgb;
    c += texture(glow0, p).rgb * .20 + texture(glow1, p).rgb * .16 + texture(glow2, p).rgb * .12;
    vec2 v = uv - .5;
    c *= 1. - dot(v, v) * .55;
    c *= 1. - low * .60 * smoothstep(.76, .97, uv.y);
    c *= fade;
    c = c * (1. + c * .10) / (1. + c * .72);               // shoulder
    c = pow(max(c, 0.), vec3(1. / 2.2));
    c += (hash(gl_FragCoord.xy + fract(time * 7.13) * 317.) - .5) * .016;
    color = vec4(c, 1.);
}
