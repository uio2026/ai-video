#version 330
uniform mat4 vp;
in vec3 pos,normal;
in vec2 mat;
in vec3 a,b,c,p;
in vec2 energy;
out vec3 wp,local,norm,axis;
flat out vec4 alloy;
void main(){
 mat3 rot=mat3(a,b,c);
 wp=rot*pos+p;
 gl_Position=vp*vec4(wp,1.);
 local=pos;norm=normalize(rot*normal);axis=abs(normal);
 alloy=vec4(mat,energy);
}
