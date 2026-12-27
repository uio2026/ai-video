// The rain city: a train, a shelf, roofs, a street and a canal. PLACE picks one, so that each gets its own small program.
in vec2 uv; layout(location=0) out vec4 col;
uniform vec3 cam,right,up,fwd; uniform float fov,T; uniform vec2 jit,res;
uniform vec3 uP,uX,uY,uZ; uniform float rib[8],kap[8]; uniform float fold,uVis;          // the umbrella: tip, axes, and for each rib its angle at the tip and its bend
uniform vec4 cat,catQ; uniform vec3 catPaw; uniform float catVis,catHang;                // cat xyz+heading; catQ headyaw, headpitch, tail, ears
uniform vec4 man,pose,hand; uniform float manVis;                                         // man xyz+heading; pose walk,lean,sit,headyaw; hand xyz+used
uniform vec4 LP[8]; uniform vec3 LC[8]; uniform float wet,rain,dawn,flash; uniform vec4 m1,m2; uniform vec4 oth[5]; uniform vec4 tagp[4]; uniform vec4 rip[6];
float h1(float p){ return fract(sin(p*127.1)*43758.5453); }
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float noi(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
mat2 R(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
float cap(vec3 p,vec3 a,vec3 b,float r){ vec3 q=p-a,c=b-a; return length(q-c*clamp(dot(q,c)/dot(c,c),0.,1.))-r; }
float box(vec3 p,vec3 b,float r){ vec3 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r; }
float cone(vec3 p,float h,float r1,float r2){ vec2 q=vec2(length(p.xz),p.y),k1=vec2(r2,h),k2=vec2(r2-r1,2.*h),ca=vec2(q.x-min(q.x,(q.y<0.)?r1:r2),abs(q.y)-h),cb=q-k1+k2*clamp(dot(k1-q,k2)/dot(k2,k2),0.,1.); return ((cb.x<0.&&ca.y<0.)?-1.:1.)*sqrt(min(dot(ca,ca),dot(cb,cb))); }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
vec2 U(vec2 a,float d,float m){ return d<a.x?vec2(d,m):a; }
// materials: 1 road 2 brick 3 pavement 4 canopy 5 metal 6 handle 7 coat 8 skin 9 boots 10 cat 11 cat eye 12 glass 13 water 14 roofs 15 stone; 40+ palette; 60+ light
const float RL=.60;
float arc(vec2 q,float a,float k){                                                       // distance to a bent rib that starts at the tip
  float ca=cos(a),sa=sin(a); if(abs(k)<.02) k=.02; vec2 d=vec2(ca,-sa),n=vec2(-sa,-ca)*sign(k); float r=1./abs(k); vec2 c=n*r; vec2 v=q-c; float ph=atan(dot(v,d),dot(v,-n)); float e=RL*abs(k);
  if(ph>0.&&ph<e) return abs(length(v)-r); vec2 E=c+r*(d*sin(e)-n*cos(e)); return min(length(q),length(q-E)); }
vec2 hook(vec3 p,vec2 r,float s){ r=U(r,cap(p,vec3(0,.07*s,0),vec3(0,-.80,0),.0075),5.); r=U(r,cap(p,vec3(0,-.70,0),vec3(0,-.80,0),.014),6.); vec3 q=p-vec3(.055,-.80,0); float d=length(vec2(length(q.xy)-.055,q.z))-.0145; if(q.y>0.) d=min(length(q-vec3(-.055,0,0)),length(q-vec3(.055,0,0)))-.0145; return U(r,d,6.); }
vec2 brolly(vec3 w,vec2 r){
  if(uVis<.5) return r; vec3 p=w-uP; float bd=length(p-uY*-.4)-.98; if(bd>.3) return U(r,bd,4.); p=vec3(dot(p,uX),dot(p,uY),dot(p,uZ));
  if(fold>.8){ float a=atan(p.z,p.x),R0=.047+.010*cos(a*8.+p.y*9.); r=U(r,(cone(p-vec3(0,-.29,0),.28,R0,.014)-.006)*.7,4.); r=U(r,(length(vec2(length(p.xz)-.050,p.y+.42))-.007),55.); return hook(p,r,1.); }
  float an=atan(p.z,p.x)/6.2831853*8.; float i0=floor(an),f=an-i0; int a=int(mod(i0,8.)),b=int(mod(i0+1.,8.)); float s=f*f*(3.-2.*f); float mid=4.*f*(1.-f);
  float th=mix(rib[a],rib[b],s),k=mix(kap[a],kap[b],s); float rr=length(p.xz)*(1.-.055*mid*(1.-fold)); rr+=fold*(.020*cos(f*6.2831853)-.004); float y=p.y+.018*mid*(1.-fold)*smoothstep(.1,.5,rr);
  float d=arc(vec2(rr,y),th,k)-.0045; r=U(r,d*.72,4.);
  // one rib and its stretcher, folded round
  float g=(f<.5?f:f-1.)/8.*6.2831853; int ri=f<.5?a:b; float L=length(p.xz); vec3 q=vec3(L*cos(g),p.y,L*sin(g)); float t2=rib[ri],k2=kap[ri]; float am=t2+k2*RL*.25; vec3 m=vec3(cos(am),-sin(am),0)*RL*.5; am=t2+k2*RL*.5; vec3 e=vec3(cos(am),-sin(am),0)*RL; float run=mix(-.36,-.50,fold);
  if(q.x>.0){ r=U(r,cap(q,vec3(.008,run,0),m-vec3(0,.012,0),.0032),5.); r=U(r,cap(q,m-vec3(0,.012,0),e*.995+vec3(0,-.004,0),.0034),5.); r=U(r,length(q-e)-.010,5.); }
  r=U(r,cap(p,vec3(0,run-.03,0),vec3(0,run+.03,0),.014),16.); return hook(p,r,1.); }
vec2 shut(vec3 p,float m,vec2 r){ float d=length(p-vec3(0,-.4,0))-.62; if(d>.2) return U(r,d,m); float a=atan(p.z,p.x); float R0=.050+.012*cos(a*8.+p.y*7.); vec3 q=p-vec3(0,-.27,0); r=U(r,(cone(q,.25,R0*.82,.016)-.006)*.7,m); r=U(r,(length(vec2(length(p.xz)-.050,p.y+.36))-.008),m+1.); return hook(p,r,1.); }
vec2 kitty(vec3 w,vec2 r){
  if(catVis<.5) return r; vec3 p=w-cat.xyz; float bd=length(p-vec3(0,.2,0))-.52; if(bd>.25) return U(r,bd,10.); p.xz=R(cat.w)*p.xz; vec3 hc; float d;
  if(catHang<.5){ d=length((p-vec3(-.03,.13,0))/vec3(1.05,1.,.92))-.115; d=smin(d,length(p-vec3(.035,.22,0))-.075,.10); for(int s=-1;s<2;s+=2){ d=smin(d,cap(p,vec3(.075,.20,.035*float(s)),vec3(.095,.02,.035*float(s)),.020),.03); d=smin(d,length((p-vec3(.0,.05,.085*float(s)))*vec3(.8,1.2,1.))-.055,.05); }
    vec3 pv=vec3(-.13,.05,0); for(int i=1;i<=6;i++){ float u=float(i)/6.; vec3 c=vec3(-.13-.15*sin(u*2.0),.035+.17*u*u*(.5+.5*catQ.z),.12*sin(u*3.+catQ.z*3.)*u); d=smin(d,cap(p,pv,c,.021),.02); pv=c; } hc=vec3(.075,.335,0); }
  else { float sw=catQ.z*.05; d=cap(p,vec3(0,.02,0),vec3(sw,-.26,0),.062); d=smin(d,length(p-vec3(sw*1.2,-.28,0))-.078,.06); vec3 q=p; for(int s=-1;s<2;s+=2){ float z=.035*float(s); d=smin(d,cap(p,vec3(0,.05,z),catPaw+vec3(0,0,z*.6),.018),.03); d=smin(d,cap(p,vec3(sw,-.30,z*1.3),vec3(.05+sw*2.+.02*sin(T*7.+z*40.),-.46,z*1.6),.021),.03); }
    vec3 pv=vec3(-.05+sw,-.32,0); for(int i=1;i<=6;i++){ float u=float(i)/6.; vec3 c=vec3(-.05-.10*u+sw-.05*sin(u*3.+T*5.),-.32-.25*u,.05*sin(u*4.+T*4.)*u); d=smin(d,cap(p,pv,c,.019),.02); pv=c; } hc=vec3(.075,.10,0); }
  vec3 h=p-hc; h.xz=R(catQ.x)*h.xz; h.xy=R(-catQ.y)*h.xy; float hd=length(h*vec3(1.05,1.12,1.))-.082; hd=smin(hd,length(h-vec3(.066,-.025,0))-.030,.03);
  for(int s=-1;s<2;s+=2){ vec3 e=h-vec3(-.005,.080,.050*float(s)); e.yz=R(.28*float(s)+catQ.w*.6*float(s))*e.yz; hd=smin(hd,(cone(e,.036,.034,.004)-.003)*.8,.012); }
  d=smin(d,hd,.03); r=U(r,d*.85,10.); for(int s=-1;s<2;s+=2) r=U(r,length((h-vec3(.066,.014,.032*float(s)))*vec3(1.,.9,1.))-.0165,11.); r=U(r,length(h-vec3(.098,-.016,0))-.007,41.); return r; }
vec2 person(vec3 w,vec2 r){
  if(manVis<.5) return r; vec3 p=w-man.xyz; float bd=length(p-vec3(0,.75,0))-1.15; if(bd>.3) return U(r,bd,7.); p.xz=R(man.w)*p.xz; float sit=pose.z,ph=pose.x; float bob=abs(sin(ph))*.04*(1.-sit);
  for(int i=0;i<2;i++){ float s=i==0?1.:-1.; float sw=sin(ph)*s; vec3 f=mix(vec3(.02+sw*.22,.06+max(cos(ph)*s,0.)*.10,s*.11),vec3(.50,.06,s*.12),sit); r=U(r,(length((p-f)/vec3(1.6,1.,1.))-.075)*.8,9.); r=U(r,cap(p,f+vec3(-.02,.05,0),f+vec3(-.03,.24,0),.062),9.); r=U(r,cap(p,f+vec3(-.03,.24,0),mix(vec3(0,.62,s*.08),vec3(.38,.44,s*.12),sit),.058),42.); if(sit>.5) r=U(r,cap(p,vec3(.40,.44,s*.12),vec3(.02,.46,s*.10),.075),42.); }
  vec3 q=p-vec3(0,mix(.52,.42,sit)+bob,0); q.xy=R(-pose.y)*q.xy; float a=atan(q.z,q.x); float body=cone(q-vec3(0,.33,0),.31,mix(.27,.24,sit),.135)-.035+sin(a*7.)*.010*smoothstep(.7,0.,q.y); body=smin(body,length((q-vec3(0,.66,0))*vec3(1,1,.8))-.13,.10); r=U(r,body*.85,7.); r=U(r,(length(vec2(length(q.xz)-.115,q.y-.76))-.052)*.9,43.);
  vec3 hd=q-vec3(.02,.93,0); hd.xz=R(pose.w)*hd.xz; r=U(r,length(hd*vec3(1.,.94,1.03))-.135,8.); r=U(r,length(hd-vec3(.135,-.02,0))-.026,8.); r=U(r,max(length(hd-vec3(-.012,.03,0))-.150,-hd.y+.035-.25*hd.x*0.),44.); r=U(r,(length(vec2(length((hd-vec3(-.012,.05,0)).xz)-.142,hd.y-.05))-.026),44.); r=U(r,length(hd-vec3(-.02,.205,0))-.045,43.);
  for(int s=-1;s<2;s+=2) r=U(r,length(hd-vec3(.122,.018,.048*float(s)))-.013,41.);
  vec3 sh=vec3(0,.66,.17),ha=vec3(.10+.10*sin(ph),.16,.24); if(sit>.5) ha=vec3(.30,.10,.12); if(hand.w>.5){ vec3 g=hand.xyz-man.xyz; g.xz=R(man.w)*g.xz; g-=vec3(0,mix(.52,.42,sit)+bob,0); g.xy=R(-pose.y)*g.xy; ha=g; } vec3 el=mix(sh,ha,.5)+vec3(-.03,-.05,.05); r=U(r,min(cap(q,sh,el,.060),cap(q,el,ha,.052)),7.); r=U(r,length(q-ha)-.052,8.);
  sh.z=-sh.z; ha=sit>.5?vec3(.30,.10,-.12):vec3(.10-.10*sin(ph),.16,-.24); el=mix(sh,ha,.5)+vec3(-.03,0,-.05); r=U(r,min(cap(q,sh,el,.060),cap(q,el,ha,.052)),7.); r=U(r,length(q-ha)-.050,8.); return r; }
#if PLACE==0
vec2 place(vec3 p,vec2 r){                                                               // the last train; m1.x how far the doors are open
  r=U(r,p.y,45.); r=U(r,2.25-p.y,46.); float wall=1.30-p.z; float wx=mod(p.x+.75,1.5)-.75; bool dr=p.x>1.75&&p.x<3.05;
  if(!dr) wall=max(wall,-(box(vec3(wx,p.y-1.38,p.z-1.3),vec3(.62,.44,.2),.06))); else wall=max(wall,-box(p-vec3(2.4,1.0,1.3),vec3(.52,1.0,.3),.03)); r=U(r,wall,46.); if(!dr) r=U(r,1.36-p.z,12.);
  float bx=p.x+.45; r=U(r,box(vec3(bx,p.y-.40,p.z-1.05),vec3(1.95,.055,.25),.04),47.); r=U(r,box(vec3(bx,p.y-.70,p.z-1.25),vec3(1.95,.20,.045),.04),47.); r=U(r,box(vec3(bx,p.y-.17,p.z-1.14),vec3(1.90,.17,.12),.02),46.);
  for(int s=-1;s<2;s+=2){ float x=2.4+float(s)*(.26+.50*m1.x); r=U(r,max(box(p-vec3(x,1.0,1.38),vec3(.255,1.0,.03),.01),-box(p-vec3(x,1.35,1.36),vec3(.16,.42,.2),.04)),48.); r=U(r,box(p-vec3(x,1.35,1.38),vec3(.17,.43,.004),.0),12.); }
  r=U(r,cap(p,vec3(1.62,0,.72),vec3(1.62,2.3,.72),.02),5.); r=U(r,cap(p,vec3(-3.6,1.95,.72),vec3(1.62,1.95,.72),.016),5.); float sx=clamp(floor(p.x/.45+.5),-6.,3.)*.45; vec3 q=p-vec3(sx,1.95,.72); q.xy=R(m1.y)*q.xy; r=U(r,cap(q,vec3(0,0,0),vec3(0,-.20,0),.012),41.); q.y+=.27; r=U(r,length(vec2(length(q.xy)-.062,q.z))-.011,49.);
  r=U(r,box(p-vec3(-.4,2.24,.1),vec3(3.2,.02,.09),.01),60.); return r; }
#elif PLACE==1
vec2 place(vec3 p,vec2 r){                                                               // lost property; m1.x window, m1.y tag
  float wn=box(p-vec3(2.15,1.0,1.0),vec3(.62,.80,.4),.0); r=U(r,max(abs(p.z-1.)-.15,-wn),50.); if(p.x<1.40){ r=U(r,box(p-vec3(-1.3,-.03,.55),vec3(2.7,.03,.32),.008),51.); r=U(r,box(p-vec3(-1.3,1.32,.62),vec3(2.7,.025,.25),.008),51.); r=U(r,box(p-vec3(-1.3,-.92,.55),vec3(2.7,.03,.32),.008),51.); r=U(r,box(p-vec3(1.38,.3,.6),vec3(.03,1.5,.28),.008),51.); }
  for(int s=-1;s<2;s+=2){ float S=float(s); vec3 q=p-vec3(2.15+S*.62,1.0,.86); q.xz=R(-S*m1.x)*q.xz; q.x+=S*.31; r=U(r,max(box(q,vec3(.31,.80,.022),.006),-box(vec3(q.x,abs(q.y)-.385,q.z),vec3(.25,.345,.1),.004)),52.); r=U(r,box(q,vec3(.27,.76,.003),0.),12.); }
  r=U(r,box(p-vec3(2.15,.16,.74),vec3(.72,.03,.14),.01),52.);
  for(int i=0;i<5;i++){ if(oth[i].w<.5) continue; vec3 q=p-vec3(oth[i].x,.0,.55); q.xy=R(oth[i].y)*q.xy; q.yz=R(-.16)*q.yz; q.y=-q.y+.03; q.y-=.03; r=shut(vec3(q.x,q.y,q.z),oth[i].z,r); }
  vec3 b=p-vec3(-2.72,0,.52); float l=length(b-vec3(0,.22,0))-.45; if(l<.2){ float d=length(b-vec3(0,.15,0))-.135; d=smin(d,length(b-vec3(0,.36,0))-.105,.04); for(int s=-1;s<2;s+=2){ float S=float(s); d=smin(d,length(b-vec3(S*.085,.45,0))-.038,.02); d=smin(d,cap(b,vec3(S*.09,.05,-.05),vec3(S*.12,.05,-.17),.045),.03); d=smin(d,cap(b,vec3(S*.11,.22,-.02),vec3(S*.18,.11,-.10),.035),.03); } r=U(r,d,53.); r=U(r,length(b-vec3(0,.335,-.095))-.036,49.); r=U(r,length(b-vec3(0,.35,-.130))-.012,41.); r=U(r,length(b-vec3(.036,.385,-.092))-.012,41.); r=U(r,length(vec2(length((b-vec3(-.036,.385,-.096)).xy)-.012,b.z+.096))-.004,41.); } else r=U(r,l,53.);
  vec3 s=p-vec3(-2.35,1.52,.6); r=U(r,box(s,vec3(.34,.17,.13),.03),54.); r=U(r,box(vec3(abs(s.x)-.2,s.y,s.z),vec3(.02,.175,.135),.01),55.); r=U(r,length(vec2(length(s.xy-vec2(0,.18))-.05,s.z))-.010,55.);
  vec3 g=p-vec3(-1.35,1.56,.6); r=U(r,length(g)-.150,56.); r=U(r,max(length(vec2(length(g.xy)-.175,g.z))-.008,-g.x-.1),5.); r=U(r,cone(g-vec3(0,-.19,0),.02,.09,.05),51.);
  vec3 hh=p-vec3(-.55,1.40,.58); r=U(r,cone(hh-vec3(0,.09,0),.09,.105,.115)-.004,41.); r=U(r,(length(vec3(max(length(hh.xz)-.17,0.),hh.y+.03,0))-.010)*.8,41.); r=U(r,cone(hh-vec3(0,.012,0),.018,.112,.112),43.);
  vec3 t=p-vec3(.35,1.48,.55); t.xy=R(.12)*t.xy; float tr=cone(vec3(t.y,-t.x-.18,t.z).xyz,.10,.115,.022); r=U(r,abs(tr)-.004,57.); r=U(r,cap(t,vec3(-.1,0,0),vec3(.42,0,0),.014),57.); r=U(r,length(vec2(length(max(abs(t.xy-vec2(.14,-.03))-vec2(.09,.0),0.))-.045,t.z))-.011,57.);
  vec3 k=p-vec3(-.02,0,.42); r=U(r,cap(k,vec3(.95,.13,.0),vec3(.95,.30,.0),.062),9.); r=U(r,(length((k-vec3(.90,.055,-.02))/vec3(1.7,1.,1.))-.060)*.7,9.);
  for(int i=0;i<4;i++){ if(tagp[i].w<-8.) continue; vec3 o=tagp[i].xyz; vec3 q=p-o; if(length(q)>.4){ r=U(r,length(q)-.25,58.); continue; } vec3 T0=o+vec3(0,.19,.03); q=p-T0; q.xy=R(tagp[i].w)*q.xy; q.xz=R(.25+float(i)*.3)*q.xz; r=U(r,box(q-vec3(0,-.19,-.03),vec3(.058,.088,.003),.002),58.); r=U(r,cap(q,vec3(0),vec3(0,-.11,-.03),.0025),41.); } return r; }
#elif PLACE==2
vec2 place(vec3 p,vec2 r){                                                               // the roofs from above
  vec2 id=floor(p.xz/9.); vec2 q=p.xz-(id+.5)*9.; float h=5.+13.*pow(hash(id),1.6); float d=box(vec3(q.x,p.y-h*.5,q.y),vec3(3.1+.5*hash(id+3.),h*.5,3.1+.5*hash(id+7.)),.05); vec3 t=vec3(q-vec2(1.2,-1.),p.y-h).xzy; float k=hash(id+11.); if(k>.5) d=min(d,box(t-vec3(0,.7,0),vec3(.9,.7,.7),.03)); else d=min(d,cone(t-vec3(0,1.1,0),.8,.7,.65)); if(k>.8) d=min(d,cap(vec3(q.x+1.8,p.y-h,q.y-1.5),vec3(0),vec3(0,3.4,0),.03));
  vec2 e=4.5-abs(q)+.35; d=min(d,max(min(e.x,e.y),p.y-18.5)); r=U(r,d,14.); return U(r,p.y,1.); }
#elif PLACE==3
float road(vec2 q){ return .13*smoothstep(1.0,1.04,q.y)+.13*smoothstep(-5.0,-5.04,q.y); }
vec2 place(vec3 p,vec2 r){                                                               // the street; the home door is at x=12, the crates at x=-6
  r=U(r,(p.y-road(p.xz))*.9,p.z>1.02||p.z<-5.02?3.:1.); float wx=mod(p.x,3.)-1.5; float f=2.6-p.z; float rc=box(vec3(wx,mod(p.y-3.2,2.6)-1.1,0.),vec3(.55,.80,9.),.02); if(p.y>3.) f=max(f,-max(rc,p.z-2.75)); float hd=box(p-vec3(12.,1.25,2.95),vec3(.55,1.12,.60),.01); f=max(f,-hd); r=U(r,f,2.); r=U(r,p.z+7.2,2.);
  float sh=box(vec3(mod(p.x+3.,6.)-3.,p.y-1.45,p.z-2.6),vec3(1.7,.95,.10),.02); bool home=abs(p.x-12.)<3.; bool alley=abs(p.x+6.)<3.; if(!home&&!alley) r=U(r,sh,61.); else r=U(r,f,2.);
  if(home){ vec3 q=p-vec3(12.-.50,1.2,2.70); q.xz=R(-m1.x)*q.xz; q.x-=.5; r=U(r,box(q,vec3(.50,1.06,.03),.01),59.); r=U(r,length(q-vec3(.40,-.02,-.06))-.035,57.); r=U(r,box(p-vec3(12.,1.2,3.42),vec3(.6,1.2,.02),0.),62.); r=U(r,box(p-vec3(12.,.19,2.30),vec3(.85,.06,.30),.02),15.); r=U(r,box(p-vec3(12.,2.62,2.45),vec3(.85,.05,.35),.02),15.); for(int s=-1;s<2;s+=2){ r=U(r,cap(p,vec3(12.+float(s)*.95,.1,1.95),vec3(12.+float(s)*.95,.95,1.95),.02),5.); r=U(r,cap(p,vec3(12.+float(s)*.95,.95,1.95),vec3(12.+float(s)*.95,.95,2.6),.02),5.); } vec3 pt=p-vec3(13.4,.13,2.25); r=U(r,cone(pt-vec3(0,.15,0),.15,.12,.17),49.); r=U(r,(length((pt-vec3(0,.52,0))*vec3(1,.9,1))-.26-.03*sin(pt.x*31.)*sin(pt.y*29.)*sin(pt.z*33.))*.7,47.); }
  if(alley){ vec3 q=p-vec3(-6.,.13,2.05); r=U(r,box(q-vec3(0,.24,0),vec3(.36,.24,.28),.01),51.); r=U(r,box(q-vec3(-.75,.19,.05),vec3(.30,.19,.26),.01),51.); r=U(r,box(q-vec3(.72,.15,.1),vec3(.26,.15,.22),.01),51.); r=U(r,cone(q-vec3(1.55,.42,.1),.42,.26,.30),5.); r=U(r,cone(q-vec3(1.6,.87,.1),.03,.33,.31),5.); vec3 a=p-vec3(-4.35,1.75,2.55); a.xy=R(-.06)*a.xy; r=U(r,box(a,vec3(.34,.46,.012),.01),58.); r=U(r,box(a-vec3(0,.05,-.012),vec3(.24,.26,.008),.005),47.); r=U(r,length((a-vec3(0,.03,-.02))*vec3(1,1,2.))-.11,49.); }
  float lx=mod(p.x+4.5,8.)-4.; vec3 l=vec3(lx,p.y,p.z-1.25); r=U(r,cap(l,vec3(0),vec3(0,3.1,0),.045),5.); r=U(r,cap(l,vec3(0,3.1,0),vec3(0,3.25,-.55),.03),5.); r=U(r,cone(l-vec3(0,3.16,-.62),.05,.17,.05),5.); r=U(r,length((l-vec3(0,3.08,-.62))*vec3(1,1.4,1))-.10,63.);
  for(int i=0;i<4;i++){ float x=i==0?-9.6:i==1?-2.6:i==2?3.1:7.4; vec3 q=p-vec3(x,3.55+.25*float(i%2),2.25); if(length(q)>1.3){ r=U(r,length(q)-1.,64.); continue; } float d; if(i==0){ d=length(vec2(length(q.xy*vec2(.62,1.))-.24,q.z))-.022; vec2 tl=q.xy-vec2(.52,0); d=min(d,min(cap(q,vec3(.36,.05,0),vec3(.62,.24,0),.022),cap(q,vec3(.36,-.05,0),vec3(.62,-.24,0),.022))); d=min(d,length(q-vec3(-.22,.05,0))-.035); } else if(i==1){ d=abs(cone(q-vec3(0,-.02,0),.20,.16,.24))+abs(q.z)-.02; d=length(vec2(box(vec3(q.xy,0),vec3(.24,.18,.01),.06),q.z))-.022; d=min(d,length(vec2(length(q.xy-vec2(.30,0))-.09,q.z))-.02); d=min(d,min(cap(q,vec3(-.1,.27,0),vec3(-.04,.45,0),.018),cap(q,vec3(.06,.27,0),vec3(.12,.45,0),.018))); } else if(i==2){ d=min(length(vec2(length(q.xy-vec2(-.16,-.25))-.09,q.z))-.03,cap(q,vec3(-.07,-.25,0),vec3(-.07,.35,0),.022)); d=min(d,cap(q,vec3(-.07,.35,0),vec3(.17,.20,0),.03)); } else { d=length(vec2(length(q.xy)-.34,q.z))-.022; d=min(d,min(cap(q,vec3(0),vec3(0,.22,0),.02),cap(q,vec3(0),vec3(.15,-.06,0),.02))); } r=U(r,d*.8,64.+float(i)); }
  return r; }
#else
vec2 place(vec3 p,vec2 r){                                                               // the canal
  r=U(r,p.y+.02+.012*sin(p.x*3.+T*1.2)*sin(p.z*2.3-T*.9),13.); for(int s=-1;s<2;s+=2){ float z=p.z*float(s); float w=(s>0?4.2:3.4)-z; float d=w; if(p.y>1.1) d=(s>0?7.4:5.6)-z; r=U(r,max(d,p.y-1.1),15.); if(p.y>.9) r=U(r,(s>0?7.4:5.6)-z,2.); }
  float x=p.x-11.; float ar=length(vec2(p.z-.4,(p.y+.4)*1.3))-3.2; r=U(r,max(max(abs(x)-1.1,-ar),p.y-2.35-.25*cos(p.z*.6)),15.); r=U(r,max(abs(abs(x)-1.0)-.10,abs(p.y-2.6-.25*cos(p.z*.6))-.35),15.);
  float lx=mod(p.x+2.,5.)-2.5; vec3 l=vec3(lx,p.y-1.1,p.z-4.6); r=U(r,cap(l,vec3(0),vec3(0,1.9,0),.035),5.); r=U(r,length(l-vec3(0,2.0,0))-.13,63.); return r; }
#endif
vec2 map(vec3 p){ vec2 r=vec2(1e3,0.); r=place(p,r); r=brolly(p,r); r=kitty(p,r); return person(p,r); }
const vec3 PAL[20]=vec3[20](vec3(.5),vec3(.018,.018,.022),vec3(.05,.07,.13),vec3(.80,.30,.06),vec3(.07,.16,.17),vec3(.10,.09,.085),vec3(.42,.40,.34),vec3(.08,.22,.20),vec3(.34,.36,.34),vec3(.62,.50,.33),vec3(.24,.20,.13),vec3(.25,.13,.055),vec3(.30,.36,.32),vec3(.40,.22,.09),vec3(.20,.09,.035),vec3(.45,.30,.10),vec3(.07,.20,.33),vec3(.78,.50,.14),vec3(.70,.60,.42),vec3(.05,.17,.20));
const vec3 NEO[8]=vec3[8](vec3(1.,.93,.78)*1.5,vec3(1.,.62,.28),vec3(1.,.70,.38)*1.4,vec3(1.,.72,.38)*5.,vec3(.10,.75,1.)*5.,vec3(1.,.22,.42)*5.,vec3(.35,1.,.50)*3.4,vec3(1.,.55,.12)*5.);
vec3 sky(vec3 d){ float y=max(d.y,0.); vec3 n=mix(vec3(.060,.045,.075),vec3(.010,.014,.032),pow(y,.45)); vec3 m=mix(vec3(.62,.60,.62),vec3(.30,.37,.48),pow(y,.5)); vec3 c=mix(n,m,dawn); c*=.8+.5*noi(d.xz/(y+.25)*1.6+T*.03); return c+flash*vec3(.55,.65,.95)*(.4+.6*noi(d.xz/(y+.2)*2.)); }
vec3 bokeh(vec2 q,float k){ vec3 c=vec3(0); for(int l=0;l<3;l++){ float s=1.6+float(l)*1.1; vec2 g=q*s+vec2(m1.z*(1.+float(l)*.5),float(l)*3.3); vec2 id=floor(g),f=fract(g)-.5; float h=hash(id+float(l)*17.); if(h>.55){ vec2 o=(vec2(hash(id+5.),hash(id+9.))-.5)*.5; float r=.10+.18*hash(id+2.); float d=length(f-o); vec3 t=h>.92?vec3(1.,.2,.15):h>.80?vec3(.2,.7,1.):vec3(1.,.66,.30); c+=t*smoothstep(r,r*.8,d)*(.35+.65*smoothstep(r*.4,r,d))*k; } } return c; }
vec3 pane(vec3 p,vec3 rd){                                                               // what is outside a window, through water running down it
#if PLACE==0
  vec2 g=p.xy*vec2(22.,5.)+vec2(0,T*(1.2+hash(vec2(floor(p.x*22.),1.))*2.)); float dr=smoothstep(.80,.96,noi(g))*rain; vec2 q=p.xy+rd.xy/max(rd.z,.2)*1.5+dr*.25; vec3 c=mix(vec3(.012,.016,.03),vec3(.50,.56,.62),dawn)+bokeh(q*.8,.55*(1.-dawn*.8)); c=mix(c,vec3(1.,.88,.66)*(.35+.65*step(.12,fract(p.x*.33+rd.x*.6+m1.z*.02)))*.40,m1.w); return c+dr*.10;
#else
  return sky(normalize(vec3(rd.x,abs(rd.y)+.12,rd.z)))*1.4+vec3(.02,.03,.05);
#endif
}
float win(vec2 c){ return hash(c+vec2(3.7,9.1)); }
void surf(vec3 p,inout vec3 n,float m,out vec3 al,out float gl,out float sp,out vec3 em,vec3 rd,float t){
  al=vec3(.3); gl=24.; sp=.05; em=vec3(0);
  if(m<1.5){ float q=noi(p.xz*.55)*.65+noi(p.xz*2.1)*.35; al=vec3(.030,.031,.036)*(.7+.6*noi(p.xz*37.)); float pud=smoothstep(.50,.62,q); n=normalize(n+(1.-pud)*.10*vec3(noi(p.xz*60.)-.5,0,noi(p.xz*60.+9.)-.5)); sp=mix(.35,1.,pud)*wet; gl=mix(60.,900.,pud);
#if PLACE==2
    vec2 c=abs(fract(p.xz/9.)-.5); em=vec3(1.,.55,.22)*.55*(.4+.6*noi(p.xz*.35))*step(.3,max(c.x,c.y)); em+=vec3(1.,.25,.12)*step(.93,hash(floor(p.xz*vec2(.8,2.)+vec2(T*1.5,0))))*.8;
#endif
  } else if(m<2.5){ vec2 b=vec2(p.x,p.y); float row=floor(b.y/.085); vec2 f=fract(vec2(b.x/.25+.5*mod(row,2.),b.y/.085)); float mo=step(.05,f.x)*step(.10,f.y); vec3 tone=mix(vec3(.17,.075,.055),vec3(.10,.085,.095),hash(vec2(floor(p.x/6.+.5),2.))); al=mix(vec3(.05,.045,.045),tone*(.7+.5*hash(vec2(floor(b.x/.25+.5*mod(row,2.)),row))),mo); sp=.10*wet; gl=40.;
#if PLACE>=3
    vec2 c=vec2(floor(p.x/3.),floor((p.y-3.2)/2.6)); vec2 g=vec2(mod(p.x,3.)-1.5,mod(p.y-3.2,2.6)-1.1); float yy=PLACE==4?1.6:3.0; if(p.y>yy&&abs(g.x)<.55&&abs(g.y)<.8){ float h=win(c+(p.z<0.?50.:0.)); al=vec3(.02,.025,.03); sp=.6; gl=300.; if(h>.55+.35*dawn) em=mix(vec3(1.,.62,.26),vec3(.9,.8,.55),hash(c))*(.30+.35*h)*(.75+.25*smoothstep(-.8,.8,g.y)); em*=smoothstep(.015,.03,abs(g.x))*smoothstep(.015,.03,abs(g.y-.15)); if(h>.86&&abs(g.x-.2)<.12&&g.y<-.1) em*=.25; }
#endif
  } else if(m<3.5){ vec2 f=abs(fract(p.xz/.62)-.5); al=vec3(.085,.083,.086)*(.8+.4*noi(p.xz*9.))*(1.-.5*smoothstep(.47,.49,max(f.x,f.y))); sp=.55*wet; gl=160.; n=normalize(n+.05*vec3(noi(p.xz*30.)-.5,0,noi(p.xz*30.+9.)-.5)); }
  else if(m<4.5){ vec3 q=p-uP; float an=atan(dot(q,uZ),dot(q,uX))/6.2831853*8.; float f=fract(an); al=vec3(.78,.030,.024)*(.85+.15*smoothstep(0.,.03,min(f,1.-f))); sp=.55; gl=70.; }
  else if(m<5.5){ al=vec3(.12,.125,.13); sp=.9; gl=120.; } else if(m<6.5){ al=vec3(.36,.16,.05); sp=.5; gl=120.; } else if(m<7.5){ al=vec3(.13,.20,.27)*(.9+.2*noi(p.xy*40.)); sp=.08; } else if(m<8.5) al=vec3(.62,.38,.26); else if(m<9.5){ al=vec3(.85,.52,.04); sp=.7; gl=160.; }
  else if(m<10.5){ al=vec3(.40,.37,.34)*(.80+.35*smoothstep(.35,.65,noi(vec2(p.y*26.,dot(p.xz,vec2(9.)))))); sp=.05; gl=18.; vec3 q=p-cat.xyz; q.xz=R(cat.w)*q.xz; if(catHang<.5){ if(q.x>.06&&q.y<.25&&q.y>.10&&abs(q.z)<.035) al=vec3(.80); if(q.y<.035&&q.x>.02) al=vec3(.80); } } else if(m<11.5){ em=vec3(.55,.75,.16)*.55; vec3 q=normalize(cam-p); al=vec3(.02); sp=1.; gl=400.; if(abs(dot(n,right)-.0)<.22&&dot(n,-fwd)>.4) em*=.06; }
  else if(m<12.5){ al=vec3(.01); sp=.7; gl=500.; em=pane(p,rd); } else if(m<13.5){ al=vec3(.004,.010,.012); sp=1.; gl=700.; vec2 g=p.xz; vec2 w=vec2(noi(g*3.1+T*.5)-.5,noi(g*3.1-T*.4+7.)-.5)*.10+vec2(noi(g*11.+T)-.5,noi(g*11.-T+7.)-.5)*.05; n=normalize(vec3(w.x,1.,w.y)); }
  else if(m<14.5){ al=vec3(.055,.055,.065); sp=.35*wet; gl=90.; if(n.y<.5&&p.y<18.){ vec2 id=floor(p.xz/9.); vec2 c=abs(n.x)>.5?p.zy:p.xy; vec2 w=floor(c*vec2(1.1,.8)); vec2 f=fract(c*vec2(1.1,.8)); float h=hash(w+id*13.+vec2(n.x*3.,n.z*5.)); if(h>.66&&f.x>.22&&f.x<.78&&f.y>.25&&f.y<.8) em=mix(vec3(1.,.60,.24),vec3(.55,.75,1.),step(.95,h))*(.5+1.2*(h-.66)); float hn=hash(id+21.); if(hn>.72&&abs(c.x-floor(c.x/9.)*9.-4.5)<.22&&c.y>2.) em+=(hn>.9?vec3(.1,.7,1.):hn>.81?vec3(1.,.2,.4):vec3(.3,1.,.5))*1.8; } }
  else if(m<15.5){ vec2 b=abs(n.y)>.6?p.xz:vec2(p.x+p.z,p.y); float row=floor(b.y/.28); vec2 f=fract(vec2(b.x/.6+.5*mod(row,2.),b.y/.28)); al=vec3(.11,.105,.10)*(.65+.6*noi(b*6.))*(step(.03,f.x)*step(.06,f.y)*.6+.4); sp=.3*wet; gl=50.; } else if(m<16.5) al=vec3(.03);
  else if(m<60.){ int k=int(m-40.+.5); al=PAL[k]; if(k==1||k==17){ sp=.5; gl=90.; } if(k==5||k==6||k==12){ sp=.18; gl=60.; } if(k==7) al*=.8+.4*step(.5,fract((p.x+p.y+p.z)*7.)); if(k==5){ sp=.35; gl=120.; } if(k==11){ al*=.6+.7*noi(vec2(p.x*2.5,(p.y+p.z)*38.)); sp=.12; } if(k==10) al*=.85+.3*step(.5,fract(p.x*3.)); if(k==16){ al=mix(al,vec3(.30,.33,.13),smoothstep(.48,.56,noi(n.xy*3.1+4.))); sp=.4; } if(k==18){ if(abs(fract(p.y*42.)-.5)<.10) al*=.5; } if(k==13) sp=.02; if(k==17){ sp=1.; gl=160.; } }
  else { int k=int(m-60.+.5); em=NEO[k]; if(k==1){ vec2 g=vec2(mod(p.x+3.,6.)-3.,p.y); float id=floor((p.x+3.)/6.); em=mix(vec3(1.,.60,.26),vec3(.75,.85,1.),step(.6,h1(id)))*(.42+.35*g.y*.4)*(1.-.75*dawn); em*=smoothstep(.02,.04,abs(abs(g.x)-.62)); float it=floor(g.x*5.); float hh=.75+.5*h1(it+id*9.); if(g.y<hh&&abs(fract(g.x*5.)-.5)<.33) em*=.22; em*=.35+.65*step(.95,g.y+.35*step(1.,mod(it,2.))); al=vec3(.02); sp=.6; gl=400.; } if(k>=3) em*=1.-.85*dawn; if(k>=4) em*=.90+.10*step(.08,hash(vec2(floor(T*14.),float(k)))); if(k==2) em*=.55; }
}
vec3 nor(vec3 p,float t){ vec2 e=vec2(max(.0008,t*.0007),0); return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x)); }
float shadow(vec3 p,vec3 l,float d){ float s=1.,t=.03; for(int i=0;i<26;i++){ float h=map(p+l*t).x; s=min(s,12.*h/t); t+=clamp(h,.02,.6); if(s<.01||t>d-.25) break; } return clamp(s,0.,1.); }
vec3 shade(vec3 p,vec3 rd,float t,float m,bool prim,out vec3 n,out float sp,out float gl){
  n=nor(p,t); vec3 al,em; surf(p,n,m,al,gl,sp,em,rd,t); if(dot(n,rd)>0.&&(m==4.||m==12.)) n=-n; vec3 c=em; float ao=prim?clamp(.30+.70*map(p+n*.12).x/.12,0.,1.)*clamp(.5+.5*map(p+n*.4).x/.4,0.,1.):.8; bool cl=m>3.5&&m<4.5;
  vec3 amb=mix(vec3(.040,.042,.065),vec3(.42,.46,.52),dawn); if(PLACE==0) amb=mix(vec3(.16,.15,.13),vec3(.34,.35,.35),dawn); if(PLACE==1) amb=vec3(.050,.055,.085)+vec3(.12,.13,.13)*dawn; c+=al*(amb*(.6+.4*n.y)+flash*vec3(.5,.6,.9)*max(.2+.8*dot(n,normalize(PLACE==1?vec3(.6,.2,.9):vec3(.3,.9,.2))),0.)*(PLACE==1?.8:1.))*ao; if(cl) c+=al*amb*.5;
  for(int i=0;i<8;i++){ if(LP[i].w<=0.) continue; vec3 l=LP[i].xyz-p; float d=length(l); l/=d; float nl=dot(n,l); float at=LP[i].w/(d*d+.15); float s=1.; if(at*max(max(LC[i].r,LC[i].g),LC[i].b)<.004) continue; if(i<2&&prim&&(nl>0.||cl)) s=shadow(p+n*.012,l,d); vec3 L=LC[i]*at; c+=al*L*(max(nl,0.)+(cl?.55*max(-nl,0.)+.12:0.))*s*mix(ao,1.,.4); vec3 h=normalize(l-rd); c+=L*sp*pow(max(dot(n,h),0.),gl)*(gl+8.)*.018*s*step(0.,nl); }
  c+=pow(1.-max(dot(n,-rd),0.),4.)*sp*sky(reflect(rd,n))*.6*(PLACE==0||PLACE==1?.25:1.); return c; }
float march(vec3 ro,vec3 rd,float tm,int N,out float m){ float t=.02; m=0.; for(int i=0;i<N;i++){ vec2 h=map(ro+rd*t); if(h.x<.0005*t+.0004){ m=h.y; return t; } t+=h.x*.95; if(t>tm) break; } return -1.; }
vec3 air(vec3 ro,vec3 rd,float t){ vec3 c=vec3(0); float k=PLACE==2?.0022:PLACE<2?.003:.0052; k*=.35+.65*rain; for(int i=0;i<8;i++){ if(LP[i].w<=0.) continue; vec3 q=ro-LP[i].xyz; float b=dot(rd,q); float s=1./sqrt(max(dot(q,q)-b*b,.012)); c+=LC[i]*LP[i].w*k*s*(atan((t+b)*s)-atan(b*s)); } return c; }
vec3 fogc(vec3 rd){ return mix(vec3(.050,.040,.062),vec3(.56,.56,.59),dawn)+flash*.25; }
vec3 fog(vec3 c,vec3 ro,vec3 rd,float t){ if(PLACE<2) return c+air(ro,rd,t); float d=PLACE==2?.011:.020; float f=1.-exp(-pow(t*d,1.35)); return mix(c,fogc(rd),f)+air(ro,rd,t); }
vec3 trace2(vec3 ro,vec3 rd){ float m; float t=march(ro,rd,60.,90,m); if(t<0.) return sky(rd); vec3 n; float a,b; return fog(shade(ro+rd*t,rd,t,m,false,n,a,b),ro,rd,t); }
float ring(vec2 p){ float o=0.; for(int i=0;i<2;i++){ vec2 g=p*(3.2+float(i)*1.7)+float(i)*31.; vec2 id=floor(g); float h=hash(id+7.); float k=T*1.7+h*9.; float a=fract(k); vec2 c=(vec2(hash(id+floor(k)),hash(id+floor(k)+40.))-.5)*.6; float d=length(fract(g)-.5-c); float r=a*.34; o+=sin(clamp((d-r)*42.,-3.14,3.14))*(1.-a)*step(1.-rain*.9,hash(id+floor(k)*3.1)); } return o; }
void main(){
  vec2 q=(gl_FragCoord.xy+jit-.5*res)/res.y*2.; vec3 rd=normalize(fwd+fov*(q.x*right+q.y*up)); float m; float t=march(cam,rd,PLACE==2?150.:70.,PLACE==2?200:190,m); vec3 c; 
  if(t<0.){ c=sky(rd); t=200.; if(PLACE==2) c=fog(c,cam,rd,120.); else if(PLACE>2) c=fog(c,cam,rd,60.); }
  else { vec3 p=cam+rd*t,n; float sp,gl; c=shade(p,rd,t,m,true,n,sp,gl); bool flat_=n.y>.8&&(m<1.5||abs(m-3.)<.1||abs(m-13.)<.1||(PLACE==0&&abs(m-45.)<.1));
    if(flat_&&sp>.02){ float rg=ring(p.xz)*rain*smoothstep(14.,3.,t); n=normalize(n+vec3(dFdx(rg),0,dFdy(rg))*0.+vec3(rg*.10*cos(p.x*50.),0,rg*.10*sin(p.z*50.))); for(int i=0;i<6;i++){ vec4 r=rip[i]; if(r.w<=0.) continue; float d=length(p.xz-r.xy); n.xz+=(p.xz-r.xy)/max(d,.02)*sin((d-r.z)*46.)*exp(-abs(d-r.z)*14.)*r.w*.16; } n=normalize(n); vec3 r=reflect(rd,n); r.y=abs(r.y)+.002; float fr=.06+.94*pow(1.-max(dot(n,-rd),0.),4.); float k=sp*clamp(fr*(gl>300.?1.6:1.1)+(gl>300.?.18:.05),0.,1.); vec3 rc=trace2(p+n*.01,normalize(r)); c=mix(c,rc,k); }
    c=fog(c,cam,rd,t); }
  col=vec4(min(c,vec3(30.)),t); }
