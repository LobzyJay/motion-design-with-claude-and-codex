"""Look at a finished scene from another side: what was only guessed, or left open, shows at once.
Blender -b scene.blend --python turn.py -- out.png eye_x,eye_y,eye_z look_x,look_y,look_z [lens=35] [w=1280] [h=720] [samples=32]"""
import bpy, sys
from mathutils import Vector as V
A = sys.argv[sys.argv.index('--') + 1:]
eye, look = (V(tuple(float(q) for q in a.split(','))) for a in A[1:3])
c = bpy.data.cameras.new('turn')
o = bpy.data.objects.new('turn', c)
sc = bpy.context.scene
sc.collection.objects.link(o)
c.lens, c.clip_end = float(A[3]) if len(A) > 3 else 35, 5000
o.location, o.rotation_euler = eye, (look - eye).to_track_quat('-Z', 'Y').to_euler()
sc.camera = o
r = sc.render
r.resolution_x, r.resolution_y, r.filepath = int(A[4]) if len(A) > 4 else 1280, int(A[5]) if len(A) > 5 else 720, A[0]
sc.cycles.samples = int(A[6]) if len(A) > 6 else 32
p = bpy.context.preferences.addons['cycles'].preferences
for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP'):
    try:
        p.compute_device_type = kind
        p.get_devices()
        for d in p.devices:
            d.use = d.type == kind
        break
    except TypeError:
        pass
bpy.ops.render.render(write_still=True)
