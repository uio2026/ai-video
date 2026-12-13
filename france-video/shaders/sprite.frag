#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform float alpha, glint;
void main() {
    vec4 c = texture(image, uv);
    // Light sliding once over the enamel.
    float band = uv.x + uv.y * .28 - glint;
    c.rgb += vec3(.95, .98, 1.) * exp(-band * band * 260.) * .34 * step(.93, c.a) * c.a;
    color = c * alpha;
}
