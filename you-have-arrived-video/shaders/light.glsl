#version 430
// Light in flat steps, hard shadows, hatching where it is dark, and the reflection in the floor.
in vec2 uv; layout(location=0) out vec4 o; layout(location=1) out vec4 og;
uniform sampler2D g0,g1,g2,g3,ao,mir,s0,s1,s2,s3; uniform vec3 eye,sky,ground,fogc,shade; uniform vec2 fog; uniform vec4 rim; uniform vec3 rimc;
uniform int nL; uniform vec4 Lp[8], Ld[8], Lc[8], La[8]; uniform mat4 Lm[4]; uniform float hatch, wet, time, pxang;
float h21(vec2 p){ p=fract(p*vec2(234.34,435.345)); p+=dot(p,p+34.23); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
float tap(int i, vec2 p){ return i==0?texture(s0,p).r:i==1?texture(s1,p).r:i==2?texture(s2,p).r:texture(s3,p).r; }
float shadow(int i, vec3 P, vec3 N, float slope){
  vec4 q=Lm[i]*vec4(P+N*.012*(1.+2.*slope),1); if (q.w<=0.) return 0.; vec3 c=q.xyz/q.w*.5+.5; if (any(lessThan(c.xy,vec2(0)))||any(greaterThan(c.xy,vec2(1)))) return 1.;
  float s=0., px=1./2048.; for(int y=0;y<2;y++) for(int x=0;x<2;x++) s+=step(c.z-.0006, tap(i,c.xy+(vec2(x,y)-.5)*px)); return s*.25; }
float lines(vec3 r, vec3 dir, float sp, float w){ float s=dot(r,dir)/sp; s+=(noise(r.xy*2.3+r.zz*1.7)-.5)*.35; float f=abs(fract(s)-.5)*2.; return smoothstep(w+.18,w-.02,f); }
void main(){
  vec4 a=texture(g0,uv), n=texture(g1,uv), p=texture(g2,uv), r=texture(g3,uv); og=vec4(0,0,0,1);
  if (p.w==0.) { o=vec4(fogc,0); return; }
  float K=floor(a.a*16.+.5), dist=length(p.xyz-eye); vec3 c=a.rgb, N=n.xyz, V=normalize(eye-p.xyz);
  if (K==5.) { o=vec4(c,1); return; }
  if (n.w>0.) { o=vec4(c*(1.+n.w*.6),1); og=vec4(c*n.w,1); return; }
  float A=texture(ao,uv).r; vec3 amb=mix(ground,sky,N.y*.5+.5), L=vec3(0); float key=0., hi=0.;
  for (int i=0;i<nL;i++){
    vec3 l; float at=1.;
    if (Lp[i].w<.5) l=-Ld[i].xyz; else { vec3 d=Lp[i].xyz-p.xyz; float dd=length(d); l=d/dd; at=clamp(1.-dd/La[i].z,0.,1.); at=at*at*(3.-2.*at);
      if (Lp[i].w>1.5) { float cs=dot(-l,Ld[i].xyz); at*=smoothstep(La[i].x,La[i].y,cs); }
      at=mix(at, (floor(at*3.+(noise(p.xz*5.+p.yy*4.)-.5)*.16+.5))/3., .55); }
    float d=dot(N,l); int si=int(La[i].w); float sh=1.; if (si>=0 && d>0. && at>0.) sh=shadow(si,p.xyz,N,1.-d);
    float q=smoothstep(.03,.10,d)*(.82+.18*smoothstep(.45,.52,d))*sh*at; L+=Lc[i].rgb*q; if (i==0) key=q; 
    if (K==1.) { vec3 H=normalize(l+V); float s=pow(max(dot(N,H),0.),Lc[i].w>0.?Lc[i].w:60.); hi=max(hi,smoothstep(.45,.6,s)*sh*at*min(1.,dot(Lc[i].rgb,vec3(.4)))); }
  }
  vec3 lit=amb*mix(.55,1.,A)+L*mix(.8,1.,A); vec3 col=c*lit; float tone=dot(lit,vec3(.3,.5,.2));
  if (n.w<0.) col=mix(col, c*mix(1.,.85+.15*tone,.5), -n.w);
  // hatching, in the object's own rest coordinates, at a spacing that suits the distance
  if (hatch>0. && n.w>=0.) {
    float sp=dist*pxang*9.; float lv=exp2(floor(log2(sp/.01)+.5))*.01; float dk=clamp(1.-tone/ .95,0.,1.); dk=max((dk-.18)*.62, 1.-A*1.02);
    vec3 dir=normalize(vec3(.62,.72,.33)); float m=0.; m=max(m,lines(r.xyz,dir,lv,.34*smoothstep(.30,.62,dk))*step(.30,dk)); m=max(m,lines(r.xyz,normalize(vec3(-.55,.8,.25)),lv,.3*smoothstep(.62,.95,dk))*step(.62,dk));
    if (K==3.) m*=.35; col*=1.-m*hatch*(K==4.?.30:.42)*exp(-dist*.05); }
  if (K==1.) col=mix(col, vec3(1.0,.98,.93)*max(tone,.75), hi*.8);
  if (K==3.) { vec2 q=vec2(uv.x,uv.y)+vec2(noise(p.xz*3.)-.5, noise(p.zx*3.+9.)-.5)*.006/(1.+dist*.2); vec3 R=vec3(0); for(int i=0;i<5;i++) R+=texture(mir,q+vec2(0,-.004*float(i))).rgb*.2;
    float fr=pow(1.-max(dot(N,V),0.),3.); col=mix(col, R, wet*(.28+.6*fr)); }
  if (rim.w>0.) { float f=1.-max(dot(N,V),0.); float e=smoothstep(rim.w,rim.w+.04,f)*smoothstep(.0,.1,dot(N,rim.xyz)); if (K!=3.) col+=rimc*e*(c*.7+.3); }
  col=mix(col,fogc,clamp((dist-fog.x)/fog.y,0.,1.)*fog.y/(fog.y+1e-6)*step(.5,fog.y)); o=vec4(col*shade,1);
}
