# Scene and camera

The starter renders with three.js in headless Chrome. `engine.js` holds the camera, blur and finish and stays the same from film to film. `scene.js` is the film and gets rewritten each time.

For capture basics, glTF handover and depth of field, load `../../web-3d-motion/references/film-pipeline.md` and `blender-to-web.md`. This file covers what an explainer adds.

### The shape of scene.js

Build everything once, return a function of time:

```js
export async function buildScene(engine, film, time) {
  const { THREE, scene, setCamera, look } = engine;
  const drops = time.events.late_floors;      // seconds, from the recorded voice
  // build meshes here, once
  return function update(t) {
    // set every position, colour and opacity from t. Never add to the last value
    setCamera(path(cam, t));
  };
}
```

`x += speed` breaks the film: frames render in several browsers at once and out of order.

### Events

An event is a moment the voice, the picture and the sound share. Name it once in `film.json`:

```json
"late_floors": { "cue": "eighteen", "offset": 0.0, "every": 0.16, "count": 6 }
```

`cue` is a word in the script. Record the line again and the floors, the counter and the thuds all move with it. When the same word is spoken twice, add `"line": "L3"`.

Movement leads up to an event and arrives on it. A falling floor starts 0.4 s before and lands on the time.

### One flying camera

Camera keys are `[time, position x y z, look-at x y z, lens angle, roll]`. The path is smooth through every key, so the camera never stops between shots.

- Put keys where the subject changes, two to three seconds apart. More keys make it wobble.
- Always be travelling: rise, orbit, push through, pull back. Change the type of move at each beat.
- Leave the shot while still moving. A stop reads as a slide.
- Roll stays under 3 degrees.
- Keep buildings and trees off the camera's own path. The starter leaves the camera side of the city empty.

**[Ade]** The note "I'm not seeing camera movement" came from stills with a slow zoom. Parallax is what people read as 3D: something near has to pass something far.

### Drawing, then solid

The film's signature move: an object draws itself in lines, then turns into a solid.

1. Lines from the real edges, using `LineSegments2` so they have thickness.
2. A clipping plane rises and reveals them from the ground up.
3. Solid parts arrive floor by floor, each 0.09 s after the last.
4. The lines fade after the solid is in place, never before.

Set line thickness from the short side of the frame, or it doubles in 16:9.

### Things that build

| The voice says | The world does |
|---|---|
| A total | Parts stack until the total is reached, with a counter on screen |
| A delay | Extra parts arrive after the thing looked finished |
| A share | One object splits, and the part in question lifts out |
| A process | The camera travels along it, one station to a step |
| A place | Rise from street level until the map makes sense |
| Before and after | The same camera path, with the world changing around it |

### Light

- One warm sun with shadows, one cool sky light. That is enough for an explainer.
- Sky and haze share one colour, so the horizon melts away.
- Keep the haze thin. **[Ade]** Brown haze over everything came back as a note; contrast fixed it.
- Window glow stays even across a building. One bright or red block draws the eye to nothing.
- Save the accent colour for the one thing the film is about.

### Map data

A city built from OpenStreetMap data needs "© OpenStreetMap contributors" on the end card or beside the film.
