# Make a short video ad for any product

A skill for AI assistants. Say what the ad is for and get a finished vertical video (1080×1920) for Reels, TikTok and Shorts: words that write themselves with the voice, product pictures, music, sound effects and a call to action. Arabic and other languages work.

[العربية](README.md) · **[What can you change? Product, colours, font, voice, music](short-video-ad/guide-en.md)**

<p align="center"><a href="docs/vodafone-demo.mp4"><img src="docs/vodafone-demo.gif" width="300" alt="Unofficial Vodafone demo ad"></a></p>

**[⬇ Download the video with voice and music](https://github.com/amanyelbadryy/short-video-ad/raw/main/docs/vodafone-demo.mp4)**: an unofficial demo ad for Vodafone, in Egyptian Arabic. This project is not connected with the company; the drawings are our own and the official logo is not used.

## Where it works

Any assistant that can open files and run commands.

| Program | Where the `short-video-ad` folder goes |
|---|---|
| **Claude** (web and app) | upload [`short-video-ad.skill`](short-video-ad.skill) on the skills page in settings |
| **Claude Code** | `~/.claude/skills/` |
| **ChatGPT Codex** | `~/.agents/skills/`, or `.agents/skills/` in your project |
| **Gemini CLI** | `~/.gemini/skills/`, or `.gemini/skills/` in your project |
| **Google Antigravity** | `.agents/skills/` in your project, or `~/.gemini/config/skills/` for all projects |

**Easiest for all of them:** download this repository (Code, Download ZIP), unpack it, open the folder in the program and type "make an ad for my product". The assistant finds the instructions by itself.

**The ordinary ChatGPT or Gemini web chat** can help with the words and settings, but usually cannot make the video, which needs a browser and a video program.

These places change with updates. If the skill is not found, say: "Read short-video-ad/SKILL.md and follow it".

## Needs

Python, Node.js and ffmpeg, then:

```bash
pip install -r requirements.txt
```

```bash
npm install playwright && npx playwright install chromium
```

## Try the example

```bash
python short-video-ad/scripts/build.py examples/vodafone-demo/ad.json video
```

The video appears in `examples/vodafone-demo/build`. It has the same scenes, words and colours, with the bundled font and sound effects only: the voice, music and headline font of the finished video are not included. Add your own, or change the product and colours with the [guide](short-video-ad/guide-en.md).

## Voice and music

None are included. Bring a recording, or use a site such as ElevenLabs for the voice and Suno for music ([ready prompts](short-video-ad/references/music.md)). These may cost money, and commercial use has conditions.

## Licence

Code: [MIT](LICENSE). Bundled font IBM Plex Sans Arabic: [OFL](short-video-ad/assets/fonts/OFL.txt). The example video is for viewing only: its voice and music are not covered by the licence, and the Vodafone name belongs to its owner.
