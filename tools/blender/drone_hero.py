"""Inventory picture of the drone from the game's own model -> models/icons/drone_hero.png. python3 tools/blender/drone_hero.py models/dronekit.glb models/icons/drone_hero.png"""
import bpy, sys, os, math
from mathutils import Vector
src, out = os.path.abspath(sys.argv[-2]), os.path.abspath(sys.argv[-1]); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=src); S = bpy.context.scene
for o in list(S.objects):
    if o.type == 'MESH': o.hide_render = o.name.split('.')[0] != 'drone'
d = next(o for o in S.objects if o.name.split('.')[0] == 'drone'); bpy.context.view_layer.update(); P = [d.matrix_world @ v.co for v in d.data.vertices]; mid = Vector([(min(p[i] for p in P) + max(p[i] for p in P)) / 2 for i in range(3)])
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.rotation_euler = (math.radians(62), 0, math.radians(32)); bpy.context.view_layer.update(); R = cam.rotation_euler.to_matrix()
xs = [(p - mid) @ R.col[0] for p in P]; ys = [(p - mid) @ R.col[1] for p in P]; ar = 520 / 280; cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * ar) * 1.05
cam.location = mid + R.col[0] * (max(xs) + min(xs)) / 2 + R.col[1] * (max(ys) + min(ys)) / 2 + R.col[2] * 10; cam.data.clip_start = 0.01
for e, r, c in ((4.5, (.6, .2, .5), (1, .9, .75)), (2.2, (1.0, -.5, -2.2), (.6, .85, 1))): l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); l.data.energy = e; l.data.color = c; l.rotation_euler = r; S.collection.objects.link(l)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (.6, .7, .72, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .9
S.render.engine = 'CYCLES'; S.cycles.samples = 64; S.render.film_transparent = True; S.view_settings.view_transform = 'Standard'; S.render.resolution_x, S.render.resolution_y = 520, 280; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = out; bpy.ops.render.render(write_still=True)
