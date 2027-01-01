"""Get the pictures ready: small ones are enlarged four times by a neural network, and for each one the distance of everything in it is estimated.

With the distances the camera can move into a picture, so that near things pass in front of far ones. Nothing in a picture is repainted: the
enlarged version keeps a third of the original grain, and no face is animated. The films are taken apart into pictures, and Muybridge's sheet
into its frames. python prepare.py [key ...]
"""
import os, sys
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent; os.chdir(HERE); DML = HERE.parents[1] / '2026-12/napoleon-video/build/dml'
for d in (HERE / 'build/dml', DML):            # an optional build of the runtime that can use any graphics card on Windows
    if (d / 'onnxruntime').exists(): sys.path.insert(0, str(d)); break
from assets import PICTURES, path
SMALL, TOP = 1700, 4200
PAD = dict(sassoncam=(254, 1.34, .10), m87days=(255, 1.04, .03), walden=(6, 1.02, .0))            # pictures that are seen whole: the colour of the margin, how wide it is, and how far up they move
def out(k): return HERE / f'build/ready/{k}.jpg'
def far(k): return HERE / f'build/depth/{k}.png'
def read(f): return cv2.imdecode(np.fromfile(str(f), 'u1'), cv2.IMREAD_COLOR)
def save(f, im, *a): f.parent.mkdir(parents=True, exist_ok=True); cv2.imencode(f.suffix, im, list(a))[1].tofile(str(f))
def session(f):
    import onnxruntime as ort
    o = ort.SessionOptions(); o.log_severity_level = 3; o.intra_op_num_threads = 4; has = ort.get_available_providers(); return ort.InferenceSession(str(f), o, providers=[p for p in ('DmlExecutionProvider', 'CPUExecutionProvider') if p in has])
def enlarge(im, net, tile=192, pad=16):
    h, w = im.shape[:2]; a = cv2.copyMakeBorder(im, pad, pad + tile, pad, pad + tile, cv2.BORDER_REFLECT)[..., ::-1].astype('f4') / 255; o = np.zeros((h * 4 + tile * 4, w * 4 + tile * 4, 3), 'f4'); name = net.get_inputs()[0].name
    for y in range(0, h, tile):
        for x in range(0, w, tile): r = net.run(None, {name: a[y:y + tile + 2 * pad, x:x + tile + 2 * pad].transpose(2, 0, 1)[None]})[0][0].transpose(1, 2, 0); o[y * 4:(y + tile) * 4, x * 4:(x + tile) * 4] = r[pad * 4:(pad + tile) * 4, pad * 4:(pad + tile) * 4]
    return np.clip(np.clip(o[:h * 4, :w * 4, ::-1], 0, 1) * 255 * .68 + cv2.resize(im, (w * 4, h * 4), interpolation=cv2.INTER_LANCZOS4).astype('f4') * .32, 0, 255).astype('u1')
def refine(g, d, r=12, eps=5e-4):
    """Snap the soft edges of the distances to the edges in the picture."""
    b = lambda a: cv2.boxFilter(a, -1, (2 * r + 1,) * 2, borderType=cv2.BORDER_REFLECT); mg, md = b(g), b(d); a = (b(g * d) - mg * md) / (b(g * g) - mg * mg + eps); return b(a) * g + b(md - a * mg)
def main(keys):
    grow = net = None
    for k in keys:
        if not path(k).exists(): print('not there yet:', k); continue
        if not out(k).exists():
            im = read(path(k))
            if im.shape[1] < SMALL: grow = grow or session('build/enlarge.onnx'); im = enlarge(im, grow)
            if k in PAD: h, w = im.shape[:2]; c, m, up = PAD[k]; W_ = int(max(w, h * 16 / 9) * m); H_ = int(W_ * 9 / 16); y, x = (H_ - h) // 2 - min(int(up * H_), (H_ - h) // 2), (W_ - w) // 2; im = cv2.copyMakeBorder(im, y, H_ - h - y, x, W_ - w - x, cv2.BORDER_CONSTANT, value=(c,) * 3)
            s = min(1., TOP / max(im.shape[:2])); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im; save(out(k), im, cv2.IMWRITE_JPEG_QUALITY, 95); print(k, im.shape[1], 'x', im.shape[0], flush=True)
        if not far(k).exists():
            im = read(out(k)); h, w = im.shape[:2]
            if max(h, w) > 3 * min(h, w): save(far(k), np.full((64, 64), 115, 'u1')); continue            # a long strip stays flat
            net = net or session('build/depth.onnx'); s = min(518 / min(h, w), 980 / max(h, w)); H, W = (int(round(v * s / 14)) * 14 for v in (h, w)); a = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 255
            d = net.run(None, {net.get_inputs()[0].name: ((a - (.485, .456, .406)) / (.229, .224, .225)).astype('f4').transpose(2, 0, 1)[None]})[0].squeeze(); lo, hi = np.percentile(d, (1, 99)); d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1).astype('f4'); S = 1400 / max(h, w); g = cv2.cvtColor(cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype('f4') / 255; d = refine(g, cv2.resize(d, g.shape[::-1], interpolation=cv2.INTER_CUBIC)); save(far(k), (np.clip(cv2.GaussianBlur(d, (0, 0), 2.), 0, 1) * 255).astype('u1'))
CLIPS = dict(pentax=(0, 21), prontor=(0, 10))                     # which seconds of the films are used
def clips():
    import subprocess as sp
    for k, (t, d) in CLIPS.items():
        o = HERE / f'build/film/{k}'
        if o.exists() or not (HERE / f'build/films/{k}.webm').exists(): continue
        o.mkdir(parents=True); sp.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-t', str(d), '-i', str(HERE / f'build/films/{k}.webm'), '-vf', 'fps=30,scale=1920:-2:flags=lanczos', '-q:v', '2', str(o / '%04d.jpg')], check=True); print(k, len(list(o.iterdir())), 'pictures', flush=True)
def horses():
    """Muybridge's sheet, cut into its eleven pictures of the gallop, each with the horse in the middle."""
    f = path('sallie')
    if not f.exists() or out('run10').exists(): return
    a = read(f); k = a.shape[1] / 1536; w, h = 296, 166.5
    for i in range(11):
        x0, y0 = (98, 440, 785, 1132)[i % 4], (48, 290, 533)[i // 4]; c = cv2.cvtColor(a[int((y0 + 50) * k):int((y0 + 160) * k), int(x0 * k):int((x0 + 318) * k)], cv2.COLOR_BGR2GRAY); m = (cv2.GaussianBlur(c, (0, 0), 5) < 92).sum(0); cx = x0 + (m * np.arange(len(m))).sum() / m.sum() / k; cx = min(max(cx, x0 + w / 2 + 2), x0 + 318 - w / 2); y = y0 + 105
        q = a[int((y - h / 2) * k):int((y + h / 2) * k), int((cx - w / 2) * k):int((cx + w / 2) * k)]; q = cv2.resize(q, (1920, 1080), interpolation=cv2.INTER_CUBIC); q = cv2.addWeighted(q, 1.5, cv2.GaussianBlur(q, (0, 0), 3), -.5, 0); save(out(f'run{i:02d}'), q, cv2.IMWRITE_JPEG_QUALITY, 94); save(far(f'run{i:02d}'), np.full((64, 64), 115, 'u1'))
    print('run 11', flush=True)
if __name__ == '__main__': main(sys.argv[1:] or list(PICTURES)); sys.argv[1:] or clips(); sys.argv[1:] or horses(); print('pictures ready')
