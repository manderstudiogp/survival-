# Dec 16 sheets: Blender side of the asset pipeline (run inside Blender: exec(open(D+'/props2_bl.py').read()))
# split GLB (tools/hi3d_split.py, items already in metres) -> <item>_hi; light mesh <item>_lo (weld, drop islands < 40 faces,
# Decimate to the item's budget, Smart UV); bake albedo / normal / AO 1024 from hi to lo; <item>_far = Decimate of lo; export <kit>_lo.glb.
import bpy, bmesh, json, os, math, mathutils
D = '/Users/newlocal/surival-/blender_trees/props/sheets_dec16'


def coll(n):
    c = bpy.data.collections.get(n)
    if not c:
        c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c


def items(kit):
    return json.load(open(f'{D}/{kit}_items.json'))


def import_split(kit):
    """import <kit>_split.glb once; objects <item>_hi in collection <kit>_hi"""
    c = coll(kit + '_hi')
    if len(c.objects): return len(c.objects)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{D}/{kit}_split.glb')
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type != 'MESH':
            bpy.data.objects.remove(o); continue
        for u in list(o.users_collection): u.objects.unlink(o)
        c.objects.link(o); o.name = o.data.name if o.data.name.endswith('_hi') else o.name
    return len(c.objects)


def sel(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o


def lo(kit, it):
    h = bpy.data.objects[it['name'] + '_hi']; n = it['name'] + '_lo'
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    me = h.data.copy(); me.name = n; o = bpy.data.objects.new(n, me); coll(kit + '_lo').objects.link(o)
    o.matrix_world = h.matrix_world.copy()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    seen = set(); kill = []
    for f in bm.faces:
        if f.index in seen: continue
        st = [f]; isl = []; seen.add(f.index)
        while st:
            g = st.pop(); isl.append(g)
            for ed in g.edges:
                for g2 in ed.link_faces:
                    if g2.index not in seen: seen.add(g2.index); st.append(g2)
        if len(isl) < 40: kill += isl
    bmesh.ops.delete(bm, geom=kill, context='FACES'); bm.to_mesh(me); bm.free()
    me.materials.clear(); sel(o)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    r = it['tris'] / max(1, len(me.polygons))
    if r < 1:
        m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = r; bpy.ops.object.modifier_apply(modifier='dec')
    bpy.ops.object.shade_smooth()
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(40))
    except Exception: pass
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.01); bpy.ops.object.mode_set(mode='OBJECT')
    return len(me.polygons)


def bake(kit, it, size=1024):
    n = it['name']; h = bpy.data.objects[n + '_hi']; o = bpy.data.objects[n + '_lo']; sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.cycles.device = 'CPU'
    out = f'{D}/bakes_{kit}'; os.makedirs(out, exist_ok=True)
    mat = bpy.data.materials.get('bakemat_' + n) or bpy.data.materials.new('bakemat_' + n); mat.use_nodes = True; nt = mat.node_tree
    o.data.materials.clear(); o.data.materials.append(mat)
    for nd in list(nt.nodes):
        if nd.type == 'TEX_IMAGE': nt.nodes.remove(nd)
    ext = max(o.dimensions); cage = max(0.01, 0.02 * ext); ray = max(0.03, 0.06 * ext)
    for pas, typ in (('albedo', 'DIFFUSE'), ('normal', 'NORMAL'), ('ao', 'AO')):
        img = bpy.data.images.new(n + '_' + pas, size, size, alpha=False); img.colorspace_settings.name = 'sRGB' if pas == 'albedo' else 'Non-Color'
        tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = img; nt.nodes.active = tn
        sel(o)
        if pas != 'ao': h.select_set(True)
        for x in bpy.data.objects:
            if x.type == 'MESH': x.hide_render = not (x == o or (x == h and pas != 'ao'))
        sc.render.bake.use_selected_to_active = pas != 'ao'; sc.render.bake.cage_extrusion = cage; sc.render.bake.max_ray_distance = ray; sc.render.bake.margin = 8
        if typ == 'DIFFUSE':
            sc.render.bake.use_pass_direct = False; sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True
        bpy.ops.object.bake(type=typ)
        img.filepath_raw = f'{out}/{n}_{pas}.png'; img.file_format = 'PNG'; img.save(); nt.nodes.remove(tn); bpy.data.images.remove(img)
    return 'ok'


def far(kit, it):
    o = bpy.data.objects[it['name'] + '_lo']; n = it['name'] + '_far'
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
    me = o.data.copy(); me.name = n; f = bpy.data.objects.new(n, me); coll(kit + '_lo').objects.link(f); sel(f)
    m = f.modifiers.new('dec', 'DECIMATE'); m.ratio = min(1, it['far'] / max(1, len(me.polygons))); bpy.ops.object.modifier_apply(modifier='dec')
    return len(me.polygons)


def export(kit):
    bpy.ops.object.select_all(action='DESELECT')
    for o in coll(kit + '_lo').objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{D}/{kit}_lo.glb', use_selection=True, export_materials='NONE', export_normals=True, export_texcoords=True)


def thumbs(kit, size=320):
    """one 3/4 view per item (workbench, texture colours) -> thumbs_<kit>/<item>.png"""
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'TEXTURE'
    sc.render.resolution_x = sc.render.resolution_y = size; sc.render.film_transparent = False
    cam = bpy.data.objects.get('thumbcam') or bpy.data.objects.new('thumbcam', bpy.data.cameras.new('thumbcam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.type = 'ORTHO'
    out = f'{D}/thumbs_{kit}'; os.makedirs(out, exist_ok=True)
    hs = list(coll(kit + '_hi').objects)
    for h in hs:
        for x in bpy.data.objects:
            if x.type == 'MESH': x.hide_render = x != h
        bb = [h.matrix_world @ mathutils.Vector(b) for b in h.bound_box]; ctr = sum(bb, mathutils.Vector()) / 8
        r = max((b - ctr).length for b in bb)
        cam.rotation_euler = (math.radians(62), 0, math.radians(35)); d = cam.rotation_euler.to_matrix() @ mathutils.Vector((0, 0, 1))
        cam.location = ctr + d * (r * 4); cam.data.ortho_scale = r * 2.1; cam.data.clip_end = r * 10
        sc.render.filepath = f'{out}/{h.name[:-3]}.png'; bpy.ops.render.render(write_still=True)
    return len(hs)
