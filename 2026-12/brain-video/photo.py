"""Two pictures that are needed beforehand: python photo.py

build/photo.png, for the last test, drawn by the engine of The Cloud Shepherd, and build/still.png, the film inside the film.
"""
import subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; SHEPHERD = HERE.parent / 'cloud-shepherd-video'
CODE = '''
import sys
from film import *
t = 131.; q = credit(t) | herder((2.3, -1.2), 4.3, 1, yaw=-.2, pitch=-.1) | cam((-.3, 1.35, -7.4), (.5, 1.75, 1.5), 42)
q['expo'] = .92; im = Stage(1920, 1080, 16).draw(lambda o: q)[..., :3]; Image.fromarray(im).save(sys.argv[1])
'''
if __name__ == '__main__': (HERE / 'build').mkdir(exist_ok=True); subprocess.run([sys.executable, '-c', CODE, str(HERE / 'build/photo.png')], cwd=SHEPHERD, check=True, env={**__import__('os').environ, 'PYTHONUTF8': '1'}); subprocess.run([sys.executable, '-c', 'import scenes; scenes.make_still()'], cwd=HERE, check=True)
