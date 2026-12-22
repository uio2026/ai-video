"""Fetch the spectral lines, the typefaces and the sound font into build/. python assets.py

The lines are the visible ones of each neutral atom in the NIST Atomic Spectra Database, elements 1 to 99, one
request at a time. The colours of the flames are computed from them in table.py.
"""
import hashlib, pathlib, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf8'); B = pathlib.Path(__file__).parent / 'build'; UA = {'User-Agent': 'Mozilla/5.0'}
GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'; SF = 'https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/'
FONTS = {'Italiana.ttf': 'italiana/Italiana-Regular.ttf', 'EBGaramond.ttf': 'ebgaramond/EBGaramond%5Bwght%5D.ttf', 'EBGaramond-Italic.ttf': 'ebgaramond/EBGaramond-Italic%5Bwght%5D.ttf', 'NotoSerifSC.ttf': 'notoserifsc/NotoSerifSC%5Bwght%5D.ttf'}
SYM = ('H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn '
       'Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og').split()
NIST = 'https://physics.nist.gov/cgi-bin/ASD/lines1.pl?' + urllib.parse.urlencode(dict(limits_type=0, low_w=380, upp_w=780, unit=1, de=0, format=3, line_out=0, remove_js='on', en_unit=0, output=0, page_size=15, show_obs_wl=1, show_calc_wl=1, order_out=0, show_av=2, tsb_value=0, A_out=0, intens_out='on', enrg_out='on', g_out='on', allowed_out=1, forbid_out=1, submit='Retrieve Data')) + '&spectra='


def fetch(url, f):
    if f.exists(): return False
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(5):
        try: d = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read(); f.write_bytes(d); print('got', f.name, len(d), hashlib.sha256(d).hexdigest()[:16], flush=True); return True
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, 'code', 429) not in (429, 500, 502, 503): raise
            time.sleep(10 * 2 ** k)
    raise SystemExit(f'{f.name}: the server keeps refusing; run this again later')
def main():
    for n, u in FONTS.items(): fetch(GF + u, B / 'fonts' / n)
    for n in ('MuseScore_General.sf3', 'MuseScore_General_License.md'): fetch(SF + n, B / 'sf' / n)
    for z in SYM[:99]:
        if fetch(NIST + urllib.parse.quote_plus(z + ' I'), B / 'lines' / f'{z}.tsv'): time.sleep(1.5)
    print('assets ready')


if __name__ == '__main__': main()
