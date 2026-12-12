#version 330
in vec3 wp,local,norm,axis;
flat in vec4 alloy;
out vec4 frag;
uniform vec3 key,eye;
uniform int shot;
uniform mat4 light;
uniform sampler2DShadow depth;
uniform float gate,burst,time;
float hash(vec2 p){
 vec3 q=fract(p.xyx*vec3(.1231,.1317,.0991));
 q+=dot(q,q.zxy+31.7);
 return fract((q.x+q.y)*q.z);
}
void main(){
 int id=int(alloy.x+.5);
 float hot=alloy.z;
 vec2 st=axis.x>.75?local.zy:(axis.y>.75?local.xz:local.xy);
 vec2 uv=st*vec2(1.6,3.2)+alloy.y*41.;
 float lod=length(fwidth(uv));
 vec2 cell=floor(uv);
 float h=hash(cell);
 vec2 g=abs(fract(uv)-.5);
 float panel=(.73+h*.49)*(1.-.68*smoothstep(.46,.49,max(g.x,g.y)));
 panel=mix(panel,1.,smoothstep(.08,.36,lod));
 vec2 fine=st*vec2(8.,17.);
 vec2 micro=floor(fine);
 float microcell=hash(micro+alloy.y);
 vec2 sub=abs(fract(fine)-.5);
 float cut=step(.82,hash(floor(uv*1.32)));
 float lines=step(.37,sub.y)*step(.54,microcell);
 float thin=max(sub.x,sub.y);
 float etch=(.83+.3*microcell)*(1.-.58*step(.45,thin)-.42*lines);
 panel*=mix(1.,etch*(1.-.55*cut),1.-smoothstep(.4,2.,lod*5.));
 vec3 n=normalize(norm);
 vec3 v=normalize(eye-wp);
 if(dot(n,v)<0.)n=-n;
 vec3 r=reflect(-v,n);
 float nl=dot(n,key);
 float fres=pow(1.-max(0.,dot(n,v)),4.);
 vec3 col=vec3(.21,.26,.33);
 if(id==0)col=vec3(.69,.71,.738);
 if(id==2)col=vec3(.83,.36,.084);
 if(id==3)col=vec3(.075,.088,.104);
 if(id==4)col=vec3(.039,.095,.13);
 vec3 q=(light*vec4(wp+n*.054,1.)).xyz*.5+.5;
 float vis=1.;
 if(all(lessThan(abs(q-.5),vec3(.499)))){
  vis=.25*(textureOffset(depth,q,ivec2(1,0))+textureOffset(depth,q,ivec2(-1,0))+
    textureOffset(depth,q,ivec2(0,1))+textureOffset(depth,q,ivec2(0,-1)));
 }
 vec3 rad=normalize(vec3(wp.xy,.001));
 float ao=.3+.7*smoothstep(-3.,5.,local.y+abs(local.z)*.6);
 float sky=.55+.45*r.y;
 vec3 env=vec3(.048,.096,.178)*(.23+sky*sky*1.4)*ao;
 env+=vec3(.043,.023,.016)*(1.-sky);
 env+=vec3(.057,.24,.52)*(hot*.46+gate*.41+burst*2.)*max(0.,-dot(n,normalize(wp)));
 env+=vec3(.1,.49,.91)*alloy.w*.74;
 float spec=pow(max(0.,dot(r,key)),id==0?37.:94.);
 vec3 sun=vec3(2.6,1.77,1.03)*vis;
 vec3 rgb=col*(env+sun*max(0.,nl)*.66)*alloy.y*panel;
 rgb+=sun*spec*(.62+.72*fres)*(.41+col);
 rgb+=vec3(.2,.44,.67)*fres*(.22+.48*sky)*ao;
 vec2 s=st*vec2(12.,21.);
 float glass=hash(floor(s));
 float lamp=step(.64,glass)*step(.15,fract(s.x))*step(.41,fract(s.y));
 float occ=mix(lamp,.13,smoothstep(.21,1.,length(fwidth(s))));
 if(id==4)rgb+=mix(vec3(1.,.34,.085),vec3(.37,.72,1.),step(.78,h))*occ*(.66+1.35*h);
 if(id<4){
  float dotlight=step(.994,microcell)*step(.36,sub.y);
  rgb+=vec3(.73,1.17,1.37)*dotlight*(1.-smoothstep(.02,.17,lod));
 }
 if(id==5)rgb=vec3(.69,2.9,5.);
 if(id==6)rgb=vec3(4.,1.52,.29);
 if(id==7)rgb=vec3(.015,.093,.14)+vec3(.17,1.55,3.55)*hot*(1.+.3*sin(time*6.+local.x));
 if(id==9){
  vec2 g=abs(fract(st*vec2(1.7,1.2))-.5);
  float grid=mix(1.-.83*step(.46,max(g.x,g.y)),.86,smoothstep(.25,1.,lod));
  float sheen=pow(abs(dot(r,normalize(vec3(-.42,.31,.86)))),5.);
  float tint=sin(local.y*.41+time*1.8+wp.x*.04)*.5+.5;
  vec3 gold=mix(vec3(.59,.124,.022),vec3(1.,.58,.11),tint);
  rgb=grid*gold*(.21+sheen*1.34+alloy.w*1.91)*alloy.y;
  rgb+=vec3(.56,.23,.016)*pow(tint,9.)+sun*spec;
 }
 if(id==10){
  float river=abs(local.x-1.27*sin(wp.z*.226+sin(wp.z*.48)*.43));
  float shore=smoothstep(.8,1.18,river+.19*microcell+.19*h);
  vec3 grass=mix(vec3(.008,.057,.022),vec3(.29,.49,.069),.48*microcell+.52*h);
  vec3 water=mix(vec3(.008,.048,.124),vec3(.04,.38,.57),.36*microcell+.64*abs(r.z));
  float meadow=.61+.14*sin(local.x*3.+wp.z)+.25*hash(floor(st*1.63));
  float roads=smoothstep(2.34,2.5,abs(local.x));
  grass*=mix(meadow,.54,roads);
  rgb=mix(water,grass,shore)*(.14+hot*.95);
  rgb+=vec3(.76,.69,.54)*pow(abs(dot(r,normalize(vec3(-wp.xy,.5)))),54.)*(1.-shore);
 }
 if(id==11)rgb=mix(vec3(.14,.16,.19),vec3(4.,3.35,1.98),hot);
 if(shot==14){
   if(id<=4)rgb+=col*(.24+.61*max(0.,dot(n,-rad)))*vec3(1.,.96,.87)*panel;
   float air=1.-exp(-.0067*length(wp-eye));
   rgb=mix(rgb,vec3(.106,.251,.45),air*.78);
   rgb+=vec3(1.,.75,.42)*exp(-length(wp.xy)*.22)*1.33;
 }
 if(id==12){
  vec2 u=local.xy;
  float grid=length(u)*120.;
  float core=pow(max(dot(r,normalize(vec3(.42,.6,.58))),0.),16.);
  float cell=hash(floor(u*32.));
  rgb=mix(vec3(.009,.019,.051),vec3(.045,.093,.18),cell);
  rgb+=vec3(.031,.12,.21)*pow(abs(sin(grid)),12.);
  rgb+=vec3(.33,.13,.029)*max(0.,dot(n,-normalize(wp)))+vec3(.57,.41,.13)*core;
  rgb+=vec3(.005,.079,.17)*hot*(.42+.68*cell)+vec3(.36,.09,.016)*alloy.w;
 }
 if(shot>=16){
  if(id!=5 && id!=7 && id!=8)rgb*=.28+.85*smoothstep(-.85,.58,dot(normalize(wp),normalize(vec3(-.7,.65,.08))));
 }
 if(shot>=16 && id<5){
  rgb+=vec3(1.24,.22,.027)*max(0.,dot(n,-normalize(wp)))*panel;
 }
 if(id==8)rgb=vec3(6.,.045,.004);
 frag=vec4(rgb,1.);
}
