"""Write CREDITS.md from the licence data recorded when the assets were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
ASSETS = json.loads(Path("assets.json").read_text(encoding="utf8"))
known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
# Commons leaves this author blank. The name comes from the linked Flickr page.
known["Strasbourg tranquille.webm"]["author"] = "nagadoudi (Flickr)"
HEAD = """# Twelve Days in France

A film by Uio and Claude. Original script, translation, map, plaques, editing, waltz and synthesized sound. Microsoft Ava (en-US-AvaMultilingualNeural) reads the English text through edge-tts.

## Travel facts

Checked in December 2026. Fares, timetables and opening days change, so confirm them before travelling.

- Louvre [opening days and time slots](https://www.louvre.fr/en/visit/hours-admission)
- SNCF [ticket sales opening](https://www.sncf-connect.com/en-en/help/ticket-sales-opening) and [six-month booking window](https://www.groupe-sncf.com/en/group/about-us/companies/sncf-voyageurs/tgv-inoui-tickets-six-months-ahead)
- Fastest or typical direct trains: [Paris–Strasbourg](https://www.sncf-connect.com/en-en/tgv-inoui/route/paris/strasbourg), [Strasbourg–Lyon](https://www.sncf-connect.com/en-en/train/route/strasbourg/lyon), [Lyon–Avignon](https://www.thetrainline.com/en/train-times/lyon-part-dieu-to-avignon-tgv), [Avignon–Nice](https://www.sncf-connect.com/en-en/train/route/avignon-tgv/nice), [Strasbourg–Colmar](https://www.ter.sncf.com/grand-est/trajet-strasbourg-colmar)
- Paris [fares and tickets](https://www.iledefrance-mobilites.fr/en/tarifs-titres-de-transport-en-commun)
- French consumer authority on [free tap water and service in the price](https://www.economie.gouv.fr/dgccrf/les-fiches-pratiques/restaurants-droits-et-obligations-des-professionnels)
- Lyon's [bouchon label](https://en.visiterlyon.com/se-regaler/restaurants-et-gastronomie/label-bouchons-lyonnais)
- Lavender season, [Lonely Planet](https://www.lonelyplanet.com/articles/lavender-fields-france) and [France.fr](https://www.france.fr/nl/provence/article/lavendelvelden-de-provence)
- EU [Entry/Exit System and ETIAS](https://travel-europe.europa.eu/)

## Pictures and footage

From Wikimedia Commons. The film crops and grades them, adds camera movement from estimated depth, and lays captions and plaques over them. Each keeps its own licence. The exterior of Notre-Dame was photographed before the 2019 fire. The bay of Nice also appears on both covers.

"""
TAIL = """
## Map

- Elevation and sea depth: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, hosted by AWS Open Data), with their [source attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). These include SRTM and GMTED2010 from the U.S. Geological Survey, ETOPO1 from NOAA and EU-DEM, produced using Copernicus data and information funded by the European Union.
- Coastlines, borders, lakes and rivers: [Natural Earth](https://www.naturalearthdata.com/), public domain.
- The railway is drawn by hand and simplified. Heights are exaggerated.

## Sound, type and tools

- Piano: Alexander Holm's [Salamander Grand Piano V3](https://archive.org/details/SalamanderGrandPianoV3), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). Samples were trimmed, transposed and mixed.
- Passing train: the sound of the TGV clip listed above.
- Accordion, guitar, bass, brushes, bells, sea and cicadas are synthesized.
- Type: [Bricolage Grotesque](https://github.com/google/fonts/tree/main/ofl/bricolagegrotesque) and Noto Sans SC, both under the SIL Open Font License.
- Depth: [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small), Apache 2.0.

Original film, script and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""


def row(title):
    c = known[title]
    name = title.rsplit(".", 1)[0].replace("[", "(").replace("]", ")")
    terms = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    return f"- [{name}]({c['page'].replace('(', '%28').replace(')', '%29')}), {c['author']}, {terms}\n"


clips = dict.fromkeys(c[0] for c in ASSETS["clips"].values())
body = "Photographs\n\n" + "".join(row(t) for t in ASSETS["photos"].values())
body += "\nFootage\n\n" + "".join(row(t) for t in clips)
Path("CREDITS.md").write_text(HEAD + body + TAIL, encoding="utf8", newline="\n")
