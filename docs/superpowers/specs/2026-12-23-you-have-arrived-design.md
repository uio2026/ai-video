# Design: You Have Arrived · 您已到达

Date: 2026-12-23. Status: chosen by the maker. The user asked for a sci-fi animated short and left story, length, style and tools free, so nothing here is presented as a decision of theirs.

## Intent

The user's words: "create a sci-fi animated short film. You may draw inspiration from *Love, Death & Robots*, *Black Mirror*, *Rick and Morty*, or the creative concepts found in classic sci-fi short stories. You are not limited to using code alone."

- **Goal:** a complete short story in six to seven minutes, with people the viewer cares about, a premise that turns twice, and jokes that come back meaning something else.
- **Non-goals:** explaining real physics, lore, a franchise.
- **Anti-goals:** a tech demo with a voice-over; borrowed characters, plots, names or designs; cruelty for its own sake; a twist without a heart.

## The story

A teleporter doesn't move you. It reads you, builds you again at the other end, and a second lamp tidies up the one who is left. It takes a third of a second and nobody has ever complained.

Otis is going to the Moon for his daughter's eighth birthday. The booth says "You have arrived!", he leaps out with his arms open, and it is the same hall with the same potted plant. On the clerk's monitor he sees himself arrive. "Then who am I?" Maud looks it up. "You're the receipt."

| | Beat | Turn |
|---|---|---|
| 1 | Otis practises "Happy birthday" on a potted plant. Far behind him somebody is up a stepladder at booth seven | hook, and the plant that pays off in 5 |
| 2 | Same hall. "You're the receipt." Title | first turn |
| 3 | *How it works*, a cheerful company film | the dark joke |
| 4 | The form. Send me again? "He'd arrive. And you'd be here, with two forms." The party on the monitor has no sound. He reads the form and doesn't sign | |
| 5 | Maud gets up, in flip-flops: she was on her way to the seaside, 31 years ago. Her postcard says "Wish you were here". The staff are all receipts, one of them in a lobster costume. And the lamps don't fail: she takes them out. "Why me?" "You were practising." | second turn |
| 6 | Friday, Saturday, Sunday: Otis learns the job and the stepladder | |
| 7 | He comes back with a slice of cake that was much taller on the Moon. Mina reads everything. She read the terms, and cut a slice for the one who stayed. She had wished that he could be in two places at once. Next year it's his turn. "I'll take the ferry." "That takes three days." "It takes *me*." | the heart |
| 8 | A stranger bursts out of booth four. Otis puts the cake on top of the form | he does for her what nobody did for him |
| 9 | A year later: the lobster has the desk, Maud has the sea, and a small light climbs to the Moon. "You took ages." And he says what he practised | home |

**What it is about:** who pays for convenience, what people sign without reading, and taking turns. A child's idea of fairness beats a company's.

**Running jokes:** page forty-one; "didn't feel a thing"; the cake was taller; flip-flops; the lobster; "Wish you were here".

**Known relatives,** so that we stay clear of them: the philosophers' teletransporter; John Weldon's *To Be* (1990), an argument with an inventor; James Patrick Kelly's *Think Like a Dinosaur*, where the spare must be killed; *The Prestige*. Ours has no inventor, no execution and no duel. It is an office comedy about the spares.

## Approaches

| | Trade-off | Chosen |
|---|---|---|
| Inked comic-book 3D in our own renderer: flat colour, hard shadows, hatching, drawn faces on solid heads, poses held for two frames | the most drawn-looking and unlike the other 78 films; all modelling and acting written in code; quick to redo a shot | **Yes** |
| Blender with EEVEE | rich light; close to `cars-video`, 3 to 4 frames a second, slow to correct acting | no |
| Generated video | real texture; no steady characters or timing on this graphics card, and no exact comic beats | no |

## Form

- Dialogue, no narrator. English voices designed from written descriptions with Qwen3-TTS (Apache 2.0), so no real person's voice is copied. English and Chinese subtitles, burned in and as `.srt`.
- 1920 by 1080, 24 fps. Camera on ones, people on twos.
- One tune: hotel-lobby muzak from a tin speaker, picked up player by player by the staff. The booth's four-note chime never comes to rest until the last scene.
- Colours: teal night, coral booths, a mustard coat; amber staff room; pink and gold Moon; indigo sea.
- The Moon party has no sound until we are there.

## Left to the builder

Exact length, shot list, faces, music, and any line that plays badly once it is spoken.

## As built

7:04, 65 shots. The voices were recorded on the processor in full precision, which was six times faster than half precision here. The surprise that breaks off ("Surpri...") was spoken in full by every take, so the line became "Surprise!".
