#version 330
in vec2 uv;
out vec4 outColor;
uniform sampler2D town0,town1,town2,tower,house,still,bridge,train,wires;
uniform vec2 center,size;
uniform float t,zoom,on,fade;
float hash(vec2 p){
 vec3 q=fract(p.xyx*vec3(.1031,.103,.0973));
 q+=dot(q,q.yzx+33.33);
 return fract((q.x+q.y)*q.z);
}
float noise(vec2 p){
 vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);
}
float cloud(vec2 p){
 float f=0.,a=.53;
 for(int i=0;i<5;i++){f+=a*noise(p);p=p*2.08+7.35;a*=.49;}
 return f;
}
vec3 blend(vec3 c,vec4 a){return mix(c,a.rgb,a.a);}
vec4 flatLayer(sampler2D tex,vec2 p){
 vec2 st=(p+vec2(600,0))/vec2(3120,1020);
 return texture(tex,st)*step(0.,st.y)*step(st.y,1.);
}
float lamp(vec2 p,float s){return exp(-length(p)/s);}
vec3 city(vec2 p){
 vec2 motion=center-vec2(960,540);
 vec2 sky=p-motion*.66;
 float h=clamp((sky.y+155.)/698.,0.,1.);
 vec3 c=mix(vec3(.031,.063,.164),vec3(.42,.71,.81),h*h);
 vec2 dist=sky-vec2(746,184);
 float r=length(dist);
 c+=vec3(.49,.61,.62)*(.49*exp(-r*.007)+.73*(1.-smoothstep(59.,61.,r)));
 vec2 g=sky*.0042+vec2(t*.027,.0);
 float f=cloud(g*vec2(1,2.8)+cloud(g));
 c=mix(c,vec3(.12,.25,.42)*(.59+.48*h)+.15*h,smoothstep(.39,.8,f)*.82);
 c+=vec3(.036,.073,.083)*cloud(g*vec2(2.,13.));
 c=blend(c,flatLayer(town0,p-motion*.51));
 c=blend(c,flatLayer(tower,p-motion*.39));
 c=blend(c,flatLayer(town1,p-motion*.29));
 c=blend(c,flatLayer(town2,p-motion*.117));
 vec2 a=(p-vec2(762,0))/vec2(830.,930.);
 if(min(a.x,a.y)>0. && max(a.x,a.y)<1.)c=blend(c,texture(house,a));
 vec2 w=p-vec2(1168.,454.);
 float glow=lamp(w,77.);
 vec3 amber=vec3(1.,.477,.13);
 c+=amber*glow*.27*on;
 if(abs(w.x)<46.5 && abs(w.y)<48.5){
    float curtain=abs(w.x+1.)-32.-6.*sin(w.y*.047+sin(t*1.18)*.28);
    float folds=.65+.27*sin(w.x*1.69+sin(t*1.18+w.y*.045));
    float intensity=.56+.54*lamp(w-vec2(19.,0.),33.)+.09*noise(w*.094);
    vec3 lit=vec3(1.4,.69,.23)*intensity+vec3(.66,.62,.28)*lamp(w-vec2(20.,0.),12.);
    c=mix(vec3(.13,.219,.31),lit,on);
    c*=mix(1.,folds,smoothstep(-.4,.6,curtain));
    if(w.y>31. && w.x>1.)c*=.43;
    vec4 obj=texture(still,(p-vec2(1060,340))/vec2(220,210));
    obj.rgb=mix(vec3(.03,.064,.10),obj.rgb,on);
    c=blend(c,obj);
 }
 c+=amber*on*(.24*glow+.45*lamp(w-vec2(21.,-1.),26.));
 float sm=262.-p.y;
 if(sm>0.&&sm<208.){
    float sx=(p.x-1075.+sm*.66+7.*sin(sm*.06-t*.92))/(9.+sm*.31);
    c+=vec3(.104,.133,.157)*exp(-sx*sx-sm*.013)*cloud(p*.036+vec2(-t*.41,t*.63));
 }
 vec2 q=p+motion*.24;
 float head=(t-42.15)*406.-174.;
 vec2 rail=(q-vec2(head-1800.,620.))/vec2(1800,140);
 if(min(rail.x,rail.y)>0.&&max(rail.x,rail.y)<1.)c=blend(c,texture(train,rail));
 c+=vec3(.64,.79,1.)*(lamp(q-vec2(head-14.,698.),33.)+.47*lamp((q-vec2(head+14.,698.))*vec2(.25,1.),18.));
 c=blend(c,flatLayer(bridge,q));
 return c;
}
float rain(vec2 p,float seed,float scale){
 p=p/scale;
 p.x+=p.y*.214+seed;
 p.y-=t*419.;
 vec2 a=floor(p/vec2(17.,126.));
 vec2 st=mod(p,vec2(17.,126.));
 float h=hash(a);
 float dx=abs(st.x-2.-h*13.);
 float dy=(st.y-17.-hash(a+427.)*89.)/(5.+11.*h);
 return max(0.,1.-dx/.97)*max(0.,1.-abs(dy))*step(.44,h);
}
void main(){
 vec2 screen=vec2(uv.x,1.-uv.y);
 vec2 p=(screen-.5)*size/zoom+center;
 float ref=p.y-844.;
 vec2 wp=p;
 if(ref>0.){
    float a=noise(vec2(p.x*.024+t*.6,p.y*.49-t*.9))-.5;
    float b=noise(vec2(p.x*.008,p.y*.085-t*.74))-.5;
    wp.x+=a*41.+28.*b;
    wp.y=844.-ref*2.35+(a*29.+b*27.)*(1.+ref*.024);
 }
 vec3 c=city(wp);
 if(ref>0.){
    c*=vec3(.56,.63,.73);
    c+=vec3(.038,.089,.151)*(.43+.57*noise(vec2(p.x*.023+t*.4,p.y*.43)));
    c+=on*vec3(.81,.38,.11)*exp(-abs(wp.x-1168.)*.019)*pow(noise(vec2(wp.x*.035+t,p.y*.81+t*.65)),3.);
 }
 vec2 motion=center-vec2(960,540);
 c=blend(c,flatLayer(wires,p+motion*.56));
 float wet=.076*rain(p,1.,.88)+.13*rain(p+motion*.31,9.,1.71)+.18*rain(p+motion*.88,34.,2.4);
 c+=vec3(.63,.81,.98)*wet;
 float paper=cloud(p*.049)*.084+noise(p*.59)*.043;
 c=c*(.9+paper*1.41)+paper*.21;
 c*=1.04-.76*dot(screen-.5,screen-.5);
 c+=.024*(hash(gl_FragCoord.xy+floor(t*12.))-.5);
 outColor=vec4(c*fade,1.);
}
