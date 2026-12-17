#!/usr/bin/env python3
"""Hi3D asset sheet -> one GLB with each asset as its own textured mesh, in metres, for the Blender bake (lo / far / albedo-normal-AO).

  python3 tools/hi3d_split.py tools/cfg/sheets_dec16.json <sheet dir> <out dir>

For every kit in the config: the sheet is split like hi3d_pack.split (welded parts, overlapping boxes merged, top row first, left to
right); a merged group can be split again into pieces whose front-view (x,y) footprints touch ("sub", left to right). Each item is
levelled if asked ("log": longest axis level along x; "panel": thinnest axis vertical; "box": principal axes onto the nearest world axes; "fence": turned about y so its thin axis is z). Then every item but logs is turned about y to its smallest footprint (Hi3D draws props at a three-quarter angle; "noyaw" skips it), centred in x/z, stood on y=0 and scaled to its
"size". Writes <out>/<kit>_split.glb (meshes <item>_hi, the sheet's own texture) and <out>/<kit>_items.json (name, tris, far, cat).
"""
import sys, os, json, struct, io
import numpy as np
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hi3d_import import load_glb
from hi3d_pack import split


def pieces(V, F):
    """front-view blobs of one group: rasterise at 2.5 mm, close one cell, label; faces by centroid; left to right"""
    T = V[F]; lo = T.reshape(-1, 3).min(0); c = 0.0025
    pts = np.concatenate([T.reshape(-1, 3), T.mean(1)]); ij = np.floor((pts[:, :2] - lo[:2]) / c).astype(int)
    W, H = ij.max(0) + 1; occ = np.zeros((W, H), bool); occ[ij[:, 0], ij[:, 1]] = True
    lab, n = ndimage.label(ndimage.binary_closing(occ, iterations=1))
    fl = lab[tuple(np.floor((T.mean(1)[:, :2] - lo[:2]) / c).astype(int).T)]
    out = [fl == k for k in range(1, n + 1) if (fl == k).sum() >= 300]
    out.sort(key=lambda m: T[m].reshape(-1, 3)[:, 0].min())
    return out


def rot_to(a, b):
    """rotation matrix taking unit vector a onto unit vector b"""
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); v = np.cross(a, b); c = float(a @ b)
    if np.linalg.norm(v) < 1e-9: return np.eye(3) if c > 0 else np.diag([1, -1, -1.])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K * (1 / (1 + c))


def level(P, how):
    c = P - P.mean(0); w, E = np.linalg.eigh(c.T @ c)
    if how == 'fence':   # turn about y only: thinnest horizontal axis -> z
        xz = c[:, [0, 2]]; w2, E2 = np.linalg.eigh(xz.T @ xz); a = E2[:, 1]; ang = np.arctan2(a[1], a[0])
        if abs(ang) > np.pi / 2: ang -= np.pi * np.sign(ang)
        cs, sn = np.cos(ang), np.sin(ang); return P @ np.array([[cs, 0, sn], [0, 1, 0], [-sn, 0, cs]]).T
    if how == 'box':     # each principal axis onto the world axis it is closest to (a tipped box stood square)
        R = np.zeros((3, 3)); used = set()
        for k in np.argsort(-np.abs(E).max(0)):
            ax = [a for a in np.argsort(-np.abs(E[:, k])) if a not in used][0]; used.add(ax); R[ax] = E[:, k] * np.sign(E[ax, k])
        return P @ R.T
    if how == 'log':     # longest axis -> x (keep its sign pointing +x)
        a = E[:, 2] * np.sign(E[0, 2] or 1); R = rot_to(a, np.array([1, 0, 0.]))
    else:                # panel: thinnest axis -> +y (normal up)
        n = E[:, 0] * np.sign(E[1, 0] or 1); R = rot_to(n, np.array([0, 1, 0.]))
    return P @ R.T


def square(P):
    """turn about y (within +-45 deg) to the smallest footprint box: Hi3D draws its props at a three-quarter angle"""
    xz = P[:, [0, 2]] - P[:, [0, 2]].mean(0); best = (1e9, 0.)
    for a in np.radians(np.arange(-45, 45.1, 0.5)):
        c, s = np.cos(a), np.sin(a); q = xz @ np.array([[c, -s], [s, c]]); ar = np.ptp(q[:, 0]) * np.ptp(q[:, 1])
        if ar < best[0]: best = (ar, a)
    c, s = np.cos(best[1]), np.sin(best[1]); R = np.array([[c, -s], [s, c]]); q = P[:, [0, 2]] @ R
    return np.c_[q[:, 0], P[:, 1], q[:, 1]], float(np.degrees(best[1]))


def scale_of(ext, size):
    """size: {'x'|'y'|'z'|'h': metres}; one entry = uniform, two = per-axis (the third axis takes their mean)"""
    s = {}
    for k, m in size.items():
        if k == 'h': s['x'] = s['z'] = m / max(ext[0], ext[2])
        else: s[k] = m / ext['xyz'.index(k)]
    vals = list(s.values()); u = float(np.mean(vals))
    return np.array([s.get('x', u), s.get('y', u), s.get('z', u)]) if len(size) > 1 else np.array([vals[0]] * 3)


def write_glb(path, meshes, img_bytes):
    geo = b''; bvs = []; acc = []; ms = []; nodes = []
    def add(arr, target):
        nonlocal geo
        b = arr.tobytes(); geo += b'\0' * ((-len(geo)) % 4); bvs.append({'buffer': 0, 'byteOffset': len(geo), 'byteLength': len(b), 'target': target}); geo += b
        return len(bvs) - 1
    for name, P, UV, I in meshes:
        p = P.astype('<f4'); a = add(p, 34962); b = add(UV.astype('<f4'), 34962); c = add(I.astype('<u4').ravel(), 34963)
        acc += [{'bufferView': a, 'componentType': 5126, 'count': len(p), 'type': 'VEC3', 'min': p.min(0).tolist(), 'max': p.max(0).tolist()},
                {'bufferView': b, 'componentType': 5126, 'count': len(p), 'type': 'VEC2'},
                {'bufferView': c, 'componentType': 5125, 'count': I.size, 'type': 'SCALAR'}]
        a0 = len(acc) - 3; ms.append({'name': name, 'primitives': [{'attributes': {'POSITION': a0, 'TEXCOORD_0': a0 + 1}, 'indices': a0 + 2, 'material': 0}]})
        nodes.append({'name': name, 'mesh': len(ms) - 1})
    geo += b'\0' * ((-len(geo)) % 4); iv = len(bvs); bvs.append({'buffer': 0, 'byteOffset': len(geo), 'byteLength': len(img_bytes)}); geo += img_bytes
    geo += b'\0' * ((-len(geo)) % 4)
    J = {'asset': {'version': '2.0', 'generator': 'Paperland hi3d_split'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes, 'meshes': ms,
         'accessors': acc, 'bufferViews': bvs, 'buffers': [{'byteLength': len(geo)}], 'images': [{'bufferView': iv, 'mimeType': 'image/jpeg'}],
         'samplers': [{}], 'textures': [{'source': 0, 'sampler': 0}],
         'materials': [{'name': 'sheet', 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 1}, 'doubleSided': True}]}
    js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(geo)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js); f.write(struct.pack('<II', len(geo), 0x004E4942)); f.write(geo)


def sheet_jpeg(path):
    f = open(path, 'rb').read(); cl = struct.unpack('<I', f[12:16])[0]; j = json.loads(f[20:20 + cl]); B = f[20 + cl + 8:]
    bv = j['bufferViews'][j['images'][0]['bufferView']]; o = bv.get('byteOffset', 0); return B[o:o + bv['byteLength']]


def main(cfgp, sdir, odir):
    cfg = json.load(open(cfgp)); os.makedirs(odir, exist_ok=True)
    for kit, K in cfg['kits'].items():
        src = os.path.join(sdir, K['src']); V, UV, I, img = load_glb(src); G = split(V, I); subs = {}; meshes = []; info = []
        for it in K['items']:
            sel = G[it['g']][0]; F = I[sel]
            if 'sub' in it:
                if it['g'] not in subs: subs[it['g']] = pieces(V, F)
                F = F[subs[it['g']][it['sub']]]
            if 'yr' in it:   # keep faces whose centroid y (sheet front view) lies in [yr0, yr1): splits pieces that touch
                cy = V[F].mean(1)[:, 1]; F = F[(cy >= it['yr'][0]) & (cy < it['yr'][1])]
            u, inv = np.unique(F, return_inverse=True); P = V[u].copy(); Ix = inv.reshape(-1, 3); T = UV[u]
            if it.get('level'): P = level(P, it['level'])
            yaw = 0.
            if not it.get('noyaw') and it.get('level') not in ('log',): P, yaw = square(P)
            lo, hi = P.min(0), P.max(0); s = scale_of(hi - lo, it['size'])
            P = np.c_[(P[:, 0] - (lo[0] + hi[0]) / 2) * s[0], (P[:, 1] - lo[1]) * s[1], (P[:, 2] - (lo[2] + hi[2]) / 2) * s[2]]
            ext = P.max(0) - P.min(0)
            meshes.append((it['name'] + '_hi', P, T, Ix))
            info.append({k: it[k] for k in ('name', 'tris', 'far', 'cat')} | {'size': [round(float(e), 3) for e in ext], 'hi_tris': len(Ix)})
            print(f"  {kit:9s} {it['name']:18s} {len(Ix):7d} tris  {ext[0]:.2f} x {ext[1]:.2f} x {ext[2]:.2f} m  yaw {yaw:+.1f}")
        write_glb(os.path.join(odir, kit + '_split.glb'), meshes, sheet_jpeg(src))
        json.dump(info, open(os.path.join(odir, kit + '_items.json'), 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:4])
