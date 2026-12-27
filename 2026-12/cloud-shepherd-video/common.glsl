uniform vec2 res; uniform vec3 sun,cSun,cAmb,cZen,cHor,cGlow,cMount,cMountLit; uniform float cBounce,shadeAmt;
uniform vec4 blob[54]; uniform vec4 bound[9];
float hash(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float hash3(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float noi(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*f*(f*(f*6.-15.)+10.); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
vec3 sky(vec3 d){ float y=max(d.y,0.); vec3 c=mix(cHor,cZen,pow(1.-exp(-y*3.2),.9)); float s=max(dot(d,sun),0.); c+=cGlow*(.55*pow(s,6.)*exp(-y*2.2)+.35*pow(s,48.)); c+=cSun*1.6*smoothstep(.99955,.99985,s); return c; }
float cloudShade(vec3 p){ float o=0.; for(int c=0;c<9;c++){ if(bound[c].w<=0.) continue; vec3 q=bound[c].xyz-p; float a=dot(q,sun); if(a<0.||length(q-sun*a)>bound[c].w*1.3) continue; for(int i=0;i<6;i++){ vec4 b=blob[c*6+i]; if(b.w<=0.) continue; vec3 v=b.xyz-p; float k=dot(v,sun); float d=length(v-sun*k)/b.w; o+=max(1.-d*d*.8,0.)*.9; } } return clamp(o,0.,1.)*shadeAmt; }
