"""The real sky: stars from the HYG database, constellation figures from d3-celestial, cameras, and planets on Kepler orbits."""

import csv
import json
import math
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

os.chdir(Path(__file__).resolve().parent)
OBLIQUITY = math.radians(23.4393)


def unit(ra, dec):
    """Equatorial unit vectors from right ascension and declination in radians."""
    ra, dec = np.asarray(ra, "f8"), np.asarray(dec, "f8")
    return np.stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)], -1)


def radec(ra_h, dec_d):
    return unit(np.radians(np.asarray(ra_h) * 15), np.radians(dec_d))


def bv_rgb(bv):
    """Colour of a star from its B-V index: Ballesteros' temperature, then a blackbody tint (Tanner Helland's fit)."""
    bv = np.clip(np.nan_to_num(np.asarray(bv, "f8"), nan=0.6), -0.4, 2.0)
    t = 4600 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62))
    k = t / 100
    r = np.where(k <= 66, 255, 329.698727446 * np.power(np.maximum(k - 60, 1e-3), -0.1332047592))
    g = np.where(k <= 66, 99.4708025861 * np.log(k) - 161.1195681661, 288.1221695283 * np.power(np.maximum(k - 60, 1e-3), -0.0755148492))
    b = np.where(k >= 66, 255, np.where(k <= 19, 0, 138.5177312231 * np.log(np.maximum(k - 10, 1e-3)) - 305.0447927307))
    rgb = np.clip(np.stack([r, g, b], -1) / 255, 0, 1)
    return rgb / rgb.max(-1, keepdims=True)


@lru_cache(None)
def hyg():
    """Every HYG star with a magnitude: name, ra (h), dec (deg), distance (pc), magnitude, absolute magnitude, B-V."""
    rows = []
    with open("build/data/hyg.csv", encoding="utf8") as f:
        for r in csv.DictReader(f):
            if r["proper"] == "Sol":
                continue
            try:
                mag = float(r["mag"])
            except ValueError:
                continue
            ci = float(r["ci"]) if r["ci"] else float("nan")
            rows.append((r["proper"], float(r["ra"]), float(r["dec"]), float(r["dist"] or "nan"), mag, float(r["absmag"] or "nan"), ci, r["hip"]))
    return rows


@lru_cache(None)
def catalogue(limit=8.0):
    """(n, 8) rows for the star shader: x, y, z, magnitude, r, g, b, seed."""
    s = [r for r in hyg() if r[4] <= limit]
    ra = np.array([r[1] for r in s])
    dec = np.array([r[2] for r in s])
    v = radec(ra, dec)
    rgb = bv_rgb([r[6] for r in s])
    seed = np.random.default_rng(7).random(len(s))
    return np.column_stack([v, [r[4] for r in s], rgb, seed]).astype("f4")


def star(name):
    for r in hyg():
        if r[0] == name:
            return radec(r[1], r[2]), r
    raise KeyError(name)


@lru_cache(None)
def figures():
    """Constellation stick figures: {abbreviation: [array of unit vectors per stroke]}."""
    data = json.loads(Path("build/data/lines.json").read_text(encoding="utf8"))
    out = {}
    for f in data["features"]:
        strokes = []
        for line in f["geometry"]["coordinates"]:
            a = np.array(line, "f8")
            strokes.append(unit(np.radians(a[:, 0]), np.radians(a[:, 1])))
        out[f["id"]] = strokes
    return out


# ------------------------------------------------------------------ cameras


def look(forward, up):
    """World-to-camera rotation: rows are right, down and forward."""
    f = np.asarray(forward, "f8")
    f = f / np.linalg.norm(f)
    u = np.asarray(up, "f8")
    u = u - f * np.dot(u, f)
    u = u / np.linalg.norm(u)
    right = np.cross(f, u)
    return np.array([right, -u, f])


def roll(view, angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ view


def horizon(lat, lst):
    """Zenith, north and east as equatorial unit vectors, for a latitude and local sidereal time in radians."""
    zen = np.array([math.cos(lat) * math.cos(lst), math.cos(lat) * math.sin(lst), math.sin(lat)])
    east = np.array([-math.sin(lst), math.cos(lst), 0.0])
    north = np.cross(zen, east)
    return zen, north, east


def altaz(lat, lst, az, alt):
    zen, north, east = horizon(lat, lst)
    return math.cos(alt) * (math.cos(az) * north + math.sin(az) * east) + math.sin(alt) * zen


def ecliptic(lon, lat=0.0):
    """Equatorial unit vector of an ecliptic longitude and latitude in radians."""
    lon, lat = np.asarray(lon, "f8"), np.asarray(lat, "f8")
    x = np.cos(lat) * np.cos(lon)
    y = np.cos(lat) * np.sin(lon)
    z = np.sin(lat)
    c, s = math.cos(OBLIQUITY), math.sin(OBLIQUITY)
    return np.stack([x, c * y - s * z, s * y + c * z], -1)


# ------------------------------------------------------------------ planets (J2000 elements, enough for pictures)

ELEMENTS = {  # a (au), e, i, node, perihelion longitude, mean longitude (degrees), period (years)
    "earth": (1.00000261, 0.01671123, 0.0, 0.0, 102.93768193, 100.46457166, 1.0000174),
    "mars": (1.52371034, 0.09339410, 1.84969142, 49.55953891, -23.94362959, -4.55343205, 1.8808476),
    "jupiter": (5.20288700, 0.04838624, 1.30439695, 100.47390909, 14.72847983, 34.39644051, 11.862615),
}


def position(name, years):
    """Heliocentric ecliptic position (au) of a planet, years after J2000."""
    a, e, i, node, peri, L0, period = ELEMENTS[name]
    years = np.asarray(years, "f8")
    M = np.radians(L0 - peri + 360 * years / period)
    E = M.copy()
    for _ in range(8):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    xv, yv = a * (np.cos(E) - e), a * math.sqrt(1 - e * e) * np.sin(E)
    w, O, i = math.radians(peri - node), math.radians(node), math.radians(i)
    x1 = xv * math.cos(w) - yv * math.sin(w)
    y1 = xv * math.sin(w) + yv * math.cos(w)
    return np.stack([x1 * math.cos(O) - y1 * math.cos(i) * math.sin(O), x1 * math.sin(O) + y1 * math.cos(i) * math.cos(O), y1 * math.sin(i)], -1)


def seen_from_earth(name, years):
    """Equatorial unit vectors of a planet as seen from the Earth."""
    d = position(name, years) - position("earth", years)
    lon = np.arctan2(d[..., 1], d[..., 0])
    lat = np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1]))
    return ecliptic(lon, lat)


def sun_from_earth(years):
    d = -position("earth", years)
    return ecliptic(np.arctan2(d[..., 1], d[..., 0]))


if __name__ == "__main__":
    c = catalogue()
    print(len(c), "stars to magnitude 8;", sum(1 for r in hyg() if r[4] <= 6.5), "to 6.5")
    print(sorted(figures())[:10], len(figures()))
    print(star("Betelgeuse")[1], star("Rigel")[1], star("Polaris")[1])
