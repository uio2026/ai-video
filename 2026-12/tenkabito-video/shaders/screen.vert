#version 330
in vec3 at;
in vec2 tex;
in vec3 normal;
uniform mat4 camera;
uniform float flip;   // -1 draws the reflection in the floor
out vec2 uv;
out vec3 world, n;
void main() {
    vec3 p = at;
    p.y *= flip;
    uv = tex;
    world = p;
    n = vec3(normal.x, normal.y * flip, normal.z);
    gl_Position = camera * vec4(p, 1.);
}
