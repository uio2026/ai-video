# This Sentence Has No Proof · 此句无法证明 (film 49): production plan

Design: [six-films design](../specs/2026-12-22-six-films-design.md), section 49. Folder `godel-video`. Male narrator (coin flip); pick a Kokoro voice that differs from the last films with a male narrator.

## Rules for this film

- State the theorem with its conditions: a system that is consistent, can do a little arithmetic, and has rules that a machine can check. Gödel in 1931 needed a slightly stronger condition than consistency; Rosser removed it in 1936.
- Never say "there are truths that cannot be proved". Say "not provable in this system": the sentence can be proved in a stronger one, which then has its own.
- Keep apart the completeness theorem (his talk on 6 September 1930) and the incompleteness remark (the discussion on 7 September).
- Nothing about God, the soul or minds and machines, except to say that the theorem does not settle them. Gödel's death in one plain sentence or not at all.
- Look: 1920s Vienna poster, a few flat inks, geometric figures, slight misregistration. It must not resemble film 47: no sprayed dots, no faces on blobs. Sound: a café waltz whose last chord comes only at the end.

## Facts found

- The conference in Königsberg ran 5 to 7 September 1930. Gödel mentioned his result in the round table on its last day. Hilbert gave his address, *Naturerkennen und Logik*, in the same city on 8 September, repeated the end of it for the radio, and closed with "Wir müssen wissen. Wir werden wissen.", which is now on his grave. Four minutes of the broadcast survive. Sources: [Wikipedia, the conference](https://www.wikipedia.org/wiki/Conference_on_the_Epistemology_of_the_Exact_Sciences), [IAS letter](https://www.ias.edu/about/publications/ias-letter/articles/2011-fall/continuum-hypothesis-kennedy) ("the day before"), [nLab, the address](https://ncatlab.org/nlab/show/Naturerkennen+und+Logik), [MAA, the radio address](https://old.maa.org/node/326610)
- The paper was received on 17 November 1930. Von Neumann, who had been in the room, worked out the second theorem himself and wrote to Gödel on 20 November: three days too late. Sources: [Formica](https://sites.units.it/episteme/L&PS_Vol9No1/L&PS_Vol9No1_2011_12_Formica.pdf), [Rédei](https://real.mtak.hu/152341/1/Mikl%C3%B3s-R%C3%A9dei-Parallels-and-Divergencies-G%C3%B6del-and-von-Neumann.pdf)
- Statement, conditions, Rosser, second theorem and the usual misunderstandings: [SEP, Gödel's incompleteness theorems](https://plato.stanford.edu/entries/goedel-incompleteness/).
- Goodstein: true, and not provable in Peano arithmetic (Kirby and Paris, 1982); provable with stronger tools. From 4 the run lasts about 3 × 2^402653211 steps; sources count it differently by 1 or 2, so say "a number with more than a hundred million digits". [Wikipedia](https://en.wikipedia.org/wiki/Goodstein%27s_theorem), [OEIS A056041](https://oeis.org/A056041)
- *Principia Mathematica*, 1910 to 1913. Proposition 54.43, "from which it will follow, when arithmetical addition has been defined, that 1 + 1 = 2", is on page 379 of the first edition's first volume. Sources: [M. Dominus](https://blog.plover.com/math/PM.html), [Project Gutenberg, volume 1](https://gutenberg.org/ebooks/78050) (section 54 starts on page 376)

## Story, about 10 to 12 minutes

1. **Hook.** 8 September 1930, the radio: we must know, we will know. The day before, a young man of 24 mentioned that it can't be done. Almost nobody reacted; one person did.
2. **The office.** Hilbert's plan as a counter with one clerk and two stamps, PROVED and DISPROVED: start from a few axioms, follow rules a machine could check, and every sentence of arithmetic gets one stamp, never both. A few sentences are served. One waits politely with a ticket.
3. **Why an office.** Trouble with sentences about themselves: the liar; Russell's set as a catalogue of all catalogues that do not list themselves. So the rule book bans loose talk; 1 + 1 = 2 arrives on page 379.
4. **Numbers.** Every sign gets a number, and a sentence becomes one number: 2 to the first sign, times 3 to the second, times 5 to the third. Work a small one through on screen, computed in code, and take it apart again. So "is a proof of" becomes a fact about numbers, and arithmetic can talk about its own paperwork.
5. **The sentence at the counter.** It says: "The sentence with number g has no proof in this office", and its own number is g. How a sentence can contain its own number: the recipe that copies itself (substitution), shown with a paper that describes how to print itself.
6. **The dilemma.** Stamp it PROVED: the office has proved something false. Stamp it DISPROVED: the office claims a proof that does not exist. An honest office can do neither, so the sentence is right. State the theorem with its conditions.
7. **Just add it.** Make it a new rule: the next sentence is already in the queue. For ever.
8. **Second theorem.** The inspector asks the office for a certificate of its own honesty, and it can't issue one. Von Neumann's letter, three days late.
9. **What it does not say.** Not that nothing is certain, not that every opinion is as good as another; 2 + 2 is fine; the sentence can be proved next door.
10. **Turing, 1936.** Is there at least a machine that tells which sentences the office will never settle? No.
11. **An ordinary example.** Goodstein's numbers: write 4 in twos, turn the twos into threes, take away one, and go on. They climb absurdly and always reach zero; ordinary arithmetic can't prove it, a stronger office can.
12. **End.** Hilbert's grave says we must know, we will know. The office is still open and busy. The clerk brings the waiting sentence a chair and a coffee. The waltz plays its last chord.

Closing credit as in the other films.

## Look, as built

- `press.py` prints: four plates (black, vermilion, petrol blue, ochre) drawn with Skia as grey pictures; a colour is an amount on each plate. A shader (ModernGL) lays them on cream paper, multiplied, each a few pixels out of register, with a little mottling. A new shot is printed plate by plate, ochre first and black last. No dots, no gradients, no outlines.
- The picture fills y 0 to 860. Below it is the poster's paper margin with the captions in black (English over Chinese). Type: Jost, Noto Sans SC.
- The clerk: round head, green visor, spectacles, moustache, white sleeves, red armbands. Sentences: cards with legs and a black bowler hat, no faces. The waiting sentence has a red hat and a ticket. PROVED is blue-green, DISPROVED is red.
- The signs are 0 = 1, "=" = 2, S ("the next number after") = 3, + = 4, so 0=0 is 90 and S0+S0=SS0 is 7,413,105,346,902,255,000.
- Files: `press.py` (engine and figures), `scenes.py` (radio to proofs), `scenes_b.py` (mirror to credit), `film.py`, `score.py` and the rest as in film 48. All drawn in Skia; Manim was not needed.

## Steps

- [x] Facts and script
- [x] Voice (`bm_george`, 8:32; transcript 97.6% of words, the rest numbers and homophones)
- [x] Look, picture
- [x] Sound (`build/mix.wav`; transcript 98.0%)
- [x] Export, covers, checks
- [x] Papers and commit
