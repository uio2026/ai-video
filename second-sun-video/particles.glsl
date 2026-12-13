out vec2 coord;
out vec3 glow;
float seed(float id,float p){return hash(vec2(id,p));}
void main(){
    int i=gl_InstanceID;
    float id=float(i);
    float a=seed(id,4.), b=seed(id,79.), c=seed(id,11.), d=seed(id,35.);
    vec2 pos,vel;
    float w,extent;
    if(t<HIT){
        bool g=t>=12.5;
        float r=radius();
        vec2 axis=back(),side=vec2(-axis.y,axis.x);
        float u=fract(a+t*(.29+.23*b)*(t<6.5?.51:1.));
        float angle=c*2.*PI;
        float drift=u*mix(15.,43.,float(g));
        float lateral=sin(angle)*(1.01+u*(.6+3.6*d));
        vec2 loc=axis*drift+side*lateral;
        pos=center()+r*loc;
        vel=axis+side*sin(angle)*.24;
        w=r*(.0028+.017*pow(b,12.));
        extent=r*(.023+.155*d)*(g?2.1:1.);
        float gate=S(.88,1.44,length(loc))*S(.01,.1,u)*S(1.,.28,u);
        glow=mix(vec3(.38,.8,1),vec3(1,.419,.105),S(6.5,9.5,t))*
             (.21+4.*pow(b,9.))*gate;
        if(g){pos*=scaleG();w*=1.55;glow*=1.9;}
    }else{
        bool farView=t>=CUT;
        float k=float(i/26);
        float theta=seed(k,21.)*6.283+.045*(b-.5);
        float elevation=.16+1.14*seed(k,37.)+.048*(c-.5);
        float speed=.34+.53*seed(k,9.);
        float start=seed(k,61.)*1.92+.058*a;
        float time=age-start;
        float scale=1.;
        float sn=.123;
        vec2 origin=impact();
        if(farView){
            time=last*.46+1.53-start;
            scale=planetR()*.238;
            origin=epic();
            sn=tilt();
        }
        float duration=max(time,0.)*(.48+.52*d);
        vec3 normal=vec3(cos(theta)*cos(elevation),sin(elevation),sin(theta)*cos(elevation));
        vec3 p=normal*speed*duration;
        p.y-=.094*sq(duration);
        vec3 v=normal*speed-vec3(0,.188*duration,0);
        float cs=sqrt(1.-sn*sn);
        pos=origin+scale*vec2(p.x,cs*p.y-sn*p.z);
        vel=vec2(v.x,cs*v.y-sn*v.z);
        w=scale*(.00052+.00165*pow(b,7.));
        extent=scale*(.005+.039*sq(c))*length(vel);
        float f=S(.0,.13,time)*S(.0,.09,p.y)*S(5.4,1.3,time)*S(.18,.53,d);
        f*=S(.19,.41,length(pos-origin)/scale+max(0.,p.z)*.46);
        glow=vec3(1.,.19+.37*b,.031+.17*b)*(.31+5.5*pow(b,5.))*f;
        if(!farView){
            pos*=scaleG();
            glow*=S(6.1,3.8,age);
            if(i>=2080){
                float life=fract(t*(.16+.46*d)+a);
                float nearZ=.24+.93*life;
                pos=vec2(2.*b-1.,1.22*c-.61)*nearZ;
                pos.y+=.25*(life-.5)-.33*life*life+.02*sin(t*3.+34.*b);
                vel=pos+vec2(.07*cos(t*3.+34.*b),.25-.66*life);
                extent=.015*length(vel)*d;
                w=.00039+.0017*pow(d,6.);
                glow=vec3(1.,.217,.042)*(.25+2.5*sq(d))*S(1.,4.,age)*S(.0,.29,life)*S(1.,.67,life)*S(8.,7.,age);
            }
        }else if(i>=2080)glow=vec3(0);
    }
    int j=gl_VertexID;
    coord=vec2(j%2,j/2)*2.-1.;
    vec2 axis=normalize(vel+1e-7);
    vec2 offset=axis*coord.x*(extent+w)+vec2(-axis.y,axis.x)*coord.y*max(1.1/size.y,w*2.);
    gl_Position=vec4((pos-shake()+offset)*size.y/size*2.,0.,1.);
}
