# Design

A film should look as if somebody decided every part of it. This page says how to get there. It is for new films; finished ones stay as they are.

Uio has named two references. Borrow their discipline and not their look: each film still needs an idea of its own, and no two films should look like relatives.

- **Apple's product pages**, for clarity: a quiet stage, one subject, colour that lies in the subject.
- **[Introducing OpenAI Voyager](https://www.youtube.com/watch?v=k6k-l4MAPCg)** (78 seconds, December 2026), for motion: one visual device carries the whole film. Every subject begins as a coloured line drawing on white and turns into the real thing, which is also what the film says: ideas become real.

## What the first 93 films show

Six stills from each of them, side by side and measured, show the same few habits:

| Habit | How common |
| --- | --- |
| A dark, empty background, whatever the subject | 61 films, and 39 of the first 48 |
| Its replacement, beige paper | 11 films, most of them later ones |
| The subject fills less than a third of the picture | 39 films |
| Its weight lies within 5 percent of the middle | 40 of the 67 films with a clear background |
| White English over gold Chinese | at least 48 films, because the subtitle guidance asked for it |

None of these is wrong in itself. They look ordinary because nobody chose them: they are what comes out when the design is left to habit.

The films that look designed, such as *One Light-Day*, *How to Boil an Egg*, *What Did You Say?*, *Eleven Kilometres Down*, *The Goat Is Late*, *Tea, or Cha?* and *Lost Property*, have something else in common. Each is **one material under one light**, and the subject is large and often cut off by the edge. The colours come from the material and the light, so they belong together without effort.

## Decide before building

Write a design brief of half a page before any scene code, and keep it in the film's `README.md` or design document.

1. **The idea in one sentence,** as something one can see. "The falling apple and the Moon are lit by the same Sun", not "gravity explained elegantly". Say also which device carries it through the film: something that happens again and again, a little differently each time, and shows the message without words.
2. **The material and the light.** What is this world made of, and where does its light come from? A film without a material needs an equally strong rule, such as one green beam on a dark tube.
3. **The palette,** taken from that material and light, from a painting, or from a photograph of the subject. Not from a list of pleasant colours.
4. **The type,** and why it belongs to this subject.
5. **The rule of composition,** for example "always seen from table height" or "the horizon never moves".
6. **Two things this film will not do.** Look at the last ten films first, and rule out their backgrounds, palettes and media.

Then make three stills that differ in idea and not only in colour. Keep the best, and draw five more scenes of the film in it: the opening, the busiest, the quietest, one with a diagram and the ending. Changing six stills is cheap, and changing a finished film isn't.

Send the six stills to Uio with one line on the idea, and carry on without waiting for an answer. Do the script, the voice and the sound first, because they don't depend on the look. If Uio replies, adapt the design before going further, and look for a reply once more before the long render.

## Colour

- **Quiet stage, strong subject.** One hue for the stage, one ink for type, one accent. The accent means something: whatever has it belongs together. Strong colour covers 1 to 17 percent of a card on Apple's page and never more than 12 percent of a frame in the Voyager film.
- **Modern colour is the default.** Uio prefers it to period colour, such as the four muted poster inks of *This Sentence Has No Proof*. A historical subject can show its time through objects, type and light, and doesn't need the faded palette of its century. Use a period palette only when the brief asks for one.
- **Dark is a choice.** Use it for night, space, the deep sea, a cinema or grief, and not because things glow nicely on it. The same goes for beige paper.
- **Plan colour over time.** One hue for each chapter on the same quiet ground is a simple way: the change of colour announces the change of subject. Put one still of every scene in a row. The row should have a shape: calm stretches, one or two moments of full colour, and a reason for each change.
- Shadows and greys take a little of the stage's hue. Pure black, pure white and pure grey look unlit.
- Plan about twelve colours, named in one place in the code. Natural colours such as skin and wood come on top.

Starting points for a plain stage, to be tinted for the film:

| Stage | Top | Bottom | Ink |
| --- | --- | --- | --- |
| Pale | `#e1e0e5` | `#f3f3f6` | `#1d1d1f` |
| Sky | `#b7dfef` | `#e6f3f7` | `#1d1d1f` |
| Night | `#08080a` | `#333335` | `#f5f5f7` |

## Composition

- Give each picture one subject. Let it fill at least a third of the frame, or make the emptiness round it the point.
- Vary the distance as a film does: wide, middle, close, and very close. Let things run out of the frame. A row of whole objects seen straight on looks like a diagram of a scene.
- Put weight off the centre and balance it with space or type. Keep the exact middle for moments that are about symmetry.
- Make depth: something near, the subject, something far, with different sharpness, size or light.
- Show one step at a time instead of a row of steps with one lit up. Leave out frames round frames, imitation windows, progress lines and badges that repeat what is known.

## Motion and transitions

- **A transition says something.** Carry a shape, a line or a position across the change. In the Voyager film the camera flies through the hole of a ring and is in a canyon, and the edge of a road becomes the edge of a chip. Use a plain cut or fade for the rest, and no wipes or slides for decoration.
- **Change one thing at a time.** While a drawing becomes real, the object keeps its place and pose, and the change sweeps across it.
- **Jump in scale:** the whole object, then so close that it is almost abstract, then whole again.
- **Let calm and movement take turns.** Begin with something simple, and end on a still, nearly empty picture. A film that teaches needs longer calm stretches than an advertisement: nothing should move beside an explanation unless it explains.
- **Something is always alive,** even in the calm: light, a slow approach of the camera, breath.

## Pictures that carry a documentary

Uio's review of *The Flower Calendar*: some generated pictures stayed too long during the narration, some weren't good enough, and the content was sparse and not systematic.

- **Change the picture with the thought.** About every 4 to 6 seconds is a good average. Hold one longer than 8 seconds only when something happens in it, or when the voice leads the eye through it. A slow zoom is not an event. Measure it on the finished timeline: dissolves and new framings of the same picture don't count as new pictures.
- **Show the real thing where it exists.** Use photographs, footage, documents and scans for real plants, people, places and objects. Generate a picture only for what nobody could photograph, look at it at full size, and throw it away if it isn't as good as the real pictures beside it.
- **Cover the subject in an order.** When a film introduces a whole subject, write the list of what it must cover before the script, give it an order that the viewer can follow, and check the finished narration against the list.

## Type and on-screen elements

- One family for everything that is read, and at most one display face. [Inter](https://fonts.google.com/specimen/Inter) with Noto Sans SC is a good plain choice. Apple's San Francisco is licensed for work on Apple's own platforms only.
- Four sizes at 1080p: about 170 px for the one number or word that matters, 76 for a heading, 40 for text and captions, 28 for labels. Nothing that should be read is smaller.
- Make differences with size and weight before colour. Secondary text is the same ink at 70 to 80 percent.
- Few words at once, about ten at most besides the captions, and always in the same one or two places. They arrive with the voice.
- Where possible let words live in the world of the film: pressed into the sand, painted on the vase, engraved in the metal.
- Three line widths and two corner sizes. One soft shadow, on the subject.
- Choose caption colours from the film's palette. See the [subtitle guidance](subtitles.md).

## People and animals

Draw them as carefully as the rest, or leave them out. A peg with a round head and dot eyes, seen from the front, is the most common weak spot in these films. A shadow, a hand, a silhouette in profile, an empty chair or a voice often says more. If a character is needed, design one well and spend the time there: posture, weight, profile and one feature that carries the feeling.

## Before the long render

Look at a sheet with a still of every scene, small, and answer honestly:

- Can you name the subject of each still at once?
- With the captions covered, could this only be a film about this subject?
- Next to the last ten films, does it look like none of them?
- In grey, does the subject still stand out?
- Is there one still that somebody would hang on a wall?
- Could a viewer say what the film's one device is, and what it means?
- Which still is the weakest? Improve or cut it, then ask again.

Then measure:

- Contrast of type against its background: at least 4.5 to 1, or 3 to 1 for type of 40 px and more.
- Lines that run through type, cables and arrows that miss their ends, labels on busy ground.
- Colours, typefaces, text sizes, line widths and corner sizes in the code. *Testing, One, Two* had 183, 14, 10, 26 and 20, and looked busier than its scenes were.
