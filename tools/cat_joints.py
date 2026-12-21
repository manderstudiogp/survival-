"""Find rig joints on each packed cat (head +z, y up, feet y=0) and draw side/top overlays.
Writes joints into catkit.glb node extras.  usage: python3 -I cat_joints.py catkit.glb out.png"""
import sys, json, struct, numpy as np
from PIL import Image, ImageDraw

src, outp = sys.argv[1], sys.argv[2]
b = open(src, 'rb').read(); jl = struct.unpack_from('<I', b, 12)[0]
J = json.loads(b[20:20 + jl]); BIN = b[20 + jl + 8:]
def acc(i, n):
    a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]
    return np.frombuffer(BIN, np.float32 if a['componentType'] == 5126 else np.uint32, a['count'] * n, bv['byteOffset']).reshape(-1, n) if n > 1 else \
        np.frombuffer(BIN, np.uint32, a['count'], bv['byteOffset'])

def chain(pts, a, b, n):
    return [list(np.round(a + (b - a) * t, 4)) for t in np.linspace(0, 1, n)]

out = {}; panels = []
for node in J['nodes']:
    m = J['meshes'][node['mesh']]['primitives'][0]; V = acc(m['attributes']['POSITION'], 3).copy()
    H = V[:, 1].max(); z0, z1 = V[:, 2].min(), V[:, 2].max(); L = z1 - z0
    # legs: low vertices, split front/back by z gap and left/right by x
    low = V[V[:, 1] < 0.12 * H]
    zs = np.sort(low[:, 2]); gap = np.argmax(np.diff(zs)); zsplit = (zs[gap] + zs[gap + 1]) / 2
    legs = {}
    for fb, sel in (('f', low[:, 2] > zsplit), ('r', low[:, 2] <= zsplit)):
        P = low[sel]
        for lr, s2 in (('L', P[:, 0] > 0), ('R', P[:, 0] <= 0)):
            Q = P[s2]; legs[fb + lr] = np.array([Q[:, 0].mean(), 0.0, Q[:, 2].mean()])
    fz = (legs['fL'][2] + legs['fR'][2]) / 2; rz = (legs['rL'][2] + legs['rR'][2]) / 2
    # body height profile: top of torso at z (excluding head/ears via z-range)
    def top_at(z, w=0.03 * L):
        s = np.abs(V[:, 2] - z) < w; return V[s, 1].max()
    def bot_at(z, w=0.03 * L, ymin=0.3 * H):
        s = (np.abs(V[:, 2] - z) < w) & (V[:, 1] > ymin); return V[s, 1].min() if s.any() else ymin
    # head: points in front of the front legs and high
    kit = L < 0.4
    hd = V[(V[:, 2] > z1 - (0.30 if kit else 0.19) * L) & (V[:, 1] > 0.5 * H) & (np.abs(V[:, 0]) < 0.6 * np.abs(V[:, 0]).max())]
    hz = z1 - (0.17 if kit else 0.10) * L
    ring = V[(np.abs(V[:, 2] - hz) < 0.03 * L) & (V[:, 1] > 0.55 * H)]
    hy0 = ring[:, 1].min(); hy1 = np.percentile(ring[:, 1], 90)
    headC = np.array([0, hy0 + 0.5 * (hy1 - hy0), hz])
    nose = np.array([0, headC[1] - 0.06 * H, z1 - 0.02 * L])
    def ear(sg):
        e = hd[sg * hd[:, 0] > 0.01 * H]; return e[e[:, 1] >= np.percentile(e[:, 1], 95)].mean(0)
    earL, earR = ear(1), ear(-1)
    # spine: hips over rear legs, chest over front legs, at ~60% of torso depth
    def mid(z): t, bt = top_at(z), bot_at(z); return bt + 0.62 * (t - bt)
    hips = np.array([0, mid(rz), rz]); chest = np.array([0, mid(fz), fz])
    neck = np.array([0, chest[1] + 0.55 * (headC[1] - chest[1]), chest[2] + 0.45 * (headC[2] - chest[2])])
    # tail: vertices behind the hips that are not legs; trace from base by distance
    base = np.array([0, top_at(z0 + 0.0, 0.01) if False else hips[1] + 0.05 * H, rz - 0.07 * L])
    # tail: geodesic on the mesh from the tip (far behind/away from hips, not a paw) to the rump top
    import scipy.sparse as sp, scipy.sparse.csgraph as cg
    I = acc(m['indices'], 1).reshape(-1, 3)
    pk, Vi = np.unique(np.round(V * 1e4), axis=0, return_inverse=True)[0], np.unique(np.round(V * 1e4), axis=0, return_inverse=True)[1].ravel()
    Vu = np.zeros((Vi.max() + 1, 3)); Vu[Vi] = V
    E_ = np.r_[I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]; a_, b_ = Vi[E_[:, 0]], Vi[E_[:, 1]]
    from scipy.spatial import cKDTree
    pr = cKDTree(Vu).query_pairs(0.03 * H, output_type='ndarray')   # bridge separate pieces (tail glued on)
    a_ = np.r_[a_, pr[:, 0]]; b_ = np.r_[b_, pr[:, 1]]
    G_ = sp.coo_matrix((np.linalg.norm(Vu[a_] - Vu[b_], axis=1) + 1e-9, (a_, b_)), shape=(len(Vu),) * 2).tocsr()
    cand = (Vu[:, 2] < rz - 0.05 * L) & (Vu[:, 1] > 0.08 * H)
    dd = np.where(cand, np.linalg.norm((Vu - hips) * [1, 1, 1], axis=1), -1); tip = int(np.argmax(dd))
    rump = np.where((Vu[:, 2] < rz) & (Vu[:, 2] > rz - 0.12 * L) & (Vu[:, 1] > hips[1]), Vu[:, 2] * -1 - Vu[:, 1] * 0, -9)
    bt = np.array([0, hips[1] + 0.06 * H, rz - (0.14 if kit else 0.10) * L])
    bidx = int(np.argmin(np.linalg.norm(Vu - bt, axis=1)))
    dist, pred = cg.dijkstra(G_, indices=tip, return_predecessors=True)
    path = [bidx]
    while path[-1] != tip and pred[path[-1]] >= 0: path.append(pred[path[-1]])
    PP = Vu[path[::-1]]  # tip -> base
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PP, axis=0), axis=1))]
    rad = 0.035 * H
    tail = []
    for t in np.linspace(seg[-1], 0, 8):   # base first
        q = PP[np.searchsorted(seg, t).clip(0, len(PP) - 1)]
        nb = Vu[np.linalg.norm(Vu - q, axis=1) < rad * 1.6]
        tail.append(nb.mean(0) if len(nb) else q)
    base = tail[0]
    # legs: top joint at body underside height, mid joints
    def leg(p, front):
        top = np.array([p[0] * 0.75, (chest if front else hips)[1] - 0.05 * H, p[2] + (0.0 if front else 0.03 * L)])
        paw = np.array([p[0], 0.03 * H, p[2] + (0.02 * L if front else 0.0)])
        if front:
            elbow = np.array([p[0], 0.5 * top[1], p[2] - 0.02 * L]); wrist = np.array([p[0], 0.12 * H, p[2]])
        else:
            elbow = np.array([p[0], 0.55 * top[1], p[2] + 0.06 * L]); wrist = np.array([p[0], 0.18 * H, p[2] - 0.05 * L])
        return [top, elbow, wrist, paw]
    jt = {'hips': hips, 'chest': chest, 'neck': neck, 'head': headC, 'nose': nose, 'earL': earL, 'earR': earR}
    spine = [hips + (chest - hips) * t for t in np.linspace(0, 1, 5)]
    out[node['name']] = {
        'H': float(H), 'L': float(L),
        'spine': [list(np.round(p, 4)) for p in spine], 'neck': list(np.round(neck, 4)), 'head': list(np.round(headC, 4)),
        'nose': list(np.round(nose, 4)), 'earL': list(np.round(earL, 4)), 'earR': list(np.round(earR, 4)),
        'tail': [list(np.round(p, 4)) for p in tail],
        **{k: [list(np.round(q, 4)) for q in leg(v, k[0] == 'f')] for k, v in legs.items()}}
    # overlay: side view (z right, y up) + top view
    S = 360; sc = (S - 20) / max(L, H * 1.2)
    img = Image.new('RGB', (S * 2, S), (235, 235, 235)); dr = ImageDraw.Draw(img)
    def P2(p, top=False):
        return ((p[2] - z0) * sc + 10 + (S if top else 0), (S - 10 - p[1] * sc) if not top else (S / 2 - p[0] * sc))
    Ii = acc(m['indices'], 1).reshape(-1, 3)
    for top in (False, True):
        dep = V[Ii].mean(1)[:, 0 if not top else 1]
        for f in Ii[np.argsort(dep)]:
            sh = 150 + int(60 * ((V[f].mean(0)[0 if not top else 1] - V[:, 0 if not top else 1].min()) / (np.ptp(V[:, 0 if not top else 1]) + 1e-9)))
            dr.polygon([P2(V[k], top) for k in f], (sh, sh, sh))
    o = out[node['name']]
    for top in (False, True):
        for ch, col in ((o['spine'] + [o['neck'], o['head'], o['nose']], (0, 160, 200)), (o['tail'], (130, 80, 220)),
                        (o['fL'], (220, 60, 60)), (o['fR'], (220, 60, 60)), (o['rL'], (220, 180, 0)), (o['rR'], (220, 180, 0)),
                        ([o['head'], o['earL']], (200, 0, 200)), ([o['head'], o['earR']], (200, 0, 200))):
            pts = [P2(p, top) for p in ch]; dr.line(pts, col, 2)
            for q in pts: dr.ellipse((q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3), col)
    dr.text((5, 5), node['name'], (0, 0, 0)); panels.append(img)
    node['extras'] = {'rig': o}

Image.fromarray(np.concatenate([np.asarray(p) for p in panels], 0)).save(outp)
# write back json chunk with extras
js = json.dumps(J, separators=(',', ':'), default=float).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
rest = b[20 + jl:]
with open(src, 'wb') as fo:
    fo.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + len(rest)))
    fo.write(struct.pack('<II', len(js), 0x4E4F534A)); fo.write(js); fo.write(rest)
print('ok')
