"""Stylized grass clumps -> models/grass_cards.png (2048x512, 4 clumps side-on, grey luminance + alpha).
Run: python3 tools/blender/grass_cards.py models/grass_cards.png   (pip bpy 5.3) or blender -b -P ... -- out.png"""
import bpy, math, random, sys, os
import numpy as np
out = os.path.abspath(sys.argv[-1]); tmp = out + '.tmp.png'
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
mat = bpy.data.materials.new('blade'); mat.use_nodes = True; nt = mat.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); a = nt.nodes.new('ShaderNodeAttribute')
a.attribute_name = 'shade'; nt.links.new(a.outputs['Color'], e.inputs['Color']); nt.links.new(e.outputs[0], o.inputs[0])

# clumps: (seed, blades, height, spread of tips, width, droop)
# Jan 2: three times the blades, half as wide, more of them bent over (they read as leeks before)
CL = [(3, 240, 0.97, 0.40, 0.0100, 0.40), (8, 260, 0.80, 0.44, 0.0094, 0.62), (21, 230, 0.97, 0.36, 0.0104, 0.32), (34, 250, 0.88, 0.46, 0.0092, 0.75)]
N = 12
for ci, (seed, n, H, sp, wid, droop) in enumerate(CL):
    R = random.Random(seed); V, F, C = [], [], []
    for b in range(n):
        d = b / (n - 1)                       # 0 back .. 1 front
        x0 = R.uniform(-1, 1) * 0.27 * R.uniform(0.6, 1)
        h = H * (1 - 0.48 * d) * R.uniform(0.55, 1.0) * (1 - 0.55 * abs(x0) / 0.3 * 0.6)
        lean = x0 * 1.1 + R.uniform(-1, 1) * sp * 0.5
        tip = x0 + lean; tip = 0.44 * math.tanh(tip / 0.44); w = wid * R.uniform(0.75, 1.3) * (0.85 + 0.3 * d)
        dr = droop * abs(tip - x0) * R.uniform(0.6, 1.2)
        tone = 0.74 + 0.34 * d + R.uniform(-0.22, 0.24); y = -d * 0.6 - R.random() * 0.01
        side = 1 if R.random() < 0.72 else -1     # which half of the fold catches the light
        c = []
        for i in range(N + 1):
            t = i / N
            c.append((x0 + (tip - x0) * t ** 1.9, h * (t - dr * t ** 3.2)))
        for i, (cx, cz) in enumerate(c):
            t = i / N; p, q = c[max(0, i - 1)], c[min(N, i + 1)]
            tx, tz = q[0] - p[0], q[1] - p[1]; L = math.hypot(tx, tz) or 1; nx, nz = tz / L, -tx / L
            ww = w * (0.62 + 0.38 * math.sin(min(1, t * 2.2) * math.pi / 2)) * (1 - max(0, (t - 0.3) / 0.7) ** 1.7)
            o0 = len(V)
            g = (0.24 + 0.36 * min(1, t * 1.25) + 0.10 * t * t) * tone
            for s in (-1, 0, 1):
                V.append((cx + nx * ww * s, y - (0.003 if s == 0 else 0), cz + nz * ww * s))
            C.append((g * (1.13 if side < 0 else 0.86), g * (0.86 if side < 0 else 1.13)))
            if i < N:
                F.append((o0, o0 + 1, o0 + 4, o0 + 3, 0, i)); F.append((o0 + 1, o0 + 2, o0 + 5, o0 + 4, 1, i))
                F[-1] += (len(C) - 1,); F[-2] += (len(C) - 1,)
    me = bpy.data.meshes.new('c%d' % ci); me.from_pydata(V, [], [f[:4] for f in F]); col = me.color_attributes.new('shade', 'FLOAT_COLOR', 'CORNER')
    for k, f in enumerate(F):
        lo, hi = C[f[6]][f[4]], C[f[6] + 1][f[4]]
        for j, v in enumerate((lo, lo, hi, hi)): col.data[k * 4 + j].color = (v, v, v, 1)
    me.materials.append(mat); ob = bpy.data.objects.new('clump%d' % ci, me); ob.location.x = ci; S.collection.objects.link(ob)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); S.collection.objects.link(cam); S.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 4; cam.location = (1.5, -5, 0.495); cam.rotation_euler = (math.pi / 2, 0, 0)
S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = False; S.cycles.max_bounces = 0
S.render.resolution_x, S.render.resolution_y = 2048, 512; S.render.film_transparent = True; S.view_settings.view_transform = 'Raw'
S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.render.filepath = tmp
bpy.ops.render.render(write_still=True)
# bleed the blade grey into the empty pixels so mipmaps get no dark fringe
from PIL import Image
im = np.asarray(Image.open(tmp)).astype(np.float32) / 255; al = im[..., 3]; g = im[..., 0]
import cv2
num, den = g * al, al.copy(); fill = g.copy(); done = al > 0.02
for r in (3, 9, 27, 81, 243):
    k = 2 * r + 1; a_, b_ = cv2.blur(num, (k, k)), cv2.blur(den, (k, k)); m = (~done) & (b_ > 1e-3); fill[m] = a_[m] / b_[m]; done |= m
fill[~done] = 0.45
print('mean grey', float((g * al).sum() / al.sum()), 'cover', float((al > .45).mean()))
Image.fromarray((np.dstack([fill, fill, fill, al]) * 255).clip(0, 255).astype(np.uint8)).save(out); os.remove(tmp)
