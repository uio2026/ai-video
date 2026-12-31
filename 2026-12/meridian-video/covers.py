"""Make the four posters from supersampled frames of the film. python covers.py 4x3 3x4 makes only those."""

import os
import subprocess
import sys

from PIL import Image, ImageDraw

from render import Renderer, tracked

os.makedirs("out", exist_ok=True)

def more(r):
    """The 4:3 and 3:4 posters."""
    im = r.still(9.0, True).crop((480, 0, 3360, 2160)).resize((1440, 1080), Image.Resampling.LANCZOS)
    im.save("out/cover-4x3.jpg", quality=96, subsampling=0)
    im = r.still(10.18).crop((1143, 0, 2763, 2160)).resize((1080, 1440), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(im)
    for s, y, z, gap, it in [
        ("MERIDIAN", 165, 138, 16, False),
        ("An original piano solo by Codex", 282, 48, 2, True),
    ]:
        tracked(d, s, y + 3, z, gap, 1080, (15, 19, 30), it)
        tracked(d, s, y, z, gap, 1080, (255, 231, 185), it)
    im.save("out/cover-3x4.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    r = Renderer(3840, 2160)
    if sys.argv[1:]:
        more(r)
        sys.exit()
    wide = r.still(9.0, True).resize((1920, 1080), Image.Resampling.LANCZOS)
    tall = r.still(10.18).crop((1346, 0, 2561, 2160)).resize((1080, 1920), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(tall)
    for s, y, z, gap, it in [
        ("MERIDIAN", 221, 135, 16, False),
        ("An original piano solo by Codex", 352, 47, 2, True),
    ]:
        tracked(d, s, y + 3, z, gap, 1080, (15, 19, 30), it)
        tracked(d, s, y, z, gap, 1080, (255, 231, 185), it)
    for img, name in [(wide, "out/cover"), (tall, "out/cover-vertical")]:
        img.save(name + ".jpg", quality=96, subsampling=0)
    subprocess.run([sys.executable, __file__, "4x3", "3x4"], check=True)
