# Packaging: the click

Write the title and picture the thumbnail before the script. If neither makes you curious, change the topic.

## Title: 3 options, 55 characters or fewer
- **Contradiction:** "Why Free Apps Earn More Than Paid Ones"
- **Person and number:** "They Built It Alone. It Sold for $575 Million."
- **Warning:** "Don't Build This in 2027"
- **Hidden answer:** "The $9 Billion App That Refuses to Charge You"

True, specific, and not the answer. If the title promises it, the film delivers it.

## Thumbnail
`"thumbs"` in film.json, then `render.mjs --thumbs`. Make 2 or 3 different ideas, not three colours of one.
- At most 4 words, and not the title's words. One subject. One huge number or object.
- Readable at the size of a postage stamp: shrink it to 160 pixels wide and look.
- A real photo needs a licence too. Never fake a photo of a real person.

## Shorts, 2 or 3 per film
`"shorts":[{"from":"h1","to":"a2"}]` then `render.mjs --short all`. Captions are added and the layout is rebuilt for a tall screen.
Pick stretches of 25 to 55 seconds that stand alone: the hook up to its first surprise, the maths, the reversal. End just before the full answer, and link the long film with YouTube's related-video setting.

## After upload
| Signal | Means | Next time |
|---|---|---|
| Under 4% click rate | Title or thumbnail | Swap the thumbnail after 48 hours, one change at a time |
| Under 50% still there at 0:30 | Hook | Stakes sooner, first visual change sooner |
| Cliff in the middle | That section | Look at what was on screen; add a loop before it |
| Good retention, few views | Topic | A bigger name or a sharper number |

These are working rules of thumb, not guarantees. Judge a video after two to four weeks, and write what you learned at the top of the next episode's notes.

`scripts/package.py` writes titles, description, chapters, sources, credits, tags and the pinned comment to `out/youtube.md`.
