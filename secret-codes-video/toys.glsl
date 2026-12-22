// A stop-motion set: a list of simple solids, ray-marched. Each ray first picks the few solids it can meet.
in vec2 uv; layout(location=0) out vec4 col; layout(location=1) out float dep;
struct P{ vec4 a,m0,m1,m2,c,e; }; layout(std430,binding=0) readonly buffer B_{ P p[]; };
uniform int n; uniform vec3 cam,right,up,fwd; uniform float fov,T,seed; uniform vec2 jit,res; uniform vec3 lamp,lampC,winC,amb,moon; uniform float ride,fogd; uniform vec3 fogc; uniform sampler2DArray tex;
int act[40]; int na=0;
float hash(vec2 q){ vec3 v=fract(vec3(q.xyx)*.1031); v+=dot(v,v.yzx+33.33); return fract((v.x+v.y)*v.z); }
float h3(vec3 q){ q=fract(q*.1031); q+=dot(q,q.zyx+31.32); return fract((q.x+q.y)*q.z); }
float noi(vec3 q){ vec3 i=floor(q),f=fract(q); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
void pick(vec3 ro,vec3 rd,float tm){ na=0; for(int i=0;i<n;i++){ vec3 v=ro-p[i].a.xyz; float b=p[i].e.w,k=dot(v,rd),d=dot(v,v)-k*k; if(d<b*b&&-k+b>0.&&-k-b<tm&&na<40) act[na++]=i; } }
void near(vec3 q,float r){ na=0; for(int i=0;i<n;i++){ vec3 v=q-p[i].a.xyz; float b=p[i].e.w+r; if(dot(v,v)<b*b&&na<40) act[na++]=i; } }
float rbox(vec3 q,vec3 b,float r){ vec3 d=abs(q)-b+r; return length(max(d,0.))+min(max(d.x,max(d.y,d.z)),0.)-r; }
float cyl(vec3 q,float r,float h){ vec2 d=abs(vec2(length(q.xz),q.y))-vec2(r,h); return min(max(d.x,d.y),0.)+length(max(d,0.)); }
float cone(vec3 p,float h,float r1,float r2){ vec2 q=vec2(length(p.xz),p.y),k1=vec2(r2,h),k2=vec2(r2-r1,2.*h),ca=vec2(q.x-min(q.x,(q.y<0.)?r1:r2),abs(q.y)-h),cb=q-k1+k2*clamp(dot(k1-q,k2)/dot(k2,k2),0.,1.); return ((cb.x<0.&&ca.y<0.)?-1.:1.)*sqrt(min(dot(ca,ca),dot(cb,cb))); }
vec3 loc(int i,vec3 w){ vec3 v=w-p[i].a.xyz; return vec3(dot(v,p[i].m0.xyz),dot(v,p[i].m1.xyz),dot(v,p[i].m2.xyz)); }
float one(int i,vec3 w){ vec3 q=loc(i,w); vec3 s=vec3(p[i].m0.w,p[i].m1.w,p[i].m2.w); float r=p[i].e.z; int k=int(p[i].a.w+.5);
  if(k==0) return rbox(q,s,r);
  if(k==1) return cone(q,s.y-r,max(s.x-r,.0005),max(s.z-r,.0005))-r;
  if(k==2){ float a=length(q/s),b=length(q/(s*s)); return a*(a-1.)/max(b,1e-4); }
  if(k==3){ float a=q.y>0.?length(vec2(length(q.xy)-s.x,q.z)):length(vec2(abs(q.x)-s.x,length(vec2(max(-q.y-s.y,0.),q.z)))); return a-s.z; }
  if(k==4){ q.y-=clamp(q.y,-s.y,s.y); return length(q)-s.x; }
  if(k==5){ float t=clamp(q.y/s.y,0.,1.),R=s.x+(s.z-s.x)*(t*t*t*.8+t*.2); float d=abs(length(q.xz)-R)-r; float cy=max(-q.y,q.y-s.y); return max(d*.55,cy); }
  if(k==6){ float o=cyl(q,s.x-r,s.y-r)-r; float c=cyl(q-vec3(0,s.y+.001-s.z*.5,0),s.x-.035*s.x-.012,s.z*.5); return max(o,-c); }
  return length(vec2(length(q.xz)-s.x,q.y))-s.z; }
vec2 map(vec3 w){ vec2 b=vec2(1e3,-1.); for(int j=0;j<na;j++){ float d=one(act[j],w); if(d<b.x) b=vec2(d,float(act[j])); } return b; }
vec3 nor(vec3 w,float e){ vec2 h=vec2(e,-e); return normalize(h.xyy*map(w+h.xyy).x+h.yyx*map(w+h.yyx).x+h.yxy*map(w+h.yxy).x+h.xxx*map(w+h.xxx).x); }
float shad(vec3 o,vec3 to,float k){ vec3 d=to-o; float L=length(d); d/=L; pick(o,d,L); float s=1.,t=.012; for(int i=0;i<34;i++){ if(t>L-.12) break; float h=map(o+d*t).x; s=min(s,k*h/t); if(s<.01) return 0.; t+=clamp(h,.008,.35); } return s*s*(3.-2.*s); }
// the country at night, going by
vec3 night(vec2 q){ float x=q.x*1.3+ride; vec3 c=mix(vec3(.020,.032,.075),vec3(.060,.075,.14),smoothstep(.75,-.1,q.y)); float hl=.10+.13*noi(vec3(x*.28,1.,0.))+.05*noi(vec3(x*.9,4.,0.)); vec2 st=vec2(x*.05,q.y)*42.; if(q.y>hl&&hash(floor(st))>.985) c+=.55*smoothstep(.3,.0,length(fract(st)-.5)); c+=vec3(.75,.72,.6)*smoothstep(.062,.055,length(q-vec2(-.55,.56)));
  if(q.y<hl){ c=vec3(.012,.018,.038); float g=x*11.; vec2 id=vec2(floor(g),floor(q.y*15.)); float h=hash(id+3.); if(h>.955&&noi(vec3(floor(g/9.),2.,0.)*1.7)>.42&&q.y>hl-.42) c+=vec3(1.7,1.05,.42)*smoothstep(.16,.05,length(vec2(fract(g),fract(q.y*15.))-.5-(vec2(h*37.-floor(h*37.),.5)-.5)*.5)); }
  float y=q.x*1.3+ride*3.4; float px=abs(fract(y*.16)-.5); if(px<.012) c=vec3(.010,.011,.018); float w=.52+.05*cos(fract(y*.16)*6.28); if(abs(q.y-w)<.006) c=vec3(.010,.011,.018); return c; }
vec3 env(vec3 d){ vec3 c=mix(vec3(.10,.065,.045),vec3(.26,.18,.12),d.y*.5+.5)*1.2; if(d.z<-.2){ vec2 q=d.xy/-d.z; if(abs(q.x)<.9&&abs(q.y-.35)<.6) c+=winC*.35; } c+=vec3(1.5,1.2,.8)*smoothstep(.10,.0,abs(d.y-.42))*smoothstep(.75,.35,abs(d.x))*step(0.,d.z)+vec3(.55,.42,.30)*smoothstep(.05,.0,abs(d.x+.62)); return c; }
void main(){
  vec2 s=(gl_FragCoord.xy+jit-.5*res)/res.y*2.; vec3 rd=normalize(fwd+fov*(s.x*right+s.y*up)); pick(cam,rd,60.); float t=.05,id=-1.; for(int i=0;i<150;i++){ vec2 h=map(cam+rd*t); if(h.x<.00035*t+.0002){ id=h.y; break; } t+=h.x; if(t>40.) break; }
  if(id<0.){ col=vec4(fogc,1.); dep=40.; return; }
  int k=int(id); vec3 w=cam+rd*t; near(w,.35); vec3 N=nor(w,.0009*t+.0004); vec3 q=loc(k,w); vec3 sz=vec3(p[k].m0.w,p[k].m1.w,p[k].m2.w); vec3 al=p[k].c.rgb; float ro=p[k].c.w; int m=int(p[k].e.x+.5); float met=0.,em=0.; vec3 bn=vec3(0);
  float ao=0.,wt=1.; for(int i=1;i<6;i++){ float d=.028*float(i); ao+=(d-map(w+N*d).x)*wt; wt*=.72; } ao=clamp(1.-ao*3.4,0.,1.);
  if(m==1){ vec3 g=q*vec3(1.2,7.,7.)+vec3(id*7.); float a=noi(g*2.+noi(g*.8)*3.),b=noi(q*vec3(4.,60.,60.)); al*=.68+.42*a+.16*b; ro=ro+.12*b; bn=vec3(0,b-.5,0)*.05; }
  else if(m==2){ vec3 g=q*52.; float e=.12; float a=noi(g); bn=(vec3(noi(g+vec3(e,0,0)),noi(g+vec3(0,e,0)),noi(g+vec3(0,0,e)))-a)/e*.16; al*=.80+.30*noi(q*9.); }
  else if(m==3){ vec3 g=q*150.; al*=.82+.36*noi(g); bn=(vec3(noi(g),noi(g+9.),noi(g+17.))-.5)*.22; }
  else if(m==4){ ro=.08; vec3 g=q*vec3(9.,1.,9.); float a=atan(q.z,q.x)*2.+length(q.xz)*16./max(sz.x,.1)-T*2.; al*=1.+.05*sin(a); bn=vec3(cos(a),0,sin(a))*.045; }
  else if(m==5){ met=1.; al*=.86+.22*noi(q*14.); bn=(vec3(noi(q*70.),noi(q*70.+5.),noi(q*70.+11.))-.5)*.05; }
  else if(m==6){ if(q.z>sz.z-p[k].e.z*.6-.0015){ vec4 x=textureLod(tex,vec3(q.x/sz.x*.5+.5,.5-q.y/sz.y*.5,p[k].e.y),0.); al=mix(al,pow(x.rgb,vec3(2.2)),x.a); } bn=(vec3(noi(q*90.),noi(q*90.+5.),0.)-.5)*.05; }
  else if(m==7){ ro=.05; }
  else if(m==8){ vec3 c=night(q.xy); col=vec4(mix(c,winC*.12,.10)+pow(1.-abs(dot(N,rd)),3.)*.04,1.); dep=t; return; }
  else if(m==9){ float x=q.x*13.; float a=smoothstep(.40,.46,abs(fract(x)-.5)); vec2 g=vec2(x,q.y*13.); vec2 f=fract(g)-.5; al=mix(al,al*1.5+.01,(1.-a)*smoothstep(.16,.13,length(f*vec2(1.,1.4)))*.6); al*=1.-.25*a; }
  else if(m==10) em=1.;
  if(m!=0||true) N=normalize(N+p[k].m0.xyz*bn.x+p[k].m1.xyz*bn.y+p[k].m2.xyz*bn.z);
  float r1=hash(gl_FragCoord.xy+seed*17.),r2=hash(gl_FragCoord.xy+seed*31.+7.); vec3 lp=lamp+(vec3(r1,r2,fract(r1*7.+r2))-.5)*.16; vec3 v=lp-w; float d2=dot(v,v); vec3 l=v/sqrt(d2); vec3 o=w+N*.006;
  float s1=dot(N,l)>0.?shad(o,lp,13.):0.; vec3 mp=moon+(vec3(r2,r1,0.)-.5)*.5; vec3 l2=normalize(mp-w); float s2=dot(N,l2)>0.&&dot(winC,vec3(1))>.01?shad(o,mp,6.):0.;
  vec3 L1=lampC/(d2+.35)*s1,L2=winC*s2; float d1=max(dot(N,l),0.),d22=max(dot(N,l2),0.); vec3 c=al*(L1*d1+L2*d22+amb*(.55+.45*N.y)*ao+lampC*.035*ao)*(1.-met*.75);
  vec3 V=-rd,h=normalize(l+V),hh=normalize(l2+V); float a=max(ro*ro,.004); float nh=max(dot(N,h),0.),D=a*a/(3.14*pow(nh*nh*(a*a-1.)+1.,2.)); float nh2=max(dot(N,hh),0.),D2=a*a/(3.14*pow(nh2*nh2*(a*a-1.)+1.,2.)); vec3 F0=mix(vec3(.045),al,met); vec3 F=F0+(1.-F0)*pow(1.-max(dot(N,V),0.),5.)*(1.-ro*.7);
  c+=F*min(D,40.)*.25*L1*d1*1.4+F*min(D2,40.)*.25*L2*d22; c+=F*env(reflect(rd,N))*ao*mix(1.-ro,1.,met)*mix(.8,2.6,met); if(em>0.) c=al*(1.25+.5*q.y/max(sz.y,.01));
  c=mix(c,fogc,1.-exp(-max(t-3.,0.)*fogd)); col=vec4(c,1.); dep=t; }
