"""Path dressing -> models/pathkit.glb: pebble scatters, small rocks, dirt clods, edge tufts. python3 tools/blender/pathkit.py models/pathkit.glb [preview.png]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vckit import *
reset(); out = []
STONE = [rgb(0x8F8A80), rgb(0x7C766E), rgb(0xA49A8A), rgb(0x6E6A66), rgb(0x9A8672)]; DIRT = [rgb(0x7A5236), rgb(0x8A5E3C), rgb(0x694630)]
GREEN = [(rgb(0x46592A), rgb(0x93A84E)), (rgb(0x4B5B2C), rgb(0xA6AE5A)), (rgb(0x5A5A2E), rgb(0xC0A95E))]
def stonecol(c, R):
    f = R.uniform(0.85, 1.12); c = tuple(v * f for v in c)
    return lambda co, i, n: tuple(min(1, v * (0.86 + 0.24 * max(0, n.z)) * (1 + 0.06 * math.sin(i * 12.9))) for v in c)
for k in range(3):       # loose pebbles
    p = Piece('pebbles_%d' % k); R = random.Random(10 + k)
    for j in range(7 + 2 * k):
        a, d = R.uniform(0, 6.28), 0.34 * math.sqrt(R.random()); r = R.uniform(0.018, 0.046) * (1.25 if j < 2 else 1)
        p.add(rock(r, R.randrange(9999), 1, (1.15, 0.9, 0.62), 0.2, 0.3), stonecol(R.choice(STONE), R), False, T(d * math.cos(a), d * math.sin(a), r * 0.18, rz=R.uniform(0, 6)))
    out.append(p)
for k in range(3):       # small rocks with a couple of chips beside them
    p = Piece('rock_%d' % k); R = random.Random(40 + k); r = (0.13, 0.17, 0.11)[k]; c = STONE[k]
    p.add(rock(r, 70 + k, 2, (1.25, 0.95, 0.72), 0.38, 0.3), stonecol(c, R), False, T(z=r * 0.12))
    for j in range(3): a = R.uniform(0, 6.28); q = R.uniform(.025, .05); p.add(rock(q, R.randrange(999), 1), stonecol(c, R), False, T(math.cos(a) * r * 1.5, math.sin(a) * r * 1.4, q * .15))
    out.append(p)
for k in range(2):       # dirt clods
    p = Piece('clods_%d' % k); R = random.Random(80 + k)
    for j in range(9):
        a, d = R.uniform(0, 6.28), 0.28 * math.sqrt(R.random()); r = R.uniform(0.022, 0.06) * (1.3 if j < 2 else 1); c = R.choice(DIRT)
        p.add(rock(r, R.randrange(9999), 1, (1.1, 1, 0.55), 0.45, 0.2), stonecol(c, R), False, T(d * math.cos(a), d * math.sin(a), r * 0.06, rz=R.uniform(0, 6)))
    out.append(p)
for k in range(3):       # low tufts for the path's edge
    p = Piece('tuft_%d' % k); R = random.Random(120 + k); lo, hi = GREEN[k]
    for j in range(17):
        a = R.uniform(0, 6.28); d = 0.05 * R.random(); h = R.uniform(0.10, 0.23); f = R.uniform(0.85, 1.15); l_, h_ = tuple(v * f for v in lo), tuple(min(1, v * f) for v in hi)
        p.add(blade(h, R.uniform(.007, .012), R.uniform(0.04, 0.15), a, 3, d * math.cos(a), d * math.sin(a)), lambda co, i, n, h=h, l_=l_, h_=h_: mix(l_, h_, min(1, co.z / h * 1.1)), True)
    out.append(p)
obs = [p.mesh() for p in out]
for o in obs: bake_ao(o, True, 0.7 if 'tuft' not in o.name else 0.35, 0.12)
export(obs, sys.argv[1])
if len(sys.argv) > 2: preview(obs, os.path.abspath(sys.argv[2]), 4, 0.75)
