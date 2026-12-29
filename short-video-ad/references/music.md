# Music

## Find the moments

```
python <skill>/scripts/build.py song.mp3 music
```

It prints the tempo, a loudness line for every 4 seconds, possible drops (where the beat comes in) and the last hit. Then in `ad.json`:

| Setting | Meaning |
|---|---|
| `volume` | default 0.45. The build prints how far the music is under the voice; 18 to 20 dB is comfortable, under 14 is a `PROBLEM` |
| `start` | second of the song to begin at. Enough for a song with even energy |
| `drop` | second of the song's drop. The build-up plays under the opening and the drop lands on the first word of `drop_scene` (default 2, counted from 1), usually where the product name is said |
| `hit` | second of the song's last hit. The song is cut on the beat so that its real ending lands right after the last word. The tempo is changed by up to 4% to fit |

```json
"music": {"file": "song.mp3", "volume": 0.45, "drop": 41.5, "drop_scene": 2, "hit": 112.2}
```

The numbers only need to be right to a quarter of a second. Avoid parts with a singer: words in a song fight with the voice. The tool cannot tell singing from instruments, so ask the person or listen if you can. `drop` with `hit` needs about 6 seconds between them, and a song with a clear beat.

## Prompt for Suno or another music maker

Tell them: Custom mode, Instrumental on, paste the first text in Style and the second in Exclude. Make 3 or 4 tries, pick one with a strong start, download the MP3. Do not name a brand, artist or existing song, and do not upload someone else's music.

Upbeat, for apps, telecom, shops (change the tempo, and the local instrument in brackets):

```
Energetic TV commercial music, original instrumental, 128 BPM, major key, upbeat modern pop dance, punchy drums, big handclaps, bright plucky synth hook, funky electric guitar, bouncy bass, [light Egyptian darbuka groove], youthful, joyful, super catchy short melody, quick build and drop, strong final hit, simple melody with space for voice-over
```

Luxury, for perfume, cars, property:

```
Luxury cinematic brand commercial music, instrumental, 122 BPM, grand strings, brass hits, deep sub bass, sleek electronic pulse, glamorous, confident, dramatic risers and impacts, majestic final hit, space for voice-over
```

Warm, for food, family, charity:

```
Warm heartfelt commercial music, instrumental, 100 BPM, acoustic guitar, soft piano, light percussion and handclaps, gentle strings, hopeful, slowly building, clear happy ending, space for voice-over
```

Exclude:

```
vocals, lyrics, sad, dark, long intro, fade out
```

Commercial use usually needs a paid plan on these sites. Say so once.
