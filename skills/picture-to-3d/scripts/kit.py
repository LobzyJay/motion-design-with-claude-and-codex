"""Modelling, materials, light and rendering for picture-to-3d. Runs inside Blender (tested on 5.1).

    import sys; sys.path.insert(0, '<skill>/scripts'); from kit import *
    new(); ...build...; finish('out.png', mode='clay' | 'lit', w=1280, h=720, samples=32)

Sizes are metres, Z is up. Every builder returns the object; pass m=<material>."""
import bpy, bmesh, math, json, os, random, sys
import numpy as np
from mathutils import Vector as V, Matrix


# ------------------------------------------------------------------ the picture's own camera
class Photo:
    """a camera solved by solve_camera.py: puts that camera in the scene, and turns pixels into places"""
    def __init__(s, path):
        d = json.load(open(path))
        s.w, s.h = d['image']
        s.eye, s.R, s.f, s.size = np.array(d['eye']), np.array(d['R']), d['f'], d['sizes']

    def ray(s, u, v):
        return s.R @ np.array([(u - s.w / 2) / s.f, -(v - s.h / 2) / s.f, -1.0])

    def on(s, axis, value, u, v):
        """the point seen at pixel (u, v) on the plane x, y or z = value. on('y', 0, u, v) traces a front wall, on('z', 0, u, v) the ground"""
        i, r = 'xyz'.index(axis), s.ray(u, v)
        return V(s.eye + r * ((value - s.eye[i]) / r[i]))

    def rect(s, axis, value, u0, v0, u1, v1):
        """two opposite corners (top left, bottom right) as places, for a window or a sign"""
        return s.on(axis, value, u0, v0), s.on(axis, value, u1, v1)

    def camera(s):
        c = bpy.data.cameras.new('photo')
        o = bpy.data.objects.new('photo', c)
        link(o)
        c.sensor_width, c.lens, c.clip_end = 36, s.f / s.w * 36, 5000
        M = np.eye(4)
        M[:3, :3], M[:3, 3] = s.R, s.eye
        o.matrix_world = Matrix(M.tolist())
        bpy.context.scene.camera = o
        return o


def camera(eye, look, lens=50, shift=(0, 0)):
    c = bpy.data.cameras.new('cam')
    o = bpy.data.objects.new('cam', c)
    link(o)
    c.lens, c.shift_x, c.shift_y, c.clip_end = lens, *shift, 5000
    o.location = eye
    o.rotation_euler = (V(look) - V(eye)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o


# ------------------------------------------------------------------ building
def new():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(o):
    bpy.context.scene.collection.objects.link(o)
    return o


def mesh(name, verts, faces, m=None, smooth=False, bevel=0, seg=3):
    """every solid gets a bevel: in life no edge is perfectly sharp, and the line of light on it is what reads as real"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    if m:
        me.materials.append(m)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(35))
    if bevel:
        b = o.modifiers.new('bevel', 'BEVEL')
        b.width, b.segments, b.limit_method, b.harden_normals = bevel, seg, 'ANGLE', True
        me.shade_smooth()
    return o


def box(name, lo, hi, m=None, bevel=.004):
    (a, b, c), (d, e, f) = lo, hi
    a, d, b, e, c, f = min(a, d), max(a, d), min(b, e), max(b, e), min(c, f), max(c, f)
    return mesh(name, [(a, b, c), (d, b, c), (d, e, c), (a, e, c), (a, b, f), (d, b, f), (d, e, f), (a, e, f)],
                [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, bevel=min(bevel, .45 * min(d - a, e - b, f - c)))


def prism(name, outline, depth, m=None, bevel=.01, holes=(), seg=4):
    """a flat outline [(x, z), ...] pulled back along +y by depth. Holes are outlines too. For letters, logos, plates, odd shapes"""
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.fill_mode = '2D', 'BOTH'
    for P in [outline, *holes]:
        s = c.splines.new('POLY')
        s.points.add(len(P) - 1)
        for q, (x, z) in zip(s.points, P):
            q.co = (x, z, 0, 1)
        s.use_cyclic_u = True
    c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = depth / 2 - bevel, bevel, seg, -bevel
    o = link(bpy.data.objects.new(name, c))
    o.rotation_euler.x, o.location.y = math.pi / 2, depth / 2
    if m:
        c.materials.append(m)
    return o


def lathe(name, profile, m=None, at=(0, 0, 0), n=128, sharp=()):
    """a turned shape from [(radius, z), ...]. Rounded corners: pass the profile through soften()"""
    vs, fs = [], []
    for r, z in profile:
        vs += [(at[0] + r * math.cos(i / n * math.tau), at[1] + r * math.sin(i / n * math.tau), at[2] + z) for i in range(n)]
    for j in range(len(profile) - 1):
        fs += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    for j in (0, len(profile) - 1):
        if profile[j][0] > 1e-5:
            fs.append(tuple(j * n + i for i in range(n)))
    o = mesh(name, vs, fs, m, True)
    o.data.set_sharp_from_angle(angle=math.radians(50))
    return o


def soften(P, r, n=6, closed=False):
    """round the corners of a path by r (a number, or one per point)"""
    P = [V((*p, 0)[:3]) for p in P]
    R = r if hasattr(r, '__len__') else [r] * len(P)
    out = []
    for i, p in enumerate(P):
        if not closed and i in (0, len(P) - 1) or not R[i]:
            out.append(p)
            continue
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = a.length, b.length
        a, b = a.normalized(), b.normalized()
        h = a.angle(b) / 2
        d = min(R[i] / math.tan(h), .49 * la, .49 * lb)
        rr = d * math.tan(h)
        c = p + (a + b).normalized() * (rr / math.sin(h))
        u, w = p + a * d - c, p + b * d - c
        t = u.angle(w)
        k = max(2, int(n * t / .5))
        out += [c + (u * math.sin((1 - j / k) * t) + w * math.sin(j / k * t)) / math.sin(t) for j in range(k + 1)]
    return [(q.x, q.y) for q in out]


def band(P, half):
    """the two sides of a closed path, half apart each way: a ring of even width. Returns outer, inner"""
    P = [V((*p, 0)[:3]).xy for p in P]
    area = sum(a.x * b.y - b.x * a.y for a, b in zip(P, P[1:] + P[:1]))
    L, Rr = [], []
    for i, p in enumerate(P):
        t = (P[(i + 1) % len(P)] - P[i - 1]).normalized() * (1 if area > 0 else -1)
        nn = V((t.y, -t.x))
        L.append(tuple(p + nn * half))
        Rr.append(tuple(p - nn * half))
    return L, Rr


def tube(name, pts, r, m=None, n=16, round_ends=False):
    """a bar along points. round_ends=True makes a capsule; a number (0-1) rounds the ends by that share of r, leaving a flat face"""
    P = [V(p) for p in pts]
    c = bpy.data.curves.new(name, 'CURVE')
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.use_fill_caps = '3D', r, max(2, n // 4), True
    s = c.splines.new('POLY')
    if round_ends:
        a, b = (P[1] - P[0]).normalized(), (P[-1] - P[-2]).normalized()
        k, q = 12, float(round_ends)
        arc = [(q * r * (1 - math.sin(t)), max(.02, 1 - q + q * math.cos(t))) for t in [j / k * math.pi / 2 for j in range(k, -1, -1)]]
        R = [(P[0] + a * d, w) for d, w in arc]
        E = [(P[-1] - b * d, w) for d, w in reversed(arc)]
        Q = R + [(p, 1) for p in P[1:-1]] + E
    else:
        Q = [(p, 1) for p in P]
    s.points.add(len(Q) - 1)
    for q, (p, w) in zip(s.points, Q):
        q.co, q.radius = (*p, 1), w
    s.use_smooth = True
    o = link(bpy.data.objects.new(name, c))
    if m:
        c.materials.append(m)
    return o


def ball(name, at, r, m=None, ridges=None):
    """a sphere. ridges=(how many, depth, axis, wobble): real raised steps round the axis, like a wound or turned ball"""
    n = (512, 320) if ridges else (128, 64)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n[0], ring_count=n[1], radius=r, location=at)
    o = bpy.context.object
    o.name = name
    if ridges:
        k, depth, ax, wob = (*ridges, 0)[:4]
        ax = V(ax).normalized()
        side = ax.orthogonal().normalized()
        for v in o.data.vertices:
            d = v.co.normalized()
            h = (d.dot(ax) + wob * math.sin(2.2 * d.dot(side) + 1)) * .5 * k
            f = h - math.floor(h)
            v.co -= d * depth * (f if f < .9 else (1 - f) * 9)
    o.data.shade_smooth()
    if m:
        o.data.materials.append(m)
    return o


def fuse(objs, voxel=.02, soft=6, name='fused'):
    """melt parts into one body with soft joints, as cast, carved or moulded things have. voxel = finest detail kept, soft = how much the joints round"""
    bpy.context.view_layer.update()
    dg, bm, m = bpy.context.evaluated_depsgraph_get(), bmesh.new(), None
    for o in objs:
        e = o.evaluated_get(dg)
        me = e.to_mesh()
        k = len(bm.verts)
        bm.from_mesh(me)
        bm.verts.ensure_lookup_table()
        for v in bm.verts[k:]:
            v.co = o.matrix_world @ v.co
        m = m or next((q for q in o.data.materials if q), None)
        e.to_mesh_clear()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    f = link(bpy.data.objects.new(name, me))
    me.materials.clear()
    if m:
        me.materials.append(m)
    q = f.modifiers.new('melt', 'REMESH')
    q.mode, q.voxel_size, q.use_smooth_shade = 'VOXEL', voxel, True
    q = f.modifiers.new('soft', 'SMOOTH')
    q.iterations, q.factor = soft, .5
    for o in objs:
        bpy.data.objects.remove(o)
    return f


def text(name, body, at, size, m=None, font=None, depth=.004, rot=(math.pi / 2, 0, 0), align='LEFT', width=None):
    """real letters. width squeezes or stretches the line to the length measured in the picture"""
    c = bpy.data.curves.new(name, 'FONT')
    c.body, c.size, c.extrude, c.align_x = body, size, depth, align
    if font:
        c.font = bpy.data.fonts.load(font)
    o = link(bpy.data.objects.new(name, c))
    o.location, o.rotation_euler = at, rot
    if m:
        c.materials.append(m)
    if width:
        bpy.context.view_layer.update()
        o.scale.x = width / max(o.dimensions.x, 1e-6)
    return o


# ------------------------------------------------------------------ materials
def srgb(h):
    """'#2040c0' or (r, g, b) 0-255 as read off the picture, to the linear numbers Blender wants"""
    c = [int(h[i:i + 2], 16) for i in (1, 3, 5)] if isinstance(h, str) else h
    return tuple((q / 255 / 12.92 if q / 255 <= .04045 else ((q / 255 + .055) / 1.055) ** 2.4) for q in c)


class M:
    """a material that reads like a sentence: M('paint', '#1034b0', rough=.3, coat=1).noise('Roughness', 3, .25, .4).m"""
    def __init__(s, name, colour=(.8, .8, .8), rough=.5, metal=0, coat=0, trans=0, glow=0, ior=1.5, alpha=1):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = next(n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED')
        col = srgb(colour) if isinstance(colour, str) or max(colour) > 1 else tuple(colour)
        s.col = col
        s.m.diffuse_color = (*col, 1)
        for k, v in (('Base Color', (*col, 1)), ('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat), ('Coat Roughness', .04), ('Transmission Weight', trans), ('IOR', ior), ('Alpha', alpha)):
            s.b.inputs[k].default_value = v
        if glow:
            s.b.inputs['Emission Color'].default_value, s.b.inputs['Emission Strength'].default_value = (*col, 1), glow

    def n(s, kind, **v):
        q = s.t.nodes.new('ShaderNode' + kind)
        for k, x in v.items():
            if k in q.inputs:
                q.inputs[k].default_value = x
            else:
                setattr(q, k, x)
        return q

    def link(s, a, b):
        s.t.links.new(a, b)
        return s

    def where(s, scale=(1, 1, 1), rot=(0, 0, 0), space='world'):
        """places in metres, so a pattern has its true size whatever the object"""
        g = s.n('NewGeometry').outputs['Position'] if space == 'world' else s.n('TexCoord').outputs['Object']
        p = s.n('Mapping')
        p.inputs['Scale'].default_value, p.inputs['Rotation'].default_value = scale, rot
        s.link(g, p.inputs['Vector'])
        return p.outputs[0]

    def noise(s, sock, scale, lo, hi, detail=5, space='world', stretch=(1, 1, 1)):
        """nothing is perfectly even: wander a value between lo and hi"""
        t, r = s.n('TexNoise', Scale=scale, Detail=detail), s.n('MapRange')
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value, r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = .3, .7, lo, hi
        return s.link(s.where(stretch, space=space), t.inputs['Vector']).link(t.outputs[0], r.inputs['Value']).link(r.outputs[0], s.b.inputs[sock])

    def bump(s, scale, dist=.002, strength=.4, detail=5, space='world'):
        t, b = s.n('TexNoise', Scale=scale, Detail=detail), s.n('Bump', Strength=strength, Distance=dist)
        return s.link(s.where(space=space), t.inputs['Vector']).link(t.outputs[0], b.inputs['Height']).relief(b.outputs[0])

    def relief(s, normal):
        """a clear coat has its own normal: forget it and the gloss stays perfectly flat over the relief"""
        return s.link(normal, s.b.inputs['Normal']).link(normal, s.b.inputs['Coat Normal'])

    def ridges(s, per_metre, dist=.02, strength=1.0, rot=(0, 0, 0), wobble=0.0, space='object'):
        """raised lines, evenly spaced"""
        w, b = s.n('TexWave', Scale=per_metre / 3.1831, Distortion=wobble, wave_profile='SAW', bands_direction='Z'), s.n('Bump', Strength=strength, Distance=dist)
        w.inputs['Detail'].default_value = 0
        return s.link(s.where(rot=rot, space=space), w.inputs['Vector']).link(w.outputs[0], b.inputs['Height']).relief(b.outputs[0])

    def specks(s, layers, space='object', rough=.5):
        """chips in stone: [(chips per metre, size 0-1, colour), ...]. A chip is about size / chips metres wide: keep that over two pixels or it vanishes.
        rough bends and stretches them: chips of stone are slivers, never dots"""
        last, w = None, s.where(space=space)
        if rough:
            t, mx, sub = s.n('TexNoise', Scale=layers[0][0] * 1.3, Detail=2), s.n('VectorMath', operation='MULTIPLY_ADD'), s.n('VectorMath', operation='SUBTRACT')
            sub.inputs[1].default_value = (.5, .5, .5)
            mx.inputs[1].default_value = (rough / layers[0][0] * 2.2,) * 3
            s.link(w, t.inputs['Vector']).link(t.outputs['Color'], sub.inputs[0]).link(sub.outputs[0], mx.inputs[0]).link(w, mx.inputs[2])
            w = mx.outputs[0]
        for sc, size, c in layers:
            v, near, mix = s.n('TexVoronoi', Scale=sc), s.n('MapRange'), s.n('MixRGB')
            near.inputs['From Min'].default_value, near.inputs['From Max'].default_value, near.inputs['To Min'].default_value, near.inputs['To Max'].default_value = size * .8, size, 1, 0
            s.link(w, v.inputs['Vector']).link(v.outputs['Distance'], near.inputs['Value']).link(near.outputs[0], mix.inputs[0])
            if last:
                s.link(last, mix.inputs[1])
            else:
                mix.inputs[1].default_value = (*s.col, 1)
            mix.inputs[2].default_value = (*(srgb(c) if isinstance(c, str) else c), 1)
            last = mix.outputs[0]
        return s.link(last, s.b.inputs['Base Color'])

    def edge(s, colour, power=3.0, amount=1.0, glow=0.0):
        """the brightness along the outline that coloured resin, wax or silk shows under rim light. Lower power = a wider glow; glow adds light of its own"""
        l, p, mix = s.n('LayerWeight', Blend=.5), s.n('Math', operation='POWER'), s.n('MixRGB')
        p.inputs[1].default_value = power
        k = s.n('Math', operation='MULTIPLY')
        k.inputs[1].default_value = amount
        s.link(l.outputs['Facing'], p.inputs[0]).link(p.outputs[0], k.inputs[0]).link(k.outputs[0], mix.inputs[0])
        src = s.b.inputs['Base Color'].links
        if src:
            s.link(src[0].from_socket, mix.inputs[1])
        else:
            mix.inputs[1].default_value = (*s.col, 1)
        c = (*(srgb(colour) if isinstance(colour, str) else colour), 1)
        mix.inputs[2].default_value = c
        if glow:
            g = s.n('Math', operation='MULTIPLY')
            g.inputs[1].default_value = glow
            s.b.inputs['Emission Color'].default_value = c
            s.link(k.outputs[0], g.inputs[0]).link(g.outputs[0], s.b.inputs['Emission Strength'])
        return s.link(mix.outputs[0], s.b.inputs['Base Color'])

    def image(s, path, scale=1.0, rot=0.0, kind='Base Color', space='world', plane='xy'):
        """a real photographed surface at its true size: scale = metres one tile covers"""
        r = {'xy': (0, 0, rot), 'xz': (math.pi / 2, 0, rot), 'yz': (math.pi / 2, 0, math.pi / 2)}[plane]
        t = s.n('TexImage')
        t.image = bpy.data.images.load(path, check_existing=True)
        s.link(s.where((1 / scale,) * 3, r, space), t.inputs['Vector'])
        if kind == 'Normal':
            t.image.colorspace_settings.name = 'Non-Color'
            n = s.n('NormalMap')
            return s.link(t.outputs[0], n.inputs['Color']).link(n.outputs[0], s.b.inputs['Normal'])
        if kind != 'Base Color':
            t.image.colorspace_settings.name = 'Non-Color'
        return s.link(t.outputs[0], s.b.inputs[kind])


def decal(name, path, lo, hi, axis='y', rough=.3, glow=0, crop=(0, 0, 1, 1)):
    """a flat printed picture between two corners (top left, bottom right): posters, screens, signs"""
    me = bpy.data.meshes.new(name)
    a, b = V(lo), V(hi)
    me.from_pydata([(a.x, a.y, b.z), (b.x, b.y, b.z), (b.x, b.y, a.z), (a.x, a.y, a.z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new().data
    x0, y0, x1, y1 = crop
    for q, c in zip(uv, ((x0, 1 - y1), (x1, 1 - y1), (x1, 1 - y0), (x0, 1 - y0))):
        q.uv = c
    k = M(name, rough=rough)
    t = k.n('TexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    k.link(t.outputs[0], k.b.inputs['Base Color'])
    if glow:
        k.link(t.outputs[0], k.b.inputs['Emission Color'])
        k.b.inputs['Emission Strength'].default_value = glow
    me.materials.append(k.m)
    return link(bpy.data.objects.new(name, me))


# ------------------------------------------------------------------ light
def softbox(at, look, size, power, colour=(1, 1, 1), seen=True):
    """a big studio light. Its reflection is what draws the shape of anything glossy: place it where the picture shows a highlight"""
    l = bpy.data.lights.new('softbox', 'AREA')
    l.shape, l.size, l.size_y, l.energy, l.color = 'RECTANGLE', *(size if hasattr(size, '__len__') else (size, size)), power, colour
    o = link(bpy.data.objects.new('softbox', l))
    o.location = at
    o.rotation_euler = (V(look) - V(at)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera, o.visible_glossy = False, seen
    return o


def world(colour=(1, 1, 1), strength=1.0, seen=None):
    """an even surround. seen = the colour the camera sees behind everything, if it should differ"""
    w = bpy.data.worlds.new('world')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    b = next(n for n in t.nodes if n.type == 'BACKGROUND')
    b.inputs[0].default_value, b.inputs[1].default_value = (*colour, 1), strength
    if seen is not None:
        b2, mx, lp = (t.nodes.new('ShaderNode' + k) for k in ('Background', 'MixShader', 'LightPath'))
        b2.inputs[0].default_value = (*seen, 1)
        t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
        t.links.new(b.outputs[0], mx.inputs[1])
        t.links.new(b2.outputs[0], mx.inputs[2])
        t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_WORLD').inputs[0])
    return w


def day(toward_sun, elevation, sun=3.5, sky=.9, sky_colour=(.42, .62, 1.0), soft=.6, hdr=None, turn=0, show=(1.0, 1.0)):
    """outdoor light: a sun (compass angle in degrees from +x, height in degrees, read from the shadows) and a sky, or a photographed sky.
    show=(brightness, saturation) of the sky the camera sees, apart from the light it gives. A photographed sky holds a sun of its own:
    if a second shadow appears, change turn until it falls with the first"""
    l = bpy.data.lights.new('sun', 'SUN')
    l.energy, l.angle, l.color = sun, math.radians(soft), (1, .95, .87)
    o = link(bpy.data.objects.new('sun', l))
    a, e = math.radians(toward_sun), math.radians(elevation)
    o.rotation_euler = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    w = world(sky_colour, sky)
    if hdr:
        t = w.node_tree
        b = next(n for n in t.nodes if n.type == 'BACKGROUND')
        e_, mp, tc = (t.nodes.new('ShaderNode' + k) for k in ('TexEnvironment', 'Mapping', 'TexCoord'))
        e_.image = bpy.data.images.load(hdr)
        mp.inputs['Rotation'].default_value[2] = math.radians(turn)
        t.links.new(tc.outputs['Generated'], mp.inputs[0])
        t.links.new(mp.outputs[0], e_.inputs[0])
        t.links.new(e_.outputs[0], b.inputs[0])
        b2, mx, lp, hs = (t.nodes.new('ShaderNode' + k) for k in ('Background', 'MixShader', 'LightPath', 'HueSaturation'))
        b2.inputs[1].default_value, hs.inputs['Saturation'].default_value = show
        t.links.new(e_.outputs[0], hs.inputs['Color'])
        t.links.new(hs.outputs[0], b2.inputs[0])
        t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0])
        t.links.new(b.outputs[0], mx.inputs[1])
        t.links.new(b2.outputs[0], mx.inputs[2])
        t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_WORLD').inputs[0])
    return o


# ------------------------------------------------------------------ pictures out
def finish(path, mode='lit', w=1280, h=720, samples=32, look='AgX - Medium High Contrast', view='AgX', exposure=0.0, transparent=False, save=None):
    """clay first, always: shape and camera are judged without colour. Then lit."""
    sc = bpy.context.scene
    r, c = sc.render, sc.cycles
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.filepath = w, h, 100, path
    r.film_transparent, r.use_persistent_data = transparent, True
    r.image_settings.file_format = 'PNG'
    r.use_simplify, r.simplify_subdivision_render = True, 1       # rounding nobody can see was 95% of the time on a big scene
    if mode == 'clay':
        r.engine = 'BLENDER_WORKBENCH'
        s = sc.display.shading
        s.light, s.color_type, s.single_color = 'STUDIO', 'SINGLE', (.72, .70, .67)
        s.show_cavity, s.cavity_type, s.show_shadows = True, 'BOTH', True
        sc.display.render_aa = '16'
        sc.view_settings.view_transform = 'Standard'
    else:
        r.engine = 'CYCLES'
        p = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
            try:
                p.compute_device_type = kind
                p.get_devices()
                if any(d.type == kind for d in p.devices):
                    for d in p.devices:
                        d.use = d.type == kind
                    c.device = 'GPU'
                    break
            except TypeError:
                continue
        c.samples, c.use_adaptive_sampling, c.adaptive_threshold, c.use_denoising = samples, True, .03, True
        c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 8, 3, 4
        sc.view_settings.view_transform = view
        try:
            sc.view_settings.look = look if view == 'AgX' else 'None'
        except TypeError:
            pass
        sc.view_settings.exposure = exposure
    if save:
        bpy.ops.wm.save_as_mainfile(filepath=save, compress=True)
    import time
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print('Q %s %dx%d %.0f s' % (mode, w, h, time.time() - t), flush=True)


def argv(default='clay'):
    """what comes after -- on the command line"""
    return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [default]


# ------------------------------------------------------------------ plants
def leaf_mesh(quads, name, m):
    me = bpy.data.meshes.new(name)
    vs, fs = [], []
    for q in quads:
        k = len(vs)
        vs += [tuple(p) for p in q]
        fs.append(tuple(range(k, k + len(q))))
    me.from_pydata(vs, [], fs)
    me.materials.append(m)
    me.shade_smooth()
    return link(bpy.data.objects.new(name, me))


def areca(at, height, m, stem=None, seed=1, fronds=26, spread=.62):
    """a potted palm: arching fronds, each with its own fine leaflets, hanging more toward the tip"""
    r = random.Random(seed)
    Q = []
    for i in range(fronds):
        a, up = i * 2.4 + r.uniform(-.3, .3), (i + .5) / fronds
        L = height * r.uniform(.78, 1.05) * (.72 + .28 * up)
        lean = (1 - up) * 1.05 + .12 + r.uniform(-.08, .08)
        d, side = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0))
        P = []
        for j in range(15):
            t = j / 14
            th = lean * (.25 + t * 1.15) + .55 * t * t
            P.append((P[-1] + (d * math.sin(th) * spread / .62 + V((0, 0, math.cos(th)))) * (L / 14)) if P else V(at) + d * .02)
        if stem:
            tube('stem', P, .004 + .003 * (height / 1.2), stem, 6)
        for j in range(3, 15):
            T = (P[j] - P[j - 1]).normalized()
            n = T.cross(side).normalized()
            for h in (0, .25, .5, .75):
                b = P[j - 1].lerp(P[j], h)
                l = L * .44 * math.sin(math.pi * (.20 + .74 * (j - 3 + h) / 12)) + .03
                for s in (1, -1):
                    w = (side * s + T * .75 - n * 0 + V((0, 0, .16 - .2 * (j / 14)))).normalized()
                    w = (w + V((r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(-.12, .06)))).normalized()
                    f = T.cross(w).cross(w).normalized() * .0055 * (height + .3)
                    e = b + w * l + V((0, 0, -l * .28))
                    mid = b + w * l * .5
                    Q.append((b - f * .4, mid - f, e, mid + f, b + f * .4))
    return leaf_mesh(Q, 'palm_leaves', m)


def tree(lo, hi, m, seed=1, leaves=9000, leaf=.16):
    """a mass of foliage filling a box: rounded clumps of real leaves with dark gaps, for trees behind the subject"""
    r, lo, hi = np.random.default_rng(seed), np.array(lo, float), np.array(hi, float)
    c = r.uniform(lo, hi, (26, 3))
    rad = (hi - lo).min() * r.uniform(.22, .48, 26)
    k = r.integers(0, 26, leaves)
    d = r.normal(size=(leaves, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    p = c[k] + d * rad[k, None] * r.uniform(.72, 1.05, (leaves, 1))
    t = np.cross(d, r.normal(size=(leaves, 3)))
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    t[:, 2] -= .5
    b = np.cross(d, t)
    s = leaf * r.uniform(.6, 1.3, (leaves, 1))
    return leaf_mesh([(a - u * q, a + w * q * .32, a + u * q, a - w * q * .32) for a, u, w, q in zip(p, t, b, s)], 'tree', m)
