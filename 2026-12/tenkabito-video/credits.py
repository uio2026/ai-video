"""Write CREDITS.md from the licence data recorded when the pictures were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
HEAD = """# If the Cuckoo Won't Sing · 鳴かぬなら

A film by Uio and Claude. Original script, translation, map, drawing, lettering, editing, score and synthesized sound. Microsoft Nanami (ja-JP-NanamiNeural) reads the Japanese text through edge-tts.

## History

The seals on screen mark what comes from records (史料) and what comes from later tradition (伝承). Checked in December 2026. These are mostly articles and reference pages written for general readers, not the primary documents.

- The three verses in Matsura Seizan's *Kasshi yawa* (begun 1821), with the original wording: [Agora](https://agora-web.jp/archives/221210070611.html)
- Okehazama, the numbers, and the surprise attack set against *Shinchō kōki*: [President](https://president.jp/articles/-/107834), [Tōyō Keizai](https://toyokeizai.net/articles/-/194545), [Wikipedia](https://ja.wikipedia.org/wiki/桶狭間の戦い)
- What *tenka* meant around 1567: [President](https://president.jp/articles/-/106698)
- Nagashino, three ranks and one or three thousand guns: [Agora](https://agora-web.jp/archives/230629044229.html), [nippon.com](https://www.nippon.com/ja/articles/-/3243)
- Mount Hiei, and the debate on how much burned: [Serai](https://serai.jp/hobby/1010874/3)
- Honnōji, 是非に及ばず, the missing body and the open question of motive: [Wikipedia](https://ja.wikipedia.org/wiki/本能寺の変)
- Hideyoshi's return march: [Gendai](https://gendai.media/articles/-/76069). His origins, the sandals and his farewell poem: [Wikipedia](https://ja.wikipedia.org/wiki/豊臣秀吉). The castle at Sunomata: [Wikipedia](https://ja.wikipedia.org/wiki/墨俣城)
- The land survey and the sword hunt: Wikipedia on [太閤検地](https://ja.wikipedia.org/wiki/太閤検地) and [刀狩](https://ja.wikipedia.org/wiki/刀狩)
- The invasions of Korea, the captives, and the surviving receipts for 29,251 noses in the Nabeshima and Kikkawa papers: [Wikipedia](https://ja.wikipedia.org/wiki/文禄・慶長の役). The Mimizuka: [Wikipedia](https://en.wikipedia.org/wiki/Mimizuka)
- Hidetsugu and the executions at Sanjō, counted there as 39 people: [Wikipedia](https://ja.wikipedia.org/wiki/豊臣秀次)
- The portrait said to show Ieyasu in defeat: Hara Fumihiko, [徳川家康三方ヶ原戦役画像の謎](https://www.tokugawa-art-museum.jp/wp-content/uploads/2025/02/43_1-論文／原史彦.pdf), Tokugawa Art Museum, and [President](https://president.jp/articles/-/66304). The film does not show the picture.
- Sekigahara, Kobayakawa Hideaki and the guns: [Agora](https://agora-web.jp/archives/231127082504.html), [Vegcale](https://vegcale.com/2026/09/26/kobayakawa-hideaki-sekigahara-uragiri/)
- The embassy of 1607: [J-CAST](https://www.j-cast.com/trend/2020/07/21390507.html)
- The rice-cake print, its recall and its meaning: [Ukiyo-e documents archive](https://www.ne.jp/asahi/kato/yoshio/kobetuesi/yositora-utagawa.html)

## Pictures

From Wikimedia Commons. The film crops and grades them, moves a camera over them, sets some of them up as folding screens and hanging scrolls, and adds rain, sparks, smoke and lettering. Each keeps its own licence. The portraits of the three men are also on both covers.

"""
TAIL = """
## Map

- Elevation and sea depth: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, hosted by AWS Open Data), with their [source attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). These include SRTM and GMTED2010 from the U.S. Geological Survey and ETOPO1 from NOAA.
- Coastlines, lakes and prefectures: [Natural Earth](https://www.naturalearthdata.com/), public domain. The old provinces are derived from the prefectures and are approximate. Heights are exaggerated.

## Sound, type and tools

- All instruments, sounds of battle and weather, and the cuckoo's call are synthesized.
- Type: [Yuji Boku](https://github.com/google/fonts/tree/main/ofl/yujiboku), [Shippori Mincho B1](https://github.com/google/fonts/tree/main/ofl/shipporiminchob1) and [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc), under the SIL Open Font License.
- Depth in the photographs: [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small), Apache 2.0.
- Pronunciation check: [faster-whisper](https://github.com/SYSTRAN/faster-whisper) with Whisper large-v3-turbo, MIT.

Original film, script and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""


def row(p):
    c = known[p["file"]]
    name = p["file"].rsplit(".", 1)[0].replace("[", "(").replace("]", ")")
    terms = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    who = p.get("by") or c["author"].removeprefix("I, ")
    if "撮影" in who:
        who = "a Commons contributor"
    elif "投稿者" in who or "unknown" in who.lower() or len(who) > 60:
        who = "artist unknown"
    return f"- {p['note']}: [{name}]({c['page'].replace('(', '%28').replace(')', '%29')}), {who}, {terms}\n"


Path("CREDITS.md").write_text(HEAD + "".join(map(row, PICTURES.values())) + TAIL, encoding="utf8", newline="\n")
