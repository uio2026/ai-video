# Design: twelve films

Date: 2026-12-23. Status: **go-ahead given by the user on 2026-12-23**: "Make all twelve", in answer to a numbered list of twelve ideas. Titles, stories and looks below are proposals that the user can still change at any time.

This is the single plan for the batch. Any session can continue from the [progress table](#progress). The working method, constraints and rules for continuing after a limit are those of the [ten films](2026-12-22-ten-films-design.md#how-each-film-is-made); only what differs is written here.

## Intent

Twelve films for curious general viewers. Each opens with a hook, is funny where the subject allows, is accurate, and looks unlike the others in the batch and unlike the 65 films before them. Most run 4 to 7 minutes. All but the first have narration and English-Chinese subtitles, burned in and as `.srt` files.

## The films, in production order

Narrators were picked by coin flip on 2026-12-23 and stay fixed on rebuilds.

| Order | Film | Topic | Folder | Category | Narrator |
|---|---|---|---|---|---|
| 1 | **Lost Property** · 失物招领 | wordless short | `lost-property-video` | Animated short | none |
| 2 | **Are We There Yet?** · 到了没有 | *Journey to the West* | `journey-west-video` | Literature & myth | male, Mandarin |
| 3 | **The King's Unfair Tune** · 国王的难题 | Bach and the fugue | `fugue-video` | Art & music | male |
| 4 | **Tea, or Cha?** · 茶 | the history of tea | `tea-video` | History & culture | female |
| 5 | **The Bees Hold a Meeting** · 蜜蜂开会 | how a swarm decides | `bees-video` | Science | male |
| 6 | **No Vacancy** · 客满 | infinity | `infinity-video` | Mathematics | female |
| 7 | **Every Map Is Lying** · 每张地图都在撒谎 | map projections | `maps-video` | Mathematics | male |
| 8 | **Eleven Kilometres Down** · 一万一千米 | the deep sea | `deep-sea-video` | Science | male |
| 9 | **Thirty-Eight Microseconds** · 三十八微秒 | relativity and GPS | `gps-video` | Science | male |
| 10 | **Behind Door Three** · 三号门后 | probability | `probability-video` | Mathematics | female |
| 11 | **The Wrong Don Quixote** · 冒牌堂吉诃德 | Cervantes and the false sequel | `quixote-video` | Literature & myth | male |
| 12 | **The Last Case** · 最后一例 | the end of smallpox | `smallpox-video` | History & culture | male |

### 1 · Lost Property
- **Goal:** the viewer roots for an umbrella.
- **Story:** a red umbrella is left on a night train and put on a shelf among other lost things. A storm opens the window. The umbrella flies home across the city, is turned inside out, shelters a cat, and arrives exactly when the rain stops. Nobody needs it. Then one drop falls. Next morning it is left on the train again.
- **Running joke:** the shelf of lost umbrellas, which has seen this before.
- **Look:** ray-marched rain city at night, wet streets with true reflections. The canopy is a small simulation: eight sprung ribs in a gusting wind.
- **Sound:** rain on different surfaces, a small waltz.

### 2 · Are We There Yet?
- **Goal:** the viewer knows who the travellers are, why they go, and why the last ordeal is the funniest.
- **Story:** the monkey who wanted a title; five hundred years under a mountain; a monk who trusts everybody; a pig who wants to go home at every obstacle; a sand monk who reports what everyone can see; three fights with one skeleton; a fan that will not be lent; blank scriptures, because nobody tipped; and a goddess who counts eighty ordeals and finds one missing.
- **Running joke:** the pig asks whether they are there yet; a counter of ordeals.
- **Look:** New Year woodblock prints (年画): key block, a few flat colours printed slightly out of register, on red and buff paper. The blocks are reprinted as things move.
- **Care:** a religious journey treated with affection.

### 3 · The King's Unfair Tune
- **Goal:** the viewer can follow one voice in a fugue, and hears what a canon does.
- **Story:** Potsdam, May 1747; the king's theme, awkward perhaps on purpose; Bach improvises three voices and declines six on the spot; what a subject, an answer and a countersubject are; the crab canon that reads the same backwards; the canon that climbs a tone each time; six voices sent by post with a pun in Latin; the king's silence.
- **Look:** a marble machine. Every marble is a real note, on time and at its pitch.
- **Sound:** all music played by our own synthesized instruments from the score, so there is no recording to license.
- **Care:** anecdotes are marked as anecdotes.

### 4 · Tea, or Cha?
- **Goal:** the viewer can explain why the world has two words for tea and what the leaf did to history.
- **Story:** te by sea from Fujian, cha by land and through Macau; the emperor and the falling leaf, a legend; Lu Yu's book; bricks of tea for horses; London pays a fortune in silver; opium, and a war told without jokes; Boston; Robert Fortune in disguise; Assam's own tea plants; the bag; the cup on the table.
- **Look:** blue-and-white porcelain whose cobalt painting moves on a turning glaze.

### 5 · The Bees Hold a Meeting
- **Goal:** the viewer can read a waggle dance and explain how a swarm agrees without a boss.
- **Story:** half a hive is homeless on a branch; scouts look at houses; the dance is a map; good houses are danced for longer; doubters headbutt; a quorum, not a vote count; warm-up and take-off; what committees could learn. The queen is not consulted.
- **Look:** stained glass in honeycomb leading, with sun moving behind it. The debate on screen is a real simulation of the scouts.

### 6 · No Vacancy
- **Goal:** the viewer understands that some infinities match and one doesn't, and can retell the diagonal argument.
- **Story:** a full motel with infinitely many rooms takes one more guest, then a bus, then infinitely many buses; then a coach party whose name tags are endless strings of lamps, and the receptionist finds the guest who is on no list; what Cantor went through; the question nobody can settle.
- **Look:** neon tubes at night, with buzz, glow and a wet car park.

### 7 · Every Map Is Lying
- **Goal:** the viewer knows why no flat map is right and asks what a map is for.
- **Story:** the orange peel; Gauss proves it can't be done; Mercator was made for sailors and is good at it; Greenland and Africa; equal areas and stretched shapes; straight flights that look bent; which way is up; places invented to catch thieves; the map that is as large as the country.
- **Look:** an old engraved sea chart with a talking compass rose and a sea monster who objects. All projections are computed from real coastlines, and turn into each other.

### 8 · Eleven Kilometres Down
- **Goal:** the viewer feels how deep the sea is and what lives at each depth.
- **Story:** one unbroken dive with a depth counter; the last red, the last blue; the animals that go up every night; living light and what it is for; marine snow; a whale fall; the trench; who has been there; what we left there.
- **Running joke:** a rubber duck on the surface, and a snail fish with no worries.
- **Look:** black water lit only by what lives there, particles and jellies in volume, drawn by a shader. One shot.

### 9 · Thirty-Eight Microseconds
- **Goal:** the viewer can explain how satellites find a phone and why both of Einstein's theories are needed.
- **Story:** a pizza is late; position from time; three spheres and a fourth for the cheap clock in your phone; moving clocks run slow, high clocks run fast; minus seven, plus forty-five; the clocks are built to be wrong on the ground; the switch some engineers wanted in 1977; mountains are older than valleys.
- **Look:** the inside of a brass watch: gears, jewels and engraved dials that show real numbers.

### 10 · Behind Door Three
- **Goal:** the viewer knows three ways in which intuition about chance fails, and how to repair it.
- **Story:** a game show. Round one: three doors; Marilyn vos Savant and the angry letters. Round two: birthdays in a room. Round three: a positive test for a rare disease. Final: luck has no memory.
- **Running joke:** the goat, who wins and is the only one pleased.
- **Look:** 1970s studio television, tape and scan lines included. Every game is really simulated.

### 11 · The Wrong Don Quixote
- **Goal:** the viewer knows why the second part of *Don Quixote* is such a modern book, and wants to read it.
- **Story:** the windmills in one minute; a best-seller; in 1614 somebody signs a false sequel; Cervantes lets his hero hear about it, change his route to prove it wrong, and make a character of the false book swear that he is the real one; the death in bed, so that nobody can do it again.
- **Look:** pen and ink that climbs off the printed page, one spot of rust red.

### 12 · The Last Case
- **Goal:** the viewer knows that people ended a disease, how, and what it took.
- **Story:** the speckled monster; inoculation in China, India, Africa and the Ottoman empire; Onesimus in Boston; Jenner, Sarah Nelmes and James Phipps; the children who carried the vaccine across the Atlantic arm to arm; the ring method; Rahima Banu and Ali Maow Maalin; Janet Parker; two freezers.
- **Look:** black woodcuts with a single red thread that passes from hand to hand.
- **Care:** mostly serious. No joke at the expense of patients. Children and enslaved people are named where history kept their names, and what was done to them is said plainly.

## My calls, open to correction

- The order: the shortest film first, then the ones I recommended.
- Mandarin narration for *Are We There Yet?* and English for *The Wrong Don Quixote*.
- *Are We There Yet?* prefers an openly licensed Mandarin voice, because Microsoft's terms may limit publishing.

## Progress

| Order | Film | Last finished step | Status |
|---|---|---|---|
| 1 | Lost Property | all | Finished (No. 66) |
| 2 | Are We There Yet? | all | Finished (No. 67) |
| 3 | The King's Unfair Tune | all | Finished (No. 68) |
| 4 | Tea, or Cha? | all | Finished (No. 69) |
| 5 | The Bees Hold a Meeting | all | Finished (No. 70) |
| 6 | No Vacancy | all | Finished (No. 71) |
| 7 | Every Map Is Lying | all | Finished (No. 72) |
| 8 | Eleven Kilometres Down | all | Finished (No. 73) |
| 9 | Thirty-Eight Microseconds | all | Finished (No. 74) |
| 10 | Behind Door Three | all | Finished (No. 75) |
| 11 | The Wrong Don Quixote | all | Finished (No. 76) |
| 12 | The Last Case | all | Finished (No. 77) |
