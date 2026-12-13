#version 330
in vec2 plate;
in float far;
out vec4 color;
uniform sampler2D image;
uniform float haze;
void main() {
    vec3 c = texture(image, plate).rgb;
    vec2 e = smoothstep(0., .05, plate) * smoothstep(0., .05, 1. - plate);
    vec3 air = vec3(.80, .88, .92);
    float f = 1. - exp(-pow(max(far / haze - .72, 0.), 1.5) * 1.5);
    f = max(f, 1. - e.x * e.y);
    color = vec4(mix(c * 1.04, air, f), 1.);
}
