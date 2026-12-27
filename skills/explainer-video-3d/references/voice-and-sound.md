# Voice and sound

The voice is recorded before anything is animated, because its word times drive the film. ElevenLabs facts here were checked against its documentation on 27 December 2026. Check the models page again before a new film: https://elevenlabs.io/docs/overview/models

Marks: **[Ade]** is something learned on Ade's own films.

### Commands

```bash
python3 audio.py draft        # estimated word times, no credits spent
export ELEVENLABS_API_KEY=... # keep it in the environment, never in a file
python3 audio.py voice        # records only lines not recorded yet
python3 audio.py voice L3     # records L3 again, and is charged again
python3 audio.py align L2 take.wav   # your own recording or a sung line, also charged
python3 audio.py sfx          # makes only effects that don't exist yet
python3 audio.py timeline     # rebuilds timeline.json after moving a line
python3 audio.py mix          # audio/mix.wav
```

Keep the recorded lines in version control or shared storage. They cost money and the timing depends on those exact takes.

### Choosing the voice

Pick three voices, record the same two lines with each and let the user choose. Test the hardest line, the one with a name or a figure in it. Get the user's yes on the credits first.

Clone a voice only when its owner has agreed.

### Writing for ElevenLabs

| Want | Write |
|---|---|
| A tone | A tag in square brackets, `[warmly]`, only where the delivery changes |
| A pause | `[pause]` or an ellipsis. Eleven v3 ignores `<break>` |
| A stressed word | Put it last in the sentence |
| A pace | Shorter sentences. v3 has no speed setting |
| A name said right | Phonetic letters between slashes, or a respelling, tested on one line |

The starter removes tags from the subtitles, and the tag's own time from the word times.

### What the starter calls

| Job | Endpoint | Settings that matter |
|---|---|---|
| Voice with word times | `POST /v1/text-to-speech/:voice_id/with-timestamps` | `model_id` `eleven_v3`, `stability`, `similarity_boost` |
| Sound effects | `POST /v1/sound-generation` | `duration_seconds` 0.5 to 30, `model_id` `eleven_text_to_sound_v3` |

The voice reply holds the audio and a start and end time for every character. `audio.py` turns characters into words.

If a call fails, read the error before doing anything. The script never repeats a call by itself. A second call is a second charge.

### Fitting the film

`audio.py` prints a `CHECK` line when a line runs over its window or into the next one. Fix it in this order: shorten the copy, move the next line, lengthen the film. Never stretch the audio.

Leave 0.3 to 0.6 s between lines and a full second before the turn. A film with no silence feels like an advert.

### Sound effects

- One concrete sound to a prompt: "Heavy concrete slab dropping onto concrete, deep short thud, close, dry". No picture or film words such as "cinematic".
- Use an effect only where something visible happens.
- Tie it to the event: `{ "file": "slab", "event": "late_floors" }`. The script finds the loudest moment in the file and lands that on the picture.
- Keep effects well under the voice: -14 to -20 dB peaks in `film.json`.

### Music

- Choose it with the user before the mix. Send three search terms for a stock library, with tempo and mood, or a licensed track. Save it as `audio/music.wav`.
- Full from the first second and steady all the way. **[Ade]** Planned dips and filter sweeps were rejected.
- 7 dB under the voice, set by `music_db`. **[Ade]** 3 to 4 dB under was too loud.
- "Too strong" means too much drum and brass. Change the track, not the level.
- A track used on the last film gets noticed. Pick another.
- Give the track its own ending on the last card. A fade in the middle of a phrase sounds like a mistake.

### Levels

| Measure | Target |
|---|---|
| Loudness | -14 LUFS |
| True peak | -1.5 dBTP |
| Music under voice | 7 dB |

Then ask the user for one listen on a phone and one on headphones. Name what to listen for: names, figures, any click between lines.
