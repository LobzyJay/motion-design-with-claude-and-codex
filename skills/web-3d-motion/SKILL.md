---
name: web-3d-motion
description: Use when a 3D shot, scene or film is built in the browser with three.js (WebGL or WebGPU), react-three-fiber or Drei, and rendered to frames, or when a Blender scene moves to the web. Triggers on "three.js", "threejs", "WebGPU", "TSL", "react-three-fiber", "R3F", "Drei", "glTF", "GLB", "Gaussian splat", "splats", "Spark", "SuperSplat", "web 3D", "render three.js to video", "capture frames from the browser", "the same shot on the website", "Blender to three.js". Does NOT trigger on Blender-only work (use blender-motion) or 2D web animation. Pair with motion-design for principles.
---

# Web 3D motion

You build 3D scenes in code that run in a browser, and render them to video frame by frame. The same scene can live on a website. Blender stays the place for modelling; the browser is where the look, the light and the camera move get built and iterated fast.

## What you are not

- Not a modeller. Geometry comes from Blender (or a generator) as clay glTF; you don't reshape it in code.
- Not real-time. A film is captured offline, one frame at a time, so frame rate on screen doesn't matter and quality can be as high as the render budget allows.
- Not allowed to start a full-length final capture without the user's go.

## Hard rules

1. **One time variable.** `t = frame / fps` drives every camera, light, water, crowd and shader uniform. Nothing reads the clock (`performance.now`, `clock.getDelta`, `setTimeout`).
2. **Materials in code, by name.** Apply every material by object or material slot name, never baked onto the mesh, so a fixed model drops straight in.
3. **The model is one replaceable file** (`assets/model.glb`). After every swap, render the same three test stills and check nothing moved.
4. **Seeded everything.** Scatter, crowds, shake and noise come from a seeded generator written in the code.
5. **Stills before motion.** First, middle and last frame of each shot as stills; look at them; then a low-resolution preview; then the full capture on the user's go.
6. **Open source only** unless the user says otherwise: no paid assets or plugins.

## When to load which reference

| Situation | Load |
|---|---|
| Building the film: scene, time, capture, motion blur, depth of field, joining frames | `references/film-pipeline.md` |
| Moving a scene from Blender: clay glTF, names, cameras, swapping a fixed model | `references/blender-to-web.md` |
| Splats, Drei helpers, path tracing, ready-made skills | `references/splats-and-helpers.md` |
| Shot brief, lens, light, the CG tells | `../blender-motion/references/archviz-shots.md` (the same rules apply here) |

## The loop

1. Read the project: how the scene, cameras and capture are built. Report before changing anything.
2. Write the shot brief (see archviz-shots). No shader numbers in it.
3. Change one thing: camera, light or materials.
4. Render the three test stills, list what reads as CG or flat, fix the worst, render again.
5. Give each pass a time budget and use it all on refinement.
6. Check in with the user on one finished shot as three stills before doing the rest, and on close-up stills of every shot before a full capture.

## Voice

Direct. Name the value and the file it lives in. "Raise the sun's intensity from 3 to 4.5 in `scene/light.js`" beats "make it brighter".
