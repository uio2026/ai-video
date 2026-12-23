#version 430
// Things made of light or air: cones, flashes, streaks on glass, stars, smoke. Drawn over the ink, behind what is nearer.
in vec3 vN, vC, vW, vR; flat in float vI; flat in float vK; flat in float vG;
uniform vec3 eye; uniform sampler2D g2; uniform vec2 res; uniform vec4 X; uniform float time; uniform sampler2D pic; uniform int hasPic; layout(location=0) out vec4 o; layout(location=1) out vec4 og;
float h21(vec2 p){ p=fract(p*vec2(234.34,435.345)); p+=dot(p,p+34.23); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
void main(){
  vec4 b=texture(g2,gl_FragCoord.xy/res); float d=length(vW-eye); if (b.w!=0. && length(b.xyz-eye)<d-.004) discard;
  vec2 q=vR.xy*2.-1.; float a=0.; int k=int(X.x+.5);
  if (hasPic==1) { vec4 t=texture(pic,vec2(vR.x,1.-vR.y)); o=vec4(t.rgb*vC*t.a,t.a*X.w); og=vec4(0); return; }
  if (k==0) a=pow(max(1.-length(q),0.),X.y);                                                          // soft round glow
  if (k==1) { float w=mix(X.y,1.,1.-vR.y); a=smoothstep(w,w-.12,abs(q.x))*pow(vR.y,X.z); a=floor(a*5.+.5)/5.; }   // light cone, in steps
  if (k==2) { float s=vR.x+vR.y*.6; a=step(.5,sin(s*X.y+X.z))*step(.25,fract(s*X.y*.15915+.1)); }          // streaks on glass
  if (k==3) { float t=atan(q.y,q.x), l=length(q); float s=.35+.65*step(.5,noise(vec2(t*X.y,X.z))); a=smoothstep(s,s-.02,l)*step(.18,l); }   // burst
  if (k==4) { float l=length(q); a=smoothstep(1.,.96,l)*smoothstep(X.y-.04,X.y,l); }                       // ring
  if (k==5) a=1.;
  o=vec4(vC*a*X.w,a*X.w*vG); og=vec4(vC*a*X.w*.5,0);
}
