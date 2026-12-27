#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform float alpha;
void main() { color = texture(image, uv) * alpha; }
