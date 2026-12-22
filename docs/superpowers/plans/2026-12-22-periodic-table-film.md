# The Empty Chairs · 空着的座位 (film 50): production plan

Design: [six-films design](../specs/2026-12-22-six-films-design.md), section 50. Folder `periodic-table-video`. Female narrator, Kokoro `af_heart`.

## Rules for this film

- The game of patience with cards is a legend, and so is the dream (it rests on one colleague's second-hand account, and archive work contradicts it). Say so.
- Mendeleev was also wrong: he predicted elements that don't exist, doubted argon, and had rivals (Newlands, Lothar Meyer) who saw parts of the pattern.
- Moseley's death at Gallipoli is told in one plain sentence, without a joke near it.
- Colours of flames and spectra are computed from real line data (NIST), not chosen.
- Look: a long candlelit table in 3D, rendered light, dark room. Nothing like the flat prints of 49 or the lit surfaces of 48.

## Facts found

- Gallium 1875 (Lecoq de Boisbaudran), scandium 1879 (Nilson; Cleve noticed that it was Mendeleev's), germanium 1886 (Winkler). [Wikipedia, predicted elements](https://en.wikipedia.org/wiki/Mendeleev%27s_predicted_elements), [RSC, gallium](https://periodic-table.rsc.org/element/31/gallium)
- Mendeleev disputed the first measurement of gallium's density, and the corrected value agreed with him. [Slate](https://www.slate.com/articles/health_and_science/elements/features/2010/blogging_the_periodic_table/gallium_it_proved_that_dmitri_mendeleev_father_of_the_periodic_table_wasnta_crackpot.html). First published value 4.7 (1 May 1876), after purifying 5.9: [J. Lindemann](https://jlindemann.se/homepage/how-mendeleev-predicted-elements/), [LibreTexts](https://chem.libretexts.org/).
- First table 17 February 1869 (old calendar), 1 March (new); 63 elements known. [History Today](https://www.historytoday.com/archive/months-past/discovery-periodic-table)
- Newlands, 1 March 1866: Carey Foster asked whether he had tried the alphabet; the Chemical Society didn't print the paper; Davy Medal 1887. [Le Moyne](https://web.lemoyne.edu/GIUNTA/ea/NEWLANDSann.HTML), [Chemistry World](https://www.chemistryworld.com/feature/ordering-the-elements/6914.article)
- Argon 1894, announced January 1895; Mendeleev suggested it was N3 and later came round; helium 1895; neon, krypton and xenon 1898; a new group. [Chemistry World](https://www.chemistryworld.com/features/history-of-noble-gases/1017385.article), [UCL](https://www.chem.ucl.ac.uk/resources/history/chemhistucl/hist14.html)
- Moseley, 1913: X-rays give the number; gaps at 43, 61, 72 and 75; killed at Gallipoli on 10 August 1915, aged 27. [APS](https://www.aps.org/apsnews/2012/08/henry-moseley-killed-action-1915), [NIST](https://nist.gov/blogs/taking-measure/henry-moseley-patriotic-scientist-who-changed-periodic-table-and-then-went-war)

- Eighteen predicted, nine found, among the failures two lighter than hydrogen: [OUP blog, Scerri](https://blog.oup.com/2014/08/dmitri-mendeleevs-lost-elements/), [Stewart 2019](https://link.springer.com/article/10.1007/s10698-018-9312-0)
- Mendelevium, element 101: Berkeley, 1955, 17 atoms, named after Mendeleev: [Nuclear Museum](https://ahf.nuclearmuseum.org/ahf/history/discovery-mendelevium), [RSC](https://periodic-table.rsc.org/element/101/mendelevium)
- 119 has not been made (December 2026); RIKEN has been trying since 2018 and Dubna since 2026: [Wikipedia](https://en.wikipedia.org/wiki/Ununennium)
- Gallium melts at 29.8 °C, argon is 0.93 % of air, tellurium 127.6 and iodine 126.9. Oganesson-294 lasts about 0.7 milliseconds and five atoms were seen; mendelevium-256 has a half-life of 77.7 minutes. Sources in the film's CREDITS.

## Look, planned

- The periodic table is a dinner table: a long dark table in a dark room, seen in 3D, with a chair and a place setting for each of the 118 elements in their real positions. Each guest is a flame in the colour of its own spectrum, computed from the NIST line lists; elements without line data are a dim, colourless glow. Empty chairs have a plate and an unlit candle.
- Own renderer in ModernGL (`table.py`): instanced plates, chairs, candles and cards, light from the flames, soft shadows, reflections in the varnish, depth of field, bloom. Labels and captions with Skia on top.
- Ending: mendelevium's flame is lit at its chair. Hydrogen is still standing with its plate.
- Sound: each column has its own instrument; a melody that is played by lighting the flames.

## Steps

- [x] Facts and script
- [x] Voice (`af_heart`, 7:07; transcript 95.3% of words, the rest numbers and spellings)
- [x] Look, picture
- [x] Sound
- [x] Export, covers, checks
- [x] Papers and commit
