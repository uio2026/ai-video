#version 430
// The shadow a sheet throws on whatever hangs behind it. The light comes from below, so the shadow lies higher.
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D I; uniform vec2 cam,off; uniform float zoom,soft,k;
void main(){ vec2 px=vec2(uv.x,1.-uv.y)*vec2(1920.,1080.); float a=0.,w=0.; for(int i=0;i<16;i++){ float an=float(i)*2.39996,r=sqrt((float(i)+.5)/16.)*soft; vec2 q=(px-off+vec2(cos(an),sin(an))*r-vec2(960.,540.))/zoom+cam; a+=textureLod(I,(q+vec2(240.,135.))/vec2(2400.,1350.),max(log2(soft*.35),0.)).a; w+=1.; } o=vec4(0.,0.,0.,k*a/w); }
