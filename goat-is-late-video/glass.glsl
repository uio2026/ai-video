#version 430
// The window: wooden lattice, sheets of paper that curl, frosted glass, and the night behind it. Units: one is a pixel of a full view of one window; z points into the room.
in vec2 uv; layout(location=0) out vec4 col; const int NL=3;
layout(binding=0) uniform sampler2D L0; layout(binding=1) uniform sampler2D L1; layout(binding=2) uniform sampler2D L2; layout(binding=3) uniform sampler2D B0; layout(binding=4) uniform sampler2D B1; layout(binding=5) uniform sampler2D B2;
layout(binding=6) uniform sampler2D wood; layout(binding=7) uniform sampler2DArray ice; layout(binding=8) uniform sampler2D bg;
uniform vec3 ro,R,U,F; uniform vec2 fov,jit,res; uniform vec4 rect,worldR; uniform float time,room,day,grow,flare,iceAmt; uniform vec4 lamp; uniform vec3 lampC; uniform float lit[12]; uniform int used; uniform vec3 key; uniform vec4 breath; uniform float bgGain;
const float HM=96.,WD=30.;
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float n1(vec2 p){ vec2 a=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(a),h1(a+vec2(1,0)),f.x),mix(h1(a+vec2(0,1)),h1(a+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n1(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.; a*=.5; } return s/.96875; }
vec4 lay(int k,vec2 q,float l){ vec2 t=(q-rect.xy)/rect.zw; if(any(lessThan(t,vec2(0)))||any(greaterThan(t,vec2(1)))) return vec4(0); return k==0?textureLod(L0,t,l):k==1?textureLod(L1,t,l):textureLod(L2,t,l); }
vec4 blr(int k,vec2 q){ vec2 t=(q-rect.xy)/rect.zw; return k==0?textureLod(B0,t,0.):k==1?textureLod(B1,t,0.):textureLod(B2,t,0.); }
float hgt(int k,vec2 q,float old){ vec4 b=blr(k,q); return b.b>.0006?b.a/b.b*HM:old; }      // how high the sheet stands around here
float wd(vec2 q){ return textureLod(wood,(q-worldR.xy)/worldR.zw,0.).r; }
float wh(vec2 q){ float d=wd(q); return d<=0.?0.:WD*(.62+.38*smoothstep(0.,4.5,d))-smoothstep(5.,8.,d)*2.2*smoothstep(13.,8.,d); }
// how far the paper stands off the glass here: the height it was drawn at, and the curl of its edges and thin parts
float ph(int k,vec2 q,out vec4 s){ s=lay(k,q,0.); vec2 b=blr(k,q).rg; float a=max(s.a,.02); float e=1.-smoothstep(.50,.98,b.r),e2=1.-smoothstep(.35,.95,b.g); float g=s.r/a; return s.g/a*HM+(e*(.6+5.2*g)+e2*(.3+7.5*g*g)+2.2*(n1(q*.021+3.)-.5)*(1.-e))*1.25; }
float shade(vec2 q,float z,vec3 l){      // shadow of paper and wood towards the lamp of the room
 float occ=0.; vec2 d=l.xy/l.z; for(int k=0;k<used;k++){ float dz=12.; for(int i=0;i<4;i++) dz=max(hgt(k,q+d*dz,dz-2.+z)+2.-z,0.); if(dz<2.6) continue; float o=0.,rad=dz*.24,lo=clamp(log2(1.+dz*.22*2304./rect.z),0.,5.); for(int i=0;i<6;i++){ float a=float(i)*1.0472+.4; o+=lay(k,q+d*dz+vec2(cos(a),sin(a))*rad*(i%2==0?1.:.5),lo).a/6.; } occ=max(occ,o*smoothstep(2.6,5.,dz)*mix(1.,.72,smoothstep(20.,80.,dz))); }
 float w=0.; for(int i=1;i<=5;i++){ float u=float(i)/5.; float zz=z+(WD-z)*u; if(z<WD-1.) w=max(w,smoothstep(-1.5-7.*u,2.+6.*u,wd(q+d*(zz-z)))*(1.-.25*u)); } return (1.-.80*occ)*(1.-.72*w); }
float under(int k,vec2 q,float z){ float o=1.; for(int j=k+1;j<used;j++){ vec2 u=q+key.xy/key.z*9.; float a=blr(j,u).g,hh=hgt(j,u,0.); o*=1.-.60*smoothstep(.02,.48,a)*(1.-.85*smoothstep(.50,.74,a))*smoothstep(6.,16.,hh-z); } return o; }
float paneLit(vec2 q){ float s=0.; if(abs(q.x)<960.&&abs(q.y)<540.) { int c=int(floor((q.x+960.)/384.)),r=int(floor((q.y+540.)/360.)); int i=r==0?(c==0?10:c==1?11:c-2):r==2?(8-c):c==4?3:c==0?9:-1; if(i>=0) s=lit[i]; } return s; }
vec3 frostN(vec2 q,out vec4 f){ float n=floor((1080.-q.x)/2160.); vec2 t=vec2((q.x+2160.*n+960.)/1920.,(q.y+540.)/1080.); float l=max(log2(rect.z/res.x*1.6),0.); vec2 e=vec2(1.2)/vec2(1920.,1080.); f=textureLod(ice,vec3(t,n),l); if(t.x<0.||t.x>1.||t.y<0.||t.y>1.) f=vec4(0); float a=textureLod(ice,vec3(t+vec2(e.x,0),n),l).g,b=textureLod(ice,vec3(t+vec2(0,e.y),n),l).g; return vec3((f.g-a)*1.6,(f.g-b)*1.6,1.); }
vec3 behind(vec2 q,vec3 rd,float l){ vec2 s=vec2(dot(rd,R)/fov.x,dot(rd,U)/fov.y)/dot(rd,F)*.5+.5; return textureLod(bg,clamp(s,.002,.998),l).rgb*bgGain; }
const vec3 RED=vec3(.43,.018,.020);
vec3 roomC(){ return mix(vec3(1.0,.66,.36)*.40,vec3(.95,.93,.95)*.62,day)*room; }
vec3 glassC(vec2 q,vec3 rd){
 vec4 f; vec3 fn=frostN(q,f); float br=breath.w*smoothstep(breath.z,breath.z*.45,length((q-breath.xy)*vec2(1.,1.25))+18.*fbm(q*.04)-9.); float mlt=clamp(1.-br,0.,1.); float on=smoothstep(0.,.06,grow-f.a*.93); float I=f.r*on*mlt*iceAmt, g=f.b*mlt*iceAmt*smoothstep(0.,.3,grow); float cov=clamp(I*.86+g*.42+.045,0.,1.);
 vec3 clear=behind(q,rd+vec3(-fn.xy*I*.10,0.),3.3+br*1.4), scat=behind(q,rd,5.8)*.30+behind(q,vec3(0.,0.,-1.),7.)*.23; float lt=paneLit(q); vec3 gold=vec3(1.0,.50,.13);
 vec2 dc=abs(fract((q+vec2(960.,540.))/vec2(384.,360.))-.5); float fall=mix(1.15,.62,smoothstep(.15,.5,max(dc.x,dc.y)));
 vec3 nn=normalize(vec3(fn.xy*1.4*I+(vec2(h1(floor(q*2.)),h1(floor(q*2.)+7.))-.5)*g*.5,1.)); float gl=max(dot(nn,normalize(vec3(-.45,-.62,.45))),0.); vec3 sky=mix(vec3(.20,.33,.62),vec3(.78,.80,.95),day);
 float rb=mix(1.,.45+.95*f.g,I); vec3 ice_=scat*rb+sky*(.010+.13*pow(gl,3.)*I)*(1.+5.*day)*mlt; ice_+=roomC()*.54*(.25+.9*gl)*rb*shade(q,0.,key);
 vec3 c=mix(clear*.92,ice_,cov); c+=gold*lt*(cov*(.40+.62*gl*I+.26*g)*fall+.05*fall); 
 vec3 dl=vec3(lamp.xy-q,lamp.z); float ll=dot(dl,dl); c+=lampC*lamp.w*(cov*.9+.08)*2600./(ll+2600.)*(.45+.55*gl)*.55; c+=lampC*lamp.w*.10*exp(-sqrt(ll)/210.); c+=gold*flare*(cov*.75+.65);
 vec3 rf=reflect(rd,vec3(0,0,1)); c+=roomC()*(.012+.05*pow(max(dot(normalize(rf),normalize(vec3(.32,-.30,.9))),0.),60.))*(1.-cov)*(.02+.98*pow(1.-abs(rd.z),3.)+.35); return c; }
void main(){
 vec2 p=(uv*2.-1.+jit*2./res)*fov; vec3 rd=normalize(F+R*p.x+U*p.y); vec3 l=normalize(key); float zt=0.;
 // the wood: walk down from its front to the glass
 float hitW=-1.; vec3 pw=vec3(0); { float t0=(WD-ro.z)/rd.z,t1=(0.-ro.z)/rd.z; float a=t0; for(int i=0;i<=22;i++){ float t=mix(t0,t1,float(i)/22.); vec3 q=ro+rd*t; if(wh(q.xy)>=q.z-.01&&wd(q.xy)>0.){ float lo=a,hi=t; for(int j=0;j<5;j++){ float m=.5*(lo+hi); vec3 s=ro+rd*m; if(wh(s.xy)>=s.z-.01&&wd(s.xy)>0.) hi=m; else lo=m; } hitW=hi; pw=ro+rd*hi; break; } a=t; } }
 vec3 acc=vec3(0); float tr=1.; float depth=0.; bool wDone=false;
 // paper, front sheet first
 for(int k=used-1;k>=0;k--){
  vec4 s; float h=6.; vec3 q; for(int i=0;i<4;i++){ q=ro+rd*((h-ro.z)/rd.z); h=hgt(k,q.xy,h); } q=ro+rd*((h-ro.z)/rd.z); float zb=h; h=ph(k,q.xy,s);
  if(s.a<.004) continue; if(hitW>0.&&zb<pw.z-.5) continue;
  float px=rect.z/2304.; vec4 s1,s2; float e=max(px*1.2,.9); float hx=ph(k,q.xy+vec2(e,0),s1),hy=ph(k,q.xy+vec2(0,e),s2); vec2 gr=vec2(s1.a>.5?(hx-h)/e:0.,s2.a>.5?(hy-h)/e:0.); gr=clamp(gr,-1.4,1.4);
  float a=max(s.a,.02),grain=s.r/a,tilt=s.b/a-.5; vec3 n=normalize(vec3(-gr*1.15+vec2(tilt*2.6,tilt*1.1)+(vec2(n1(q.xy*.9),n1(q.xy*.9+9.))-.5)*.10,1.));
  float sh=shade(q.xy,h,l); float df=max(dot(n,l),0.); vec3 alb=RED*(.42+1.05*grain)*(.90+.20*n1(q.xy*vec2(1.6,.5)));
  vec3 c=alb*roomC()*(pow(df,1.6)*1.75*sh+.12); c+=roomC()*.045*pow(max(dot(reflect(rd,n),l),0.),14.)*sh;
  // light from outside comes through: a little everywhere, much where a pane is lit
  float lt=paneLit(q.xy); vec3 back=behind(q.xy,rd,5.5)*.85+vec3(1.,.55,.20)*(lt*.42+flare*1.3)+vec3(.05,.07,.13)*.6; c+=back*vec3(.42,.019,.018)*(.55+.8*grain);
  vec3 dl=vec3(lamp.xy-q.xy,lamp.z+6.-h); float ll=dot(dl,dl); vec3 ln=dl/sqrt(ll+1.); float lf=lamp.w*7000./(ll+5200.); c+=lampC*lf*(alb*(max(dot(n,ln),0.)*.8+.16)+vec3(.42,.02,.01)*.13);
  float la=lay(k,q.xy+l.xy*px*2.6,0.).a, lb=lay(k,q.xy-l.xy*px*2.6,0.).a; c+=(roomC()*.55+lampC*lf*.4)*vec3(1.,.42,.36)*clamp(lb-la,0.,1.)*0.+(roomC()*sh+back)*vec3(.95,.30,.24)*clamp(s.a-la,0.,1.)*.22; c*=1.-.35*clamp(s.a-lb,0.,1.);
  c*=under(k,q.xy,zb); acc+=tr*s.a*c; tr*=1.-s.a; if(tr<.004) break; }
 if(tr>.004){ vec3 c;
  if(hitW>0.){ float e=1.3; float d0=wd(pw.xy); vec2 g=vec2(wd(pw.xy+vec2(e,0))-wd(pw.xy-vec2(e,0)),wd(pw.xy+vec2(0,e))-wd(pw.xy-vec2(0,e))); g=length(g)>1e-4?normalize(g):vec2(0,1); float side=smoothstep(WD*.80,WD*.55,pw.z); vec2 along=vec2(-g.y,g.x); vec2 hg=vec2(wh(pw.xy+vec2(1.,0))-wh(pw.xy-vec2(1.,0)),wh(pw.xy+vec2(0,1.))-wh(pw.xy-vec2(0,1.)))*.5; vec3 n=normalize(mix(normalize(vec3(-hg*.8,1.)),vec3(-g,.12),side));
   vec2 gp=vec2(dot(pw.xy,along)*.012,dot(pw.xy,g)*.30+pw.z*.2); float gn=fbm(gp*vec2(1.,1.3)+3.); float ln=smoothstep(.42,.60,fbm(gp*vec2(.7,3.4)+11.)); vec3 alb=mix(vec3(.085,.030,.013),vec3(.165,.064,.026),gn)*(1.-.38*ln); float sh=shade(pw.xy,pw.z+.5,l); c=alb*roomC()*(max(dot(n,l),0.)*1.75*sh+.10)+roomC()*.05*pow(max(dot(reflect(rd,n),l),0.),24.)*sh;
   vec3 amb=behind(pw.xy,vec3(0,0,-1.),6.5); float lt=max(paneLit(pw.xy-g*16.),0.); c+=side*(amb*.55+vec3(1.,.52,.16)*(lt*.5+flare*1.2))*(1.-pw.z/WD*.6)*.5; vec3 dl=vec3(lamp.xy-pw.xy,lamp.z-pw.z+8.); float ll=dot(dl,dl); c+=lampC*lamp.w*9000./(ll+9000.)*alb*2.2*(max(dot(n,dl/sqrt(ll+1.)),0.)*.9+.25);
   c+=vec3(.30,.38,.55)*.05*smoothstep(3.,0.,d0)*(1.-side);
  } else { vec3 q=ro-rd*(ro.z/rd.z); c=glassC(q.xy,rd)*mix(1.,under(-1,q.xy,0.),.45); }
  acc+=tr*c; }
 // the lantern itself shines, in front of everything
 vec3 qz=ro+rd*((12.-ro.z)/rd.z); float r=length(qz.xy-lamp.xy); acc+=lampC*lamp.w*(.040*exp(-r/80.)+.012*exp(-r/300.));
 col=vec4(max(acc,0.),-dot(ro,F)*0.+dot((ro+rd*(-ro.z/rd.z))-ro,F)); }
