# Headless builds: scenes from a script, renders from the command line

The MCP is for reading and nudging a scene the user has open. A whole shot that must rebuild the same way every time (a tower, a product, a title in 3D, a seasonal variant of a hero still) is better as one Python build script run by Blender with no window. The script is the source of truth; the `.blend` is an output.

Marks: **[Ade]** from Ade's own jobs. **[Crew]** adapted from the Film Crew prompt cards (see `../../../SOURCES.md`).

---

## When to use which

| Job | Use |
|---|---|
| Look at the open scene, change one light, preview | MCP (`operational-canon.md`) |
| Build a scene from nothing, or rebuild it after a change | Build script, `blender -b --python` |
| Render a still or a frame range, including a long final | Command line, `blender -b file.blend` |
| Render on someone else's GPUs | A cloud render service, only after a yes (it costs money) |

A command-line render doesn't time out the way an MCP call does, which is why the MCP rule says never to run a full Cycles render through it. The final render still waits for the user's go; the command line is how it runs once they say go.

---

## The build script pattern [Ade]

```python
"""Build <shot>. Usage:
blender -b --factory-startup --python-exit-code 1 --python build_shot.py -- <out_dir> <res_scale> <samples>
"""
import sys, os, random, math
import bpy

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0] if len(argv) > 0 else "out"
RES = float(argv[1]) if len(argv) > 1 else 0.25      # 0.25 for previews, 1.0 for finals
SAMPLES = int(argv[2]) if len(argv) > 2 else 16
SEED = 5
random.seed(SEED)                                    # every scatter, offset and shake repeats

bpy.ops.wm.read_factory_settings(use_empty=True)     # start clean: re-running never stacks objects
scn = bpy.context.scene

def collection(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in scn.collection.children:
        scn.collection.children.link(c)
    return c

GEO, CTRL, LIGHTS, CAMS = (collection(n) for n in ("GEO", "CONTROLS", "LIGHTS", "CAMERAS"))

# ... build geometry in real units (metres), name every object and material by role ...

scn.render.resolution_x = int(3840 * RES)
scn.render.resolution_y = int(2160 * RES)
scn.render.engine = "CYCLES"
scn.cycles.samples = SAMPLES
scn.cycles.seed = SEED
scn.render.use_motion_blur = True
scn.render.motion_blur_shutter = 0.5                 # a film camera's 180 degree shutter
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_depth = "16"

os.makedirs(OUT, exist_ok=True)
blend = os.path.abspath(os.path.join(OUT, "shot.blend"))
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.file.make_paths_relative()                   # textures and caches travel with the file
bpy.ops.wm.save_mainfile()
```

Rules:

- **Clean start, every run.** `read_factory_settings(use_empty=True)` at the top. The script must produce the same scene on the tenth run as on the first.
- **One seed, written in the script.** Python's `random.seed()`, geometry nodes' Random Value seed, Cycles' `seed`. Scrubbing to frame 82 must give the same pose every time [Crew].
- **Real units.** Metres. A person is 1.7 m, a door 2.1 m, a storey about 3.2 to 3.5 m. Wrong scale breaks depth of field, light falloff and physics.
- **Named collections.** Geometry, controls, lights and cameras apart, so a later edit can find them [Crew].
- **Arguments for resolution and samples,** so the same script makes a quarter-size preview and the final.
- **`--python-exit-code 1`** makes Blender exit with an error when the script fails, instead of rendering a half-built scene.
- **Save a clean checkpoint** before adding a modifier stack or baking a simulation [Crew].

---

## Command-line renders

```bash
# one frame (the middle of the shot) from a saved file
blender -b renders/shot.blend -o //renders/shot03_#### -F PNG -f 60

# a range
blender -b renders/shot.blend -o //renders/shot03_#### -F PNG -s 1 -e 120 -a

# force the engine
blender -b renders/shot.blend -E CYCLES -o //renders/shot03_#### -f 60
```

Order matters: `-o`, `-F` and `-E` go before `-f` or `-a`, because Blender reads the arguments left to right. `//` means "next to the .blend".

GPU, when the machine has one:

```python
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"      # NVIDIA RTX; "CUDA" older NVIDIA, "METAL" Mac, "HIP" AMD
prefs.get_devices()
for d in prefs.devices:
    d.use = True
bpy.context.scene.cycles.device = "GPU"
```

---

## Block, then refine [Crew]

1. **Stepped keys first.** Block the action with constant interpolation: key the open, contact, closed, release and rest poses, and nothing between.
   ```python
   for fc in action_fcurves(obj):   # helper in bpy-keyframing.md
       for kp in fc.keyframe_points:
           kp.interpolation = "CONSTANT"
   ```
2. **Contact sheet of the poses.** Render the key frames as stills at quarter size and tile them (`ffmpeg ... -vf tile=5x1`). Approve the poses before any curve work.
3. **Check contact from the side.** A second camera, orthographic, side on. The thing that presses must touch before the thing pressed reacts.
4. **Then curves.** Switch to Bezier, accelerate into impacts, pause at closure, let springs lose energy on the settle.
5. **Material variation only at the scale the camera resolves.** Render the bevels and edges against the backlight to check.
6. **Silhouette check at half size** of the whole shot before spending the final render budget.

---

## Verify the saved file, not the session [Crew]

The scene in memory and the file on disk drift apart. Check the file.

1. Reopen the saved `.blend` in a fresh Blender and render one middle frame from the command line:
   ```bash
   blender -b --factory-startup renders/shot.blend -o //check/mid_#### -f 60
   ```
2. List every external file and confirm each exists:
   ```python
   import bpy, os
   missing = [p for p in bpy.utils.blend_paths(absolute=True) if not os.path.exists(p)]
   print("missing:", missing or "none")
   ```
3. Inspect the frames around every contact or cut at full size: a white pop, missing faces, a doubled edge, a flicker in a boolean.
4. Compare the reopened render with the session's last preview. Any difference means something lived only in the session.

If a boolean flickers, swap a pre-cut mesh in while something covers the change, and verify from the shot camera [Crew].

---

## Delivery

Return the `.blend`, the build script, a preview, and the exact render command. If Blender wasn't available, deliver a runnable build script and name every step that wasn't tested [Crew].
