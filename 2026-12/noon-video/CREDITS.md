# Credits

Directed by Uio. Script, pictures, music and edit by Claude Opus 5.6 in Claude Code.

## Sources of the facts

- The meridian line in San Petronio, its hole at 27.07 m and its 66.8 m; Cassini's request to the city, his real question, the size of the light in winter (168 by 64 cm) and summer (26 cm), and the check of 1695: Istituto Nazionale di Astrofisica, [*Cassini* (2005)](https://www.oas.inaf.it/wp-content/uploads/2019/05/Cassini2005.pdf), in Italian.
- The ceremony of 1655, and the use of the line: Institut de mécanique céleste, [The meridian line](https://ssp.imcce.fr/meridienne/italie.php?lang=en).
- The mean tropical year of 365.24219 days, the leap-year rule, the ten days and Lilio's proposal: [Gregorian calendar](https://en.wikipedia.org/wiki/Gregorian_calendar), [Tropical year](https://en.wikipedia.org/wiki/Tropical_year) and [Aloysius Lilius](https://en.wikipedia.org/wiki/Aloysius_Lilius), Wikipedia.
- Britain in 1752, Sweden, Russia in 1918 and Greece in 1923: [Adoption of the Gregorian calendar](https://en.wikipedia.org/wiki/Adoption_of_the_Gregorian_calendar); 30 February 1712: [List of non-standard dates](https://en.wikipedia.org/wiki/List_of_non-standard_dates).
- The night on which Teresa of Ávila died: [Teresa of Ávila](https://en.wikipedia.org/wiki/Teresa_of_%C3%81vila).

`python verify.py facts` works out fourteen of the numbers in the narration again.

## What the film simplifies

- The church is a plain model with the real height of the hole, the real length of the line and the real path of the Sun. In San Petronio the line runs at an angle between the pillars, and the building is much richer.
- The line is of 1655, so the drift until 1582 is shown as it would have looked on this floor. "Three millimetres a year" is the average at the equinox; from one year to the next the leap day makes the light jump back and forth.
- The Sun is a point of reference here. It does move, round the middle of the galaxy, but not up and down a church.
- Refraction, the slow change of the Earth's tilt and the slow drift of the date of perihelion are left out.
- The caretaker and the chair are invented. That half of Europe "would rather disagree with the Sun than agree with the pope" is a common saying about the reform and not a quotation.

## Made by others

- **Voice:** invented from a written description with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 1.7B (Apache License 2.0). It is nobody's voice.
- **Instruments:** [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font (MIT License). The music was written for this film.
- **Type:** [Cinzel](https://fonts.google.com/specimen/Cinzel), [Spectral](https://fonts.google.com/specimen/Spectral) and [Noto Serif SC](https://fonts.google.com/noto/specimen/Noto+Serif+SC) (SIL Open Font License 1.1).
- **Software:** Python, NumPy, SciPy, ModernGL, Skia, tinysoundfont, faster-whisper (with OpenAI's Whisper, MIT), FFmpeg.
