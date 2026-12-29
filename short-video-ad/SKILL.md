---
name: short-video-ad
description: Makes a finished short vertical video ad (1080x1920 MP4 for Reels, TikTok, Shorts, stories) for any product, app, shop or service, with the user's own colours, logo, pictures, fonts and language (Arabic and other right-to-left languages included), words that write themselves in time with a voice-over, picture carousels, sound effects and a call to action. Use it whenever someone wants an ad, promo, reel or marketing video made or changed, or wants an earlier ad remade for another product or in other colours, even if they never say "video ad". Arabic requests too - اعمل إعلان، فيديو إعلاني، ريلز، إعلان لمنتج أو تطبيق، غيّر ألوان الإعلان أو المنتج. Not for editing filmed footage or for a still image only.
---

# Short video ad

One settings file, `ad.json`, describes the ad: colours, voice, scenes. `scripts/build.py` turns it into a video. To change the product, colours, words or speed, edit `ad.json` and build again; there is no need to write animation code.

This skill works in any assistant that can read files and run commands (Claude, Codex, Gemini CLI, Antigravity and others). `<skill>` below means the folder that holds this file.

The person is often not technical. If they ask what they can change, or want to do it themselves, give them `guide-ar.md` or `guide-en.md`. Reply in their language and dialect, in plain words. Talk about "the ad" and "the pictures", not about JSON or scripts, and do the technical steps yourself.

## 1. Collect what is needed

Look first at what they already sent. Ask for what is missing in one short message, and suggest an answer for each so that they can just say yes:

1. **Product**: what it is, who it is for, and the 2 to 5 things worth saying. Is something new, or on offer?
2. **Pictures**: product photos, app screenshots, logo. Use real ones. Product photos look best with the background removed.
3. **Colours**: theirs, or take them from the logo or packaging by looking at it. Two are enough: `background` and `accent`. On a strong background colour, pictures and icons in that same colour disappear: put them on white or recolour them.
4. **Voice**: a generated voice, their own recording, or text with sound effects only.
5. **Ending**: what should viewers do (download, order, visit, call) and where?

Go ahead with sensible defaults if they say "you choose".

Only state what the person told you or what is visible in their material. Do not invent prices, discounts, awards, ratings, reviews or health claims: an ad with a false claim harms them and their customers. If a picture is an illustration and not the real product, tell them.

For a well-known brand, ask whether they work for it or have its permission. If not, or if you do not know, make it a demo: put "unofficial demo" in the ad's own language in the `note` of every scene, leave out the official logo, slogans and offers, and say that it should not be published as the brand's own ad.

## 2. Write the words

- Aim for 20 to 30 seconds: 40 to 55 spoken words, 5 to 7 scenes. Short ads get watched to the end, and people nearly always ask for shorter.
- Open with a line about the viewer's life, not with the product name. Then the product, its best features one per scene, a fast list for the rest (`items`), what is new, and the call to action.
- Show the text to the person and get a yes **before** generating a voice. Changing words afterwards costs credits and time.

## 3. Get the voice

Use any speech tool that is available in the session (for example an ElevenLabs connector). If there is none, ask for a recording or build without a voice: `voice` is optional and the timing is then set automatically.

What makes the difference:

- **Pick native speakers of that language.** Foreign voices read with an accent that native listeners reject at once. Send 2 or 3 short samples of different voices and let the person choose. This settles taste early.
- **Arabic: write full diacritics** (تشكيل) in the text for the voice, and check every vowel, since one wrong mark changes the word. Ask whether they want fusha or their dialect. Write brand names the way they sound (جُوجِل بِلَاي) or in Latin letters. Leave diacritics off the on-screen text.
- Ask the tool for word timestamps and save them as `words.json`. If it gives none, transcribe the recording with a tool that returns word times.
- **Pronunciation is the most common complaint.** Write foreign brand names in their own letters (Vodafone, not فودافون) if the Arabic spelling is misread; for a dialect word, spell it the way it is said. When a word stays wrong, record only that sentence in 2 or 3 spellings (without marks, with marks, split) and keep the one whose transcript is right.
- **Do not claim that you heard it** unless you can really play audio. Check pronunciation by transcribing the real audio file and comparing it with the script (a transcript that merely echoes the prompt proves nothing). Tell the person that you checked the words only, and ask them to listen.
- Each generation costs their credits. Make few takes, never repeat a call just because its answer was slow, and say what was spent.
- If one sentence is wrong, record that sentence again in the same voice and put it in with `take`. Leave the rest alone: people get attached to a delivery they approved.
- Dialect means dialect all the way: colloquial words and short sentences, not fusha with a few changed endings.
- Clone a voice only if it is the person's own or they have permission.

## 4. Music (optional)

Ask whether they want music. They bring the song, or you make one with a music tool, or you write them a prompt for Suno or a similar site. **Read `references/music.md`** for prompts, and for landing the drop and the last hit on the right moment. The voice always comes first: if the build says that music covers the voice, lower it before you send anything.

## 5. Build

Make a working folder with the pictures, the voice and `ad.json`. **Read `references/config.md`** for every setting, with a complete example. Then:

```
python <skill>/scripts/build.py ad.json preview
```

This takes seconds and writes `build/preview.png` (a sheet of frames) and `build/mix.mp3` (the sound). Fix every line that starts with `PROBLEM`, then look at the sheet yourself:

- every picture is whole, not cut at the edge, and in the right scene
- text is centred, readable against the background, spelled correctly, with no letters missing from a custom font
- nothing important is hidden behind a popup

Send the preview to the person before the full build. A picture answers "do you like it?" better than a description, and changes are cheap at this point. When they are happy, or if they asked for speed:

```
python <skill>/scripts/build.py ad.json video
```

It draws 30 frames for each second, which takes one to three minutes for a 30 second ad. If your shell has a short time limit, run it in the background. Send the MP4, not a path. If only the voice level, music or effects change afterwards, the same command takes seconds, because the picture is reused.

Needs: `ffmpeg`, `node` with Playwright and Chromium, and Python `numpy scipy pillow`. The script says what is missing and how to install it. If the environment cannot run these, say so and suggest one that can run code; do not hand over a half-made ad.

## 6. Change requests

| They say | Change |
|---|---|
| Too fast / too slow | `voice.speed` in steps of 0.05; `scene_pause` for air between sentences. A single line: `speed` in that scene |
| Choppy, the sentence is broken up | `word_pause` 0.05, or a new `take` read in one breath |
| Voice or accent is bad | another native voice, samples first |
| Other colours / another product | `colors`, pictures and words; the structure can stay |
| Text crowds the picture, or the picture is small | split the text into `pages`: a page is written, erased, and the next takes its place |
| Too much movement | `energy` 0.5 |
| The voice is not clear / music too loud | halve `music.volume`; small steps are hardly noticed |
| Background sound is annoying | remove `music`; `sfx` 0.5 or 0 |
| More exciting | a faster song with a drop (`music.drop`), `energy` 1.3 |
| Another font | `fonts`: their file for `headline`, `body` and `body_bold`; then look for missing letters or marks |
| One word is mispronounced | a `take` for that scene only |
| Another background colour | `colors`, and check that pictures still stand out |
| Shorter | drop scenes and merge features into one `items` scene |

Change only what they asked for. Keep the earlier version by giving `name` a new number, so that they can go back.

## 7. Deliver

Send the MP4 with its length in seconds. Mention what applies:

- The button in the video is a picture and cannot be tapped, so the link goes in the caption or first comment.
- Apps cover the lowest part of the screen with their own buttons and captions, so keep key text higher up.
- Music and fonts need a licence that allows commercial use. The bundled font (IBM Plex Sans Arabic, Arabic and Latin) allows it. No music is used unless they supply it; free plans of music and voice sites often forbid commercial use.

Then offer to write the caption.
