#version 430
// A table of sand under a low sun. H is the height, M holds water (r), the shadows of people who stand outside the picture (g), and where the sand was smoothed (b).
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D H; layout(binding=1) uniform sampler2D M;
uniform vec3 ro,R,U,F,sun,sunc,skyc,sandc; uniform vec2 fov,jit,res,S; uniform float t,sea,rip,haze,glint,wind;
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return vn(p)*.5+vn(p*2.03+7.)*.27+vn(p*4.1+3.)*.15+vn(p*8.3)*.08; }
vec2 mu(vec2 p){ return p/S+.5; }
float ripples(vec2 p){ float w=fbm(p*.45+vec2(wind*.02,0.)); vec2 q=p*mat2(.30,.954,-.954,.30); float s=q.x*8.5+w*13.+vn(p*1.7)*1.6; float r=pow(.5+.5*sin(s),1.6); return (r-.4)*.022*(.35+.9*vn(p*.8+4.)); }
float ht(vec2 p){ vec2 u=mu(p); float e=smoothstep(.5,.44,max(abs(u.x-.5),abs(u.y-.5))); float h=textureLod(H,clamp(u,.002,.998),0.).r*e; float b=textureLod(M,clamp(u,.002,.998),0.).b*e; if(sea>-8.) return mix(sea-.5,textureLod(H,clamp(u,.002,.998),0.).r,e)+(vn(p*46.)-.5)*.004; return h+ripples(p)*rip*(1.-b)+(vn(p*46.)-.5)*.004+(fbm(p*.32+9.)-.5)*.10*rip*(1.-b); }
void main(){
 vec2 q=(uv*2.-1.)+jit*2./res; vec3 d=normalize(F+R*q.x*fov.x+U*q.y*fov.y); float top=2.2,bot=-3.0; float t0=max((top-ro.y)/d.y,0.),t1=(bot-ro.y)/d.y; if(d.y>-.02){ o=vec4(skyc*.02,60.); return; }
 float a=t0,b=t1; float st=(t1-t0)/72.; float x=t0; for(int i=0;i<72;i++){ x+=st; vec3 p=ro+d*x; if(p.y<ht(p.xz)){ b=x; a=x-st; break; } } for(int i=0;i<7;i++){ float m=.5*(a+b); vec3 p=ro+d*m; if(p.y<ht(p.xz)) b=m; else a=m; }
 float T=b; vec3 p=ro+d*T; bool wet=false; vec4 m=textureLod(M,clamp(mu(p.xz),.002,.998),0.);
 if(sea>-8.&&p.y<sea){ T=(sea-ro.y)/d.y; p=ro+d*T; wet=true; m=textureLod(M,clamp(mu(p.xz),.002,.998),0.); }
 float e=max(.0065,T*.0008); float hc=ht(p.xz); vec3 n=normalize(vec3(ht(p.xz-vec2(e,0))-ht(p.xz+vec2(e,0)),2.*e,ht(p.xz-vec2(0,e))-ht(p.xz+vec2(0,e))));
 float big=textureLod(H,clamp(mu(p.xz),.002,.998),5.).r; float ao=clamp(1.-1.1*max(big-hc,0.),.35,1.)*clamp(1.+.25*(hc-big),.8,1.15);
 vec2 Ls=normalize(sun.xz); float tl=sun.y/length(sun.xz); float sh=1.,jt=h1(gl_FragCoord.xy+jit*91.); for(int i=0;i<52;i++){ float r=.016*pow(1.125,float(i)+jt); if(r>8.) break; float y=p.y+.004+tl*r; float k=ht(p.xz+Ls*r); sh=min(sh,clamp(.5+(y-k)/(r*.055+.006)*.5,0.,1.)); if(sh<=0.) break; }
 float ps=clamp(m.g,0.,1.); float lit=sh*(1.-.93*ps); vec3 col;
 float g=h1(floor(p.xz*230.)); float g2=h1(floor(p.xz*110.)+3.); vec3 alb=sandc*(.80+.24*fbm(p.xz*1.3)+.20*(g-.5)+.10*(g2-.5)); alb=mix(alb,alb*vec3(1.06,.95,.82),vn(p.xz*.6)); alb*=1.-.42*smoothstep(.04,.5,textureLod(M,clamp(mu(p.xz),.002,.998),3.).r); if(sea>-8.) alb*=mix(.55,1.,smoothstep(sea,sea+.10,hc));
 float nl=max(dot(n,sun),0.); col=alb*(sunc*pow(nl,.86)*lit+skyc*ao*(.45+.55*n.y)+sunc*.10*alb*(1.-lit)*ao);
 vec3 V=-d,hv=normalize(V+sun); vec2 cg=floor(p.xz*260.); vec3 gn=normalize(vec3(h1(cg)-.5,.55,h1(cg+17.)-.5)); col+=sunc*lit*glint*pow(max(dot(gn,hv),0.),150.)*step(.62,h1(cg+5.))*2.6;
 float wa=wet?1.:smoothstep(.45,.62,m.r); if(wa>0.){ vec2 wq=p.xz*3.1; float tt=t*.55; vec2 gw=vec2(vn(wq+vec2(tt,0.))-vn(wq+vec2(.12+tt,0.)),vn(wq+vec2(3.,tt))-vn(wq+vec2(3.,.12+tt)))+.5*vec2(vn(wq*2.7-tt)-vn(wq*2.7+vec2(.1,0.)-tt),vn(wq*2.7+9.+tt)-vn(wq*2.7+vec2(9.,9.1)+tt)); vec3 wn=normalize(vec3(gw.x*.55,1.,gw.y*.55)); float fr=.04+.96*pow(1.-max(dot(V,wn),0.),4.); float dep=wet?clamp((sea-hc)*2.2,0.,1.):.75; vec3 deep=mix(sandc*vec3(.30,.55,.52),vec3(.015,.075,.10),dep)*(skyc*1.3+sunc*.35*(1.-.6*ps)); vec3 rf=reflect(d,wn); vec3 w=mix(deep,skyc*2.2+sunc*.10,fr)+sunc*pow(max(dot(rf,sun),0.),70.)*1.6*(1.-ps); float foam=wet?smoothstep(.055,.0,abs(sea-hc-.02-.012*sin(t*1.3+vn(p.xz*4.)*6.)))*.35:0.; w+=foam*(sunc*.5+skyc)*.8; col=mix(col,w,wa); }
 { vec3 q3=ro+d*((.42-ro.y)/d.y); float th=textureLod(M,clamp(mu(q3.xz),.002,.998),0.).a; col=mix(col,sunc*.20+vec3(.10),.85*th); }      // a thread of sound in the air
 float r=length((p.xz-vec2(0.,-.4))*vec2(.74,.92)); col*=mix(1.,.10+.90*smoothstep(13.5,3.5,r),haze); o=vec4(col,T); }
