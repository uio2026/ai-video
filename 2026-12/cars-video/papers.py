"""Write CREDITS.md and translation.md from the script, the shot list and the recorded sources."""
import json, os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from script import load
from shots import plan
P, J, D = plan(); C, F, S = (json.loads(Path(p).read_text('utf8')) for p in ('build/credits.json', 'archive.json', 'build/sounds/credits.json')); used = sorted({p[2][2:].split('/')[0] for p in P if p[2][0] == 'P'}); films = sorted({p[2][2:].split('@')[0] for p in P if p[2][0] == 'A'}, key=lambda k: F[k][3])
def lic(s): return {'Public domain': 'public domain', 'No restrictions': 'no known restrictions', 'No restriction': 'no known restrictions'}.get(s, s)
def clean(s): return ' '.join(s.replace('|', '/').split()) or 'unknown'
sa = [k for k in used if 'SA' in C[k]['licence']]; gone = [k for k in used if k not in C]; assert not gone, gone
Path('CREDITS.md').write_text(f"""# Credits

*Don't Stop the Line* · 别停线, a film by Uio and Claude. Script, toys, drawings, score and edit: original work under [CC BY-NC 4.0](../../LICENSE-CONTENT.md). Code: [MIT](../../LICENSE).

The toy cars are our own designs. Each suggests a time or a well-known shape. The film is not connected with or endorsed by any car maker, and the names of makers are used to tell their history.

## Terms to know before publishing

{len(sa)} photographs are under Creative Commons Attribution-ShareAlike licences. They are shown whole or in part, with a caption, as separate pictures between other shots. Anyone who publishes the film should keep this list with it. If a stricter reading of ShareAlike is wanted, replace the pictures marked **SA** below in `photos.json`; the rest of the film has no such terms.

## Archive film

All from the [Internet Archive](https://archive.org). The Prelinger items are marked public domain there. The Ford films (`fc-fc-…`) are from the Ford Motor Company Collection at the US National Archives, given to the public in 1963.

| Film | Year | Made by | Item |
|---|---|---|---|
""" + '\n'.join(f"| {F[k][2]} | {F[k][3]} | {F[k][4]} | [{F[k][0][:40]}](https://archive.org/details/{F[k][0]}) |" for k in films) + """

## Photographs

From [Wikimedia Commons](https://commons.wikimedia.org). Pictures are cropped, some are converted to the film's colours, and three faded slides of 1972 and 1973 are colour-corrected.

| Picture | Author | Licence | |
|---|---|---|---|
""" + '\n'.join(f"| [{clean(C[k]['title'])}]({C[k]['page'].replace(' ', '_').replace('(', '%28').replace(')', '%29')}) | {clean(C[k]['author'])} | {lic(C[k]['licence'])} | {'**SA**' if k in sa else ''} |" for k in used) + """

## Sounds

Recordings from [freesound.org](https://freesound.org), all CC0.

| Sound | Author | Page |
|---|---|---|
""" + '\n'.join(f"| {clean(v['title'])} | {clean(v['author'])} | [{v['n']}](https://freesound.org/s/{v['n']}/) |" for k, v in S.items()) + """

## Tools and models

- Voice: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), voice `bm_george`. Model weights under Apache 2.0.
- Speech check: [faster-whisper](https://github.com/SYSTRAN/faster-whisper), MIT, with OpenAI's Whisper `small.en`, MIT.
- Instruments: [MuseScore General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font, MIT, played with TinySoundFont.
- Light for the toys: [Studio Small 09](https://polyhaven.com/a/studio_small_09), Poly Haven, CC0.
- World map on the globe: [Natural Earth](https://www.naturalearthdata.com), public domain.
- Type: Alfa Slab One, Oswald, Libre Franklin and Noto Sans SC, SIL Open Font License. The joke in the terminal is set in Consolas if the computer has it.
- Blender, FFmpeg, Skia, OpenCV, NumPy, SciPy.

## Facts

The sources of the facts, chapter by chapter, are in the [production plan](../../docs/superpowers/plans/2026-12-23-cars-film.md#facts-as-the-film-will-say-them).
""", 'utf8', newline='\n')
out = ["# Script, side by side\n\nThe narration of *Don't Stop the Line* and its Chinese subtitles, as they appear on the screen. ` / ` marks a new caption.\n"]
for c, t, z, y, S_ in load():
    out.append(f"\n## {'Opening' if c == '00' else 'Chapter ' + str(int(c)) + ': ' + t} · {'序' if c == '00' else z} ({y})\n\n| English | 中文 |\n|---|---|"); out += [f"| {' / '.join(E)} | {' / '.join(Z)} |" for _, L, _ in S_ for E, Z, _ in L]
Path('translation.md').write_text('\n'.join(out) + '\n', 'utf8', newline='\n'); print(len(used), 'photographs,', len(sa), 'share-alike,', len(films), 'films,', len(S), 'sounds')
