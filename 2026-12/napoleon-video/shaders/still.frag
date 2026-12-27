#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform vec4 view;
uniform float gain, warm;
uniform float time;
void main() {
    vec3 c = texture(image, view.xy + (uv * 2.0 - 1.0) * view.zw).rgb;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    c = mix(vec3(l), c, 1.0 - 0.35 * warm) * mix(vec3(1.0), vec3(1.08, 0.98, 0.84), warm) * gain;
    color = vec4(c, 1.0);
}
