"""When did Voyager 1 get a light-day away, and does it ever come back? Asks JPL's Horizons system. python distance.py"""
import urllib.parse, urllib.request
LIGHT_DAY = 86400 * 299792.458 / 149597870.7                                        # in astronomical units
def table(start, stop, step):
    q = dict(format='text', COMMAND="'-31'", OBJ_DATA="'NO'", MAKE_EPHEM="'YES'", EPHEM_TYPE="'OBSERVER'", CENTER="'500@399'", QUANTITIES="'20'", CSV_FORMAT="'YES'", START_TIME=f"'{start}'", STOP_TIME=f"'{stop}'", STEP_SIZE=f"'{step}'"); r = urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(q), headers={'User-Agent': 'film-build/1.0'})
    s = urllib.request.urlopen(r, timeout=120).read().decode(); return [(c[0].strip(), float(c[3])) for c in (l.split(',') for l in s.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines())]
if __name__ == '__main__':
    print(f'one light-day is {LIGHT_DAY:.4f} au'); d = table('2026-10-01', '2036-01-01', '1d'); cross = [(a, b) for a, b in zip(d, d[1:]) if (a[1] - LIGHT_DAY) * (b[1] - LIGHT_DAY) < 0]; print('days on which the line is crossed (UTC):', [(a[0], round(b[1], 3)) for a, b in cross])
    h = table('2026-11-17', '2026-11-21', '10m'); print('to ten minutes:', next(a[0] for a, b in zip(h, h[1:]) if b[1] >= LIGHT_DAY)); after = [x for x in d if x[0] > '2026-Dec' or x[0][:4] > '2026']; print('nearest again after that:', min((x for x in d if x[0][:4] >= '2027'), key=lambda x: x[1]))
