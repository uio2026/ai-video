"""Rebuild with the preserved artwork, recordings and named source downloads."""
import argparse, os, shutil, subprocess, sys, tarfile, zipfile
from pathlib import Path

import requests

ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
ART='bulb tulips night vase market crates harvest field path altar'.split()
ASSETS=Path('assets')
ARCHIVE=Path('out/flower-calendar-originals.zip')
SOURCES={
    'boss.jpg':'https://api.nga.gov/iiif/9ef5f855-780f-4e5b-ab4b-5cc3b1480b8e/full/full/0/default.jpg',
    'vidT.mp4':'https://d34w7g4gy10iej.cloudfront.net/video/2505/DOD_111029564/DOD_111029564.mp4',
    'vidJ.mp4':'https://d34w7g4gy10iej.cloudfront.net/video/2604/DOD_111615328/DOD_111615328.mp4',
}
for code,file in [('36161','DP161401'),('70535','DP335253'),('53687','DP121468'),('54925','DP151594'),('55408','DP147689')]:
    SOURCES[code+'.jpg']='https://images.metmuseum.org/CRDImages/as/original/'+file+'.jpg'


def fetch(url,dest):
    if dest.exists():return
    part=dest.with_suffix('.part')
    with requests.get(url,timeout=120,stream=True) as r:
        r.raise_for_status()
        if 'text/html' in r.headers.get('Content-Type',''):
            raise ValueError('Expected media from '+url)
        with part.open('wb') as f:
            for chunk in r.iter_content(262144):
                f.write(chunk)
    part.replace(dest)


def piano():
    dest=ASSETS/'piano'
    dest.mkdir(exist_ok=True)
    names={f'{k}{o}v{v}.wav' for v in (4,6) for k in ('A','C','D#','F#') for o in range(1,8)}
    for name in names:
        existing=ROOT.parent/'euphoria-video/assets/piano'/name
        if not (dest/name).exists() and existing.exists():
            shutil.copyfile(existing,dest/name)
    if any(not (dest/n).exists() for n in names):
        path=ASSETS/'salamander.tar.bz2'
        fetch('https://archive.org/download/SalamanderGrandPianoV3/SalamanderGrandPianoV3_44.1khz16bit.tar.bz2',path)
        with tarfile.open(path) as tar:
            for m in tar:
                n=Path(m.name).name
                if m.isfile() and n in names and not (dest/n).exists():
                    with (dest/n).open('wb') as f:
                        shutil.copyfileobj(tar.extractfile(m),f)
    assert all((dest/n).exists() for n in names)


def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--proof',action='store_true')
    arg.add_argument('--archive',action='store_true',help='Also preserve the original PNGs and voice takes')
    opts=arg.parse_args()
    for d in ('build','out','assets'):
        Path(d).mkdir(exist_ok=True)
    for n in ART:
        if not (ASSETS/(n+'.png')).is_file():
            raise SystemExit('Missing assets/'+n+'.png. Restore the original artwork as described in README.md.')
    for n,u in SOURCES.items():fetch(u,ASSETS/n)
    piano()
    def run(*args):
        subprocess.run([sys.executable,*args],check=True)
    run('voice.py')
    if opts.archive:
        with zipfile.ZipFile(ARCHIVE,'w',compression=zipfile.ZIP_DEFLATED) as z:
            for path in sorted(ASSETS.glob('*.png'))+sorted((ASSETS/'voice').glob('*')):
                if path.suffix in ('.wav','.json','.png'):z.write(path)
            for name in ['ART.md','script.txt','CREDITS.md']:z.write(name)
    run('score.py')
    if opts.proof:
        run('film.py','--proof')
    else:
        run('film.py')
        run('export.py')


if __name__=='__main__':
    main()
