"""Draw the engraved maps and the two modelled battlefields used on the table."""

import concurrent.futures as cf
import json
import math
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))
from assets import fetch

OUT = Path("build/table")
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium"
DIDOT, ITALIC = "build/fonts/GFSDidot-Regular.ttf", "build/fonts/BodoniModa-Italic.ttf"
rng = np.random.default_rng(1769)


class Frame:
    """A Mercator window: pixels of the plate from longitude and latitude."""

    def __init__(self, west, east, south, north, zoom, scale=1.0):
        self.zoom, self.n = zoom, 2**zoom
        self.x0, self.y0 = self.tile(west, north)
        self.x1, self.y1 = self.tile(east, south)
        self.scale = 256 * scale
        self.w, self.h = round((self.x1 - self.x0) * self.scale), round((self.y1 - self.y0) * self.scale)

    def tile(self, lon, lat):
        r = np.radians(np.clip(lat, -84, 84))
        return (lon + 180) / 360 * self.n, (1 - np.arcsinh(np.tan(r)) / np.pi) / 2 * self.n

    def px(self, lon, lat):
        x, y = self.tile(np.asarray(lon, "f8"), np.asarray(lat, "f8"))
        return np.stack([(x - self.x0) * self.scale, (y - self.y0) * self.scale], -1)

    def height(self):
        xs, ys = range(int(self.x0), int(self.x1) + 1), range(int(self.y0), int(self.y1) + 1)
        jobs = [(x, y) for x in xs for y in ys]
        with cf.ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda t: fetch(f"{TILES}/{self.zoom}/{t[0]}/{t[1]}.png", self.file(*t)), jobs))
        big = np.zeros((len(ys) * 256, len(xs) * 256), "f4")
        for x, y in jobs:
            t = cv2.imread(self.file(x, y)).astype("f4")
            j, i = (y - ys[0]) * 256, (x - xs[0]) * 256
            big[j : j + 256, i : i + 256] = t[..., 2] * 256 + t[..., 1] + t[..., 0] / 256 - 32768
        s = self.scale / 256
        m = np.float32([[s, 0, -(self.x0 - xs[0]) * self.scale], [0, s, -(self.y0 - ys[0]) * self.scale]])
        return cv2.warpAffine(big, m, (self.w, self.h), flags=cv2.INTER_CUBIC)

    def file(self, x, y):
        return f"build/terrain/{self.zoom}/{x}_{y}.png"


def features(name):
    return json.loads(Path(f"build/ne/{name}.geojson").read_text(encoding="utf8"))["features"]


def rings(g):
    if not g:
        return []
    c = g["coordinates"]
    return {"Polygon": lambda: [c], "MultiPolygon": lambda: c, "LineString": lambda: [[c]],
            "MultiLineString": lambda: [[p] for p in c]}.get(g["type"], lambda: [])()


def fill(f, shapes, value=255, plate=None, kind="u1"):
    a = np.zeros((f.h, f.w), kind) if plate is None else plate
    for polygon in shapes:
        p = f.px(*np.asarray(polygon[0], "f8")[:, :2].T)
        if p[:, 0].max() < 0 or p[:, 1].max() < 0 or p[:, 0].min() > f.w or p[:, 1].min() > f.h:
            continue
        cv2.fillPoly(a, [np.round(np.clip(p, -2e5, 2e5) * 16).astype("i4")], value, cv2.LINE_AA if kind == "u1" else 8, 4)
    return a


def hachures(h, metres, length=13, grain=1.5):
    """Strokes running down the slopes, the way an engraver shaded a map in 1800."""
    z = cv2.GaussianBlur(h, (0, 0), 2.2) / metres
    gx, gy = cv2.Sobel(z, cv2.CV_32F, 1, 0, scale=0.125), cv2.Sobel(z, cv2.CV_32F, 0, 1, scale=0.125)
    slope = np.hypot(gx, gy)
    ux, uy = gx / (slope + 1e-6), gy / (slope + 1e-6)
    noise = cv2.GaussianBlur(rng.random(h.shape, "f4"), (0, 0), grain * 0.55)
    noise = (noise - noise.mean()) / noise.std()
    yy, xx = np.mgrid[: h.shape[0], : h.shape[1]].astype("f4")
    total = noise.copy()
    for way in (1, -1):
        px, py = xx.copy(), yy.copy()
        for _ in range(length):
            vx = cv2.remap(ux, px, py, cv2.INTER_LINEAR)
            vy = cv2.remap(uy, px, py, cv2.INTER_LINEAR)
            px += vx * way
            py += vy * way
            total += cv2.remap(noise, px, py, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    total /= total.std()
    light = (-gx * -0.62 - gy * -0.62) / (slope + 1e-6)
    return slope, total, light


def ink_text(d, xy, text, font, fill, anchor="mm", spacing=0):
    if not spacing:
        d.text(xy, text, font=font, fill=fill, anchor=anchor)
        return
    wide = sum(d.textlength(c, font=font) + spacing for c in text) - spacing
    x = xy[0] - wide / 2
    for c in text:
        d.text((x, xy[1]), c, font=font, fill=fill, anchor="lm")
        x += d.textlength(c, font=font) + spacing


def paper(w, h, seed=3):
    r = np.random.default_rng(seed)
    a = np.zeros((h, w), "f4")
    for s, k in ((400, 0.5), (90, 0.28), (18, 0.12), (3, 0.07), (1, 0.06)):
        n = r.standard_normal((h // s + 4, w // s + 4)).astype("f4")
        n = cv2.resize(n, (w, h), interpolation=cv2.INTER_CUBIC)
        a += n * k
    warm = np.array([0.835, 0.745, 0.585], "f4") + a[..., None] * np.array([0.040, 0.046, 0.052], "f4")
    y, x = np.mgrid[:h, :w].astype("f4")
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)) / min(w, h)
    return warm * (0.80 + 0.20 * np.clip(edge * 9 + a * 0.12, 0, 1))[..., None]


def engraved(name, f, towns, words, rivers=2.0, relief=1.0, title=None, size=26):
    metres = 40075016 / f.n / f.scale * math.cos(math.radians(47))
    h = f.height()
    land = fill(f, [p for x in features("admin_0") for p in rings(x["geometry"])]).astype("f4") / 255
    lake = fill(f, [p for x in features("lakes") for p in rings(x["geometry"])]).astype("f4") / 255
    land *= 1 - lake
    plate = paper(f.w, f.h)
    slope, stroke, light = hachures(np.maximum(h, 0) * land, metres)
    dark = np.clip(slope * 7.5 * relief, 0, 1) ** 0.75 * (0.62 - 0.40 * light)
    ink = np.clip((dark * 2.1 - 0.55 + stroke * 0.34 * np.clip(dark * 3, 0, 1)) * 1.25, 0, 0.86) * np.clip(slope * 60 * relief, 0, 1)
    ink *= land
    # water lining along the coasts
    away = cv2.distanceTransform((land < 0.5).astype("u1"), cv2.DIST_L2, 5)
    rows = 0.5 + 0.5 * np.cos(2 * np.pi * np.sqrt(away + 1) * 1.02 * 26 / size)
    ink = np.maximum(ink, np.clip((rows - 0.62) * 3, 0, 1) * np.exp(-away / (1.5 * size)) * 0.62 * (land < 0.5))
    coast = cv2.morphologyEx((land * 255).astype("u1"), cv2.MORPH_GRADIENT, np.ones((3, 3), "u1")).astype("f4") / 255
    ink = np.maximum(ink, cv2.GaussianBlur(coast, (0, 0), 0.8) * 1.1)
    sheet = np.zeros((f.h, f.w), "u1")
    for src in ("rivers", "rivers_europe"):
        for x in features(src):
            rank = x["properties"].get("scalerank") or 6
            if rank > 8 and rivers < 2:
                continue
            for p in rings(x["geometry"]):
                q = f.px(*np.asarray(p[0], "f8")[:, :2].T)
                if q[:, 0].max() < 0 or q[:, 0].min() > f.w or q[:, 1].max() < 0 or q[:, 1].min() > f.h:
                    continue
                cv2.polylines(sheet, [np.round(q * 16).astype("i4")], False, 255, max(1, round(rivers * (1.6 - rank * 0.11))), cv2.LINE_AA, 4)
    stream = sheet.astype("f4") / 255 * land
    plate = plate * (1 - 0.10 * (1 - land)[..., None] * np.array([1.5, 0.8, 0.2], "f4"))
    plate = plate * (1 - stream[..., None] * np.array([0.72, 0.52, 0.36], "f4"))
    sepia = np.array([0.155, 0.095, 0.055], "f4")
    ink = ink[..., None]
    plate = plate * (1 - ink) + sepia * ink
    im = Image.fromarray((np.clip(plate, 0, 1) * 255).astype("u1"))
    d = ImageDraw.Draw(im)
    tint = (38, 22, 12)
    for text, lon, lat, k, gap in words:
        x, y = f.px(lon, lat)
        ink_text(d, (x, y), text, ImageFont.truetype(DIDOT, round(size * k)), tint, spacing=gap * size)
    for row in towns:
        text, lon, lat, side = row[:4]
        k = row[4] if len(row) > 4 else 1.0
        x, y = f.px(lon, lat)
        r = size * 0.16 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(245, 230, 200), outline=tint, width=max(2, round(size * 0.09)))
        font = ImageFont.truetype(ITALIC, round(size * k))
        at = {"r": ((x + r * 2, y), "lm"), "l": ((x - r * 2, y), "rm"), "t": ((x, y - r * 1.6), "mb"), "b": ((x, y + r * 1.4), "mt")}[side]
        d.text(at[0], text, font=font, fill=tint, anchor=at[1], stroke_width=round(size * 0.14), stroke_fill=(214, 191, 150))
        d.text(at[0], text, font=font, fill=tint, anchor=at[1])
    m = round(size * 1.1)
    d.rectangle((m, m, f.w - m, f.h - m), outline=tint, width=max(2, size // 12))
    d.rectangle((m * 1.6, m * 1.6, f.w - m * 1.6, f.h - m * 1.6), outline=tint, width=max(3, size // 5))
    if title:
        x, y = f.px(*title[0])
        for i, (text, k) in enumerate(title[1]):
            ink_text(d, (x, y + i * size * 2.1), text, ImageFont.truetype(DIDOT, round(size * k)), tint, spacing=size * 0.14)
    im.save(OUT / f"{name}.png")
    up = cv2.GaussianBlur(np.maximum(h, 0) * land, (0, 0), 2.0)
    cv2.imwrite(str(OUT / f"{name}_height.png"), cv2.resize(np.clip(up / 4800 * 65535, 0, 65535).astype("u2"), (2048, 2048 * f.h // f.w), interpolation=cv2.INTER_AREA))
    cv2.imwrite(str(OUT / f"{name}_land.png"), (land * 255).astype("u1"))
    info(name, f, 4800)
    print(name, im.size, flush=True)


def info(name, f, top):
    p = OUT / "grounds.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    d[name] = {"x0": float(f.x0), "y0": float(f.y0), "x1": float(f.x1), "y1": float(f.y1), "n": f.n, "top": top,
               "w": f.w, "h": f.h}
    p.write_text(json.dumps(d, indent=1))


EUROPE = Frame(-12, 45, 35, 61.5, 7, 1.0)
ITALY = Frame(6.4, 13.6, 43.6, 46.9, 9, 1.8)

TOWNS = [("Paris", 2.35, 48.86, "l", 1.35), ("Londres", -0.12, 51.5, "l", 1.2), ("Madrid", -3.7, 40.42, "r", 1.2),
         ("Lisbonne", -9.14, 38.72, "r", 1.1), ("Rome", 12.5, 41.9, "l", 1.2), ("Naples", 14.25, 40.85, "r", 1.1),
         ("Milan", 9.19, 45.46, "t"), ("Vienne", 16.37, 48.21, "r", 1.2), ("Berlin", 13.4, 52.52, "r", 1.2),
         ("Varsovie", 21.01, 52.23, "r", 1.1), ("Moscou", 37.62, 55.75, "r", 1.4), ("Smolensk", 32.05, 54.78, "b", 1.1),
         ("Wilna", 25.28, 54.69, "b", 1.1), ("Kowno", 23.9, 54.9, "l"), ("Witebsk", 30.2, 55.19, "t"),
         ("Borodino", 35.82, 55.53, "b", 0.95), ("Minsk", 27.56, 53.9, "b"), ("Orcha", 30.42, 54.51, "b", 0.9),
         ("S‍t-Pétersbourg".replace("‍", ""), 30.3, 59.94, "r", 1.1), ("Hambourg", 9.99, 53.55, "r"), ("Amsterdam", 4.9, 52.37, "r"),
         ("Bruxelles", 4.35, 50.85, "r"), ("Boulogne", 1.61, 50.73, "l", 0.85), ("Brest", -4.49, 48.39, "r", 0.85),
         ("Bordeaux", -0.58, 44.84, "r"), ("Bayonne", -1.47, 43.49, "t", 0.9), ("Toulon", 5.93, 43.12, "b"), ("Lyon", 4.84, 45.76, "l"),
         ("Strasbourg", 7.75, 48.58, "l"), ("Mayence", 8.27, 50.0, "t", 0.9), ("Cassel", 9.48, 51.31, "r", 0.9), ("Munich", 11.58, 48.14, "b"),
         ("Ulm", 9.99, 48.4, "t", 0.9), ("Leipzig", 12.37, 51.34, "b", 0.95), ("Dresde", 13.74, 51.05, "r", 0.9), ("Prague", 14.42, 50.09, "b"),
         ("Austerlitz", 16.88, 49.15, "r", 0.95), ("Königsberg", 20.45, 54.71, "t", 0.9), ("Tilsit", 21.89, 55.08, "t", 0.9),
         ("Eylau", 20.64, 54.38, "b", 0.85), ("Venise", 12.33, 45.44, "b"), ("Florence", 11.25, 43.77, "b"), ("Gênes", 8.93, 44.41, "t", 0.9),
         ("Turin", 7.69, 45.07, "t", 0.9), ("Ajaccio", 8.74, 41.93, "r", 0.95), ("Barcelone", 2.17, 41.38, "r"),
         ("Saragosse", -0.88, 41.65, "t"), ("Cadix", -6.29, 36.53, "b", 0.9), ("Séville", -5.98, 37.39, "r"),
         ("Copenhague", 12.57, 55.68, "r"), ("Stockholm", 18.07, 59.33, "r"), ("Kiev", 30.52, 50.45, "r"), ("Waterloo", 4.40, 50.70, "b", 0.8),
         ("Cracovie", 19.94, 50.06, "r", 0.9), ("Belgrade", 20.46, 44.82, "r", 0.9), ("Raguse", 18.09, 42.65, "l", 0.85),
         ("Grenoble", 5.72, 45.19, "r", 0.85), ("Trieste", 13.77, 45.65, "r", 0.85), ("Constantinople", 28.98, 41.01, "t", 1.1)]
WORDS = [("FRANCE", 2.6, 46.9, 2.5, 1.5), ("ESPAGNE", -3.9, 39.3, 2.2, 1.0), ("ANGLETERRE", -1.6, 52.9, 1.5, 0.35),
         ("RUSSIE", 34.0, 57.6, 3.0, 2.4), ("PRUSSE", 16.8, 53.2, 1.6, 0.8), ("AUTRICHE", 18.6, 47.2, 1.6, 0.7),
         ("POLOGNE", 20.3, 51.4, 1.4, 0.6), ("MER MÉDITERRANÉE", 6.0, 39.6, 1.7, 0.7), ("OCÉAN", -8.0, 47.0, 1.6, 0.7), ("ATLANTIQUE", -8.0, 45.9, 1.4, 0.45),
         ("MER DU NORD", 3.2, 55.6, 1.5, 0.5), ("MER BALTIQUE", 18.5, 56.7, 1.2, 0.4), ("MER NOIRE", 34.0, 43.3, 1.7, 0.7),
         ("SUÈDE", 14.9, 58.4, 1.7, 0.8), ("EMPIRE OTTOMAN", 24.5, 42.5, 1.5, 0.5)]
IT_TOWNS = [("Milan", 9.19, 45.46, "t", 1.5), ("Turin", 7.69, 45.07, "t", 1.4), ("Gênes", 8.93, 44.41, "t", 1.3), ("Venise", 12.33, 45.44, "r", 1.4),
            ("Mantoue", 10.79, 45.16, "b", 1.2), ("Vérone", 10.99, 45.44, "t", 1.2), ("Lodi", 9.5, 45.31, "r"), ("Arcole", 11.28, 45.36, "r", 1.1),
            ("Rivoli", 10.81, 45.57, "l"), ("Montenotte", 8.35, 44.42, "l"), ("Mondovi", 7.82, 44.39, "l"), ("Nice", 7.27, 43.70, "r", 1.2),
            ("Savone", 8.48, 44.31, "b"), ("Cherasco", 7.86, 44.65, "l"), ("Plaisance", 9.69, 45.05, "b"), ("Pavie", 9.16, 45.19, "b"),
            ("Bologne", 11.34, 44.49, "b", 1.2), ("Parme", 10.33, 44.8, "b"), ("Trente", 11.12, 46.07, "r", 1.1), ("Campoformio", 13.16, 46.02, "l"),
            ("Brescia", 10.22, 45.54, "t"), ("Marengo", 8.67, 44.9, "b", 1.1)]
IT_WORDS = [("PIÉMONT", 7.75, 44.83, 2.0, 1.0), ("LOMBARDIE", 9.95, 45.40, 1.7, 0.6), ("RÉPUBLIQUE DE VENISE", 12.0, 45.72, 1.5, 0.3),
            ("GOLFE DE GÊNES", 8.8, 43.95, 1.8, 0.6), ("ALPES", 8.2, 46.35, 2.6, 2.4), ("TYROL", 11.4, 46.6, 2.0, 1.2)]


def reign():
    """Which land is ruled from Paris about 1811, in what colour, and in what order it was taken."""
    f = EUROPE
    when = np.zeros((f.h, f.w), "u1")
    who = np.zeros((f.h, f.w), "u1")  # 1 departments, 2 family and dependent states

    def put(shapes, t, kind):
        fill(f, shapes, t, when, "u1x")
        fill(f, shapes, kind, who, "u1x")

    one = {}
    for x in features("admin_1"):
        p = x["properties"]
        one.setdefault(p["adm0_a3"], []).append((p.get("name") or "", p.get("region") or "", rings(x["geometry"])))
    country = {x["properties"]["ADM0_A3"]: rings(x["geometry"]) for x in features("admin_0")}

    def parts(a3, names=None, regions=None):
        return [s for n, r, g in one[a3] for s in g if (names is None and regions is None) or (names and any(k in n for k in names))
                or (regions and any(k in r for k in regions))]

    box = lambda *p: [[list(p)]]
    rhine_states = ["Bayern", "Baden", "Hessen", "Thüringen", "Sachsen", "Niedersachsen", "Mecklenburg", "Nordrhein", "Bremen", "Hamburg"]
    put(parts("DEU", rhine_states), 130, 2)
    put(country["FRA"], 10, 1)
    put(country["BEL"], 22, 1), put(country["LUX"], 24, 1)
    put(parts("DEU", ["Rheinland", "Saarland"]), 30, 1)
    put(box((5.9, 50.7), (6.95, 50.85), (6.95, 51.0), (6.72, 51.25), (6.2, 51.85), (5.9, 51.9)), 32, 1)
    put(parts("ITA", None, ["Piemonte", "Valle d'Aosta", "Liguria"]), 45, 1)
    put(country["CHE"], 70, 2)
    put(parts("ITA", None, ["Lombardia", "Veneto", "Emilia", "Marche", "Trentino", "Friuli"]), 62, 2)
    put(parts("ITA", ["Parma", "Piacenza"]), 90, 1)
    put(parts("ITA", None, ["Campania", "Molise", "Abruzzo", "Puglia", "Apulia", "Basilicata", "Calabria"]), 92, 2)
    put(country["NLD"], 105, 2)
    put(parts("POL", None, None) if False else parts("POL", ["Masovian", "Łódź", "Greater Poland", "Kuyavian", "Lublin", "Holy Cross", "Lesser Poland",
              "Mazowieckie", "Wielkopolskie", "Kujawsko", "Lubelskie", "Świętokrzyskie", "Małopolskie", "Łódzkie"]), 150, 2)
    put(country["ESP"], 168, 2)
    put(parts("ITA", None, ["Toscana", "Umbria", "Lazio"]), 190, 1)
    put(parts("HRV", ["Istarska", "Primorsko", "Ličko", "Zadarska", "Šibensko", "Splitsko", "Dubrovacko", "Karlovacka"]), 200, 1)
    put(country["SVN"], 202, 1)
    put(country["NLD"], 212, 1)
    put(box((6.0, 51.85), (6.7, 51.7), (7.6, 52.05), (8.6, 52.35), (8.95, 52.3), (9.3, 52.75), (10.2, 53.2), (10.6, 53.37), (10.95, 53.95),
            (10.2, 54.0), (9.9, 53.6), (9.0, 54.0), (7.0, 53.75), (6.9, 53.0), (7.05, 52.3)), 220, 1)
    sea = cv2.imread(str(OUT / "europe_land.png"), 0)
    when[sea < 128] = 0
    who[sea < 128] = 0
    edge = cv2.morphologyEx(who, cv2.MORPH_GRADIENT, np.ones((3, 3), "u1")) > 0
    frontier = cv2.GaussianBlur((edge & (when > 0)).astype("f4"), (0, 0), 1.6) * 2.2
    # The order of taking, loosened by noise so that each wash of ink spreads.
    soft = cv2.resize(rng.standard_normal((f.h // 60, f.w // 60)).astype("f4"), (f.w, f.h), interpolation=cv2.INTER_CUBIC)
    start = np.where(when > 0, when.astype("f4") / 255 * 0.86 + np.clip(soft * 0.022, -0.04, 0.04) + 0.04, 2.0)
    out = np.dstack([np.clip(frontier, 0, 1) * 255, (who == 2) * 255.0, np.clip(np.where(when > 0, start, 1), 0, 1) * 255]).astype("u1")
    cv2.imwrite(str(OUT / "europe_reign.png"), out)  # red: order, green: dependent state, blue: frontier
    # The closed coasts, from Hamburg west and south round to the Adriatic, then the Baltic.
    near = cv2.distanceTransform((fill(f, [p for x in features("admin_0") for p in rings(x["geometry"])]) > 127).astype("u1"), cv2.DIST_L2, 5)
    band = np.clip(1 - np.abs(near - 7) / 7, 0, 1) * (near > 0)
    keep = fill(f, [[[(-10, 35), (16.5, 35), (19.5, 39.5), (19.6, 41.8), (13.5, 46), (8, 46.5), (8, 53), (14, 53), (24, 54), (30.5, 59), (28, 61), (22, 59.5), (20.5, 56), (14, 54.7),
                      (11, 55), (8, 54.5), (4, 53.8), (1.9, 51.2), (-2, 50.2), (-6, 49), (-10, 44.5)]]])
    yy, xx = np.mgrid[: f.h, : f.w].astype("f4")
    c = f.px(5.0, 47.5)
    angle = (np.arctan2(-(yy - c[1]), xx - c[0]) - 1.0) % (2 * np.pi) / (2 * np.pi)
    cv2.imwrite(str(OUT / "europe_coast.png"), np.dstack([np.zeros_like(band), band * (keep > 0) * 255, 10 + angle * 240]).astype("u1"))
    # The name, written across the continent.
    im = Image.new("L", (f.w, f.h), 0)
    font = ImageFont.truetype("build/fonts/MrsSaintDelafield-Regular.ttf", round(f.h * 0.40))
    ImageDraw.Draw(im).text((f.w * 0.37, f.h * 0.58), "Napoléon", font=font, fill=255, anchor="mm", stroke_width=5)
    name = np.array(im.rotate(9, Image.BICUBIC, center=(f.w * 0.40, f.h * 0.6)))
    cols = np.where(name.max(0) > 40)[0]
    ramp = np.clip((xx - cols[0] + (yy - f.h * 0.6) * 0.45) / (cols[-1] - cols[0]), 0, 1) * 235 + 10
    cv2.imwrite(str(OUT / "europe_sign.png"), np.dstack([np.zeros_like(name), name, ramp.astype("u1")]))


_fill = fill


def fill(f, shapes, value=255, plate=None, kind="u1"):  # exact classes must not be smoothed
    if kind != "u1x":
        return _fill(f, shapes, value, plate, kind)
    for polygon in shapes:
        p = f.px(*np.asarray(polygon[0], "f8")[:, :2].T)
        cv2.fillPoly(plate, [np.round(np.clip(p, -2e5, 2e5)).astype("i4")], int(value))
    return plate


# ---------------------------------------------------------------- battlefields, as carved and painted models

AUSTERLITZ = Frame(16.665, 16.895, 49.073, 49.197, 13, 2.2)
WATERLOO = Frame(4.352, 4.478, 50.648, 50.702, 14, 2.2)
VILLAGES = {
    "austerlitz": [(16.7661, 49.1417, 9), (16.7169, 49.1018, 10), (16.7214, 49.1139, 12), (16.7328, 49.1322, 9), (16.7414, 49.1534, 7),
                   (16.7866, 49.1661, 8), (16.8288, 49.1437, 12), (16.8765, 49.1533, 22), (16.7340, 49.0889, 8), (16.6936, 49.0826, 9),
                   (16.7574, 49.1046, 9), (16.7370, 49.1660, 6), (16.8100, 49.1080, 9), (16.7150, 49.1480, 8)],
    "waterloo": [(4.3948, 50.6706, 5), (4.4120, 50.6784, 3), (4.4340, 50.6812, 4), (4.4310, 50.6617, 14), (4.4150, 50.6672, 2),
                 (4.4065, 50.6885, 12), (4.4420, 50.6830, 4), (4.3845, 50.6835, 9), (4.4175, 50.6590, 2)],
}
WOODS = {
    "austerlitz": [(16.700, 49.188, 1.2), (16.715, 49.193, 1.0), (16.74, 49.190, 0.8), (16.69, 49.175, 0.7), (16.835, 49.088, 1.4), (16.862, 49.097, 1.6),
                   (16.885, 49.112, 1.3), (16.800, 49.083, 0.8)],
    "waterloo": [(4.3945, 50.6685, 0.26), (4.3925, 50.6675, 0.20), (4.452, 50.6735, 0.7), (4.458, 50.677, 0.6), (4.461, 50.667, 0.8), (4.37, 50.655, 0.6),
                 (4.40, 50.6515, 0.5), (4.385, 50.699, 1.1), (4.405, 50.7005, 1.2), (4.43, 50.700, 1.0)],
}
ROADS = {
    "austerlitz": [[(16.665, 49.1835), (16.72, 49.178), (16.765, 49.173), (16.81, 49.163), (16.8765, 49.1533), (16.895, 49.149)],
                   [(16.8288, 49.1437), (16.79, 49.143), (16.7661, 49.1417), (16.7328, 49.1322)], [(16.7169, 49.1018), (16.7574, 49.1046), (16.81, 49.108)],
                   [(16.7661, 49.1417), (16.763, 49.12), (16.7574, 49.1046)], [(16.7214, 49.1139), (16.7169, 49.1018), (16.6936, 49.0826)]],
    "waterloo": [[(4.4065, 50.702), (4.4070, 50.6885), (4.4120, 50.6784), (4.4165, 50.669), (4.4190, 50.655), (4.4215, 50.648)],
                 [(4.4070, 50.6885), (4.395, 50.680), (4.380, 50.668), (4.365, 50.655)], [(4.352, 50.684), (4.385, 50.6806), (4.4115, 50.6800), (4.434, 50.6822), (4.478, 50.6855)],
                 [(4.4165, 50.669), (4.431, 50.6617), (4.45, 50.655)]],
}
WATER = {
    "austerlitz": [[(16.728, 49.197), (16.7345, 49.175), (16.7395, 49.1534), (16.7345, 49.1400), (16.7310, 49.1300), (16.7235, 49.1180), (16.7205, 49.1060),
                    (16.7230, 49.0960), (16.708, 49.087), (16.69, 49.078)], [(16.895, 49.163), (16.85, 49.150), (16.83, 49.140), (16.82, 49.12), (16.80, 49.103), (16.77, 49.094), (16.75, 49.088)]],
    "waterloo": [[(4.440, 50.6835), (4.452, 50.6850), (4.478, 50.690)], [(4.4310, 50.6610), (4.445, 50.6575), (4.478, 50.6600)]],
}
PONDS = {"austerlitz": [[(16.7250, 49.0960), (16.7330, 49.0985), (16.7440, 49.0975), (16.7500, 49.0930), (16.7470, 49.0880), (16.7400, 49.0905), (16.7320, 49.0915), (16.7260, 49.0925)],
                        [(16.7080, 49.0920), (16.7160, 49.0945), (16.7205, 49.0925), (16.7170, 49.0880), (16.7090, 49.0865), (16.7040, 49.0880)]], "waterloo": []}


def field(name, f, ground, top):
    """Colour and height of a battlefield: worked fields, woods, streams, roads."""
    metres = 40075016 / f.n / f.scale * math.cos(math.radians(50))
    h = cv2.GaussianBlur(f.height(), (0, 0), 18 if name == "waterloo" else 15)
    base = float(np.percentile(h, 1))
    h = np.clip(h - base, 0, top)
    H, W = h.shape
    yy, xx = np.mgrid[:H, :W].astype("f4")  # the model is levelled at its frame
    rim = np.clip(np.minimum(np.minimum(xx, W - xx), np.minimum(yy, H - yy)) / (0.07 * W), 0, 1)
    h = h * (0.10 + 0.90 * rim * rim * (3 - 2 * rim))
    # patchwork of strip fields
    seeds = rng.random((900, 2)) * [W, H]
    lab = np.zeros((H // 4, W // 4), "i4")
    yy, xx = np.mgrid[: H // 4, : W // 4].astype("f4") * 4
    wob = cv2.resize(rng.standard_normal((H // 130, W // 130)).astype("f4"), (W // 4, H // 4), interpolation=cv2.INTER_CUBIC) * 18
    from scipy.spatial import cKDTree

    _, lab = cKDTree(seeds).query(np.stack([xx + wob, yy - wob], -1).reshape(-1, 2))
    lab = lab.reshape(xx.shape)
    ground = np.array(ground) * 0.5 + np.mean(ground, 0) * 0.5
    pick = np.array(ground, "f4")[rng.integers(0, len(ground), 900)] * rng.uniform(0.90, 1.08, (900, 1))
    angle = rng.uniform(0, np.pi, 900)
    color = cv2.resize(pick[lab].astype("f4"), (W, H), interpolation=cv2.INTER_LINEAR)
    lab4 = cv2.resize(lab.astype("f4"), (W, H), interpolation=cv2.INTER_NEAREST).astype("i4")
    Y, X = np.mgrid[:H, :W].astype("f4")
    furrow = np.sin((X * np.cos(angle[lab4]) + Y * np.sin(angle[lab4])) * 0.55)
    color *= (1 + 0.055 * furrow)[..., None]
    hedge = cv2.resize((cv2.morphologyEx(lab.astype("f4"), cv2.MORPH_GRADIENT, np.ones((2, 2), "u1")) > 0).astype("f4"), (W, H))
    color = color * (1 - hedge * 0.10)[..., None]
    grain = cv2.GaussianBlur(rng.standard_normal((H, W)).astype("f4"), (0, 0), 1.1)
    color *= (1 + grain * 0.12)[..., None]
    woods = np.zeros((H, W), "f4")
    for lon, lat, r in WOODS[name]:
        c = f.px(lon, lat)
        rad = r * (1000 if name == "austerlitz" else 1000) / metres * 0.42
        n = cv2.resize(rng.standard_normal((H // 60, W // 60)).astype("f4"), (W, H), interpolation=cv2.INTER_CUBIC)
        woods = np.maximum(woods, np.clip((rad * (1 + n * 0.22) - np.hypot((X - c[0]) * 0.8, Y - c[1])) / 12, 0, 1))
    color = color * (1 - woods[..., None] * 0.62)
    layer = np.zeros((H, W), "u1")
    for way in WATER[name]:
        cv2.polylines(layer, [np.round(smooth(f.px(*np.array(way).T)) * 16).astype("i4")], False, 255, 9, cv2.LINE_AA, 4)
    pond = np.zeros((H, W), "u1")
    for p in PONDS[name]:
        cv2.fillPoly(pond, [np.round(smooth(f.px(*np.array(p + p[:1]).T)) * 16).astype("i4")], 255, cv2.LINE_AA, 4)
    wet = np.maximum(layer, pond).astype("f4") / 255
    road = np.zeros((H, W), "u1")
    for way in ROADS[name]:
        cv2.polylines(road, [np.round(smooth(f.px(*np.array(way).T)) * 16).astype("i4")], False, 255, 11, cv2.LINE_AA, 4)
    r = cv2.GaussianBlur(road, (0, 0), 1.4).astype("f4")[..., None] / 255
    color = color * (1 - r * 0.85) + np.array([0.40, 0.31, 0.20], "f4") * r * 0.85
    color = color * (1 - wet[..., None]) + np.array([0.20, 0.27, 0.31], "f4") * wet[..., None]
    h = h - cv2.GaussianBlur(wet, (0, 0), 5) * top * 0.012
    cv2.imwrite(str(OUT / f"{name}.png"), (np.clip(color, 0, 1)[..., ::-1] * 255).astype("u1"))
    cv2.imwrite(str(OUT / f"{name}_pond.png"), pond)
    cv2.imwrite(str(OUT / f"{name}_height.png"), (cv2.resize(np.clip(h, 0, top), (1600, 1600 * H // W), interpolation=cv2.INTER_AREA) / top * 65535).astype("u2"))
    trees = []
    ys, xs = np.where(cv2.resize(woods, (W // 10, H // 10)) > 0.5)
    keep = rng.random(len(xs)) < (0.11 if name == "austerlitz" else 0.16)
    for x, y in zip(xs[keep], ys[keep]):
        trees.append([float((x + rng.random()) * 10 / W), float((y + rng.random()) * 10 / H), float(rng.uniform(0.7, 1.35))])
    houses = []
    for lon, lat, n in VILLAGES[name]:
        c = f.px(lon, lat)
        n = max(2, round(n * 0.6))
        for i in range(n):
            a, r = i * 2.4, (130 if name == "austerlitz" else 95) * math.sqrt(i + 0.3) * (0.42 if n < 6 else 0.5)
            houses.append([float((c[0] + r * math.cos(a)) / W), float((c[1] + r * math.sin(a) * 0.8) / H), float(rng.uniform(0, 3.1)), float(i == 0)])
    (OUT / f"{name}_props.json").write_text(json.dumps({"trees": trees, "houses": houses}))
    info(name, f, top)
    print(name, (W, H), "relief", round(float(h.max())), "m", len(trees), "trees", flush=True)


def smooth(p):
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for k in np.linspace(0, 1, 16, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * k + (2 * a - 5 * b + 4 * c - d) * k**2 + (3 * b - a - 3 * c + d) * k**3))
    return np.array([*out, p[-1]])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    todo = sys.argv[1:] or ["europe", "reign", "italie", "austerlitz", "waterloo"]
    if "europe" in todo:
        engraved("europe", EUROPE, TOWNS, WORDS, title=((-7.2, 60.2), [("CARTE DE L'EUROPE", 1.9), ("1796 – 1815", 1.4)]), size=30)
    if "reign" in todo:
        reign()
    if "italie" in todo:
        engraved("italie", ITALY, IT_TOWNS, IT_WORDS, rivers=5, relief=0.5, size=66)
    if "austerlitz" in todo:
        field("austerlitz", AUSTERLITZ, [(0.40, 0.36, 0.22), (0.33, 0.27, 0.17), (0.36, 0.37, 0.22), (0.45, 0.40, 0.27), (0.29, 0.25, 0.16)], 150)
    if "waterloo" in todo:
        field("waterloo", WATERLOO, [(0.42, 0.41, 0.17), (0.30, 0.37, 0.14), (0.24, 0.32, 0.12), (0.47, 0.43, 0.21), (0.30, 0.26, 0.14)], 70)
