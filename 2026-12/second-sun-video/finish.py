"""Extract the two covers from the release and check all video and audio packets."""
import json
import os
from pathlib import Path
from subprocess import run, check_output
from PIL import Image

os.chdir(Path(__file__).resolve().parent)
movie='out/Second-Sun-4K.mp4'
streams=json.loads(check_output(['ffprobe','-v','error','-of','json','-show_streams',movie]))['streams']
v,a=streams
assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(3840,2160,'24/1','720')
assert a['channels']==2 and int(a['sample_rate'])==48000
assert all(abs(float(s['duration'])-30)<.002 for s in streams)
run(['ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-'],check=True)
for path,ts,filters,dims in [
    ('out/cover.jpg','1.875','scale=1920:1080:flags=lanczos',(1920,1080)),
    ('out/cover-vertical.jpg','9.75','crop=1216:2160:1432:0,scale=1080:1920:flags=lanczos',(1080,1920))]:
    run(['ffmpeg','-loglevel','error','-y','-ss',ts,'-i',movie,'-frames:v','1','-vf',filters,
         '-pix_fmt','yuvj444p','-q:v','1',path],check=True)
    with Image.open(path) as im:
        assert im.size==dims and len(im.layer)==3 and len({ch[1:3] for ch in im.layer})==1
        print(path,im.size,'4:4:4')
print('Verified 720 frames, 4K, 24 fps, 30 seconds, stereo.')
