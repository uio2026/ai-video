#version 430
// What the paint lies on, and a lamp from the side. Light only makes things lighter or darker; it brings no colour of its own.
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D P; uniform vec2 res; uniform float relief,torch,time,craq,seed; uniform vec3 light; uniform int ground;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
float cell(vec2 p){ vec2 i=floor(p),f=fract(p); float a=9.,b=9.; for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){ vec2 g=vec2(x,y); vec2 c=g+vec2(h(i+g),h(i+g+37.))-f; float d=dot(c,c); if(d<a){ b=a; a=d; } else b=min(b,d); } return sqrt(b)-sqrt(a); }
float H(vec2 p){ if(ground==0) return fbm(p/260.)*34.+fbm(p/60.+9.)*9.+vn(p/7.)*1.1+vn(p/3.)*.6; if(ground==1) return fbm(p/190.)*9.+fbm(p/24.)*3.+vn(p/3.)*.7; if(ground==2) return fbm(p/300.)*2.; if(ground==3) return fbm(p*vec2(1.,.25)/22.)*4.+vn(p*vec2(.12,1.)/3.)*1.3; if(ground==4){ vec2 q=p/5.2; return (sin(q.x*3.1416)*sin(q.y*3.1416)*.5+.5*sin(q.x*1.5708+floor(q.y)*3.1416)*.6)*1.25+vn(p/9.)*.8; } if(ground==5) return vn(vec2(p.x/260.,p.y/5.+3.*vn(p/300.)))*1.5+vn(p/3.)*.5; return vn(p/4.)*.8+vn(p/2.)*.5; }
void main(){ vec2 p=vec2(uv.x,1.-uv.y)*1920.*vec2(1.,res.y/res.x); vec4 c=textureLod(P,uv,0.); vec2 e=1./res; float t0=c.a; if(t0<-1.){ o=vec4(c.rgb,1.); return; }
 float gx=(max(textureLod(P,uv+vec2(e.x,0),0.).a,-.5)-max(textureLod(P,uv-vec2(e.x,0),0.).a,-.5)),gy=(max(textureLod(P,uv-vec2(0,e.y),0.).a,-.5)-max(textureLod(P,uv+vec2(0,e.y),0.).a,-.5)); float k=1.4; vec2 g=vec2(H(p+vec2(k,0))-H(p-vec2(k,0)),H(p+vec2(0,k))-H(p-vec2(0,k)))/(2.*k)*(ground==0?.62:1.)+vec2(gx,gy)*1.5;
 float cr=0.; if(craq>0.){ float d=cell(p/34.+.3*vec2(vn(p/9.),vn(p/9.+4.))); cr=smoothstep(.055,.0,d)*craq; }
 vec3 n=normalize(vec3(-g*relief*.8,1.)); vec3 l=normalize(vec3(-light.x,-light.y,light.z)); if(torch>0.){ vec2 q=(p-vec2(420.+22.*sin(time*2.1),380.))/1250.; l=normalize(vec3(-q*1.3,.8)); } float s=dot(n,l)/l.z; s=1.+(s-1.)*1.; float spec=0.; if(ground==2||ground==4) spec=pow(max(dot(reflect(-l,n),vec3(0,0,1)),0.),40.)*.05;
 float f=1.; if(torch>0.){ float r=length((p-vec2(900.,470.))*vec2(1.,1.15))/1150.; float fl=.93+.07*(vn(vec2(time*5.,1.))*2.-1.)+.04*(vn(vec2(time*13.,4.))*2.-1.); f=mix(1.,clamp(1.32-r*r*1.35,.06,1.3)*fl,torch); }
 c.rgb*=clamp(s,.25,1.6)*f*(1.-.55*cr); c.rgb+=spec*dot(c.rgb,vec3(.3,.6,.1)); o=vec4(c.rgb,1.); }
