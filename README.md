# startup-channel-niche

A Claude skill that makes complete YouTube videos about startups, apps and founders: topic, research, real footage, script, voice, motion graphics, sound, Shorts, thumbnails and the YouTube text.

![Components](references/components.jpg)

## Install
```bash
git clone https://github.com/hizzypm/startup-channel-niche ~/.claude/skills/startup-channel-niche && bash ~/.claude/skills/startup-channel-niche/scripts/setup.sh
```
Needs [ffmpeg](https://ffmpeg.org), [Node 18+](https://nodejs.org), Python 3.10+ and about 5 GB free disk for a 10-minute film. Mac or Linux.

## Use
In Claude Code, say:
- "Suggest five topics for my startup channel"
- "Make a 7-minute video about how a solo founder sold a free dating site"
- "Make the next episode, 10 minutes, blueprint look"

Any other Claude or agent with a shell can use it too: tell it to read `SKILL.md` and follow it.

## Optional keys
Set them in your shell, never in this folder.

| Key | Gives |
|---|---|
| `PEXELS_API_KEY`, `PIXABAY_API_KEY` | Much better stock footage. Free |
| `ELEVENLABS_API_KEY` or `OPENAI_API_KEY` | Licensed, better voices |

## What is inside
| | |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/` | Story, style, components, topics, sourcing, packaging, and the breakdown of what holds viewers |
| `engine/` | The motion-graphics engine: 5 looks, 30 components, timed to spoken words |
| `scripts/` | Topics, footage, screenshots, voice, render, sound, viral score, packaging |
| `examples/` | A finished 60-second sample film ([watch](examples/one-man-dating-site/sample.mp4)) and a gallery of every component |

The viral score checks a film against habits measured in videos that hold attention. It cannot promise views.

Fonts are under the SIL Open Font License (`engine/fonts/`). Sample footage credits are in `examples/one-man-dating-site/credits.json`.
