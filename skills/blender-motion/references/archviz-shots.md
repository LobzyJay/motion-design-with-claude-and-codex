# Architecture shots: brief, camera, light, the CG tells

For films and stills of buildings that must read as photographs of a real place, not as renders. Realism comes mostly from where the camera stands and what the light does, then from materials. So every shot starts as a brief in plain cinematography words, and settings come after, only to make the brief true.

Marks: **[Ade]** from Ade's tower films. **[Crew]** adapted from the Film Crew prompt cards (see `../../../SOURCES.md`).

---

## The shot brief [Ade]

Write one per camera before touching light or materials. What a person would see, never node values. "The glass holds a soft reflection of the sky and you can see warm rooms behind it" is a brief. "Roughness 0.05, IOR 1.52" is not.

```
Shot: Cam_XX, <short name>, <start>-<end> frames (<seconds> s)
Viewer: <where they stand, height, distance from the building>
Lens: <mm>, <verticals straight with shift / leaning on purpose>, <deep focus / soft background>
Foreground: <what is close to the lens>
Light: <time of day, sun direction, where it lands, what is in shadow, sky colour, haze>
Materials: <glass, metal, stone, water, and what weather has done to them>
Life: <people, trees, water, traffic, boats>
Move: <camera move in one phrase, speed, how it starts and ends>
First read: <what the eye lands on first>
Budget: <minutes for this pass>
```

Rules for the brief:

1. **Where the viewer stands, first.** People stand at about 1.6 m. A raised view is about 8 to 9 m (a balcony, a promenade above the road). Drones are for the opening reveal and the ending only.
2. **Lens as a photographer gives it:** focal length, and whether verticals stay straight (shift) or lean on purpose.
3. **Something in the foreground:** a frond, a railing, a pool edge, a person, a car roof. Foreground depth sells scale.
4. **Where the sun is** and where its light lands on the facade, what is in shadow, the sky's colour.
5. **What the materials have lived through:** salt air, dust on ledges, wet stone, fingerprints of use. Clean, but not new out of the box.
6. **What moves:** the camera move in one phrase, its speed, and anything alive.
7. **What the eye reads first.**

---

## Lens sheet [Crew]

One row per shot, kept next to the brief, so every camera decision is recorded and a re-render matches.

| Shot | Sensor | Focal | Subject distance | Camera height | f-stop | Focus target | Shift Y |
|---|---|---|---|---|---|---|---|
| Cam_02 pool deck | 36 mm | 24 mm | 30 m | 1.6 m | f/8 | facade at 30 m | 0.12 |

Pick the lens for the view, then the camera distance for the perspective, and record both. Record any assumed scale or sensor size.

```python
import bpy
cam = bpy.data.objects["Cam_02"]
cam.data.sensor_width = 36.0
cam.data.lens = 24.0
cam.data.shift_y = 0.12          # straight verticals: keep the camera level, shift the frame up
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = 30.0
cam.data.dof.aperture_fstop = 8.0
```

Keep the camera level (no tilt) for straight verticals and use shift to frame the top. Tilt only for a looking-up shot where leaning verticals are the point.

---

## Camera moves [Crew, Ade]

- Start a move when the subject gives a reason to follow. Decide where it settles before choosing its speed.
- Build every move from three poses: start, middle, end. Record frame, position, aim point and focus distance for each, and check the path halfway between poses.
- Slow and constant, eased in and out. Shake, if any, from a fixed seed so re-renders match.
- Every move keyed to the frame number; nothing depends on time.
- Track foreground occlusion and background parallax separately. A push changes their relative position.
- Use focus to pass attention from one plane to another; keep the subject sharp through the critical action.
- Motion blur on, shutter 0.5. Real depth of field on close and human-height shots: an f-stop that keeps the building sharp and softens only the nearest foreground.

---

## Light [Crew, Ade]

- Describe the key by direction, relative size and colour temperature. Name the surface giving fill and where negative fill goes.
- Golden hour from the sea or open side for warmth on the main face; the other face in cool shade, shadows tinted by sky and ground, never black.
- Haze between the camera and distant parts sells distance. A low-density volume in the world or a large box around the scene; raise the density until the far floors soften, not until the near ones do.

```python
import bpy
world = bpy.context.scene.world
nt = world.node_tree
vol = nt.nodes.get("Haze") or nt.nodes.new("ShaderNodeVolumePrincipled")
vol.name = "Haze"
vol.inputs["Density"].default_value = 0.002     # per metre; start here at real scale
vol.inputs["Color"].default_value = (0.85, 0.9, 1.0, 1.0)
out = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
nt.links.new(vol.outputs["Volume"], out.inputs["Volume"])
```

---

## The look loop [Ade]

1. Read the scene: objects, cameras, lights, materials. Never assume names.
2. Change one thing: camera, or light, or materials.
3. Render three test frames of the shot: first, middle and last.
4. List anything that gives the image away as CG (table below).
5. Fix the worst item, render the same three frames, compare with the last pass.
6. Stop when the pass budget runs out or the list is empty. Report what changed in one or two lines with the three frames.

State a budget at the start of each pass (20 minutes for one camera's look, 10 for its framing) and use all of it on refinement. A budget means more passes, not a longer report.

## The CG tells

| Tell | Fix |
|---|---|
| Edges too sharp or too perfect | Small bevels on everything the camera sees closer than about 20 m |
| Every window or balcony identical | Vary lit rooms, blinds, glass tint and plants floor by floor with a seeded random |
| Empty or flat ground | People, planting, cars, water, wear and puddles |
| No air between camera and building | Haze on distant parts |
| Glass that is a clean mirror, or shows nothing behind | Rooms behind the glass, slight roughness variation, reflections of real surroundings |
| Black shadows | Sky and ground bounce; check the world light and fill |
| Nothing of human size near the camera | A person, a railing, a door, a car in the foreground |
| Flat paper, card or fabric | Lower the key's angle so fibres catch the light [Crew] |
| A blown white disc or window with no detail | Reduce the backlight before darkening the whole shot [Crew] |

## Before any full render [Crew]

- Render flat grey geometry first and look for intersections, clipped corners and objects that seem to slide.
- Render a wide and a tight framing from the same camera position, compare the edges, decide what the viewer needs to see.
- Add materials and light, then compare the histogram and the silhouette at both ends of the move.
- A short low-resolution preview with the real shutter and frame rate.
- On a match cut, overlay both sides at half opacity: centre, size and brightness match. At 1080 px wide, a centre shift over 5 px shows.

## Check-ins [Ade]

1. After the animatic: rough framing and timing for all shots as an EEVEE preview. Wait for the director's word before any look work.
2. Before any final render: one close-up still from every shot. Wait for the director's word. The final render starts only on their go.

## Example brief

```
Shot: Cam_09, looking up the tower, 0-96 frames (4 s)
Viewer: at the foot of the tower, 1.6 m, close to the facade
Lens: 24 mm, verticals leaning in on purpose (a looking-up shot), deep focus
Foreground: a palm frond across the lower corner, slightly soft
Light: golden hour, sun on the sea-facing side; one face warm, the other in cool shade; sky deepening toward the crown
Materials: balcony bands with slight dust on the upper ledges, glass varied floor to floor, rooms lit in some floors only
Life: palm fronds moving in a light breeze
Move: slow tilt up from the podium to the crown
First read: the height, the bands stacking up to the crown
Budget: 15 minutes
```
