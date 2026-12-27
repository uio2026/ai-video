"""Estimate a depth map for each photograph so the camera can move through it."""

import os
from pathlib import Path

import cv2
import numpy as np
import onnxruntime as ort

os.chdir(Path(__file__).resolve().parent)
from assets import path_of
from shots import SHOTS


def box(a, r):
    return cv2.boxFilter(a, -1, (2 * r + 1, 2 * r + 1), borderType=cv2.BORDER_REFLECT)


def refine(guide, d, r=10, eps=4e-4):
    """Guided filter: snap the soft depth edges to edges in the photograph."""
    mg, md = box(guide, r), box(d, r)
    a = (box(guide * d, r) - mg * md) / (box(guide * guide, r) - mg * mg + eps)
    b = md - a * mg
    return box(a, r) * guide + box(b, r)


def main():
    out = Path("build/depth")
    out.mkdir(exist_ok=True)
    net = None
    for path in sorted({Path(path_of(s["src"])) for s in SHOTS if s["kind"] == "photo"}):
        target = out / (path.stem + ".png")
        if target.exists():
            continue
        if net is None:
            opts = ort.SessionOptions()
            opts.intra_op_num_threads = max(2, os.cpu_count() // 2)
            net = ort.InferenceSession("build/depth.onnx", opts, providers=["CPUExecutionProvider"])
        im = cv2.imdecode(np.fromfile(path, "u1"), cv2.IMREAD_COLOR)
        h, w = im.shape[:2]
        k = 700 / min(h, w)
        size = [round(v * k / 14) * 14 for v in (w, h)]
        x = cv2.resize(im, size, interpolation=cv2.INTER_AREA)[..., ::-1].astype("f4") / 255
        x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        d = net.run(None, {net.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype("f4")})[0].squeeze()
        lo, hi = np.percentile(d, [1, 99])
        d = np.clip((d - lo) / (hi - lo), 0, 1).astype("f4")
        dims = (1600, round(1600 * h / w))
        guide = cv2.cvtColor(cv2.resize(im, dims, interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        d = cv2.dilate(cv2.resize(d, dims, interpolation=cv2.INTER_CUBIC), np.ones((5, 5), "u1"))
        d = np.clip(refine(guide.astype("f4") / 255, d), 0, 1)
        cv2.imwrite(str(target), (d * 65535).astype("u2"))
        print("depth", path.stem, dims, flush=True)


if __name__ == "__main__":
    main()
