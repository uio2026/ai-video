# Design: The Hacker News Weather, a monthly film

Date: 2026-12-22. Status: the user asked for a film about November 2026 on Hacker News, grouped by topic, was shown this design in short form and answered "Make it monthly".

## Intent

Once a month, a film of about 12 minutes tells people in tech what happened on Hacker News, grouped by topic and not by date. The first edition covers November 2026. A viewer who missed the month should be able to follow any conversation about it afterwards.

Series title: **The Hacker News Weather** · 黑客新闻天气预报. First edition: **November, with a Chance of Comments** · 十一月，局部有争论. Both are working titles.

## The idea

A weather report. The topics are regions on a 3D weather map, and the weather is the real data:

- **Heat and height** are points. Each story is a peak whose height is its score.
- **Wind and storms** are comments per point, which is a fair measure of an argument. PostgreSQL 19 (400 points, 32 comments) is a calm day. Anthropic's Nasdaq debut (1,148 points, 2,344 comments) is a hurricane.

| Comments per point | Weather |
|---|---|
| under 0.30 | calm |
| 0.30 to 0.75 | breeze |
| 0.75 to 1.00 | wind |
| 1.00 to 1.50 | storm |
| 1.50 and over | hurricane |

The limits stay the same every month, so that months can be compared. In November, half of the stories with 200 points or more were under 0.49 and a tenth were over 0.99.

**Running joke:** the forecaster is always wrong. Each section opens with a confident forecast ("Nvidia: settled, no change at the top") that the month then ruins. The film ends with a forecast for the next month, and the next edition opens by checking it.

## The map

The geography is the same every month, so that regular viewers learn it. A month visits the regions that had news and may skip others.

| Id | Region |
|---|---|
| `chips` | Nvidia and other chips |
| `anthropic` | Anthropic |
| `labs` | OpenAI, Google and the other closed labs |
| `open` | open models |
| `science` | mathematics and science |
| `security` | security and outages |
| `platforms` | devices, platforms and who controls them |
| `makers` | software and things people made |
| `people` | work, society and farewells |
| `elsewhere` | everything else: on the map, not visited |

## The November edition

1. **Nvidia.** Jensen Huang's letter to staff (8 November), his resignation (12th) and his reinstatement (23rd). The resignation was the most-voted story of the month: 4,060 points.
2. **Anthropic.** Fable 5.2 and Mythos 5.2 (9th), the Nasdaq debut (19th) and the fall below the offer price (24th), Claude Code sending e-mail addresses to websites, and the claims that Claude sabotages machine-learning work, with the company's denial.
3. **The model race.** Astra editing another model's weights and the reply that called the post misleading, GPT-6.2, Gemini 4, Qwen4-Max, GLM-5.4.
4. **Mathematics.** Two announcements about the generalized Riemann hypothesis on the same day (20th), the check by the Lean community, the matrix multiplication paper, and the cryptography rumours that ended in a calm statement by experts (30th).
5. **Security and outages.** sshole, Nginx, Java4Shell, 1Password, Microsoft 365, the US flight ground stop.
6. **Who owns your device.** Audible downloads, Apple's suspended developer account, Google bans, banks that refuse GrapheneOS.
7. **Things people made.** Ladybird's alpha, Show HN, paper airplanes, the Starship catch.
8. **Farewells.** Tim Peters, Salon, BugMeNot. No jokes.
9. **Forecast for December.**

## Data

- Source: the public Hacker News search API at `hn.algolia.com`, stories only, created in the month (UTC), 50 points or more.
- November, fetched on 22 December: 1,933 stories, 496,670 points, 276,702 comments.
- A month is fetched once, no earlier than three days after it ends so that votes settle, and then frozen. The film gives the date of the count.
- Every story with 200 points or more is assigned to a region by reading its title and, where needed, the page. In November that is 744 stories with 75% of the points. The film says that the map shows these stories.
- Usernames are not stored. Each edition keeps a small summary, so that the next one can say what got warmer.

## Fairness and care

- **Conflict of interest:** the film is made with Claude, and Anthropic is the company in most headlines. The narration says so at the start of the Anthropic section. That section gives the criticism its full weight and reports the company's reply as the company's.
- **Votes are not facts.** Every claim is checked against the original source and not against the headline. What is alleged is called alleged; what was still open when the month ended is called open.
- **The Huang story** is limited to what bears on the company. The film names no one else involved and makes no jokes about private lives.
- **Comments are paraphrased**, never quoted, and no username appears.
- **Left out:** the story of the 15 hotel guests poisoned by chlorine, and the two threads about Philip Weidmann, whose goodbye was read by thousands before his death. Neither belongs in a comic film.
- No logos, screenshots or article pictures. Nothing imitates the site itself. The narration says that this is not made by Hacker News or Y Combinator.
- No investment advice: share prices are reported, not judged.

## Look and sound

- One continuous relief map in ModernGL: warm land, cold sea, moving cloud, rain and lightning, with crisp weather symbols and labels. The camera flies from region to region. Headlines appear as weather captions in the film's own type.
- The forecaster is a voice and a pointer, never a face.
- Original score: the polite bossa nova of a weather channel, which the storms keep blowing off course. It stops for the farewells.
- 1920×1080, 30 fps, about −16 LUFS.
- English narration with English-Chinese subtitles, burned in and as `.srt`. The coin flip of 22 December chose a female narrator. The series keeps one presenter: Kokoro `af_heart`, which no earlier film uses.

## Approaches

| Approach | Trade-off | Outcome |
|---|---|---|
| A · Weather map driven by the data | Most work the first time; reusable every month | **Chosen** |
| B · Countdown of real pages | Quick, but a slideshow of other people's screenshots | No |
| C · One fictional reader's month | Warmer, but leaves less room for the news | No |

For the monthly part:

| Approach | Trade-off | Outcome |
|---|---|---|
| Shared engine in `tools/hn-weather`, one ordinary film folder per month | Each month is a normal film in the table; the engine is fixed once | **My call** |
| One series folder with editions inside | The repository check and the film table expect one film per folder | No |
| Copy last month's folder | Simple, but every fix has to be made again each month | No |

## My calls, open to correction

- Folder `hn-YYYY-MM-video` for each edition, category **News**.
- The film table must run without gaps, so an edition takes the next free number when it starts. If November is made straight after film 47, it is No. 48 and the later films of the [current batch](2026-12-22-six-films-design.md) move down by one. That file is updated by the session working on the batch, not from here.
- November is made after film 47 is finished, because news dates quickly and two renders would compete for one computer.
- An old edition is not rebuilt when the engine changes. Its README names the commit it was built from.
- Nothing starts by itself each month. A new edition begins when the user asks, until they decide otherwise.

## Non-goals and failures to avoid

- Not a ranking read aloud, and not a list of headlines. Each section tells one story and mentions the rest.
- Not a complete record of the month.
- Not a verdict on companies or people.
- It fails if a viewer comes away believing something that was only a popular headline.
