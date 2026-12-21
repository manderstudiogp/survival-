"""Farm kit -> models/farmkit.glb: beehive, berry bush (bush + berries apart), five meadow flowers. python3 tools/blender/farmkit.py models/farmkit.glb [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vckit import *
reset(); out = []
R = random.Random(7)
def wood(c, k=0.08): f = R.uniform(1 - k, 1 + k); c = tuple(v * f for v in c); return lambda co, i, n: tuple(min(1, v * (0.84 + 0.18 * max(0, n.z) + 0.05 * (i % 3 == 0))) for v in c)
# ---- beehive: two painted boxes on a log stand, shingled roof, landing board, honeycomb drips
CREAM, SAGE, DK, SH, HON = rgb(0xE9D9B4), rgb(0x8FA77A), rgb(0x6A4A30), rgb(0x8E5A3A), rgb(0xE3A02C)
p = Piece('farm_beehive')
for sx in (-1, 1):
    for sy in (-1, 1): p.add(cone(0.035, 0.03, 0.34, 7), wood(DK), False, T(sx * .22, sy * .17, 0, rx=-sy * .1, ry=sx * .1))
for i in range(4): p.add(box(0.60, 0.115, 0.03, 0.006), wood(DK), False, T(0, -0.18 + i * .12, 0.345))
def board(L, a, b, along):
    bm = box(*((L, a, b) if along == 'x' else (a, L, b)), 0.005); n = (1, 0, 0) if along == 'x' else (0, 1, 0)      # cut near the ends: AO is sampled at corners, which hide under the posts
    for q in (-L / 2 + .05, L / 2 - .05): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=tuple(v * q for v in n), plane_no=n)
    return bm
def crate(z, h, c, w=0.46, d=0.38):
    n = 3
    for i in range(n):
        for s in (-1, 1):
            p.add(board(w, 0.026, h / n - 0.006, 'x'), wood(c, .05), False, T(0, s * d / 2, z + h * (i + .5) / n)); p.add(board(d, 0.026, h / n - 0.006, 'y'), wood(c, .05), False, T(s * w / 2, 0, z + h * (i + .5) / n))
    for sx in (-1, 1):
        for sy in (-1, 1): p.add(box(0.045, 0.045, h, 0.006), wood(tuple(v * .86 for v in c)), False, T(sx * w / 2, sy * d / 2, z + h / 2))
crate(0.365, 0.27, CREAM); p.add(box(0.51, 0.43, 0.022, 0.006), wood(DK), False, T(z=0.648)); crate(0.66, 0.2, SAGE)
p.add(box(0.2, 0.012, 0.03), rgb(0x1E1510), False, T(0, -0.205, 0.41)); p.add(box(0.26, 0.11, 0.018, 0.004), wood(DK), False, T(0, -0.25, 0.378, rx=0.12))
for s in (-1, 1): p.add(box(0.12, 0.02, 0.028, .005), wood(DK), False, T(s * 0.245, 0, 0.78, rz=1.5708))
for s in (-1, 1):       # shingled gable roof
    for r in range(4):
        for i in range(5): p.add(box(0.128 * R.uniform(.92, 1), 0.105, 0.016, 0.003), wood(SH, .14), False, T(-0.256 + i * 0.128 + (0.03 if r % 2 else -0.01), s * (0.262 - r * 0.075), 0.872 + r * 0.047 + 0.012 * (r > 0), rx=-s * 0.5))
for sx in (-1, 1):
    bm = bmesh.new(); v = [bm.verts.new((sx * .235 + dx, y, z)) for dx in (-.012, .012) for y, z in ((-.2, .86), (.2, .86), (0, 1.0))]; bm.faces.new(v[:3][::-1]); bm.faces.new(v[3:])
    for a in range(3): b = (a + 1) % 3; bm.faces.new((v[a], v[b], v[3 + b], v[3 + a]))
    p.add(bm, wood(CREAM), False)
p.add(box(0.61, 0.06, 0.03, 0.008), wood(DK), False, T(z=1.045))
for x, h in ((-.05, .045), (.0, .075), (.045, .035)): p.add(rock(0.018, int(h * 999), 1, (1, .6, h / .018), .1, 9), HON, True, T(x, -0.214, 0.40 - h * .4))
out.append(p)
# ---- berry bush: leafy dome, berries separate so they can come and go
LEAF = [rgb(0x4E7F42), rgb(0x5F9448), rgb(0x76A856), rgb(0x3F6B3B)]; BER = rgb(0xB8324A)
b = Piece('farm_berrybush'); f = Piece('farm_berries'); Rb = random.Random(3)
BALLS = ((0, 0, .34, .33), (.27, .06, .27, .25), (-.26, .1, .26, .26), (.05, -.26, .25, .25), (-.05, .26, .24, .23), (.2, -.2, .2, .2), (-.2, -.17, .2, .21))
for x, y, z, r in BALLS: b.add(rock(r * .8, int(r * 1000 + x * 100), 2, (1, 1, 1), .16, 9), lambda co, i, n: tuple(v * (0.55 + 0.45 * co.z / .6) for v in LEAF[3]), False, T(x, y, z))
def surf():
    while 1:        # a point on the outside of the ball cluster, with its outward direction
        x, y, z, r = Rb.choice(BALLS); d = Vector((Rb.gauss(0, 1), Rb.gauss(0, 1), Rb.gauss(.15, 1))).normalized(); c = Vector((x, y, z)) + d * r
        if c.z > .05 and all((c - Vector(q[:3])).length > q[3] * .97 for q in BALLS): return c * Rb.uniform(.96, 1.03), d
for j in range(400):
    c, d = surf(); L = Rb.uniform(.07, .115); w = L * .36; k = Rb.choice(LEAF); g = 0.72 + 0.45 * c.z / .66; k = tuple(min(1, v * g) for v in k); bm = bmesh.new()
    v = [bm.verts.new(q) for q in ((0, 0, 0), (w, L * .45, .008), (0, L, -.012), (-w, L * .45, .008), (0, L * .5, -.012))]
    for q in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)): bm.faces.new([v[i] for i in q])
    m = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); b.add(bm, lambda co, i, n, k=k: tuple(v_ * (1.08 if i % 4 < 2 else .92) for v_ in k), False, Matrix.Translation(c) @ m @ Matrix.Rotation(Rb.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(Rb.uniform(.1, .7), 4, 'X'))
for j in range(15):
    c, d = surf(); c.z = max(c.z, .16)
    for t in range(3): q = c + d * .025 + Vector((Rb.uniform(-.03, .03), Rb.uniform(-.03, .03), Rb.uniform(-.03, .02))); f.add(rock(Rb.uniform(.021, .029), j * 9 + t, 1, (1, 1, 1), .04, 9), lambda co, i, n: tuple(min(1, v * (.8 + .45 * max(0, n.z))) for v in BER), True, Matrix.Translation(q))
out += [b, f]
# ---- meadow flowers: small clumps, few triangles
def flower(name, seed, n, hgt, petals, pc, cc, pl, pw, cup, droop=0.0, spike=0):
    p = Piece(name); r = random.Random(seed); G = rgb(0x5B7D3A); G2 = rgb(0x86A24A)
    for j in range(n):
        a = 6.283 * j / n + r.uniform(-.5, .5); d = 0.0 if j == 0 else r.uniform(.05, .13); x, y = d * math.cos(a), d * math.sin(a); h = hgt * r.uniform(.72, 1.05); lx, ly = r.uniform(-.03, .03), r.uniform(-.03, .03)
        p.add(cone(0.0055, 0.004, h, 3), lambda co, i, n_: mix(G, G2, min(1, co.z / hgt)), True, Matrix.Translation((x, y, 0)) @ Matrix(((1, 0, lx / h, 0), (0, 1, ly / h, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
        for q in range(2): p.add(blade(h * r.uniform(.45, .65), .011, r.uniform(.04, .08), r.uniform(0, 6.28), 2, x, y), lambda co, i, n_: mix(G, G2, min(1, co.z / hgt * 1.4)), True)
        f_ = r.uniform(.9, 1.08); c1 = tuple(min(1, v * f_) for v in pc)
        if spike:
            for s in range(spike):
                t = s / spike; z = h * (.52 + .5 * t); rad = .026 * (1 - .75 * t)
                for q in range(3): aa = q * 2.094 + s * .8; p.add(cone(.017 * (1.2 - .6 * t), .002, .026, 3), mix(c1, (1, 1, 1), .18 * t), False, T(x + lx * z / h + rad * math.cos(aa), y + ly * z / h + rad * math.sin(aa), z, ry=1.0 * math.cos(aa), rx=-1.0 * math.sin(aa)))
            continue
        hd = Matrix.Translation((x + lx, y + ly, h)) @ Matrix.Rotation(r.uniform(-.45, .45) + droop, 4, 'X') @ Matrix.Rotation(r.uniform(-.45, .45), 4, 'Y')
        for q in range(petals):
            aa = 6.283 * q / petals; bm = bmesh.new(); u, w_ = Vector((math.cos(aa), math.sin(aa), 0)), Vector((-math.sin(aa), math.cos(aa), 0)); z = Vector((0, 0, 1))
            v = [bm.verts.new(t) for t in (u * .006, u * pl * .6 + w_ * pw + z * cup * .5, u * pl + z * cup, u * pl * .6 - w_ * pw + z * cup * .5)]; bm.faces.new((v[0], v[1], v[2])); bm.faces.new((v[0], v[2], v[3]))
            p.add(bm, lambda co, i, n_, c1=c1: tuple(v_ * (1.04 if i else .93) for v_ in c1), False, hd)
        p.add(cone(.014, .007, .012, 5), cc, False, hd)
    out.append(p)
flower('flower_daisy', 1, 5, .27, 8, rgb(0xF6F1E2), rgb(0xE8AE2E), .046, .012, .006)
flower('flower_poppy', 2, 4, .32, 5, rgb(0xD9502F), rgb(0x3A2B22), .046, .027, .026)
flower('flower_blue', 3, 6, .24, 5, rgb(0x6C8FD0), rgb(0xF2E3A0), .034, .015, .008)
flower('flower_gold', 4, 5, .30, 6, rgb(0xF0BE3A), rgb(0xB9741F), .04, .016, .014)
flower('flower_lupine', 5, 3, .42, 0, rgb(0x8B6BB5), None, 0, 0, 0, spike=5)
obs = [q.mesh() for q in out]
for o in obs: bake_ao(o, True, 0.75 if o.name.startswith('farm_bee') else 0.5 if o.name.startswith('farm') else 0.25, 0.25 if o.name.startswith('farm') else 0.08)
export(obs, sys.argv[1])
if len(sys.argv) > 2: preview(obs, os.path.abspath(sys.argv[2]), 4, 1.0)
ic = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'icons'); preview([obs[0]], ic + '/farm_beehive.png', 1, 1, (192, 132), True)
bpy.data.objects.remove(obs[0]); obs[2].location = (0, 0, 0)
import types
bpy.ops.object.select_all(action='DESELECT'); obs[1].select_set(True); obs[2].select_set(True); bpy.context.view_layer.objects.active = obs[1]; bpy.ops.object.join(); preview([obs[1]], ic + '/farm_berrybush.png', 1, 1, (192, 132), True)
