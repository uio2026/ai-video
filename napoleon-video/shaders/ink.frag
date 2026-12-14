#version 330
// Writing that runs on, and can be scraped away until the sheet gives.
#include common.glsl
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform vec4 box;
uniform vec3 ink;
uniform float alpha, write, scrape, hole, onpaper, seed, light;
uniform vec2 spot, page;
float torn(vec2 px, vec2 m) {  // the edge of the hole: a few long rips, then fibres
    float rip = noise(px * vec2(0.0065, 0.011) + seed) - 0.5 + 0.45 * (noise(px * vec2(0.021, 0.034) + seed * 2.0) - 0.5);
    return length(m * vec2(0.50, 1.75)) + rip * 0.60 + (noise(px * 0.11) - 0.5) * 0.035 + (noise(px * 0.4) - 0.5) * 0.012;
}
void main() {
    vec2 size = box.zw - box.xy, px = uv * size;
    float a = texture(image, uv).r;
    float pen = write * 1.12 - 0.06 - (uv.x + (uv.y - 0.5) * 0.10 * size.y / size.x);
    a *= smoothstep(-0.010, 0.012, pen);
    float wet = smoothstep(0.10, 0.0, pen) * step(0.0, pen);
    // strokes of the knife, slanting, coming in from the left
    vec2 r = mat2(0.985, -0.174, 0.174, 0.985) * px;
    float cut = fbm(vec2(r.x * 0.006 + seed, r.y * 0.16)) * 0.62 + noise(vec2(r.x * 0.02 + seed, r.y * 0.55)) * 0.38;
    float zone = smoothstep(0.0, 0.10, uv.x) * smoothstep(1.0, 0.90, uv.x) * smoothstep(0.06, 0.30, uv.y) * smoothstep(0.94, 0.70, uv.y);
    float front = scrape * 1.9 - uv.x * 0.75;
    float bare = smoothstep(cut - 0.10, cut + 0.10, front) * zone * step(0.001, scrape);
    float keep = 1.0 - bare * 0.84;
    vec3 c = ink * (1.0 - 0.25 * wet);
    vec2 s = (mix(box.xy, box.zw, uv) / page - spot) * vec2(1.35, 1.0);
    float pool = (0.16 + 1.02 * exp(-dot(s, s) * 1.9)) * light;
    float cover = a * keep * alpha;
    vec3 over = c * cover;
    if (onpaper > 0.5) {
        over *= 0.35 + 0.65 * pool;
        float fibre = noise(r * vec2(0.05, 0.9) + seed) * 0.7 + noise(px * 0.9) * 0.3;
        float rough = bare * (0.30 + 0.45 * fibre) * 0.55 * alpha;   // abraded, paler, ragged paper
        over = over * (1.0 - rough) + vec3(0.93, 0.84, 0.66) * pool * (0.78 + 0.34 * fibre) * rough;
        cover = cover + rough * (1.0 - cover);
        // the hole
        vec2 m = (uv - vec2(0.60, 0.50)) * vec2(size.x / size.y, 1.0);
        float f = torn(px, m);
        float open = hole * 0.40;
        float gap = smoothstep(open, open - 0.018, f) * step(0.001, hole);
        float lip = smoothstep(open + 0.075, open, f) * (1.0 - gap) * step(0.001, hole);
        vec2 toward = vec2(7.0, 9.0);
        vec2 m2 = ((px - toward) / size - vec2(0.60, 0.50)) * vec2(size.x / size.y, 1.0);
        float f2 = torn(px - toward, m2);
        float lit = smoothstep(open + 0.02, open - 0.05, f2);
        vec3 under = mix(vec3(0.050, 0.026, 0.014), vec3(0.50, 0.33, 0.17), lit) * pool;
        over = mix(over, vec3(0.98, 0.90, 0.74) * pool, lip * 0.75);
        cover = max(cover, lip * 0.75);
        over = mix(over, under, gap);
        cover = mix(cover, 1.0, gap);
    }
    color = vec4(over, cover);
}
