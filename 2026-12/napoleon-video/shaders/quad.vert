#version 330
in vec2 at;
uniform vec4 box;   // left, top, right, bottom in pixels
uniform vec2 page;
out vec2 uv;
void main() {
    uv = at;
    vec2 p = mix(box.xy, box.zw, at) / page;
    gl_Position = vec4(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0);
}
