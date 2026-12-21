# Film production rules

These rules apply to all coding agents working in this repository. Follow the user's current brief and preserve security, licensing, verification and Git requirements.

## Creative direction

Choose the narrative structure and visual language that best serve each film. Prioritize storytelling, originality, natural movement, sound and emotional impact.

Use any tool or technique that suits the film's theme or gives a better result: live footage, 2D or 3D animation, simulation, shaders, compositing, image, video or music generation, code or editing software. Choose them afresh for each film and combine them freely. Learn or install a new one when it serves the film better, and reuse earlier techniques only when they are still the best fit.

Fetch any resource that improves the film: footage, photographs, artwork, music, sound effects, 3D models, maps, datasets, fonts, references and research. Search widely, choose the strongest material and download the highest quality available. Sources are not limited to public-domain or Creative Commons collections. Record the source and terms of each item, and tell the user before delivery about any whose terms may limit publishing the film.

## Public repository

- Everything committed may become public. Keep credentials, tokens, passwords and personal information such as emails, local paths and account details out of Git.
- Code follows [MIT](LICENSE). Films, covers, scripts, subtitles and music follow [CC BY-NC 4.0](LICENSE-CONTENT.md). Preserve third-party terms.
- Commit only shareable original work and material licensed for redistribution. Record third-party sources and licences in the film's `CREDITS.md`.
- Keep media binaries, covers and build output outside Git. Preserve unique assets separately and document how to obtain them, including names and locations. Share them only as permitted.
- Use the tools that give the best result, free or paid. Document paid dependencies and access requirements in the film README. Obtain authorization before incurring costs.

## Delivering a film

- Use a new `<topic>-video` folder. Default to 1920×1080. Choose 4K or higher when requested or when the visual benefit justifies the production cost. Adapt dimensions and framing to the intended format.
- Deliver high-quality 4:4:4 JPEGs named `cover.jpg` (1920×1080) and `cover-vertical.jpg` (1080×1920). For cover encoding and inspection, see [export and cover guidance](docs/production/export-and-covers.md).
- Verify the final export for visual defects, motion, sound, synchronization and technical correctness as applicable. Use direct video or audio review where appropriate. Inspect individual frames or use technical probes when precise checks help.
- Keep the full-quality export as the master, then deliver a compressed copy next to it, named `<film>_compressed.mp4`, for sharing and uploading. Encode it from the master and check it as described in the [export guidance](docs/production/export-and-covers.md#compressed-copy).
- Provide reproducible build and cleanup scripts for Windows (`.ps1`) and macOS/Linux (`.sh`) where supported. Protect original assets during cleanup. In the film README introduce the film, list prerequisites and supported platforms, and explain how to reproduce the export, including manual steps and a one-command build where practical.
- Add a short summary to the root README and use the same next sequence number in both film tables. Keep statuses aligned. Use `Not started` for planned work, `In progress` during production and `Finished` after building and checking the rendered film.
- Run `npm run check` (or `node tools/check-repo.mjs`) before committing. It checks that the two film tables agree, that each film has its README, credits, build and cleanup scripts and summary, the npm workspaces, the local covers' size and 4:4:4 chroma, and that no media, local paths or e-mail addresses are tracked. Add `--covers` to fail on missing covers.

## Language, narration and credits

- Use the requested language for narration, captions, on-screen text, covers and closing lines. For languages the user may not read, include a side-by-side English and Chinese script in `translation.md`.
- For educational films default to natural English narration and bilingual English-Chinese subtitles. Unless the brief names a voice, pick a male or female narrator at random for each new film, for example with a coin-flip command, and keep that voice on rebuilds. Use text-to-speech and subtitles when they aid understanding. For other films choose speech, sound effects, music and silence to suit the brief.
- When producing or changing captions, follow the [subtitle guidance](docs/production/subtitles.md). Keep them readable, synchronized and clear of essential details. Verify font coverage for all displayed languages.
- Choose a closing that suits the film. The optional spoken or visual credit is "This video was created by Uio and <tool>. Thanks for watching!" Substitute the tool name and translate when appropriate. Subtitle it when spoken in a captioned film.

## Git

Work on the user's personal branch. Commit completed changes locally and leave staging clean. Push only when explicitly requested. For an authorized push, merge into main locally, then run `git push origin main`. Keep other branches local.

## Videos in this repository
Keep each video true to its goal and language when rebuilding or editing it.

| No. | Folder | Video | Main goal: what it is made for | Narration | Subtitles | Status |
|---|---|---|---|---|---|---|
| 1 | `math-video` | The Beauty of Mathematics · 数学之美 | A short, upbeat promotional film that makes viewers feel the beauty of mathematics, from a notched bone to a machine-checked proof and the maths of everyday life | English, female voice | English-Chinese | Finished |
| 2 | `algebra-video` | The Beauty of Abstract Algebra · 抽象代数之美 | Show a general audience the idea of symmetry and groups, and where it leads: Galois, crystals, physics, the Rubik's cube, cryptography | English, female voice | English-Chinese | Finished |
| 3 | `stardust-video` | From Stardust to Thought · 从星尘到思想 | Tell, in one thread, how the universe came to understand itself, from the Big Bang to machines that learn; narrated by Claude as co-author | English, female voice | English-Chinese | Finished |
| 4 | `art-video` | Forty Thousand Years of Looking · 四万年的凝视 | A brief history of art through the question each age asked, with Claude's own views on art | English, female voice | English-Chinese | Finished |
| 5 | `civilization-video` | The Long Fire · 薪火 | The human story from the first campfires to the forces shaping the next century, framed by Zhuangzi's image of the fire passed on | English, female voice | English-Chinese | Finished |
| 6 | `puzzle-video` | Rubik's Cube Solving Tutorial · 魔方复原教程 | Teach beginners to solve the 3×3 cube, the Pyraminx and the Megaminx, with one real solve of each shown move by move | English, female voice | English-Chinese | Finished |
| 7 | `galois-video` | Why There Is No Quintic Formula · 为什么没有五次方程求根公式 | A complete, step-by-step proof with Galois theory that the general quintic cannot be solved by radicals, assuming only school algebra | English, female voice | English-Chinese | Finished |
| 8 | `norse-video` | Twilight of the Gods · 诸神的黄昏 | Retell the Norse myths as one story, from creation to Ragnarök, through real public-domain art | English, female voice | English-Chinese | Finished |
| 9 | `attention-video` | Attention Is All You Need, Explained · 《Attention Is All You Need》详解 | Explain the Transformer paper to engineers, block by block, with every tensor shape and attention worked out with real numbers | English, male voice (by request) | English-Chinese | Finished |
| 10 | `adeline-video` | Ballade pour Adeline · 水边的阿狄丽娜 | A music video: Julie Manet grows up through her mother Berthe Morisot's paintings, cut to the beat of a piano recording | None (music only) | Short English-Chinese captions | Finished |
| 11 | `ai-video-tools-video` | AI Video Tools, Compared · AI 视频工具对比 | A practical guide to choosing AI video tools (Flow/Veo, Runway, Kling, Firefly, Pika, Luma): styles, cost and a step-by-step workflow | English, female voice | English-Chinese | Finished |
| 12 | `ai-history-video` | A History of Artificial Intelligence · 人工智能发展史 | Introduce the development of AI, from early ideas and symbolic reasoning through machine learning and deep learning to today's generative models | English, female voice | English-Chinese | Finished |
| 13 | `sky-colors-video` | Why Is the Sky Blue? · 为什么天空是蓝色的？ | Explain scattering and human color vision on Earth, then compare surface skies and atmospheric views across the other seven planets | English, female voice | English-Chinese | Finished |
| 14 | `the-other-sky` | The Other Sky | Follow a survey probe and a manta ray through a submerged world | None | None | Finished |
| 15 | `borrowed-wings-video` | On Borrowed Wings | Fly with a migrating flock from marsh and alpine forest through two future cities to a ringed planet | None | None | Finished |
| 16 | `ragnarok-video` | Wolf-Age · 狼的时代 | An animated Ragnarök without narration, in luminous shadow play, from the gods' golden game through winter, fire and flood to the green world rising again | None | Short English-Chinese verse captions from the *Völuspá* | Finished |
| 17 | `ren-an-video` | Letter to Ren An · 报任安书 | Introduce Sima Qian's *Letter to Ren An*, entirely in Chinese: the story behind it (Li Ling, the castration, the *Shiji*, Ren An's death sentence), then the full classical text read aloud with a modern Chinese translation on screen | Mandarin, male voice (by request) | Chinese only: the letter inked onto a scroll as it is read, modern translation below | Finished |
| 18 | `li-sao-video` | Li Sao · 离骚 | Introduce Qu Yuan's *Li Sao*, entirely in Chinese: Chu, the poet's life, the poem's story and imagery (香草美人, the journey to heaven, 彭咸), then the complete poem read aloud, written in columns over painted Chu lacquer and silk scenes, with a modern Chinese rendering on screen | Mandarin, male voice (by request) | Chinese only: the poem written in vertical columns as it is read, modern rendering below | Finished |
| 19 | `ielts-video` | IELTS, Explained · 雅思考试全解析 | Help people planning to take the IELTS understand the test (versions, the four skills, test day, how scores and rounding work) and prepare for it with a practical plan | English, female voice | English-Chinese | Finished |
| 20 | `are-you-awake-video` | Are You Awake? | A small traveller asks a snowy valley a question in three flashes of light | None | None | Finished |
| 21 | `evolution-video` | The Hand in the Flipper · 鲸鳍里的手 | Trace the history of life from microbial mats to modern biodiversity through fossils, DNA and shared anatomy | English, female voice | English-Chinese | Finished |
| 22 | `meridian-video` | Meridian | An original solo piano performance with changing landscapes and an orbit around Earth | None | None | Finished |
| 23 | `euphoria-video` | Euphoria | A solo waltz opens a concert hall to the sky with light from every note | None | None | Finished |
| 24 | `daybreak-video` | Daybreak | A courier carries a spark through an asteroid belt to restart an orbital sun | None | None | Finished |
| 25 | `lightspan-video` | Lightspan | Two worlds build paired gates, deploy solar collectors and construct a rotating city and a Dyson swarm | None | None | Finished |
| 26 | `glasswing-video` | Glasswing | An electronic instrumental brings a glass butterfly to life inside a clockwork garden | None | None | Finished |
| 27 | `what-is-art-video` | What Is Art? | Show how a small story changes the meaning of a lit window | English, female voice | English-Chinese | Finished |
| 28 | `neuschwanstein-video` | Building Neuschwanstein | Follow the construction from the ridge to the steel frame of the Throne Hall | English, female voice | English-Chinese | Finished |
| 29 | `second-sun-video` | Second Sun | Follow a comet from orbit to a salt basin and watch its blast spread across Earth | None | None | Finished |
| 30 | `france-video` | Twelve Days in France · 法国十二日 | A practical first-trip guide to France by train (Paris, Strasbourg, Lyon, Avignon, Nice): when to go, what to book, what to eat, with a polished look built on real photographs, footage and a relief map | English, female voice | English-Chinese | Finished |
| 31 | `tenkabito-video` | If the Cuckoo Won't Sing · 鳴かぬなら | Introduce Oda Nobunaga, Toyotomi Hideyoshi and Tokugawa Ieyasu through the three cuckoo verses, setting the records against the later legends | Japanese, female voice | Japanese-Chinese | Finished |
| 32 | `standard-model-video` | The Standard Model · 标准模型 | Introduce the Standard Model of particle physics with its history and evidence, from the electron to the Higgs boson and what the theory leaves out, so that a viewer can read one real CERN collision | English, female voice | English-Chinese | Finished |
| 33 | `napoleon-video` | Le Nom effacé · 被抹去的名字 | Introduce Napoleon's life and impact in depth, in French, through the changes and erasures of his name: the record beside the legend, and the contested and dark sides beside the achievements | French, male voice (by request) | French-Chinese | Finished |
| 34 | `maxwell-video` | Maxwell's Equations · 麦克斯韦方程组 | Explain Maxwell's four equations to a general audience, one at a time in plain words with their history, and show how together they predict light | English, female voice | English-Chinese | Finished |
| 35 | `toefl-video` | The TOEFL, Mapped · 托福考试路线图 | Help people planning to take the TOEFL iBT understand the 2026 test (sections, every task type, adaptive modules, the 1–6 scores and CEFR levels, booking and test day) and prepare for it with a practical plan | English, female voice | English-Chinese | Finished |
| 36 | `ai-age-video` | The Age of AI · 智能时代 | Introduce AI's history, the boom of 2022–2026 with dated and sourced facts, and its possible futures and effects on work, science, education, creativity, risk and governance, with speculation marked as such | English, female voice | English-Chinese | Finished |
| 37 | `music-theory-video` | Music Theory, Heard · 听见乐理 | Explain music theory to a general audience, every concept heard as well as seen: sound and pitch, the harmonic series, notes and notation, intervals, scales and keys, the circle of fifths, chords and harmony, rhythm and meter, melody and form, modes, and tunings beyond equal temperament | English, male voice (coin flip) | English-Chinese | Finished |
| 38 | `the-day-we-leave-video` | The Day We Leave · 启程那天 | Imagine a future of shared prosperity, human choice and ecological repair through a grandfather and granddaughter watching an interstellar launch | English, male voice | English-Chinese | Finished |
| 39 | `iliad-odyssey-video` | The Iliad and the Odyssey · 荷马史诗 | Tell the stories of the *Iliad* and the *Odyssey* clearly from beginning to end, entirely in Chinese, with one consistent, polished visual style built on John Flaxman's outline drawings | Mandarin, female voice | Chinese only | Finished |
| 40 | `astronomy-video` | Looking Up · 仰望星空 | Introduce astronomy to a general audience, from the sky anyone can see tonight through the planets, the lives of stars and the galaxies to the universe as a whole, with the most beautiful real imagery available | English, female voice (coin flip) | English-Chinese | Finished |
| 41 | `physics-video` | How the World Works · 万物之理 | Introduce physics to a general audience, from motion, gravity, energy and heat through electricity, magnetism and light to relativity, the quantum and the inside of matter, with the most polished visuals possible | English, male voice (coin flip) | English-Chinese | Finished |
| 42 | `scifi-video` | Tomorrow, Imagined · 想象明天 | Introduce the history of science fiction to a general audience, from Lucian's voyage to the Moon through Shelley, Verne and Wells, the pulps and golden age, the New Wave and Apollo, and cyberpunk to the world-wide science fiction of today, each age shown in its own visual style | English, male voice (coin flip) | English-Chinese | Finished |
| 43 | `wallpaper-groups-video` | The Seventeen · 十七种对称 | Introduce the 17 two-dimensional symmetry (wallpaper) groups to curious viewers with school maths, with their history, so that a viewer can name the group of a real pattern and explain why there are exactly 17, including why rotations are limited to 2, 3, 4 and 6-fold | English, male voice (coin flip) | English-Chinese | Finished |
| 44 | `floriculture-video` | The Flower Calendar · 花历 | Introduce floriculture and floral culture through a Dutch bouquet, forcing tulips, timing chrysanthemums, Chinese embroidery, Japanese hanami and Mexican marigold offerings | English, male voice (coin flip) | English-Chinese | Finished |
