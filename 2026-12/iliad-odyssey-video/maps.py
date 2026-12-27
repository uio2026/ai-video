"""Draw the maps in the same language as the engravings: lit lines on black glaze.

Each map is build/plates/map_<name>.png with the plate layout (R line, G glow, B land, A reveal order).
A is 255 where a line is always shown; route lines and their place names carry the fraction of the
route, 1..254, at which they appear. build/plates/maps.json gives the projection and every stop's fraction.
"""

import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LON0, LON1, LAT0, LAT1 = 7.6, 30.4, 32.4, 43.9
COSLAT = math.cos(math.radians(38.2))
W = 4000
H = round(W * (LAT1 - LAT0) / ((LON1 - LON0) * COSLAT))
GEO = Path("assets/raw/geo")
OUT = Path("build/plates")
FONT = "C:/Windows/Fonts/NotoSerifSC-VF.ttf"


def px(lon, lat):
    return ((lon - LON0) / (LON1 - LON0) * W, (LAT1 - lat) / (LAT1 - LAT0) * H)


def font(size, weight=b"SemiBold"):
    import os
    f = ImageFont.truetype(os.getenv("FILM_SERIF", FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def land_layers():
    """Coastline strokes and a filled land mask from Natural Earth (public domain)."""
    coast = Image.new("L", (W, H), 0)
    fill = Image.new("L", (W, H), 0)
    dc, df = ImageDraw.Draw(coast), ImageDraw.Draw(fill)
    for name in ("ne_10m_land.geojson", "ne_10m_minor_islands.geojson"):
        data = json.loads((GEO / name).read_text(encoding="utf-8"))
        for feat in data["features"]:
            g = feat["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                for k, ring in enumerate(poly):
                    xs = [p[0] for p in ring]
                    ys = [p[1] for p in ring]
                    if max(xs) < LON0 - 1 or min(xs) > LON1 + 1 or max(ys) < LAT0 - 1 or min(ys) > LAT1 + 1:
                        continue
                    pts = [px(x, y) for x, y in ring]
                    df.polygon(pts, fill=0 if k else 255)
                    dc.line(pts + pts[:1], fill=255, width=3, joint="curve")
    return np.asarray(coast, np.float32) / 255, np.asarray(fill, np.float32) / 255


def sea_hatching(land):
    """Flaxman draws water as fine level strokes; scatter a few broken ones over the sea."""
    rng = np.random.default_rng(7)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    for y in range(40, H - 40, 34):
        x = rng.uniform(-200, 0)
        while x < W:
            length = rng.uniform(120, 520)
            if rng.random() < 0.55:
                d.line([(x, y + rng.uniform(-3, 3)), (x + length, y + rng.uniform(-3, 3))], fill=255, width=2)
            x += length + rng.uniform(60, 260)
    hatch = np.asarray(im, np.float32) / 255
    sea = 1 - cv2.dilate(land, np.ones((41, 41), np.uint8))
    return hatch * cv2.GaussianBlur(sea, (0, 0), 6) * 0.30


def smooth(points, steps=24):
    """Catmull-Rom curve through the points, in pixels."""
    p = [px(*q) for q in points]
    p = [p[0]] + p + [p[-1]]
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, steps, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p[i][j]) + (-p[i - 1][j] + p[i + 1][j]) * t
                                    + (2 * p[i - 1][j] - 5 * p[i][j] + 4 * p[i + 1][j] - p[i + 2][j]) * t2
                                    + (-p[i - 1][j] + 3 * p[i][j] - 3 * p[i + 1][j] + p[i + 2][j]) * t3) for j in range(2)))
    out.append(p[-2])
    return out


# Routes: a list of (lon, lat, stop name or None). Stops get a dot and a label when the line reaches them.
ROUTES = {
    "helen": [(22.43, 37.07, "斯巴达"), (22.62, 36.62, None), (23.35, 36.30, None), (24.5, 37.0, None),
              (25.4, 38.6, None), (26.05, 39.92, "特洛伊")],
    "fleet": [(23.60, 38.43, "奥利斯"), (24.25, 38.85, None), (25.2, 39.45, None), (26.05, 39.92, "特洛伊")],
    "troy": [(26.24 + 0.42 * math.cos(t), 39.96 + 0.33 * math.sin(t), None) for t in np.linspace(-1.6, 4.7, 40)],
    "odyssey": [
        (26.05, 39.95, "特洛伊"), (25.85, 40.25, None), (25.45, 40.72, None), (24.6, 39.0, None), (23.25, 36.25, None),
        (19.5, 35.4, None), (14.8, 34.4, None), (11.2, 33.95, "食莲者之地"),
        (12.8, 35.4, None), (15.3, 36.6, None), (15.30, 37.65, "独眼巨人岛"),
        (15.75, 38.35, None), (14.95, 38.55, "风神岛"),
        (15.62, 38.22, None), (16.3, 37.80, None), (18.8, 37.95, None), (20.25, 38.15, "_near_ithaca"),
        (18.9, 38.10, None), (16.3, 37.68, None), (15.55, 38.10, None), (15.3, 38.62, None), (14.95, 38.62, "_aeolus_again"),
        (12.6, 39.7, None), (9.55, 41.2, "食人巨人国"),
        (11.5, 41.0, None), (13.05, 41.15, "喀耳刻岛"), (13.95, 40.75, "冥府入口"),
        (14.35, 40.48, "塞壬"), (15.0, 39.6, None), (15.63, 38.28, "斯库拉与卡律布狄斯"),
        (15.45, 37.2, None), (14.6, 36.6, None), (13.55, 37.05, "太阳神岛"),
        (13.9, 36.5, None), (14.25, 36.10, "卡吕普索岛"),
        (16.5, 36.7, None), (18.6, 38.2, None), (19.75, 39.35, "费埃克斯"),
        (20.15, 38.9, None), (20.62, 38.40, "伊塔卡")],
}

# Names that are always shown, as (text, lon, lat, size, weight)
STATIC = {
    "greece": [("希腊", 21.7, 39.6, 74, b"Bold"), ("爱琴海", 24.9, 38.05, 58, b"Medium"),
               ("小亚细亚", 28.8, 38.6, 64, b"Bold"), ("特洛伊", 26.24, 39.96, 50, b"SemiBold"),
               ("斯巴达", 22.43, 37.07, 44, b"SemiBold"), ("迈锡尼", 22.76, 37.73, 44, b"SemiBold"),
               ("伊塔卡", 20.67, 38.37, 44, b"SemiBold")],
    "odyssey": [("希腊", 21.7, 39.6, 74, b"Bold"), ("意大利", 15.6, 41.4, 64, b"Bold"),
                ("西西里", 14.3, 37.55, 52, b"Medium"), ("非洲", 12.5, 32.9, 64, b"Bold"),
                ("小亚细亚", 28.8, 38.6, 64, b"Bold")],
}
DOTS = {"greece": ["特洛伊", "斯巴达", "迈锡尼", "伊塔卡"]}


def draw_label(layer, order, text, x, y, size, weight, value, dot=True, side="right"):
    d, o = ImageDraw.Draw(layer), ImageDraw.Draw(order)
    f = font(size, weight)
    if dot:
        r = 9
        d.ellipse([x - r, y - r, x + r, y + r], outline=255, width=4)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=255)
        o.ellipse([x - r - 4, y - r - 4, x + r + 4, y + r + 4], fill=value)
        tx, anchor = (x + 22, "lm") if side == "right" else (x - 22, "rm")
        if side == "above":
            tx, anchor = x, "md"
            y -= 22
        if side == "below":
            tx, anchor = x, "ma"
            y += 22
    else:
        tx, anchor = x, "mm"
    d.text((tx, y), text, font=f, fill=255, anchor=anchor)
    box = d.textbbox((tx, y), text, font=f, anchor=anchor)
    o.rectangle([box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6], fill=value)


LABEL_SIDE = {"特洛伊": "right", "斯巴达": "left", "伊塔卡": "left", "奥利斯": "above", "食莲者之地": "below",
              "独眼巨人岛": "right", "风神岛": "above", "食人巨人国": "right", "喀耳刻岛": "above",
              "冥府入口": "right", "塞壬": "left", "斯库拉与卡律布狄斯": "right", "太阳神岛": "below",
              "卡吕普索岛": "below", "费埃克斯": "left", "迈锡尼": "right"}


def build(name, base, route_key, static_key):
    coast, land, hatch = base
    lines = Image.new("L", (W, H), 0)
    order = Image.new("L", (W, H), 255)
    meta = {"stops": {}}
    pts = ROUTES[route_key]
    if pts:
        knots = smooth([(lo, la) for lo, la, _ in pts])
        kseg = np.hypot(np.diff([c[0] for c in knots]), np.diff([c[1] for c in knots]))
        kcum = np.concatenate([[0], np.cumsum(kseg)])
        total = kcum[-1]
        # resample evenly so the dashes are even
        s_new = np.arange(0, total, 3.0)
        curve = list(zip(np.interp(s_new, kcum, [c[0] for c in knots]), np.interp(s_new, kcum, [c[1] for c in knots])))
        cum = s_new / total
        rl = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(rl)
        ro = Image.new("L", (W, H), 0)
        do = ImageDraw.Draw(ro)
        for i in range(len(curve) - 1):
            v = 1 + int(cum[i + 1] * 253)
            if (s_new[i] % 36) < 22:
                dr.line([curve[i], curve[i + 1]], fill=255, width=6)
            do.line([curve[i], curve[i + 1]], fill=v, width=16)
        # route order goes into its own pass, then merges
        ro_np = np.asarray(ro)
        lines_np = np.maximum(np.asarray(lines), np.asarray(rl))
        lines = Image.fromarray(lines_np)
        order_np = np.where(ro_np > 0, ro_np, 255).astype(np.uint8)
        order = Image.fromarray(order_np)
        # stops: their fraction is the closest point of the curve
        for k, (lo, la, stop) in enumerate(pts):
            frac = float(kcum[min(k * 24, len(kcum) - 1)] / total)
            if stop:
                meta["stops"][stop] = frac
                if not stop.startswith("_") and not (static_key == "greece" and stop in DOTS["greece"]):
                    x, y = px(lo, la)
                    draw_label(lines, order, stop, x, y, 46, b"SemiBold", 1 + int(frac * 253),
                               side=LABEL_SIDE.get(stop, "right"))
    for text, lo, la, size, weight in STATIC[static_key]:
        x, y = px(lo, la)
        dot = text in DOTS.get(static_key, [])
        draw_label(lines, order, text, x, y, size, weight, 255, dot=dot, side=LABEL_SIDE.get(text, "right"))
    a = np.maximum(np.maximum(coast, hatch), np.asarray(lines, np.float32) / 255)
    # double rule border, like the plates' frame
    b = np.zeros_like(a)
    cv2.rectangle(b, (30, 30), (W - 31, H - 31), 1.0, 3)
    cv2.rectangle(b, (46, 46), (W - 47, H - 47), 1.0, 1)
    a = np.maximum(a, b * 0.8)
    glow = cv2.GaussianBlur(a, (0, 0), W / 700)
    fill = cv2.GaussianBlur(land, (0, 0), 3) * 0.55
    rgba = np.dstack([a, np.clip(glow * 2.2, 0, 1), fill, np.asarray(order, np.float32) / 255])
    img = (rgba * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(str(OUT / f"map_{name}.png"), cv2.cvtColor(img, cv2.COLOR_RGBA2BGRA))
    return meta


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    coast, land = land_layers()
    base = (coast, land, sea_hatching(land))
    meta = {"proj": [LON0, LON1, LAT0, LAT1], "size": [W, H]}
    for name, route, static in [("helen", "helen", "greece"), ("fleet", "fleet", "greece"),
                                ("troy", "troy", "greece"), ("odyssey", "odyssey", "odyssey")]:
        meta[name] = build(name, base, route, static)
        print("map", name, flush=True)
    (OUT / "maps.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
