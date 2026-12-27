# Titles and finish

Titles and subtitles are real page text above the 3D canvas, so they stay sharp and lay out again for every size. They live in `titles.js`, with the copy in `film.json`.

### Titles

- Never repeat the subtitle. **[Ade]** The voice says "It took eighteen", the title says "18 months, due in 12".
- Three to five words. One title at a time.
- When the voice goes fast, the title adds the one or two words people missed.
- Numbers count up on the same event as the picture, one step for each hit.
- On screen at least 1.5 s, and longer than it takes to read twice.

A label can ride on a 3D object. Project the point and place the text there:

```js
const p = new THREE.Vector3(x, y, z).project(camera);
if (p.z < 1) label.style.transform = `translate(${(p.x + 1) / 2 * W}px, ${(1 - p.y) / 2 * H}px)`;
```

Read the position after `engine.render`, because that is when the size's own framing is applied. Hide the label when the point is behind the camera.

### Placement

| Size | Title | Subtitle | Subject |
|---|---|---|---|
| 9:16 | Top third, centred | About 74% down, above the app's buttons | Centre |
| 16:9 | Left third | Low centre | Right of centre |
| 1:1 | Top | Low centre | Centre, slightly low |

Safe zones, lyrics and other caption styles are in `text-compositions.md`.

### Subtitles

- Dark box, white text, key word in gold. It reads on any picture.
- Never two at once. `audio.py` ends each one before the next starts.
- Rules, caption files and other styles: `text-compositions.md`.
- A clean film without text: `node capture.mjs film 16x9 --clean`. It lands in its own folder.

### Fonts

Put the brand's font files in the film folder and load them with `@font-face` in `index.html`. The page waits for them before the first frame. Check the licence covers video. Don't commit licensed fonts to a public repo.

### Finish

The finish is in `engine.js`: filmic curve, light vignette, dark foot under the subtitles, fine grain. `look.exposure`, `look.foot` and `look.fade` can change over time.

- The foot stays small. It is there for the subtitle, not as a style.
- Grain hides banding in a smooth sky. Leave it on.
- Change one value, show both stills side by side.

### End card

- One line, one action, the logo from the official file.
- Nothing patterned behind the text.
- 16:9 puts logo and details side by side; 9:16 and 1:1 stack them.
- Hold it at least 3 s, with the music ending on it.
- Read phone numbers and addresses out loud against the source. They must match in every size and in every other film for the same client.
