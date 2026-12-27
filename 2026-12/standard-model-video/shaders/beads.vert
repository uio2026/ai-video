#version 330
in vec3 at; in vec4 color; in float size;
uniform mat4 m; uniform float scale; uniform vec2 lens;   // focus distance, aperture
out vec4 ink; out float soft;
void main() {
    gl_Position = m * vec4(at, 1.);
    float w = max(gl_Position.w, .001), px = size * scale / w, blur = lens.y * abs(w - lens.x) / w;
    float wide = sqrt(px * px + blur * blur), show = max(wide, 1.6);
    gl_PointSize = min(show * 3., 900.);
    ink = vec4(color.rgb * color.a * (px * px) / (show * show), 1.);
    soft = clamp(blur / (wide + .001), 0., 1.);
    if (gl_Position.w < .03) gl_Position = vec4(9., 9., 9., 1.);
}
