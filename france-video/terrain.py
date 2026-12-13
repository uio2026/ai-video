"""Turn elevation tiles into the relief map: a lit colour plate and a height field."""

import json
import math
import os
from pathlib import Path

import cv2
import numpy as np

from assets import TILE_ZOOM, TILES

X0, Y0 = TILES[0]
COLS, ROWS = TILES[-1][0] - X0 + 1, TILES[-1][1] - Y0 + 1
ASPECT = COLS / ROWS
WIDE, TALL = COLS * 256, ROWS * 256

STOPS = [
    ("PARIS", "巴黎", 2.352, 48.857, "DAYS 1–4"),
    ("STRASBOURG", "斯特拉斯堡", 7.752, 48.573, "DAYS 5–6"),
    ("LYON", "里昂", 4.860, 45.760, "DAYS 7–8"),
    ("AVIGNON", "阿维尼翁", 4.806, 43.949, "DAYS 9–10"),
    ("NICE", "尼斯", 7.262, 43.705, "DAYS 11–12"),
]
# Simplified course of the railway between the stops.
COURSE = [
    [(2.352, 48.857), (2.95, 48.96), (3.99, 49.21), (5.27, 48.98), (6.17, 48.95), (7.2, 48.76), (7.752, 48.573)],
    [(7.752, 48.573), (7.36, 48.08), (7.34, 47.74), (6.86, 47.60), (6.02, 47.31), (5.04, 47.15), (4.85, 46.78), (4.80, 46.28), (4.860, 45.760)],
    [(4.860, 45.760), (5.02, 45.45), (4.96, 45.0), (4.80, 44.45), (4.806, 43.949)],
    [(4.806, 43.949), (5.02, 43.70), (5.32, 43.46), (5.42, 43.31), (5.93, 43.13), (6.42, 43.42), (6.77, 43.42), (7.02, 43.55), (7.262, 43.705)],
]


def uv(lon, lat):
    """Longitude and latitude in plate heights, from the north-west corner."""
    n = 2**TILE_ZOOM
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return (x - X0) / ROWS, (y - Y0) / ROWS


def rings(geometry):
    groups = geometry["coordinates"]
    if geometry["type"] == "Polygon":
        groups = [groups]
    for polygon in groups:
        yield polygon


def lines(geometry):
    parts = geometry["coordinates"]
    return [parts] if geometry["type"] == "LineString" else parts


def points(ring):
    a = np.asarray(ring, "f8")[:, :2]
    lat = np.radians(np.clip(a[:, 1], -80, 80))
    n = 2**TILE_ZOOM
    x = ((a[:, 0] + 180) / 360 * n - X0) / ROWS
    y = ((1 - np.arcsinh(np.tan(lat)) / np.pi) / 2 * n - Y0) / ROWS
    return np.stack([x, y], 1) * TALL


def inside_plate(p):
    (a, b), (c, d) = p.min(0), p.max(0)
    return c > 0 and d > 0 and a < WIDE and b < TALL


def load(name):
    return json.loads(Path(f"build/ne/{name}.geojson").read_text(encoding="utf8"))["features"]


def ramp(h, stops):
    xs = [s[0] for s in stops]
    rgb = np.array([[int(s[1][i : i + 2], 16) for i in (1, 3, 5)] for s in stops], "f4") / 255
    return np.stack([np.interp(h, xs, rgb[:, k]).astype("f4") for k in range(3)], -1)


def main():
    height = np.zeros((TALL, WIDE), "f4")
    for x, y in TILES:
        t = cv2.imread(f"build/terrain/{x}_{y}.png").astype("f4")
        j, i = (y - Y0) * 256, (x - X0) * 256
        height[j : j + 256, i : i + 256] = t[..., 2] * 256 + t[..., 1] + t[..., 0] / 256 - 32768
    land, france = np.zeros((2, TALL, WIDE), "u1")
    for f in load("admin_0_countries"):
        here = f["properties"]["ADMIN"] == "France"
        for polygon in rings(f["geometry"]):
            p = points(polygon[0])
            if not inside_plate(p):
                continue
            q = [np.round(np.clip(p, -2e5, 2e5) * 16).astype("i4")]
            cv2.fillPoly(land, q, 255, cv2.LINE_AA, 4)
            if here:
                cv2.fillPoly(france, q, 255, cv2.LINE_AA, 4)
    water = np.zeros((TALL, WIDE), "u1")
    for f in load("lakes"):
        if not f["geometry"]:
            continue
        for polygon in rings(f["geometry"]):
            p = points(polygon[0])
            if inside_plate(p):
                cv2.fillPoly(water, [np.round(p * 16).astype("i4")], 255, cv2.LINE_AA, 4)
    for f in load("rivers_lake_centerlines"):
        rank = f["properties"].get("scalerank") or 9
        if not f["geometry"] or rank > 7:
            continue
        for part in lines(f["geometry"]):
            p = points(part)
            if inside_plate(p):
                wide = 5 if rank < 5 else 3 if rank < 7 else 2
                cv2.polylines(water, [np.round(p * 16).astype("i4")], False, 255, wide, cv2.LINE_AA, 4)
    shore = land.astype("f4") / 255
    up = np.maximum(height, 0) * shore
    up = cv2.GaussianBlur(up, (0, 0), 1.1)

    # Light from the north-west, with shadows thrown by the higher ground.
    metres = 40075016 / 2**TILE_ZOOM / 256 * math.cos(math.radians(46.5))
    z = up * 3.3 / metres
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=0.125), cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=0.125)
    sun = np.array([-0.62, -0.52, 0.60])
    sun /= np.linalg.norm(sun)
    light = (-gx * sun[0] - gy * sun[1] + sun[2]) / np.sqrt(gx**2 + gy**2 + 1)
    light = np.clip(light, 0, 1) / sun[2]
    small = cv2.resize(z, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA) / 2
    shadow = np.zeros_like(small)
    slope = sun[2] / math.hypot(sun[0], sun[1])
    rows, cols = small.shape
    for k in range(1, 70):
        dx, dy = round(0.766 * k), round(0.643 * k)
        higher = small[: rows - dy, : cols - dx] - k * slope
        part = shadow[dy:, dx:]
        np.maximum(part, np.clip((higher - small[dy:, dx:]) / 1.6, 0, 1), out=part)
    shadow = cv2.resize(cv2.GaussianBlur(shadow, (0, 0), 1.0), (WIDE, TALL))
    broad = cv2.resize(cv2.GaussianBlur(cv2.resize(z, (WIDE // 8, TALL // 8), interpolation=cv2.INTER_AREA), (0, 0), 5), (WIDE, TALL))
    hollow = np.clip((broad - z) * 0.018, -0.10, 0.22)

    ground = ramp(up, [(0, "#a9bf78"), (120, "#b9c781"), (300, "#d3cd8c"), (650, "#d9ba80"),
                       (1200, "#bd946a"), (1900, "#a98a76"), (2500, "#d9d4cf"), (3000, "#ffffff")])
    abroad = ramp(up, [(0, "#cfcdbb"), (600, "#d0c6b0"), (1600, "#b9ab9a"), (2500, "#dedad6"), (3000, "#f8f8f8")])
    inside = cv2.GaussianBlur(france.astype("f4") / 255, (0, 0), 1.0)[..., None]
    rgb = abroad * (1 - inside) + ground * inside
    shade = np.clip(0.30 + 0.70 * light, 0.2, 1.35) * (1 - 0.42 * shadow) * (1 - hollow)
    rgb *= shade[..., None] * np.array([1.03, 1.0, 0.95], "f4") + (1 - shade[..., None]) * np.array([0.02, 0.04, 0.12], "f4")
    wet = (water.astype("f4") / 255 * shore * 0.85)[..., None]
    rgb = rgb * (1 - wet) + np.array([0.30, 0.56, 0.68], "f4") * wet

    deep = cv2.GaussianBlur(np.maximum(-height, 0), (0, 0), 16)
    # The northern Adriatic soundings meet in a hard-edged block, so blend that corner.
    x, y = (round(v * TALL) for v in uv(12.3, 45.9))
    corner = deep[y:, x:]
    calm = cv2.resize(cv2.GaussianBlur(cv2.resize(corner, None, fx=0.1, fy=0.1), (0, 0), 14), corner.shape[::-1])
    blend = np.clip(np.arange(corner.shape[1]) / 200, 0, 1) * np.clip(np.arange(corner.shape[0]) / 200, 0, 1)[:, None]
    deep[y:, x:] = corner * (1 - blend) + calm * blend
    sea = ramp(deep, [(0, "#6fb7bf"), (60, "#4b9fb2"), (200, "#2f86a3"), (1200, "#1c6488"), (3000, "#124a70")])
    away = cv2.distanceTransform((land < 128).astype("u1"), cv2.DIST_L2, 5)
    sea += (np.exp(-away / 7) * 0.22 + np.exp(-away / 40) * 0.05)[..., None]
    s = shore[..., None]
    rgb = rgb * s + sea * (1 - s)
    edge = cv2.morphologyEx(france, cv2.MORPH_GRADIENT, np.ones((3, 3), "u1")).astype("f4") / 255
    edge = (cv2.GaussianBlur(edge, (0, 0), 1.0) * shore)[..., None] * 0.65
    rgb = rgb * (1 - edge) + np.array([1, 0.98, 0.92], "f4") * edge
    plate = (np.clip(rgb, 0, 1) * 255).astype("u1")
    cv2.imwrite("build/map_color.png", plate[..., ::-1])
    np.save("build/map_height.npy", cv2.resize(up, (3072, 2048), interpolation=cv2.INTER_AREA))
    print("relief map", plate.shape)


if __name__ == "__main__":
    os.chdir(Path(__file__).resolve().parent)
    if not Path("build/map_color.png").exists():
        main()
