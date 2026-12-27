# Blender to the web: the clay handoff

The model is fixed in Blender; the look is built in code. The handoff keeps them independent, so either can change without redoing the other. [Ade]

## What Blender exports

- **Plain clay glTF (`.glb`)**: geometry only. No materials baked, no lighting baked.
- **Same names every export**: object names, material slot names, scale, origin, camera names. A new export must drop in without code changes.
- **The film's cameras** in the same file, keyed, so the browser plays the exact moves.

```python
import bpy
bpy.ops.export_scene.gltf(
    filepath="assets/model.glb",
    export_format="GLB",
    export_cameras=True,
    export_animations=True,
    export_apply=True,          # apply modifiers so the web sees the final shape
    export_yup=True,
)
```

Tested on Blender 5.3.1: object names, material slot names, the camera and its animation all survive the export. Check the arguments on other versions; they change between releases.

## What the browser does

- Load `assets/model.glb` once; keep the scene around it (ground, water, planting, neighbours, sky) in separate files, so the model and the world change alone.
- Apply materials by name:
  ```js
  model.traverse((o) => {
    if (!o.isMesh) return;
    const slot = o.material?.name;           // slot names survive the glTF export
    if (MATERIALS[slot]) o.material = MATERIALS[slot];
  });
  ```
- Use the exported cameras: read the camera animation clip and sample it at `t`, or bake each camera's position and target per frame to JSON in Blender and load that.

## After every model swap

Render the three test stills (first, middle, last frame) of one shot and compare with the last set. Anything that moved is a name or origin that changed in the export.

## Known traps

- A material slot renamed in Blender silently drops back to the default material in the browser. Log any slot name with no match.
- Apply scale in Blender before export; the web reads 1 unit as 1 metre.
- Keep close shots away from any geometry the modeller is still fixing.
