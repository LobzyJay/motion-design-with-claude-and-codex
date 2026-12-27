# Splats, helpers and ready-made skills

Checked on 27 December 2026 (owner, recent activity, licence). Install only with the user's go on their machine.

## Gaussian splats

A captured real place or object, rendered as millions of soft points. Good for real context around a modelled building, an interior flythrough, or a product captured from video.

| Tool | Use | Licence |
|---|---|---|
| Spark (`sparkjsdev/spark`, npm `@sparkjsdev/spark`) | Render splats inside a three.js scene, mixed with meshes, with correct sorting. Reads .PLY, .SPZ, .SPLAT, .KSPLAT, .SOG. Splats can be moved, recoloured and animated. | MIT |
| SuperSplat (`playcanvas/supersplat`) | Browser editor: crop, clean floaters, align and export splats | MIT |
| splat-transform (`playcanvas/splat-transform`) | CLI to convert and compress splat files | MIT |
| Original 3D Gaussian Splatting (`graphdeco-inria/gaussian-splatting`) | Training splats from photos; needs an NVIDIA GPU | Non-commercial research licence: not for client work |

```js
import { SparkRenderer, SplatMesh } from "@sparkjsdev/spark";
scene.add(new SparkRenderer({ renderer }));
const site = new SplatMesh({ url: "assets/site.spz" });
scene.add(site);
```

Splats and modelled geometry share one camera; check the splat's scale against a known size (a door, a car) before any move.

## react-three-fiber and Drei

When the project is React, Drei (`pmndrs/drei`, MIT) gives ready helpers: environment maps, soft shadows, text, camera controls, loaders. For a film, still drive everything from `t`: R3F's `useFrame` delta is wall-clock, so read a `t` you set from the capture instead.

## Path tracing

For a shot that needs path-traced realism, test `three-gpu-pathtracer` on one still before using it for a whole shot. It accumulates samples per frame, so each film frame costs many renders.

## Ready-made skills worth reading

| Skill | What it adds | Licence |
|---|---|---|
| 3Dviz Pro Max (`viettranx/3dviz-pro-max`) | A ten-step workflow for creative 3D scenes in three.js and Blender, recipes, and a capture helper so the agent checks real frames | MIT |
| HyperFrames (`heygen-com/hyperframes`) | Renders HTML compositions, including Three.js layers, to video; useful when the 3D shot sits inside a titled reel | Apache 2.0 |

Review any third-party skill before installing; it runs with Claude's access.
