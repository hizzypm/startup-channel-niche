# Story: how viewers are held from first second to last

Three shapes work in this niche. Pick one before writing.

| Shape | Use it for | Spine |
|---|---|---|
| **Founder story** | A person with a wild arc | Status and contradiction, central question, 5-6 dated chapters, setback, reversal, the rule |
| **Contrarian case** | "Build X, not Y" | Shock event with the name hidden, the claim, the promised test, evidence, honest counterpoint, test revealed and applied |
| **One number** | "How free apps make money" | Surprising stat, the common belief, the promised number, two companies compared, maths on screen, the exception, a decision guide |

## The first 45 seconds
Write this last and rewrite it most.
1. **0-3s: the stakes.** A number, an age, a price, a loss. In the first sentence.
2. **3-12s: the contradiction.** The fact that should not fit with the first one.
3. **12-20s: "the strange part".** Knock out the obvious explanation.
4. **20-30s: the question.** One sentence, plain words.
5. **30-45s: the promise.** Something they can use, delivered by the end: one rule, one number, a ten-second test.

Then straight into chapter 1. Nothing about subscribing.

### Hook openers to adapt
- **Status flip:** "At 18 they owned a supercar. Every college they applied to said no."
- **Hidden name:** "In March, a company with 20 million users shut down in one day. I'll tell you which one."
- **Price tag:** "This app does one thing. It sold for more than a football stadium."
- **Wrong villain:** "Everyone blames the competition. The competition had nothing to do with it."
- **Impossible maths:** "Ninety-five of every hundred users pay nothing. It makes billions."
- **Object:** "This is a rejection letter. It cost the sender 400 million dollars."
- **Countdown:** "They had eleven days of cash left."

## Open loops
A loop is a question the viewer now needs answered.
- Open two or three in the hook. Tag the scene in film.json: `"loop":"name"`.
- Touch a loop again every 60-90 seconds ("still not the reason").
- Answer a smaller one around the middle, so patience is rewarded, and open a new one at once.
- Answer the biggest in the last quarter. Tag it `"pays":"name"`.
- The `icon` (`"mystery":true`) and `locked` components show a loop: blurred now, revealed later.

## Every section
- Starts with a date, a place or a number. Never with a summary.
- One idea. 45 to 90 seconds.
- Ends on a pull forward: "But the first version died." "So why was the app running from its own ads?" "Not yet."
- Something new to look at in every section: a chart that grows, a phone call, a real article, a map.

## The middle, where people leave
- **40%:** a real setback. Something is lost.
- **50%:** pay off a promise early. Then: "and that's when it got strange."
- **60%:** make them take part: "Take a guess first." Use the countdown ring for 3 seconds.
- **70%:** the honest counterpoint. Say what is good about the other side; it buys trust.

## The ending
Rule, then rule applied to the first example, then one line that reframes the title. Stop within 10 seconds of the last idea. If there is a call to action, it is one sentence and follows from the rule.

## Sentences
- 12 words or fewer on average. Vary: long, short, very short.
- Say numbers in a picture: "that's a new customer every four seconds". Show the working.
- Present tense for the story, past for background.
- Hedge out loud where it is rough: "rough maths", "by their own account", "reportedly", "my guess".
- Cut: "in today's world", "little did they know", "game-changer", "buckle up", "let's dive in".

## script.json
```json
{"title":"","promise":"","minutes":7,
 "voice":{"provider":"edge","voice":"en-US-AndrewNeural","rate":1.05},
 "lines":[{"id":"h1","section":"hook","text":"One or two spoken sentences.","pause":0.4}],
 "youtube":{"titles":["","",""],"summary":"","tags":[],"question":"","intro":""}}
```
`id`: letters, numbers, `_`. `section`: a change of section adds a breath. `pause`: silence after, for a big reveal use 0.8. `before`: silence before, for a real clip to play with its own sound. `say`: different spelling for the voice only.

## Retention map for 7 minutes (scale for 10)
| Time | Beat |
|---|---|
| 0:00 | Hook, 2-3 loops |
| 0:45 | Chapter 1, the beginning |
| 1:45 | Chapter 2, the first win, or first death |
| 2:50 | Chapter 3, the method, step by step |
| 3:30 | First promise paid, new question |
| 4:10 | Chapter 4, the ceiling |
| 5:00 | Chapter 5, the setback and the reversal |
| 5:50 | The biggest answer |
| 6:30 | The rule, applied |
| 6:50 | Last line |
