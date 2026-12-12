uniform int mode;
out vec3 light;
out vec2 co;
void main(){
 float j=float(gl_InstanceID),h=hash(j*1.21),s=hash(j+237.),f=hash(j+388.);
 vec3 p=vec3((h-.5)*27.,(s-.5)*21.,(f-.5)*28.);
 float size=.003+.015*pow(f,10.);
 vec3 col=glow(floor(hash(j+58.)*3.));
 p.xy=rot(.055*t)*p.xy;
 p.y+=sin(1.23*t+j)*.39;
 if(mode==1){
    float a=h*6.2831853;
    p=knot(a,1.5*s-.75)+(vec3(hash(j+54.),f,hash(j+901.))-.5)*(.14+pow(hash(j+321.),3.)*.75);
    size=.002+.007*hash(j+8.);
 }
 if(mode==2){
    float x=(h-.5)*17.;
    float k=(s-.5)*2.;
    p=vec3(x,.42*k+sin(x*.96+t*1.26+k*1.67)*(.61+.38*sin(x*.81+t))+.21*sin(x*2.-t*2.+k),k*.42);
    p.y+=(f-.5)*.25;
    size=.003+.01*hash(j+5.);
 }
 if(mode==3){
    float a=h*tau;
    p=orbit(a,s*4.9+.54,.15*sin(h*37.+t+s*4.)+f*f*1.24-.46);
    p.xy=rot(.19*t)*p.xy;
 }
 if(mode==4){
    p=wing(.98*h+.01,(s-.5)*2.,mod(j,2.)*2.-1.,mod(floor(j/2.),2.));
    p+=vec3(hash(j+34.)-.5,f-.5,hash(j+80.)-.5)*.099;
    size=.005;
 }
 if(mode==5){
    float z=mod(f*35.-t*11.,35.);
    p=vec3(axis(z)+circle(h*tau)*(.45+3.9*s),-z);
 }
 gl_Position=vp*vec4(p,1.);
 float w=max(.015,gl_Position.w);
 float r=size/(w*pixel);
 float v=hash(j+499.);
 r*=1.+.31*band.z;
 if(mode==0||mode==5)r=min(r,6.);
 vec2 st=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;
 co=st;
 float width=clamp(r*2.,1.6,11.);
 if(v>.991)width*=2.88;
 gl_Position.xy+=st*pixel/lens*w*width;
 light=col*min(1.,r*r*2.)*(.59+v*1.41)*(.68+.32*sin(2.4*t+j))*exp(-w*.046);
 if(v>.991)light*=3.;
}
