#version 330
in vec2 at;
out vec2 uv;
uniform vec4 box;   // left, top, right, bottom on a 1920 x 1080 page
uniform vec2 page;
void main() {
    uv = at;
    vec2 p = mix(box.xy, box.zw, at) / page;
    gl_Position = vec4(p.x * 2. - 1., 1. - p.y * 2., 0., 1.);
}
