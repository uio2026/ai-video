in vec2 uv;
out vec4 frag;
uniform sampler2D image,blur,depthMap;
uniform float focus,aperture,flash,fade;
vec3 film(vec3 x){
 return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);
}
void main(){
 vec2 p=uv-.5,st=uv;
 float a=dot(p,p);
 float shift=.0019;
 if(act==6){
    float g=step(.67,hash(floor(beat*4.)))*shock;
    st.x+=(hash(floor(st.y*17.)+floor(beat*12.))-.5)*g*.064;
    shift+=g*.047;
 }
 float z=.025/(1.000025-texture(depthMap,st).r);
 float coc=min(4.,abs(1./z-1./focus)*aperture);
 vec2 d=p*a*shift;
 vec3 c=vec3(textureLod(image,st+d,coc).r,textureLod(image,st,coc).g,textureLod(image,st-d,coc).b);
 vec3 halo=vec3(0.),ray=vec3(0.);
 for(int i=1;i<=7;i++)halo+=textureLod(blur,st,float(i)).rgb*(.083+.007*float(i));
 for(int i=-12;i<=12;i++){
    float k=float(i);ray+=textureLod(blur,st+vec2(.00131*k*abs(k),0.),2.1+.11*abs(k)).rgb;
 }
 c+=halo*.89+ray*.007;
 float beam=exp(-abs(p.y)*228.-abs(p.x)*4.);
 c+=glow(0.)*(.014+.085*shock)*beam;
 c*=.69*(1.-1.17*a);
 c+=glow(0.)*flash;
 c=pow(film(c),vec3(.4545));
 float n=fract(52.982*fract(dot(gl_FragCoord.xy+t*89.,vec2(.06711056,.00583715))));
 c+=(n-.5)*.021;
 frag=vec4(c*fade,1.);
}
