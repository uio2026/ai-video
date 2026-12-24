#version 430
// A golden record, from inside one groove up to the whole disc. The groove runs along x; the middle of the disc lies at (0, -R0).
in vec2 uv; layout(location=0) out vec4 col;
layout(binding=0) uniform sampler2D relH; layout(binding=1) uniform sampler2D relN; layout(binding=2) uniform sampler2D label;
layout(std430,binding=3) buffer Groove{ float W[]; };
uniform vec3 ro,R,U,F,amb,sparkC,spark; uniform vec2 fov,jit,res; uniform vec4 rect; uniform float field,frost,now,v,R0,depth,halfw,ampl,run,trail,haze,labelTurn,top; uniform int nW,relief; uniform vec3 Ld[3],Lc[3]; uniform float Lw[3];
const float REV=3.6; const vec3 GOLD=vec3(1.0,.71,.29);
float h1(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float vn(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
float w1(int k){ return k<0||k>=nW?0.:W[k]; }
vec2 wave(float tau){ float x=tau*100.; int k=int(floor(x)); float f=x-float(k); float a=w1(k-1),b=w1(k),c=w1(k+1),d=w1(k+2); float p=(d-c)-(a-b),q=(a-b)-p,r=c-a; return vec2(((p*f+q)*f+r*.5+.0)*f*1.+b+(0.),(3.*p*f+2.*q)*f+r*.5)*vec2(1.,100.); }
void polar(vec2 p,out float s,out float q,out vec2 er){ vec2 c=vec2(p.x,p.y+R0); float r=length(c); q=r-R0; s=atan(c.x,c.y)*R0; er=c/r; }
// height and slopes (along, across) of the grooves
vec3 groove(float s,float q){ float k=floor(q+.5),u=q-k; vec2 w=wave(now+s/v-k*REV)*ampl; float e=u-w.x,d=sqrt(e*e+.0025),x=1.-d/halfw,y=sqrt(x*x+.02),f=.5*(x+y),df=.5*(1.+x/y); float g=depth*df/halfw*e/d; return vec3(-depth*f,-g*w.y/v,g); }
vec4 rel(vec2 p){ vec2 a=(p-rect.xy)/rect.zw; if(relief==0||a.x<0.||a.y<0.||a.x>1.||a.y>1.) return vec4(0,0,.3,0); vec2 e=min(a,1.-a)*rect.zw; float k=smoothstep(0.,.5,min(e.x,e.y)); vec4 t=textureLod(relH,a,0.); return vec4(t.x*k,t.y*k,t.zw); }
float H(vec3 p){ float s,q; vec2 er; polar(p.xz,s,q,er); vec4 r=rel(p.xz); return (r.y<.99?groove(s,q).x*(1.-r.y):0.)+r.x; }
float Hr(vec3 p){ return rel(p.xz).x; }
vec3 fres(float c){ return GOLD+(1.-GOLD)*.45*pow(1.-clamp(c,0.,1.),5.); }
vec3 env(vec3 r,float rough,float sh){ float a=rough*rough*.62; vec3 c=amb*(.35+.65*smoothstep(-.2,.9,r.y))+amb*1.6*exp(-r.y*r.y*9.); for(int i=0;i<3;i++){ float w=Lw[i]*Lw[i],k=w+a; c+=Lc[i]*w/k*exp(-(1.-dot(r,Ld[i]))/k)*(i==0?sh:1.); } return c; }
vec3 metal(vec3 n,vec3 V,float rough,float sh){ return env(reflect(-V,n),rough,sh)*fres(dot(n,V)); }
vec3 lamp(vec3 p,vec3 n,vec3 V,float rough,vec3 L,vec3 c){ float d2=dot(L,L); L/=sqrt(d2); vec3 h=normalize(L+V); float a=rough*rough,nh=max(dot(n,h),0.),D=a*a/(3.1416*pow(nh*nh*(a*a-1.)+1.,2.)); float nl=max(dot(n,L),0.); return c*(GOLD*(D*.30+.10))*nl/(d2+.06); }
vec3 stars(vec3 d){ vec3 a=abs(d); vec2 q=d.xz/(a.y+.3)*70.; vec2 i=floor(q); float r=h1(i); vec2 c=i+.5+.6*(vec2(h1(i+3.),h1(i+7.))-.5); return vec3(.9,.93,1.)*step(.965,r)*exp(-dot(q-c,q-c)*30.)*.5*h1(i+11.); }
void main(){
 vec2 n2=((gl_FragCoord.xy+jit)/res*2.-1.)*fov; vec3 rd=normalize(F+R*n2.x+U*n2.y); float pix=2.*fov.y/res.y; float far=ro.y>70.?1.:0.; float t=0.; bool hit=false; vec3 p;
 if(far>.5){ t=-ro.y/rd.y; hit=rd.y<0.; }
 else { if(ro.y>top) t=rd.y<0.?(ro.y-top)/-rd.y:1e5; float pt=t; for(int i=0;i<150;i++){ p=ro+rd*t; float h=H(p),d=p.y-h; if(d<.0008*t){ hit=true; break; } if(p.y>top&&rd.y>0.||t>900.) break; pt=t; t+=max(d*.42,.0025*t*.6+.002); } if(hit){ for(int i=0;i<6;i++){ float m=.5*(pt+t); p=ro+rd*m; if(p.y<H(p)) t=m; else pt=m; } } else if(rd.y<0.&&t<900.){ t=-ro.y/rd.y; hit=true; } }
 vec3 c=vec3(0); float dist=hit?t:900.; p=ro+rd*t; vec3 V=-rd;
 float s,q; vec2 er; polar(p.xz,s,q,er); float r=q+R0; if(hit&&r>R0+62.) hit=false;
 if(hit){
  vec4 rl=rel(p.xz); vec2 a=(p.xz-rect.xy)/rect.zw; vec4 rn=rl.y>0.||rl.x>0.?textureLod(relN,a,0.):vec4(0,0,1,0); vec4 rq=relief>0&&a.x>0.&&a.y>0.&&a.x<1.&&a.y<1.?textureLod(relN,a,0.):vec4(0); float fp=t*pix/max(-rd.y,.06); float lod=smoothstep(.10,.26,fp)*(1.-rl.y);
  vec2 et=vec2(er.y,-er.x); vec3 g=groove(s,q)*(1.-rl.y); float label_=1.-step(330.,r); float gap=0.; for(int i=0;i<5;i++) gap=max(gap,smoothstep(4.,2.5,abs(r-(430.+112.*float(i)+9.*float(i*i%3)))))*step(60.,ro.y); if(label_>.5||r>R0+52.) { g=vec3(0); lod=0.; }
  float sc=vn(vec2((s+run)*.55,q*34.))-.5; float sc2=vn(vec2((s+run)*3.,q*90.))-.5; float deep=-g.x/depth; vec2 gr=et*g.y+er*g.z*(1.-lod*0.); gr+=er*(sc*.10+sc2*.05)*(1.-rl.y)*(1.-smoothstep(.02,.12,fp)); gr=mix(gr,rn.xy,rl.y)+rn.xy*(1.-rl.y);
  if(rl.y>.5) gr+=(vec2(vn(p.xz*26.),vn(p.xz*26.+9.))-.5)*.035*smoothstep(.06,.02,fp);
  vec3 n=normalize(vec3(-gr.x,1.,-gr.y)); float rough=mix(.24+.10*sc,rl.z+.04,rl.y);
  // does the lamp reach this place?
  float sh=1.; if(far<.5){ float tt=.03; for(int i=0;i<26;i++){ vec3 e=p+vec3(0,.01,0)+Ld[0]*tt; float d=e.y-(fp<.3?H(e):Hr(e)); sh=min(sh,.5+.5*d/(tt*.11+.004)); tt+=max(.035,tt*.20); if(e.y>top||sh<=0.) break; } sh=smoothstep(0.,1.,clamp(sh,0.,1.)); }
  float ao=mix(1.-.72*deep,rn.z,rl.y); vec3 near_=metal(n,V,rough,sh)*mix(ao,1.,.15); near_*=mix(field,1.,rl.y); float fr=smoothstep(.16,.28,rl.z); near_+=rl.y*fr*GOLD*vec3(1.,.93,.80)*(frost*Lc[0]*pow(max(dot(n,Ld[0]),0.),1.2)*sh+frost*.55*Lc[2]*max(dot(n,Ld[2]),0.)*rn.z+frost*.9*Lc[1]*max(dot(n,Ld[1]),0.));
  if(lod>0.){ vec3 e3=vec3(er.x,0,er.y); float k=depth/halfw*.62; float fl=mix(1.-2.*halfw,1.,gap); vec3 m=vec3(0); for(int i=0;i<3;i++){ float w=(float(i)+.5)/3.; m+=(metal(normalize(vec3(0,1,0)+e3*k*w),V,.34,1.)+metal(normalize(vec3(0,1,0)-e3*k*w),V,.34,1.))/6.; } m=m*(1.-fl)*.75*field+metal(normalize(vec3(sc*.02,1,0)),V,.22,1.)*fl; near_=mix(near_,m,lod); }
  if(label_>.5){ vec2 d=vec2(p.x,p.z+R0); float ca=cos(labelTurn),sa=sin(labelTurn); vec2 b=vec2(ca*d.x+sa*d.y,-sa*d.x+ca*d.y)/660.+.5; vec2 e=vec2(1./2048.); float h0=textureLod(label,b,.5).r; vec2 gd=vec2(textureLod(label,b+vec2(e.x,0),.5).r-textureLod(label,b-vec2(e.x,0),.5).r,textureLod(label,b+vec2(0,e.y),.5).r-textureLod(label,b-vec2(0,e.y),.5).r)*2.4; gd=vec2(ca*gd.x-sa*gd.y,sa*gd.x+ca*gd.y); float rim=exp(-pow((r-322.)/4.,2.)); near_=metal(normalize(vec3(-gd.x,1.,-gd.y)+vec3(er.x,0,er.y)*rim*.8),V,mix(.40,.26,h0),1.)*(1.+.55*h0); if(r<13.) near_=vec3(0); else if(r<19.) near_*=.4; }
  if(r>R0+52.) near_*=1.5*exp(-pow((r-R0-57.)/4.,2.))+.4; c=near_;
  // the hello lights the walls it passes
  if(sparkC.b>0.&&far<.5){ vec3 L=spark-p; float d=length(L); if(d<26.){ float vis=1.; for(int i=1;i<9;i++){ vec3 e=p+vec3(0,.012,0)+L*(float(i)/9.); vis=min(vis,.5+(e.y-H(e))*14./(1.+d)); } vis=clamp(vis,0.,1.); c+=lamp(p,n,V,max(rough,.36),L,sparkC)*vis*(.25+.75*ao)*(1.-.7*lod); } }
  if(rl.y>0.){ if(rl.w>0.) c=c*(1.-.5*min(rl.w,1.))+vec3(1.,.50,.13)*rl.w*2.1*(.55+.45*pow(max(n.y,0.),6.)); else c+=vec3(.25,.50,1.)*-rl.w*5.; } c+=vec3(1.,.62,.25)*rq.w*.10*GOLD*(.5+.5*n.z)*mix(.3,1.,rl.y);
  c*=exp(-max(t-30.,0.)*haze); }
 else c=far>.5||rd.y>0.?stars(rd)*(.6+.4*far):vec3(0);
 if(sparkC.b>0.){ float z=dot(spark-ro,rd); float seen=smoothstep(-.25,.25,dist-z+.3); if(z>0.){ float d=length(ro+rd*z-spark); float w=max(.035,z*pix*1.3); c+=sparkC*(.9*exp(-d*d/(w*w))*9.+.010*z*z/(z*z+4.)/(d*d*30./(z*.06+.4)+.02)*.5)*seen; } for(int i=1;i<14;i++){ vec3 q3=spark-vec3(float(i)*trail,0,0); float a=q3.x; q3.z+=(sqrt(max(R0*R0-a*a,0.))-R0); z=dot(q3-ro,rd); if(z>0.&&z<dist+.4&&trail>0.){ float d=length(ro+rd*z-q3); float w=max(trail*.55,z*pix*1.5); c+=sparkC*exp(-d*d/(w*w))*.35*pow(1.-float(i)/14.,2.); } } }
 col=vec4(c,max(dist,.05)); }
