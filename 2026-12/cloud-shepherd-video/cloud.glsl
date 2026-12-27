// The flock: blobs melted together, frayed by noise, lit by marching towards the sun.
in vec2 uv; out vec4 col; uniform vec3 cam,right,up,fwd; uniform float fov,T,seed; uniform vec2 jit; uniform sampler2D depth; uniform sampler3D nz; uniform float dens[9];
#include common
float den(vec3 p,bool fine){
  float D=0.; for(int c=0;c<9;c++){ vec4 B=bound[c]; if(B.w<=0.) continue; vec3 q=p-B.xyz; if(dot(q,q)>B.w*B.w) continue; float s=0.; float R=0.;
    for(int i=0;i<6;i++){ vec4 b=blob[c*6+i]; if(b.w<=0.) continue; vec3 v=(p-b.xyz)/b.w; float d=1.-dot(v,v)*.62; if(d>0.){ s+=d*d*1.6; R=max(R,b.w); } }
    if(s<=.001) continue; float sc=.62/pow(max(R,.05),.62); vec3 o=(p-B.xyz)*sc*.36+float(c)*.37; vec4 n=texture(nz,o+vec3(0,-T*.006,T*.004)); float f=n.x*.62+.38*(fine?texture(nz,o*2.7+vec3(T*.012,0,0)).y:.5); float e=s-.30-(1.-f)*.95; if(e>0.) D+=min(e*2.6,1.)*dens[c]/max(R,.12); }
  return D; }
float hg(float c,float g){ return (1.-g*g)/pow(1.+g*g-2.*g*c,1.5)*.0796; }
void main(){
  vec2 q=(uv*res+jit-.5*res)/res.y*2.; vec3 rd=normalize(fwd+fov*(q.x*right+q.y*up)); float far=texture(depth,uv).r; float a=1e5,b=0.;
  for(int c=0;c<9;c++){ vec4 B=bound[c]; if(B.w<=0.) continue; vec3 v=cam-B.xyz; float k=dot(v,rd),h=k*k-dot(v,v)+B.w*B.w; if(h>0.){ h=sqrt(h); if(-k+h>0.){ a=min(a,max(-k-h,0.)); b=max(b,-k+h); } } }
  b=min(b,far); if(a>=b){ col=vec4(0,0,0,1); return; }
  float mu=dot(rd,sun); float ph=mix(hg(mu,.72),hg(mu,-.18),.52)*3.0+.40; vec3 L=vec3(0); float Tr=1.; float t=a; float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+seed*.618);
  float st=max((b-a)/110.,.035); t+=st*j;
  for(int i=0;i<120;i++){ if(t>b||Tr<.012) break; vec3 p=cam+rd*t; 
    float near=1e3,rr=.6; for(int c=0;c<9;c++) if(bound[c].w>0.){ float dd=length(p-bound[c].xyz)-bound[c].w; if(dd<near){ near=dd; rr=bound[c].w; } } if(near>st*1.5){ t+=near; continue; }
    float s=min(st,rr*.055); float d=den(p,true); if(d>.002){ float od=0.,ls=rr*.07; vec3 lp=p; for(int k=0;k<6;k++){ lp+=sun*ls; od+=den(lp,k<2)*ls; ls*=1.55; } od*=4.6; float beer=exp(-od)+.32*exp(-od*.28)+.10*exp(-od*.07); float pow_=1.-.55*exp(-d*rr*1.2);
      float hgt=0.; vec3 up_=vec3(0,1,0); float oa=den(p+up_*rr*.22,false)*rr*.22+den(p+up_*rr*.5,false)*rr*.35; vec3 amb=cAmb*(.30+.95*exp(-oa*1.0)); amb+=cBounce*cSun*.12;
      vec3 S=cSun*beer*ph*pow_*.50+amb*.56; float x=exp(-d*s*5.2); L+=Tr*(1.-x)*S; Tr*=x; }
    t+=s; }
  float f=1.-exp(-pow(a*.011,1.6)); vec3 hz=sky(normalize(vec3(rd.x,.015,rd.z))); L=mix(L,hz*(1.-Tr),clamp(f,0.,1.)); col=vec4(L,Tr); }
