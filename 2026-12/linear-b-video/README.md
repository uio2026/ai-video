# A Hundred Thousand Sheep · 十万只羊

For fifty years nobody could read the oldest writing in Europe that we can read today. A teacher from Brooklyn cut up church circulars and greeting cards, wrote on 180,000 scraps of paper, and filed them in cigarette cartons. She found the way in. Somebody else walked through the door. And behind it were sheep.

## Goal

Let a viewer understand how a script can be deciphered when both the writing and the language are unknown, by doing the decisive step with their own eyes, and know Alice Kober's name.

- **Narration:** English, voice by coin flip when production starts
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## The plan

**Hook.** A card with a sign that looks like a small gate. "I'd like to show you something that nobody could read for three thousand years." Three more cards. "In five minutes you'll read it. I warn you: it isn't a love letter."

**Story.**

1. *The fire.* About 1400 or 1300 BC a palace burns at Knossos. The clay tablets in it were meant to last for a year. The fire bakes them, and so they last for three thousand.
2. *The man who had them.* Arthur Evans finds them in 1900 and keeps most of them to himself for forty years.
3. *Brooklyn.* Alice Kober teaches Latin and Greek all day. At night she counts signs. In the war there is no paper, so she cuts up whatever she can get. No guessing, she says: first find out what the signs do.
4. *The viewer's turn.* Three words that begin alike and end differently, then three more. The viewer sees it before the narrator says it: the endings change, so the language bends its words, as Latin does. From this follows which signs share a consonant and which share a vowel, though nobody knows yet what any of them sounds like. A grid grows, still silent.
5. *1950.* She dies at forty-three, before the end.
6. *The architect.* Michael Ventris, who had been taken with the riddle at fourteen, fills the grid, tries the names of Cretan towns, and hears Greek. He doesn't believe it at first. On 1 July 1952 he says so on the radio.
7. *What it says.* Four signs on four cards, now with their sounds. We read them aloud. Then the next tablet, and the next. Sheep.

**Payoff.** About a hundred thousand of them, counted by careful people in an office that burned down. No kings, no gods in anger, no love. "It's the oldest Greek there is, and it's a spreadsheet." Then the last card: her name, filed where it belongs.

**Running joke.** The narrator hopes for poetry each time, and gets livestock.

**The idea, as something one can see.** Everything happens on scraps of paper under one desk lamp. A card is laid down, moved, turned over, or put into a box. When two cards belong together, they fit edge to edge, and what is printed on their backs, bits of old Christmas cards, joins up to a picture.

**Material and light.** Cut paper of the 1940s: greeting cards, circulars, envelopes and cigarette cartons, on a clean, pale desk under one clear lamp. The things belong to the period and the colours don't: the printed backs are the only strong colours, and they are fresh and not faded.

**Composition.** From above and from the side of the desk, very near, with a hand's shadow and never a face.

**What it won't do.** No spinning letters, no temple ruins at sunset, no map with a red line. It should look like neither the pressed paper of *Six Dots* nor the characters of *Dragon Bones*.

**Sound.** Paper, scissors, a drawer, a pencil, a tram outside. A clarinet and a typewriter that never quite find the same key until the signs begin to speak.

## Main facts and sources

- 180,000 cards, 40 notebooks, the shortage of paper: [Alice Kober](https://en.wikipedia.org/wiki/Alice_Kober); the cut-up greeting cards and envelopes: [the finding aid to her papers](https://sites.utexas.edu/scripts/wp-content/uploads/sites/3428/2016/11/Alice-E.-Kober-Papers-Finding-Aid.pdf) at the University of Texas.
- The groups of three words, and what Ventris owed to her: [University of Cambridge, how the decipherment went](https://www.classics.cam.ac.uk/system/files/documents/process.pdf), which also says that the tablets were baked by accident in the fires.
- The broadcast of 1 July 1952: [Mycenaean Epigraphy Group](https://www.classics.cam.ac.uk/research/projects/mycep/decipherment) and [Cambridge on the sixtieth anniversary](https://www.cam.ac.uk/research/news/cracking-the-code-the-decipherment-of-linear-b-60-years-on).
- About 100,000 sheep, mostly wethers kept for their wool: P. Halstead, ["Lost Sheep?"](https://revistas.usal.es/index.php/0544-3733/article/view/2689), after J. T. Killen (1964), whose own estimate was at least 80,000.

## Care

- Pick the words for scene 4 from the published tablets, with their numbers, and have every sign checked against the Unicode chart. The Noto font for Linear B is under the Open Font License.
- "The oldest writing in Europe that we can read" must be worded with care. Linear A is older and still unread.
- The date of the fire at Knossos is disputed, and there was more than one. Say "more than three thousand years ago".
- Kober and Ventris wrote to each other and were not friends. Be fair to both, and don't say that he stole anything.
- Joke about the livestock and not about the people who kept the lists, or about her death.
- `verify.py` should check that each sign on screen is the one that its sound says, and that the grid never holds a sound before the film has earned it.
