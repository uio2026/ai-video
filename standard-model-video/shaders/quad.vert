#version 330
in vec2 at; out vec2 uv;
uniform vec4 box; uniform vec2 page; uniform float turn;
void main() {
    uv = at;
    vec2 c = box.xy + box.zw * .5, p = (at - .5) * box.zw;
    p = mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * p + c;
    gl_Position = vec4(p.x / page.x * 2. - 1., 1. - p.y / page.y * 2., 0., 1.);
}
