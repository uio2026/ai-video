#version 330
in vec3 at; in vec4 color; in float along;
out vec4 vcolor; out float valong;
void main() { gl_Position = vec4(at, 1.); vcolor = color; valong = along; }
