"""Independent cover compositions in four shapes. python covers.py 4x3 3x4 makes only those."""

import os
import subprocess
import sys

from PIL import Image, ImageDraw

from render import Renderer, tracked

os.makedirs("out", exist_ok=True)

def more(r):
    """The 4:3 and 3:4 covers."""
    v = r.still(26.87, True).crop((480, 0, 3360, 2160)).resize((1440, 1080), Image.Resampling.LANCZOS)
    v.save("out/cover-4x3.jpg", quality=96, subsampling=0)
    r.type["poster"].write(bytes(3840 * 2160))
    v = r.still(30.11, True).crop((1141, 0, 2761, 2160)).resize((1080, 1440), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(v)
    for text, y, size, gap, italic in [
        ("EUPHORIA", 112, 122, 16, False),
        ("A waltz for piano by Codex", 214, 46, 2, True),
    ]:
        tracked(d, text, y + 3, size, gap, 1080, (11, 7, 33), italic)
        tracked(d, text, y, size, gap, 1080, (255, 233, 188), italic)
    v.save("out/cover-3x4.jpg", quality=96, subsampling=0)


if __name__ == "__main__":
    r = Renderer(3840, 2160)
    if sys.argv[1:]:
        more(r)
        sys.exit()
    r.still(26.87, True).resize((1920, 1080), Image.Resampling.LANCZOS).save(
        "out/cover.jpg", quality=96, subsampling=0
    )
    r.type["poster"].write(bytes(3840 * 2160))
    v = r.still(30.11, True).crop((1344, 0, 2559, 2160)).resize((1080, 1920), Image.Resampling.LANCZOS)
    d = ImageDraw.Draw(v)
    for text, y, size, gap, italic in [
        ("EUPHORIA", 154, 134, 16, False),
        ("A waltz for piano by Codex", 279, 50, 2, True),
    ]:
        tracked(d, text, y + 3, size, gap, 1080, (11, 7, 33), italic)
        tracked(d, text, y, size, gap, 1080, (255, 233, 188), italic)
    v.save("out/cover-vertical.jpg", quality=96, subsampling=0)
    subprocess.run([sys.executable, __file__, "4x3", "3x4"], check=True)
