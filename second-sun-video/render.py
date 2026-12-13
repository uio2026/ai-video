"""Second Sun | deterministic GPU renderer and encoder."""
from pathlib import Path
import argparse
import subprocess as sp
import time
import os
import moderngl as gl
import numpy as np
from PIL import Image

os.chdir(Path(__file__).resolve().parent)
for path in ('out','build'):
    Path(path).mkdir(exist_ok=True)
args = argparse.ArgumentParser()
args.add_argument('--height',type=int,default=2160)
args.add_argument('--stills',type=float,nargs='+')
args.add_argument('--samples',type=int,default=3)
args.add_argument('--amf',action='store_true')
args.add_argument('--preview',action='store_true')
opt=args.parse_args()
if not (opt.preview or opt.stills) and opt.height!=2160:
    args.error('Use --preview for resolutions other than 4K')
if opt.samples<1:
    args.error('Choose at least one temporal sample')
H=opt.height
W=H*16//9
ctx=gl.create_standalone_context(require=330)
print(ctx.info['GL_RENDERER'], W,H, flush=True)

def source(name):
    return Path(name+'.glsl').read_text(encoding='utf-8-sig')

shared='#version 330\n'+source('common')
fullscreen="""#version 330
void main(){
  gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);
}"""
def prog(vert,frag):
    pg=ctx.program(vertex_shader=vert,fragment_shader=frag)
    if 'size' in pg:pg['size']=(W,H)
    return pg,ctx.vertex_array(pg,[])
main,surface=prog(fullscreen,shared+source('scene'))
post,grade=prog(fullscreen,shared+source('post'))
dust,particles=prog(shared+source('particles'),shared+source('spark'))
textures=[]
Image.MAX_IMAGE_PIXELS=100_000_000
for i,(sampler,name) in enumerate(zip(('basin','land','cities','weather'),('basin.png','day.jpg','night.jpg','cloud.jpg'))):
    im=Image.open(Path('assets')/name).convert('RGB')
    tx=ctx.texture(im.size,3,im.tobytes())
    tx.filter=(gl.LINEAR,gl.LINEAR)
    tx.repeat_y=False
    tx.use(i)
    main[sampler]=i
    textures.append(tx)
rnd=np.random.default_rng(382).integers(0,256,(128,128,128),dtype='u1')
field=ctx.texture3d(rnd.shape,1,rnd.tobytes())
field.use(4)
main['field']=4
hdr=ctx.texture((W,H),4,dtype='f2')
hdr.repeat_x=hdr.repeat_y=False
hdr.use(5)
post['frameTex']=5
buf=ctx.framebuffer([hdr])
out=ctx.simple_framebuffer((W,H),components=4)
def frame(t):
    buf.use()
    buf.clear()
    ctx.enable(gl.BLEND)
    ctx.blend_func=gl.ONE,gl.ONE
    count=1 if opt.stills else opt.samples
    main['weight']=1/count
    dust['weight']=1/count
    for sample in range(count):
        # Expose only within the current shot, over a 180 degree shutter.
        tm=t+sample/(48*count)
        main['t']=tm
        surface.render(vertices=3)
        dust['t']=tm
        particles.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=3450 if t>=16.5 else 790)
    ctx.disable(gl.BLEND)
    hdr.build_mipmaps()
    out.use()
    post['t']=t
    grade.render(vertices=3)
    return out.read(components=4)

start=time.monotonic()
if opt.stills:
    for t in opt.stills:
        im=Image.frombytes('RGBA',(W,H),frame(t)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im.convert('RGB').save(f'build/s{round(t*24):04d}.jpg',quality=96,subsampling=0)
        print(t,round(time.monotonic()-start,2),flush=True)
else:
    video='build/preview.mp4' if opt.preview else 'out/Second-Sun-4K.mp4'
    enc=['-c:v','libx264','-preset','veryfast','-crf','16']
    if opt.amf:
        enc=['-c:v','h264_amf','-quality','quality','-rc','cqp','-qp_i','14','-qp_p','16','-g','48']
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','24','-i','pipe:0','-i','build/mix.wav','-vf','vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']+enc+['-c:a','aac','-b:a','320k','-movflags','+faststart',video]
    with sp.Popen(cmd,stdin=sp.PIPE) as process:
        for i in range(720):
            process.stdin.write(frame(i/24))
            if i%48==0:print(i,round(time.monotonic()-start,2),flush=True)
    if process.returncode: raise RuntimeError('Encoding failed')
    print(video,round(time.monotonic()-start,2))
