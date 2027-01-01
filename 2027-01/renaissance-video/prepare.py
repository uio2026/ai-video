"""Get the pictures ready: small ones are enlarged four times by a neural network, and for each one the distance of everything in it is estimated.

With the distances the camera can move into a picture, so that near things pass in front of far ones. Nothing in a picture is repainted: the
enlarged version keeps a third of the original grain, and no face is animated. python prepare.py [key ...]
"""
import os, sys
from pathlib import Path
import cv2, numpy as np
HERE = Path(__file__).resolve().parent; os.chdir(HERE); DML = HERE.parents[1] / '2026-12/napoleon-video/build/dml'
for d in (HERE / 'build/dml', DML):            # an optional build of the runtime that can use any graphics card on Windows
    if (d / 'onnxruntime').exists(): sys.path.insert(0, str(d)); break
from assets import PICTURES, path
SMALL, TOP = 1700, 4200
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
            s = min(1., TOP / max(im.shape[:2])); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else im; save(out(k), im, cv2.IMWRITE_JPEG_QUALITY, 95); print(k, im.shape[1], 'x', im.shape[0], flush=True)
        if not far(k).exists():
            im = read(out(k)); h, w = im.shape[:2]
            if max(h, w) > 3 * min(h, w): save(far(k), np.full((64, 64), 115, 'u1')); continue            # a long strip stays flat
            net = net or session('build/depth.onnx'); s = min(518 / min(h, w), 980 / max(h, w)); H, W = (int(round(v * s / 14)) * 14 for v in (h, w)); a = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)[..., ::-1].astype('f4') / 255
            d = net.run(None, {net.get_inputs()[0].name: ((a - (.485, .456, .406)) / (.229, .224, .225)).astype('f4').transpose(2, 0, 1)[None]})[0].squeeze(); lo, hi = np.percentile(d, (1, 99)); d = np.clip((d - lo) / max(hi - lo, 1e-6), 0, 1).astype('f4'); S = 1400 / max(h, w); g = cv2.cvtColor(cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype('f4') / 255; d = refine(g, cv2.resize(d, g.shape[::-1], interpolation=cv2.INTER_CUBIC)); save(far(k), (np.clip(cv2.GaussianBlur(d, (0, 0), 2.), 0, 1) * 255).astype('u1'))
if __name__ == '__main__': main(sys.argv[1:] or list(PICTURES)); print('pictures ready')
