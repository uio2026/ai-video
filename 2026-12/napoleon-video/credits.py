"""Write CREDITS.md from the licence data recorded when the files were fetched."""

import json
import os
from pathlib import Path

os.chdir(Path(__file__).resolve().parent)
from assets import CLIPS, PICTURES

known = json.loads(Path("build/credits.json").read_text(encoding="utf8"))
heard = json.loads(Path("build/sounds.json").read_text(encoding="utf8"))
HEAD = """# Le Nom effacé · The Erased Name

A film by Uio and Claude. Original script, translations, maps, lead figures, battlefields, lettering, editing and sound mix. Microsoft Yves (fr-FR) narrates and Microsoft Gérard (fr-BE) reads the quotations, through edge-tts. Diego, Conrad and Álvaro speak the Italian, German and Spanish phrases.

## History

Checked in December 2026. Where witnesses, propaganda and records disagree, the film says so. Most of these are reference articles written for general readers. Those marked (primary) are original documents or editions of them.

- The title page: the erased words, the pencil note, Ries's account, the letter to the publisher and the 1806 title: [Wikipedia](https://en.wikipedia.org/wiki/Symphony_No._3_(Beethoven))
- Spelling of the name, the last letter signed Buonaparte on 11 March 1796, the first signed Bonaparte on 24 March, and the shortened signatures: [Fondation Napoléon](https://www.napoleon.org/histoire-des-2-empires/articles/note-sur-le-patronyme-et-les-titres-dans-la-famille-bonaparte/)
- The geography notebook that breaks off at "Sainte-Hélène, petite île": (primary) [Masson and Biagi, *Napoléon, manuscrits inédits*, 1907, p. 367](https://archive.org/details/napolonmanuscr00napo)
- Toulon, and the 700 to 800 people shot after it: [Wikipedia](https://fr.wikipedia.org/wiki/Siège_de_Toulon_(1793)). Arcole: [Wikipedia](https://fr.wikipedia.org/wiki/Bataille_du_pont_d%27Arcole). The newspaper line: [Universalis](https://www.universalis.fr/encyclopedie/campagnes-d-italie/)
- Egypt: [Wikipedia](https://fr.wikipedia.org/wiki/Campagne_d%27Égypte). Jaffa: [Wikipedia](https://fr.wikipedia.org/wiki/Siège_de_Jaffa)
- The vote of 1800 and Claude Langlois's recount: [Wikipedia](https://en.wikipedia.org/wiki/1800_French_constitutional_referendum)
- The Civil Code: [Wikipedia](https://fr.wikipedia.org/wiki/Code_civil_(France))
- Slavery, the law of 20 May 1802 and the unpublished decree of 16 July: [Wikipedia](https://fr.wikipedia.org/wiki/Loi_du_20_mai_1802), [Niort and Richard](https://www.erudit.org/revue/bshg/2009/v/n152/1036868ar.pdf). Delgrès: [Wikipedia](https://fr.wikipedia.org/wiki/Louis_Delgrès). Toussaint Louverture: [Wikipedia](https://fr.wikipedia.org/wiki/Toussaint_Louverture)
- The Duke of Enghien: [Wikipedia](https://fr.wikipedia.org/wiki/Louis-Antoine_de_Bourbon-Condé). The coronation: [Wikipedia](https://fr.wikipedia.org/wiki/Sacre_de_Napoléon_Ier)
- Height: [Fondation Napoléon](https://www.napoleon.org/histoire-des-2-empires/articles/la-taille-de-napoleon)
- Austerlitz: [Wikipedia](https://fr.wikipedia.org/wiki/Bataille_d%27Austerlitz). What was found in the drained ponds: [J. Holland Rose, *English Historical Review*, 1902](https://zenodo.org/record/2107068)
- The imperial catechism: (primary) [extract of lesson VII](https://www.concordatwatch.eu/showkb.php?kb_id=1543). The 40,497 published letters: [Fondation Napoléon](https://www.napoleon.org/histoire-des-2-empires/dossiers-thematiques/2002-2018-edition-de-la-correspondance-generale-de-napoleon-bonaparte/). Staël and the minister: [Universalis](https://www.universalis.fr/encyclopedie/de-l-allemagne/)
- Saragossa: [Wikipedia](https://en.wikipedia.org/wiki/Siege_of_Saragossa_(1809))
- Russia, with the numbers of the main column: (primary) [Minard's chart of 1869](https://commons.wikimedia.org/wiki/File:Minard.png). Borodino: [Wikipedia](https://fr.wikipedia.org/wiki/Bataille_de_la_Moskova). The bridges: [Wikipedia](https://fr.wikipedia.org/wiki/Bataille_de_la_Bérézina). The Vilnius grave: [NPR](https://www.npr.org/sections/shots-health-news/2025/10/24/nx-s1-5582719/napoleon-war-russia-pathogens-disease-1812)
- Leipzig: [Wikipedia](https://fr.wikipedia.org/wiki/Bataille_de_Leipzig_(1813)). The invented headlines of 1815: [The Siècle](https://thesiecle.com/episode22/)
- Waterloo: [Wikipedia](https://fr.wikipedia.org/wiki/Bataille_de_Waterloo). The missing bones: [Wilkin, Schäfer and Pollard](https://journalbelgianhistory.be/fr/system/files/article_pdf/02%20Wilkin%20v2.pdf). Fauveau: [Musée de l'Armée](https://www.musee-armee.fr/en/collections/museum-treasures/armour-of-rifleman-fauveau-1.html), and [the family's account](https://www.ilpost.it/2022/01/10/corazza-waterloo-antoine-fauveau/) of the brother
- The name of Colonel Muiron: (primary) [Barry O'Meara, *Napoleon in Exile*, 1822](https://archive.org/details/napoleoninexile00napogoog). The arsenic: [CERN Courier](https://cerncourier.com/a/particle-physics-proves-that-arsenic-didnt-kill-napoleon/). The blank slab: [Wikipedia](https://en.wikipedia.org/wiki/Napoleon%27s_tomb)
- The return of the body: [Wikipedia](https://fr.wikipedia.org/wiki/Retour_des_cendres). Deaths in the wars: [Fondation Napoléon](https://www.napoleon.org/histoire-des-2-empires/articles/point-dhistoire-bilan-humain-des-guerres-napoleoniennes/). The speech of 5 May 2021: (primary) [Vie publique](https://www.vie-publique.fr/discours/279807-emmanuel-macron-05052021-napoleon-ier)

## Pictures

From Wikimedia Commons. The film crops and grades them, moves a camera into them with estimated depth, hangs some in drawn frames, adds snow, smoke, sparks and lettering, and enlarges the smallest with a neural upscaler. Each keeps its own licence. The portrait on the covers is David's *Napoléon dans son cabinet de travail*.

"""
TAIL = """
## Footage

Stock clips from [Mixkit](https://mixkit.co/license/), under its Stock Video Free License: {clips}.

## Music

Beethoven, Symphony No. 3 in E flat major, Op. 55, "Eroica", recorded by the Musopen Symphony. Public domain, from Wikimedia Commons: [I](https://commons.wikimedia.org/wiki/File:Beethoven_-_Symphony_No._3_in_E_flat_major,_Op._55_%27Eroica%27_-_I._Allegro_con_brio_%28Musopen_Symphony%29.flac), [II](https://commons.wikimedia.org/wiki/File:Beethoven_-_Symphony_No._3_in_E_flat_major,_Op._55_%27Eroica%27_-_II._Marcia_funebre._Adagio_assai_%28Musopen_Symphony%29.flac), [III](https://commons.wikimedia.org/wiki/File:Beethoven_-_Symphony_No._3_in_E_flat_major,_Op._55_%27Eroica%27_-_III._Scherzo._Allegro_vivace_%28Musopen_Symphony%29.flac), [IV](https://commons.wikimedia.org/wiki/File:Beethoven_-_Symphony_No._3_in_E_flat_major,_Op._55_%27Eroica%27_-_IV._Finale._Allegro_molto_%28Musopen_Symphony%29.flac).

## Sounds

Field recordings from [Freesound](https://freesound.org), all [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The distant guns and held notes are synthesized.

{sounds}
## Maps, type and tools

- Elevation: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, hosted by AWS Open Data), with their [source attributions](https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Coastlines, rivers and modern regions: [Natural Earth](https://www.naturalearthdata.com/), public domain. The lands of the Empire are pieced together from modern regions and are approximate, as are the positions of the troops.
- Table and room light: [Dark Wood](https://polyhaven.com/a/dark_wood) and [Fireplace](https://polyhaven.com/a/fireplace) from Poly Haven, CC0.
- Type: [GFS Didot](https://github.com/google/fonts/tree/main/ofl/gfsdidot), [Bodoni Moda](https://github.com/google/fonts/tree/main/ofl/bodonimoda), [Source Serif 4](https://github.com/google/fonts/tree/main/ofl/sourceserif4), [Mrs Saint Delafield](https://github.com/google/fonts/tree/main/ofl/mrssaintdelafield) and [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc), under the SIL Open Font License. The signatures on screen are lettered for the film. They are not facsimiles.
- 3D scenes: [Blender](https://www.blender.org/), GPL. Depth: [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small), Apache 2.0. Enlargement: [Real-ESRGAN](https://huggingface.co/SceneWorks/real-esrgan-onnx), BSD 3-Clause. Pronunciation check: [faster-whisper](https://github.com/SYSTRAN/faster-whisper), MIT.

Original film, script and covers follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code follows the [MIT licence](../../LICENSE). Third-party materials keep their own terms.
"""
ESCAPE = str.maketrans({"(": "%28", ")": "%29", " ": "_"})


def row(p):
    c = known[p["file"]]
    name = p["file"].rsplit(".", 1)[0].replace("[", "(").replace("]", ")").replace("|", " ")
    terms = f"[{c['license']}]({c['license_url']})" if c["license_url"] else c["license"]
    who = c["author"].removeprefix("I, ").strip()
    if not who or "unknown" in who.lower() or len(who) > 70:
        who = "see page"
    return f"- {p['note']}: [{name[:90]}]({c['page'].translate(ESCAPE)}), {who}, {terms}\n"


if __name__ == "__main__":
    pictures = "".join(row(p) for p in PICTURES.values() if p["file"] in known)
    clips = ", ".join(f"[{n}](https://mixkit.co/free-stock-video/clip-{n}/)" for n in CLIPS.values())
    sounds = "".join(f"- [{v['title'].rsplit(' by ', 1)[0]}]({v['page']}), {v['author']}\n" for v in heard.values())
    Path("CREDITS.md").write_text(HEAD + pictures + TAIL.replace("{clips}", clips).replace("{sounds}", sounds), encoding="utf8", newline="\n")
    print("CREDITS.md,", len(PICTURES), "pictures, licences:", sorted({known[p["file"]]["license"] for p in PICTURES.values() if p["file"] in known}))
