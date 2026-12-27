in vec2 uv; out vec4 col; uniform sampler2D img,blr; uniform float frame,fade,vign,expo; uniform vec2 res; uniform vec3 fadeCol;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 aces(vec3 x){ return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec3 c=texture(img,uv).rgb; vec3 b=texture(blr,uv).rgb; c=mix(c,b,.13)+max(b-1.,0.)*.12; vec2 q=uv-.5; c*=expo*(1.-vign*dot(q,q)*1.1); c=aces(c*.82); c=pow(c,vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.22); c=mix(fadeCol,c,fade); c+=(h(gl_FragCoord.xy+mod(frame,64.)*7.3)-.5)*.016+(h(gl_FragCoord.xy*1.3+mod(frame,64.)*3.1)-.5)/255.; col=vec4(c,1.); }
