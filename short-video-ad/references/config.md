# ad.json reference

Paths are relative to `ad.json`. Unknown settings stop the build with a message, so typos are caught.

## Contents
Whole ad · Voice · Scenes · Rules that prevent problems · Full example

## Whole ad

| Key | Meaning |
|---|---|
| `name` | file name of the video |
| `colors` | `background`, `accent` (hex). Optional: `glow` (lighter tone of the background), `text`, `on_accent` (text on the accent). Missing ones are worked out, for dark and light backgrounds. Hard-to-read pairs are reported as `PROBLEM` |
| `pattern` | `none` (default), `stars` (Islamic eight-point), `dots`, `grid`, `waves`, `lines` |
| `logo` | picture, used by scenes with `"logo": true` |
| `fonts` | `headline`, `body`, `body_bold` (ttf/otf/woff2). Default covers Arabic and Latin. For other scripts supply a font |
| `direction` | `rtl` or `ltr`; detected from the words |
| `energy` | strength of flashes and zooms, 0 to 1.5, default 1 |
| `sfx` | volume of sound effects, 0 to 2, default 1 |
| `music` | `{"file": "song.mp3", "volume": 0.45}`; goes down under the voice by itself. Off by default. Optional: `start` (second of the song to begin at), or `drop`, `drop_scene`, `hit`: see `music.md` |
| `end_hold` | seconds the last scene stays after the voice, default 1.9 |
| `scenes` | list, see below |

## Voice

```json
"voice": {"file": "voice.mp3", "words": "words.json", "speed": 1.0, "scene_pause": 0.3, "word_pause": 0.12}
```

- `words`: a list of `{"text","start","end"}` in seconds, or any JSON that holds such a list under `"words"` (ElevenLabs and Whisper output work as they are). Tags such as `[excited]` are ignored. Without it word times are only estimated.
- `speed`: 0.95 is slightly slower, 1.05 slightly faster. Pitch does not change.
- Pauses are evened out to `scene_pause` between scenes and at most `word_pause` inside them.
- Leave `voice` out for an ad with text and effects only.

The spoken words of all scenes, in order, must be the recording's words.

## Scenes

A scene stacks the parts you give it, top to bottom. With a picture, the text goes on top and the picture fills the rest, always whole. Without one, everything is centred.

| Key | Meaning |
|---|---|
| `say` | words spoken in this scene. If left out, the on-screen text is used |
| `text` | list of lines on screen. `*word*` gives the accent colour |
| `pages` | list of `text` lists shown one after another in the same place |
| `logo` | `true`, a path, or `{"src","height"}` |
| `badge` | small pill on top, such as "New" |
| `small` | small line above the title |
| `chips` | up to 5 short labels that light up one by one: `"Fresh"` or `{"label","icon": emoji}` or `{"label","image"}` |
| `media` | `{"image"}` or `{"images": [...]}` (changes through the scene). `frame`: `phone` for app screens, `card` for photos (default), `none` for cut-out products. `wide: true` for landscape. `tap: [x%, y%]` shows a finger tapping at each change |
| `items` | fast carousel: `[{"say","title","image","frame"}]`. Not together with `text`, `pages` or `media` |
| `popup` | card that drops over the picture: `{"title","body","image","word","until","top"}`; with only `image` the picture itself drops in |
| `price` | `"$18"` or `{"now","was","word"}` |
| `button` | `"Order now"` or `{"text","sub","image","word"}`; `image` for an official store badge file |
| `note` | small print |
| `speed` | extra speed for this scene, multiplied with `voice.speed` |
| `take` | `{"file","words"}`: use this scene's words from another recording. The words are found and the loudness matched. The way to repair one mispronounced sentence |

`word` is the position of the spoken word in the scene, counted from 0, at which the part appears. `until` is the word at which it leaves.

## Rules that prevent problems

- Two lines of up to about 18 characters beside a picture. Longer: use `pages`.
- A page needs about a second of speech, or it is gone before it is read.
- 3 to 6 `items`, each spoken in at least half a second.
- On-screen text may differ from `say`; it is then spread evenly over the speech. With the same number of words, each word appears exactly as it is spoken.
- Languages written without spaces (Chinese, Japanese, Thai): put spaces between word groups in `say` and `text`.
- Use pictures at least 800 px on the long side.

## Full example

```json
{
  "name": "dawn-coffee-1",
  "colors": {"background": "#F6E7D3", "accent": "#B4431C"},
  "pattern": "waves",
  "logo": "logo.png",
  "voice": {"file": "voice.mp3", "words": "words.json"},
  "scenes": [
    {"text": ["Your *morning* deserves", "better *coffee*"], "logo": true,
     "chips": [{"icon": "☕", "label": "Fresh"}, {"icon": "🌱", "label": "Organic"}]},
    {"say": "Meet Dawn, roasted in small batches every week", "badge": "New",
     "pages": [["Meet *Dawn*"], ["Roasted in small", "batches *every week*"]],
     "media": {"image": "bag.png", "frame": "none"}},
    {"small": "Pick yours", "items": [
      {"say": "House blend", "title": "House Blend", "image": "house.png", "frame": "none"},
      {"say": "Dark roast", "title": "Dark Roast", "image": "dark.png", "frame": "none"},
      {"say": "And decaf", "title": "Decaf", "image": "decaf.png", "frame": "none"}]},
    {"say": "Order today and taste the difference", "logo": {"height": 380},
     "text": ["Taste the *difference*"], "button": {"text": "Order today", "sub": "dawncoffee.example", "word": 0}}
  ]
}
```
