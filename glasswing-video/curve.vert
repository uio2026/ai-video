uniform int kind,steps,sides,count,mat;
uniform vec4 A,B;
out vec3 wp,normal;
out vec4 attr;
out vec2 st;
vec3 path(float q,float j){
 float f=j/float(count), a=f*tau, k=2.*f-1.;
 float h=hash(j),phase=t*A.w;
 if(kind==0){
   vec3 p=orbit(q*tau+phase+a,A.x+j*A.y,A.z);
   p.yz=rot(B.x)*p.yz;
   p.xz=rot(B.y)*p.xz;
   p.xy=rot(B.z)*p.xy;
   return p;
 }
 if(kind==1){
   float w=1.+.17*sin(7.*a+t*2.4)+.12*sin(11.*a-t*2.3);
   float r=A.x+q*A.y*(j==floor(j/8.)*8.?1.85:1.)*w;
   return orbit(a+phase,r,A.z+B.x*q*pow(w,5.)*(.55+band.y));
 }
 if(kind==2){
   float b=q*tau;
   float r=A.x+A.y*cos(b*B.x+phase*.64)+k*.29*sin(b*B.x+phase)+.08*sin(b*B.y+t);
   vec3 p=orbit(b+phase+.12*k,r,A.z+.19*sin(B.x*b+phase+k*3.14)+.14*k);
   p.xy=rot(B.z)*p.xy;
   return p;
 }
 if(kind==3)return knot(tau*q,k);
 if(kind==4){
   float x=13.*(q-.5),z=k*3.42;
   float y=(.6+.55*sin(x*.64+phase))*sin(1.04*x+phase+k*4.)+.35*sin(2.*x-phase+k);
   y+=.73*band.y*sin(k*8.+phase)*exp(-abs(x-3.*sin(t))*.76);
   return vec3(x,y+k*.53,z);
 }
 if(kind==5){
   float z=q*51.-2.;
   float ang=a-z*.12+t*.45;
   vec2 p=axis(z)+circle(ang)*(A.x+.18*sin(z*.83+a*4.+phase));
   return vec3(p,-z);
 }
 if(kind==6){
   float z=mod(j*A.y-t*A.w,float(count)*A.y)-1.45;
   float b=tau*q+z*.095+phase*.029;
   float r=A.x+(.12+.26*band.x)*cos(z*1.1);
   return vec3(axis(z)+circle(b)*r,-z);
 }
 if(kind==7){
   float z=mod(j*3.821-t*A.w,41.)-1.5+q*A.y*(.31+1.41*h);
   return vec3(axis(z)+circle(j*12.726-z*.086)*(.89+A.x*hash(j+183.)),-z);
 }
 if(kind==8){
   float side=mod(j,2.)*2.-1., pair=mod(floor(j/2.),2.);
   float w=floor(j/4.)/(float(count)/4.-1.);
   return wing(q,2.*w-1.,side,pair);
 }
 if(kind==9){
   float side=j*2.-1.;
   return fly(vec3(side*(.067+.39*q*q),.53+.73*q,.24*q));
 }
 if(kind==10){
   float z=mod(j*A.y-t*A.w,float(count)*A.y)-1.;
   vec2 c=vec2(cos(q*tau),sin(q*tau));
   c/=max(abs(c.x),abs(c.y));
   c=rot(z*.19+.66*t)*c;
   return vec3(axis(z)+c*A.x,-z);
 }
 if(kind==11){
   float len=.48+1.76*pow(.5+.5*sin(a*7.+t*2.21),2.)*(.55+band.x);
   return orbit(a+phase,A.x,A.z+q*(act==10?7.:len));
 }
 if(kind==12){
   float aa=q*tau;
   vec3 p=orbit(aa,A.x+.18*sin(j*1.51),0.);
   p.yz=rot(a*.5)*p.yz;
   p.xz=rot(phase)*p.xz;
   p.xy=rot(phase*.47)*p.xy;
   return p;
 }
 if(kind==13){
   float x=18.*(q-.5);
   float y=.42*k+sin(x*.96+t*1.26+k*1.67)*(.61+.38*sin(x*.81+t))+.21*sin(x*2.-t*2.+k);
   return vec3(x,y,k*.42);
 }
 return vec3(0.);
}
void main(){
 float j=float(gl_InstanceID);
 int id=gl_VertexID;
 float q=float(id/(sides+1))/float(steps);
 float b=tau*float(id%(sides+1))/float(sides);
 vec3 p=path(q,j);
 float eps=.31/float(steps);
 vec3 d=normalize(path(min(1.,q+eps),j)-path(max(q-eps,0.),j));
 vec3 v=normalize(eye-p),left=normalize(cross(v,d));
 float r=B.w;
 if(kind==1 && mod(j,8.)<.1)r*=1.87;
 float w=length(eye-p)*pixel;
 float alpha=min(1.,r/max(.001,w));
 r=max(w,r);
 vec3 n=sides==1?left*(float(id%2)*2.-1.):(cos(b)*left+sin(b)*cross(d,left));
 wp=p+n*r;
 normal=sides==1?v:n;
 st=vec2(q,j);
 float matid=float(mat);
 if(kind==1 && mod(j,8.)<.1)matid=3.;
 if(kind==10)matid=4.;
 if(kind==6 && mod(j,4.)<.1)matid=4.;
 if(kind==7 && hash(j)<.28)matid=3.;
 attr=vec4(matid,alpha,hash(j),float(kind));
 gl_Position=vp*vec4(wp,1.);
}
