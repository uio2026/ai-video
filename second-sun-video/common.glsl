uniform float t;
uniform vec2 size;
const float PI=3.14159265, HIT=16.5, CUT=24.5;
float sat(float a){return clamp(a,0.,1.);}
float S(float a,float b,float x){float f=sat((x-a)/(b-a));return f*f*(3.-2.*f);}
float sq(float x){return x*x;}
mat2 rot(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.11369,.13787));
    q+=dot(q,q.yzx+19.19);return fract((q.x+q.y)*q.z);
}
float age=t-HIT;
float last=t-CUT;
float entry=S(6.55,11.7,t);
vec2 shake(){
   float amp=t<6.5?0.:t<12.5?.003+entry*.009:t<CUT?
      (age<0.? .002*S(-2.,0.,age) : .002+.018*exp(-age*2.)+.017*S(6.,8.,age)):0.;
   return amp*(vec2(sin(36.*t+cos(17.*t)),cos(44.*t+sin(25.*t)))*.57+
      vec2(hash(vec2(t,1)),hash(vec2(3,t)))-.5);
}
float scaleG(){return 1.15-.092*S(-4.,.7,age)+.042*S(1.,7.,age);}
vec2 impact(){return vec2(.063,-.193);}
float distG(){float f=sat(-age/4.);return 1.025*f/(.31+.69*f);}
vec2 back(){return normalize(t<6.5?vec2(-1.,.54):t<12.5?vec2(-1.,.16+.28*entry):vec2(-.86,.73));}
vec2 center(){
    if(t<6.5)return vec2(.28,-.08)+back()*(2.27/(1.+1.03*t)-.12);
    if(t<12.5){
        float a=(t-6.5)/6.;
        return vec2(-.19+.4*a+.09*sin(a*4.9),.21-.22*a+.06*sin(a*3.)-.25*pow(a,9.));
    }
    return impact()+back()*distG();
}
float radius(){
   if(t<6.5)return .42/(1.+1.85*t);
   if(t<12.5)return .118+.068*sin((t-6.5)*.63)-.03*S(11.,12.5,t);
   return .005+.027*sq(1.-distG());
}
vec2 epic(){return vec2(.09-.026*last,-.08+.021*last);}
float planetR(){return 2.14-.174*last;}
vec2 planetC(){return vec2(.0,.338-planetR()-.017*last);}
float tilt(){return sqrt(1.-sq((epic().y-planetC().y)/planetR()));}
float brad(float a){return .275*pow(max(a,0.),.49);}
float wave(float a){return .53*pow(max(a,0.),.71);}
