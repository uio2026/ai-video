"""Where the Sun stands over London at a quarter past seven, by the usual low-precision formulas of the Astronomical Almanac (good to about a hundredth of a degree)."""
import math
LAT, LON, FACING = 51.51, -.13, 112.                         # London; the street door looks east-south-east, so that many degrees from north
def sun(day, hours=7.25, year=2027):
    """Height and compass direction in degrees, on the given day of the year, in Greenwich time. The height includes the bending of light near the horizon."""
    n = 367 * year - 7 * (year + 10 // 12) // 4 + 275 // 9 + day - 730531.5 + hours / 24; r = math.radians
    L, g = (280.460 + .9856474 * n) % 360, r((357.528 + .9856003 * n) % 360); lam = r(L + 1.915 * math.sin(g) + .020 * math.sin(2 * g)); eps = r(23.439 - 4e-7 * n)
    ra, dec = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)), math.asin(math.sin(eps) * math.sin(lam)); h = r((18.697374558 + 24.06570982441908 * n) % 24 * 15 + LON) - ra
    alt = math.asin(math.sin(r(LAT)) * math.sin(dec) + math.cos(r(LAT)) * math.cos(dec) * math.cos(h)); az = math.degrees(math.atan2(-math.sin(h), math.tan(dec) * math.cos(r(LAT)) - math.sin(r(LAT)) * math.cos(h))) % 360; a = math.degrees(alt)
    return a + (1.02 / math.tan(r(a + 10.3 / (a + 5.11))) / 60 if a > -1.5 else 0), az
if __name__ == '__main__':
    for d in (1, 10, 21, 30, 38, 41, 45, 46, 47, 49, 53, 57, 61, 66): print(d, '%.2f %.1f' % sun(d))
