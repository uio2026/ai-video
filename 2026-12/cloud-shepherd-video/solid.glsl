// Everything that is not cloud: sky, mountains, ground, herder, bells, flower, puddle.
in vec2 uv; layout(location=0) out vec4 col; layout(location=1) out float dep;
uniform vec3 cam,right,up,fwd; uniform float fov,T; uniform vec2 jit;
uniform int place; uniform float green,puddle,stars,wind;
uniform vec4 herd; uniform vec4 pose; uniform vec4 pose2; uniform vec3 crookTip; uniform vec4 crook0; // herd xyz+heading; pose walk,lean,sit,headyaw; pose2 headpitch,arm,visible,crookstand
uniform vec4 bell[9]; uniform vec4 flower[24]; uniform vec4 flower2[24]; uniform int nf; uniform vec4 ripple[6]; uniform float hang; uniform vec4 petal;
#include common
float h2(vec2 p){
  float n=noi(p*.35)*.5+noi(p*.9+7.)*.18;
  if(place==0){ float a=max(abs(p.y+sin(p.x*.09)*2.)-3.6,0.); return n*.6-.25-pow(a,1.45)*.2+(noi(p*.16+3.)-.5)*a*.35; }
  float r=length(p*vec2(.8,1.)); float b=n*.16-.08+smoothstep(16.,60.,r)*6.*(.3+1.1*noi(p*.05+2.));
  float q=length((p-vec2(1.05,.35))*vec2(.8,1.25)); return mix(b,0.,smoothstep(2.6,1.3,q))-.10*smoothstep(1.35,.2,q);
}
float ground(vec2 p){ float h=h2(p); float d=length(p-cam.xz); if(place==0||green>.01) h+=(noi(p*vec2(15.,17.))*.09+noi(p*41.)*.05)*smoothstep(38.,6.,d)*(place==0?1.:green*smoothstep(.9,1.6,length((p-vec2(1.05,.35))*vec2(.8,1.25)))); return h; }
float cap(vec3 p,vec3 a,vec3 b,float r){ vec3 q=p-a,c=b-a; return length(q-c*clamp(dot(q,c)/dot(c,c),0.,1.))-r; }
float cone(vec3 p,float h,float r1,float r2){ vec2 q=vec2(length(p.xz),p.y),k1=vec2(r2,h),k2=vec2(r2-r1,2.*h),ca=vec2(q.x-min(q.x,(q.y<0.)?r1:r2),abs(q.y)-h),cb=q-k1+k2*clamp(dot(k1-q,k2)/dot(k2,k2),0.,1.); return ((cb.x<0.&&ca.y<0.)?-1.:1.)*sqrt(min(dot(ca,ca),dot(cb,cb))); }
float smin(float a,float b,float k){ float h=max(k-abs(a-b),0.)/k; return min(a,b)-h*h*k*.25; }
mat2 R(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
// material: 1 ground 2 cloak 3 skin 4 hat 5 wood 6 brass 7 stem 8 petal 9 heart 10 scarf 11 boots 12 ribbon
vec2 U(vec2 a,float d,float m){ return d<a.x?vec2(d,m):a; }
vec2 man(vec3 w,vec2 r){
  vec3 p=w-herd.xyz; if(dot(p,p)>16.) return U(r,length(p)-3.,2.);
  p.xz=R(herd.w)*p.xz; float sit=pose.z,ph=pose.x; float bob=abs(sin(ph))*.045*(1.-sit);
  // boots
  for(int i=0;i<2;i++){ float s=i==0?1.:-1.; float sw=sin(ph)*s; vec3 f=mix(vec3(.02+sw*.24,.07+max(cos(ph)*s,0.)*.10,s*.13),vec3(.62,.08,s*.17),sit); vec3 q=(p-f)/vec3(1.45,1.,1.); r=U(r,(length(q)-.085)*.9,11.); if(sit<.5) r=U(r,cap(p,f+vec3(0,.05,0),vec3(0,.5,s*.1),.055),11.); }
  vec3 q=p-vec3(0,mix(.30,-.02,sit)+bob,0); q.xy=R(-pose.y*(1.-sit*.4))*q.xy;
  float fold=sin(atan(q.z,q.x)*9.)*.018*smoothstep(1.1,0.,q.y)+sin(T*2.+q.y*5.)*.014*wind;
  float body=cone(q-vec3(0,.46,0),.42,mix(.36,.47,sit),.14)-.05+fold; body=smin(body,length(q-vec3(0,.86,0))-.17,.12);
  if(sit>0.) body=smin(body,cap(q,vec3(.05,.18,0),vec3(.5,.2,0),.17),.2*sit+.001);
  r=U(r,body*.85,2.);
  vec3 sc=q-vec3(0,1.0,0); r=U(r,(length(vec2(length(sc.xz)-.12,sc.y*1.1))-.062)*.9,10.); vec3 tl=q-vec3(-.17,.88,.05); tl.xy=R(.5+sin(T*2.3)*.2*wind)*tl.xy; r=U(r,(length(max(abs(tl-vec3(0,-.14,0))-vec3(.022,.17,.05),0.))-.02)*.8,10.);
  vec3 hd=q-vec3(.02,1.2,0); hd.xz=R(pose.w)*hd.xz; hd.xy=R(-pose2.x)*hd.xy;
  r=U(r,length(hd*vec3(1.,.95,1.))-.165,3.); r=U(r,length(hd-vec3(.165,-.02,0))-.035,3.);
  vec3 ht=hd-vec3(-.01,.10,0); float brim=length(vec3(max(length(ht.xz)-.30,0.),ht.y+dot(ht.xz,ht.xz)*.28-.01,0.))-.016; float crown=cone(ht-vec3(0,.12,0),.11,.175,.10)-.03; r=U(r,smin(brim,crown,.05)*.85,4.); r=U(r,(cone(ht-vec3(0,.055,0),.022,.212,.205))*.9,10.);
  return r;
}
vec2 tools(vec3 p,vec2 r){
  if(pose2.z<.5) return r; vec3 a=crook0.xyz,b=crookTip; vec3 d=normalize(b-a);
  r=U(r,cap(p,a,b,.021),5.);                                                    // the staff
  vec3 sd=normalize(cross(d,vec3(0,0,1)+.001)); vec3 q=p-(b+sd*.13); float y=dot(q,d),x=dot(q,sd),z=length(q-d*y-sd*x); float an=atan(y,x); float ring=length(vec2(length(vec2(x,y))-.13,z))-.021; if(an<-1.0&&an>-3.0) ring=max(ring,.03+length(vec2(x,y)-.13*vec2(cos(an<-2.?-3.0:-1.0),sin(an<-2.?-3.0:-1.0)))*.5); r=U(r,ring*.8,5.);
  if(crook0.w<.5){ vec3 g=mix(a,b,.52); vec3 sh=herd.xyz+vec3(0,mix(1.08,.76,pose.z),0); r=U(r,cap(p,sh,g,.055),2.); r=U(r,length(p-g)-.062,3.); }
  return r;
}
vec2 small(vec3 p,vec2 r){
  if(petal.w>0.){ vec3 q=p-petal.xyz; q.xz=R(T*2.1)*q.xz; q.xy=R(sin(T*3.1)*.9)*q.xy; q.y-=q.x*q.x*2.; r=U(r,(length(q/vec3(.20,.03,.11))-1.)*.028*petal.w,8.); }
  for(int i=0;i<9;i++){ vec4 b=bell[i]; if(b.w<=0.) continue; vec3 q=(p-b.xyz)/b.w; float l=length(q-vec3(0,.2,0))*b.w-.42*b.w; if(l>.35){ r=U(r,l,6.); continue; }
    float rd=length(q.xz); float prof=.052+.055*smoothstep(.06,-.10,q.y)+.02*smoothstep(-.07,-.10,q.y); float s=max(abs(rd-prof+.008)-.009,abs(q.y+.02)-.085); s=min(s,length(vec3(q.x,q.y-.065,q.z)*vec3(1,1.6,1))-.055); s=min(s,length(q+vec3(0,.10,0))-.024); r=U(r,s*.7*b.w,6.); r=U(r,(length(vec2(length(q.xy-vec2(0,.115))-.022,q.z))-.007)*b.w,12.); if(b.w>1.||hang>.5) r=U(r,cap(q,vec3(0,.137,0),vec3(0,.55,0),.007)*b.w,12.); }
  for(int i=0;i<nf;i++){ vec4 f=flower[i],g=flower2[i]; float s=f.w; vec3 q=(p-f.xyz)/s; float l=length(q-vec3(0,.35,0))-.75; if(l>.4){ r=U(r,l*s,7.); continue; }
    float dr=g.x,op=g.y; q.xz=R(g.z)*q.xz; vec3 A=vec3(0),B=vec3(.03+.05*dr,.42-.10*dr,0),C=mix(vec3(.02,.74,0),vec3(.33,.30,0),dr); float d=1e3; vec3 pv=A; for(int k=1;k<=7;k++){ float u=float(k)/7.; vec3 c=mix(mix(A,B,u),mix(B,C,u),u); d=min(d,cap(q,pv,c,.013)); pv=c; } r=U(r,d*s*.9,7.);
    for(int k=0;k<2;k++){ float sg=k==0?1.:-1.; vec3 e=q-vec3(.01,.16+.05*float(k),0); e.xz=R(sg*1.2)*e.xz; e.xy=R(mix(.75,-.7,dr))*e.xy; e.x-=.13; e.y+=e.x*e.x*2.; r=U(r,(length(e/vec3(.13,.012,.042))-1.)*.012*s,7.); }
    vec3 dir=normalize(C-B); vec3 h=q-C; vec3 X=normalize(vec3(dir.y,-dir.x,0)),Z=vec3(0,0,1); h=vec3(dot(h,X),dot(h,dir),dot(h,Z)); 
    float tilt=mix(0.,.85,op); h.yz=R(-tilt*.55)*h.yz; r=U(r,(length(h/vec3(1,.7,1))-mix(.032,.058,op))*s*.8,9.);
    float an=atan(h.z,h.x),sec=6.28318/9.; float id=floor(an/sec+.5); an-=id*sec; vec3 e=vec3(cos(an)*length(h.xz),h.y,sin(an)*length(h.xz)); float ang=mix(1.35,.12,op); e.xy=R(ang)*e.xy; float L=mix(.075,.115,op); e.x-=L+.03; e.y+=e.x*e.x*1.5-abs(e.z)*.25; r=U(r,(length(e/vec3(L,.012,.045))-1.)*.0115*s,8.); }
  return r;
}
vec2 map(vec3 p){ vec2 r=vec2((p.y-ground(p.xz))*.62,1.); if(pose2.z>.5) r=man(p,r); r=tools(p,r); return small(p,r); }
vec2 obj(vec3 p){ vec2 r=vec2(1e3,0.); if(pose2.z>.5) r=man(p,r); r=tools(p,r); return small(p,r); }
float ridge(float x,float s){ float v=0.,a=.5; for(int i=0;i<5;i++){ float n=1.-abs(noi(vec2(x,s))*2.-1.); v+=a*n*n; x=x*2.03+1.7; a*=.5; } return v; }
vec3 backdrop(vec3 rd){
  vec3 c=sky(rd); float az=atan(rd.x,rd.z),el=rd.y/length(rd.xz); vec3 hz=sky(normalize(vec3(rd.x,.015,rd.z)));
  if(stars>0.&&rd.y>0.){ vec3 q=rd*230.; vec3 id=floor(q),f=fract(q)-.5; float h=hash3(id); if(h>.9955) c+=stars*2.6*vec3(.85,.9,1.)*smoothstep(.34,.0,length(f))*(.35+.65*fract(h*4177.))*smoothstep(0.,.25,rd.y); }
  for(int i=0;i<5;i++){ float k=float(i); float hgt=(place==0?mix(.15,-.03,k/4.):mix(.21,.06,k/4.))+ (ridge(az*(2.2+k*1.1)+k*13.7+cam.x*.0012*(k+1.),k*5.1)-.42)*mix(.20,.12,k/4.);
    if(el<hgt){ float fog=mix(.74,.20,k/4.); float below=(hgt-el); vec3 m=mix(cMount,cMountLit,clamp(.5+.8*(ridge(az*(9.+k*3.)+k*3.1+below*9.,k+el*23.)-.42)*exp(-below*16.)+dot(normalize(rd.xz),sun.xz)*.15,0.,1.)); if(place==0) m=mix(m,vec3(.95,.93,.96)*(cAmb+cSun*.5),smoothstep(.055,.0,below)*smoothstep(.10,.2,hgt)*.75); fog=clamp(fog+below*(place==0?2.4:.7),0.,1.); c=mix(m,hz,fog); } }
  return c;
}
vec3 nor(vec3 p,float t){ vec2 e=vec2(max(.0012,t*.0009),0); if(true){ vec2 a=map(p); return normalize(vec3(map(p+e.xyy).x,map(p+e.yxy).x,map(p+e.yyx).x)-a.x); } }
float shadow(vec3 p){ float s=1.,t=.03; for(int i=0;i<28;i++){ float h=obj(p+sun*t).x; s=min(s,9.*h/t); t+=clamp(h,.03,.4); if(s<.01||t>7.) break; } return clamp(s,0.,1.)*(1.-.62*cloudShade(p)); }
float crack(vec2 p){ vec2 n=floor(p),f=fract(p); float a=8.,b=8.; for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){ vec2 g=vec2(i,j); vec2 o=vec2(hash(n+g),hash(n+g+37.)); float d=length(g+o-f); if(d<a){b=a;a=d;}else b=min(b,d);} return b-a; }
vec3 shade(vec3 p,vec3 rd,float t,float m,bool refl){
  vec3 n=nor(p,t); vec3 al; float spec=0.,trans=0.; 
  if(m<1.5){ float q=noi(p.xz*.5)*.6+noi(p.xz*3.)*.4; vec3 gr=mix(vec3(.13,.21,.07),vec3(.34,.36,.13),q); gr=mix(gr,vec3(.46,.40,.20),smoothstep(.55,.9,noi(p.xz*.23+9.))*.6); 
    if(place==0){ al=gr; float pa=smoothstep(.9,.2,abs(p.z+sin(p.x*.09)*2.+noi(p.xz*.7)*.9-.4)); al=mix(al,vec3(.42,.33,.22),pa*.55); trans=.35; }
    else { float cr=crack(p.xz*1.7+noi(p.xz*2.)*.35); float cr2=crack(p.xz*4.6); vec3 mud=mix(vec3(.40,.235,.135),vec3(.52,.34,.205),q); float ff=exp(-t*.055); mud*=mix(1.,mix(.33,1.,smoothstep(.02,.09,cr)),ff); mud*=mix(1.,mix(.78,1.,smoothstep(.0,.06,cr2)),ff*ff); mud*=.72+.45*noi(p.xz*.13+4.); float wet=smoothstep(puddle*2.4+.02,puddle*1.1,length((p.xz-vec2(1.05,.35))*vec2(.8,1.25))+noi(p.xz*3.)*.25)*step(.001,puddle); mud*=mix(1.,.45,wet); al=mix(mud,gr,smoothstep(0.,1.,green*1.6-.6*noi(p.xz*1.1))); trans=.3*green; } n=normalize(n+vec3(0,.5,0)); }
  else if(m<2.5) al=vec3(.17,.25,.33); else if(m<3.5) al=vec3(.72,.46,.32); else if(m<4.5) al=vec3(.66,.49,.24)*(.85+.15*sin(length(p.xz-herd.xz)*190.)); else if(m<5.5) al=vec3(.34,.20,.10);
  else if(m<6.5){ al=vec3(.86,.55,.15); spec=1.; } else if(m<7.5){ al=mix(vec3(.24,.40,.12),vec3(.42,.34,.14),flower2[0].x*float(nf<2)); trans=.5; } else if(m<8.5){ al=mix(vec3(.95,.62,.50),vec3(.66,.42,.30),flower2[0].x*float(nf<2)); trans=.8; } else if(m<9.5) al=vec3(.92,.66,.14); else if(m<10.5) al=vec3(.74,.17,.10); else if(m<11.5) al=vec3(.13,.09,.07); else al=vec3(.74,.17,.10);
  float nl=dot(n,sun),sh=nl>-.2||trans>0.?shadow(p+n*.01):0.; float ao=refl?1.:clamp(.35+.65*map(p+n*.18).x/.18*1.1,0.,1.);
  vec3 c=al*(cSun*(max(nl,0.)+trans*pow(max(dot(rd,sun),0.),3.)*.9+trans*max(-nl,0.)*.45)*sh+cAmb*(.62+.38*n.y)*ao+cSun*cBounce*max(-n.y*.5+.3,0.)*.18);
  c+=pow(1.-max(dot(n,-rd),0.),4.)*cSun*.35*sh*smoothstep(-.3,.5,dot(rd,sun))*(m>1.5?1.:.25);
  if(spec>0.){ vec3 r=reflect(rd,n); c=c*.35+al*(sky(r)*.9+cSun*2.6*pow(max(dot(r,sun),0.),40.)*sh); }
  return c;
}
float march(vec3 ro,vec3 rd,float tm,out float m){ float t=.05; m=0.; for(int i=0;i<170;i++){ vec2 h=map(ro+rd*t); if(h.x<.0006*t+.0004){ m=h.y; return t; } t+=h.x; if(t>tm) break; } return -1.; }
vec3 trace(vec3 ro,vec3 rd,out float t,bool refl){
  float m; t=march(ro,rd,refl?40.:130.,m); vec3 bg=backdrop(rd); if(t<0.){ t=900.; return bg; }
  vec3 c=shade(ro+rd*t,rd,t,m,refl); float f=1.-exp(-pow(t*(place==0?.0095:.010),1.6)); if(place==0) f=max(f,smoothstep(-2.5,-11.,(ro+rd*t).y)*.97); vec3 hz=sky(normalize(vec3(rd.x,.015,rd.z))); return mix(c,hz,clamp(f,0.,1.)); }
void main(){
  vec2 q=(gl_FragCoord.xy+jit-.5*res)/res.y*2.; vec3 rd=normalize(fwd+fov*(q.x*right+q.y*up)); float t; vec3 c=trace(cam,rd,t,false); 
  if(place==1&&puddle>.001&&rd.y<0.){ float lv=-.10+.092*min(puddle,1.); float tw=(lv-cam.y)/rd.y; vec3 p=cam+rd*tw; if(tw<t&&length((p.xz-vec2(1.05,.35))*vec2(.8,1.25))<1.4){ vec3 n=vec3(0,1,0); n.xz+=(vec2(noi(p.xz*5.+T*.3),noi(p.xz*5.+T*.3+40.))-.5)*.012; for(int i=0;i<6;i++){ vec4 r=ripple[i]; float d=length(p.xz-r.xy); if(r.w>0.) n.xz+=(p.xz-r.xy)/max(d,.02)*sin((d-r.z)*70.)*exp(-abs(d-r.z)*22.)*r.w*.22; } n=normalize(n); vec3 rr=reflect(rd,n); float t2; vec3 rc=trace(p+vec3(0,.012,0),rr,t2,true); float fr=.12+.88*pow(1.-max(-dot(rd,n),0.),4.); vec3 under=c*vec3(.45,.5,.5); c=mix(under,rc,clamp(fr+.25,0.,1.)); t=tw; } }
  col=vec4(c,1.); dep=t; }
