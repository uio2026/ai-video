#version 430
// Paint dragged along the brush, then mixed: absorption and scattering of up to nine pigments in 36 kinds of light. Out: linear colour, thickness.
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D A; layout(binding=1) uniform sampler2D B; layout(binding=2) uniform sampler2D C; layout(binding=4) uniform sampler2D lit; uniform vec2 res; uniform float ks[324],st[9],band[108]; uniform float brush,wobble,dry,seed,tilt; uniform int ground;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float key(vec2 u){ vec3 a=textureLod(A,u,2.).rgb,b=textureLod(B,u,2.).rgb,c=textureLod(C,u,2.).rgb; return dot(a,vec3(.9,.13,.41))+dot(b,vec3(.27,.71,.55))+dot(c,vec3(.33,.62,.08)); }
void main(){ float z=res.y/1080.; vec2 px=vec2(uv.x,1.-uv.y)*1920.*vec2(1.,res.y/res.x); vec2 e=1./res; vec2 u=vec2(uv.x,1.-uv.y);
 vec2 wb=vec2(vn(px/38.+seed*7.3),vn(px/38.+seed*3.1+50.))-.5; wb+=.45*(vec2(vn(px/11.+seed*5.),vn(px/11.+90.+seed))-.5); u+=wb*wobble*2.*z*e;
 float d=5.*z; vec2 g=vec2(key(u+vec2(d,0)*e)-key(u-vec2(d,0)*e),key(u+vec2(0,d)*e)-key(u-vec2(0,d)*e)); float a0=tilt+1.3*(vn(px/210.+seed*.0)-.5); vec2 fl=vec2(cos(a0),sin(a0)); float gl=length(g); fl=normalize(mix(fl,vec2(-g.y,g.x)/(gl+1e-4)*sign(dot(vec2(-g.y,g.x),fl)+1e-4),smoothstep(.02,.12,gl)));
 float hair=0.,hw=0.; for(int i=-9;i<=9;i++){ float x=float(i)*(2.+brush*.55),w=1.-abs(float(i))/11.; vec2 v=px+fl*x+.35*x*x/90.*vec2(-fl.y,fl.x)*(vn(px/160.)-.5); hair+=w*(vn(v/2.1+3.)*.55+vn(v/5.2+17.)*.45); hw+=w; } hair=clamp((hair/hw-.5)*3.1+.5,0.,1.); float shift=(hair-.5)*brush*1.7;
 vec3 a=vec3(0),b=vec3(0),c=vec3(0); float W=0.; for(int i=-5;i<=5;i++){ float x=(float(i)/5.*brush+shift); vec2 v=u+fl*x*z*e; float w=1.-abs(float(i))/7.; a+=textureLod(A,v,.5).rgb*w; b+=textureLod(B,v,.5).rgb*w; c+=textureLod(C,v,.5).rgb*w; W+=w; } a/=W; b/=W; c/=W;
 float con[9]=float[9](a.r,a.g,a.b,b.r,b.g,b.b,c.r,c.g,c.b); float tot=0.; for(int i=0;i<9;i++){ con[i]=max(con[i]-.0016,0.)*st[i]; tot+=con[i]; } vec3 col=vec3(0); float thin=1.+dry*(hair-.5)*1.6;
 for(int k=0;k<36;k++){ float s=0.; for(int i=0;i<9;i++) s+=con[i]*ks[i*36+k]; s=s/max(tot,1e-4)*thin; float r=1.+s-sqrt(s*s+2.*s); col+=r*vec3(band[k*3],band[k*3+1],band[k*3+2]); }
 vec4 L=textureLod(lit,vec2(uv.x,1.-uv.y),0.); col=max(col,0.)*(1.-L.a)+pow(L.rgb,vec3(2.2))*L.a; o=vec4(col,(hair+.35*smoothstep(.02,.2,gl))*(1.-L.a)-L.a*9.); }
