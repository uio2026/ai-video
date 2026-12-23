#version 430
// The lines: wherever ids, places or directions break. Near things get a thick pen, far things a thin and paler one.
in vec2 uv; layout(location=0) out vec4 o; layout(location=1) out vec4 og; uniform sampler2D col,glow,g0,g1,g2; uniform vec3 eye, inkc, fogc; uniform vec2 res; uniform float pen, time, near;
float h21(vec2 p){ p=fract(p*vec2(234.34,435.345)); p+=dot(p,p+34.23); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
void main(){
  vec2 f=gl_FragCoord.xy; float bo=floor(time*6.); vec2 wob=(vec2(noise(f*.028+bo*17.),noise(f*.028+40.+bo*13.))-.5)*2.2;
  vec2 u=(f+wob)/res; vec4 p=texture(g2,u), n=texture(g1,u); float K=floor(texture(g0,u).a*16.+.5); float d0=p.w==0.?1e4:length(p.xyz-eye);
  float w=pen*(.72+.56*noise(f*.011+3.)); float e=0., dn=d0;
  for (int k=0;k<2;k++) for(int i=0;i<12;i++){ float a=float(i)*.5236+float(k)*.26; float rr=k==0?w:w*.5; vec2 off=vec2(cos(a),sin(a))*rr;
    vec4 q=texture(g2,u+off/res); float d1=q.w==0.?1e4:length(q.xyz-eye), dm=min(d0,d1); float t=clamp(near/dm,.38,1.5); if (rr>w*t) { off*=t; q=texture(g2,u+off/res); d1=q.w==0.?1e4:length(q.xyz-eye); dm=min(d0,d1); }
    float hit=0.; if (abs(q.w-p.w)>.05) hit=1.; else if (p.w!=0.) { vec4 m=texture(g1,u+off/res); vec3 v=q.xyz-p.xyz; float dd=abs(dot(n.xyz,v)); if (dd>.03*dm*.5+.02 && dd>length(v)*.6) hit=1.; else if (k==1 && dot(n.xyz,m.xyz)<(K==4.?.80:.55)) hit=.75; }
    if (hit>0.) { float K2=floor(texture(g0,u+off/res).a*16.+.5); if (K==5.&&K2==5.) hit=0.; if (max(n.w,texture(g1,u+off/res).w)>1.5) hit*=.25; }
    if (hit>e) { e=hit; dn=dm; } else if (hit>0.) dn=min(dn,dm); }
  vec3 c=texture(col,uv).rgb; float far=clamp(1.-exp(-(dn-near)*.022),0.,.8); vec3 ik=mix(inkc,fogc*.55,far); o=vec4(mix(c,ik,e*(1.-far*.35)),1); og=texture(glow,uv)*(1.-e);
}
