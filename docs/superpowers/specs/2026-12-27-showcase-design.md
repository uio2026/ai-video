# Design: the project as a showcase

Date: 2026-12-27. Status: approved by the user in conversation, with one later limit: **the finished films stay as they are**.

## Intent

The project was started to see how well AI models can make videos. The first films used only code. That was a starting point and not a rule, and later films may start from anything, including rare film material. The repository should say so and show at a glance what went into each film.

## Goals

- The front page opens with the question the project asks.
- The film table says what each film was made from.
- A short table shows what each model made, and from what.
- The shared rules state the purpose, and new films record their inputs.
- `npm run check` keeps the labels and the counts right.

## Not goals

- No change to a finished film or its folder, and nothing is built again.
- No ranking and no quality scores. The films have different subjects, lengths and briefs, and an AI that grades its own work proves little.

## Approaches

| Approach | Trade-off | Chosen |
|---|---|---|
| **Showcase**: label the films that exist | Shows what each model can do; can't say which is better | Yes |
| **Head-to-head**: one brief for several models, judged by people | Could compare models, but needs new films and judges | Possible later as a series |

For where the labels live: only in the front page's film table. Notes in 92 film folders would repeat them, and the user wants those folders left alone. A new film also states its input in its own `## Goal` section.

## The labels

`Code only`, or `Code + ` one or more of these, always in this order:

| Label | Means |
|---|---|
| pictures | artworks, photographs, scans, figures, satellite images, photographed textures and 3D models by others |
| footage | moving pictures by others, such as archive film, stock clips and films |
| recordings | music or sounds recorded by others |
| sampled instruments | a score written for the film, played with recorded notes of real instruments |
| generated images | images, still or moving, made for the film by an AI image or video model |

Not counted: synthetic voices, typefaces, and data such as coastlines, star catalogues and measurements. Reference material that was only looked at doesn't count either.

Each film was labelled from its `CREDITS.md` and its code. Calls made on the way:

- Sampled instruments are counted, because a recorded piano is not code.
- The ancient letterforms in *Dragon Bones* are drawings by others, so they count as pictures.
- *What Did You Say?* carries code for a sound font but never plays it, so it counts as code only.
- A picture taken from another film in this repository that was itself drawn by code is still code.

## Whose idea a film was

Added on 2026-12-27 at the user's request. The Origin column says `Requested` when the user asked for the film and named its subject, theme or kind, and `Recommended` when an AI model came up with the idea and the user chose or approved it.

The labels follow the user's own messages and the design notes. Recommended are the films chosen from lists that the AI proposed (47 to 51, 53, 55 to 64, 66 to 77 and 80 to 91) and *Daybreak* (24), for which the user told the AI to choose the theme. Films whose theme or kind the user named count as requested even where the AI wrote the story, such as *The Other Sky* ("exploration"), *Are You Awake?* ("discovery") and *You Have Arrived* (a science-fiction short).

## The check

`tools/check-repo.mjs` fails when a film's input is missing or not written as above, when the "By model" table doesn't match the film table, and when a film's origin is missing, and when a film from number 93 on has no `- **Input:**` or `- **Origin:**` line in its Goal section or the line differs from the film table.
