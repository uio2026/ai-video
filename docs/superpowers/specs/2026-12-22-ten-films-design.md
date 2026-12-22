# Design: ten films

Date: 2026-12-22. Status: **go-ahead given by the user on 2026-12-22**, before this document was written: "when the plan is complete. make the video from first to the last". The titles, stories and looks below are proposals that the user can still change at any time.

This is the single plan for the batch. It says what each film is for, how it should look and sound, and how far the work has come. Any session can continue from the [progress table](#progress).

## Intent

Ten films for curious general viewers. The user chose the topics on 2026-12-22 from a list of twelve and left out the First Emperor and Li Bai and Du Fu. Each film should open with a hook, be funny where the subject allows, be accurate, and look unlike the others in the batch and unlike the 54 films before them.

## The films, in production order

| Order | Film | Topic | Folder | Category | Length | Narrator |
|---|---|---|---|---|---|---|
| 1 | **The Cloud Shepherd** · 牧云人 | wordless short | `cloud-shepherd-video` | Animated short | ~2 min | none |
| 2 | **The Slowest Crash** · 最慢的车祸 | plate tectonics | `moving-earth-video` | Science | ~10 min | female |
| 3 | **Everyone Is Listening** · 隔墙有耳 | cryptography | `secret-codes-video` | Mathematics | ~11 min | male |
| 4 | **Who Is Dreaming?** · 谁在做梦 | Zhuangzi | `zhuangzi-video` | Literature & myth | ~10 min | female, Mandarin |
| 5 | **The Room with No Windows** · 没有窗的房间 | the brain | `brain-video` | Science | ~11 min | female |
| 6 | **Point Five Oh Six** · 点五零六 | chaos | `chaos-video` | Mathematics | ~9 min | female |
| 7 | **Punchline First** · 包袱先到 | the internet | `internet-video` | Science | ~10 min | male |
| 8 | **Two Metres of Wool** · 两米毛线 | DNA | `dna-video` | Science | ~10 min | male |
| 9 | **Nobody Asked the Cat** · 没人问过那只猫 | quantum mechanics | `quantum-video` | Science | ~14 min | male |
| 10 | **The Applause** · 掌声 | Beethoven's Ninth | `ninth-video` | Art & music | ~12 min | female |

About 99 minutes in total. Titles and lengths are working values. The shortest film goes first, because it also tests continuing after a usage limit. The two longest and hardest go last.

A film takes the next free number in the root README when it is finished. December's Hacker News film may take one of the numbers in between, so this plan does not fix them.

Films 2–10 have English-Chinese subtitles, burned in and as `.srt` files. Eight have English narration and *Who Is Dreaming?* has Mandarin. The narrators were picked by coin flip on 2026-12-22 and stay fixed on rebuilds. Films with the same kind of narrator should not all use the same voice.

### 1 · The Cloud Shepherd

- **Goal:** the viewer feels fond of a cloud, misses it, and is glad.
- **Hook:** at dawn a small figure with a crook counts a flock that turns out to be clouds.
- **Story:** the herder walks the flock along a mountain ridge. The smallest cloud is curious, strays into a dry valley and finds one drooping flower. It rains on it until nothing of the cloud is left. The herder searches, finds only a puddle and a flower standing straight, and sits down beside them. In the morning the sun warms the puddle, and a wisp of mist rises.
- **Running joke:** the count. The herder keeps recounting because one cloud will not stay in line. At the end the count is one too many.
- **Look:** real volumes of cloud in low sun, lit and shaded by a ray-marching shader, over simple mountains. The clouds act with their whole shape: no faces.
- **Sound:** wind, bells and a small original tune for a flute, with one bell for each cloud. The smallest bell goes missing with its owner.
- **Language:** no narration, no subtitles; a title and a closing credit only.

### 2 · The Slowest Crash

- **Goal:** the viewer can explain why there are mountains, earthquakes and matching coastlines, and how anybody found out.
- **Hook:** the top of Mount Everest is limestone with pieces of sea creatures in it. Somebody owes us an explanation.
- **Story:** the coastlines that fit; Wegener's evidence and the missing engine; Marie Tharp draws a rift that her colleague calls "girl talk"; the striped sea floor; new floor made at ridges and old floor sunk at trenches; India's long run into Asia; earthquakes and volcanoes along the edges; where the continents may go next.
- **Running joke:** the crash between India and Asia is written up as a traffic accident by an insurer. The form asks "Is the vehicle still moving?" It is.
- **Look:** modelling clay on a turntable, with thumbprints, cut open with a wire to show the layers. Continents move by a published reconstruction (EarthByte, CC BY 4.0 on Zenodo; check the file that is used).
- **Sound:** a slow, heavy tango for two partners who cannot let go; rock and clay as percussion.
- **Care:** Wegener's death in Greenland is told in one plain sentence. Earthquakes are never the joke. Convection alone is not given as the engine: the pull of sinking plates matters most. Future maps are marked as guesses.

### 3 · Everyone Is Listening

- **Goal:** the viewer understands how two strangers can agree on a secret in public, and that this protects their messages every day.
- **Hook:** two people who have never met agree on a secret in a crowded train carriage. Everybody hears every word. Nobody else learns the secret.
- **Story:** shifting letters and how counting letters breaks it (al-Kindi); the perfect cipher and its impossible luggage; machines and the key problem; mixing paint; the same trick with real numbers, worked through on screen; secret inventors at GCHQ and public ones at Stanford; padlocks that anyone can close; how you know who you are talking to; what a quantum computer would break and what is replacing it.
- **Running joke:** Eve, a professional eavesdropper with superb hearing and no luck, who writes everything down.
- **Look:** a stop-motion spy film on a night train, played by padlocks, suitcases and paint tins, animated on twos.
- **Sound:** spy jazz with a walking bass; the locks click in time.
- **Care:** the film says where the paint picture stops being true. Every number on screen is really computed.

### 4 · Who Is Dreaming?

- **Goal:** the viewer meets Zhuangzi as a storyteller, knows five or six of his stories and leaves with a question instead of a doctrine.
- **Hook:** a man dreams that he is a butterfly. He wakes up. Now there are two possibilities.
- **Story:** the great fish that becomes a bird; Cook Ding's knife, still sharp after nineteen years; the useless tree that nobody cuts down; the happy fish and Huizi's objection; the turtle that prefers the mud; the drumming after his wife's death; Huizi's grave, where he has nobody left to argue with; the butterfly again.
- **Running joke:** Huizi, the logician and friend, wins every argument and misses every point. It stops being a joke at his grave.
- **Look:** living ink wash in the spirit of the Shanghai studio's films: wet ink on pale paper, few lines, much empty space, and one colour, which belongs to the butterfly.
- **Sound:** qin, xiao, water and long silences.
- **Language:** Mandarin narration. Classical lines are quoted exactly, with a modern Chinese and an English rendering in `translation.md`. Translations are our own.
- **Care:** the film says that the book has several authors and that little is known about the man.

### 5 · The Room with No Windows

- **Goal:** the viewer notices that seeing is the brain's best guess, and has caught their own brain guessing.
- **Hook:** your brain has never seen light. It sits in the dark, and all it ever gets are ticks.
- **Story:** a detective in a sealed office receives ticks through pipes and must say what is outside. Neurons and signals; the map in the visual cortex; the hole in each eye and how it is papered over; filling in, motion and colour, each tried on the viewer; prediction; memory as a rewritten file; what brain injuries have taught us; what nobody knows yet about consciousness.
- **Running joke:** the detective is always certain.
- **Look:** black-and-white film noir with hard light and smoke. The payoff: after a colour after-image, a black-and-white picture appears in colour, and the film then admits that there was none.
- **Sound:** a slow muted trumpet, and ticking that turns out to be the signal.
- **Care:** no flashing or flicker. Experiments differ from those in *You, in Sixteen Chapters*. Patients are named only as published and never joked about. No "ten percent" and no left-brain and right-brain myths. An illusion does not work on everybody, and the film says so.

### 6 · Point Five Oh Six

- **Goal:** the viewer knows the difference between random and unpredictable, and why forecasts fade after some days.
- **Hook:** in 1961 Edward Lorenz typed .506 instead of .506127 and went for a coffee. When he came back, the weather was a different weather.
- **Story:** the clockwork universe; the coffee; the work of Margaret Hamilton and Ellen Fetter on the machine; two pendulums that begin alike; doubling errors; the butterfly-shaped curve; a simple rule that goes from order to chaos and has order hidden in it; why climate can be predicted when weather cannot; many forecasts at once.
- **Running joke:** the cup of coffee. Every time somebody fetches one, the world has changed.
- **Look:** a pen plotter draws the whole film on striped computer paper in real ink, and its pen hardly ever leaves the page. All curves are really computed.
- **Sound:** two pianos play the same piece from starting values that differ by .000127. They separate by the real equations.
- **Care:** a butterfly does not "cause" a storm. Limits of forecasting are given as ranges with sources.

### 7 · Punchline First

- **Goal:** the viewer can say what happens to a message between two phones, and why the network survives broken parts.
- **Hook:** the narrator tells a joke, and the punchline arrives first. That is not a mistake; it is how the internet works.
- **Story:** the message is cut into packets with an address; from the flat to the exchange; asking for directions (names and numbers); routers that know only the next step; a cable on the sea floor about as thick as a garden hose; packets lost and sent again; the first message of 1969, which got as far as "lo"; the traffic jam of 1986 and the politeness that cured it; the other phone, in the next room.
- **Running joke:** the joke from the opening is delivered in pieces through the film, in the wrong order, and is complete only at the end. In Chinese 包袱 means both a bundle and a punchline, so the title works in both languages.
- **Look:** one endless sideways shot through a cutaway world in gouache: flat, stairwell, street, exchange, beach, ocean floor and back.
- **Sound:** a travelling band whose bars also arrive out of order and are sorted by the end.
- **Care:** most local messages do not cross an ocean; the film says when and why one may.

### 8 · Two Metres of Wool

- **Goal:** the viewer understands what DNA is, how a cell reads it, and what a gene does not decide.
- **Hook:** nearly every cell in your body holds about two metres of knitting instructions. Nobody knows what much of it is for.
- **Story:** four stitches; the copy that proofreads itself; reading a pattern into a protein, three stitches at a time; how one pattern makes a nerve and a toenail; a dropped stitch; Franklin, Gosling, Wilkins, Watson and Crick; what we share with a banana, said correctly; the disputed share that does something, from about 8 to 80 percent by definition; editing; why you are not your pattern.
- **Running joke:** one small misprint in the pattern gives a jumper a third sleeve, and somebody down the line finds it useful.
- **Look:** everything is knitted: cells, helix, people and type, with real stitch geometry.
- **Sound:** needles as the rhythm section, a warm small string band.
- **Care:** genetic illness is told without jokes. No genetic determinism and no races as biology. Franklin's part is told as the record shows it.

### 9 · Nobody Asked the Cat

- **Goal:** the viewer knows what is strange about quantum mechanics and what is merely badly explained, and can follow why Bell's test rules out the comfortable answer.
- **Hook:** it is the best-tested theory we have. In a survey of more than 1,100 researchers in 2025, the most popular account of what it means got 36 percent.
- **Story:** light in lumps; the wave that says where a thing may be found; what measuring does; uncertainty without mysticism; the cat, which was meant as a complaint; two partners in separate rooms who win a game more often than any plan allows (75 against about 85 percent), played out on screen; what this does not permit (no message faster than light); the interpretations, evenly told; where the theory works every day, from chips to scanners.
- **Running joke:** the cat has an opinion and nobody asks for it. In the end somebody does.
- **Look:** wet watercolour. A wave is wet paint that spreads by the real Schrödinger equation; a measurement is the moment when it dries as a dot.
- **Sound:** an original score for bowed glass and strings in which notes blur until they are heard.
- **Care:** *How the World Works* already shows the double slit, so it stays short here. No claim that consciousness causes anything. The survey's figures are checked in *Nature* itself.

### 10 · The Applause

- **Goal:** the viewer hears the Ninth with new ears, and knows what to listen for in all four movements.
- **Hook:** Vienna, 7 May 1824. The hall is roaring, and the composer stands with his back to it, turning pages. A singer has to turn him round.
- **Story:** a composer who hears less each year; the conversation books, in which visitors wrote and he answered aloud, so that we can read only half of every talk; Schiller's poem and thirty years of wanting to set it; the first movement out of nothing; the scherzo and its drum; the slow movement; the finale, which rejects the other three and then finds a tune that anyone can sing; the evening itself; what people have since used the tune for, good and bad.
- **Running joke:** half-conversations: we read the visitor's side and have to guess what he shouted back.
- **Look:** drawn and scratched straight onto film: colour and light that follow the real notes of the score. When he cannot hear, the sound goes and the picture goes on.
- **Sound:** the music itself. The Commons recording by Horenstein is from 1956 and probably still protected in the United States, so it is not used. Two sets from 1923, under Bruno Seidler-Winkler and Albert Coates, are at the Internet Archive; the first research step confirms their status and that of the transfers. Their dim old sound suits the story. Passages that need clarity are played by our own synthesized orchestra from the score. If neither works well enough, that is a question for the user.
- **Care:** witnesses differ on whether he was turned round after the scherzo or at the end; the film says so. Entries that Anton Schindler forged are not used as evidence.

## Non-goals and failures to avoid

- Existing films are not changed.
- No film becomes a slideshow, a lecture with decoration, or a copy of a look used before. Taken looks include the pop-up book, the inked cartoon, the flat poster, the candlelit table, the engraved banknote, the model city, the instruction sheet, the relief map and the points of light.
- No legend is told as fact. Contested claims are named as contested in the narration and in `CREDITS.md`.
- No joke at the expense of victims, patients or cultures.

## Approaches considered

| Approach | Trade-off | Choice |
|---|---|---|
| A · One shared engine and look | Fastest, but the films look alike | No |
| B · One film at a time, each with its own look; common plumbing (speech, captions, export, checks) adapted from the last batch | Each film is finished before the next starts, and an interruption costs part of one film | **Yes: the user chose it for the last batch, and asked for "first to the last"** |
| C · All in parallel, stage by stage | A limit leaves ten unfinished films, and renders compete for one computer | No |

## Constraints

- The build computer has an AMD graphics card and no NVIDIA one, so speech runs on the processor and local AI video generation is not practical. Pictures are drawn, simulated or taken from archives.
- Every tool in this plan is free. Any cost needs the user's approval first.
- 1920×1080 at 30 fps, both covers and one compressed video, `<film>.mp4`, without a master.
- The films of the last batch took about 0.7 to 1.5 GB of disk each. Allow 20 GB; 258 GB were free on 2026-12-22.
- ShareAlike material can clash with the films' CC BY-NC licence. Prefer public domain and CC BY.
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

*The Cloud Shepherd* has no script, voice or captions; steps 2, 4 and the caption checks fall away, and a storyboard takes the script's place.

## Continuing after a limit

- After each step, update the progress table and commit, so that the next session knows where to start.
- A session continues the first film that is not finished, at the first step that is not done, after checking what is really in the film's folder and in Git.
- Only one session works on the batch at a time. The working session rewrites `test/batch-heartbeat.txt` (ignored by Git) at least at every step and every long render. If that file changed less than 90 minutes ago and another session wrote it, stop.
- If a step fails twice for the same reason, write down why under the table, and leave the decision to the user.

## Progress

| Order | Film | Last finished step | Status |
|---|---|---|---|
| 1 | The Cloud Shepherd | all | Finished (No. 55) |
| 2 | The Slowest Crash | all ([plan](../plans/2026-12-22-moving-earth-film.md)) | Finished (No. 56) |
| 3 | Everyone Is Listening | all | Finished (No. 57) |
| 4 | Who Is Dreaming? | all | Finished (No. 59) |
| 5 | The Room with No Windows | all | Finished (No. 58) |
| 6 | Point Five Oh Six | all | Finished (No. 61) |
| 7 | Punchline First | all | Finished (No. 60) |
| 8 | Two Metres of Wool | all | Finished (No. 62) |
| 9 | Nobody Asked the Cat | all | Finished (No. 63) |
| 10 | The Applause | all | Finished (No. 64) |

### How the films are being made

Notes for whoever continues.

- Film 7 has painted 2D (`gouache.py`), and film 8 turns the same kind of drawing into knitting (`knit.py`).
- Film 9 has watercolour with real waves (`wet.py`, `waves.py`), and film 10 has scratched film that follows the notes in a recording (`scratch.py`, `score.py`).
- Films 3, 5 and 6 share one engine, a list of solids that a shader ray-marches: `toybox.py` with `toys.glsl`. Copy the newest version and replace the characters. Film 2 has the clay table and globe, film 4 the ink.
- `film.py` has the same commands everywhere (`sheet`, `at`, `render`), `build.py` the steps, `verify.py` the checks. Keep film grain at .010 or below: more of it makes the file huge and fails the comparison with redrawn frames.
- Kokoro voices so far: 2 `bf_emma`, 3 `bm_george`, 5 `af_heart`, 6 `af_bella`, 7 `am_puck`. Planned: 8 `am_michael`, 9 `am_fenrir`, 10 `bf_isabella`. Film 4 uses edge-tts.
- A film gets its row and summary in the root README, and its commit, only after `verify.py` passes. Numbers follow the order in which films are finished; 55 to 64 are taken.

## Decided by the user

- The ten topics.
- To make the films from first to last as soon as this plan is complete.

## My calls, open to correction

- The order, titles, lengths, looks and running jokes.
- Mandarin narration for *Who Is Dreaming?*, as proposed with the list of topics.
- Exact wording, shot lists, music and typefaces are settled while making each film.

## Facts checked so far

Checked by web search on 2026-12-22, from search summaries. Everything else comes from general knowledge and is checked in step 1 of its film; the story changes if a fact does not hold up.

- Everest's summit limestone and its fossils: [Montana State University](https://montana.edu/everest/facts/summit-limestone.html), [IUGS Geoheritage](https://iugs-geoheritage.org/?p=3648)
- Plate reconstruction, CC BY 4.0: [Zenodo 11601026](https://zenodo.org/records/11601026); EarthByte's own page names CC BY-SA 4.0 for an earlier update, so use the Zenodo file
- Share of the genome that does something: [Rands and others, 2014](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC4109858/)
- Lorenz's rounding: [APS News](https://aps.org/publications/apsnews/200301/history.cfm); Hamilton and Fetter: [Quanta](https://www.quantamagazine.org/hidden-heroines-of-chaos-ellen-fetter-and-margaret-hamilton-20190520/)
- Public-key cryptography at GCHQ: [GCHQ on Malcolm Williamson](https://www.gchq.gov.uk/person/malcolm-williamson)
- The survey of physicists: [Scientific American](https://scientificamerican.com/article/physicists-divided-on-what-quantum-mechanics-says-about-reality)
- Submarine cables: [TeleGeography](https://blog.telegeography.com/2023-mythbusting-part-3), [Internet Society](https://www.internetsociety.org/resources/policybriefs/2025/enhancing-the-resilience-of-submarine-internet-infrastructure/)
- The premiere of the Ninth: [Wikipedia](https://en.wikipedia.org/wiki/Symphony_No._9_(Beethoven)); the 1923 recordings: [Shellackophile](https://shellackophile.blogspot.com/2015/08/beethovens-ninth-first-recording.html)
