in vec3 wp,normal;
in vec4 attr;
in vec2 st;
out vec4 frag;
float lobe(float x,float w){return exp(-x*x/w);}
vec3 env(vec3 r){
 float a=dot(r,normalize(vec3(.45,1.,.27)));
 float b=dot(r,normalize(vec3(-.9,.3,.81)));
 float c=dot(r,normalize(vec3(.07,-.57,.5)));
 vec3 col=.014+.023*glow(0.)+.18*glow(1.)*pow(.5+.5*r.y,4.);
 col+=glow(0.)*(lobe(a-.4,.002)*2.1+lobe(a-.36,.026)*.54+lobe(b+.58,.0015)*2.9);
 col+=glow(2.)*(lobe(c+.57,.0007)*2.5+lobe(a+.5,.008)*.6);
 col+=glow(0.)*lobe(c-.1,.00016)*2.;
 col+=vec3(7.)*pow(max(0.,dot(r,normalize(vec3(.79,.42,.61)))),55.);
 return col;
}
void main(){
 vec3 n=normalize(normal),v=normalize(eye-wp);
 if(dot(v,n)<0.)n=-n;
 vec3 r=reflect(-v,n);
 float fr=pow(max(0.,1.-dot(v,n)),3.);
 int m=int(attr.x+.5);
 int h=int(attr.w+.5);
 vec3 c=env(r);
 float z=distance(wp,eye);
 if(m==0||m==1||m==2||m==8){
    c*=m==0?mix(vec3(.7,.84,.94),vec3(1.,.69,.28),gold):m==1?vec3(.9,.53,.19):m==8?vec3(.067,.055,.082):vec3(.077,.099,.133);
    c+=glow(0.)*(m==8?.035:.22)*fr;
    if(h==58)c*=.26+.74*step(.16,abs(st.x));
    if(h==0){
      float wave=st.x*tau;
      float etch=smoothstep(.89,1.,cos(wave*180.));
      c+=glow(0.)*etch*.16;
    }
 }else if(m<=5){
    float wave=st.x*18.+attr.z*5.-t*4.;
    float pulse=pow(.5+.5*cos(wave),12.);
    if(h==6||h==10) pulse*=step(.5,cos(st.x*tau*48.));
    c=glow(float(m-3))*(.45+1.24*pulse+band.z*.45+band.y*.28);
    if(h==1||h==7||h==4)c*=.45+attr.z;
    if(h==56)c*=.37+.75*shock;
    c*=.95+band.x*.46;
 }else if(m==6){
    vec3 a=refract(-v,n,.57);
    vec3 prism=.53+.47*cos(vec3(0.,2.08,4.18)+a.y*13.+r.x*6.+attr.z*4.);
    c=.44*env(r)+env(-a)*(.26+prism*.83);
    c+=glow(0.)*fr*.53+glow(1.)*.14;
    c=mix(c,c*vec3(1.65,.81,.34),gold*.73);
 }else if(m==7){
    float q=st.x,w=st.y;
    float edge=min(1.-abs(w),sin(q*pi));
    float angle=atan(w*.61,q-.69);
    float d=length(vec2((q-.69)*2.9,(w-.13)*.69));
    float scales=pow(abs(sin(125.*q+sin(w*7.))*cos(w*41.+q*11.)),5.);
    float vein=pow(abs(cos(14.*w+q*4.+sin(q*11.+w*3.))),20.);
    float halo=lobe(d-.245,.0013)+lobe(d-.34,.0004);
    vec3 gem=.55+.45*cos(vec3(0.,2.09,4.18)+dot(n,v)*8.+q*5.+w*2.);
    c=.082*env(r)+(.47+.45*sin(w*5.+q*8.))*mix(gem*vec3(.49,.95,1.),gem*vec3(1.,.59,.16),gold);
    c+=glow(1.)*(.092+.21*scales)+glow(0.)*vein*.21;
    if(d<.21)c=glow(1.)*(.064+.33*pow(d/.21,4.))+.045*env(r);
    c+=glow(2.)*(halo*.92+exp(-max(0.,edge)*24.)*1.48);
    c+=glow(0.)*(lobe(d,.004)*1.9+pow(max(0.,cos(angle*26.)),16.)*lobe(d-.29,.003)*.8);
    c*=.68+.36*band.y;
 }
 float fog=exp(-z*(act==2||act==4||act==6?.052:.029));
 c*=fog*attr.y;
 frag=vec4(c,1.);
}
