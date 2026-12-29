# Credits

Directed by Uio. Script, simulation, pictures, music and edit by Claude Opus 5.6 in Claude Code.

## Sources of the facts

- The maze: T. Nakagaki, H. Yamada and Á. Tóth, "Maze-solving by an amoeboid organism", [*Nature* 407 (2000)](https://www.nature.com/articles/35035159), 470. Four hours after the food was put down, one tube was left along the shortest way.
- Tokyo: A. Tero, S. Takagi, T. Saigusa, K. Ito, D. P. Bebber, M. D. Fricker, K. Yumiki, R. Kobayashi and T. Nakagaki, "Rules for Biologically Inspired Adaptive Network Design", [*Science* 327 (2010)](https://pubmed.ncbi.nlm.nih.gov/20093467/), 439-442. From it come the 36 pieces of food, the light for mountains, lakes and sea, the 26 hours, and the numbers: length about 1.8 for the railway and 1.75 ± 0.30 for the slime (21 dishes), both compared with the shortest net that joins all towns; directness 0.85 and 0.85 ± 0.04; 4 percent of single breaks would cut something off in the railway and 14 ± 4 percent in the slime that was kept in place by light (20 ± 13 percent without it).
- The two rules: A. Tero, R. Kobayashi and T. Nakagaki, "A mathematical model for adaptive transport network in path finding by true slime mold", [*Journal of Theoretical Biology* 244 (2007)](https://doi.org/10.1016/j.jtbi.2006.07.015), 553-564, and the paper of 2010.
- Millions of nuclei, metres long, 2 to 3 centimetres an hour, the stream that turns round: a review of the body plan and movement of *Physarum*, [arXiv:2306.09063](https://arxiv.org/abs/2306.09063) (2023). Up to a few square metres, 0.1 to a few centimetres an hour: ["Substrate composition directs slime molds behavior"](https://pmc.ncbi.nlm.nih.gov/articles/PMC6817824), *Scientific Reports* 9 (2019). One turn of the stream there and back takes about two minutes.
- The memory outside the body: C. R. Reid, T. Latty, A. Dussutour and M. Beekman, "Slime mold uses an externalized spatial 'memory' to navigate in complex environments", [*PNAS* 109 (2012)](https://pmc.ncbi.nlm.nih.gov/articles/PMC3491460).
- Road maps: A. Tero, R. Kobayashi and T. Nakagaki, "Physarum solver: a biologically inspired method of road-network navigation", [*Physica A* 363 (2006)](https://eprints.lib.hokudai.ac.jp/repo/huscap/all/28042/PASMA363-1.pdf), 115-119, tried on the interstate highways of the United States.
- Gas between the galaxies: J. N. Burchett and others, "Revealing the Dark Threads of the Cosmic Web", [*The Astrophysical Journal Letters* 891 (2020)](https://arxiv.org/abs/2003.04393). Its program goes back to another model of slime moulds, by J. Jones.

## What the film simplifies

- The slime on screen is simulated, not filmed. Its mesh has about 8,600 knots, and tubes can only run along the mesh. How far the edge has crept at each moment is given by the film, as a time lapse of changing speed; the way it spreads follows the ground. The width of the tubes is drawn larger than the model has it, and the pulse is far faster than in nature, where the stream runs one way for about a minute.
- In the maze and at the fork the wide tubes grow in proportion to the flow, which always leads to the shortest way. Near the end of the maze the exponent rises to 1.8, so that strands lying side by side become one. On the map the rule and the numbers are those of the paper of 2010, except for the strength of the growth.
- In the experiment of 2000 the maze was filled by many pieces of slime that grew together, and not by one that came in at the door. The maze of the film is a different one.
- The real slime on the map was put down at Tokyo. In the film it comes there through a dark channel up the bay, because it is still the slime of the first picture.
- The towns are 36 places in the region at their real positions, chosen for the film. The paper shows its own on a map without naming them.
- The shade on the map follows the real heights: plains and valleys up to about 520 metres are dark. The channel, a few valleys and small circles round the towns were added.
- The blue lines are main railway lines from Natural Earth. The network that the researchers measured was a simplified one.
- After the cut, thin tubes sprout round the wound. The strength of that was chosen for the film; the choice of the way was not.

## Made by others

- **Land:** heights from [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen, Joerd): SRTM and GMTED2010 courtesy of the U.S. Geological Survey, and ETOPO1 of the U.S. National Oceanic and Atmospheric Administration. Railways from [Natural Earth](https://www.naturalearthdata.com/) (public domain).
- **Voice:** invented from a written description with [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) 1.7B (Apache License 2.0). It is nobody's voice.
- **Instruments:** [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font (MIT License). The music was written for this film, and the noises are synthesized.
- **Type:** [Figtree](https://fonts.google.com/specimen/Figtree) by Erik Kennedy and [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC) (both SIL Open Font License 1.1).
- **Software:** Python, NumPy, SciPy, NetworkX, ModernGL, Skia, OpenCV, tinysoundfont, faster-whisper (with OpenAI's Whisper, MIT), FFmpeg.
