uniform int kind,count,mat;
uniform vec4 A,B;
in vec3 pos,norm;
out vec3 wp,normal;
out vec4 attr;
out vec2 st;
void main(){
 float j=float(gl_InstanceID),h=hash(j),f=j/float(count);
 vec3 p=pos, n=norm, center=vec3(0.);
 float a=tau*f+t*A.w;
 float lit=1.,m=float(mat);
 if(kind==0){
    p*=A.xyz*(1.+.086*band.x);
    p.xy=rot(t*.62)*p.xy;n.xy=rot(t*.62)*n.xy;
    p.yz=rot(.39*sin(t))*p.yz;n.yz=rot(.39*sin(t))*n.yz;
    center=B.xyz;
 }
 if(kind==1){
    float l=.7+.29*cos(a*8.+2.*t)+.18*sin(21.*a-t*4.);
    p*=vec3(.068,.068,A.y*l+.13);
    p.xy=rot(t+a)*p.xy;n.xy=rot(t+a)*n.xy;
    center=orbit(a,A.x,A.z+l*B.x);
 }
 if(kind==2){
    float z=mod(j*5.73-t*A.w,49.)-1.5;
    float b=j*2.399-z*.14;
    p*=vec3(.058,.048,.21+hash(j+52.)*.94);
    p.xy=rot(b)*p.xy;n.xy=rot(b)*n.xy;
    center=vec3(axis(z)+(A.x+.51*h)*circle(b),-z);
    if(h>.89)m=3.;
 }
 if(kind==3){
    float q=floor(j/4.)/(float(count)/4.);
    float l=sin(pi*q)*.058+.017;
    p*=vec3(l,l,l*1.4);
    center=wing(q,.92,mod(floor(j/2.),2.)*2.-1.,mod(j,2.));
 }
 if(kind==4){
    float s=.081+.053*sin(pi*f);
    p*=vec3(s,s,s*1.2);
    center=fly(vec3(0.,.61-1.34*f,.035*sin(4.*f)));
 }
 if(kind==5){
    float z=mod(j*.791-t*5.,25.)-4.;
    float side=mod(j,2.)*2.-1.;
    float height=(.44+2.5*pow(.5+.5*sin(z*2.+t*3.+f*7.)*.74+.13*cos(6.*z),2.))*(.54+band.x);
    p*=vec3(.052,height,.062);
    center=vec3(side*(2.2+.48*sin(.8*z+t)+.64*hash(f)),0.,-z);
    m=h<.24?3.:h<.45?4.:1.;
 }
 if(kind==6){
    vec3 tile=vec3(mod(j,13.),mod(floor(j/13.),13.),floor(j/169.))-vec3(6.);
    float l=.134+.009*h;
    vec3 v=normalize(tile+vec3(.04));
    float e=burst*(.53+1.31*h);
    p*=l;
    p.xy=rot(e*3.)*p.xy;n.xy=rot(e*3.)*n.xy;
    p.yz=rot(e*4.)*p.yz;n.yz=rot(e*4.)*n.yz;
    p+=tile*.282+v*e*4.;
    p.yz=rot(t*.57)*p.yz;n.yz=rot(t*.57)*n.yz;
    p.xy=rot(t*.8)*p.xy;n.xy=rot(t*.8)*n.xy;
    p.xz=rot(.82*t)*p.xz;n.xz=rot(.82*t)*n.xz;
    m=h>.942?(h>.973?4.:3.):8.;
 }
 if(kind==7){
    float l=.013+.16*pow(h,6.);
    p*=vec3(l,l,l*2.8);
    center=knot(tau*f,0.);
    p.xy=rot(j+t)*p.xy;n.xy=rot(j+t)*n.xy;
    p.xz=rot(j-t)*p.xz;n.xz=rot(j-t)*n.xz;
    center+=vec3(hash(j+812.),hash(j+901.),hash(j-431.))*(h-.5)*1.32;
 }
 if(kind==8){
    float r=A.x;
    float s=mod(j,7.)==0.?.17:.115;
    p*=vec3(s,A.y,.075);
    center=orbit(a,r,A.z);
    p.xy=rot(a+pi*.5)*p.xy;n.xy=rot(a+pi*.5)*n.xy;
    center.z+=max(0.,cos(a*7.-t*4.))*band.y*.21;
    if(mod(j,7.)==0.)m=1.;
 }
 if(kind==9){
    float side=mod(j,2.)*2.-1., pair=mod(floor(j/2.),2.);
    center=wing(pos.x,pos.y,side,pair);
    vec3 d=wing(pos.x+.002,pos.y,side,pair)-center;
    vec3 e=wing(pos.x,pos.y+.002,side,pair)-center;
    n=normalize(cross(d,e));
    p=vec3(0.);
 }
 if(kind==10){
    float l=.012+.096*pow(h,3.);
    p*=vec3(l,l,2.*l);
    p.xz=rot(j+t)*p.xz;n.xz=rot(j+t)*n.xz;
    center=orbit(j*2.4,1.4+6.*hash(j+73.),mod(j*5.7+t*1.8,12.)-7.);
 }
 wp=center+p;
 normal=n;
 attr=vec4(m,lit,h,50.+float(kind));
 st=pos.xy;
 gl_Position=vp*vec4(wp,1.);
}
