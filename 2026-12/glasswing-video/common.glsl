const float pi=3.14159265, tau=6.28318531;
uniform mat4 vp;
uniform vec3 eye,band;
uniform mat3 cam;
uniform vec2 lens;
uniform float t,beat,u,gold,shock,burst,pixel;
uniform int act;
float hash(float i){
 uint q=floatBitsToUint(i+101.9);
 q^=q>>16; q*=0x7feb352du; q^=q>>15; q*=0x846ca68bu; q^=q>>16;
 return float(q)/4294967296.;
}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
vec2 circle(float a){return vec2(cos(a),sin(a));}
vec3 glow(float k){
 vec3 a=mix(vec3(.68,.89,1.),vec3(1.,.83,.53),gold);
 vec3 b=mix(vec3(.075,.74,.99),vec3(1.,.49,.115),gold);
 vec3 c=vec3(.99,.56,.235);
 if(act==6){a=vec3(1.,.032,.14);b=vec3(.01,.98,.88);c=vec3(1.,.12,.018);}
 return k<.5?a:k<1.5?b:c;
}
vec2 axis(float z){
 float w=.21*z+t*1.56;
 vec2 bend=vec2(sin(w),cos(w*.78))-vec2(sin(t*1.56),cos(t*1.56*.78));
 return bend*(act==6?.42:act==4?1.12:1.63);
}
vec3 orbit(float a,float r,float z){return vec3(circle(a)*r,z);}
vec3 fly(vec3 p){
 p.xy=rot(.16*sin(2.*t))*p.xy;
 p.yz=rot(.17*sin(1.7*t))*p.yz;
 return p+vec3(.32*sin(t*1.9),.28*cos(t*2.37),.24*sin(2.1*t));
}
vec3 wing(float a,float r,float side,float pair){
 float l=pair<.5?1.0:.62;
 float width=pow(max(.001,sin(a*pi)),.64)*(pair<.5?1.03:1.35);
 float x=.037+3.05*a*l;
 float y=(pair<.5?.34+1.68*a:-.18-1.89*a)+width*r*(.65+.4*a)+.14*sin(a*5.);
 if(pair>.5)y-=.28*pow(a,8.);
 float fold=.54+.66*sin(t*4.8-.92*a+.18*pair)+.13*band.x;
 vec3 p=vec3(side*x*cos(fold),y,x*sin(fold)+.22*r*r*width);
 return fly(p);
}
vec3 knot(float q,float v){
 float k=q*3.+.64*t;
 float r=2.54+(.82+.28*band.y)*cos(k)+.24*v;
 vec3 p=orbit(q*2.+.242*t+v*.06,r,(.97+.18*band.x)*sin(k)+.32*v*cos(2.*q));
 p.yz=rot(t*.32)*p.yz;
 return p;
}
