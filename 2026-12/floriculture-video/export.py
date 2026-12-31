"""Encode the upload copy from the master and verify both at full resolution."""
import json
import re
import subprocess as sp
from pathlib import Path
import sys

from PIL import Image, JpegImagePlugin
import numpy as np
import soundfile as sf
from scipy.signal import correlate

MASTER='out/flower-calendar.mp4'
COPY='out/flower-calendar_compressed.mp4'


def compress(crf):
    sp.run(['ffmpeg','-y','-nostdin','-loglevel','error','-i',MASTER,'-map','0:v:0','-map','0:a:0',
            '-c:v','libx264','-preset','slow','-crf',str(crf),'-tune','film','-profile:v','high','-pix_fmt','yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-x264-params','keyint=300',
            '-c:a','copy','-movflags','+faststart','build/sharing.mp4'],check=True)
    Path('build/sharing.mp4').replace(COPY)


def check_sync(lines):
    """Cross-correlate each isolated voice take with the decoded stereo mix."""
    raw=sp.check_output(['ffmpeg','-v','error','-i',MASTER,'-map','0:a','-ar','24000',
                         '-ac','1','-f','f32le','-'])
    mono=np.frombuffer(raw,'f')
    offsets=[]
    for t,path in lines:
        take,rate=sf.read(path,dtype='float32')
        assert rate==24000
        a=round(t*rate)
        segment=mono[a-2400:a+len(take)+2400]
        lag=correlate(segment,take,'valid').argmax()-2400
        offsets.append(abs(lag)/24)
    assert max(offsets)<10
    print(len(lines),'spoken lines, maximum offset in ms',max(offsets))


def check():
    timeline,cues,voice=json.loads(Path('build/timeline.json').read_text())
    duration=timeline['end']
    assert all(a<b and (i==0 or cues[i-1][1]<=a) for i,(a,b,*_) in enumerate(cues))
    assert cues[-1][1] < duration
    for t,_ in voice:
        assert min(abs(t-a-.08) for a,*_ in cues)<.001
    sums=[]
    for name in [MASTER,COPY]:
        cmd=['ffprobe','-v','error','-show_streams','-show_format','-of','json',name]
        probe=json.loads(sp.check_output(cmd))
        v,a=probe['streams']
        assert (v['width'],v['height'],v['pix_fmt'],v['color_space'],v['r_frame_rate'])==(1920,1080,'yuv420p','bt709','24/1')
        assert int(v['nb_frames'])==24*duration
        assert (a['codec_name'],a['sample_rate'],a['channels'])==('aac','48000',2)
        assert max(abs(float(q['duration'])-duration) for q in [v,a,probe['format']])<.025
        sums.append(sp.check_output(['ffmpeg','-v','error','-i',name,'-map','0:a','-c','copy','-f','hash','-']))
        print(name,Path(name).stat().st_size,v['nb_frames'],a['duration'],sums[-1].decode().strip())
    assert sums[0]==sums[1]
    check_sync(voice)
    assert Path(COPY).stat().st_size<Path(MASTER).stat().st_size
    select=r"select=not(mod(n\,24)),setpts=N/(24*TB)"
    comp=f'[0:v]{select}[a];[1:v]{select}[b];[a][b]ssim=stats_file=build/ssim.log'
    sp.run(['ffmpeg','-v','error','-xerror','-i',MASTER,'-i',COPY,'-filter_complex',comp,'-an','-f','null','-'],check=True)
    scores=list(map(float,re.findall(r'All:([\d.]+)',Path('build/ssim.log').read_text())))
    print('sampled SSIM',len(scores),sum(scores)/len(scores),'minimum',min(scores))
    assert len(scores)==duration and sum(scores)/len(scores)>.98
    for path,size in [('out/cover.jpg',(1920,1080)),('out/cover-vertical.jpg',(1080,1920))]:
        with Image.open(path) as im:
            assert im.size==size and JpegImagePlugin.get_sampling(im)==0


if __name__=='__main__':
    if '--check' not in sys.argv:compress(20)
    check()
