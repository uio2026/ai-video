"""Writes CREDITS.md: the sources of the facts, what the film simplifies, and every picture with its author, licence and address."""
import json, re, urllib.parse
from pathlib import Path
import scenes
HERE = Path(__file__).resolve().parent; P = json.loads((HERE / 'pictures.json').read_text('utf8'))
HEAD = '''# Credits

Directed by Uio. Script, music and edit by Claude Opus 5.6 in Claude Code. The pictures were made by others and are listed below.

## Sources of the facts

- Her life, the reign, the decrees on the serfs, the more than 800,000 peasants given away, the sums spent on favourites, the auctions without a hammer, the last morning and the double burial: [Екатерина II](https://ru.wikipedia.org/wiki/Екатерина_II) in the Russian Wikipedia, which names its literature (Klyuchevsky, Pavlenko, Troyat, Blum and others) for each.
- The Portrait of a Philosopher of Fifteen and how she burned it in 1758, the three teachers, the bare feet, the pastor and the priest, Bayle and Tacitus, the saddle, and the day on which her son was born: [*Memoirs of the Empress Catherine II*](https://www.gutenberg.org/ebooks/46407), written by herself. Much of this is known only from her.
- Münchhausen's guard of honour in Riga, the "spare Madame", the letters to the English ambassador, the burning house of Vasily Shkurin: the article on Catherine II above.
- The coup: [Дворцовый переворот 1762 года](https://ru.wikipedia.org/wiki/Дворцовый_переворот_1762_года) and [Пётр III](https://ru.wikipedia.org/wiki/Пётр_III). Her note to the Senate can be read in the photograph of the original. How Peter III died is not known for certain.
- The commission of 1767: [Уложенная комиссия](https://ru.wikipedia.org/wiki/Уложенная_комиссия); her note to its chairman and the offered titles: [a chapter on the commission](https://history.wikireading.ru/351178).
- The inoculation of 1768: [*Emerging Infectious Diseases* 28 (10), 2022](https://wwwnc.cdc.gov/eid/article/28/10/AC-2810_article); the horses: [Thomas Dimsdale](https://en.wikipedia.org/wiki/Thomas_Dimsdale).
- Rokotov's profile as her favourite portrait: [DailyArt Magazine](https://www.dailyartmagazine.com/portraits-of-catherine-the-great/). That she had no time to sit for Levitsky: reported with his portrait of 1783. Both are told as hearsay.
- The supposed portrait of Pugachev: [Симбирские портреты Емельяна Пугачёва](https://ru.wikipedia.org/wiki/Симбирские_портреты_Емельяна_Пугачёва). The rising: [Крестьянская война 1773—1775 годов](https://ru.wikipedia.org/wiki/Крестьянская_война_1773—1775_годов).
- The villages on boards: [Потёмкинские деревни](https://ru.wikipedia.org/wiki/Потёмкинские_деревни), after A. M. Panchenko. Historians are not unanimous.
- Poniatowski's abdication on her name day, 25 November 1795: [Станислав Август Понятовский](https://ru.wikipedia.org/wiki/Станислав_Август_Понятовский); the partitions: [Разделы Речи Посполитой](https://ru.wikipedia.org/wiki/Разделы_Речи_Посполитой).
- Almost four thousand paintings (3,996 in the inventory of 1796) and the beginnings of the Hermitage in 1764: [Hermitage Museum](https://en.wikipedia.org/wiki/Hermitage_Museum).
- Radishchev: [Аргументы и факты](https://aif.ru/society/history/ekaterina-ty-byla-ne-prava-kak-carica-borolas-s-buntovshchikom-radishchevym).
- The epitaph that she wrote for herself at nearly fifty: the [State Hermitage](https://www.hermitagemuseum.org/wps/portal/hermitage/what-s-on/temp_exh/2016/catherinethegreat?lng=en) and [National Geographic](https://www.nationalgeographic.com/history/history-magazine/article/catherine-the-great-russia-empress).

## What the film simplifies

- **Her own words.** The quotations from her memoirs and from the epitaph were written in French and are shortened and translated for this film. The notes to Bibikov and Vyazemsky and the letter to Voltaire follow published Russian texts.
- **"Ten portraits".** The first one was made of words and is lost. The eighth shows Pugachev. The portrait as a girl is dated 1742 by the museum, when she was thirteen; she looks older in it.
- **Pictures that are later than the events** are marked as such in the film: the commission, the trial of Pugachev, the sale of a serf (1866), Rejtan (1866) and Poniatowski in Petersburg. The newspaper advertisements for serfs come from Kiev in 1838, because no free picture of one from her own time was found; such advertisements did appear in her time.
- The crown is a modern copy. The palaces are shown as they are today, and several were rebuilt after 1945.
- Dates are in the old style, eleven days behind the western calendar.
- Much is left out, among it the plague riot of 1771, the schools reform of 1786, the charters of 1785, the Zaporozhian Sich, the Pale of Settlement and the war with Sweden.
- Small pictures were enlarged with a neural network, which sharpens edges. No face was altered or animated.

## Pictures

All from Wikimedia Commons. Those under CC BY or CC BY-SA keep that licence: whoever reuses them has to name the author, and for CC BY-SA share changes under the same terms.

| In the film | File | Author | Licence |
|---|---|---|---|
'''
TAIL = '''
## Made by others

- **Voices:** invented from written descriptions with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 1.7B (Apache License 2.0). They are nobody's voices.
- **Instruments:** [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font (MIT License). The music was written for this film, and the sounds of the gallery are synthesized.
- **Networks:** [Depth Anything V2 Small](https://huggingface.co/onnx-community/depth-anything-v2-small) (Apache License 2.0) estimates distances, and [Real-ESRGAN](https://huggingface.co/SceneWorks/real-esrgan-onnx) (BSD 3-Clause) enlarges small pictures.
- **Type:** [Golos Text](https://fonts.google.com/specimen/Golos+Text) by Alexandra Korolkova and Vitaly Kuzmin, and [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC) (both SIL Open Font License 1.1).
- **Software:** Python, NumPy, SciPy, ModernGL, Skia, OpenCV, ONNX Runtime, tinysoundfont, faster-whisper (with OpenAI's Whisper, MIT), FFmpeg.
'''
used = []; [used.append(k) for k in [b['k'] for b in scenes.all_beats() if b['k']] + [r[0] for r in scenes.ROW] if k not in used]
clean = lambda s: re.sub(r'\s+', ' ', s.replace('|', '/')).strip() or 'unknown'
rows = [f"| {scenes.N[k][0]} | [{P[k]['file'].replace('|', '/').replace('[', '(').replace(']', ')')}](https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(P[k]['file'].replace(' ', '_'))}) | {clean(P[k]['author'])} | {P[k]['license']} |" for k in used]
(HERE / 'CREDITS.md').write_text(HEAD + '\n'.join(rows) + '\n' + TAIL, 'utf8', newline='\n'); print(len(rows), 'pictures credited; licences:', sorted({P[k]['license'] for k in used}))
