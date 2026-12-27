#version 330
// Join two shots, then rain, sparks, smoke, lens and grain.
in vec2 uv;
out vec4 color;
uniform sampler2D now, last;
uniform vec2 page;
uniform float blend, nowTilt, lastTilt, fade, time, low;
uniform vec3 weather;   // rain, fire, smoke
#include common.glsl

vec3 take(sampler2D s, float tilt) {
    vec2 p = vec2(uv.x, 1. - uv.y);
    if (tilt <= 0.) return textureLod(s, p, 0.).rgb;
    float r = pow(clamp(abs(uv.y - .52) * 2.1 - .42, 0., 1.), 1.5) * tilt;
    vec3 sum = vec3(0.);
    for (int i = 0; i < 24; i++) {
        float a = float(i) * 2.39996, q = sqrt((float(i) + .5) / 24.);
        sum += textureLod(s, p + vec2(cos(a), sin(a) * 1.7778) * q * r * .0065, r * 2.).rgb;
    }
    return sum / 24.;
}
float streaks(vec2 p, float k) {
    p = vec2(p.x + p.y * .16, p.y) * vec2(90. * k, 3.2 * k);
    float col = floor(p.x);
    p.y -= time * (4.4 + hash(vec2(col, k)) * 1.8) * k;
    float h = hash(vec2(col, floor(p.y) + k * 31.));
    return step(.80, h) * smoothstep(.5, .1, abs(fract(p.x) - .5)) * smoothstep(0., .5, fract(p.y)) * smoothstep(1., .6, fract(p.y));
}
float sparks(vec2 p, float k) {
    p.y += time * (.10 + .05 * k);
    p.x += .03 * sin(p.y * 7. + time * .9 + k * 4.);
    vec2 q = p * (13. + 7. * k), i = floor(q), f = fract(q) - .5;
    vec2 at = vec2(hash(i + k), hash(i + k + 19.)) * .7 - .35;
    float on = step(.80, hash(i + 5. * k)) * (.5 + .5 * sin(time * (5. + 6. * hash(i)) + 40. * hash(i + 2.)));
    return on * exp(-dot(f - at, f - at) * 480.);
}
void main() {
    vec3 c = take(now, nowTilt);
    if (blend < 1.) c = mix(take(last, lastTilt), c, blend);
    vec2 p = vec2(uv.x * page.x / page.y, uv.y);
    if (weather.x > 0.) {
        float wet = streaks(p, 1.) * .5 + streaks(p + 3., 1.7) * .34 + streaks(p + 7., .6) * .6;
        c = mix(c, c * vec3(.62, .70, .80), weather.x * .7) + vec3(.62, .68, .74) * wet * .26 * weather.x;
    }
    if (weather.z > 0.) {
        float s = fbm(p * vec2(1.6, 2.6) + vec2(-time * .10, time * .05)) * fbm(p * 3.1 + vec2(time * .07, 2.));
        c = mix(c, vec3(.74, .70, .64), clamp(s * 2.3 - .30, 0., .72) * weather.z * smoothstep(0., .8, uv.y + .25));
    }
    if (weather.y > 0.) {
        float flick = .86 + .14 * noise(vec2(time * 5.3, 1.)) + .08 * noise(vec2(time * 13., 4.));
        float heat = fbm(vec2(p.x * 2.2, p.y * 1.7 + time * .55)) * smoothstep(.15, 1.1, uv.y);
        c *= mix(vec3(1.), vec3(1.10, .86, .68) * flick, weather.y * .7);
        c += vec3(1., .34, .07) * pow(heat, 2.) * .85 * weather.y * flick;
        float s = sparks(p, 1.) + sparks(p + 2.3, 2.) + sparks(p + 5.1, .5) * 1.4;
        c += vec3(1., .62, .22) * s * 1.5 * weather.y;
    }
    vec2 v = uv - .5;
    c *= 1. - dot(v, v) * .42;
    c *= 1. - smoothstep(.72, .93, uv.y) * .62 * low;
    c += (hash(gl_FragCoord.xy + fract(time) * 517.) - .5) * .013;
    color = vec4(c * fade, 1.);
}
