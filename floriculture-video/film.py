"""Render the rostrum camera moves, archive sequences, lighting, graphics and bilingual text."""
from pathlib import Path
import math, subprocess as sp, sys, functools, time
import cv2
import moderngl as gl
from PIL import Image
import numpy as np
from graphics import W,H,base,sub,overlay,check_fonts,covers,ramp,events,plate
from shots import T,cues,cuts

FPS=24
ctx=gl.create_standalone_context(require=330)
target=ctx.simple_framebuffer((W,H),components=3)
target.use()
prog=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){
    vec2 xy=vec2(gl_VertexID%2,gl_VertexID/2);
    uv=xy;
    gl_Position=vec4(xy*2.-1.,0.,1.);
}
""",fragment_shader="""#version 330
in vec2 uv;
out vec4 frag;
uniform sampler2D a,b,part,letters;
uniform vec4 cameraA,cameraB;
uniform vec2 fire,air;
uniform float blend,osd,caption,fade,clock,dim,leftShade,rightShade;
float hash(vec2 p){
    vec3 q=fract(p.xyx*vec3(.1031,.1030,.0973));
    q+=dot(q,q.yzx+33.33);
    return fract((q.x+q.y)*q.z);
}
vec3 sampleScene(sampler2D src,vec4 camera,float candle,float dust){
    vec2 q=(uv-.5)*camera.zw+camera.xy;
    vec3 c=texture(src,q).rgb;
    if(candle>.1){
        vec2 r=(q-vec2(.916,.203))*vec2(1.78,1.);
        vec2 s=(q-vec2(.834,.34))*vec2(1.78,1.);
        float light=exp(-dot(r,r)*38.)+exp(-dot(s,s)*55.);
        c+=vec3(1.,.53,.12)*(.7+light)*(.022*sin(clock*7.5)+.01*cos(clock*17.)+.01*sin(clock*24.));
    }
    if(dust>.1){
        for(int j=0;j<3;j++){
            float f=float(j);
            vec2 x=uv*vec2(1.78,1.)*(3.+4.*f)+vec2(.053*clock*(1.+f),.065*clock);
            vec2 id=floor(x);
            vec2 p=fract(x)-.2-.6*vec2(hash(id),hash(id+24.));
            p+=.10*sin(clock*.7+id);
            float h=hash(id+10.);
            float particle=exp(-dot(p,p)*3400.)*.17;
            c+=vec3(1.,.87,.65)*particle*h*(.52+.48*sin(3.*id.x+clock));
        }
    }
    return c;
}
void main(){
    vec3 c=sampleScene(a,cameraA,fire.x,air.x);
    if(blend>.0){
        vec3 d=sampleScene(b,cameraB,fire.y,air.y);
        c=sqrt(mix(c*c,d*d,blend));
    }
    float radius=dot(uv-.5,uv-.5);
    c*=1.033-.35*radius;
    c*=1.-dim-leftShade*(1.-smoothstep(.12,.61,uv.x))-rightShade*smoothstep(.42,.86,uv.x);
    vec4 ink=texture(part,uv);
    c*=1.-.59*smoothstep(.695,.951,uv.y);
    c=mix(c,ink.rgb,ink.a*osd);
    if(uv.y>920./1080.){
        vec4 letter=texture(letters,vec2(uv.x,(uv.y*1080.-920.)/160.));
        c=mix(c,letter.rgb,letter.a*caption);
    }
    frag=vec4(c*fade,1.);
}
""")
vao=ctx.vertex_array(prog,[])
for i,k in enumerate(['a','b','part','letters']):prog[k].value=i
textures={}
cache={}
movies={}


def upload(slot,im):
    if cache.get(slot) is im:return
    if slot in textures:textures[slot].release()
    if isinstance(im,np.ndarray):
        h,w,_=im.shape
        tex=ctx.texture((w,h),3,im.tobytes())
        tex.swizzle='BGR1'
    else:
        tex=ctx.texture(im.size,len(im.getbands()),im.tobytes())
        if im.mode=='RGB':
            tex.build_mipmaps()
            tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    tex.repeat_x=tex.repeat_y=False
    textures[slot]=tex
    cache[slot]=im


@functools.lru_cache(4)
def source_frame(n,frame):
    if n not in movies:
        cap=cv2.VideoCapture('assets/'+n+'.mp4')
        assert cap.isOpened(),n
        movies[n]=cap
    cap=movies[n]
    pos=int(cap.get(cv2.CAP_PROP_POS_FRAMES))
    if pos!=frame:
        if frame<pos or frame-pos>10:cap.set(cv2.CAP_PROP_POS_FRAMES,frame)
        else:
            for _ in range(frame-pos):cap.grab()
    ok,im=cap.read()
    assert ok
    return im


def framefrom(n,sec):
    frame=sec*30000/1001
    i=int(frame)
    return cv2.addWeighted(source_frame(n,i),i+1-frame,source_frame(n,i+1),frame-i,0)


def transition(k):
    start,_,_,_,fade,_=cuts[k]
    return start-fade*.5,start+fade*.5


def render(t):
    k=max(i for i in range(len(cuts)) if transition(i)[1]<=t or i==0)
    j=k
    amount=0.
    if k+1<len(cuts) and t>=transition(k+1)[0]:
        j=k+1
        amount=ramp((t-transition(j)[0])/max(.01,cuts[j][4]))
    active={cuts[k][1],cuts[j][1]}
    for old in list(textures):
        if old not in active and old not in ('osd','sub'):
            textures.pop(old).release()
            cache.pop(old)
    fire,air=[],[]
    for channel,idx in enumerate((k,j)):
        start,n,p,q,f,v=cuts[idx]
        a=transition(idx)[0]
        b=transition(idx+1)[1] if idx+1<len(cuts) else T['end']
        r=max(0,min(1,(t-a)/(b-a)))
        u=r*.45+ramp(r)*.55
        if v and (channel==0 or idx!=k):
            upload(n,framefrom(n,v[0]*(1-r)+v[1]*r))
        elif n not in textures:upload(n,base(n))
        tex=textures[n]
        tex.use(channel)
        x,y,s=[i+(l-i)*u for i,l in zip(p,q)]
        sx=min(s,1.,tex.height/tex.width*W/H)
        sy=sx*tex.width/tex.height*H/W
        prog[['cameraA','cameraB'][channel]].value=(max(sx*.5,min(x,1-sx*.5)),max(sy*.5,min(y,1-sy*.5)),sx,sy)
        fire.append(float(n=='altar'))
        air.append(float(n in ['vase','tulips','crates','night','field']))
    part,alpha=overlay(t)
    upload('osd',part)
    textures['osd'].use(2)
    i=next((i for i,(a,b,_,_) in enumerate(cues) if a<=t<b),-1)
    upload('sub',sub(i))
    textures['sub'].use(3)
    a,b=cues[i][:2]
    caption=0 if i<0 else min(ramp((t-a)/.09),ramp((b-t)/.09))
    def during(x,y):
        return alpha if T[x]-.16<=t<T[y]-.18 else 0.
    for key,val in dict(fade=min(ramp(t/.9),ramp((T['end']-t)/1.36)),blend=amount,fire=fire,air=air,
                        osd=alpha,caption=caption,clock=t,dim=.58*alpha if T['calendar']<=t<T['cold']+3.52 else 0.,
                        leftShade=.73*during('magnolia','peony'),rightShade=.73*during('peony','wish')).items():
        prog[key].value=val
    vao.render(gl.TRIANGLE_STRIP,vertices=4)
    return target.read(components=3,alignment=1)


def proof():
    covers()
    for i in range(len(cues)):sub(i)
    for _,_,k in events:plate(k,72)
    check_fonts()
    sheet=Image.new('RGB',(5*352,math.ceil(len(cuts)/5)*198))
    for i,(a,n,*_) in enumerate(cuts):
        b=cuts[i+1][0] if i+1<len(cuts) else T['end']
        t=a+(b-a)*.56
        im=Image.frombytes('RGB',(W,H),render(t))
        im.save(f'build/proof{i:02}.jpg',quality=90)
        sheet.paste(im.resize((352,198),Image.Resampling.LANCZOS),(352*(i%5),198*(i//5)))
    sheet.save('build/sheet.jpg',quality=94)
    print('Checked all captions and graphics')


def encode():
    start=time.time()
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),
         '-i','-','-i','build/mix.wav','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
         '-c:v','libx264','-preset','veryfast','-crf','14','-threads','10','-colorspace','bt709',
         '-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',
         '-metadata','title=The Flower Calendar | Floriculture and Floral Culture',
         '-metadata','artist=Uio and Codex','build/master.mp4']
    p=sp.Popen(cmd,stdin=sp.PIPE)
    try:
        for i in range(T['end']*FPS):
            p.stdin.write(render(i/FPS))
            if i%480==0:print(i//FPS,'seconds, elapsed',round(time.time()-start,1),flush=True)
    finally:
        p.stdin.close()
        if p.wait():raise RuntimeError('FFmpeg encode failed')
    check_fonts()
    Path('build/master.mp4').replace('out/flower-calendar.mp4')


if __name__=='__main__':
    proof()
    if '--proof' not in sys.argv:encode()
