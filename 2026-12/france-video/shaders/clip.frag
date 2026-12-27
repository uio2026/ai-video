#version 330
in vec2 uv;
out vec4 color;
uniform sampler2D image;
uniform vec2 size;
uniform vec3 grade;
void main() {
    vec2 p = .5 + (uv - .5) * size;
    vec3 c = texture(image, p).rgb;
    // A touch of sharpening for compressed footage.
    vec2 e = .9 / vec2(textureSize(image, 0));
    vec3 soft = (texture(image, p + e).rgb + texture(image, p - e).rgb
               + texture(image, p + e * vec2(1, -1)).rgb + texture(image, p + e * vec2(-1, 1)).rgb) / 4.;
    c += (c - soft) * .35;
    c = mix(vec3(dot(c, vec3(.2126, .7152, .0722))), c, grade.y) * grade.z;
    float light = dot(c, vec3(.333));
    c *= vec3(1. + grade.x * (.4 + light), 1. + grade.x * .3 * light, 1. - grade.x * (.4 + light));
    color = vec4(clamp(c, 0., 1.), 1.);
}
