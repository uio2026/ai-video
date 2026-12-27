#version 430
// The lens: what is out of focus, the glow round lights, the tone, a little grain
in vec2 uv; layout(location=0) out vec4 col; layout(binding=0) uniform sampler2D img; layout(binding=1) uniform sampler2D glow1; layout(binding=2) uniform sampler2D glow2; uniform vec2 res; uniform float focus,aper,expo,fade,frame,vign,sat; uniform vec3 fadeC;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 tone(vec3 x){ x*=.92; return clamp((x*(2.35*x+.04))/(x*(2.20*x+.62)+.13),0.,1.); }
void main(){ vec4 c0=textureLod(img,uv,0.); vec3 c=c0.rgb; float k=aper*abs(1./focus-1./max(c0.a,1.))*focus; float rad=min(k*res.y,22.*res.y/1080.);
 if(rad>.7){ vec3 s=c; float w=1.; float a0=h(gl_FragCoord.xy)*.0; for(int i=0;i<40;i++){ float a=a0+float(i)*2.39996,q=sqrt((float(i)+.5)/40.); vec2 o=vec2(cos(a),sin(a))*q*rad/res; vec4 t=textureLod(img,uv+o,clamp(log2(rad/4.),0.,3.)); float cr=min(aper*abs(1./focus-1./max(t.a,1.))*focus*res.y,22.*res.y/1080.); float ww=smoothstep(q*rad*.5,q*rad,cr+1.); s+=t.rgb*ww; w+=ww; } c=s/w; }
 vec3 g1=textureLod(glow1,uv,0.).rgb,g2=textureLod(glow2,uv,0.).rgb; c+=g1*.10+g2*.085; vec2 v=(uv-.5)*vec2(1.,.82); c*=1.-vign*dot(v,v)*1.5; c*=expo; c=tone(c); c=pow(c,vec3(1./2.2)); float l=dot(c,vec3(.3,.6,.1)); c=mix(vec3(l),c,sat); c=mix(fadeC,c,fade); c+=(h(gl_FragCoord.xy+mod(frame,64.)*vec2(3.7,9.1))-.5)*.010; col=vec4(c,1.); }
