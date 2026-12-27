#version 330
in vec4 at;         // screen position, distance across and along the line
out vec2 way;
uniform vec2 page;
void main() {
    way = at.zw;
    gl_Position = vec4(at.x / page.x * 2. - 1., 1. - at.y / page.y * 2., 0., 1.);
}
