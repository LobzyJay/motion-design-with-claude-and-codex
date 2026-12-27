# Export and checks

### Set up once

```bash
cp -r starter my-film && cd my-film
npm install                    # three and puppeteer-core
python3 -m pip install numpy   # ffmpeg must be installed too
```

`capture.mjs` looks for Chrome in the usual places. Set `CHROME` when it is somewhere else. On a machine with no graphics card, add `SOFTWARE_GPU=1`. Inside a container that runs as root, Chrome also needs `CHROME_ARGS=--no-sandbox`; leave that off everywhere else.

Then make the demo film once, before changing anything:

```bash
python3 audio.py draft && python3 audio.py mix      # no credits, silent until a voice is recorded
node capture.mjs film 1x1 --workers 3 --sub 2 && python3 export.py 1x1
```

The checker will report the loudness, because there is no voice yet. Everything else has to pass.

### Render

Settle `pre-export-decisions.md` and get the user's go, then render in this order:

```bash
node capture.mjs film 9x16 --scale 0.5 --sub 2 --from 4 --to 7     # quick look at one part
node capture.mjs film 9x16 --workers 3 --sub 16 --fresh            # the real one
```

| Option | Meaning |
|---|---|
| `--sub` | Moments averaged into a frame. 2 to preview, 8 to review, 16 for delivery |
| `--workers` | Browsers at once. Start at 3 and watch memory |
| `--from`, `--to` | Seconds. Render only the part that changed |
| `--scale` | 0.5 for previews |
| `--fresh` | Deletes that size's old frames first |

A stopped render carries on from where it was. That is also the trap: after changing the scene, old frames stay and mix with new ones. Use `--fresh` after any change to the look, the size or the timing, and after a preview.

Keep the render somewhere you can see its progress. **[Ade]** Renders left in the background of an agent session have stopped without a word.

Time ten frames at full quality and multiply before promising a delivery time. On four processor cores with no graphics card, the nine-second demo takes about a minute and a half for each size at `--sub 8 --workers 3`. A detailed 57-second film took 40 to 90 minutes.

### Sizes

`film.json` holds `framing` for each size: `[time, lens multiplier, shift x, shift y]`. The camera path is shared and the framing moves the subject to make room for the title.

- "2:2" means 1:1. "Vertical" means 9:16.
- Look at stills of every shot in every size before the full render. A new size always breaks at least one title.
- Never crop, and never fill the sides with blur.

### Export

```bash
python3 export.py 16x9 9x16 1x1
```

It refuses to run with a missing frame, corrects Chrome's JPEG colour to video colour, encodes H.264, then checks the finished file.

| Check | Passes at |
|---|---|
| Size and frame count | Exact |
| Single odd frame | None. These are one-frame flashes, easy to miss by eye |
| Black frames | None you didn't plan |
| Loudness | -14 LUFS, within 1 |
| True peak | -1 dBTP at most, aim for -1.5 |

The checker can't judge the picture. Open the contact sheet, then watch the whole film once at full size. Look for: titles over the subject, subtitles over the base of an object, text cut by the edge, the same exit twice.

Smaller copies: `file-size.md`.

### Handover

| Give | Why |
|---|---|
| One H.264 film for each size | Plays everywhere |
| The `.srt` and `.vtt` files | Platform and website captions |
| Clean versions without text, if asked | Other languages |
| `audio/` with voice lines, effects and music | Paid for, and the timing depends on them |
| `film.json`, `scene.js`, models, fonts | A later size or a changed line needs all of them |

Folders, versions and backups: `files-and-versions.md`. **[Ade]** When models and fonts stayed on a temporary machine, the next size began with a rescue.
