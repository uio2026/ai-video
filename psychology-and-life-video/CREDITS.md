# You, in Sixteen Chapters · 十六章里的你

A film by Uio and Claude Code. Original script, translation, drawings, 3D paper models, animation, music and mix. The voices are synthetic.

## Terms to know before publishing

- **The book.** *Psychology and Life* is a copyrighted textbook published by Pearson. The film describes it in its own words and shows none of its cover, figures or pages; every picture is drawn for the film, and the red cover seen on the desk is invented. It quotes one sentence of eight words, "No one taught the participants to play their roles", in order to discuss it. The film is not made or endorsed by the authors or Pearson, and the title of the book is used only to say what the film is about.
- **Real people.** Floyd Ruch, Philip Zimbardo, Richard Gerrig, Stanley Milgram, Solomon Asch and others are mentioned or appear as simple paper cartoons. No photograph or recording of them is used, and none of the synthetic voices imitates them.
- **Sound font.** Its MIT licence asks that its notices go with derivative works of the font. They are listed below; repeating the credit in the video's description is a courtesy, not a condition of using music played with it.
- Everything else is original, in the public domain or under a licence that allows this use. No photographs, film clips or recordings by others appear.

## Music, sound and voice

- Music: original score for a small band, written as notes and performed in code in `score.py`. The celesta under the memory list plays Johannes Brahms's *Wiegenlied*, op. 49 no. 4 (1868), which is in the public domain
- Instruments: [MuseScore_General](https://ftp.osuosl.org/pub/musescore/soundfont/MuseScore_General/) sound font, MIT licence. FluidR3 by Frank Wen, © 2000–02; mono conversion by Michael Cowgill, © 2014–17; adaptation by S. Christian Collins, © 2018–19; temple blocks by Ethan Winer, © 2002; drumline cymbals by Michael Schorsch, © 2016
- Effects: [50 RPG sound effects](https://opengameart.org/content/50-rpg-sound-effects) by Kenney (www.kenney.nl), CC0 1.0. The others are synthesized in `score.py`
- Voices: [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M), Apache License 2.0. Narrators `am_michael` and `am_fenrir`; the five other people at the eye test are `af_bella`, `bm_george`, `am_onyx`, `bf_emma` and `am_puck`

## Type and software

- [Bowlby One](https://fonts.google.com/specimen/Bowlby+One), [Zilla Slab](https://fonts.google.com/specimen/Zilla+Slab), [ZCOOL KuaiLe](https://fonts.google.com/specimen/ZCOOL+KuaiLe), [Figtree](https://fonts.google.com/specimen/Figtree) and [Noto Sans SC](https://fonts.google.com/noto/specimen/Noto+Sans+SC), SIL Open Font License 1.1
- ModernGL, Skia through skia-python, TinySoundFont, NumPy, SciPy, SoundFile, Pillow and FFmpeg; faster-whisper for checking the narration

## Facts

Checked in December 2026.

### The book and its authors

- Floyd L. Ruch, University of Southern California, published the first edition with Scott, Foresman in 1937. The War Department issued it as Education Manual EM 426 for the United States Armed Forces Institute. Both from library catalogues; Ruch's career from the [Society for Industrial and Organizational Psychology](https://www.siop.org/Portals/84/docs/Presidents/Ruch_Floyd_L.pdf)
- The preface of the seventh edition (1967) thanks five psychologists, one of them Zimbardo of New York University, for reading and criticizing the manuscript: [scan at the Internet Archive](https://archive.org/details/in.ernet.dli.2015.350343)
- Zimbardo's own account of rewriting the book by hand, all but one page, and of the Bronx, the hospital and his schoolmate Stanley Milgram: [oral history, Stanford Historical Society](https://jonestown.sdsu.edu/wp-content/uploads/2018/10/ZIM.ARCHIVES.ON-LINE.pdf). It is a memory told decades later, so the film says "by his own account" and "he said"
- Zimbardo's death on 14 October 2024 at 91: [Stanford](https://news.stanford.edu/stories/2024/10/philip-zimbardo-the-psychologist-behind-stanford-prison-experiment-dies-at-age-91) and [Yale](https://news.yale.edu/2024/10/21/philip-zimbardo-beloved-educator-who-became-public-face-psychology)
- Richard J. Gerrig joined for the fourteenth edition in the mid-1990s: [Encyclopedia.com](https://www.encyclopedia.com/arts/culture-magazines/gerrig-richard-j). His post: [Stony Brook University](https://stonybrook.edu/psychology/people/emeritus-emerita/richard-gerrig.html). The Washington example comes from Gerrig, "Suspense in the absence of uncertainty", *Journal of Memory and Language* 28 (1989), 633–648
- The twentieth edition appeared in 2012 with a 2013 copyright date, under Gerrig's name alone. Its sixteen chapters are listed in [Pearson's catalogue](https://www.pearson.com/en-us/subject-catalog/p/psychology-and-life/P200000002847/9780205948017)
- What the book contains was checked by searching inside the [18th](https://archive.org/details/psychologylife0000gerr) and [19th](https://archive.org/details/isbn_2740360936196_19ed) editions at the Internet Archive: the top hat, change blindness and the door study, eyewitness memory, the raccoon, Asch and the Stanford prison experiment, with the sentence quoted in the film

### The studies, and where they stand

| In the film | Source | Standing |
|---|---|---|
| The word list | Roediger and McDermott, "Creating false memories", *JEP: Learning, Memory, and Cognition* 21 (1995), 803–814. The missing word was recalled 40% of the time in the first experiment and 55% in the second | Repeated many times, including by [Zwaan and colleagues](https://link.springer.com/content/pdf/10.3758/s13423-017-1348-y.pdf). The film's list is adapted from the usual "sleep" list. It was not confirmed that the book prints a list of this kind, and the film does not say so |
| The top hat | A form of the vertical-horizontal illusion, shown in the book | Not disputed. The two lengths in the film are equal by construction |
| The raccoon | Breland and Breland, [The misbehavior of organisms](https://psychclassics.yorku.ca/Breland/misbehavior.htm), *American Psychologist* 16 (1961), 681–684 | An observation by professional trainers, not a controlled experiment |
| The car crash | Loftus and Palmer, *Journal of Verbal Learning and Verbal Behavior* 13 (1974), 585–589. Broken glass was reported by 16 of 50 in the "smashed" group and 7 of 50 in the "hit" group | That suggestion can alter reports is well supported. This experiment itself awaits a large direct repeat, which [is being organized](https://rolfzwaan.substack.com/p/memory-misinformation-and-the-need). The film says so |
| The eye test | Asch, *Psychological Monographs* 70, no. 9 (1956): 36.8% of answers conformed, and about a quarter of people never did | Repeated by [Franzen and Mader](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0294325), *PLoS ONE* 18 (2023), with 33%. Rates have varied between countries and decades |
| The Stanford prison experiment | Zimbardo's account and [his reply to critics](https://www.prisonexp.org/response); Le Texier, [Debunking the Stanford Prison Experiment](https://www.gwern.net/doc/psychology/2019-letexier.pdf), *American Psychologist* 74 (2019), 823–839 | Disputed. The film gives the book's claim, Le Texier's findings and Zimbardo's defence, and says that the distress was real whatever the study proves |
| A hundred repeats | Open Science Collaboration, [Estimating the reproducibility of psychological science](https://www.science.org/doi/abs/10.1126/science.aac4716), *Science* 349 (2015). Statistically significant results fell from 97% to 36% | "A clear effect" in the narration stands for statistical significance. The authors point out that one failed repeat does not prove the original wrong |
| The door | Simons and Levin, [Failure to detect changes to people during a real-world interaction](https://gwern.net/doc/psychology/cognitive-bias/illusion-of-depth/1998-simons.pdf), *Psychonomic Bulletin & Review* 5 (1998), 644–649. Seven of 15 noticed | Small, but change blindness is well established |
| The change of voice | Vitevitch, "Change deafness", *JEP: Human Perception and Performance* 29 (2003), 333–342. In two experiments 5 of 12 and 8 of 14 listeners missed the change | Small samples, and the film says "about half" |
