"""Shared helpers for the small vertex-coloured kits (pathkit, floorkit, farmkit).
Pieces are built with bmesh in Blender units (metres, z up), get ambient occlusion baked into their vertex colours (Cycles),
and are written as models/<kit>.glb (y up, POSITION / NORMAL / COLOR_0 ubyte, colours are the game's raw display values)."""
import bpy, bmesh, math, random, json, struct, os
import numpy as np
from mathutils import Vector, Matrix, noise

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = False
    S.world = bpy.data.worlds.new('w'); S.world.light_settings.distance = 0.35
    return S

def rgb(h, k=1.0): return tuple(min(1, ((h >> s) & 255) / 255 * k) for s in (16, 8, 0))
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))

class Piece:
    """collects bmesh parts with a colour per face corner"""
    def __init__(s, name): s.name, s.V, s.F, s.C, s.S = name, [], [], [], []
    def add(s, bm, col, smooth=False, mat=None):
        """col: colour tuple, or f(co, face_index, normal)->colour"""
        if mat is not None: bm.transform(mat)
        bm.normal_update(); bm.verts.index_update(); o = len(s.V); s.V += [v.co.copy() for v in bm.verts]
        for f in bm.faces:
            s.F.append([o + v.index for v in f.verts]); s.S.append(smooth)
            s.C.append([col(v.co, f.index, f.normal) if callable(col) else col for v in f.verts])
        bm.free(); return s
    def mesh(s):
        me = bpy.data.meshes.new(s.name); me.from_pydata(s.V, [], s.F); me.validate()
        a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); k = 0
        for c in s.C:
            for q in c: a.data[k].color = (*q, 1); k += 1
        me.polygons.foreach_set('use_smooth', s.S); ob = bpy.data.objects.new(s.name, me); bpy.context.scene.collection.objects.link(ob); return ob

def bake_ao(ob, ground=True, strength=0.75, dist=0.35):
    S = bpy.context.scene; S.world.light_settings.distance = dist; me = ob.data
    if not me.materials: me.materials.append(bpy.data.materials.get('m') or bpy.data.materials.new('m'))
    ao = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ao
    g = None
    if ground:
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); gm = bpy.data.meshes.new('g'); bm.to_mesh(gm); g = bpy.data.objects.new('g', gm); g.location.z = -0.004; S.collection.objects.link(g)
    for o in S.objects: o.hide_render = o not in (ob, g); o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    if g: bpy.data.objects.remove(g)
    n = len(ao.data); A = np.empty(n * 4, np.float32); ao.data.foreach_get('color', A); C = np.empty(n * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', C)
    a = np.clip(A.reshape(-1, 4)[:, :1], 0, 1); C = C.reshape(-1, 4); C[:, :3] *= 1 - strength * (1 - a) ; me.color_attributes['Col'].data.foreach_set('color', C.ravel())

def export(objs, path):
    """minimal GLB: one mesh per object, no material texture"""
    js = dict(asset=dict(version='2.0', generator='paperland vckit'), scene=0, scenes=[dict(nodes=list(range(len(objs))))], nodes=[], meshes=[], accessors=[], bufferViews=[], buffers=[],
              materials=[dict(name='vc', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1), doubleSided=True)]); buf = b''
    def view(arr, target, ct, ty, **k):
        nonlocal buf
        raw = arr.tobytes(); js['bufferViews'].append(dict(buffer=0, byteOffset=len(buf), byteLength=len(raw), target=target)); buf += raw + b'\0' * (-len(raw) % 4)
        js['accessors'].append(dict(bufferView=len(js['bufferViews']) - 1, componentType=ct, count=len(arr), type=ty, **k)); return len(js['accessors']) - 1
    tot = 0
    for ob in objs:
        me = ob.data; me.calc_loop_triangles(); co = me.color_attributes['Col'].data; rows, idx, seen = [], [], {}
        nrm = me.corner_normals; soft = ob.name.startswith(('tuft', 'flower'))      # thin plants are lit like the ground they stand on
        for t in me.loop_triangles:
            for l in t.loops:
                p, n, c = me.vertices[me.loops[l].vertex_index].co, nrm[l].vector, co[l].color
                if soft: n = (Vector((n.x, n.y, abs(n.z))) * .35 + Vector((0, 0, 1))).normalized()
                key = (round(p.x, 4), round(p.z, 4), round(-p.y, 4), round(n.x, 2), round(n.z, 2), round(-n.y, 2), int(min(1, c[0]) * 255), int(min(1, c[1]) * 255), int(min(1, c[2]) * 255))
                if key not in seen: seen[key] = len(rows); rows.append(key)
                idx.append(seen[key])
        R = np.array(rows, np.float64); P = R[:, :3].astype(np.float32); N = R[:, 3:6]; N = (N / np.maximum(1e-6, np.linalg.norm(N, axis=1, keepdims=True))).astype(np.float32)
        C = np.concatenate([R[:, 6:9], np.full((len(R), 1), 255)], 1).astype(np.uint8)
        a = dict(POSITION=view(P, 34962, 5126, 'VEC3', min=P.min(0).tolist(), max=P.max(0).tolist()), NORMAL=view(N, 34962, 5126, 'VEC3'), COLOR_0=view(C, 34962, 5121, 'VEC4', normalized=True))
        i = view(np.array(idx, np.uint32 if len(R) > 65535 else np.uint16), 34963, 5125 if len(R) > 65535 else 5123, 'SCALAR')
        js['meshes'].append(dict(name=ob.name, primitives=[dict(attributes=a, indices=i, material=0)])); js['nodes'].append(dict(name=ob.name, mesh=len(js['meshes']) - 1)); tot += len(idx) // 3
        print('  %-18s %5d tris  %s' % (ob.name, len(idx) // 3, [round(float(v), 2) for v in (P.max(0) - P.min(0))]))
    js['buffers'] = [dict(byteLength=len(buf))]; j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
    print(path, os.path.getsize(path) // 1024, 'KB', tot, 'tris')

def preview(objs, path, cols=4, cell=1.2, res=(1200, 700), icon=False):
    """quick look: pieces on a grid, vertex colours lit by a sun"""
    S = bpy.context.scene; m = bpy.data.materials.new('pv'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'Col'
    g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 2.2; nt.links.new(a.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 1
    for o in S.objects: o.hide_render = True
    for i, o in enumerate(objs):
        o.hide_render = False; o.location = ((i % cols) * cell, -(i // cols) * cell * 1.25, 0); o.data.materials.clear(); o.data.materials.append(m)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 3; sun.rotation_euler = (0.7, 0.3, 0.5); S.collection.objects.link(sun)
    w = S.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]; mid = sum(P, Vector()) / len(P); cam.rotation_euler = (1.05, 0, 0.45); bpy.context.view_layer.update()
    R = cam.rotation_euler.to_matrix(); xs = [(p - mid) @ R.col[0] for p in P]; ys = [(p - mid) @ R.col[1] for p in P]; ar = res[0] / res[1]
    cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * ar) * 1.06; cam.location = mid + R.col[0] * (max(xs) + min(xs)) / 2 + R.col[1] * (max(ys) + min(ys)) / 2 + R.col[2] * 20
    S.view_settings.view_transform = 'Standard'; S.render.film_transparent = icon; S.render.resolution_x, S.render.resolution_y = res; S.cycles.samples = 24 if not icon else 64
    S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA' if icon else 'RGB'; S.render.filepath = path; bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam); bpy.data.objects.remove(sun)
    for o in objs: o.location = (0, 0, 0)

# ---- shapes
def box(sx, sy, sz, bev=0.0, seg=1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Diagonal((sx, sy, sz, 1)))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=seg, affect='EDGES', profile=0.6)
    return bm
def rock(r, seed, sub=1, sq=(1, 1, 0.7), rough=0.32, flat=0.25):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); R = random.Random(seed); o = Vector((R.uniform(0, 99), R.uniform(0, 99), R.uniform(0, 99)))
    for v in bm.verts:
        v.co *= 1 + rough * noise.noise(v.co * 1.3 + o) + rough * 0.4 * noise.noise(v.co * 3.1 + o); v.co = Vector((v.co.x * sq[0], v.co.y * sq[1], v.co.z * sq[2])) * r
        if v.co.z < -flat * r: v.co.z = -flat * r
    return bm
def cone(r1, r2, h, n=8):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r1, radius2=max(r2, 1e-4), depth=h); bm.transform(Matrix.Translation((0, 0, h / 2))); return bm
def blade(h, w, lean, ang, seg=3, x=0, y=0, tw=0.0):
    """a tapered bent grass blade / leaf strip"""
    bm = bmesh.new(); d = Vector((math.cos(ang), math.sin(ang), 0)); s = Vector((-d.y, d.x, 0)); rows = []
    for i in range(seg):
        t = i / seg; c = Vector((x, y, 0)) + d * lean * t * t + Vector((0, 0, h * (t - 0.25 * lean / max(h, .01) * t * t))); ww = w * (1 - t ** 1.6) * (0.75 + 0.6 * t * (1 - t) * 2)
        rows.append([bm.verts.new(c - s * ww), bm.verts.new(c + s * ww)])
    tip = bm.verts.new(Vector((x, y, 0)) + d * lean + Vector((0, 0, h * (1 - 0.25 * lean / max(h, .01)))))
    for a, b in zip(rows, rows[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
    bm.faces.new((rows[-1][0], rows[-1][1], tip)); return bm
def T(x=0, y=0, z=0, rx=0, ry=0, rz=0, s=1): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X') @ Matrix.Scale(s, 4)
