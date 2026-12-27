in vec2 uv;
out vec4 frag;
uniform sampler2D randoms;
float noise3d(vec3 v){
 vec3 i=floor(v),f=fract(v);f=f*f*(3.-2.*f);
 vec2 m=textureLod(randoms,(i.xy+vec2(37.,17.)*i.z+f.xy+.5)/256.,0.).rg;
 return mix(m.x,m.y,f.z);
}
float fbm(vec3 p){
 float a=.51,y=0.;
 for(int i=0;i<6;i++){
 y+=a*noise3d(p);a*=.501;p=p*2.07+vec3(17.,9.,-11.);
 }
 return y;
}
void main(){
 vec2 x=(uv*2.-1.)*lens;
 vec3 d=normalize(cam*vec3(x,-1.));
 vec3 q=d*3.3+vec3(17.,8.,.031*t);
 float a=fbm(q);
 float n=fbm(q*1.65+a*2.5);
 vec3 c=mix(vec3(.0016,.003,.009),vec3(.013,.006,.008),gold);
 vec3 cloud=mix(vec3(.029,.048,.11),vec3(.067,.025,.11),a);
 cloud=mix(cloud,vec3(.18,.088,.045),gold);
 if(act==6)cloud*=vec3(.95,.1,.16);
 c+=pow(n*1.35,4.)*cloud*(.14+gold*.82);
 float r=length(x);
 if(act==2||act==4||act==6){
  float a=atan(x.y,x.x);
  c+=glow(0.)*(.019+.17*pow(.5+.5*sin(66.*a+t*2.+sin(45.*a)),9.))*exp(-r*5.);
 }
 c+=glow(0.)*(.004+shock*.002)*(.78+.19*sin(t))/(r*r+.009);
 frag=vec4(c,1.);
}
