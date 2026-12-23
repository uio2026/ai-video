#version 430
in vec2 uv; out vec4 o; uniform sampler2D g1,g2; uniform vec3 eye; uniform float rad, aspect, tanf;
float h(vec2 p){ return fract(52.98*fract(dot(p,vec2(.0671,.00584)))); }
void main(){ vec4 p=texture(g2,uv); if (p.w==0.) { o=vec4(1); return; } vec3 N=texture(g1,uv).xyz; float d=length(p.xyz-eye), R=rad/(d*tanf*2.), a=h(gl_FragCoord.xy)*6.283, s=0.;
  for(int i=0;i<16;i++){ float k=(float(i)+.5)/16.; a+=2.39996; vec2 q=uv+vec2(cos(a)/aspect,sin(a))*R*sqrt(k); vec4 b=texture(g2,q); if (b.w==0.) continue; vec3 v=b.xyz-p.xyz; float l=length(v); s+=max(dot(N,v/(l+1e-4))-.12,0.)*smoothstep(rad*1.6,rad*.4,l); }
  o=vec4(clamp(1.-s/16.*2.6,0.,1.)); }
