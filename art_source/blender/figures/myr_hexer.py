"""Schleimwerfer: schmaler, aufgereckter Myrk, der einen Klumpen aetzenden Schleim zum Wurf hebt."""
import math

import numpy as np

import slime
from body import Flesh

FILES = {'units/enemies/myr_hexer': 0}
SETUP = dict(ppm=176.0)
PORTRAIT = (0.06, 0.0, 1.42, 0.90)
PAINT = slime.paint(glow=('auge', 'aetz'), halo=0.45)


def build(k, variant):
    slime.mats(k)
    k.soft('aetz', '#7f8f96', '#2c363c', light='#d5e2e6', rough=0.10, spec=1.0, bump=(12, 0.5))
    k.joint('leib', 'root', (0, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.011, smooth=9)
    rng = np.random.default_rng(5)
    f.blob('leib', (0, 0, 0.07), (0.40, 0.40, 0.10))
    slime.puddle(f, 'leib', 11, 0.33, 0.45, rng, (0.10, 0.17))
    for (a, r), (b, q) in zip((((-0.02, 0, 0.12), 0.30), ((-0.08, 0, 0.45), 0.185), ((-0.05, 0, 0.75), 0.165), ((0.0, 0, 1.02), 0.215)), (((-0.08, 0, 0.45), 0.185), ((-0.05, 0, 0.75), 0.165), ((0.0, 0, 1.02), 0.215), ((0.03, 0, 1.22), 0.175))):
        f.limb('leib', a, 'leib', b, r, q, 14)
    f.blob('leib', (0.06, 0, 1.44), (0.200, 0.195, 0.215)).blob('leib', (-0.08, 0, 1.50), (0.15, 0.15, 0.16))
    for x, y, z, r in ((-0.16, -0.09, 1.60, 0.085), (-0.05, 0.08, 1.66, 0.075), (-0.20, 0.07, 1.46, 0.10), (0.02, -0.06, 1.64, 0.07)):  # Buckel
        f.blob('leib', (x, y, z), (r, r, r))
    f.limb('leib', (-0.20, 0.02, 1.52), 'leib', (-0.33, 0.03, 1.30), 0.075, 0.026, 14)
    # rechter Arm holt aus, linker zielt
    f.limb('leib', (0.0, -0.17, 1.12), 'leib', (-0.12, -0.52, 1.18), 0.105, 0.075, 16).limb('leib', (-0.12, -0.52, 1.18), 'leib', (0.02, -0.62, 1.52), 0.075, 0.062, 16)
    slime.hand(f, 'leib', (0.02, -0.62, 1.52), -30, 0.23, 0.050, spread=62, drop=-0.75)
    f.limb('leib', (0.02, 0.17, 1.12), 'leib', (0.26, 0.42, 0.98), 0.100, 0.070, 16).limb('leib', (0.26, 0.42, 0.98), 'leib', (0.58, 0.36, 1.06), 0.070, 0.055, 16)
    slime.hand(f, 'leib', (0.58, 0.36, 1.06), -8, 0.22, 0.046, spread=26, curl=0.12)
    for x, y, z, long in ((0.36, 0.41, 0.95, 0.26), (0.48, 0.39, 1.0, 0.18), (-0.10, -0.42, 1.12, 0.26), (0.16, 0.0, 1.0, 0.24), (0.12, -0.10, 0.95, 0.30), (-0.20, 0.0, 1.62, 0.16)):  # Faeden
        f.limb('leib', (x, y, z), 'leib', (x, y, z - long), 0.045, 0.014, 14)
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
        f.limb('leib', (0.15 * math.cos(a) - 0.04, 0.15 * math.sin(a), rng.uniform(0.5, 0.95)), 'leib', (0.36 * math.cos(a), 0.36 * math.sin(a), 0.08), 0.042, 0.050, 18)
    slime.eye(k, 'leib', (0.170, -0.015, 1.45), 0.128, pitch=2)
    # Klumpen in der Wurfhand, tropft
    g = Flesh(k, 'aetz', 'aetz', voxel=0.010, smooth=6)
    c = np.array([0.03, -0.64, 1.76])
    g.blob('leib', c, (0.135, 0.135, 0.125)).blob('leib', c + [0.05, -0.06, 0.05], (0.075, 0.075, 0.07)).blob('leib', c + [-0.07, 0.04, 0.03], (0.075, 0.075, 0.07))
    for x, y, long in ((0.09, -0.06, 0.30), (-0.03, -0.11, 0.22), (0.10, 0.05, 0.18)):
        g.limb('leib', c + [x, y, -0.03], 'leib', c + [x, y, -long], 0.034, 0.012, 14)
        g.blob('leib', c + [x, y, -long - 0.06], (0.018, 0.018, 0.026))
