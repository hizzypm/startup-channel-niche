# Sourcing: research, footage, rights

## facts.json
```json
[{"claim":"Match Group bought it for $575 million in cash","lines":["h1","c2"],"source":"Match Group filing","url":"https://...","status":"checked"},
 {"claim":"$575M / 75 people","lines":["b3"],"kind":"math","status":"checked"},
 {"claim":"Advice, not a figure","lines":["c4"],"kind":"opinion"}]
```
Every script line with a number needs an entry. `checked` means you opened the page and read it there.

Trust, best first: company filings (SEC EDGAR), court papers, the founder's own words, Reuters, AP, FT, WSJ, Bloomberg; then TechCrunch, CNBC, Business Insider; then trackers such as Sensor Tower, said as an estimate. Never: AI summaries, listicles, anonymous posts. Revenue claimed by a founder is "they say". An agreed sale is not a closed sale. Monthly revenue is not annual.

## Footage, in this order
1. **The real thing.** App Store screens (`source.py apps`), the actual article (`shot.mjs`), the place, the product.
2. **Free to use.** `source.py search`: Pexels and Pixabay (with keys), Wikimedia Commons, Internet Archive, Openverse. Search what the camera would see ("phone on desk at night"), not the idea ("success").
3. **Short borrowed excerpts.** `source.py youtube`, 10 seconds at most.

```
.venv/bin/python scripts/source.py search "server room" --type video
.venv/bin/python scripts/source.py get episodes/x "<file link>" --as servers.mp4 --start 30 --len 8 --credit "Name" --license "CC BY 3.0" --page "<page link>"
node scripts/shot.mjs episodes/x "<article link>" --as article.png --mark "exact words to highlight"
```
Every file is written to `credits.json` and lands in the description. Look at each one before using it: search results are often wrong. Aim for real material in 18% or more of the film.

## Rights
- CC BY needs the credit (it is added for you). CC BY-SA may put share-alike terms on an adaptation. NC and ND are not for monetised videos.
- A borrowed excerpt is not licensed. Fair use depends on the country and the case: keep it short, talk about what it shows, credit it, never use it as decoration or for its music. It can still be claimed. List each one in the handover so the person can decide.
- Do not download anything behind a login or paywall, and do not get around a site that refuses robots.
- Logos and app icons may identify a company being discussed. Do not suggest endorsement.
- The free edge voice is an unofficial route to Microsoft's online voices. For a monetised channel use a voice service whose plan covers commercial use, or the person's own recording.
- Music and effects are synthesised by `mix.py`, so there is nothing to license.
