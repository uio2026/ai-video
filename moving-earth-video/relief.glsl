// A clay relief: heights and colours painted for each frame, lit by the lamp.
in vec2 uv; out vec4 col; uniform sampler2D hgt,pnt; uniform vec3 view; uniform vec2 jit,res; uniform vec2 slant; uniform vec3 key; uniform float glow,T,dim;
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float noi(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float prints(vec2 p){ vec2 id=floor(p),f=fract(p)-.5; float a=hash(id+3.)*6.3; vec2 d=f-(vec2(hash(id),hash(id+7.))-.5)*.3; d=mat2(cos(a),-sin(a),sin(a),cos(a))*d; float r=length(d*vec2(1.,.74)); return smoothstep(.31,.12,r)*step(.55,hash(id+11.))*(sin(r*105.+noi(p*5.)*2.5)*.5-.7); }
float H(vec2 p){ return textureLod(hgt,p/vec2(1280.,720.),0.).r; }
float fine(vec2 p){ return (noi(p*.035)-.5)*3.2+(noi(p*.13)-.5)*.9+prints(p/92.)*.95; }
void main(){
  vec2 s=(vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)+jit)/res; vec2 p0=view.xy+(s-.5)*vec2(1280.,720.)/view.z; vec2 e=slant+(s-.5)*vec2(1280.,-720.)*vec2(-.00022,.00022); 
  float z=70.; vec2 p=p0; float dz=1.6; for(int i=0;i<60;i++){ p=p0+e*z; if(H(p)>=z) break; z-=dz; } { float a=z,b=z+dz; for(int i=0;i<5;i++){ float m=(a+b)*.5; if(H(p0+e*m)>=m) a=m; else b=m; } z=a; p=p0+e*z; }
  float h=H(p); float d=1.1; vec2 g=vec2(H(p+vec2(d,0))-H(p-vec2(d,0)),H(p+vec2(0,d))-H(p-vec2(0,d)))/(2.*d); float f0=fine(p); vec2 g2=vec2(fine(p+vec2(.9,0))-f0,fine(p+vec2(0,.9))-f0)/.9; vec4 c=texture(pnt,p/vec2(1280.,720.)); float paper=step(c.a,.5); vec3 n=normalize(vec3(-g-g2*(1.-paper*.93),1.));
  vec3 P=vec3(p,h),l=normalize(key-P); float sh=1.,t=1.5; for(int i=0;i<34;i++){ vec3 q=P+l*t; float k=q.z-H(q.xy); sh=min(sh,.5+k/(t*.13)); t*=1.17; if(sh<0.||q.z>75.) break; } sh=smoothstep(0.,1.,clamp(sh,0.,1.));
  float ao=0.; for(int i=0;i<10;i++){ float a=float(i)*2.4+hash(gl_FragCoord.xy)*.6,r=3.+float(i)*2.6; ao+=clamp((H(p+vec2(cos(a),sin(a))*r)-h)/r,0.,1.4); } ao=exp(-ao*.16);
  float nl=dot(n,l); vec3 al=c.rgb*(.94+.12*noi(p*.05)); vec3 o=al*(vec3(3.1,2.5,1.85)*max((nl+.12)/1.12,0.)*sh+vec3(.34,.38,.50)*ao*(.6+.4*n.z)+vec3(.12,.06,.03)); vec3 hh=normalize(l+vec3(0,0,1)); o+=vec3(1.,.87,.7)*pow(max(dot(n,hh),0.),34.)*.16*sh*(1.-paper); 
  float q=length((s-vec2(.32,.25))*vec2(1.5,1.)); o*=mix(1.18,.62,smoothstep(.1,1.15,q))*dim; o+=al*glow*step(.75,c.a)*step(c.a,.95)*2.; col=vec4(o,1.); }
