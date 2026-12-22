# Design: seven films, Nos. 47–53

Date: 2026-12-22. Status: **approved by the user on 2026-12-22**. The user added film 53 the same day, right after approving the first six.

This is the single plan for the batch. It says what each film is for, how it should look and sound, and how far the work has come. Any session can continue from the [progress table](#progress).

## Intent

Seven educational films for curious general viewers. The user chose six on 2026-12-22 from a list of twelve topics and then asked for a seventh, an introduction to a textbook. Each should open with a hook, be funny where the subject allows, be accurate, and look unlike the others in the batch and unlike the 46 films before them.

## The films, in production order

| No. | Film | Folder | Category | Length | Narrator |
|---|---|---|---|---|---|
| 47 | **A Very Small Cut** · 一道小伤口 | `immune-video` | Science | ~9 min | female |
| 48 | **Dragon Bones** · 龙骨 | `hanzi-video` | History & culture | ~12 min | female |
| 49 | **This Sentence Has No Proof** · 此句无法证明 | `godel-video` | Mathematics | ~12 min | male |
| 50 | **The Empty Chairs** · 空着的座位 | `periodic-table-video` | Science | ~10 min | female |
| 51 | **The Stone at the Bottom of the Sea** · 海底的石币 | `money-video` | History & culture | ~11 min | male |
| 52 | **A Very Fast Idiot** · 飞快的傻瓜 | `computer-video` | Science | ~14 min | female |
| 53 | **Some Assembly Required** · 需自行组装 | `intimate-relationships-video` | Science | ~10 min | male |

About 78 minutes in total. Titles are working titles. The shortest film goes first, because it also tests continuing after a usage limit. The computer film goes last of the first six, because it is the longest and needs a working processor simulation. The textbook film was added after them.

All seven have English narration and English-Chinese subtitles, burned in and as `.srt` files. The narrators were picked by coin flip on 2026-12-22 and stay fixed on rebuilds. The voices are Kokoro's; each film uses one that suits its tone, and the four films with a female narrator should not all sound the same.

### 47 · A Very Small Cut

- **Goal:** the viewer can say what happens after a cut, in order, and why a vaccine works.
- **Hook:** you nick a finger on a sheet of paper. You say "ow" and forget it. Inside, it is the worst day in the history of the finger.
- **Story:** a war film run by a civil service. The skin is breached; mast cells sound the alarm; neutrophils arrive first and do not live long; macrophages eat and file reports; a dendritic cell carries the paperwork to a lymph node; one T cell in millions has the matching form; B cells mass-produce antibodies; the memory cells keep the file for years. Then the two ways the ministry fails: attacking pollen, and attacking its own citizens. A vaccine is a fire drill.
- **Running joke:** everything needs a form. It returns when the same germ comes back and the form is already filled in.
- **Look:** flat 2D character animation in bold poster colours, drawn in code, cut like a wartime newsreel.
- **Sound:** an original brass-and-snare march that falls apart and recovers; rubber stamps.
- **Care:** autoimmune disease and allergy are explained without jokes about patients. The film explains and gives no medical advice.

### 48 · Dragon Bones

- **Goal:** the viewer understands how Chinese characters work, above all that most pair a meaning part with a sound part and are not pictures, and can take a new one apart.
- **Hook:** Beijing, 1899. The medicine is ground "dragon bone", and somebody notices that the dragon could write. (The story is traditional and doubted; the film says so.)
- **Story:** oracle bones and their questions to the ancestors; bronze; the Qin standard; the brush and clerical script; the ways characters are made; why sound parts have drifted; print; the typewriter and telegraph problem; simplification in the 20th century, told evenly; typing by sound; emoji, and why they are not a new hieroglyphics.
- **Running joke:** the turtle, 龜, which gave its shell for the first writing and has been stuck with one of the hardest characters ever since. In 1956 it finally gets a break: 龟.
- **Look:** each age appears in its own material: scratched bone, cast bronze, ink on silk, carved stone and its rubbing, lead type, pixels. Characters change shape stroke by stroke, rendered in 3D with ModernGL.
- **Sound:** scratching, casting, brush and type as percussion, with an original score for plucked strings.
- **Care:** every ancient form comes from a cited source; doubtful etymologies are left out or marked as doubtful.

### 49 · This Sentence Has No Proof

- **Goal:** the viewer can follow the idea of Gödel's first incompleteness theorem, knows what the second adds, and knows what neither of them says.
- **Hook:** Königsberg, September 1930. David Hilbert tells the world that in mathematics we must know and we will know. The day before, in the same city, a quiet 24-year-old had mentioned that this could not work.
- **Story:** Hilbert's plan as an office that stamps every sentence PROVED or DISPROVED; paradoxes and Russell; turning sentences into numbers, worked through with a small example; a sentence that talks about its own number; the clerk's dilemma; the second theorem; what it does *not* mean (not "nothing is certain", nothing about God or the soul); Turing; a true statement that ordinary arithmetic cannot prove (Goodstein).
- **Running joke:** the clerk with two stamps, and the sentence that waits politely at the counter for the whole film.
- **Look:** 1920s Vienna: a few flat inks, geometric figures and pictograms, printed slightly out of register. Manim carries the numbering and the argument.
- **Sound:** an original small-café waltz that never reaches its last chord, until the end.
- **Care:** the statement of the theorem includes its conditions (consistent, able to do arithmetic, rules a machine can check). Gödel's illness and death are told in one plain sentence or not at all.

### 50 · The Empty Chairs

- **Goal:** the viewer understands why the table has its shape, and why leaving gaps was the bold part.
- **Hook:** in 1875 a French chemist discovers a new metal, gallium. A Russian who has never seen it writes to say that its density has been measured wrong. The Russian is right.
- **Story:** sixty-odd elements and no order; Mendeleev's cards (that he played patience with them is a legend, and is told as one); the pattern and the gaps; gallium, scandium and germanium turn up; his rivals and his wrong predictions; the noble gases need a whole new column; Moseley replaces weight with number; electron shells explain the shape; the elements made in the laboratory; the seventh row is full, and nobody knows where the table ends.
- **Running joke:** a dinner party with a seating plan. Guests arrive late and hydrogen never knows where to sit.
- **Look:** a long candlelit table in 3D with 118 chairs, where each guest is a real sample or its true flame or spectrum colour, computed from line data.
- **Sound:** an original score in which each group has its own instrument, so that the table can be played.

### 51 · The Stone at the Bottom of the Sea

- **Goal:** the viewer sees money as a shared record of who owes whom, and can follow how it went from tablets to coins, paper and bank balances.
- **Hook:** on the island of Yap a great stone disc sank in a storm on its way home. Everyone agreed that it still belonged to its owner, so it went on being spent. That is ridiculous. Now check your bank balance.
- **Story:** the barter story and why anthropologists doubt it; clay tablets; Lydian coins; Song China's paper money; Mongol paper seen by Marco Polo; goldsmiths and banks, and how lending makes money; hyperinflation; gold, and its end in 1971; cards, phones and cryptocurrency, described and not judged.
- **Running joke:** the stone. The film keeps cutting back to it, still on the seabed, still perfectly good money.
- **Look:** the whole film is an engraved banknote that moves: line shading and guilloche patterns drawn by a shader, with one ink colour for each age. All notes are original designs; no real currency is reproduced.
- **Sound:** coins, presses and counting machines as rhythm, with an original score.
- **Care:** Yap is shown as an intelligent system, never as a curiosity. No investment advice. Hyperinflation is told soberly.

### 52 · A Very Fast Idiot

- **Goal:** the viewer can explain, layer by layer, how switches add up to a computer that does what a click asks.
- **Hook:** you click. Before your finger comes up again, billions of things have happened, and not one of them was clever.
- **Story:** one unbroken dive from the screen to a single transistor, then the climb back: sand to silicon; the switch; gates; adding; remembering; the clock; a small processor; machine code; programs in layers; the operating system; back to the click, which now takes one second and makes sense.
- **Running joke:** the idiot follows every instruction exactly, including the ones you did not mean.
- **Look:** a continuous 3D camera move through a glowing city of circuits, in ModernGL. The gates, adder and processor on screen are really simulated, so every lit wire is correct.
- **Sound:** an original electronic score that gains one voice for each layer.

### 53 · Some Assembly Required

- **Goal:** introduce the textbook *Intimate Relationships* by Rowland S. Miller to a general audience, so that a viewer knows what the book is, who wrote it, how it is built and a few of its most useful findings, and has a reason to open it.
- **Hook:** a toaster comes with a forty-page manual. The person you will share your life with comes with nothing. Then again, somebody did write one.
- **Story:** two people and a large flat box. The book, its author and its earlier authors; how anyone can study love at all, and the limits of doing it; then a few stops that follow the book's own order: who we are drawn to (mostly whoever is nearby), what we assume about each other, how talk goes wrong, what keeps people together, love and its kinds, conflict, endings, and upkeep. Which findings are solid and which are argued over.
- **Running joke:** the one screw left over at the end of every step. The last scene shows what it was for.
- **Look:** a flat-pack instruction sheet that comes alive: clean isometric line drawings, numbered steps, exploded views, arrows and crossed-out wrong ways, with one spot colour. The two people never get names, and many kinds of couples and friends appear.
- **Sound:** a small, warm original score built from hand tools, wood knocks and a guitar.
- **Care:** the chapter on power and violence is told plainly, without jokes, and says that abuse is never a repair job for the person being hurt. The film describes research and gives no therapy. No page, figure, cover or long quotation from the book appears. Edition, chapter list and authorship are checked against the publisher in step 1.
- **Not a repeat of film 46:** that film ran experiments on the viewer inside a paper pop-up book. This one follows one couple through one job.

## Non-goals and failures to avoid

- Existing films are not changed.
- No film becomes a slideshow, a lecture with decoration, or a copy of a look used before. *Letter to Ren An* already has the handscroll, *The Fly in the Bottle* the inked cartoon and *You, in Sixteen Chapters* the paper book.
- No legend is told as fact. Contested claims are named as contested in the narration and in `CREDITS.md`.
- No joke at the expense of victims, patients or cultures.

## Approaches considered

| Approach | Trade-off | Recommendation |
|---|---|---|
| A · One shared engine and look for all of them | Fastest and cheapest, but the films look alike, which goes against the creative direction | No |
| B · One film at a time, each with its own look; common plumbing (speech, captions, export, checks) adapted from the last two films | Each film is distinct and finished before the next starts; an interruption costs part of one film | **Chosen by the user** |
| C · All of them in parallel, stage by stage | Scripts could be compared early, but a limit leaves many unfinished films, and renders compete for one computer | No |

## Constraints

- The build computer has an AMD graphics card and no NVIDIA one, so speech runs on the processor and local AI video generation is not practical. All pictures are drawn, simulated or taken from archives.
- Every tool in this plan is free. Any cost needs the user's approval first.
- 1920×1080 at 30 fps, both covers and one compressed video, `<film>.mp4`. The user does not need a full-quality master, so none is rendered or kept.
- The last two films took 2.8 GB and 5.8 GB of disk each. Allow about 40 GB for the batch.
- The repository is public: no media, credentials, local paths or personal details in Git.

## How each film is made

1. **Research:** facts with sources; list what is contested.
2. **Script:** English and Chinese, in captions; jokes adapted to work in both.
3. **Look:** one finished test shot, before the rest is drawn.
4. **Voice:** speech and word times.
5. **Picture:** every shot, checked on contact sheets.
6. **Sound:** score, effects, mix.
7. **Export:** covers, one compressed video, subtitle files.
8. **Checks:** decode, motion, sound, captions, and a transcript of the mix against the script.
9. **Papers:** README with its goal, `CREDITS.md`, build and cleanup scripts, the row and summary in the root README, `npm run check`.
10. **Commit** locally. Nothing is pushed unless the user asks.

## Continuing after a limit

- After each step, update the progress table and commit, so that the next session knows where to start.
- A session continues the first film that is not finished, at the first step that is not done, after checking what is really in the film's folder and in Git.
- Only one session works on the batch at a time. The working session rewrites `test/batch-heartbeat.txt` (ignored by Git) at least at every step and every long render. If that file changed less than 90 minutes ago and another session wrote it, stop.
- If a step fails twice for the same reason, write down why under the table, and leave the decision to the user.
- When all seven are finished, remove the scheduled task that restarts the work.

## Progress

The November news film took number 52 while this batch was in work, so *A Very Fast Idiot* is film 53 in the README and *Some Assembly Required* film 54.

| No. | Film | Last finished step | Status |
|---|---|---|---|
| 47 | A Very Small Cut | all | Finished |
| 48 | Dragon Bones | all | Finished |
| 49 | This Sentence Has No Proof | all | Finished |
| 50 | The Empty Chairs | all | Finished |
| 51 | The Stone at the Bottom of the Sea | all | Finished |
| 52 | A Very Fast Idiot | all | Finished |
| 53 | Some Assembly Required | none | Not started |

## Decided by the user

- The topics, including the book for film 53.
- One compressed video for each film, without a master.
- The work may take a lot of time and usage, and should go on after limits reset.

## My calls, open to correction

- The order, titles, lengths, looks and running jokes.
- English narration for *Dragon Bones* too, following the default for educational films.
- Exact wording, shot lists, music and typefaces are settled while making each film.
- Facts in this plan come from general knowledge. Each is checked against sources in step 1, and the story changes if a fact does not hold up.
