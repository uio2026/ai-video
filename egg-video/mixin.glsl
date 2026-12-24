#version 430
// Light to pigment, and whatever is painted by hand (the fly, the threads) before the brush goes over it.
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D A; layout(binding=1) uniform sampler2D T; uniform float expo;
void main(){ vec3 x=texture(A,uv).rgb*expo; float l=dot(x,vec3(.3,.59,.11)); x=x*(1.+l*.16)/(1.+x*.72+.02); x=pow(clamp(x,0.,1.),vec3(1./2.15)); x=mix(vec3(dot(x,vec3(.3,.59,.11))),x,1.08); vec4 u=texture(T,vec2(uv.x,1.-uv.y)); o=vec4(x*(1.-u.a)+u.rgb,1.); }
