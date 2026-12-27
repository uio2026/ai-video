# Music Theory, Heard · 听见乐理 — sources and credits

A film by Uio and Claude Code. The script, Chinese translation, pictures, renderer and synthesized instruments were written as code for this film and are original, as are the arrangements and the original music: the opening and closing phrase, the pentatonic tune, the question-and-answer phrases, the closing piece and every example. The English narration is read by Microsoft Andrew (`en-US-AndrewMultilingualNeural`) through [edge-tts](https://github.com/rany2/edge-tts). The narrator's voice (male) was chosen by a coin flip, as the repository asks.

## Sound

- **Piano.** [Salamander Grand Piano V3](https://freepats.zenvoid.org/Piano/acoustic-grand-piano.html) (44.1 kHz/16-bit edition, `SalamanderGrandPianoV3+20161209_44khz16bit.tar.xz`) by Alexander Holm, a Yamaha C5 sampled in minor thirds. Licence [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The film uses velocity layers 6, 10 and 14, retuned to equal temperament by the build. The tuning offsets for the top octave come from the package's `SalamanderGrandPianoV3Retuned.sfz` by Markus Fiedler, part of the same CC BY 3.0 package. The samples are downloaded at build time and are not in this repository.
- **Other instruments.** The pure tones, steady tones, plucked string, gamelan keys and gong, flute, tanpura, drums, woodblock, frame drum and room reverb are synthesized in `instruments.py` and are original.
- **Narration.** Microsoft's neural voice `en-US-AndrewMultilingualNeural`, through the edge-tts client for Microsoft Edge's online read-aloud service. See the note on terms below.

## Picture

- **Rosewood.** [Rosewood Veneer 1](https://polyhaven.com/a/rosewood_veneer1) from Poly Haven, 2K diffuse map. Licence [CC0](https://polyhaven.com/license), so no attribution is required; it is credited here anyway. It is downloaded at build time and is not in this repository. The film blurs it, re-lights it with a lamp, a lacquer sheen and strings, and uses it as the ground of every frame and of both covers.
- Everything else in the picture (keys, felt, strings, bridge pins, paper cards, the colour wheel and the light from the notes) is drawn by the film's own code.

## Melodies

- *Ode to Joy* (*An die Freude*), from Ludwig van Beethoven's Symphony No. 9 in D minor, Op. 125 (1824). Public domain. Here it is set in C major for one piano line.
- The opening motif of Beethoven's Symphony No. 5 in C minor, Op. 67 (1808). Public domain. The tempo follows Beethoven's own metronome mark for the first movement, *Allegro con brio*, half note = 108, published in 1817.
- *Ah! vous dirai-je, maman* (French, 1761), known in English as *Twinkle, Twinkle, Little Star*. Public domain. The film plays it in C major and in C minor, harmonized for the film.
- The raga Yaman phrase, the maqam Rast line and the slendro melody were written for the film from each system's notes. They are not quotations of particular pieces.

## Facts

- The harmonic series, interval ratios and cents: pure fifth 701.955 cents, fourth 498.045, major third 386.314, minor third 315.641. The 5th harmonic lies 13.7 cents and the 7th 31.2 cents below the nearest equal-tempered notes. Standard acoustics; see for example [Harmonic series (music)](https://en.wikipedia.org/wiki/Harmonic_series_(music)) and [Cent (music)](https://en.wikipedia.org/wiki/Cent_(music)).
- The Pythagorean comma: (3/2)¹² ÷ 2⁷ = 531441/524288 ≈ 1.01364, or 23.46 cents. Equal temperament makes every semitone a ratio of 2^(1/12) ≈ 1.05946. See [Pythagorean comma](https://en.wikipedia.org/wiki/Pythagorean_comma) and [Equal temperament](https://en.wikipedia.org/wiki/Equal_temperament).
- The beats of the tempered third on C4: the 5th harmonic of C4 (1308.1 Hz) against the 4th harmonic of E4 (1318.5 Hz) beat about 10.4 times a second. The film computes this, and its picture of the beats is measured from its own audio.
- Octave equivalence across cultures: widely found, but not universal. Jacoby et al., "Universal and non-universal features of musical pitch perception revealed by singing", *Current Biology* 29 (2019), found weaker octave equivalence among the Tsimane' of Bolivia. That is why the narration says "most musical cultures".
- The Chinese pentatonic degrees 宫 商 角 徵 羽 (gong, shang, jue, zhi, yu) correspond to do re mi sol la. On the black keys starting from G♭ these are G♭ A♭ B♭ D♭ E♭.
- Maqam Rast: C D E-half-flat F G A B-half-flat C ascending, with a neutral third and seventh about halfway between the piano's keys. The cents used, 350 and 1050, are the common textbook values, and real intonation varies. See [Maqam World: Rast](https://www.maqamworld.com/en/maqam/rast.php) and [Rast (maqam)](https://en.wikipedia.org/wiki/Rast_(maqam)).
- Slendro: a five-tone tuning of Javanese gamelan with steps of roughly equal size, tuned differently by each ensemble. The film uses idealized 240-cent steps and says so on screen. See [Slendro](https://en.wikipedia.org/wiki/Slendro).
- Raga Yaman: Sa Re Ga Ma♯ Pa Dha Ni, sung or played against a tanpura drone on Sa and Pa. See [Yaman (raga)](https://en.wikipedia.org/wiki/Yaman_(raga)); the film's phrase starts from its pakad, N R G R S. The just ratios used are one common reading, not the only one.
- Modes, cadences, Roman numerals, the I–V–vi–IV and ii–V–I progressions, AABA (32-bar) song form and time signatures are standard theory, as in any harmony textbook. See for example [Open Music Theory](https://viva.pressbooks.pub/openmusictheory/) (CC BY-SA, consulted only, nothing copied).

## Type

- [Fraunces](https://github.com/google/fonts/tree/main/ofl/fraunces) (titles and labels), [Inter](https://github.com/google/fonts/tree/main/ofl/inter) (English captions), [Noto Serif SC](https://github.com/google/fonts/tree/main/ofl/notoserifsc) (Chinese labels) and [Noto Sans SC](https://github.com/google/fonts/tree/main/ofl/notosanssc) (Chinese captions). All are under the SIL Open Font License 1.1.
- [Bravura](https://github.com/steinbergmedia/bravura) by Steinberg (music notation, SMuFL), under the SIL Open Font License 1.1.

## Terms that may limit publishing

- **The narration voice.** The voice comes from Microsoft's online read-aloud service, reached through the unofficial edge-tts client. Microsoft publishes no licence that clearly grants the right to redistribute its output. The film is shared non-commercially under CC BY-NC 4.0, but check Microsoft's terms before any commercial use or broadcast. If in doubt, re-voice the narration: the script is in `script.py`, and changing `VOICE` in that file and rebuilding replaces every line.
- **The piano** (CC BY 3.0) needs attribution only, given above. It does not restrict the film's licence.
- The fonts (OFL), the rosewood texture (CC0) and the public-domain melodies place no limits on publishing the film.

## Licences

The original film, script, captions and music follow [CC BY-NC 4.0](../../LICENSE-CONTENT.md). The code follows the [MIT licence](../../LICENSE). Third-party material keeps its own terms.
