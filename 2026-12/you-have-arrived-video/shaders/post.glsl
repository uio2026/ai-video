#version 430
in vec2 uv; out vec4 o; uniform sampler2D a,b; uniform int mode; uniform vec2 px, dir; uniform vec4 grade; uniform vec3 gain, lift; uniform float time, bloom, vig, fade, crt; uniform vec3 fadec; uniform vec2 shake;
float h21(vec2 p){ p=fract(p*vec2(234.34,435.345)); p+=dot(p,p+34.23); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y); }
void main(){
  if (mode==0) { vec4 s=vec4(0); float w=0.; for(int y=-1;y<=2;y++) for(int x=-1;x<=2;x++){ float k=(x==0||x==1?3.:1.)*(y==0||y==1?3.:1.); s+=k*texture(a,uv+(vec2(x,y)-.5)*px); w+=k; } o=s/w; return; }   // smaller, smooth
  if (mode==1) { vec4 s=vec4(0); float w=0.; for(int i=-9;i<=9;i++){ float k=exp(-float(i*i)/28.); s+=k*texture(a,uv+dir*float(i)); w+=k; } o=s/w; return; }   // blur
  if (mode==2) { o=texture(a,uv); return; }
  vec2 u=uv+shake; vec3 c=texture(a,u).rgb+texture(b,u).rgb*bloom; 
  if (crt>0.) { c=mix(c,vec3(dot(c,vec3(.3,.55,.15)))*vec3(.92,1.02,1.0),.35*crt); c*=1.-.16*crt*step(.5,fract(gl_FragCoord.y/4.)); c+=(h21(gl_FragCoord.xy+floor(time*12.)*7.)-.5)*.06*crt; }
  c=c*gain+lift; c=max(c,0.); c=c/(1.+max(max(c.r,max(c.g,c.b))-1.,0.)); float y=dot(c,vec3(.3,.58,.12)); c=mix(vec3(y),c,grade.x); c=pow(c,vec3(grade.y));
  float pg=noise(gl_FragCoord.xy*.55)*.5+noise(gl_FragCoord.xy*.17+7.)*.3+h21(gl_FragCoord.xy)*.2; c*=1.+(pg-.5)*grade.z; c*=1.-vig*pow(length((uv-.5)*vec2(1.25,1.)),2.6);
  c=mix(c,fadec,fade); o=vec4(c+(h21(gl_FragCoord.xy+.37)-.5)/255.,1);
}
