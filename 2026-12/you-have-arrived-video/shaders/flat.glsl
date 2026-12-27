#version 430
// The picture in the polished floor: simple light, no lines.
in vec3 vN, vC, vW, vR; flat in float vI; flat in float vK; flat in float vG;
uniform vec3 key, keyc, sky, ground; uniform sampler2D pic; uniform int hasPic; out vec4 o;
void main(){ if (vW.y<.004) discard; vec3 c=vC; if (hasPic==1){ vec4 t=texture(pic,vec2(vR.x,1.-vR.y)); if (t.a<.5) discard; c*=t.rgb; }
  if (vK>2.5 && vK<3.5) discard; vec3 N=normalize(vN); float d=smoothstep(.0,.15,abs(dot(N,key))); vec3 a=mix(ground,sky,N.y*.5+.5);
  o=vec4(vK>4.5&&vK<5.5 ? c : vG>0. ? c*(1.+vG) : c*(a+keyc*d*.35), 1); }
