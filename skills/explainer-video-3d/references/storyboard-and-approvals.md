# Storyboard and approvals

Full renders are slow and every note after one costs another. Spend the notes early, on things that are quick to change.

### The five approvals

| Step | Show | Ask | Cost of a change here |
|---|---|---|---|
| 1. Script | The script table and the analogy line | "Are these facts right, and is this the story?" | Minutes |
| 2. Model | Three stills of the actual 3D model | "Is this the approved design?" | Minutes |
| 3. Storyboard | Stills timed to the recorded voice | "Does each picture say what the voice says?" | An hour |
| 4. Hero shot | One finished shot, moving | "Is this the look and the energy?" | Hours |
| 5. Full film | Every size, with sound | "One listen, then it's final" | A full render |

**[Ade]** A full render was stopped because it used an earlier version of the building. A single still for step 2 would have caught it.

### Shot list

Write one row for every spoken beat.

| Field | Example |
|---|---|
| Line and time | L3, 5.0 to 6.8 |
| What changes | Six floors fall and stack |
| Cue word | "eighteen" |
| Camera | Rises from floor 12 to floor 20, still moving at the end |
| Exit | Camera passes through the top floor into the next scene |
| Treatment | Solid 3D (the shot before is line drawing) |
| Size notes | 16:9: tower right, title left |

Read down the "Exit" column. If two rows in a row say the same thing, change one. Read down "Treatment" too: a film that is all heavy 3D gets tiring, and a film that is all line drawing feels unfinished.

Exits that work: fly through an opening, an object grows to fill the frame, the drawing of the next thing starts on top of this one, the ground drops away, light floods the frame, a hard cut on a sound.

### Animatic

Record the voice first, then render one still for each shot at half size:

```bash
node capture.mjs stills 9x16 1.5 3.5 6.2 --scale 0.5
```

Hold each still for its line, put the voice under it and send that. Say clearly that it is a storyboard and that nothing moves yet, or the notes will be about movement.

### Unfinished models

Before planning shots, orbit the model and list what isn't finished: missing backs, blank interiors, placeholder trees. Put the list in the shot list and keep each item out of frame. Tell the user what is being hidden and why.

### Reading notes

- A small note means a small change. **[Ade]** "Slightly more curve in the sky" came back twice because the change was too big. Move it a little, show both versions.
- "Not enough movement" means the camera or the world isn't moving. A faster title doesn't answer it.
- Repeat every note back as a list with what you changed and where to look, in seconds.
- Change only what the note names. Anything else you want to improve goes in one line at the end as a suggestion.
