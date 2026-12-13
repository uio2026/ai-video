#version 330
in vec2 at;
uniform mat4 camera;
uniform sampler2D height;
uniform float rise, aspect;
out vec2 plate;
out float far;
void main() {
    plate = at;
    gl_Position = camera * vec4(at.x * aspect, -at.y, texture(height, at).r * rise, 1.);
    far = gl_Position.w;
}
