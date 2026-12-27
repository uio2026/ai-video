float hash(vec2 p) {
    vec3 q = fract(vec3(p.xyx) * .1031);
    q += dot(q, q.yzx + 33.33);
    return fract((q.x + q.y) * q.z);
}
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3. - 2. * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y);
}
float fbm(vec2 p) {
    float s = 0., a = .5;
    for (int i = 0; i < 5; i++) { s += a * noise(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= .5; }
    return s;
}
// Gold leaf: squares laid edge over edge, each catching the light a little differently.
vec3 leaf(vec2 p, float light) {
    vec2 q = p * 9.5, i = floor(q), f = fract(q);
    float tone = hash(i) - .5;
    float lap = smoothstep(.035, 0., min(f.x, f.y));
    float grain = fbm(p * 46.) - .5;
    float cloud = fbm(p * 2.3 + 4.) - .5;
    vec3 c = vec3(.86, .655, .29) * (1. + tone * .10 + grain * .20 + cloud * .26 + lap * .09);
    float tilt = hash(i + 17.) * 2. - 1.;
    float glint = exp(-pow((light + tilt * .35) * 1.9, 2.));
    return c + vec3(1., .86, .52) * glint * (.13 + .12 * grain);
}
