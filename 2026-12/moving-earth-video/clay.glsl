// Modelling clay under one soft lamp: a globe on a turntable.
in vec2 uv; layout(location=0) out vec4 col; layout(location=1) out float dep;
uniform vec3 cam,right,up,fwd; uniform float fov,T; uniform vec2 jit,res; 
uniform sampler2D landA,landB; uniform float landU,spin,tilt,relief; uniform vec3 key; uniform sampler2D pins; uniform float pinA,indA; 
float hash(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float noi(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
// thumbprints: here and there a finger has pressed, and its ridges stayed
float prints(vec3 p,float s){ vec3 q=p*s,id=floor(q),f=fract(q)-.5; float o=0.; for(int k=0;k<2;k++){ vec3 c=id+float(k)*17.; vec3 d=f-(vec3(hash(c),hash(c+3.),hash(c+7.))-.5)*.22; vec3 ax=normalize(vec3(hash(c+11.),hash(c+13.),hash(c+19.))-.5); vec3 v=d-ax*dot(d,ax); float r=length(v*vec3(1.,1.25,1.)); float a=smoothstep(.36,.10,length(d))*step(.45,hash(c+23.)); o+=a*(sin(r*88.+noi(q*2.)*3.)*.5-.6); } return o; }
mat3 RY(float a){ float c=cos(a),s=sin(a); return mat3(c,0,-s,0,1,0,s,0,c); } mat3 RZ(float a){ float c=cos(a),s=sin(a); return mat3(c,s,0,-s,c,0,0,0,1); }
vec3 toG(vec3 p){ return RY(spin)*(RZ(tilt)*p); }
vec2 land(vec3 g){ vec3 n=normalize(g); vec2 t=vec2(atan(n.z,n.x)/6.2831853+.5,.5-asin(clamp(n.y,-1.,1.))/3.14159265); return mix(textureLod(landA,t,0.).rg,textureLod(landB,t,0.).rg,landU); }
float pin(vec3 g){ vec3 n=normalize(g); vec4 x=textureLod(pins,vec2(atan(n.z,n.x)/6.2831853+.5,.5-asin(clamp(n.y,-1.,1.))/3.14159265),0.); return x.r*step(x.g,pinA); }
float globe(vec3 p){ float r=length(p); if(r>1.25) return r-1.12; vec3 g=toG(p); vec2 l=land(g); float e=l.x+(noi(g*9.)-.5)*.7; float h=smoothstep(-.35,.75,e)*.040+smoothstep(1.,7.,l.x)*.012*noi(g*7.); h+=(noi(g*4.)-.5)*.012+(noi(g*14.)-.5)*.004*relief; if(pinA>0.) h+=pin(g)*.030; return (r-1.-h)*.7; }
float table(vec3 p){ float d=max(length(p.xz)-1.75,abs(p.y+1.42)-.05)-.02; return d; }
vec2 map(vec3 p){ vec2 r=vec2(globe(p),1.); float st=max(length(p.xz)-.34+.12*smoothstep(-1.4,-1.05,p.y),abs(p.y+1.2)-.19)-.02; if(st<r.x) r=vec2(st,3.); float t=table(p); if(t<r.x) r=vec2(t,3.); float f=p.y+1.62; if(f<r.x) r=vec2(f,4.); return r; }
vec3 nor(vec3 p,float e){ vec2 h=vec2(e,0); float a=map(p).x; return normalize(vec3(map(p+h.xyy).x,map(p+h.yxy).x,map(p+h.yyx).x)-a); }
float shad(vec3 p,vec3 l){ float s=1.,t=.02; for(int i=0;i<70;i++){ float h=map(p+l*t).x; s=min(s,5.5*h/t); t+=clamp(h*.8,.008,.2); if(s<.005||t>5.) break; } s=clamp(s,0.,1.); return s*s*(3.-2.*s); }
float ao(vec3 p,vec3 n){ float o=0.,w=1.; for(int i=1;i<6;i++){ float d=.045*float(i); o+=(d-map(p+n*d).x)*w; w*=.7; } return clamp(1.-o*2.4,0.,1.); }
void main(){
  vec2 q=(gl_FragCoord.xy+jit-.5*res)/res.y*2.; vec3 rd=normalize(fwd+fov*(q.x*right+q.y*up)); float t=.5,m=0.; for(int i=0;i<150;i++){ vec2 h=map(cam+rd*t); if(h.x<.0004*t){ m=h.y; break; } t+=h.x; if(t>14.) break; }
  vec3 bg=mix(vec3(.30,.20,.15),vec3(.52,.37,.27),exp(-dot(q-vec2(-.35,.25),q-vec2(-.35,.25))*.55)); if(m<.5){ col=vec4(bg,1.); dep=14.; return; }
  vec3 p=cam+rd*t,n=nor(p,.004); vec3 al; float gl=.22; vec3 g=p;
  if(m<1.5){ g=toG(p); vec2 l=land(g); float e=l.x+(noi(g*9.)-.5)*.7; vec3 sea=mix(vec3(.050,.165,.30),vec3(.075,.235,.37),noi(g*3.)); vec3 ld=mix(vec3(.36,.47,.20),vec3(.62,.52,.24),smoothstep(.35,.7,noi(g*2.6+4.))); ld=mix(ld,vec3(.84,.80,.72),smoothstep(.80,.92,abs(normalize(g).y))); ld=mix(ld,vec3(.80,.26,.13),smoothstep(-.35,.1,l.y)*indA); al=mix(sea,ld,smoothstep(-.12,.10,e)); al*=.93+.14*noi(g*24.); if(pinA>0.) al=mix(al,vec3(.86,.13,.06),smoothstep(.15,.4,pin(g))); }
  else if(m<3.5){ float w=sin(length(p.xz)*46.+noi(p*vec3(2,9,2))*5.); al=mix(vec3(.30,.17,.09),vec3(.42,.25,.13),.5+.5*w*.5); gl=.35; } else { al=vec3(.40,.27,.185); gl=.05; }
  if(m<1.5){ float e=.004; float b=prints(g,3.1); vec3 d=vec3(prints(g+vec3(e,0,0),3.1),prints(g+vec3(0,e,0),3.1),prints(g+vec3(0,0,e),3.1))-b; d=transpose(RY(spin)*RZ(tilt))*d; n=normalize(n-(d-n*dot(d,n))/e*.0016); }
  vec3 l=normalize(key-p); float nl=dot(n,l),s=nl>-.1?shad(p+n*.006,l):0.; float o=ao(p,n); vec3 c=al*(vec3(3.2,2.55,1.85)*max((nl+.18)/1.18,0.)*mix(s,1.,.03)+vec3(.30,.36,.50)*(.55+.45*n.y)*o+vec3(.42,.20,.10)*max(-n.y*.6+.25,0.)*o);
  c+=al*vec3(.9,.42,.22)*pow(clamp(1.-abs(nl),0.,1.),6.)*.16*s; vec3 h=normalize(l-rd); c+=vec3(1.,.86,.68)*(pow(max(dot(n,h),0.),26.)*gl*.85+pow(1.-max(dot(n,-rd),0.),4.)*.10)*s; if(m>3.5) c=mix(c,bg*.8,smoothstep(3.,8.,length(p.xz)));
  col=vec4(c,1.); dep=t; }
