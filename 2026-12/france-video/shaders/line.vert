#version 330
in vec3 at;         // screen position and distance across the line
out float across;
uniform vec2 page;
void main() {
    across = at.z;
    gl_Position = vec4(at.x / page.x * 2. - 1., 1. - at.y / page.y * 2., 0., 1.);
}
