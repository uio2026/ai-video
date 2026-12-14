#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform float alpha;
uniform vec2 wipe;   // how far down the column has been written, and 1 to use it
uniform vec2 turn;   // columns, right to left, when writing
void main() {
    vec4 c = texture(image, uv);
    float a = alpha;
    if (wipe.y > .5) {
        float at = floor((1. - uv.x) * turn.x) + uv.y;
        a *= smoothstep(0., .06, wipe.x * (turn.x + .06) - at);
    }
    color = c * a;
}
