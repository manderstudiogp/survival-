"""Fog puffs -> models/fog_puffs.png: 4x4 atlas (256 px cells) of Blender volumes. Rows 0-2 cloud banks, row 3 long thin wisps.
R = how lit (sun from above, shadowed base), A = coverage. python3 tools/blender/fog_puffs.py models/fog_puffs.png"""
import bpy, math, random, sys, os
import numpy as np
from PIL import Image
out = os.path.abspath(sys.argv[-1]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def puff_mat(name, balls, dens, namp, nscale, seed, squash):
    """density = soft union of balls, eaten into by 3D noise, flat-ish base"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    def math_(op, a, b=None, c=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    tc = N('ShaderNodeTexCoord').outputs['Object']; f = None
    for x, y, z, r in balls:
        d = N('ShaderNodeVectorMath'); d.operation = 'SUBTRACT'; L(tc, d.inputs[0]); d.inputs[1].default_value = (x, y, z)
        sc = N('ShaderNodeVectorMath'); sc.operation = 'MULTIPLY'; L(d.outputs[0], sc.inputs[0]); sc.inputs[1].default_value = (1 / r / squash[0], 1 / r, 1 / r / squash[1])
        ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(sc.outputs[0], ln.inputs[0]); b = math_('SUBTRACT', 1, ln.outputs['Value'])
        f = b if f is None else math_('SMOOTH_MAX', f, b, 0.35)
    of = N('ShaderNodeVectorMath'); of.operation = 'ADD'; L(tc, of.inputs[0]); of.inputs[1].default_value = (seed * 3.7, seed * 1.3, seed * 2.1)
    nz = N('ShaderNodeTexNoise'); L(of.outputs[0], nz.inputs['Vector']); nz.inputs['Scale'].default_value = nscale; nz.inputs['Detail'].default_value = 6; nz.inputs['Roughness'].default_value = 0.62
    f = math_('SUBTRACT', f, math_('MULTIPLY', math_('SUBTRACT', nz.outputs[0], 0.40), namp))
    sp = N('ShaderNodeSeparateXYZ'); L(tc, sp.inputs[0]); base = math_('MULTIPLY', math_('ADD', sp.outputs[2], 0.68), 5.0); base = math_('MINIMUM', math_('MAXIMUM', base, 0), 1)
    f = math_('MINIMUM', math_('MAXIMUM', math_('MULTIPLY', f, 3.2), 0), 1); f = math_('MULTIPLY', math_('MULTIPLY', f, f), math_('MULTIPLY', base, dens))
    v = N('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (1, 1, 1, 1); v.inputs['Anisotropy'].default_value = 0.15; L(f, v.inputs['Density'])
    o = N('ShaderNodeOutputMaterial'); L(v.outputs[0], o.inputs['Volume']); return m
R = random.Random(12)
for k in range(16):
    r, c = divmod(k, 4); B = []      # cell coordinates run -1 .. 1, the ground line sits at -0.62
    if r < 3:
        n = R.randint(6, 9); w = R.uniform(0.44, 0.58)
        for i in range(n):
            t = (i + .5) / n * 2 - 1; q = R.uniform(.2, .34) * (1.12 - .5 * abs(t)); B.append((t * w + R.uniform(-.05, .05), R.uniform(-.14, .14), -.46 + q * .8 + R.uniform(0, .1), q))
        for i in range(R.randint(2, 4)): x = R.uniform(-.28, .28); q = R.uniform(.2, .3); B.append((x, R.uniform(-.14, .14), R.uniform(-.24, -.04), q))
        B = [(x * 1.32, y * 1.5, (z + .46) * 1.55 - .62, q * 1.62) for x, y, z, q in B]
        m = puff_mat('p%d' % k, B, 12, 1.25, 2.7, k + 1, (1, 1))
    else:
        for i in range(4): t = i / 3 * 2 - 1; q = R.uniform(.13, .19) * (1.1 - .45 * abs(t)); B.append((t * .38 + R.uniform(-.04, .04), R.uniform(-.06, .06), -.36 + .10 * math.sin(i * 1.7 + k) + R.uniform(0, .05), q))
        B = [(x * 1.45, y * 1.5, (z + .46) * 1.2 - .52, q * 1.6) for x, y, z, q in B]
        m = puff_mat('w%d' % k, B, 8, .95, 1.5, k + 1, (2.1, .75))
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (1, .5, 1) ; o.data.transform(__import__('mathutils').Matrix.Scale(1.96, 4)); o.location = (c * 2, 0, (3 - r) * 2)
    o.data.transform(__import__('mathutils').Matrix.Identity(4)); o.data.materials.append(m)
    # light only from this cell: neighbours are far enough apart sideways, and cells above would shade it, so each row sits further back
    o.location.y = r * 6
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 5.0; sun.data.angle = .3; sun.rotation_euler = (math.radians(28), math.radians(-14), 0); S.collection.objects.link(sun)
S.world = bpy.data.worlds.new('w'); S.world.use_nodes = True; S.world.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); S.world.node_tree.nodes['Background'].inputs[1].default_value = .17
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = 8; cam.location = (3, -10, 3); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.clip_end = 60
S.render.engine = 'CYCLES'; S.cycles.samples = int(os.environ.get('SPP', 96)); S.cycles.use_denoising = True; S.cycles.volume_bounces = 3; S.cycles.max_bounces = 4
for a, v in (('volume_step_rate', 1.5), ('volume_max_steps', 128), ('volume_biased', True)):
    if hasattr(S.cycles, a): setattr(S.cycles, a, v)
S.render.resolution_x = S.render.resolution_y = int(os.environ.get('RES', 1024)); S.render.film_transparent = True; S.view_settings.view_transform = 'Raw'
S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGBA'; S.render.image_settings.color_depth = '32'; tmp = out + '.exr'; S.render.filepath = tmp; bpy.ops.render.render(write_still=True)
im = bpy.data.images.load(tmp); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1].copy(); os.remove(tmp)
import cv2
A = cv2.GaussianBlur(np.clip(a[..., 3], 0, 1), (0, 0), 1.0); lum = a[..., 0]      # EXR is premultiplied
P = cv2.GaussianBlur(lum, (0, 0), 1.4); W = cv2.GaussianBlur(np.clip(a[..., 3], 0, 1), (0, 0), 1.4); lit = P / np.maximum(W, 1e-3)
v = lit[W > .3]; lo, hi = np.percentile(v, 4), np.percentile(v, 97); print('lit range', lo, hi); lit = np.clip((lit - lo) / (hi - lo), 0, 1); lit = np.where(W > .02, lit, .5)
s = w // 4; g = np.abs(np.arange(w) % s - (s - 1) / 2) / (s / 2); e = 1 - np.clip((g - .86) / .12, 0, 1); A *= np.minimum.outer(e, e)      # nothing touches a cell edge
Image.fromarray((np.dstack([lit * .70 + .03, lit * .70 + .03, lit * .70 + .03, A]) * 255).clip(0, 255).astype(np.uint8)).save(out); print('cover', float(A.mean()))
