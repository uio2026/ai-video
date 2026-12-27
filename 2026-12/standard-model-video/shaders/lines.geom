#version 330
layout(lines) in; layout(triangle_strip, max_vertices = 4) out;
in vec4 vcolor[]; in float valong[];
uniform mat4 m; uniform vec2 page; uniform float width, scale; uniform vec2 lens;
out vec4 ink; out float across, along; out float half_px;
void main() {
    vec4 a = m * gl_in[0].gl_Position, b = m * gl_in[1].gl_Position;
    if (a.w < .03 && b.w < .03) return;
    if (a.w < .03) a = mix(a, b, (.03 - a.w) / (b.w - a.w));
    if (b.w < .03) b = mix(b, a, (.03 - b.w) / (a.w - b.w));
    vec2 p = a.xy / a.w * page * .5, q = b.xy / b.w * page * .5, d = q - p;
    float l = length(d); d = l > 1e-5 ? d / l : vec2(1, 0);
    vec2 n = vec2(-d.y, d.x);
    for (int i = 0; i < 2; i++) {
        vec4 e = i == 0 ? a : b; vec2 c = i == 0 ? p : q;
        float px = max(width * scale / e.w, 0.), blur = lens.y * abs(e.w - lens.x) / e.w;
        float wide = sqrt(px * px + blur * blur), show = max(wide, 1.1), h = show * 1.6;
        for (int k = -1; k <= 1; k += 2) {
            gl_Position = vec4((c + n * h * float(k)) / page * 2., 0., 1.);
            ink = vcolor[i] * vec4(vec3(px / show), 1.); across = float(k) * 1.6; along = valong[i]; half_px = show;
            EmitVertex();
        }
    }
    EndPrimitive();
}
