in vec2 coord;
in vec3 glow;
uniform float weight;
out vec4 frag;
void main(){
    float taper=.56+.19*coord.x;
    frag=vec4(weight*glow*taper*exp(-sq(coord.y/taper)*2.5)*S(1.,.14,abs(coord.x)),0.);
}
