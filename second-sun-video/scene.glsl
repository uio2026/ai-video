uniform sampler2D land, cities, weather, basin;
uniform sampler3D field;
uniform float weight;
out vec4 frag;
float texNoise(vec3 p){return textureLod(field,p/128.,0.).r;}
float fb(vec3 p){
    float v=.5*texNoise(p);p=p*2.07+3.3;
    v+=.26*texNoise(p);p=p*2.03+21.;
    v+=.13*texNoise(p);p=p*2.1+8.;
    v+=.07*texNoise(p);return v+.04*texNoise(p*2.2);
}
vec3 stars(vec2 p){
    vec3 c=vec3(.00045,.00094,.0024);
    float dust=fb(vec3(p*vec2(3,7),4.));
    c+=vec3(.004,.007,.012)*sq(dust)*exp(-5.*abs(p.y+.28*p.x-.3*dust));
    for(int i=0;i<3;i++){
        vec2 g=p*(90.+i*62.);
        vec2 id=floor(g);
        float a=hash(id);float d=length(fract(g)-.2-.6*vec2(hash(id+33.),hash(id-21.)));
        float v=S(.976,1.,a)*exp(-sq(d/(.049+.034*i)));
        c+=mix(vec3(.5,.78,1),vec3(1,.77,.54),hash(id-3.))*v*(.13+.85*pow(a,490.));
    }
    return c;
}
vec3 earth(vec2 p){
    bool orbit=t>=CUT;
    bool closeup=t>=6.5&&!orbit;
    vec2 q;
    float r;
    if(orbit){r=planetR();q=p-planetC();}
    else if(closeup){
        r=3.3+.21*(t-6.5);
        q=rot(.27-.055*(t-6.5))*p+vec2(.0,r+.11-.31*entry);
    }else{
        r=.48+.054*t+.008*t*t;
        q=p-vec2(.50-.029*t,-.186-.049*t);
    }
    float h=length(q)/r-1.;
    vec3 sun=normalize(orbit?vec3(.85,.38,-.68):closeup?vec3(-.82,.52,.09):vec3(-.72,.66,-.20+.05*t));
    vec3 n=normalize(vec3(q/r,sqrt(max(0.,-h*(2.+h)))));
    float light=dot(sun,n);
    float l=S(-.32,.49,light);
    float haze=exp(-max(0.,h)*174.);
    vec3 c=stars(p+vec2(.007*t,-.002*t))*S(.0,.014,h);
    if(h<.0){
        vec3 a=n;
        if(orbit){
           a.yz=rot(1.571-acos((epic().y-planetC().y)/r))*a.yz;
           a.xy=rot(.22-.03*last)*a.xy;
           a.yz=rot(.39)*a.yz;
        }else if(closeup){
           a.yz=rot(-1.28+.055*(t-6.5))*a.yz;
           a.xy=rot(.48)*a.xy;
        }else{
           a.xy=rot(-.19+.023*t)*a.xy;
           a.yz=rot(.15+.36*S(0.,7.,t))*a.yz;
        }
        vec2 uv=vec2(.5+atan(a.x,a.z)/(2.*PI),.5-asin(clamp(a.y,-1.,1.))/PI);
        uv.x+=orbit?-.193-epic().x/(r*6.28):closeup?-.34+.033*(t-6.5):-.245+.005*t;
        vec3 al=textureLod(land,uv,0.).rgb;
        float sea=S(-.02,.088,al.b-al.r);
        al=mix(al,vec3(.011,.093,.175)+.2*al,sea);
        vec3 lit=textureLod(cities,uv,.0).rgb;
        vec3 m=vec3(uv*vec2(2.,1.),.23)*(closeup?1270.:680.);
        float rough=fb(m);
        vec2 cuv=uv+vec2(.00066,-.00071)*(rough-.5);
        float cl=textureLod(weather,cuv,0.).r;
        float clouds=S(.095,.91,cl+(.18+cl*.51)*(rough-.50));
        float shade=textureLod(weather,cuv+vec2(-.0013,-.0007),0.).r;
        float spec=pow(max(0.,dot(reflect(vec3(0,0,-1),n),sun)),92.);
        float lam=pow(max(light,0.),.64);
        c=al*al*(1.54*lam+.021)*(1.-.61*shade);
        c+=vec3(1,.72,.43)*spec*sea*(1.-shade)*1.9;
        c+=vec3(1,.49,.15)*max(0.,lit.r-.205)*1.48*(1.-l);
        vec3 cloudCol=mix(vec3(.018,.029,.066),mix(vec3(1,.55,.28),vec3(.92,.975,1.),S(.0,.31,light)),S(-.14,.16,light))*(.11+lam)*(.34+.96*rough-.26*shade);
        c=mix(c,cloudCol,clouds);
        c+=vec3(.013,.134,.364)*l*(.09+.79*pow(1.-n.z,2.7));
        if(orbit){
            float d=length(n-vec3(epic().x/r,(epic().y-planetC().y)/r,tilt()));
            float w=.142+.054*last;
            float u=d/w;
            float sm=fb(n*79.+last*.33);
            float ring=u+.066*(sm-.5);
            c*=.39+.61*S(.8,1.01,u);
            c+=vec3(1.,.241,.041)*(.5+clouds+rough)*5.*exp(-u*3.9);
            c+=vec3(1,.54,.23)*(1.+2.*clouds)*exp(-sq((ring-.95)/.066))*.47;
            c+=vec3(.52,.73,1.)*(.25+clouds)*(.8*exp(-sq((ring-1.)/.016))+.25*exp(-sq((ring-1.115)/.012)));
        }
    }
    vec3 edge=mix(vec3(.045,.235,.76),vec3(.12,.61,1.6),l)*(.12+1.34*l);
    c+=edge*exp(-abs(h)*236.)+vec3(.19,.34,.63)*(.1+l)*exp(-abs(h)*55.)*.28;
    c+=vec3(1,.76,.58)*pow(l,9.)*exp(-abs(h)*705.);
    return c;
}
vec3 turn(vec3 p){
    p.xy=rot(t*.39)*p.xy;
    p.xz=rot(t*.62-.5)*p.xz;
    p.yz=rot(t*.21)*p.yz;
    return p*vec3(.87,1.09,1.24);
}
float rock(vec3 p){
    return length(p)-.96+.61*(fb(p*2.+41.)-.48)+.14*(fb(p*9.)-.5);
}
vec3 stone(vec3 x, float fire,vec2 b){
    vec3 p=turn(x);
    vec3 n;
    vec2 h=vec2(.006,0.);
    n.x=rock(p+h.xyy)-rock(p-h.xyy);
    n.y=rock(p+h.yxy)-rock(p-h.yxy);
    n.z=rock(p+h.yyx)-rock(p-h.yyx);
    vec3 g=vec3(fb(119.*p),fb(119.*p+35.),fb(119.*p-51.));
    n=normalize(n+.013*(g-.5));
    vec3 key=normalize(turn(vec3(.63,.74,.38)));
    float nd=max(0.,dot(n,key)),rim=pow(1.-sat(dot(n,normalize(turn(vec3(0,0,1))))),3.);
    float a=fb(17.*p);
    float shade=S(-.06,.12,rock(p+key*.17))*S(-.18,.09,rock(p+key*.39));
    float vein=abs(fb(p*5.9)+.14*(a-.48)-.53);
    float hot=S(.009,.001,vein)*S(.41,.69,fb(p*4.+55.));
    vec3 c=vec3(.53,.76,.94)*(.022+.71*nd*shade+rim*.23)*(.12+2.*sq(a))*g.r;
    c+=vec3(.7,.88,1.)*sq(nd)*shade*S(.55,.77,g.b)*1.7;
    float wind=sat(dot(normalize(x),vec3(-b,0.)));
    c+=vec3(.09,.65,1.2)*hot*(1.-fire);
    c+=vec3(1.,.217,.023)*fire*(hot*4.+(.05+wind*1.7)*S(.48,.72,a+.09*g.g)+rim*(.3+1.31*wind));
    c+=vec3(1.,.56,.18)*wind*wind*fire*1.58*S(.3,.65,g.g);
    return c;
}
vec3 comet(vec3 c,vec2 p){
    vec2 b=back(),v=p-center();
    float r=radius();
    float fire=t<6.5?0.:t<12.5?.09+.91*entry:1.;
    vec2 uv=vec2(dot(v,b),dot(v,vec2(-b.y,b.x)))/r;
    float d=length(uv);
    float f=uv.x;
    float w=.92+(t<6.5?.235:.096)*(.5*f+.5*sqrt(f*f+1.))+.11*sqrt(max(.0,f+1.));
    float tail=abs(uv.y)/w;
    vec3 flame=mix(vec3(.12,.65,1.24),vec3(1.,.17,.014),S(.0,.69,fire));
    float residual=age<=0.?1.:exp(-age*2.4);
    if(tail<3.8&&f>-2.3){
        vec3 q=vec3(f/(.84+.15*w),uv.y/w,t*.34);
        q.x-=t*(t<6.5?2.:6.);
        float fine=fb(q*vec3(.63,5.,2.3));
        float air=fb(q*vec3(1.18,1.8,2.)+fine*.6);
        float drift=fb(vec3(f*.23,uv.y/w*3.,t*.49));
        float u=tail+.73*(air-.5)+.16*(drift-.5);
        float opacity=exp(-sq(u*.83))*S(-1.02,.90,f+air-u*u*.51)*exp(-max(0.,f)*.063);
        float sheet=exp(-sq((u-.83)/.27));
        float strands=fb(vec3(q.x*.18,uv.y/w*18.+drift*4.,t*.74));
        float power=(.12+.5*sq(air)+1.7*sq(strands)+sheet*1.55)*opacity;
        power*=.079+1.35*S(.31,.81,fine+.49*(drift-.51));
        c+=flame*power*mix(.39,1.13,fire)*residual;
        c+=mix(vec3(.34,.85,1.),vec3(1.,.76,.39),fire)*pow(max(power,0.),2.)*residual;
        float bow=d-1.064-.61*max(f,0.)-.092*min(f,0.)+.27*(fine-.5);
        c+=flame*(.20+fire*1.87)*exp(-abs(bow)*4.)*residual;
        c+=vec3(.53,.71,1.)*exp(-abs(bow-.27)*23.)*fire*residual*S(2.1,.07,f);
    }
    if(d<1.56&&t<12.5){
        vec3 x=vec3(v/r,1.51);
        for(int i=0;i<78;i++){
            float h=rock(turn(x));
            if(h<.0027){
                c=mix(stone(x,fire,b),c,.003+fire*.004);
                break;
            }
            x.z-=max(.003,h*.51);
            if(x.z< -1.38)break;
        }
    }
    c+=flame*residual*((t>12.49?33.:.017+fire*.027)/(1.+d*d*1.5));
    if(t>=12.5)c+=residual*vec3(1,.83,.53)*(57.*exp(-d*1.6)+1.42*exp(-abs(v.y)*220.-abs(v.x)*5.));
    return c;
}

// A front-to-back emission / extinction integral through a rising plume and dust front.
// Local axes are east, altitude and depth toward the observer.
vec3 pyro(vec3 bg,vec2 v,float a,float R,float sn,bool farView){
    float cs=sqrt(1.-sn*sn);
    float jitter=hash(gl_FragCoord.xy);
    float W=farView?1.28*R:wave(a)*.81;
    float rise=farView?.68:.068*a;
    float bound=max(1.63*R,W+.45*R);
    if(abs(v.x)>bound||v.y>(rise+1.67)*R||v.y< -sn*bound)return bg;
    float dz=R*.031;
    float tr=1.;
    vec3 col=vec3(0);
    float z=bound-jitter*dz;
    float cool=farView?.95+.041*a:.34+.76*S(.05,5.7,a);
    for(int i=0;i<188;i++){
        if(z< -bound||tr<.008)break;
        vec3 p=vec3(v.x,(v.y+z*sn)/cs,z);
        if(p.y<0.)break;
        vec3 u=p/R;
        float rho=length(p.xz);
        float shell=length(vec2((rho-W)*.74,p.y-.029*R))/R;
        if(z<0.)shell+=.42*S(.031,.11,v.y)*S(.0,-.39*R,z);
        float da=length((u-vec3(0,rise,0))*vec3(1.,1.03,1.));
        float ahead=min(da-1.51,shell-.31);
        if(ahead>.0){z-=max(dz,ahead*.59*R);continue;}
        vec3 k=u*3.45-vec3(0.,a*.59,0.);
        k+=vec3(.08,.046,.028)*a;
        float up=fb(k*.72+14.);
        float f=fb(k*1.66+up*1.83);
        float detail=fb(k*5.7+f*2.);
        float n=.99*(up-.51)+.72*(f-.5)+.49*(detail-.5);
        float d=da-.92+n*1.27;
        float dens=S(.03,-.071,d);
        float temp=clamp(1.-da*.44+.18*(1.-cool)-.41*cool+1.08*n+.4*(detail-.5)+.103*u.y,0.,1.4);
        float sunlit=.12+.31*(1.-cool)+max(0.,n)*.7;
        vec3 smoke=vec3(.21,.105,.067)*sunlit*(.5+f);
        vec3 emission=vec3(1,.084,.008)*pow(temp,3.)*4.6+
                      vec3(1.,.56,.103)*pow(temp,7.)*7.4+
                      vec3(1.,.94,.76)*pow(temp,14.)*6.;
        vec3 fire=smoke+emission;
        float front=0.;
        vec3 ash=vec3(0);
        if(shell<.31&&!farView){
            vec3 q=vec3((rho-W)/R*13.,u.y*13.,atan(u.x,u.z)*21.);
            q.y-=a*1.75;
            float nf=fb(q+f*1.3);
            float sd=shell-.13+.23*(nf-.5)+.17*(detail-.5)+.09*(up-.5);
            front=S(.04,-.04,sd)*S(.0,.85,a);
            float lit=pow(sat(.35+u.y*2.2+.8*(nf-.5)),3.);
            ash=vec3(.083,.047,.033)*(.34+nf)+vec3(1.,.491,.19)*lit*(1.38-.98*cool);
        }
        float absorb=(1.-exp(-(dens*13.+front*14.)*.031/cs));
        col+=tr*absorb*mix(fire,ash,front);
        tr*=1.-absorb;
        z-=dz;
    }
    return col+tr*bg;
}
vec3 ground(vec2 p){
    vec2 v=p-impact();
    float a=max(age,0.);
    float R=brad(a);
    float d=length(v);
    vec2 groundPos=vec2(v.x,v.y/.123);
    float rho=length(groundPos);
    float ds=rho-wave(a);
    float j=fb(vec3(p*35.,t*1.3));
    float front=exp(-abs(ds)*12.)*S(.0,.34,age);
    vec2 uv=p/vec2(1.77778,-1.)+.5;
    uv.x+=.008*sin(t*.32);
    uv+=(j-.5)*(.024*front+.008*S(-.6,.4,age)*exp(-d*1.9));
    vec3 base=textureLod(basin,uv,0.).rgb;
    vec3 c=pow(base,vec3(2.23))*.63;
    float valley=S(.60,.66,uv.y);
    float dawn=S(-4.,0.,age);
    float beam=exp(-sq((v.x+.01)/(.036+.21*dawn+R)))*S(.0,-.09,v.y);
    float caustic=S(.28,.61,base.r+.11*(j-.5));
    vec3 gold=vec3(1.,.32,.071);
    float illumination=age<0.?.13*dawn+.58*pow(dawn,9.):1.91*exp(-a*.43)+.19;
    c+=gold*illumination*base.r*base.r*(.16+2.*valley+beam*caustic*11.);
    c+=gold*exp(-length(p-center())*3.3)*illumination*.21;
    c+=gold*valley*beam*caustic*illumination*exp(4.*v.y);
    if(age<2.5)c=comet(c,p);
    if(age>=0.){
        float f=exp(-a*6.3);
        c+=vec3(1.,.73,.39)*f*24.*exp(-d*2.1);
        c+=vec3(1.,.65,.33)*front*(.12+.56*exp(-abs(ds)*116.))*valley*S(.11,.31,base.r);
        float airwave=length(vec2(v.x,v.y*1.18))-wave(a)*.91;
        c+=vec3(1.,.68,.39)*S(-.01,.11,v.y)*exp(-abs(airwave)*30.)*(.12+.59*exp(-a))*(.4+j);
        if(a>.001)c=pyro(c,v,a,R,.123,false);
        c+=vec3(1.,.69,.27)*f*7.2*exp(-d*4.);
        c+=gold*(.19+f)*exp(-d*2.8)*exp(-a*.33);
        float dust=S(6.,8.25,a)*(1.35-v.y+.48*(fb(vec3(p*6.,a*1.5))-.5));
        c=mix(c,vec3(.25,.108,.044)*(.38+j),sat(dust));
    }
    return c;
}
void main(){
    vec2 p=(gl_FragCoord.xy-.5*size)/size.y+shake();
    vec3 c;
    if(t<12.5)c=comet(earth(p)*(t<6.5?.64:.35),p);
    else if(t<CUT)c=ground(p/scaleG());
    else{
        c=earth(p);
        vec2 v=p-epic();
        float r=(.126+.015*last)*planetR()*.62;
        c=pyro(c,v,2.+last*.53,r,tilt(),true);
        c+=vec3(1.,.208,.026)*exp(-length(v)*11.)*(.71-.068*last);
    }
    frag=vec4(min(c,vec3(48.))*weight,1.);
}
