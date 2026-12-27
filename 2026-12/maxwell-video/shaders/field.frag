#version 330
// One field, drawn as flowing grain (line integral convolution) over the page.
// Positions are page pixels, y down. Sources:
//   0 point charge        a.xy place, a.z charge                 (falls as 1/r^2, like a slice of space)
//   1 line current        a.xy place, a.z current                (circles it, counter-clockwise when positive)
//   2 current sheet       a.xy, b.xy ends, a.z current per pixel (a magnet's side, or a coil)
//   3 charge sheet        a.xy, b.xy ends, a.z charge per pixel  (a capacitor plate)
//   4 whirl               a.xy place, a.z strength, b.x radius   (turns as a solid disc inside, as 1/r outside)
//   5 even field          b.xy vector
//   6 radiating dipole    a.xy place, a.z strength, b.x wavenumber, b.y phase, b.z axis angle
in vec2 uv;
out vec4 color;
uniform vec4 A[96];
uniform vec4 B[96];
uniform int kinds[96];
uniform int count;
uniform vec2 page;
uniform float phase, reach, grain, gain, knee, floor_, lo, hi;
uniform vec3 tint;
uniform sampler2D noise, mask;
uniform int masked;

vec2 conj(vec2 z) { return vec2(z.x, -z.y); }
vec2 cmul(vec2 a, vec2 b) { return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x); }
vec2 cdiv(vec2 a, vec2 b) { return cmul(a, conj(b)) / max(dot(b, b), 1e-9); }
vec2 clog(vec2 z) { return vec2(log(max(length(z), 1e-9)), atan(z.y, z.x)); }

float wave(vec2 q, float k, float ph) {
    float r = max(length(q), 6.0), s = q.x / r;
    float x = k * r - ph;
    return s * s * (cos(x) / (k * r) - sin(x));
}

vec2 field(vec2 p) {
    vec2 v = vec2(0.0);
    for (int i = 0; i < count; i++) {
        vec4 a = A[i], b = B[i];
        int k = kinds[i];
        vec2 r = p - a.xy;
        if (k == 0) {
            float d = length(r) + 1e-3;
            float soft = max(d, 9.0);
            v += a.z * r / (d * soft * soft) * 60000.0;
        } else if (k == 1) {
            float d2 = max(dot(r, r), 36.0);
            v += a.z * vec2(r.y, -r.x) / d2 * 240.0;
        } else if (k == 2 || k == 3) {
            vec2 u = normalize(b.xy - a.xy);
            vec2 f = cdiv(clog(cdiv(p - a.xy, p - b.xy + vec2(1e-4))), u);   // the sum of 1 / (z - z0) along the sheet
            vec2 c = conj(f);
            v += (k == 3 ? c : vec2(c.y, -c.x)) * a.z * 240.0;
        } else if (k == 4) {
            float d2 = dot(r, r), R2 = b.x * b.x;
            v += a.z * vec2(r.y, -r.x) / max(max(d2, R2), 1.0) * 240.0;
        } else if (k == 5) {
            v += b.xy;
        } else if (k == 6) {
            float c = cos(b.z), s = sin(b.z);
            mat2 m = mat2(c, -s, s, c);          // into the dipole's own frame, axis along y
            vec2 q = m * r;
            float h = 1.5;
            vec2 g = vec2(wave(q + vec2(h, 0), b.x, b.y) - wave(q - vec2(h, 0), b.x, b.y),
                          wave(q + vec2(0, h), b.x, b.y) - wave(q - vec2(0, h), b.x, b.y)) / (2.0 * h);
            g = vec2(-g.y, g.x) / max(abs(q.x), 14.0) / b.x;
            v += a.z * (transpose(m) * g) * 900.0;
        }
    }
    return v;
}

void main() {
    vec2 p = vec2(uv.x, 1.0 - uv.y) * page;
    vec2 v0 = field(p);
    float m = length(v0);
    float sum = 0.0, wsum = 0.0;
    for (int dir = -1; dir <= 1; dir += 2) {
        vec2 q = p;
        for (int i = 0; i < 18; i++) {
            float s = float(i) * reach / 18.0;
            float w = 0.5 + 0.5 * cos(3.14159 * s / reach);
            float ripple = 0.55 + 0.45 * cos(6.28318 * (float(dir) * s / (reach * 0.9) - phase));
            float n = texture(noise, q / (grain * vec2(textureSize(noise, 0)))).r;
            sum += n * w * ripple;
            wsum += w;
            vec2 f = field(q);
            q += float(dir) * normalize(f + vec2(1e-7)) * reach / 18.0;
        }
    }
    float lic = sum / wsum;                       // about 1 on average
    lic = smoothstep(lo, hi, lic);
    float strong = m / (m + knee);
    float k = masked == 1 ? texture(mask, vec2(uv.x, 1.0 - uv.y)).r : 1.0;
    vec3 c = tint * (lic * strong * gain + floor_ * strong) * k;
    color = vec4(c, 1.0);
}
