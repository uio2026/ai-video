in vec3 light;
in vec2 co;
out vec4 frag;
void main(){
 float q=dot(co,co);
 frag=vec4(light*(exp(-q*5.)+.14*exp(-q*1.73)),1.);
}
