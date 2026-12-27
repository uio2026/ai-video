#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D scene,glow;
uniform vec2 sunxy;
uniform float time,flash,fade,sunlit;
uniform vec2 resolution;
vec3 film(vec3 x){
 return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);
}
void main(){
 vec2 p=uv-.5;
 vec2 off=p*dot(p,p)*.004;
 vec3 c=vec3(texture(scene,uv+off).r,texture(scene,uv).g,texture(scene,uv-off).b);
 vec3 halo=vec3(0.);
 for(int i=1;i<=7;i++){
  float z=float(i);
  halo+=textureLod(glow,uv,z).rgb*(.058+z*.003);
 }
 vec3 streak=vec3(0.);
 for(int j=-16;j<=16;j++){
  float k=float(j);
  streak+=textureLod(glow,uv+vec2(k*abs(k)*.00073,0),2.5+abs(k)*.09).rgb;
 }
 vec2 d=(uv-sunxy)*vec2(resolution.x/resolution.y,1.);
 float a=length(d);
 vec3 flare=vec3(1.,.45,.18)*(.003/(.018+dot(d,d))+.7*exp(-abs(d.y)*360.-a*4.));
 for(int i=0;i<5;i++){
  float k=float(i);
  vec2 x=(p+(sunxy-.5)*(.24*k+.18))*vec2(1.78,1.);
  flare+=vec3(.038,.095,.14)*pow(max(0.,1.-length(x)*(10.+k*8.)),2.);
 }
 c+=halo+streak*vec3(.0026,.0062,.009)+flare*sunlit;
 c*=.91-.81*dot(p,p);
 c+=flash*vec3(.62,.9,1.4);
 c=pow(film(c),vec3(.455));
 float noise=fract(52.982*fract(dot(gl_FragCoord.xy+time*289.,vec2(.06711056,.00583715))));
 c+=(noise-.5)*.017;
 frag=vec4(c*fade,1.);
}
