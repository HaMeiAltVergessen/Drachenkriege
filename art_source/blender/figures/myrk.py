"""Myrk: pechschwarzer Schleim mit groben Armen und einem einzigen Auge, hart und blass wie gesprungenes Eis."""
import math

import numpy as np

import corpse
import void
from body import Flesh

FILES = {'units/enemies/myr_myrk': 0}
SETUP = dict(ppm=170.0)
PORTRAIT = (0.1, 0.0, 1.22, 1.15)
PAINT = dict(lines=0.15, ink=np.array([0.16, 0.15, 0.20], np.float32))  # helle, kalte Kontur: sonst verschwindet Schwarz auf dunklem Boden


def build(k, variant):
    corpse.light(k, key=5.0, rim=7.0, fill=0.8, world=0.30, exposure=0.1)
    k.soft('schleim', '#0b0b10', '#030305', light='#1d1d28', rough=0.16, spec=0.9, bump=(7, 0.25))
    k.soft('eis', '#cfdde2', '#6f8794', light='#f2f8fa', rough=0.18, spec=0.8)
    k.lit('kern', '#e4f4fa', 0.55)
    k.soft('riss', '#48606e', '#1c2a33', rough=0.4)
    k.soft('pupille', '#07070b', '#020203', rough=0.1, spec=1.0)
    k.joint('leib', 'root', (0, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.018, smooth=16)
    f.blob('leib', (0, 0, 0.10), (0.62, 0.62, 0.15)).blob('leib', (-0.02, 0, 0.45), (0.46, 0.50, 0.42))
    f.blob('leib', (0.02, 0, 0.92), (0.42, 0.50, 0.42)).blob('leib', (0.0, 0, 0.68), (0.45, 0.50, 0.42)).blob('leib', (0.10, 0, 1.26), (0.34, 0.37, 0.32))
    rng = np.random.default_rng(3)
    for i in range(13):  # Pfuetze und Nasen am Boden
        a = 2 * math.pi * i / 13 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.55, 0.78)
        f.blob('leib', (r * math.cos(a), r * math.sin(a), 0.05), (rng.uniform(0.09, 0.17), rng.uniform(0.09, 0.17), 0.07))
    # Arme: der rechte (zur Kamera) stuetzt sich auf, der linke greift nach vorn
    f.limb('leib', (0.05, -0.42, 1.10), 'leib', (0.34, -0.72, 0.62), 0.20, 0.15, 22).limb('leib', (0.34, -0.72, 0.62), 'leib', (0.40, -0.50, 0.18), 0.15, 0.19, 20)
    f.limb('leib', (0.08, 0.40, 1.10), 'leib', (0.52, 0.58, 0.92), 0.19, 0.14, 22).limb('leib', (0.52, 0.58, 0.92), 'leib', (0.84, 0.36, 1.04), 0.14, 0.16, 20)
    for y, z in ((0.20, 1.18), (0.36, 1.26), (0.50, 1.10)):
        f.limb('leib', (0.86, 0.36, 1.04), 'leib', (1.08, y, z), 0.085, 0.035, 16)
    for i in range(3):
        f.limb('leib', (0.44, -0.50, 0.14), 'leib', (0.68, -0.68 + 0.18 * i, 0.06), 0.085, 0.045, 14)
    for x, y, z, long in ((0.52, 0.58, 0.86, 0.30), (0.74, 0.46, 0.92, 0.22), (0.30, -0.66, 0.60, 0.20), (0.30, 0.16, 0.98, 0.24)):  # Faeden
        f.limb('leib', (x, y, z), 'leib', (x, y, z - long), 0.06, 0.018, 16)
    for x, y, z, r in ((-0.22, -0.20, 1.34, 0.15), (-0.26, 0.16, 1.38, 0.17), (-0.06, 0.05, 1.50, 0.13), (-0.30, -0.02, 1.08, 0.22), (-0.10, -0.36, 1.18, 0.16)):  # Buckel
        f.blob('leib', (x, y, z), (r, r, r))
    # Auge
    k.joint('auge', 'leib', (0.31, -0.03, 1.24))
    k.rot('auge', 6, twist=-14)
    k.ball('auge', 'eis', (0, 0, 0), 0.225, scale=(0.75, 1, 1), line='auge')
    k.ball('auge', 'kern', (0.105, 0, 0), 0.120, scale=(0.62, 1, 1), line='iris')
    k.ball('auge', 'pupille', (0.166, 0, 0), 0.050, scale=(0.5, 0.55, 1.5), line='pupille')
    rng = np.random.default_rng(12)
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
        last = None
        for r in (0.115, 0.155, 0.195):
            a += rng.uniform(-0.22, 0.22)
            p = (0.172 * math.sqrt(max(0.0, 1 - (r / 0.228) ** 2)), r * math.cos(a), r * math.sin(a))
            if last:
                void.rod(k, 'auge', 'riss', last, p, 0.0065, 0.004, line='riss')
            last = p
