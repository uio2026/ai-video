"""Old provinces of Japan as a picture whose values are province numbers.

Modern prefecture outlines (Natural Earth) are divided between the old provinces they cover:
each point goes to the nearest of the seed points listed here. The inner borders are therefore
approximate, which the film says on screen.
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np

SEEDS = {
    "Aomori": {"陸奥": [(140.9, 40.8)]},
    "Iwate": {"陸奥": [(141.3, 39.6)]},
    "Miyagi": {"陸奥": [(140.9, 38.4)]},
    "Fukushima": {"陸奥": [(140.2, 37.4)]},
    "Akita": {"出羽": [(140.4, 39.7)]},
    "Yamagata": {"出羽": [(140.1, 38.4)]},
    "Ibaraki": {"常陸": [(140.3, 36.3), (140.3, 36.05)], "下総": [(139.85, 36.05), (140.0, 35.92)]},
    "Tochigi": {"下野": [(139.8, 36.7)]},
    "Gunma": {"上野": [(139.0, 36.5)]},
    "Saitama": {"武蔵": [(139.3, 36.0)]},
    "Tokyo": {"武蔵": [(139.5, 35.7)]},
    "Chiba": {"下総": [(140.1, 35.75), (140.6, 35.75)], "上総": [(140.2, 35.4)], "安房": [(139.9, 35.02)]},
    "Kanagawa": {"相模": [(139.25, 35.4)], "武蔵": [(139.65, 35.5)]},
    "Niigata": {"越後": [(138.9, 37.4)], "佐渡": [(138.35, 38.05)]},
    "Toyama": {"越中": [(137.2, 36.65)]},
    "Ishikawa": {"加賀": [(136.65, 36.4)], "能登": [(136.85, 37.2)]},
    "Fukui": {"越前": [(136.3, 35.95)], "若狭": [(135.75, 35.45)]},
    "Yamanashi": {"甲斐": [(138.6, 35.6)]},
    "Nagano": {"信濃": [(138.0, 36.1)]},
    "Gifu": {"美濃": [(136.8, 35.5), (137.3, 35.45)], "飛騨": [(137.2, 36.2)]},
    "Shizuoka": {"遠江": [(137.85, 34.85)], "駿河": [(138.45, 35.1), (138.85, 35.25)], "伊豆": [(138.95, 34.88)]},
    "Aichi": {"尾張": [(136.87, 35.25), (136.87, 34.85)], "三河": [(137.23, 35.1), (137.21, 34.85), (137.5, 34.85)]},
    "Mie": {"伊勢": [(136.5, 34.75), (136.35, 34.4)], "伊賀": [(136.13, 34.73)], "志摩": [(136.85, 34.33)], "紀伊": [(136.2, 34.0)]},
    "Shiga": {"近江": [(136.1, 35.2)]},
    "Kyōto": {"山城": [(135.78, 34.95)], "丹波": [(135.45, 35.25)], "丹後": [(135.1, 35.65), (135.35, 35.55)]},
    "Ōsaka": {"摂津": [(135.5, 34.8)], "河内": [(135.62, 34.6)], "和泉": [(135.4, 34.42)]},
    "Hyōgo": {"播磨": [(134.65, 34.95), (134.95, 34.8)], "但馬": [(134.75, 35.5)], "摂津": [(135.25, 34.8)],
              "丹波": [(135.1, 35.12)], "淡路": [(134.83, 34.4)]},
    "Nara": {"大和": [(135.85, 34.4)]},
    "Wakayama": {"紀伊": [(135.5, 33.95)]},
    "Tottori": {"因幡": [(134.25, 35.4)], "伯耆": [(133.65, 35.35)]},
    "Shimane": {"出雲": [(132.9, 35.3)], "石見": [(132.2, 34.9)], "隠岐": [(133.25, 36.2)]},
    "Okayama": {"備前": [(134.05, 34.7)], "備中": [(133.6, 34.75)], "美作": [(134.0, 35.1), (133.75, 35.15)]},
    "Hiroshima": {"安芸": [(132.5, 34.5)], "備後": [(133.1, 34.7)]},
    "Yamaguchi": {"周防": [(131.9, 34.1)], "長門": [(131.15, 34.25)]},
    "Tokushima": {"阿波": [(134.2, 33.9)]},
    "Kagawa": {"讃岐": [(134.0, 34.2)]},
    "Ehime": {"伊予": [(132.9, 33.7)]},
    "Kōchi": {"土佐": [(133.4, 33.5)]},
    "Fukuoka": {"筑前": [(130.5, 33.65)], "筑後": [(130.55, 33.25)], "豊前": [(130.95, 33.65)]},
    "Saga": {"肥前": [(130.1, 33.3)]},
    "Nagasaki": {"肥前": [(129.8, 33.0)], "壱岐": [(129.7, 33.79)], "対馬": [(129.3, 34.4)]},
    "Kumamoto": {"肥後": [(130.75, 32.6)]},
    "Ōita": {"豊後": [(131.5, 33.2)], "豊前": [(131.15, 33.6)]},
    "Miyazaki": {"日向": [(131.3, 32.2)]},
    "Kagoshima": {"薩摩": [(130.35, 31.6)], "大隅": [(130.9, 31.4)]},
}
NAMES = list(dict.fromkeys(p for v in SEEDS.values() for p in v))
INDEX = {n: i + 1 for i, n in enumerate(NAMES)}


def paint(points, tall, wide):
    """points() turns lon and lat rings into picture coordinates."""
    out = np.zeros((tall, wide), "u1")
    data = json.loads(Path("build/ne/admin_1.geojson").read_text(encoding="utf8"))["features"]
    seen = set()
    for f in data:
        p = f["properties"]
        if p["admin"] != "Japan" or p["name"] not in SEEDS:
            continue
        seen.add(p["name"])
        groups = f["geometry"]["coordinates"]
        groups = [groups] if f["geometry"]["type"] == "Polygon" else groups
        mask = np.zeros((tall, wide), "u1")
        for g in groups:
            cv2.fillPoly(mask, [np.round(points(g[0])).astype("i4")], 1)
        parts = SEEDS[p["name"]]
        if len(parts) == 1:
            out[mask > 0] = INDEX[next(iter(parts))]
            continue
        y, x = np.nonzero(mask)
        best, who = np.full(len(x), 1e18), np.zeros(len(x), "u1")
        for name, seeds in parts.items():
            for q in points(seeds):
                d = (x - q[0]) ** 2.0 + (y - q[1]) ** 2.0
                who[d < best] = INDEX[name]
                best = np.minimum(best, d)
        out[y, x] = who
    assert seen == set(SEEDS), set(SEEDS) - seen
    return out
