#version 330
// A field as a sheet. shape 0: waves, 1: round hill with a valley about it, 2: a well.
in vec2 at; uniform mat4 m; uniform float time, shape, calm, scale, dot_px, level; uniform vec4 packets[6]; uniform vec4 forms[6]; uniform vec2 lens; uniform vec3 low, high; uniform float alpha, extent;
out vec4 ink; out float soft;
#include common.glsl
float tall(vec2 p) {
    if (shape > 1.5) return -1.5 / sqrt(dot(p, p) * 1.6 + .35) + .25;
    if (shape > .5) { float r2 = dot(p, p) * .42; return (r2 * r2 - 2. * r2) * .85 + .0; }
    float h = calm * (.05 * sin(p.x * 1.3 + time * .9) * cos(p.y * 1.1 - time * .7) + .03 * sin(p.x * 2.9 - p.y * 2.1 + time * 1.7));
    for (int i = 0; i < 6; i++) {
        vec2 q = p - packets[i].xy; float r = length(q), a = packets[i].z;
        if (a == 0.) continue;
        h += forms[i].w > .5 ? a * cos(r * forms[i].x - time * 5. ) * exp(-pow((r - packets[i].w) * forms[i].z, 2.))
                             : a * cos(dot(q, vec2(forms[i].x, forms[i].y)) - packets[i].w) * exp(-dot(q, q) * forms[i].z);
    }
    return h + level;
}
void main() {
    float h = tall(at), e = .04;
    gl_Position = m * vec4(at.x, h, at.y, 1.);
    float w = max(gl_Position.w, .001), px = dot_px * scale / w, blur = lens.y * abs(w - lens.x) / w, wide = sqrt(px * px + blur * blur), show = max(wide, 1.5);
    float slope = length(vec2(tall(at + vec2(e, 0.)) - h, tall(at + vec2(0., e)) - h)) / e;
    float fade = smoothstep(extent, extent * .62, length(at));
    vec3 c = mix(low, high, clamp(abs(h - level) * (shape > .5 ? .35 : 2.3) + slope * .55, 0., 1.5));
    ink = vec4(c * alpha * fade * px * px / (show * show), 1.); soft = blur / (wide + .001);
    gl_PointSize = show * 3.;
    if (gl_Position.w < .03) gl_Position = vec4(9., 9., 9., 1.);
}
