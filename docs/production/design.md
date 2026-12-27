# Design

How a film's colours, type and on-screen elements work together. Uio's reference for this is Apple's product pages. Borrow their discipline, not their look: a film keeps its own idea, medium and period, and nothing here should make two films resemble each other.

A film whose medium has its own rules, such as a woodcut, embroidery or a comic, follows those rules. The limits on the number of colours, sizes and typefaces still help it.

## One subject

- Give each picture one subject, large, with room around it. Make everything else smaller, paler or absent.
- Show one step at a time instead of a row of steps with one lit up.
- Remove whatever a viewer wouldn't miss: frames round frames, imitation window buttons, badges that repeat what is known.

## Colour

**The stage is quiet and the subject carries the colour.** On the reference page strong colour covers 1 to 17 percent of a card and always lies inside the product.

- Use one hue for the stage, one ink for type, and one accent. The accent means something: whatever has it belongs together.
- Let the stage get a little lighter towards the bottom. These are starting points; tint them to suit the film.

| Stage | Top | Bottom | Ink |
| --- | --- | --- | --- |
| Pale | `#e1e0e5` | `#f3f3f6` | `#1d1d1f` |
| Tinted, here sky | `#b7dfef` | `#e6f3f7` | `#1d1d1f` |
| Night | `#010101` | `#333335` | `#f5f5f7` |

- Keep a picture full of strong colour for a moment that earns it, such as a title or a turning point. It works because the pictures round it are calm.
- Plan about twelve colours for a film, and name them in one place in the code. Skin, wood, metal and other natural colours come on top.

## Type

- Use one family for everything that is read, with at most one display face for titles. [Inter](https://fonts.google.com/specimen/Inter) and Noto Sans SC are free and go well together. Apple's San Francisco is licensed for work on Apple's own platforms only.
- Use four sizes at 1080p: about 170 px for the one number or word that matters, 76 for a heading, 40 for text and captions, 28 for labels. Nothing that should be read is smaller than 28.
- Make differences with size and weight before colour. Secondary text is the same ink at 70 to 80 percent.

## Shape and depth

- Three line widths (4, 6 and 10 px) and two corner sizes (24 and 46 px, or half the height for a pill).
- Depth comes from a soft gradient and one soft shadow, on the subject only.
- Draw people with as much care as everything else. Head and shoulders are better than a crude full figure.

## Layout and captions

- Keep a margin of 120 px at the sides, and line up text with it.
- Keep a chapter name small and in one corner. Show a status such as mono or stereo when it changes, then let it go.
- On a designed stage, set Chinese captions in the same ink as the English, a little lighter. On strong backgrounds such as orange, leave them at full strength. See the [subtitle guidance](subtitles.md).

## Before the long render

- Put a still of every scene on one sheet and look at it small. The subject of each should be obvious at once, and the row should look like one film.
- Look for lines that run through type, cables and arrows that miss their ends, and labels on busy ground.
- Measure the contrast of type against its background: at least 4.5 to 1, or 3 to 1 for type of 40 px and more.
- Count the colours, typefaces, text sizes, line widths and corner sizes in the code. *Testing, One, Two* had 183, 14, 10, 26 and 20, and looked busier than its scenes were.
