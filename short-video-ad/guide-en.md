# What you can change in the ad

No code needed: tell your assistant in plain words. The last column is for people who prefer to edit `ad.json` themselves.

| Change | Say, for example | Place in `ad.json` |
|---|---|---|
| **Product** | "Make the same ad for a perfume, here are its photos" | `scenes`: words and pictures |
| **Colours** | "Navy background, gold highlights" | `colors`: `background`, `accent` |
| **Font** | "Use this font" and send the ttf or otf file | `fonts`: `headline`, `body`, `body_bold` |
| **Logo** | "Show the logo at the start and the end" | `logo`, and `"logo": true` in a scene |
| **Pictures** | "Swap the picture in scene three" | `media` or `items` in the scene |
| **Words on screen** | "Change the title to ..." | `text` or `pages`; `*word*` gets the accent colour |
| **Spoken words** | "Make it more casual" | `say`, with a new recording |
| **Voice** | "A calm male voice" or "my own voice" | `voice` |
| **A mispronounced word** | "Say it like this: ..." | `take` in that scene only |
| **Speed** | "A little slower" | `voice.speed`: 0.95 slower, 1.05 faster |
| **Music** | "Use this song" or "write me a Suno prompt" | `music` |
| **Music level** | "Lower the music, the voice is not clear" | `music.volume` |
| **Sound effects** | "No effects" | `sfx`: 0 |
| **Background pattern** | "Dots" | `pattern`: `stars` `dots` `grid` `waves` `lines` `none` |
| **Movement** | "Too much movement" | `energy`: 0.5 calmer, 1.3 stronger |
| **Price or offer** | "18 instead of 24" | `price` |
| **Last button** | "Write: Order now" | `button` |
| **Length** | "Make it 20 seconds" | number of scenes |

## To start

Copy, fill in, and send with your pictures:

```
Make a short ad for [product].
Best features: [1], [2], [3].
Colours: [colour] background, [colour] highlights.
Language: [language]. Voice: [my recording / generated / none].
Music: [my file / write me a prompt / none].
At the end people should [download / order / visit] at [place].
Show me the words before recording anything.
```

## Keep in mind

- Approve the words **before** a voice is made; each take costs credits.
- Listen to the ad yourself on a phone speaker. Most assistants check the words but cannot hear.
- The button in the video is a picture. Put the link in the caption.
- You need the right to use the font, music, pictures and voice commercially.
- An ad for a well-known brand without its permission stays marked as an unofficial demo.
