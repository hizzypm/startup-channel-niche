---
name: startup-channel-niche
description: Make complete, upload-ready YouTube videos about startups, apps and founders (7 or 10 minutes, plus Shorts) in the motion-graphics documentary style - suggests topics, researches and checks facts, finds real footage and screenshots, writes the hook-driven script, voices it, animates it, mixes the sound, scores it for retention and packages it for upload. Use when asked for a startup story video, founder story, business-model explainer, app breakdown, faceless business channel video, topic ideas for that niche, or "another episode".
---

# Startup channel: the viral engine

You produce the whole video. The person picks a topic (or asks you to) and gets back `out/final.mp4`, Shorts, thumbnails and the YouTube text.

`$S` below means this skill's folder. Run commands from there. Python is `.venv/bin/python`.

## First time only
`bash scripts/setup.sh`. It needs ffmpeg and Node. Everything works with no paid keys. Optional keys, read from the shell and never written to a file: `PEXELS_API_KEY` and `PIXABAY_API_KEY` (free, the best stock footage, strongly worth having), `ELEVENLABS_API_KEY` or `OPENAI_API_KEY` (better voices).

## The steps
Do them in order. Read the named guide at each step; do not work from memory of it.

1. **Topic.** If none was given, run `.venv/bin/python scripts/topics.py`, read `references/topics.md`, and offer 5 topics with a title, the open question and the evidence. Let them choose. If they said "just make one", take the top one.
2. **Folder.** `.venv/bin/python scripts/new.py <slug> --minutes 7 --look midnight` (or 10; looks: midnight, chapters, ledger, terminal, blueprint). Rotate looks between episodes as `references/style.md` explains.
3. **Research.** At least 6 sources, two for every number that matters. Fill `facts.json` as you go (format in `references/sourcing.md`). A claim you cannot confirm is cut or said as reported. Never invent a number, quote, date or chat message presented as real.
4. **Script.** Read `references/story.md`, then write `script.json`. About 1,200 words for 7 minutes, 1,720 for 10. Read it aloud in your head once, cutting anything that does not raise or answer a question.
5. **Voice.** `.venv/bin/python scripts/voice.py episodes/<slug>`. This fixes the timing everything else hangs on, so finish the script first.
6. **Footage.** Read `references/sourcing.md`. Use `scripts/source.py` (footage, photos, app icons) and `scripts/shot.mjs` (real articles with the words highlighted). Look at every file you download before using it. Real things are shown with real footage, never drawings.
7. **Film.** Read `references/components.md` and `references/style.md`, look at `references/components.jpg`, then write `film.json`. One idea per scene, a visible change at least every 4 seconds, everything cued to a spoken word.
8. **Check.** Run these until clean, then look at every sheet with your own eyes:
   - `node scripts/render.mjs episodes/<slug> --plan`
   - `.venv/bin/python scripts/mix.py episodes/<slug>`
   - `.venv/bin/python scripts/check.py episodes/<slug>`: Part 1 must be clean, the viral score 85 or more
   - `node scripts/render.mjs episodes/<slug> --stills all`: open each `build/sheetN.jpg`. Look for overlap, tiny or empty scenes, wrong numbers, text that repeats the voice word for word.
9. **Render.** `node scripts/render.mjs episodes/<slug>`, run in the background (roughly 2 to 6 times the video's length, depending on the computer), then `mix.py` again to join picture and sound. Watch the result: pull a frame every 10 seconds from `out/final.mp4` and check length and loudness.
10. **Shorts, thumbnails, text.** Read `references/packaging.md`. `--short all`, `--thumbs`, then `scripts/package.py`.
11. **Hand over.** Send the files, the viral score, anything unverified, and which borrowed clips carry a claim risk. Delete `build/frames` when they are happy; it is large.

## Rules that hold every time
- The first sentence carries the stakes. No greeting, no "in this video", no channel intro.
- Every question the film opens gets answered, and the biggest answer comes in the last quarter.
- Original scripts only. Study a video that works; never rewrite it line by line, reuse its footage or copy its branding.
- A replaced word fades away and the new one pops in. Never strike text through.
- Speaking rate 1.0 to 1.1, never slower. Calm music, never thriller music.
- Sources sit on screen when a number does.
- Living people: say only what sources support, and mark opinion as opinion. No cloned voices or invented quotes of real people.
- The score measures structure. Never tell anyone a video "will go viral".

## When something fails
| Message | Do this |
|---|---|
| `cue "x:words": phrase not in line` | Use the exact spoken words from that line |
| `scene N is overfull` | Move an item to its own scene |
| `rate limiting us` | Wait the time shown, one download at a time, or use another source |
| screenshot tool says page answered 403 | That site refuses robots. Use another outlet, or the `quote` component |
| edge voice failed | It is a free online service; run again. Finished lines are kept |
