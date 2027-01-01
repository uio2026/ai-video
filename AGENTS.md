# Film production rules

These rules apply to all coding agents working in this repository. Follow the user's current brief and preserve security, licensing, verification and Git requirements.

The [root README](README.md#the-films) lists every film. Before rebuilding or editing one, read the `## Goal` section of its `README.md`, and keep the film true to that goal, narration and subtitle language.

## Purpose

This project explores how well AI models can make videos. Each film is one answer, so use the full ability of your model and tools, and say honestly what the film was made from. Don't save tokens or working time at the cost of design or content: a better film is worth the extra work. Paid services still need authorization.

A film may be made with code alone, but doesn't have to be. Any input is welcome, including pictures, archive film, rare film material, recordings and images or video from AI models. Follow the brief when it asks for code only or names a source.

The collection is a showcase and not a ranking. Don't score the films or claim that one model is better than another.

## What to make

The films have two purposes:

- **Knowledge:** expand what viewers know and deepen their understanding of it.
- **Self-improvement:** help viewers get better at something that matters in their lives.

Practical subjects from daily life are welcome when they are hard to do well. Don't recommend subjects that are too simple to need a film, such as how to boil an egg. This guides the ideas you recommend. Uio can ask for any other film.

Judge every film by three standards:

- **Content** comes first. It is accurate, goes deep enough to teach something, and is worth the viewer's time.
- **Design** makes the content clear and beautiful, in picture, type, motion and sound.
- **Creativity** gives the film an idea of its own, which helps the viewer to understand and remember.

## Creative direction

Choose the narrative structure and visual language that best serve each film. Prioritize storytelling, originality, natural movement, sound and emotional impact.

Design is decided before the scenes are built. For every new film follow the [design guidance](docs/production/design.md): write a short design brief with the material, the light, the palette and what the film will not do, look at the last ten films so as not to repeat them, and draw six stills. Send them to Uio and carry on without waiting; adapt the design if Uio replies.

Make films engaging and give them a sense of humor. Open with a hook, such as a question, a surprise or a problem, and keep the viewer curious with changes of pace, concrete examples and payoffs. Let the humor grow out of the subject: wry narration, a visual gag, comic timing or a running joke that returns at the end. Keep facts accurate and explanations clear, and never joke at the expense of victims or of people's cultures and beliefs. In grave or solemn films, use humor sparingly or leave it out. When a film has captions in two languages, adapt a joke so that it works in both instead of translating it word for word.

Prefer a title that tells people what the film is about. Somebody who sees only the title, in any of its languages, should be able to guess the subject. Name the subject in the title, or add a short second part that does. Wit is welcome beside the subject, not in its place. *How to Boil an Egg*, *Every Map Is Lying* and *Twelve Days in France* say enough. *A Hundred Thousand Sheep* (on the decipherment of Linear B) and *The Dark Layer* (on Catherine the Great) don't. Check the working title of a planned film against this before production starts. Finished films keep their titles.

Use any tool or technique that suits the film's theme or gives a better result: live footage, 2D or 3D animation, simulation, shaders, compositing, image, video or music generation, code or editing software. Choose them afresh for each film and combine them freely. Learn or install a new one when it serves the film better, and reuse earlier techniques only when they are still the best fit.

The open-source tools below are options for new films, not requirements. Choose the tools for each film by its goal and content, whether or not they are on this list. Leave finished films as they are unless asked to migrate them. Record the licences of any model weights in the film's `CREDITS.md`.

- **Explainer animation:** Manim, Motion Canvas
- **Shaders:** ModernGL, glslViewer
- **Stylized 3D:** Blender with Grease Pencil, Goo Engine or Malt
- **AI video:** ComfyUI with Wan or ControlNet
- **Text-to-speech, as alternatives to edge-tts:** Kokoro, CosyVoice, Chatterbox
- **Subtitle alignment:** WhisperX, stable-ts
- **Frame interpolation and upscaling:** RIFE, Real-ESRGAN

Fetch any resource that improves the film: footage, photographs, artwork, music, sound effects, 3D models, maps, datasets, fonts, references and research. Search widely, choose the strongest material and download the highest quality available. Sources are not limited to public-domain or Creative Commons collections. Record the source and terms of each item, and tell the user before delivery about any whose terms may limit publishing the film. Rare or old film is not automatically free to use, so check who holds the rights to it.

## Public repository

- Everything committed may become public. Keep credentials, tokens, passwords and personal information such as emails, local paths and account details out of Git.
- Code follows [MIT](LICENSE). Films, covers, scripts, subtitles and music follow [CC BY-NC 4.0](LICENSE-CONTENT.md). Preserve third-party terms.
- Commit only shareable original work and material licensed for redistribution. Record third-party sources and licences in the film's `CREDITS.md`.
- Keep media binaries, covers and build output outside Git. Preserve unique assets separately and document how to obtain them, including names and locations. Share them only as permitted.
- Use the tools that give the best result, free or paid. Document paid dependencies and access requirements in the film README. Obtain authorization before incurring costs.

## Delivering a film

- Films are kept by month. Make a new `<topic>-video` folder inside the folder of the month in which work on the film starts, such as `2027-01/<topic>-video`, and create the month folder with its first film. A film stays in its month when it is finished or changed later. Default to 1920×1080. Choose 4K or higher when requested or when the visual benefit justifies the production cost. Adapt dimensions and framing to the intended format.
- Everything a film delivers goes in its `out/` folder: the video, the covers and, in `out/subtitles/`, every subtitle file. Another edition of the same film keeps its covers in a folder of its own, such as `out/zh/`.
- Deliver four covers as high-quality 4:4:4 JPEGs in `out/`: `cover.jpg` (16:9, 1920×1080), `cover-vertical.jpg` (9:16, 1080×1920), `cover-4x3.jpg` (4:3, 1440×1080) and `cover-3x4.jpg` (3:4, 1080×1440). Compose each one for its shape. For cover encoding and inspection, see [export and cover guidance](docs/production/export-and-covers.md).
- Verify the final export for visual defects, motion, sound, synchronization and technical correctness as applicable. Use direct video or audio review where appropriate. Inspect individual frames or use technical probes when precise checks help.
- Deliver one compressed video, `<film>.mp4`, ready for sharing and uploading. Encode it directly at delivery quality and check it as described in the [export guidance](docs/production/export-and-covers.md#the-video-file). Do not render or keep a separate full-quality master unless the user asks for one. Finished films keep the files they have.
- Provide reproducible build and cleanup scripts for Windows (`.ps1`) and macOS/Linux (`.sh`) where supported. Protect original assets during cleanup. In the film README introduce the film, state its purpose in a `## Goal` section with `- **Narration:**` and `- **Subtitles:**` lines (language, voice and how the voice was chosen), an `- **Input:**` line and an `- **Origin:**` line, list prerequisites and supported platforms, and explain how to reproduce the export, including manual steps and a one-command build where practical.
- Add the film to the table in the root README with the next sequence number and a category, reusing an existing category where one fits, and add a short summary there. Fill in its Input with the words explained under [By model](README.md#by-model): `Code only`, or `Code + ` and what else was used. For its Origin write `Requested` when Uio asked for the film and named its subject, theme or kind, or `Recommended` when an AI model came up with the idea and Uio chose or approved it. The Input and Origin lines in the film README start with the same words and may add details in brackets. When the film is finished, update the By model table; the check prints the right row. For its status use `Not started` for planned work, `In progress` during production and `Finished` after building and checking the rendered film.
- Run `npm run check` (or `node tools/check-repo.mjs`) before committing. It checks the film table, the month folders, the inputs and origins, the By model table, that each film has its README with a goal, credits, build and cleanup scripts and summary, the npm workspaces, the local covers' size and 4:4:4 chroma, that covers and subtitles are in `out/` and `out/subtitles/`, that new films don't respell the name Uio with an E, and that no media, local paths or e-mail addresses are tracked. Add `--covers` to fail on missing covers.

## Language, narration and credits

- Use the requested language for narration, captions, on-screen text, covers and closing lines. For languages the user may not read, include a side-by-side English and Chinese script in `translation.md`.
- For educational films default to natural English narration and bilingual English-Chinese subtitles. Unless the brief names a voice, pick a male or female narrator at random for each new film, for example with a coin-flip command, and keep that voice on rebuilds. Use text-to-speech and subtitles when they aid understanding. For other films choose speech, sound effects, music and silence to suit the brief.
- When producing or changing captions, follow the [subtitle guidance](docs/production/subtitles.md). Keep them readable, synchronized and clear of essential details. Verify font coverage for all displayed languages.
- Choose a closing that suits the film. The optional spoken or visual credit is "This video was created by Uio and <tool>. Thanks for watching!" Substitute the tool name and translate when appropriate. Subtitle it when spoken in a captioned film.
- Say the name Uio as three English letters, U, I, O ("you, eye, oh"), in every language. Never leave the plain word to a voice, and never respell the I as "ee", which turns it into an E. In English write `U-I-O` for Qwen3-TTS and `[Uio](/jˈu ˈI ˈO/)` for Kokoro, and try out a spelling for any other voice or language. Keep "Uio" in the captions. Listen to the finished credit, also with Whisper: it writes "UIO" when the name is right and "UEO" when it is wrong.

## Git

Work on the user's personal branch. Commit completed changes locally and leave staging clean. Push only when explicitly requested. For an authorized push, merge into main locally, then run `git push origin main`. Keep other branches local.
