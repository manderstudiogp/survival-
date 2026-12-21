"""Hi3D cats (one textured mesh each) -> models/catkit.glb + catkit_color.jpg (atlas, 3x2 tiles of 1024).
Texture-preserving quadric decimation (pymeshlab), head toward +z, feet on y=0, centred, scaled by height, smooth normals.
usage: python3 -I cat_pack.py <out_models_dir> name:height:tris:src.glb ...
"""
import sys, os, json, struct
import numpy as np, trimesh, pymeshlab
from PIL import Image

out = sys.argv[1]; items = [a.split(':', 3) for a in sys.argv[2:]]
T = 1024; COLS = 3; ROWS = (len(items) + COLS - 1) // COLS
atlas = Image.new('RGB', (T * COLS, T * ROWS), (128, 128, 128))
meshes = []
for k, (name, h, tris, src) in enumerate(items):
    g = list(trimesh.load(src, force='scene').geometry.values())[0]
    V = np.asarray(g.vertices, float); F = np.asarray(g.faces); UV = np.asarray(g.visual.uv, float)
    img = g.visual.material.baseColorTexture.convert('RGB')
    ms = pymeshlab.MeshSet()
    ms.add_mesh(pymeshlab.Mesh(vertex_matrix=V, face_matrix=F, v_tex_coords_matrix=UV))
    ms.compute_texcoord_transfer_vertex_to_wedge()
    ms.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=int(tris), qualitythr=1.0,
        preserveboundary=False, planarquadric=True, extratcoordw=1.0)
    m = ms.current_mesh()
    v = m.vertex_matrix(); f = m.face_matrix(); w = m.wedge_tex_coord_matrix().reshape(-1, 2)
    P = v[f].reshape(-1, 3)
    key = np.c_[np.round(P * 1e5), np.round(w * 1e5)]
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    inv = inv.ravel()
    pos = P[first]; uv = w[first]; idx = inv.reshape(-1, 3)
    # place: feet y=0, centred x/z, height h metres
    lo, hi = pos.min(0), pos.max(0); s = float(h) / (hi[1] - lo[1])
    pos = (pos - [(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]) * s
    # smooth normals shared across uv seams (by position)
    fn = np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]])
    pk = np.unique(np.round(pos * 1e5), axis=0, return_inverse=True)[1].ravel()
    acc = np.zeros((pk.max() + 1, 3))
    for c in range(3): np.add.at(acc, pk[idx[:, c]], fn)
    nor = acc[pk]; nor /= np.linalg.norm(nor, axis=1, keepdims=True) + 1e-12
    # atlas tile
    cx, cy = k % COLS, k // COLS
    atlas.paste(img.resize((T, T), Image.LANCZOS), (cx * T, cy * T))
    u2 = (cx + np.clip(uv[:, 0], 0, 1) * (T - 1) / T + 0.5 / T) / COLS
    v2 = (cy + (1 - np.clip(uv[:, 1], 0, 1)) * (T - 1) / T + 0.5 / T) / ROWS   # glTF uv: top-left origin
    meshes.append((name, pos.astype(np.float32), nor.astype(np.float32), np.c_[u2, v2].astype(np.float32), idx.astype(np.uint32)))
    print(name, 'tris', len(idx), 'verts', len(pos), 'size', np.round(pos.max(0) - pos.min(0), 3))
    del ms, g

atlas.save(os.path.join(out, 'catkit_color.jpg'), quality=88)
# --- write glb (embedded texture as image bufferView so the kit material finds a map) ---
bin_ = bytearray(); bvs = []; accs = []
def add(arr, target, typ, mm=False):
    while len(bin_) % 4: bin_.append(0)
    off = len(bin_); bin_.extend(arr.tobytes())
    bvs.append({'buffer': 0, 'byteOffset': off, 'byteLength': arr.nbytes, **({'target': target} if target else {})})
    a = {'bufferView': len(bvs) - 1, 'componentType': 5126 if arr.dtype == np.float32 else 5125,
         'count': len(arr), 'type': typ}
    if mm: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accs.append(a); return len(accs) - 1
nodes, gm = [], []
for name, p, n, t, i in meshes:
    ap = add(p, 34962, 'VEC3', True); an = add(n, 34962, 'VEC3'); at = add(t, 34962, 'VEC2'); ai = add(i.ravel(), 34963, 'SCALAR')
    gm.append({'name': name, 'primitives': [{'attributes': {'POSITION': ap, 'NORMAL': an, 'TEXCOORD_0': at}, 'indices': ai, 'material': 0}]})
    nodes.append({'name': name, 'mesh': len(gm) - 1})
jpg = open(os.path.join(out, 'catkit_color.jpg'), 'rb').read()
while len(bin_) % 4: bin_.append(0)
bvs.append({'buffer': 0, 'byteOffset': len(bin_), 'byteLength': len(jpg)}); bin_.extend(jpg)
while len(bin_) % 4: bin_.append(0)
J = {'asset': {'version': '2.0', 'generator': 'cat_pack.py'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}],
     'nodes': nodes, 'meshes': gm, 'accessors': accs, 'bufferViews': bvs, 'buffers': [{'byteLength': len(bin_)}],
     'images': [{'bufferView': len(bvs) - 1, 'mimeType': 'image/jpeg'}], 'textures': [{'source': 0, 'sampler': 0}],
     'samplers': [{'magFilter': 9729, 'minFilter': 9987}],
     'materials': [{'name': 'cat', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 1}}]}
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
with open(os.path.join(out, 'catkit.glb'), 'wb') as fo:
    fo.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(bin_)))
    fo.write(struct.pack('<II', len(js), 0x4E4F534A)); fo.write(js)
    fo.write(struct.pack('<II', len(bin_), 0x004E4942)); fo.write(bytes(bin_))
os.remove(os.path.join(out, 'catkit_color.jpg'))  # embedded in the glb
print('glb bytes', os.path.getsize(os.path.join(out, 'catkit.glb')))
