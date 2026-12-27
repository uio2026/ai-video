// Glow, falling rain and the finish.
in vec2 uv; out vec4 col; uniform sampler2D img,blr,wide; uniform float frame,fade,expo,rain,T,near; uniform vec2 res,slant; uniform vec3 fadeCol;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
vec3 aces(vec3 x){ return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec4 s=texture(img,uv); vec3 c=s.rgb,b=texture(blr,uv).rgb,w=texture(wide,uv).rgb; c=mix(c,b,.10)+max(b-.6,0.)*.16+w*.10;
 if(rain>0.){ vec2 p=vec2(uv.x*res.x/res.y,uv.y); float a=0.; for(int i=0;i<4;i++){ float k=float(i); float dist=near+k*2.2; if(s.a<dist) continue; float z=mix(10.,34.,k/3.); vec2 q=p; q.x+=(q.y-.5)*slant.x; q.x+=T*slant.y*.1; q*=vec2(z*2.2,z*.16); q.y+=T*(9.-k*1.1)+h(vec2(floor(q.x),k))*20.; vec2 id=floor(q),f=fract(q); float r=h(id+k*37.); float on=step(1.-rain*.42,r); float x=abs(f.x-.2-.6*h(id+3.)); a+=on*smoothstep(.10,.0,x)*smoothstep(0.,.25,f.y)*smoothstep(1.,.55,f.y)*(.9-.16*k); } c+=a*(w*.85+b*.20+vec3(.010,.012,.018)); }
 vec2 q=uv-.5; c*=expo*(1.-.75*dot(q,q)); c=aces(c); c=pow(c,vec3(1./2.2)); c=mix(c,c*c*(3.-2.*c),.18); c=mix(fadeCol,c,fade); c+=(h(gl_FragCoord.xy+mod(frame,64.)*7.3)-.5)*.012; col=vec4(c,1.); }
