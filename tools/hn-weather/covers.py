"""Draw the covers: python tools/hn-weather/covers.py 2026-12/hn-2026-11-video [4x3 3x4: only these]. The edition's covers.py composes them."""
import importlib.util, sys
from pathlib import Path
from PIL import Image, JpegImagePlugin
sys.path.insert(0, str(Path(__file__).resolve().parent))


def main(edition, *only):
    from map import Map
    from steps import COVERS, need
    from weather import load
    need(edition, 'covers.py', 'stories.json', 'fonts/Overpass.ttf'); e = Path(edition); s = importlib.util.spec_from_file_location('edition_covers', e / 'covers.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); M = Map(load(e), passes=48, cache=e / 'build')
    for name, size, draw in COVERS:
        if only and not any(o in name for o in only): continue
        im = getattr(m, draw)(M); assert im.size == size, (name, im.size); (e / name).parent.mkdir(exist_ok=True); im.save(e / name, quality=95, subsampling=0, optimize=True)
        with Image.open(e / name) as q: assert JpegImagePlugin.get_sampling(q) == 0
        print(name, (e / name).stat().st_size // 1000, 'kB')


if __name__ == '__main__': main(*sys.argv[1:])
