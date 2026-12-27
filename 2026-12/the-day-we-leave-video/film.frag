#version 330
uniform sampler2D plate, cap, lettering, relief;
uniform float t, age, pct, fade, title, sub, flight;
uniform vec3 camera;
uniform vec2 crop;
uniform int shot;
in vec2 uv;
out vec4 outColor;

float hash(vec2 v) {
    vec3 p=fract(v.xyx*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
float noise(vec2 v){
    vec2 i=floor(v), f=fract(v);
    f=f*f*(3.-2.*f);
    return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),
               mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float fb(vec2 p){return .54*noise(p)+.28*noise(p*2.05)+.14*noise(p*4.2)+.04*noise(p*8.6);}
float sq(float x){return x*x;}
float spot(vec2 p,float r){return exp(-dot(p,p)/(r*r));}
float dust(vec2 p,float grid,float speed,float radius){
    p=p*vec2(1.778,1.)*grid;
    p.y+=t*speed;
    vec2 i=floor(p);
    vec2 r=fract(p)-.5+.31*sin(43.*vec2(hash(i),hash(i+15.))+.71*t);
    return spot(r,radius)*pow(hash(i-3.3),3.)*(.55+.45*sin(t*1.25+hash(i)*30.));
}

// A measured perspective scan through a height field of streets, blocks and water.
vec3 model(vec2 p){
    float a=-.65+.65*pct;
    mat2 spin=mat2(cos(a),sin(a),-sin(a),cos(a));
    vec3 eye=vec3(spin*vec2(0.,-1.02+.12*pct),.61);
    vec3 f=normalize(vec3(0,.05,.01)-eye);
    vec3 x=normalize(cross(f,vec3(0,0,1))),y=cross(x,f);
    vec3 d=normalize(f+.83*((p.x-.5)*1.778*x+(.5-p.y)*y));
    vec3 pos=eye+d*((.2-eye.z)/d.z);
    vec4 m=vec4(0);
    float tide=.016+.038*smoothstep(.04,.85,pct);
    for(int i=0;i<295;i++){
        m=textureLod(relief,pos.xy*.34+.5,0.);
        if(pos.z<=max(tide,m.r*.2))break;
        pos+=d*.0029;
    }
    vec3 lo=pos-d*.0029;
    for(int i=0;i<5;i++){
        vec3 mid=(pos+lo)*.5;
        float level=textureLod(relief,mid.xy*.34+.5,0.).r*.2;
        if(mid.z<=max(level,tide)) pos=mid;
        else lo=mid;
    }
    vec2 q=pos.xy*.34+.5;
    m=textureLod(relief,q,0.);
    vec3 col;
    if(m.r*.2<tide){
        col=mix(vec3(.04,.34,.48),vec3(.21,.89,.98),.4+.6*noise(q*vec2(200,650)+t*2.));
        col+=.09*cos(q.y*850.+t*5.);
    }else{
        float roof=smoothstep(-.008,0.,pos.z-m.r*.2);
        col=mix(vec3(.095,.18,.22),vec3(.38,.5,.49),roof);
        col+=m.b*vec3(.53,.29,.14);
        col+=m.g*(1.-roof)*vec3(.9,.55,.24)*(.5+.5*cos(pos.z*565.));
        float band=abs(fract((q.x-.5)*26.)-.5);
        col+=.2*smoothstep(.46,.5,band);
    }
    col+=vec3(.3,.7,.85)*exp(-500.*abs(q.y-.28-.45*pct));
    return mix(col,vec3(.02,.07,.11),smoothstep(.15,.62,length(q-.5)));
}

// Arc of accelerating flight, with dispersing exhaust in a crosswind.
vec3 launch(vec2 p,float sec){
    float tm=max(0.,sec);
    float rise=.016*tm+.006*tm*tm;
    float z=.723-p.y;
    float h=max(0.,z);
    float lag=max(0.,tm-(sqrt(.000256+.024*h)-.016)/.012);
    float drift=min(lag,16.);
    float center=.602+.48*h*h;
    float x=(p.x-center)*1.778;
    vec2 r=vec2((p.x-.602-.48*rise*rise)*1.778,rise-z);
    float fire=smoothstep(-.4,.45,sec);
    float n=fb(vec2(x*82.,z*49.-.22*sec));
    float dx=x-.0014*drift*(.9+sin(h*25.)+.45*sin(h*83.+t*.2));
    float w=(.0028+.0019*drift+.047*exp(-120.*h)*min(1.,tm*.42))*(.52+n);
    float plume=exp(-sq(dx/w))*smoothstep(-.003,.003,rise-z)*smoothstep(-.006,.005,z);
    vec3 light=mix(vec3(1.,.56,.34),vec3(1.,.88,.69),n)*plume*(.48+n)*exp(-.099*lag);
    light+=vec3(1.,.58,.13)*exp(-sq(x/.004)-26.*abs(z-rise));
    light+=vec3(1.,.45,.12)*(.32*spot(r,.082)+.86*spot(r,.023)+.38*spot(r*vec2(1,27),.11));
    light+=vec3(1.,.94,.77)*(2.3*spot(r,.008)+.5*spot(r*vec2(17,1),.048));
    light+=vec3(1.,.46,.19)*spot(vec2(x,z*1.8),.15)*exp(-.38*tm)*.95;
    return fire*light;
}

void main(){
    vec2 p=(uv-.5)*crop/camera.z+camera.xy;
    vec3 c=texture(plate,p).rgb;
    if(shot==7) c=model(uv);
    if(shot==0){
        float glint=smoothstep(.58,.91,c.r)*(1.-smoothstep(.43,.6,p.y));
        c+=glint*.27*sin(hash(floor(p*580.))*6.+t*2.);
        c+=vec3(1.,.52,.21)*spot((p-vec2(.825,.605))*vec2(1.778,1.),.16)*pct*.42;
    }
    if(shot==2){
        float h=.62-p.y;
        float x=p.x-.361-h*.14;
        float steam=fb(vec2(x*62.,p.y*9.+t*1.3));
        c+=smoothstep(.42,.8,steam)*exp(-sq((x+.018*sin(h*16.-t*2.))/(.009+.08*max(h,0.))))*
            smoothstep(0.,.1,h)*(1.-smoothstep(.1,.51,h))*.26;
    }
    if(shot==8 || shot==4){
        float gleam=smoothstep(.72,.98,c.b)*smoothstep(.58,.94,c.r);
        c+=gleam*.38*smoothstep(.34,.62,p.y)*sin(500.*p.x+840.*p.y+t*5.);
    }
    if(shot==9){
        c+=vec3(1.,.58,.25)*smoothstep(.1,1.,pct)*(.12+.52*spot((p-vec2(.454,.15))*vec2(1.778,1.),.019));
    }
    if(shot==3 || shot==10 || shot==13){
        float dep=p.y-.73;
        float mask=smoothstep(.0,.026,dep)*smoothstep(.079,.092,abs(p.x-.5)-max(0.,dep-.075)*.68)
                   *(1.-smoothstep(.87,.99,p.y));
        float waves=fb(vec2(p.x*41.+t*.5,p.y*202.-t*1.9));
        c+=mask*(waves-.5)*vec3(.11,.16,.25);
        c+=smoothstep(.59,.92,c.b)*(1.-smoothstep(.1,.6,p.y))*.33*sin(3.*t+floor(p.x*500.)*8.);
        if(shot!=3){
            c+=launch(p,flight);
            float refl=exp(-sq((p.x-.602-.05*(waves-.5))/(.006+.034*max(0.,dep))));
            c+=mask*vec3(1.,.64,.28)*refl*waves*smoothstep(-.35,.4,flight)*exp(-.19*flight)*1.7;
        }
    }
    if(shot==11 || shot==14){
        float beam=fb(vec2((p.x-.1)*20./(p.y+.48)+.6*t,p.y+.13*t));
        c+=vec3(.33,.61,.67)*(beam-.48)*.49;
        c+=vec3(.6,.88,1.)*(dust(p,12.,1.5,.028)+.63*dust(p,24.,2.2,.041));
        float line=sin(48.*p.x+20.*p.y+2.1*t)+sin(p.x*75.-p.y*28.+t*1.7)+sin(57.*p.y-t*2.);
        c+=vec3(.6,.93,1.)*.115*exp(-sq(line*3.))*beam;
    }
    if(shot==12 || shot==15){
        c+=vec3(1.,.76,.39)*(.55+.45*sin(t*3.+p.x*30.))*spot((p-vec2(.5,.81))*vec2(1.4,1.),.59)*.088;
    }
    if(shot>0 && shot<10 && shot!=7){
        c+=vec3(1.,.81,.52)*(.32*dust(p,11.,.39,.046)+.18*dust(p,21.,.32,.025));
        c+=vec3(1.,.69,.35)*.082*spot(p-vec2(.12+.3*pct,.14),.38);
    }
    c*=1.-.32*dot(uv-.5,uv-.5);
    c+=(hash(gl_FragCoord.xy+fract(t*.39)*183.)-.5)*.022;
    c*=1.-.63*smoothstep(.727,1.,uv.y)*sub;
    vec4 s=texture(cap,vec2(uv.x,(uv.y*1080.-900.)/180.));
    if(uv.y>900./1080.) c=mix(c,s.rgb,s.a*sub);
    vec4 l=texture(lettering,uv);
    c=mix(c,l.rgb,l.a*title);
    outColor=vec4(c*fade,1.);
}
