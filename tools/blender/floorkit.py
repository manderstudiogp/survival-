"""Cabin floors -> models/floorkit.glb: two 1.2 m plank tiles (top at y = 0) and three rugs. python3 tools/blender/floorkit.py models/floorkit.glb [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vckit import *
S = reset(); out = []
WOOD = [rgb(0x9A7048), rgb(0x8C6440), rgb(0xA67B50), rgb(0x7F5938), rgb(0x946A46)]
def plank(p, R, x, z0, z1, w):
    """one board along y, bevelled, cut into strips across its width so grain lines can be painted per face"""
    L = z1 - z0; f_ = R.uniform(0.9, 1.1); c = tuple(v * f_ for v in R.choice(WOOD)); bm = box(w - 0.006, L - 0.006, 0.03, 0.004)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(-w * .17, 0, 0), plane_no=(1, 0, 0)); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(w * .14, 0, 0), plane_no=(1, 0, 0))
    for v in bm.verts: v.co.z += 0.002 * math.sin(v.co.x * 40 + R.random())
    g = [R.uniform(0.9, 1.07) for _ in range(3)]
    p.add(bm, lambda co, i, n: tuple(v * g[0 if co.x < -w * .1 else 1 if co.x < w * .1 else 2] * (1 if n.z > .8 else .72) for v in c), False, T(x, (z0 + z1) / 2, -0.015 - R.uniform(0, .003)))
    for e in (z0 + 0.035, z1 - 0.035):
        for s in (-1, 1): p.add(cone(0.0055, 0.0045, 0.002, 5), rgb(0x3E3128), False, T(x + s * w * 0.27, e, -0.001))
for k in range(2):
    p = Piece('floor_%d' % k); R = random.Random(5 + k); n = 6; w = 1.2 / n
    for i in range(n):
        x = -0.6 + (i + .5) * w; cut = -0.6 + 1.2 * ((i * 0.37 + 0.22 + 0.31 * k) % 0.62 + 0.19)
        plank(p, R, x, -0.6, cut, w); plank(p, R, x, cut, 0.6, w)
    p.add(box(1.2, 1.2, 0.01), rgb(0x2C2018), False, T(z=-0.036)); out.append(p)
def ringrug(name, a, b, cols, seed):
    """braided oval: concentric cords with a twist painted along each"""
    p = Piece(name); R = random.Random(seed); n = len(cols); seg = 56; bm = bmesh.new(); rows = []
    for i in range(n):          # each cord: two rings (valley, crown)
        for q, h in ((i / n, 0.004), ((i + .5) / n, 0.017)):
            rows.append(([bm.verts.new((max(0.004, (a - b) + b * q) * math.cos(t) if a > b else a * max(.01, q) * math.cos(t), b * max(.01, q) * math.sin(t), h)) for t in [6.28318 * j / seg for j in range(seg)]], i))
    rows.append(([bm.verts.new((a * math.cos(t), b * math.sin(t), 0.0)) for t in [6.28318 * j / seg for j in range(seg)]], n - 1)); owner = []
    for (r0, i0), (r1, i1) in zip(rows, rows[1:]):
        for j in range(seg): bm.faces.new((r0[j], r1[j], r1[(j + 1) % seg], r0[(j + 1) % seg])); owner.append((i0, j))
    bm.faces.new(rows[0][0][::-1]); owner.append((0, 0))
    def col(co, f, nn): i, j = owner[f]; c = cols[i]; return tuple(v * (1.08 if (j + i) % 2 else 0.88) for v in c)
    p.add(bm, col, False); return p
RU, CR, GN, BR, NV, OC = rgb(0xA5472E), rgb(0xE2D2B0), rgb(0x5E7348), rgb(0x6B4A33), rgb(0x3F5566), rgb(0xCB9440)
out.append(ringrug('rug_oval', 0.95, 0.62, [CR, RU, RU, CR, GN, GN, CR, BR, RU, RU], 1))
out.append(ringrug('rug_round', 0.75, 0.75, [OC, CR, NV, NV, CR, RU, OC, NV, NV, CR, BR], 2))
p = Piece('rug_woven'); nx, ny = 36, 22; W, H = 1.9, 1.16; bm = bmesh.new()      # woven blanket rug with a stepped diamond pattern and fringe
g = [[bm.verts.new((-W / 2 + W * i / nx, -H / 2 + H * j / ny, 0.012 + 0.0015 * ((i + j) % 2))) for i in range(nx + 1)] for j in range(ny + 1)]; own = []
for j in range(ny):
    for i in range(nx): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])); own.append((i, j))
def pat(i, j):
    u = abs(i - (nx - 1) / 2); v = abs(j - (ny - 1) / 2)
    if u > 16.6 or v > 9.6: return BR
    if u > 14.6: return CR if (j // 2) % 2 else RU
    if u > 13.6 or v > 8.6: return CR
    m = min(abs(u - c) + v for c in (0, 10)); return OC if m < 2 else NV if m < 4 else CR if m < 5 else RU if m < 8 else GN if m < 9 else RU
p.add(bm, lambda co, f, n: tuple(v * (0.94 + 0.1 * ((own[f][0] + own[f][1]) % 2)) for v in pat(*own[f])), False)
R = random.Random(4)
for s in (-1, 1):
    for j in range(30): p.add(box(0.07, 0.012, 0.006), CR, False, T(s * (W / 2 + 0.034), -H / 2 + H * (j + .5) / 30, 0.004, rz=R.uniform(-.25, .25)))
p.add(box(W, H, 0.01), BR, False, T(z=0.006)); out.append(p)
obs = [q.mesh() for q in out]
for o in obs: bake_ao(o, False, 0.6, 0.03)
export(obs, sys.argv[1])
if len(sys.argv) > 2: preview(obs, os.path.abspath(sys.argv[2]), 3, 2.1)
for o in obs[2:]:      # Build menu icons
    preview([o], os.path.abspath(os.path.join(os.path.dirname(sys.argv[1]), 'icons', o.name + '.png')), 1, 1, (192, 132), True)
