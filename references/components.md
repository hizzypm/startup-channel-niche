# film.json: every component

See them drawn in `components.jpg`; working files are in `examples/`.

```json
{"look":"midnight","music":{"mode":"full"},
 "hud":{"label":"MONTHLY REVENUE","keys":[{"on":"a4:thousand","value":30000}]},
 "scenes":[{"from":"h1","theme":"midnight","items":[ ... ],"source":"SEC filing, 2015"}],
 "thumbs":[{"theme":"midnight","layout":"row","items":[ ... ]}],
 "shorts":[{"from":"h1","to":"a4"}]}
```

## Cues
`"b2"` line starts. `"b2$"` line ends. `"b2:five million"` the moment those words are spoken. Add seconds: `"b2:five million-0.2"`. A plain number is seconds after the scene starts. Use the exact words of the script.

## Scene fields
`from` (when), `theme`, `layout` (`"row"`, otherwise a column), `items`, `gap`, `source` (small line at the bottom), `chapter` `{"n":1,"title":"..."}` (also becomes the YouTube chapter and the corner label), `loop` / `pays` (open and answered questions).
Full-screen media: `clip` `{"src":"assets/x.mp4","in":2,"speed":1,"audio":0.8}` or `photo` `"assets/x.jpg"`, with `focus` `"50% 30%"`, `dim` 0-1, and `lower` `{"title","sub","on"}`.

## Item fields that work everywhere
`kind`, `on`, `off` (leaves early and the rest slide in), `enter` (`rise`, `pop`, `slam`, `none`), `scale`, `rot`. Colours: `good bad warn acc mut blue grey` or a hex. Group with `{"kind":"row","items":[...]}` or `col`.

| kind | Fields | For |
|---|---|---|
| `text` | text (`*accent*`, `\n`), size xl l m s xs or px, color, align, max | Statements |
| `number` | value, prefix, suffix, decimals, label, sub, size, color, count (seconds) | The figure that matters |
| `pill`, `stamp` | text, color, solid | Verdicts, small labels |
| `icon` | src or emoji or letters, name, bg, `mystery`+`reveal`, `dead` | Apps, hidden companies |
| `card` | emoji, title, sub | Two or three ideas side by side |
| `quote` | text with `==marked words==`, source, mark (cue), style `serif` | Real quotes, letters, headlines |
| `browser` | src, url, marks, boxes, w, h, zoom | Real article. Paste the boxes from the `.json` that shot.mjs wrote: `"boxes":{...}` |
| `phone` | one of: clip, src, `chat` [{them or me, on}], `paywall` {title, price, emoji}, `call`, `big` | Apps, messages, calls |
| `clip`, `photo` | src, in, w, h, focus | Footage in a frame beside a number |
| `line` | points [{x,y}], title, axis `"$#M"`, goal {y,text}, tag, `from` (points already drawn), slots, crash (index where it turns red) | The returning growth chart |
| `bars`, `hbars` | items [{label,value,text,color,on}] | Comparing the same unit |
| `split`, `ring` | items / value, text, label, `countdown` seconds | Shares. "Take a guess" |
| `people`, `dots` | n, keep, drop, result / n, cols, lit, fill | Losing users, one in a hundred |
| `steps` | steps [{title,emoji}], active | The method, lighting one step at a time |
| `list`, `table` | items [{title,sub,hot,on}] / head, rows [{cells,on}] with `yes` `no` | Rules, verdicts |
| `timeline`, `calendar` | items [{date,text,on}] / title, days, mark | Dates |
| `flow` | nodes, labels, arrows (cues) | Who pays whom |
| `letter`, `comments` | head, under, body, stamp, stampOn / items | Rejections, demand |
| `chapter` | n, value (a year or number), title | Chapter card |
| `locked` | text, reveal | A teased answer |
| `versus` | a, b {emoji,title,sub}, winner, winOn | The showdown |
| `race` | names, frames [{t,v}], dur, prefix, suffix | Companies overtaking each other |

Chat messages, letters and comments are illustrations. If they are not real quotes, keep them generic and never put a real person's name on invented words.

Do not chart different units together (dollars beside people). Use two `number` items instead.
