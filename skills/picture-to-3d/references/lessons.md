# Lessons
Each of these cost time once, on a film project or on the first tests of this skill.

## Shape
- **Edges.** No real edge is sharp. The thin line of light on a bevel is what reads as real. 2 to 4 mm on panels and frames, more on cast or moulded things.
- **Joints.** Cast, carved and moulded parts melt into each other. Two shapes pushed together look like two shapes: use `fuse`.
- **Relief is geometry.** Ridges, seams and grooves wider than two pixels are modelled, not painted on. Bump is for grain.
- **Faces on the same plane flicker black.** Keep 1 mm between parts, and end hidden walls short of the outer corner.
- **Rounded ends** are rarely half balls. Look: most have a flatter face.
- **Run past the frame.** Roads, lines, walls and floors go on well beyond the picture's edge.
- **Nothing floats and nothing sinks.** Check contact where a thing stands, leans or is held.
- **Plants.** Count the leaflets and their width. Too few, too wide is the usual mistake. Leaves need gaps and different directions.
- **People.** Generated figures fail close up. Keep them far, partly hidden or out of focus, or use a good scan, with permission.

## Materials
- **Noise in everything.** Roughness that wanders a little over a large surface is the difference between paint and plastic.
- **Clear coat has its own normal.** Relief under a coat stays flat unless `Coat Normal` is linked too. `relief()` does both.
- **Flecks.** Width on screen decides. Under two pixels they vanish. They are slivers, not dots.
- **Real size.** Textures are mapped in metres. Asphalt 2 m a tile, paving by the brick.
- **A pattern that catches the eye is wrong.** A road is a plain surface with slow changes in its sheen.
- **Glass over a dark room is nearly black.** Lower its shine until it stops going grey.
- **Glowing edges** on resin, wax and silk: `edge(colour, power, amount, glow)`.

## Light
- **Highlights are the picture of the lights.** Put a softbox where the highlight says it is. Keep fill lights out of reflections (`seen=False`).
- **One sun.** A photographed sky has its own. If there are two shadows, turn the sky until they fall together.
- **The sky seen and the sky that lights** are set apart: `day(..., show=(brightness, saturation))`.
- **View.** To match a bright, edited photo or a product shot use `view='Standard'`. For film use AgX.

## Time
- Time follows samples almost exactly. 32 is the floor: at 16, dark glossy things flash between frames.
- Fewer bounces and clearing unused data make files smaller, not renders faster.
- Rounding (subdivision) on distant things was 95% of the time in one scene. `finish` keeps it low.
- Drop what the lens never sees, but keep what it sees in mirrors, lights that reach in, haze, and the originals of copied plants. Compare before and after.
- Copies share one mesh. Nothing heavy twice.
- Render frame by frame, so a stop costs one frame. Keep the lid open and the charger in.

## Checking
- A number is not an eye. Use the overlap and the colour reader to find errors, then look.
- Judge beside the picture, same size, same crop. Alone, everything looks fine.
- When something looks odd, find the cause before fixing it. Specks under a hand were fingertips, a grey sky was a haze sheet, a black strip was a wall behind the wall.
