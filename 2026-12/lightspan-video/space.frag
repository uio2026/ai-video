#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D noiseTex;
uniform mat3 cam,anchor;
uniform vec3 planet,sun,eye;
uniform vec2 lens;
uniform float radius,time,gate,burst;
uniform int red,shot;
uniform mat4 vp;
const float PI=3.14159265;
float hash(vec2 p){
 vec3 h=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
 h+=dot(h,h.yzx+33.33);
 return fract((h.x+h.y)*h.z);
}
float n3d(vec3 p){
 vec3 a=floor(p),f=fract(p);
 f=f*f*(3.-2.*f);
 vec2 st=a.xy+f.xy+vec2(37,17)*a.z;
 vec2 m=textureLod(noiseTex,(st+.5)/256.,0.).rg;
 return mix(m.x,m.y,f.z);
}
float cloud(vec3 p){
 float a=.5,y=0.;
 for(int i=0;i<7;i++){
  y+=a*n3d(p);
  p=p*2.07+vec3(-1.27,8.3,17.91);
  a*=.51;
 }
 return y;
}
float stars(vec2 p,float r,float rate){
 vec2 i=floor(p);
 float h=hash(i);
 if(h<rate)return 0.;
 vec2 u=(fract(p)-.22-.56*vec2(hash(i+433.),hash(i-242.)))/r;
 return exp(-dot(u,u))*pow((h-rate)/(1.-rate),4.);
}
vec3 heaven(vec3 d){
 float a=length(d-sun);
 vec3 fixedRay=transpose(anchor)*d;
 vec2 p=fixedRay.xy/(1.-fixedRay.z)+anchor[2].xy*1.7;
 vec3 q=vec3(p,0.)*4.+vec3(8.7,11.,.4);
 float f=cloud(q);
 float n=cloud(1.7*q+f*2.8);
 float h=abs(p.y-.38*p.x-.45+f*.3);
 float t=exp(-3.1*h);
 vec3 mist=mix(vec3(.005,.046,.107),vec3(.172,.054,.032),smoothstep(.43,.62,f));
 vec3 c=vec3(.0013,.003,.009)+mist*pow(n*1.63,4.)*(t+.058);
 float pix=length(fwidth(p));
 float s=stars(p*84.,max(.043,pix*41.),.72)+stars(p*137.,max(.038,pix*69.),.41)*.36;
 float big=stars(p*27.,.022,.88);
 c+=mix(vec3(.57,.76,1),vec3(1,.7,.38),hash(floor(p*84.)))*(s*1.06+big*4.);
 c+=vec3(.22,.43,.85)*stars(p*27.,.071,.88)*.18;
 if(shot<16 && shot!=14)c+=vec3(1.,.56,.29)*(.0035/(a*a+.00038)+.14*exp(-a*5.)+36.*exp(-a*a*5200.));
 return c;
}
vec3 globe(vec3 d,vec3 bg){
 float ray=dot(d,planet);
 float h=radius*radius-1.+ray*ray;
 float limb=h/(radius*radius);
 vec3 lamp=normalize(sun-planet*.67);
 float facing=dot(normalize(d*ray-planet),lamp);
 vec3 fog=red==1?vec3(1.,.39,.115):vec3(.085,.48,1.15);
 vec3 rim=fog*(.13+pow(max(0.,facing),3.)*3.1)*exp(-abs(limb)*19.);
 if(h<0.||ray<0.)return bg+rim;
 vec3 n=(d*(ray-sqrt(h))-planet)/radius;
 float nl=dot(n,lamp);
 float lit=smoothstep(-.17,.6,nl);
 float mu=max(0.,-dot(d,n));
 vec3 q=n.yzx*3.8+vec3(7.,1.4,.4+time*.004);
 vec3 surface;
 if(red==0){
  float land=cloud(q*1.87);
  float w=cloud(q*4.);
  vec3 water=vec3(.012,.068,.13)+.38*vec3(1.,.73,.43)*pow(max(0.,dot(n,normalize(lamp-d))),80.);
  surface=mix(water,mix(vec3(.05,.112,.082),vec3(.32,.22,.15),w),smoothstep(.49,.52,land));
  float vapor=cloud(q*2.8+vec3(w,land,w)*1.48);
  float vapor2=cloud(q*21.+vapor*3.);
  float cover=smoothstep(.42,.72,vapor*.75+vapor2*.25);
  surface=mix(surface,vec3(.68,.8,1.)*(.34+vapor2),cover);
  surface*=vec3(1.,.87,.77)*max(0.,nl)*1.75+vec3(.004,.015,.036);
  float towns=pow(n3d(q*180.),6.)*smoothstep(.48,.61,land)*smoothstep(.4,.67,w);
  surface+=vec3(2.7,1.16,.33)*towns*(1.-lit)*(1.-cover);
 }else{
  float b=dot(n,normalize(vec3(.26,1.,.24)));
  float eddy=cloud(q*2.7);
  float swirl=cloud(q*6.+eddy*2.);
  float z=b+eddy*.038+swirl*.024;
  float stripe=cloud(vec3(z*24.,q.x*.3,3.6));
  float threads=cloud(vec3(z*170.,q.z,swirl));
  surface=mix(vec3(.23,.036,.024),vec3(1.04,.68,.35),smoothstep(.25,.75,stripe*.73+threads*.27));
  surface*=vec3(1.,.85,.78)*(max(0.,nl)*2.1+.022)*(.7+.62*swirl);
 }
 surface=mix(surface,fog*(.11+lit*.44),pow(1.-mu,3.));
 return surface+rim;
}
vec3 aperture(vec2 p){
 float r=length(p);
 vec2 u=p/max(.00001,r);
 vec2 a=vec2(cos(time*.64+4.*r),sin(time*.64+4.*r));
 vec2 b=vec2(dot(u,a),dot(u,vec2(-a.y,a.x)));
 vec3 q=vec3(b*4.2,r*6.-time*2.);
 float f=cloud(q);
 float m=cloud(vec3(b*14.+f*2.,r*8.-time*3.));
 float w=cloud(vec3(b*28.,r*29.-time*6.)+f*3.);
 float edge=r+(w-.5)*.057+(m-.5)*.08;
 float glow=exp(-abs(edge-.96)*27.);
 float spoke=pow(m*1.57,5.);
 vec3 c=mix(vec3(.003,.012,.14),vec3(.26,.008,.31),f)*spoke*(.19+.82*r);
 c+=vec3(.012,.21,.68)*(spoke*.25+w*.14)*pow(r,2.);
 c+=vec3(.16,1.25,2.1)*glow*(1.+3.*w);
 c+=vec3(.54,.28,.95)*pow(max(0.,sin(31.*edge-time*6.+m*4.)),12.)*w*.42;
 c+=vec3(.37,.94,1.43)*(.0029+burst*.155)/(.00034+r*r);
 c+=vec3(.48,.12,.83)*pow(max(0.,m*1.4),6.)*smoothstep(.1,.75,r)*.49;
 return c;
}
vec3 star(vec3 d,vec3 bg){
 float along=-dot(eye,d);
 vec3 edge=eye+d*along;
 float size=length(edge)/42.;
 if(along<0.)return bg;
 vec3 n=normalize(edge);
 float t=time*.094;
 float ray=cloud(n*13.+t);
 float wisps=cloud(n*59.+vec3(ray*2.,time*.21,size*3.));
 float halo=exp(-max(size-1.,0.)*(6.7-4.5*ray));
 vec3 corona=vec3(1.,.232,.028)*(pow(wisps*1.6,4.)*.53+.29)*halo;
 if(size>=1.)return bg+corona+vec3(1.6,.51,.068)*exp(-39.*(size-1.));
 vec3 p=edge-d*sqrt(42.*42.-dot(edge,edge));
 vec4 clip=vp*vec4(p,1.);
 gl_FragDepth=.5+.5*clip.z/clip.w;
 vec3 q=p*.104+vec3(.0,.0,t*.68);
 float eddy=cloud(q*1.8);
 float cells=cloud(q*6.6+eddy*3.3+vec3(.0,t,.0));
 float granules=cloud(q*37.+cells*6.2);
 float heat=smoothstep(.24,.76,.32*eddy+.43*cells+.25*granules);
 vec3 color=mix(vec3(.31,.012,.001),vec3(2.75,.82,.077),heat*heat);
 color+=vec3(2.6,1.5,.34)*pow(heat,8.)+vec3(.34,.056,.008)*(1.-size);
 return color+corona*.15+vec3(2.,.86,.15)*pow(size,23.);
}
void main(){
 vec3 d=normalize(cam*vec3((uv*2.-1.)*lens,-1.));
 gl_FragDepth=1.;
 vec3 c=shot>=16?star(d,heaven(d)*.64):globe(d,heaven(d));
 if(shot==14)c=vec3(.009,.063,.14)+heaven(d)*.84;
 if(gate>0.&&d.z<0.&&eye.z>0.){
  vec3 p=eye-d*(eye.z/d.z);
  float r=length(p.xy)/86.;
  if(r<1.05){
   vec4 clip=vp*vec4(p,1.);
   gl_FragDepth=.5+.5*clip.z/clip.w;
   c=mix(c,aperture(p.xy/86.),gate*(1.-smoothstep(.98,1.05,r)));
  }
 }
 frag=vec4(c,1.);
}
