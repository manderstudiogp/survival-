"""Bake skin weights into models/catkit.glb (JOINTS_0 / WEIGHTS_0 per mesh), same rule as the game's CATS build():
4 nearest allowed bone segments, w = 1/d^4, side / region rules. Bone order matches CATS build().
Run after cat_pack.py and cat_joints.py.   usage: python3 tools/cat_skin.py models/catkit.glb"""
import sys, json, struct, numpy as np

src = sys.argv[1]
b = open(src, 'rb').read(); jl = struct.unpack_from('<I', b, 12)[0]
J = json.loads(b[20:20 + jl]); BIN = bytearray(b[20 + jl + 8:])
def acc(i, n):
    a = J['accessors'][i]; bv = J['bufferViews'][a['bufferView']]
    return np.frombuffer(bytes(BIN), np.float32, a['count'] * n, bv['byteOffset']).reshape(-1, n)
SP = ['s1', 's2', 's3', 's4']; TL = ['t%d' % i for i in range(8)]; LEGS = ['fL', 'fR', 'rL', 'rR']
ORDER = ['root', 'hips'] + SP + ['neck', 'head', 'earL', 'earR'] + TL + [k + str(i) for k in LEGS for i in range(4)]
IDX = {n: i for i, n in enumerate(ORDER)}
P = lambda a: np.array(a, float)
# strip any earlier bake (re-runs): skin data goes at the end of the buffer
for node in J['nodes']:
    r = node['extras']['rig']; H, Lm = r['H'], r['L']
    prim = J['meshes'][node['mesh']]['primitives'][0]; V = acc(prim['attributes']['POSITION'], 3).astype(float)
    sp = [P(p) for p in r['spine']]; hp = P(r['head']); tp = [P(p) for p in r['tail']]
    segs = []
    for s in 'LR':
        e = P(r['ear' + s]); segs.append(('ear' + s, hp + (e - hp) * 0.55, e))
    for k in LEGS:
        j = [P(p) for p in r[k]]
        for i in range(4): segs.append((k + str(i), j[i], j[i + 1] if i < 3 else j[3] + [0, 0, 0.06 * H]))
    segs.append(('hips', sp[0], sp[1]))
    for i in range(4): segs.append((SP[i], sp[i + 1], sp[i + 2] if i < 3 else P(r['neck'])))
    segs.append(('neck', P(r['neck']), hp)); segs.append(('head', hp, P(r['nose'])))
    for i in range(8):
        a = tp[min(i, len(tp) - 1)]
        bb = tp[i + 1] if i < len(tp) - 1 else a + (a - tp[-2]) * 0.5
        segs.append((TL[i], a, bb))
    t0z = tp[0][2] + 0.02 * Lm; earY = hp[1] + 0.25 * (P(r['earL'])[1] - hp[1]); xs = 0.012 * H
    W = np.zeros((len(V), len(segs)))
    for c, (bn, a, bb) in enumerate(segs):
        ab = bb - a; t = np.clip(((V - a) @ ab) / (ab @ ab or 1), 0, 1)
        d = np.linalg.norm(V - (a + t[:, None] * ab), axis=1) + 0.004 * H
        w = 1 / d ** 4; ok = np.ones(len(V), bool)
        if bn[0] in 'fr' and len(bn) == 3:
            side = 1 if bn[1] == 'L' else -1; top = P(r[bn[:2]][0])
            ok &= ~(side * V[:, 0] < -xs); ok &= ~(V[:, 1] > top[1] + 0.06 * H)
        if bn[0] == 't': ok &= ~(V[:, 2] > t0z)
        if bn[0] == 'e': ok &= ~((V[:, 1] < earY) | ((V[:, 0] < -xs) if bn == 'earL' else (V[:, 0] > xs)))
        W[:, c] = np.where(ok, w, 0)
    top4 = np.argsort(-W, axis=1)[:, :4]; tw = np.take_along_axis(W, top4, 1); tw /= tw.sum(1, keepdims=True) + 1e-30
    jn = np.array([IDX[segs[c][0]] for c in range(len(segs))], np.uint16)[top4]
    for arr, typ, ct, key in ((jn.astype(np.uint16), 'VEC4', 5123, 'JOINTS_0'), (tw.astype(np.float32), 'VEC4', 5126, 'WEIGHTS_0')):
        while len(BIN) % 4: BIN.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(BIN), 'byteLength': arr.nbytes, 'target': 34962}); BIN.extend(arr.tobytes())
        J['accessors'].append({'bufferView': len(J['bufferViews']) - 1, 'componentType': ct, 'count': len(arr), 'type': typ})
        prim['attributes'][key] = len(J['accessors']) - 1
    node['extras']['bones'] = ORDER
    print(node['name'], 'weights baked', len(V))
while len(BIN) % 4: BIN.append(0)
J['buffers'][0]['byteLength'] = len(BIN)
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * ((4 - len(js) % 4) % 4)
with open(src, 'wb') as fo:
    fo.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(BIN)))
    fo.write(struct.pack('<II', len(js), 0x4E4F534A)); fo.write(js)
    fo.write(struct.pack('<II', len(BIN), 0x004E4942)); fo.write(bytes(BIN))
