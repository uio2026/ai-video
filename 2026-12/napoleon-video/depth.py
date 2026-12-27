"""Enlarge the small pictures, and estimate how far away everything in each picture is, so the camera can move into it."""

import os
import sys
from pathlib import Path

import cv2
import numpy as np

os.chdir(Path(__file__).resolve().parent)
if Path("build/dml/onnxruntime").exists():  # an optional build that can use any Windows GPU
    sys.path.insert(0, str(Path("build/dml").resolve()))
import onnxruntime as ort

from assets import PICTURES, raw_path, view_path

SMALL = 1750  # pictures narrower than this are enlarged four times


def session(path):
    o = ort.SessionOptions()
    o.log_severity_level = 3
    o.intra_op_num_threads = max(2, os.cpu_count() // 2)
    want = [p for p in ("DmlExecutionProvider", "CUDAExecutionProvider", "CPUExecutionProvider") if p in ort.get_available_providers()]
    return ort.InferenceSession(path, o, providers=want)


def enlarge(im, net, tile=192, pad=16):
    h, w = im.shape[:2]
    a = cv2.copyMakeBorder(im, pad, pad + tile, pad, pad + tile, cv2.BORDER_REFLECT)[..., ::-1].astype("f4") / 255
    out = np.zeros((h * 4 + tile * 4, w * 4 + tile * 4, 3), "f4")
    name = net.get_inputs()[0].name
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            t = a[y : y + tile + 2 * pad, x : x + tile + 2 * pad].transpose(2, 0, 1)[None]
            r = net.run(None, {name: t})[0][0].transpose(1, 2, 0)
            out[y * 4 : (y + tile) * 4, x * 4 : (x + tile) * 4] = r[pad * 4 : (pad + tile) * 4, pad * 4 : (pad + tile) * 4]
    big = np.clip(out[: h * 4, : w * 4, ::-1], 0, 1) * 255
    # keep some of the original grain, which the network smooths away
    return np.clip(big * 0.72 + cv2.resize(im, (w * 4, h * 4), interpolation=cv2.INTER_LANCZOS4).astype("f4") * 0.28, 0, 255).astype("u1")


def box(a, r):
    return cv2.boxFilter(a, -1, (2 * r + 1, 2 * r + 1), borderType=cv2.BORDER_REFLECT)


def refine(guide, d, r=10, eps=4e-4):
    """Guided filter: snap the soft depth edges to edges in the picture."""
    mg, md = box(guide, r), box(d, r)
    a = (box(guide * d, r) - mg * md) / (box(guide * guide, r) - mg * mg + eps)
    b = md - a * mg
    return box(a, r) * guide + box(b, r)


def main():
    for folder in ("build/depth", "build/large"):
        Path(folder).mkdir(exist_ok=True)
    grow = net = None
    for name in PICTURES:
        if name == "carte" or not Path(raw_path(name)).exists():
            continue
        im = cv2.imdecode(np.fromfile(raw_path(name), "u1"), cv2.IMREAD_COLOR)
        big = Path(f"build/large/{name}.png")
        if im.shape[1] < SMALL and max(im.shape[:2]) < 2300 and not big.exists():
            grow = grow or session("build/enlarge.onnx")
            im = enlarge(im, grow)
            if max(im.shape[:2]) > 5200:
                im = cv2.resize(im, None, fx=5200 / max(im.shape[:2]), fy=5200 / max(im.shape[:2]), interpolation=cv2.INTER_AREA)
            cv2.imwrite(str(big), im)
            print("enlarged", name, im.shape[1::-1], flush=True)
        target = Path(f"build/depth/{name}.png")
        if target.exists():
            continue
        net = net or session("build/depth.onnx")
        h, w = im.shape[:2]
        k = 560 / min(h, w)
        size = [round(v * k / 14) * 14 for v in (w, h)]
        x = cv2.resize(im, size, interpolation=cv2.INTER_AREA)[..., ::-1].astype("f4") / 255
        x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        d = net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype("f4")})[0].squeeze()
        lo, hi = np.percentile(d, [1, 99])
        d = np.clip((d - lo) / (hi - lo), 0, 1).astype("f4")
        dims = (1400, round(1400 * h / w))
        guide = cv2.cvtColor(cv2.resize(im, dims, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        d = cv2.GaussianBlur(cv2.resize(d, dims, interpolation=cv2.INTER_CUBIC), (0, 0), 3)
        d = np.clip(refine(guide.astype("f4") / 255, d), 0, 1)
        cv2.imwrite(str(target), (cv2.GaussianBlur(d, (0, 0), 2.0) * 255).astype("u1"))
        print("depth", name, flush=True)


if __name__ == "__main__":
    main()
