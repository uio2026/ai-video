# Until Somebody Comes · 直到有人来

A white room, and a red silk ribbon that hangs in the air. It only flies while somebody presses. The film lasts about as long as an ambulance would like to take, and asks the viewer to fetch a cushion and join in.

## Goal

Let a viewer do the one thing that helps when somebody falls down and doesn't breathe normally: recognise it, call, press hard and fast in the middle of the chest, and go on until somebody comes.

- **Narration:** English, voice by coin flip when production starts
- **Subtitles:** English-Chinese
- **Input:** Code + sampled instruments
- **Origin:** Recommended

## The plan

**Hook.** "Please fetch a cushion. I'll wait." The film waits. A white room, silence, a ribbon on the floor. "Thank you. Put it on the floor. In about five minutes you'll be tired, and you'll know how to do this."

**Story.**

1. *Is it that?* Somebody has fallen down. They don't answer. They may gasp now and then, and that is what fools people: gasping isn't breathing. Two questions are enough. Then call, put the telephone on loudspeaker, and send somebody for the defibrillator.
2. *Where and how.* The middle of the chest, one hand on the other, straight arms, shoulders above. Five to six centimetres. "That's deeper than you'd like. It is meant to be."
3. *How fast.* 100 to 120 a minute. The music has been playing at 110 since the first second, and so has every cut. Now the viewer presses. With each press the ribbon jumps forward and rises.
4. *Stop for a moment.* The narrator asks the viewer to stop. The ribbon sinks at once, and afterwards it takes many presses to lift it again. No sentence about blood pressure could say it better.
5. *What everybody is afraid of.* Breaking something, doing it wrong, being sued, mouth to mouth. Each fear gets one calm answer.
6. *You're getting tired.* People get worse after about a minute and don't notice. The ribbon does. Change over, without a gap.
7. *The box that talks.* The defibrillator tells you what to do, and it doesn't shock a heart that doesn't need it.

**Payoff.** A door opens, out of the picture. Somebody says: "We'll take it from here." The ribbon goes on flying without us. "You can stop now." It is the first silence since the beginning.

**Running joke.** Small and only about the cushion, which is the calmest patient there has ever been. None about the person on the floor.

**The idea, as something one can see.** The ribbon is the blood that has to reach the far end of the room. It flies while somebody presses, and never for any other reason.

**Material and light.** One long ribbon of red silk, a real cloth simulation driven by the presses, in a white room with morning light. No body, no blood, no blue lights.

**Composition.** The ribbon runs from the near left into the depth of the room. The further it gets, the better it goes.

**What it won't do.** No actors, no dummy, no heart drawing, no frightening sounds. It should look like neither the green hallway nor the blue heat picture, and it is the first bright white film for a long time.

**Sound.** A band that plays at exactly 110 beats a minute. When the presses stop, so does the band, one instrument after the other.

## Main facts and sources

- 100 to 120 a minute, at least 5 and not more than 6 centimetres, as few breaks as possible, only pressing for those who haven't been trained, telephone on loudspeaker: European Resuscitation Council, [guidelines of 2025](https://www.erc.edu/for-everyone/learn-cpr/guidelines-for-everyone/), and [Resuscitation Council UK, adult basic life support 2025](https://www.resus.org.uk/professional-library/2025-resuscitation-guidelines/adult-basic-life-support-guidelines).
- Help from bystanders and an early shock double to quadruple the chance to survive, and the risk of doing harm is very low: [the same UK guidelines](https://www.resus.org.uk/professional-library/2025-resuscitation-guidelines/systems-saving-lives-guidelines).
- Pressing gets worse after one minute, and people don't notice: ["Decay in quality of closed-chest compressions over time"](https://pubmed.ncbi.nlm.nih.gov/7661418/) (1995). It was a test with a dummy.
- Changing every minute or every two: [a crossover trial of 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7482023/), also with a dummy.

## Care

- Check every instruction against the text of the guidelines on the day of production, and have the emergency number right for the viewer: 112, 999, 911, 120 in China. Say "your emergency number".
- It is for adults. Children and people who have nearly drowned need breaths first. Say so, briefly.
- Find a source for gasping, and for how quickly the pressure falls in a break and how slowly it returns, before scene 4 is written.
- Most people who are helped don't survive. The film must not promise that they do, or let those who tried feel guilty.
- A film doesn't replace a course. Recommend one at the end.
- `verify.py` should measure the beat in the finished sound, between 100 and 120 without a gap where the film says "press", and check that the ribbon falls whenever the presses stop.
