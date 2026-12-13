from pathlib import Path
import json
from urllib.request import Request, urlopen
from PIL import Image

for i, src in json.loads(Path("images.json").read_text()).items():
    path = Path("build", i + ".jpg")
    if not path.exists():
        with urlopen(
            Request(src, headers={"User-Agent": "CastleDocumentary/1.0 (local production)"}),
            timeout=60,
        ) as f:
            path.write_bytes(f.read())
    with Image.open(path) as im:
        im.verify()
