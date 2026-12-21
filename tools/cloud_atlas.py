"""Bake models/fog_puffs.png: 4x4 atlas of fluffy cloud puffs for the low fog (Dec 20 l).
Each puff is a small 3D density volume (merged spheres, flatter base, eroded by 3D noise), lit from above
(transmittance toward the sky) and seen from the front (front-to-back compositing).
R = lit amount (1 sunlit top .. 0 shadowed underside), G = soft rim/thinness, A = coverage.
usage: python3 tools/cloud_atlas.py models/fog_puffs.png"""
import sys, numpy as np
from scipy.ndimage import zoom
from PIL import Image

T, N, D = 128, 96, 56            # tile px, volume xy res, depth res
rng = np.random.default_rng(7)

def vnoise(sh, cells):
    g = rng.random((cells, cells, cells)).astype(np.float32)
    z = zoom(g, [s / cells for s in sh], order=3, mode='wrap')
    return z[:sh[0], :sh[1], :sh[2]]

ys, xs, zs = np.meshgrid(np.linspace(1, -1, N), np.linspace(-1, 1, N), np.linspace(-0.6, 0.6, D), indexing='ij')
atlas = np.zeros((T * 4, T * 4, 4), np.float32)
for k in range(16):
    f = np.full(xs.shape, -1.0, np.float32)
    nb = rng.integers(5, 10)
    for i in range(nb):
        cx = rng.uniform(-0.55, 0.55); r = rng.uniform(0.32, 0.62) * (1 - 0.3 * abs(cx))
        cy = -0.62 + r * rng.uniform(0.6, 1.15) + (0.12 if i == 0 else 0)
        cz = rng.uniform(-0.15, 0.15)
        d = np.sqrt((xs - cx) ** 2 + ((ys - cy) * 1.05) ** 2 + ((zs - cz) * 1.6) ** 2)
        f = np.maximum(f, 1 - d / r)
    n = 0.6 * vnoise(xs.shape, 6) + 0.4 * vnoise(xs.shape, 14) - 0.5
    f = f + n * 0.7
    f *= np.clip((ys + 0.8) / 0.22, 0, 1)                 # flatter base that sits on the ground
    dens = np.clip(f * 1.7, 0, 1) ** 1.3
    # light from above: optical depth from the top of the volume down to each voxel
    od = np.cumsum(dens, axis=0) * (2.0 / N) * 9.0
    lit = np.exp(-od) * 0.9 + 0.1
    # view along +z (front-to-back from z=-0.6)
    step = 1.2 / D * 9.0
    acc_a = np.zeros((N, N), np.float32); acc_l = np.zeros((N, N), np.float32); acc_t = np.zeros((N, N), np.float32)
    for zi in range(D):
        a = 1 - np.exp(-dens[:, :, zi] * step)
        w = a * (1 - acc_a)
        acc_l += w * lit[:, :, zi]; acc_t += w * (1 - dens[:, :, zi]); acc_a += w
    L = np.where(acc_a > 1e-4, acc_l / np.maximum(acc_a, 1e-4), 1)
    R_ = np.where(acc_a > 1e-4, acc_t / np.maximum(acc_a, 1e-4), 1)
    tile = np.stack([L, R_, np.zeros_like(L), np.clip(acc_a * 1.05, 0, 1) ** 1.2], -1)
    tile = np.array(Image.fromarray((tile * 255).astype(np.uint8), 'RGBA').resize((T, T), Image.LANCZOS)).astype(np.float32) / 255
    r, c = divmod(k, 4)
    atlas[r * T:(r + 1) * T, c * T:(c + 1) * T] = tile
    print('puff', k, 'cover', round(float(tile[:, :, 3].mean()), 3))
Image.fromarray((np.clip(atlas, 0, 1) * 255).astype(np.uint8), 'RGBA').save(sys.argv[1])
