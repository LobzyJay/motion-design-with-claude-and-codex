# File size

A master is for keeping. A small copy is for sending. Make the master first, then shrink it, and never the other way round.

### Shrink a finished film

```bash
python3 export.py --shrink exports/Film_v3_1080x1920.mp4              # as small as it goes and still looks the same
python3 export.py --shrink exports/Film_v3_1080x1920.mp4 --mb 15      # has to fit under 15 MB
python3 export.py --shrink exports/Film_v3_1080x1920.mp4 --mb 15 --h264   # same limit, plays on old devices
```

It compares the copy with the master and prints a similarity score. 1 is identical, and under 0.98 it asks you to look. The master is never touched.

Measured on the nine-second 9:16 demo, whose master is 29.9 MB:

| Copy | Size | Similarity |
|---|---|---|
| HEVC, no limit | 4.3 MB | 0.984 |
| H.264, 5 MB limit | 5.0 MB | 0.981 |
| HEVC, 3 MB limit | 2.9 MB | 0.983 |

The demo is simple. **[Ade]** A detailed 57-second film went from 180 MB to 104 MB at 0.985.

The score misses what people notice first: banding in a smooth sky, smeared grain, soft edges on small text. Compare a dark frame, a fast frame and a frame with small text at full size.

### Pick the codec

| Codec | Choose it when | Avoid it when |
|---|---|---|
| H.264 | It has to play everywhere. Default for every upload | |
| HEVC (H.265) | Sending to modern phones and Macs, archiving a smaller copy | Websites, old laptops, office screens |
| AV1 | A website you control, with H.264 beside it as a fallback | Sending a file to a person |
| ProRes | Handing over to an editor or a television station | Anything online |

HEVC needs the `hvc1` tag to open on Apple devices. The starter sets it.

### Quality or a size limit

| | Constant quality (CRF) | Two passes to a size |
|---|---|---|
| You choose | How good it looks | How big it is |
| Size | Whatever it takes | Lands just under the limit |
| Use for | Masters and general copies | An upload form or inbox with a limit |

CRF: a lower number is better and bigger. The starter uses 15 for the H.264 master, 18 for a small H.264 copy and 20 for HEVC. The same number does not mean the same quality in both codecs.

The sum behind a size limit:

```text
video kbps = limit in MB x 8000 / seconds - audio kbps, less 4% for safety
15 MB, 60 s, audio 160 = 1760 kbps
```

If the answer is under about 1500 kbps for 1080p, go down to 720p. A clean small picture beats a blocky large one.

### What makes a film heavy

Try these in order. The first ones cost nothing you can see.

1. **Grain.** The biggest one. In the 1:1 demo, turning grain off took the H.264 master's picture from 18.7 MB to 3.4 MB. The HEVC copy stayed at about 2.5 MB either way, because at that setting it smooths the grain away. Set `look.grain` in `scene.js`: 0.018 by default, 0.008 for a light film, 0 only if the sky shows no banding.
2. **The preset.** `slow` gives a smaller file than `fast` at the same quality. It only costs time.
3. **Audio.** 320 kbps for the master, 160 to 192 for a copy. Under 128 the music suffers.
4. **Resolution.** 1080p is enough for phones. Render 4K only for a big screen or an archive.
5. **Frame rate.** 24 or 25 is lighter than 60 and looks right for documentary work.
6. **Length.** Cutting five seconds saves more than any setting.

Never shrink a film twice. Each pass adds damage: in the test, shrinking a 4.3 MB copy again made it 5.0 MB.

### Upload settings by platform

Platforms compress everything again, so give them a clean, generous file. Send the master, not the small copy.

| Platform | Published settings |
|---|---|
| YouTube, 1080p at 24 to 30 fps | 8 Mbps video, AAC stereo at 384 kbps, 48 kHz, MP4 with fast start, BT.709 |
| YouTube, 1080p at 48 to 60 fps | 12 Mbps |
| YouTube, 4K at 24 to 30 fps | 35 to 45 Mbps |
| TikTok ads | 500 MB at most, up to 10 minutes, at least 540x960 for vertical |

Read on 27 December 2026 from https://support.google.com/youtube/answer/1722171 and https://ads.tiktok.com/help/article/video-ads-specifications. Look up Instagram, LinkedIn and WhatsApp limits on the day of the upload, because they change and differ between accounts. Never quote a limit from memory.

### Sizes to aim for

| Going to | Aim for, one minute at 1080p |
|---|---|
| Master, kept | 150 to 300 MB |
| Upload to social | 60 to 200 MB |
| Client review link | 30 to 60 MB |
| Chat or email | The limit of that service, less 10% |
| Website background loop | Under 5 MB, 10 s, no sound, 720p |

These are working targets, not platform rules.

### On a website

- Fast start is on in every starter export, so the film plays before it has finished loading.
- Set a poster image, so the page isn't blank.
- `preload="metadata"` unless it is the first thing on the page.
- Serve a 720p file to phones.
