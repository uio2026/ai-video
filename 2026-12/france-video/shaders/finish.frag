#version 330
// Join two shots, soften the map like a miniature, then add the final light.
in vec2 uv;
out vec4 color;
uniform sampler2D now, last;
uniform float blend, nowTilt, lastTilt, nowZoom, lastZoom, fade, time, captions;
uniform vec2 toward;  // where the outgoing map dives

vec3 take(sampler2D s, float tilt, float zoom, vec2 hub) {
    vec2 p = vec2(uv.x, 1. - uv.y);
    p = hub + (p - hub) / zoom;
    if (tilt <= 0.) return textureLod(s, p, 0.).rgb;
    float r = pow(clamp(abs(uv.y - .55) * 2.1 - .34, 0., 1.), 1.4) * tilt;
    vec3 sum = vec3(0.);
    for (int i = 0; i < 28; i++) {
        float a = float(i) * 2.39996, q = sqrt((float(i) + .5) / 28.);
        sum += textureLod(s, p + vec2(cos(a), sin(a) * 1.7778) * q * r * .0075, r * 2.).rgb;
    }
    return sum / 28.;
}

float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * .1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}

void main() {
    vec3 c = take(now, nowTilt, nowZoom, vec2(.5));
    if (blend < 1.) c = mix(take(last, lastTilt, lastZoom, toward), c, blend);
    vec2 v = uv - .5;
    c *= 1. - dot(v, v) * .36;
    float low = smoothstep(.70, 1., uv.y);
    c *= 1. - low * .50 * captions;
    c += (hash(gl_FragCoord.xy + fract(time) * 517.) - .5) * .012;
    color = vec4(c * fade, 1.);
}
