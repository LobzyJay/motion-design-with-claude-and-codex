# Decisions before the final export

Go through this with the user before the full render, not after it. Every line here has a default, so the only questions to ask are the ones where the default is wrong. Write the answers in `docs/export-plan.md`.

### Ask these first

A wrong answer here means rendering again.

| Decision | Default | Ask when |
|---|---|---|
| Where will it play? | Phone, sound off at first | Always. Everything below follows from it |
| Which sizes? | 9:16 and 16:9 | Always. 1:1 and 4:5 only if a placement needs them |
| Burned-in captions? | On for social, a caption file for YouTube and websites | The film goes to television or a cinema |
| Which languages? | One | The audience isn't one |
| Frame rate? | 24 | It joins filmed footage or goes to television. Match them, often 25 |
| Resolution? | 1080p | A screen wider than two metres, or an archive |
| Hard deadline or length limit? | None | An advert slot. Slots are exact to the frame |
| Is every fact, price and name approved in writing? | No, until shown | Always |

### Picture

- [ ] Colour is BT.709, limited range, tagged. The starter does this
- [ ] Looked at on a phone at half brightness. Dark scenes turn to black outdoors
- [ ] Looked at on a second screen. One screen is never proof
- [ ] The first frame works as a still, because it shows before the film plays. No black opening
- [ ] The last frame holds, or loops cleanly to the first
- [ ] No banding in the sky after compression, checked on the export and not the frames
- [ ] Frame rate is the same from scene to file. Never change it at export

HDR is a separate job with its own grade. Don't tick the box because it is there.

### Sound

| Going to | Loudness | True peak |
|---|---|---|
| Web and social | -14 LUFS | -1.5 dBTP |
| European-style television | -23 LUFS | -1 dBTP |
| US-style television | -24 LKFS | -2 dBTP |

The station's own document wins. Ask for it.

- [ ] Makes sense with the sound off
- [ ] Makes sense with the picture off
- [ ] Voice is clear on a phone speaker
- [ ] No click at the first or last frame
- [ ] Music licence covers this use: paid ads, region, length of time
- [ ] The voice is AI. The user knows it, and knows whether the platform or client wants it labelled

### Text

- [ ] Every word read out loud from the export, not from the script
- [ ] Names, figures, phone numbers, web addresses match the source
- [ ] A phone number and address typed in and tested
- [ ] Platform template laid over a still from every size
- [ ] Legal and source lines on screen long enough to read
- [ ] QR code scans from another screen and holds about 4 s. It is no use on a film watched on a phone

### Thumbnail and cover

- [ ] Chosen on purpose. Never the frame the platform picks
- [ ] Reads at the size of a thumb: one object, three words at most
- [ ] The middle works as a square or 3:4 crop, because profile grids cut the edges
- [ ] Made at full size from the scene, not a screenshot of the video:

```bash
node capture.mjs stills 16x9 6.2 --clean --sub 32
```

### End card

- [ ] One action. Two actions is none
- [ ] Held at least 3 s after the last word
- [ ] Leaves space for the platform's own end buttons on YouTube, over the last 5 to 20 s
- [ ] Logo is the official file, at the right version
- [ ] Credits that a licence demands are there

### Accessibility

- [ ] Captions on everything with speech
- [ ] Small text has 4.5 to 1 contrast, large text 3 to 1
- [ ] Nothing flashes more than three times in a second. This can cause seizures, so fix it, don't warn about it
- [ ] Colour is never the only signal. The late floors are red and also counted
- [ ] The voice says what matters on screen, or a described version exists
- [ ] Post has a text description

From WCAG 2.1: https://www.w3.org/TR/WCAG21/

### Files

- [ ] `version` raised in `film.json`
- [ ] Old frames cleared with `--fresh`, so no test frame survives
- [ ] Enough disk for the render, twice over
- [ ] Master and small copies agreed, with the size limit for each

### The export plan

One row for each file, agreed before the render:

| File | Size | Captions | Goes to | Limit |
|---|---|---|---|---|
| `Film_v3_1080x1920.mp4` | 9:16 | Burned in | Reels, TikTok, Shorts | |
| `Film_v3_1920x1080.mp4` | 16:9 | `Film_v3.srt` | YouTube, website | |
| `Film_v3_1080x1920_HEVC_small.mp4` | 9:16 | Burned in | WhatsApp | Look it up |

### Last look

1. Full film once at full size, sound on.
2. Again on a phone, sound off.
3. Again listening only.
4. One person who hasn't seen it. Ask them what it said, not whether they liked it.
