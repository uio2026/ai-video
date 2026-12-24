#version 430
// Slopes of the relief, how deep a place lies among its neighbours, and light spilled by small lamps
in vec2 uv; out vec4 o; layout(binding=0) uniform sampler2D R; uniform vec2 size;
void main(){ vec2 e=1./vec2(textureSize(R,0)); vec2 w=size*e; float H[9]; for(int j=0;j<3;j++)for(int i=0;i<3;i++) H[j*3+i]=textureLod(R,uv+vec2(i-1,j-1)*e,0.).x;
 float gx=((H[2]+2.*H[5]+H[8])-(H[0]+2.*H[3]+H[6]))/(8.*w.x),gz=((H[6]+2.*H[7]+H[8])-(H[0]+2.*H[1]+H[2]))/(8.*w.y); float h=H[4]; float a=0.; for(int i=2;i<6;i++) a+=max(textureLod(R,uv,float(i)).x-h,0.)/(w.x*exp2(float(i))); float em=0.; for(int i=4;i<8;i++) em+=max(textureLod(R,uv,float(i)).a,0.)*(float(i)-3.); o=vec4(gx,gz,1./(1.+a*.9),em); }
