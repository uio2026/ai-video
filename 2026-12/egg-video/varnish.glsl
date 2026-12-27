#version 430
// Bristles, canvas, a few cracks and old varnish. What is written on the picture goes on last.
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D I; layout(binding=1) uniform sampler2D T; uniform vec2 res; uniform float fade,crack;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
float L(vec2 u,float l){ return dot(textureLod(I,u,l).rgb,vec3(.3,.59,.11)); }
float bristle(vec2 p,vec2 f){ float s=0.; for(int i=-5;i<=5;i++){ vec2 q=p+f*float(i)*2.6; s+=vn(q/2.1)*.6+vn(q/5.+7.)*.4; } return s/11.; }
void main(){ vec2 e=1./res,p=uv*vec2(1920.,1920.*res.y/res.x); vec3 c=textureLod(I,uv,0.).rgb; float d=5.; vec2 g=vec2(L(uv+vec2(d,0)*e,2.)-L(uv-vec2(d,0)*e,2.),L(uv+vec2(0,d)*e,2.)-L(uv-vec2(0,d)*e,2.)); float gl=length(g); float a=.5+2.2*(vn(p/210.)-.5); vec2 f=vec2(cos(a),sin(a)); vec2 tg=vec2(-g.y,g.x)/(gl+1e-4); f=normalize(mix(f,tg*sign(dot(tg,f)+1e-4),smoothstep(.015,.07,gl)));
 float b=bristle(p,f),bx=bristle(p+vec2(1.3,-1.3),f); float relief=(b-bx); c*=1.+(b-.5)*.34; c+=relief*(.20*c+.012); vec2 cv=p/3.9; float wv=sin(cv.x*3.14159)*sin(cv.y*3.14159); c*=1.+.022*wv;
 vec2 q=p/74.+.35*vec2(vn(p/60.),vn(p/60.+40.)); vec2 i0=floor(q),fr=fract(q); float d1=9.,d2=9.; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 k=vec2(x,y); vec2 r=k+vec2(h(i0+k),h(i0+k+57.))-fr; float z=dot(r,r); if(z<d1){ d2=d1; d1=z; } else if(z<d2) d2=z; } float ck=smoothstep(.020,.0,sqrt(d2)-sqrt(d1))*smoothstep(.45,.8,vn(p/260.+3.)); c*=1.-.15*crack*ck; vec2 v=uv-.5; c*=1.-.55*dot(v,v); c*=vec3(1.035,1.,.93); vec4 tx=texture(T,vec2(uv.x,1.-uv.y)); float bt=.90+.24*(b-.5)*2.; c=c*(1.-tx.a)+tx.rgb*bt; c*=fade; c+=(h(gl_FragCoord.xy)-.5)/255.; o=vec4(c,1.); }
