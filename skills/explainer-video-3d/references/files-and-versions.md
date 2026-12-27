# Files and versions

A film gets reopened: a new size, a changed phone number, another language. File management is what makes that an hour instead of a rebuild.

### One folder for each film

```text
Client_Film/
  film.json          script, timings, captions, framing, version
  scene.js           the film itself
  assets/            models, textures, logo files as received
  fonts/             font files and their licence
  audio/             voice lines, effects, music, caption files
  audio/old/         earlier takes, moved here by audio.py
  frames/            rendered frames. Can always be made again
  exports/           finished films, one version after another
  docs/              brief, approved script, sources, licences, notes
```

### Four kinds of file

| Kind | Examples | Rule |
|---|---|---|
| Source | `film.json`, `scene.js`, models, logos | Back up daily. Never edit the only copy |
| Paid for | Voice takes, effects, music, stock | Back up on the day. Making them again costs money and gives a different take |
| Render | `frames/`, `node_modules/`, `mix.wav` | Never back up. Delete when the film is delivered |
| Export | `exports/*.mp4` | Keep every version the client has seen |

### Names and versions

```text
Project_Film_v3_1080x1920.mp4
Project_Film_v3_1080x1920_HEVC_small.mp4
Project_Film_v3.srt
```

- `export.py` takes the number from `version` in `film.json` and refuses to write over an existing film. Raise the number for anything that leaves your machine.
- Every size and caption file of one release carries the same number.
- No "final", "final2", "new" or dates in place of a version.
- Letters, numbers, underscores and hyphens only. Spaces and accents break scripts and uploads.
- Write one line for each version in `docs/changes.md`: number, date, what changed, who asked.
- Mark the approved version there. "Approved: v3, by the client, 14 March" ends arguments.

### What stays out of the repo

| Keep out | Why | Where it goes |
|---|---|---|
| `frames/`, `node_modules/`, `exports/` | Large, and can be made again or belong in delivery storage | Local disk, shared drive |
| API keys, `.env` | Anyone can spend the credits | Environment or a password manager |
| Licensed fonts, music, stock | The licence rarely allows sharing the file | Shared drive |
| Client models, prices, names | A public repo is published for good, even after deleting | Private storage |
| Single files over 50 MB | GitHub warns at 50 MB and refuses over 100 MB | Shared drive or Git LFS |

The starter's `.gitignore` covers frames, exports, mixes, `audio/music.*`, `fonts/` and `.env`. Voice lines are not ignored: commit them to a private repo, and never to a public one without the voice owner's yes.

Look before the first commit:

```bash
git status --short
git ls-files -o --exclude-standard -z | xargs -0 du -h | sort -h | tail
```

### Disk space

Frames are the biggest folder. Work it out before a long render: seconds x frame rate x the size of one frame x the number of sizes. Check the free space with `df -h .` and keep twice that.

Delete frames only when all three are true: the export passed its checks, the client approved it, and `film.json`, `scene.js`, assets and audio are backed up.

### Sending films

- Send a link or a file attachment, never through a chat that compresses video. In WhatsApp, attach it as a document.
- Say which file is for what: "master for editing", "small copy for WhatsApp".
- Open the uploaded copy once from another device before sending the link.
- Check who can open the link. A public link to an unreleased film is a leak.

### Closing a job

- [ ] Every size, caption file and clean version is in the delivery folder
- [ ] `film.json`, `scene.js`, assets, fonts and audio are in shared storage
- [ ] Licences for music, stock and fonts are in `docs/`
- [ ] Models used in the film are the approved ones, with the date
- [ ] Somebody else could render the film from this folder alone. Try it once
