"""Relief map of Japan and its neighbours: a lit colour plate, a height field and the old provinces."""

import concurrent.futures as cf
import json
import math
import os
from pathlib import Path

import cv2
import numpy as np

os.chdir(Path(__file__).resolve().parent)
import provinces

ZOOM = 9
TILES = [(x, y) for x in range(432, 464) for y in range(182, 211)]
X0, Y0 = TILES[0]
COLS, ROWS = TILES[-1][0] - X0 + 1, TILES[-1][1] - Y0 + 1
ASPECT = COLS / ROWS
WIDE, TALL = COLS * 256, ROWS * 256


def uv(lon, lat):
    """Longitude and latitude in plate heights, from the north-west corner."""
    n = 2**ZOOM
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return (x - X0) / ROWS, (y - Y0) / ROWS


def points(ring):
    a = np.asarray(ring, "f8")[:, :2]
    lat = np.radians(np.clip(a[:, 1], -80, 80))
    n = 2**ZOOM
    x = ((a[:, 0] + 180) / 360 * n - X0) / ROWS
    y = ((1 - np.arcsinh(np.tan(lat)) / np.pi) / 2 * n - Y0) / ROWS
    return np.stack([x, y], 1) * TALL


def load(name):
    return json.loads(Path(f"build/ne/{name}.geojson").read_text(encoding="utf8"))["features"]


def ramp(h, stops):
    xs = [s[0] for s in stops]
    rgb = np.array([[int(s[1][i : i + 2], 16) for i in (1, 3, 5)] for s in stops], "f4") / 255
    return np.stack([np.interp(h, xs, rgb[:, k]).astype("f4") for k in range(3)], -1)


def fetch_tiles():
    from assets import fetch

    base = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium"
    with cf.ThreadPoolExecutor(8) as pool:
        list(pool.map(lambda t: fetch(f"{base}/{ZOOM}/{t[0]}/{t[1]}.png", f"build/terrain/{t[0]}_{t[1]}.png"), TILES))


def main():
    fetch_tiles()
    height = np.zeros((TALL, WIDE), "f4")
    for x, y in TILES:
        t = cv2.imread(f"build/terrain/{x}_{y}.png").astype("f4")
        j, i = (y - Y0) * 256, (x - X0) * 256
        height[j : j + 256, i : i + 256] = t[..., 2] * 256 + t[..., 1] + t[..., 0] / 256 - 32768
    land = np.zeros((TALL, WIDE), "u1")
    for f in load("admin_0_countries"):
        g = f["geometry"]["coordinates"]
        for polygon in [g] if f["geometry"]["type"] == "Polygon" else g:
            p = points(polygon[0])
            (a, b), (c, d) = p.min(0), p.max(0)
            if c > 0 and d > 0 and a < WIDE and b < TALL:
                cv2.fillPoly(land, [np.round(np.clip(p, -2e5, 2e5) * 16).astype("i4")], 255, cv2.LINE_AA, 4)
    water = np.zeros((TALL, WIDE), "u1")
    for f in load("lakes"):
        if f["geometry"]:
            g = f["geometry"]["coordinates"]
            for polygon in [g] if f["geometry"]["type"] == "Polygon" else g:
                p = points(polygon[0])
                if p.max() > 0 and p[:, 0].min() < WIDE and p[:, 1].min() < TALL and p.min() > -1e5:
                    cv2.fillPoly(water, [np.round(p * 16).astype("i4")], 255, cv2.LINE_AA, 4)
    shore = land.astype("f4") / 255
    wet = water.astype("f4") / 255
    up = cv2.GaussianBlur(np.maximum(height, 0) * shore, (0, 0), 1.2)

    metres = 40075016 / 2**ZOOM / 256 * math.cos(math.radians(36))
    z = up * 3.0 / metres
    gx = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=0.125)
    gy = cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=0.125)
    sun = np.array([-0.60, -0.55, 0.62])
    sun /= np.linalg.norm(sun)
    light = np.clip((-gx * sun[0] - gy * sun[1] + sun[2]) / np.sqrt(gx**2 + gy**2 + 1), 0, 1) / sun[2]
    broad = cv2.GaussianBlur(cv2.resize(z, None, fx=0.125, fy=0.125, interpolation=cv2.INTER_AREA), (0, 0), 5)
    hollow = np.clip((cv2.resize(broad, (WIDE, TALL)) - z) * 0.016, -0.10, 0.22)

    ground = ramp(up, [(0, "#e3cf9b"), (80, "#dcc68c"), (300, "#c8ae74"), (800, "#b1945f"),
                       (1500, "#9c8259"), (2200, "#c9b894"), (3000, "#f6efdd")])
    shade = np.clip(0.26 + 0.74 * light, 0.16, 1.30) * (1 - hollow)
    rgb = ground * shade[..., None] + (1 - np.minimum(shade, 1))[..., None] * np.array([0.05, 0.06, 0.12], "f4")
    deep = cv2.GaussianBlur(np.maximum(-height, 0), (0, 0), 14)
    sea = ramp(deep, [(0, "#3f7796"), (80, "#2c6288"), (400, "#1e4a72"), (2000, "#143558"), (6000, "#0c2340")])
    lake = wet[..., None] * shore[..., None]
    rgb = rgb * (1 - lake) + np.array([0.20, 0.42, 0.56], "f4") * lake
    away = cv2.distanceTransform((land < 128).astype("u1"), cv2.DIST_L2, 5)
    # Painted shore lines, as on an old picture map.
    rings = np.exp(-away / 26) * (0.5 + 0.5 * np.cos(np.sqrt(away) * 3.1)) * (away > 1)
    sea += (np.exp(-away / 5) * 0.20 + rings * 0.10)[..., None]
    s = shore[..., None]
    rgb = rgb * s + sea * (1 - s)
    cv2.imwrite("build/map_color.png", (np.clip(rgb, 0, 1) * 255).astype("u1")[..., ::-1])
    np.save("build/map_height.npy", cv2.resize(up, (3072, 3072 * ROWS // COLS), interpolation=cv2.INTER_AREA))
    owner = provinces.paint(points, TALL, WIDE)
    owner[water > 127] = 0
    cv2.imwrite("build/map_province.png", owner)
    print("relief map", WIDE, TALL)


if __name__ == "__main__":
    if not Path("build/map_province.png").exists():
        main()
