#version 430
// What is at this pixel: colour, direction, place, line id. Faces are drawn here, on the solid head.
in vec3 vN, vC, vW, vR; flat in float vI; flat in float vK; flat in float vG;
uniform vec3 eye; uniform sampler2D pic; uniform int hasPic; uniform vec4 F[10]; uniform float clipY;
layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; layout(location=2) out vec4 o2; layout(location=3) out vec4 o3;
const vec3 INK = vec3(.055,.05,.11);
float seg(vec2 p, vec2 a, vec2 b){ vec2 v=p-a,d=b-a; float h=clamp(dot(v,d)/dot(d,d),0.,1.); return length(v-h*d); }
float curve(vec2 p, vec2 a, vec2 b, vec2 c){ float d=1e9; vec2 q=a; for(int i=1;i<=10;i++){ float t=float(i)/10.; vec2 r=mix(mix(a,b,t),mix(b,c,t),t); d=min(d,seg(p,q,r)); q=r; } return d; }
/* F[0] eyes: half distance, height, half width, half height       F[1] look x, look y, pupil size, blink (0 open, 1 shut)
   F[2] brows: height, inner lift, outer lift, thickness            F[3] brow asymmetry, brow colour rgb
   F[4] mouth: height, half width, open, smile                      F[5] round, teeth, tongue, skew
   F[6] skin fold colour rgb, age lines                             F[7] lid colour rgb, upper lid rest
   F[8] radius used to wrap the face, cheek mark, lower lid, gap tooth   F[9] eye white rgb, lash */
void face(inout vec3 c, inout float unlit, vec3 r){
  if (r.z < 0.) return; float R=F[8].x; vec2 p=vec2(atan(r.x, r.z)*R, r.y); float w=fwidth(p.y)*.9+1e-6, L=.0052;
  for (int s=-1; s<=1; s+=2){
    vec2 e=vec2(F[0].x*float(s), F[0].y), q=p-e; q.x*=float(s); vec2 h=F[0].zw; float k=length(q/h); float d=(k-1.)*min(h.x,h.y);
    float lid=mix(mix(.95,-.95,F[7].w),-1.02,F[1].w)*h.y, low=mix(-1.05,.35,F[8].z)*h.y;       // where the lids are
    float upper=q.y-(lid-q.x*q.x*4.*(1.-F[1].w)), lower=(low+q.x*q.x*3.)-q.y;
    if (d<0.){
      vec2 pu=p-e-vec2(F[1].x,F[1].y)*h*.62; float dp=length(pu)-F[1].z;
      vec3 ec=F[9].rgb; float u=0.;
      if (dp<0.) { ec=INK; u=1.; } if (length(pu-vec2(-.3,.35)*F[1].z)<F[1].z*.3) { ec=vec3(1); u=1.; }
      if (upper>0.) { ec=F[7].rgb; u=0.; } else if (lower>0.) { ec=mix(F[7].rgb,vC,.75); u=0.; }
      if (abs(upper)<L*.75 || (abs(lower)<L*.45 && F[8].z>.02)) { ec=INK; u=1.; }
      c=ec; unlit=u;
    }
    float ring=abs(d)-L*(q.y>-.2*h.y?.7:.3); if (F[1].w>.9) ring=abs(q.y+h.y*1.02-q.x*q.x*4.*0.)-L*.8+max(0.,abs(q.x)-h.x)*2.;
    if (ring<0. ) { c=INK; unlit=1.; }
    if (F[9].w>0. && q.x>h.x*.55 && q.y>h.y*.25 && seg(q, h*vec2(.75,.7), h*vec2(1.25,1.1))<L*.55) { c=INK; unlit=1.; }
    // brow
    float as=F[3].x*float(s); vec2 b0=e+vec2(-float(s)*h.x*.95, F[2].x+F[2].y+as), b2=e+vec2(float(s)*h.x*1.15, F[2].x+F[2].z+as), b1=(b0+b2)*.5+vec2(0,.016);
    float bt=clamp((p.x-b0.x)/(b2.x-b0.x),0.,1.); if (curve(p,b0,b1,b2)<F[2].w*mix(1.,.55,bt)) { c=F[3].yzw; unlit=.0; }
    if (F[6].w>0.){ float g=curve(q, vec2(-h.x*.7,-h.y*1.25), vec2(h.x*.1,-h.y*1.65), vec2(h.x*.9,-h.y*1.2)); if (g<L*.34*F[6].w) { c=F[6].rgb; }
                    g=curve(q, vec2(h.x*1.35,h.y*.1), vec2(h.x*1.6,h.y*.15), vec2(h.x*1.8,h.y*.35)); if (g<L*.3*F[6].w) c=F[6].rgb;
                    g=curve(q, vec2(h.x*1.35,-h.y*.2), vec2(h.x*1.6,-h.y*.3), vec2(h.x*1.8,-h.y*.25)); if (g<L*.3*F[6].w) c=F[6].rgb; }
    if (F[8].y>0.) for(int i=0;i<3;i++){ vec2 a=vec2(h.x*(.35+.42*float(i)),-h.y*1.75); if (seg(q,a,a+vec2(.012,-.02))<L*.3) c=mix(c,F[6].rgb,F[8].y); }
  }
  float mw=max(F[4].y*(1.-.55*F[5].x),.004), mo=F[4].z, sm=F[4].w; vec2 m=p-vec2(0,F[4].x); float u=m.x/mw;
  if (abs(u)<1.35){
    float uc=clamp(u,-1.,1.), arch=sqrt(max(1.-uc*uc,0.)), mid=sm*uc*uc+F[5].w*uc;
    float up=mid+mo*.32*arch, lo=mid-mo*arch*(1.-.0*sm);
    if (abs(u)<1. && mo>.006 && m.y<up && m.y>lo){
      vec3 mc=vec3(.30,.05,.10); if (m.y>up-F[5].y*arch) mc=vec3(.97,.95,.9);
      if (F[8].w>.5 && m.y>up-F[5].y*arch && abs(m.x-mw*.14)<mw*.13) mc=vec3(.30,.05,.10);
      float tg=length((m-vec2(0,lo+F[5].z*.2))/vec2(mw*.62,max(F[5].z,.001))); if (tg<1.) mc=vec3(.86,.33,.34);
      c=mc; unlit=.65;
    }
    float d=min(abs(m.y-up),abs(m.y-lo)); if (abs(u)>1.) d=length(m-vec2(sign(u)*mw,mid)); if (d<L*(mo>.006?.62:.8)*(1.-.35*abs(uc))) { c=INK; unlit=1.; }
  }
}
void main(){
  if (vW.y < clipY) discard;
  vec3 c=vC; float g=vG, K=vK; if (K>1.5 && K<2.5) g=max(g,.9);
  if (hasPic==1) { vec4 t=texture(pic, vec2(vR.x, 1.-vR.y)); if (t.a<.5) discard; c*=t.rgb; }
  vec3 N=normalize(vN), V=normalize(eye-vW); if (dot(N,V)<0.) N=-N;
  float unlit=0.; if (K>3.5 && K<4.5) face(c, unlit, vR);
  o0=vec4(c, K/16.); o1=vec4(N, K>4.5&&K<5.5 ? -1. : (unlit>0. ? -unlit : g)); o2=vec4(vW, vI); o3=vec4(vR, 1);
}
