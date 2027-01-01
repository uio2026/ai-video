# Flowers, from the Outside In · 花：从外向里看

How many flowers are in a picture of one daisy? Not one. This film takes a flower apart, ring by ring, and finds the whole subject inside: when flowers open, who they are for, where they came from, and what people have made of them.

Uio named the subject on 1 January 2027 and said the same day what was wrong with the first film. The plan below answers that.

## Goal

Give a viewer a complete and orderly picture of flowers: how they are built, how they work, where they came from, which great families there are, and what people eat, breed and say with them. Afterwards the viewer can take any flower and read it.

- **Narration:** English, voice by coin flip when production starts
- **Subtitles:** English-Chinese
- **Input:** Code + pictures + footage + sampled instruments
- **Origin:** Requested

## What Uio said about the first film

[The Flower Calendar](../../2026-12/floriculture-video/) was made with Codex and stays as it is. Uio's three points, what its own timeline shows, and what this film does instead:

| Uio's point | In the first film | In this film |
| --- | --- | --- |
| Some generated pictures stay too long during the narration | 25 pictures in 310 seconds. One generated greenhouse stays for 22 seconds, others for 12 to 16 | A new picture every 4 to 6 seconds on average. None stays longer than 8 seconds unless something happens in it that the voice is talking about |
| Some generated pictures aren't good enough | Generated pictures fill more than half of the film | No generated pictures. Real photographs, macro and time-lapse footage, electron micrographs, and plates from botanical books |
| The content is sparse, and not systematic or comprehensive | Six separate episodes in five minutes | About 15 minutes in a fixed order, with the list below as a promise |

`verify.py` measures the first two rows on the finished film, and checks that every item of the list is spoken and shown.

## The plan

**Hook.** A daisy fills the picture. "How many flowers do you see? One? Look again." The camera goes in, and the yellow middle is a crowd of tiny flowers, each with its own pollen. The white "petals" are flowers, too. "So what is a flower?"

**The idea, as something one can see.** Most flowers are built in four rings, one inside the other. Seen from above they make a small plan of four circles. The film goes through them from the outside in, and the plan shows where we are. Whatever flower appears, the same four rings are looked for, and sometimes one is missing.

**Story, and the list it promises to cover.**

1. *The first ring, sepals: when.* The bud and what it protects. How a plant knows the time: length of night, cold, and a signal that is made in the leaves and travels to the tip.
2. *The second ring, petals: for whom.* Colour, pattern, scent and shape as messages to somebody else. Bees and ultraviolet, birds and red, moths and night, bats, flies and the smell of meat. Cheats that promise and don't pay. Darwin and the orchid whose visitor nobody had seen. Then the flowers that advertise to nobody: grass, and the wind.
3. *The third ring, stamens: the journey.* Pollen in portraits under the electron microscope, how it travels, and how a flower avoids itself.
4. *The fourth ring, carpels: what comes of it.* The pollen tube, the seed, the fruit. An apple, cut open, still has the old flower in it, with the dry sepals at the bottom.
5. *Where they came from.* Darwin's "abominable mystery", the oldest fossils, the reconstructed first flower, and the family tree. The great families, told apart by counting: lilies, orchids and grasses in threes, roses and peas in fives, and the daisies, which are crowds.
6. *What we have made of them.* **Eaten:** rice, wheat and maize are the work of flowers, broccoli is buds, saffron is three threads of a crocus, and vanilla depends on a movement of the thumb that a boy of twelve found. **Changed:** a wild rose has five petals, and a garden rose can have more than a hundred, because stamens have turned into petals. We liked the advertisement so much that we gave up the goods. **Said:** what people have let flowers say for them, in one quick minute and in examples that the first film didn't use.
7. *The viewer reads a bouquet.* Five flowers, no help, a few seconds each. Then the answers.

**Payoff.** The daisy again, and the old game with its petals: she loves me, she loves me not. "You've been picking whole flowers all along."

**Running joke.** The flower is never talking to us. Every time the film admires something, it turns out to be meant for a fly.

**Look, as a direction for the design brief.** A pale, quiet stage, and colour only in the flowers. Every flower very large, often cut off by the edge, and now and then from straight above, so that the rings show. No gallery walls and frames, which belong to [Catherine the Great in Ten Portraits](../catherine-portraits-video/), and no dark green with gold, which belongs to the first film.

**Sound.** Four instruments, one for each ring. They come in one after the other, and where a ring is missing in a flower its instrument is silent.

**What it won't do.** No generated flowers, no slow zoom on a picture that has nothing more to say, and none of the first film's examples: no forced tulips, blackout curtains, Dutch vase, 玉堂富贵, hanami or marigold path. No dance of the bees, which has [its own film](../../2026-12/bees-video/).

## Main facts and sources

- About 330,000 species of flowering plants, and a family tree from the genes of 9,506 of them: Zuntini and others, [*Nature* 629 (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11111409), and the [Natural History Museum](https://www.nhm.ac.uk/press-office/press-releases/vast-dna-tree-of-life-for-plants-revealed-by-global-team-of-scie.html).
- Nine in ten species are pollinated by animals: [Tong and others (2023)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10517183/), after 87.5 percent in [Ollerton and others (2011)](https://nectar.northampton.ac.uk/id/eprint/3763/).
- The four rings and the genes that decide them: [a look back at Coen and Meyerowitz (1991)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10600569/).
- The signal from leaf to tip: [a review of florigen](https://pmc.ncbi.nlm.nih.gov/articles/PMC4489636).
- Darwin's orchid and the moth, foretold in 1862, described in 1903 and seen at the flower only in the 1990s: [*Evolution: Education and Outreach*](https://link.springer.com/article/10.1007/s12052-009-0192-6) and [a review of 2012](https://agris.fao.org/search/en/records/65de309c0f3e94b9e5cba037).
- The letter with the "abominable mystery", 22 July 1879: [Friis, Pedersen and Crane](https://pmc.ncbi.nlm.nih.gov/articles/PMC2838257) on the early fossils, and [Bristol (2021)](https://www.bristol.ac.uk/news/2021/january/jurassic-gap.html) on an origin before them.
- The reconstructed first flower: Sauquet and others, [*Nature Communications* (2017)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5543309).
- Double roses: ["Tinkering with the C-Function" (2010)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2823793/).
- Crops: 87 of 115 leading food crops depend on animal pollination to some degree, and the great staples, wheat, rice and maize, don't: [Klein and others (2007)](https://pmc.ncbi.nlm.nih.gov/articles/1702377/).
- Edmond Albius and vanilla, Réunion 1841: [Linnean Society](https://linnean.org/news/2019/10/16/edmond-albius) and [Europeana](https://www.europeana.eu/stories/edmond-albius).

## Care

- Albius was enslaved. Accounts differ on how he became free, and others claimed his method. Tell it plainly and without jokes.
- What Darwin meant by his mystery is argued about, and so is the age of the first flowers: the oldest accepted fossils are about 135 million years old, and the genes point further back. Say both.
- That every part of a flower is a changed leaf is Goethe's idea of 1790. The genes support it, but not in the simple form in which it is often told.
- More than one gene is at work in double roses. Don't name a single one.
- Ultraviolet photographs are translations into colours that we can see. They don't show what a bee sees.
- Not every flower has four complete rings, and lilies don't separate the first two. The film should say so early, and use it.
- Still to be checked before the script: the number of flowers in a daisy, orchids that imitate insects, the sizes of the great families in Kew's list, the flowers of wheat and broccoli, and saffron.
- Real footage is the hardest part. The search so far found only a few free time-lapse films. Look at the plant films of [Indiana University](https://plantsinmotion.bio.indiana.edu/movies-categories/flowers/index.html) and their terms, at Wikimedia Commons and at public-domain archives before the design brief, and tell Uio about any terms that limit publishing.
- Commons allows one patient connection. Collect the pictures first, because about 150 are needed.
