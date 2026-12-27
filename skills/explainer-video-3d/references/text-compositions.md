# Text compositions

Every kind of text in a film has its own job, timing and place. Decide which ones this film needs before laying anything out. Titles and the finish live in `titles-and-finish.md`.

Caption rules marked **[N]** follow the Netflix Timed Text Style Guide for US English, read on 27 December 2026: https://partnerhelp.netflixstudios.com/hc/en-us/articles/217350977-English-USA-Timed-Text-Style-Guide

### Which text is which

| Text | Job | Timing comes from |
|---|---|---|
| Subtitles | The spoken words, for people who hear or don't have sound on | Voice word times |
| Captions (SDH) | Speech plus the sounds that matter, for deaf and hard of hearing viewers | Voice word times and events |
| Lyrics | Sung words, felt as part of the picture | Aligned song |
| Word by word | Speech as rhythm, one to three words at a time | Voice word times |
| Title | One fact the voice doesn't say | The event it belongs to |
| Label | Names a thing in the 3D world | On screen as long as the thing is |
| Lower third | Who is speaking or where we are | 0.5 s after the cut, held 3 to 4 s |
| Quote | Somebody's exact words, with their name | Read twice at a calm pace |
| List | Two to four items, arriving as each is spoken | One cue word for each item |
| Counter | A number that changes with the picture | The same event as the picture |
| Source line | Where a figure comes from | As long as the figure |
| Legal line | Conditions on a claim | Long enough to read in full |
| Credits | Music, map, footage, people | End card |

Never more than two of these at once. When subtitles are on, that leaves room for one more.

### Caption styles in the starter

Set in `film.json`. `all` covers every size, and a size name overrides it:

```json
"captions": { "all": "subtitle", "9x16": "lyrics", "16x9": "none", "top": { "9x16": 0.74 } }
```

| Style | Looks like | Use it for |
|---|---|---|
| `subtitle` | Dark box, gold key word | Explainers. The default |
| `lyrics` | The whole line waits, each word lights as it is sung, next line below | Songs |
| `word` | One to three big words | Short, fast social cuts. Tiring after 30 s |
| `none` | Titles only | A size that ships with a caption file |

`top` is the height as a fraction of the frame.

### Getting the word times

| You have | Run |
|---|---|
| A line to be read by ElevenLabs | `python3 audio.py voice` |
| Your own recording, or a sung line | `python3 audio.py align L2 take.wav` |
| Nothing yet | `python3 audio.py draft` |

`align` sends the recording and its script text to ElevenLabs forced alignment and gets the time of every character. It is charged. The text has to match what was said, word for word. The older take moves to `audio/old`.

For a song, send the vocal on its own without the band where you can, then put the full song in as `audio/music.wav`. Split long lyrics into one `line` in `film.json` for each sung line. Check held notes by eye: a word that is held for two seconds should stay lit for two seconds.

Lyrics belong to somebody. Get the right to show them, which is separate from the right to use the recording.

### Subtitle rules

| Rule | Value |
|---|---|
| Characters on a line | 42 at most **[N]** |
| Lines | 2 at most, one is better **[N]** |
| Reading speed | 20 characters a second at most **[N]** |
| Shortest | 5/6 of a second **[N]** |
| Longest | 7 s **[N]** |
| Social film | About five words to a card |

`audio.py` prints a `CHECK` when a subtitle is too fast to read. Fix it in the script: say less.

- Break after punctuation, before "and", "but", "to". Never between a first and last name, or a number and its unit.
- Proofread names, figures and brand words against the script, not by ear.
- Subtitles never cover text that is already in the picture. Move the title, not the subtitle.
- Captions for deaf viewers describe sound in brackets, in lower case: `[slabs crash down]`. Only sounds that carry the story **[N]**.
- Lyrics in a caption file sit between music notes: `♪ words ♪`. The starter adds them when the style is `lyrics`.

### Burned in or a separate file

| | Burned in | Separate SRT or VTT |
|---|---|---|
| Viewer can turn it off | No | Yes |
| Your font and colour | Yes | No |
| Search and translation | No | Yes |
| Changing a word later | New render | New text file |
| Use for | Reels, TikTok, Shorts, WhatsApp, screens in public | YouTube, LinkedIn, websites, television |

Never both on the same post, or the words appear twice. For a platform with its own captions, render `--nocaptions`, which keeps the titles, and upload the file beside it.

`audio.py` writes `audio/subtitles.srt` and `audio/subtitles.vtt`. Use SRT for platforms and VTT for a video on a website. Uploading the file beats automatic captions, because those get names and figures wrong.

### Safe zones

Apps cover the edges of a vertical film with buttons, names and captions.

| Where it goes | Keep clear |
|---|---|
| 9:16, organic post | Top 14%, bottom 20%, right-hand 15% in the lower half |
| 9:16, paid ad on Reels | Top 14%, bottom 35%, 6% each side. Set `top` to about 0.58 |
| 9:16, Stories | Top 14%, bottom 14% |
| 1:1 and 4:5 | 5% all round |
| 16:9 | 5% all round, and nothing small in the bottom 10% where the player bar sits |

These are working margins, not official figures, and they move with every app update. TikTok's own help page gives no fixed number and offers template files instead. Download the platform's current template, lay it over a still in each size and look. Post once to a private account when the job is important.

### Fonts for moving text

| Text | Size on a 1080-wide frame |
|---|---|
| Title | 80 to 110 px |
| Lyrics | 60 to 70 px |
| Subtitle | 44 to 50 px |
| Smallest line anyone must read | 30 px |

- Two families at most: one for titles, one for everything else.
- Medium or bold for anything small. Thin type breaks up when the platform compresses it.
- Figures that count up need equal-width digits, or the line shakes: `font-variant-numeric: tabular-nums`.
- Check the font has every character: ₦, é, ọ, ♪, curly quotes. A missing one falls back to another font without a warning.
- White on a bare picture is not readable everywhere. Use a box, a soft dark band or a darker part of the picture. Contrast is 4.5 to 1 for small text and 3 to 1 for large.

### Moving text

- Arrive in 0.2 to 0.5 s, leave faster than you arrived.
- Text appears with the word or a touch before it. Late text feels broken; early text gives the line away.
- One way of arriving for each kind of text, all through the film.
- Text people have to read stays still. Move the world behind it.

### Other languages

- Keep all copy in `film.json`, so a language is a copy of that file and a new set of voice lines.
- Translated lines often run longer. Leave room, and re-time from the new voice.
- Right-to-left scripts need the layout mirrored, not only the words.
- A native speaker reads every line on screen before the render.
