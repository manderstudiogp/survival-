"""Rebaked lamps (hi3d_rebake2 output in /home/claude/bake/out) -> models/lampkit.glb + lampkit_color.jpg + lampkit_normal.jpg.
Each mesh carries extras.lights = [[x,y,z],...]: the flames / glowing glass, found from the bright spots of the sheet's picture. python3 lamppack.py <out dir>"""
import sys, json, numpy as np, cv2
from scipy.cluster.hierarchy import fclusterdata
B = '/home/claude/bake/'; O = sys.argv[1] + '/'
N = ['oil', 'sconce', 'shelf', 'candelabra', 'post', 'torch', 'string', 'beam']; COLS, S = 4, 1024; H = 2 * S
FIX = json.load(open(B + 'lampfix.json')) if len(sys.argv) > 2 else {}
C = np.zeros((H, COLS * S, 3), np.uint8); NM = np.zeros((H // 2, COLS * S // 2, 3), np.uint8)
def dil(a, m):
    d, l = cv2.distanceTransformWithLabels((~m).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); ys, xs = np.nonzero(m); t = np.zeros(l.max() + 1, int); t[l[ys, xs]] = np.arange(len(ys)); k = t[l]; return a[ys[k], xs[k]]
sheet = cv2.imread(B + 'lampkit.img')[:, :, ::-1]
geo = b''; acc = []; bv = []; meshes = []; nodes = []
def add(a, t):
    global geo
    geo += b'\0' * ((-len(geo)) % 4); bv.append(dict(buffer=0, byteOffset=len(geo), byteLength=a.nbytes, target=t)); geo += a.tobytes(); return len(bv) - 1
for q, n in enumerate(N):
    p = B + 'out/lampkit_lamp_' + n; al = cv2.imread(p + '_albedo.png'); nm = cv2.imread(p + '_normal.png'); ao = cv2.imread(p + '_ao.png', 0); Z = np.load(p + '_lo.npz')
    cov = np.zeros((S, S), np.uint8); uv = Z['lo_uv']; T = Z['lo_i'].reshape(-1, 3); cv2.fillPoly(cov, [t for t in (uv[T] * S * 16).round().astype(np.int32)], 255, shift=4) if False else [cv2.fillConvexPoly(cov, t, 255, shift=4) for t in (uv[T] * S * 16).round().astype(np.int32)]
    ok = (cov > 0) & (al.max(2) > (75 if n == 'oil' else 14))
    if n == 'oil': ok &= cv2.dilate(((cov > 0) & (al.max(2) <= 75)).astype(np.uint8), np.ones((9, 9))) == 0   # the soot where the stray flame was
    al = dil(al, ok)   # unpainted black gets the nearest painted colour
    if n == 'oil': ao = np.maximum(ao, 190)
    a = cv2.resize(cv2.GaussianBlur(dil(ao, cv2.resize(cov, (S // 2, S // 2), interpolation=cv2.INTER_NEAREST) > 0), (0, 0), 1.2), (S, S)).astype(np.float32) / 255
    al = np.clip(al * (0.62 + 0.38 * np.minimum(1, a * 1.15))[..., None], 0, 255).astype(np.uint8); nm = dil(nm, cv2.resize(cov, (S // 2, S // 2), interpolation=cv2.INTER_NEAREST) > 0)
    if n == 'oil': nm[:] = (255, 128, 128)
    x, y = q % COLS, q // COLS; C[y * S:(y + 1) * S, x * S:(x + 1) * S] = al; NM[y * S // 2:(y + 1) * S // 2, x * S // 2:(x + 1) * S // 2] = nm
    D = np.load(B + 'hi/lampkit_lamp_%s.npz' % n); px = (D['uv'] * sheet.shape[0]).astype(int).clip(0, sheet.shape[0] - 1); c = sheet[px[:, 1], px[:, 0]].astype(float) / 255
    R = np.array(FIX.get(n, np.eye(3).tolist())); sc = 1
    def tr(v): return v @ R.T
    lo0 = tr(Z['lo_p']); base = np.array([(lo0[:, 0].min() + lo0[:, 0].max()) / 2, lo0[:, 1].min(), (lo0[:, 2].min() + lo0[:, 2].max()) / 2])
    if n in ('sconce',): base[2] = lo0[:, 2].min()   # back of the plate on the wall
    v = tr(D['v']) - base; hot = (c[:, 0] > .93) & (c[:, 1] > .84) & (c[:, 2] > .55); L = []
    if hot.sum() > 20:
        P = v[hot]; P = P[:: max(1, len(P) // 1500)]; g = fclusterdata(P, {'post': .3, 'torch': .5, 'string': .12, 'beam': .07}.get(n, .06), 'distance'); L = sorted(([*P[g == k].mean(0).round(3).tolist(), int((g == k).sum())] for k in set(g)), key=lambda t: -t[3])[:10]
    print(n, 'lights', L)
    for suf in ('lo', 'far'):
        P = (tr(Z[suf + '_p']) - base).astype(np.float32); NN = tr(Z[suf + '_n']).astype(np.float32); U = Z[suf + '_uv'].copy(); U = np.c_[(U[:, 0] + x) / COLS, (U[:, 1] + y) / 2].astype(np.float32); I = Z[suf + '_i'].astype(np.uint16 if len(P) < 65535 else np.uint32)
        if n == 'oil':   # the pressed-back flame folded over itself: smooth round glass there, all facing out, and the folded triangles left out
            top = P[P[:, 1] > .30]; cx, cz = (top[:, [0, 2]].max(0) + top[:, [0, 2]].min(0)) / 2; k = (P[:, 1] > .125) & (P[:, 1] < .27) & (P[:, 2] > cz) & (abs(P[:, 0] - cx) < .055)
            rd = np.c_[P[:, 0] - cx, np.zeros(len(P)), P[:, 2] - cz]; rd /= np.maximum(np.linalg.norm(rd, axis=1)[:, None], 1e-6); NN[k] = rd[k]; t = I.reshape(-1, 3); g = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])
            bad = k[t].all(1) & ((g * rd[t].mean(1)).sum(1) < 0); t = t.copy(); t[bad] = t[bad][:, ::-1]; I = t.ravel(); print('  flipped', bad.sum())
        A = []
        for a_, ty in ((P, 'VEC3'), (NN, 'VEC3'), (U, 'VEC2')): acc.append(dict(bufferView=add(a_, 34962), componentType=5126, count=len(a_), type=ty, **(dict(min=a_.min(0).tolist(), max=a_.max(0).tolist()) if a_ is P else {}))); A.append(len(acc) - 1)
        acc.append(dict(bufferView=add(I, 34963), componentType=5123 if I.dtype == np.uint16 else 5125, count=I.size, type='SCALAR'))
        nam = 'lamp_' + n + ('' if suf == 'lo' else '_far'); m = dict(name=nam, primitives=[dict(attributes=dict(POSITION=A[0], NORMAL=A[1], TEXCOORD_0=A[2]), indices=len(acc) - 1, material=0)])
        if suf == 'lo': m['extras'] = dict(lights=[l[:3] for l in L]); print('  ', nam, I.size // 3, P.min(0).round(2), P.max(0).round(2))
        nodes.append(dict(mesh=len(meshes), name=nam)); meshes.append(m)
cv2.imwrite(O + 'lampkit_color.jpg', C, [1, 88]); cv2.imwrite(O + 'lampkit_normal.jpg', NM, [1, 88])
j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=bv, buffers=[dict(byteLength=len(geo))], images=[dict(uri='lampkit_color.jpg'), dict(uri='lampkit_normal.jpg')], samplers=[{}], textures=[dict(source=0, sampler=0), dict(source=1, sampler=0)], materials=[dict(name='lampkit', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.9), normalTexture=dict(index=1))])
h = json.dumps(j, separators=(',', ':')).encode(); h += b' ' * ((-len(h)) % 4); geo += b'\0' * ((-len(geo)) % 4)
open(O + 'lampkit.glb', 'wb').write(b'glTF' + (2).to_bytes(4, 'little') + (28 + len(h) + len(geo)).to_bytes(4, 'little') + len(h).to_bytes(4, 'little') + b'JSON' + h + len(geo).to_bytes(4, 'little') + b'BIN\0' + geo)
