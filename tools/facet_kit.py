#!/usr/bin/env python3
"""Textured tree kit -> faceted, flat-coloured kit in the game's own art style (models/facetkit.json).

  python3 tools/facet_kit.py            (reads models/treekit.json + models/treekit_color.jpg)

Each tree keeps its height, footprint and colours, but its crown becomes a handful of solid faceted clumps (convex hulls of
k-means clusters of the leafy faces) with one flat colour each, and its trunk a tapered six-sided post. No leaf texture, no cutout
cards: outlines are a few clean edges, so the trees fog and blur like the rest of Paperland. Output like blender_art_pack.py:
POSITION + COLOR_0 per face (sRGB palette values), names kept (spruce_twist, ...).
"""
import json, base64, struct, re, colorsys, numpy as np, trimesh
from PIL import Image
from scipy.cluster.vq import kmeans2

SRC, IMG, OUT = 'models/treekit.json', 'models/treekit_color.jpg', 'models/facetkit.json'
SKIP = re.compile(r'_(far|xfar|fluff)$')
CAT = {**{n: 'conifer' for n in ['spruce_droop','redwood_olive','spruce_twist','spruce_blue','pine_bonsai','fir_dark','fir_slim','pine_lodge','pine_scots']},
       **{n: 'autumn' for n in ['aspen_gold','larch_tiers','redwood_rust','larch_gold','fir_rust','pine_umbrella']},
       **{n: 'snowy' for n in ['spruce_snow','fir_frost','spruce_frost']}, **{n: 'dead' for n in ['snag_burnt','snag_grey']}}
NAME = ''


def load():
    j = json.load(open(SRC)); buf = base64.b64decode(j['buffers'][0]['uri'].split(',', 1)[1])
    def acc(i):
        a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        dt = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[a['componentType']]
        x = np.frombuffer(buf, dt, a['count'] * k, bv.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], k).astype(np.float64)
        return x if k > 1 else x[:, 0]
    out = {}
    for m in j['meshes']:
        if SKIP.search(m['name']): continue
        p = m['primitives'][0]; A = p['attributes']
        out[m['name']] = (acc(A['POSITION']), acc(A['TEXCOORD_0']), acc(p['indices']).astype(int))
    return out


def tree(P, UV, I, tex, rng):
    W, H = tex.shape[1], tex.shape[0]
    F = I.reshape(-1, 3); cen = P[F].mean(1); uvc = UV[F].mean(1)
    px = np.clip((uvc[:, 0] % 1) * (W - 1), 0, W - 1).astype(int); py = np.clip((uvc[:, 1] % 1) * (H - 1), 0, H - 1).astype(int)
    col = tex[py, px] / 255.0
    area = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1) * 0.5
    hsv = np.array([colorsys.rgb_to_hsv(*c) for c in col])
    ytop = P[:, 1].max()
    # leafy = colourful (green / gold / red), or anything high in the crown; trunk = dull brown-grey low down
    leafy = ((hsv[:, 1] > 0.28) & ~((hsv[:, 0] > 0.04) & (hsv[:, 0] < 0.11) & (hsv[:, 2] < 0.45))) | (cen[:, 1] > ytop * 0.55)
    leafy &= cen[:, 1] > ytop * 0.12
    tris, cols = [], []

    def add(mesh, c, jitter=0.05):
        for f in mesh.faces:
            v = mesh.vertices[f]
            n = np.cross(v[1] - v[0], v[2] - v[0]); ln = np.linalg.norm(n)
            if ln < 1e-9: continue
            k = 1 + rng.uniform(-jitter, jitter)
            tris.append(v); cols.append(np.clip(c * k, 0, 1))

    def wavg(mask):
        w = area[mask] + 1e-9; return (col[mask] * w[:, None]).sum(0) / w.sum()

    def lift(c):   # the atlas carries baked shade (x0.6 AO) and reads dark: bring it back to a bright palette colour
        h, sa, v = colorsys.rgb_to_hsv(*np.clip(c, 0, 1)); return np.array(colorsys.hsv_to_rgb(h, min(1, sa * 1.1), float(np.clip(v * 1.55, 0.38, 0.85))))
    pine = CAT.get(NAME) in ('conifer', 'snowy') or NAME in ('fir_rust', 'larch_tiers', 'larch_gold')   # cone-shaped autumn conifers too
    if CAT.get(NAME) == 'dead': leafy[:] = False   # snags: bare trunk and a few broken branches
    if leafy.sum() > 20:
        pts = cen[leafy]; a = area[leafy]; cc = col[leafy]; ctr = np.average(pts, 0, a + 1e-9)
        crown_lo = np.percentile(pts[:, 1], 4); ctop = pts[:, 1].max()
        rad = np.sqrt(((pts[:, [0, 2]] - ctr[[0, 2]]) ** 2).sum(1))
        if pine:
            # stacked faceted cones (the game's own pine look), each tier as wide as the crown is at that height
            nt = 4 if ctop - crown_lo > 4 else 3; edges = np.linspace(crown_lo, ctop, nt + 1)
            for t in range(nt):
                y0, y1 = edges[t], edges[t + 1]; m = (pts[:, 1] >= y0 - 0.3) & (pts[:, 1] <= y1 + 0.3)
                r = np.percentile(rad[m], 85) if m.sum() > 4 else 0.6
                r = max(0.35, r * (1.08 - 0.06 * t)); h = (y1 - y0) * 1.75 if t < nt - 1 else (ctop - y0) * 1.05
                cone = trimesh.creation.cone(radius=r, height=h, sections=7)
                v = cone.vertices.copy(); cone.vertices = np.column_stack([v[:, 0] + ctr[0], v[:, 2] + y0 - (0.25 if t else 0), v[:, 1] + ctr[2]])
                cm = m if m.sum() else slice(None)
                add(cone, lift(np.median(cc[cm], 0)) * (1.0 + 0.05 * t), 0.06)
        else:
            # leafy crown: a few faceted blobs where the foliage masses are
            span = np.ptp(pts, 0); k = int(np.clip(round(span[0] * span[1] * span[2] / 14.0), 3, 6))
            _, lab = kmeans2(pts, k, minit='++', seed=7)
            for c in range(k):
                m = lab == c
                if m.sum() < 8: continue
                q = pts[m]; cq = np.average(q, 0, a[m] + 1e-9); d = np.linalg.norm(q - cq, axis=1)
                r = max(0.45, np.percentile(d, 80) * 1.05)
                ico = trimesh.creation.icosphere(subdivisions=1, radius=1.0)
                v = ico.vertices * r * np.array([1.0, 0.82, 1.0]) * rng.uniform(0.92, 1.08, (len(ico.vertices), 1))
                ico.vertices = v + cq
                add(ico, lift(np.median(cc[m], 0)), 0.07)
    else:
        crown_lo = ytop  # snag: all trunk

    # trunk: tapered hexagonal post from the ground into the crown
    tm = ~leafy
    tc = wavg(tm) if tm.sum() else np.array([0.36, 0.27, 0.2])
    low = P[P[:, 1] < max(0.6, ytop * 0.08)]
    base = low[:, [0, 2]].mean(0) if len(low) else np.zeros(2)
    r0 = float(np.clip(np.sqrt(((low[:, [0, 2]] - base) ** 2).sum(1)).mean() * 0.9 if len(low) else 0.2, 0.1, 0.45))
    top = min(ytop * 0.92, crown_lo + (ytop - crown_lo) * 0.45) if leafy.sum() > 20 else ytop
    cyl = trimesh.creation.cylinder(radius=1, height=1, sections=6)
    v = cyl.vertices.copy(); t = v[:, 2] + 0.5          # 0 at base, 1 at top
    v[:, :2] *= (r0 * (1 - 0.55 * t))[:, None]
    cyl.vertices = np.column_stack([v[:, 0] + base[0], t * top, v[:, 1] + base[1]])
    add(cyl, lift(tc) * 0.8, 0.03)
    if CAT.get(NAME) == 'dead':
        for k in range(3):
            y = top * (0.45 + 0.17 * k); a = rng.uniform(0, 6.283) + k * 2.1; L = top * (0.22 - 0.04 * k)
            br = trimesh.creation.cylinder(radius=r0 * 0.35, height=L, sections=5)
            d = np.array([np.cos(a) * 0.8, 0.6, np.sin(a) * 0.8]); d /= np.linalg.norm(d)
            br.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], d))
            br.vertices = br.vertices[:, [0, 2, 1]] * np.array([1, 1, 1]) if False else br.vertices
            br.apply_translation(np.array([base[0], y, base[1]]) + d * L * 0.5)
            add(br, lift(tc) * 0.75, 0.03)
    return np.array(tris).reshape(-1, 3), np.array(cols)


def main():
    tex = np.asarray(Image.open(IMG).convert('RGB')).astype(np.float64)
    rng = np.random.default_rng(11)
    geo = b''; acs = []; bvs = []; meshes = []; nodes = []
    def add(arr, t):
        nonlocal geo
        bb = arr.tobytes(); geo += b'\0' * ((-len(geo)) % 4); bvs.append({'buffer': 0, 'byteOffset': len(geo), 'byteLength': len(bb), 'target': t}); geo += bb; return len(bvs) - 1
    global NAME
    for nm, (P, UV, I) in load().items():
        NAME = nm; Pt, C = tree(P, UV, I, tex, rng)
        Pv = Pt.astype('<f4'); Cv = np.repeat(C, 3, 0).astype('<f4')
        a0 = len(acs); ia = add(Pv, 34962); ic = add(Cv, 34962)
        acs += [{'bufferView': ia, 'componentType': 5126, 'count': len(Pv), 'type': 'VEC3', 'min': Pv.min(0).tolist(), 'max': Pv.max(0).tolist()},
                {'bufferView': ic, 'componentType': 5126, 'count': len(Pv), 'type': 'VEC3'}]
        meshes.append({'name': nm, 'primitives': [{'attributes': {'POSITION': a0, 'COLOR_0': a0 + 1}}]}); nodes.append({'name': nm, 'mesh': len(meshes) - 1})
        print(f'  {nm:14s} {len(Pv)//3:4d} tris  h {Pv[:,1].max():5.2f}  base {Pv[:,1].min():5.2f}')
    J = {'asset': {'version': '2.0', 'generator': 'Paperland facet_kit'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': meshes,
         'accessors': acs, 'bufferViews': bvs, 'buffers': [{'byteLength': len(geo), 'uri': 'data:application/octet-stream;base64,' + base64.b64encode(geo).decode()}]}
    json.dump(J, open(OUT, 'w'), separators=(',', ':')); print(f'wrote {OUT} ({len(geo)//1024} KB)')


if __name__ == '__main__':
    main()
