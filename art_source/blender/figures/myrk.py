"""Myrk: pechschwarzer Schleim mit groben Armen und einem einzigen blinden Auge, hart und blass wie gesprungenes Eis (raw/MyrkTest.jpeg)."""
import math

import numpy as np

import ash
import corpse
import surface
import void
from body import Flesh

FILES = {'units/enemies/myr_myrk': 0}
SETUP = dict(ppm=158.0)
PORTRAIT = (0.1, 0.0, 1.22, 1.15)
PAINT = surface.brush(glow=('auge',), halo=0.35, fine=('auge', 'riss'), quiet=('auge', 'riss'), lines=0.30, form=0.60, deep=(0.045, 0.048, 0.080), ink=np.array([0.16, 0.15, 0.20], np.float32))  # helle, kalte Kontur: sonst verschwindet Schwarz auf dunklem Boden


def build(k, variant):
    corpse.light(k, key=5.0, rim=7.0, fill=0.8, world=0.30, exposure=0.1)
    k.soft('schleim', '#0b0b10', '#030305', light='#1d1d28', rough=0.13, spec=1.0, bump=(9, 0.40))
    k.soft('eis', '#cfdde2', '#6f8794', light='#f2f8fa', rough=0.18, spec=0.8)
    k.soft('riss', '#48606e', '#1c2a33', rough=0.4)
    k.joint('leib', 'root', (0, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.014, smooth=11)
    f.blob('leib', (0, 0, 0.10), (0.62, 0.62, 0.15)).blob('leib', (-0.02, 0, 0.45), (0.46, 0.50, 0.42))
    f.blob('leib', (0.02, 0, 0.92), (0.42, 0.50, 0.42)).blob('leib', (0.0, 0, 0.68), (0.45, 0.50, 0.42)).blob('leib', (0.10, 0, 1.26), (0.34, 0.37, 0.32))
    rng = np.random.default_rng(3)
    for i in range(13):  # Pfuetze und Nasen am Boden
        a = 2 * math.pi * i / 13 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.55, 0.78)
        f.blob('leib', (r * math.cos(a), r * math.sin(a), 0.05), (rng.uniform(0.09, 0.17), rng.uniform(0.09, 0.17), 0.07))
    # Arme: beide stuetzen sich auf, vier gespreizte Finger je Hand
    f.limb('leib', (0.05, -0.40, 1.12), 'leib', (0.30, -0.80, 0.74), 0.20, 0.13, 24).limb('leib', (0.30, -0.80, 0.74), 'leib', (0.50, -0.72, 0.17), 0.13, 0.12, 22)
    f.limb('leib', (0.08, 0.40, 1.12), 'leib', (0.46, 0.78, 0.80), 0.19, 0.13, 24).limb('leib', (0.46, 0.78, 0.80), 'leib', (0.80, 0.62, 0.17), 0.13, 0.12, 22)
    for x, y, turn in ((0.52, -0.72, -22), (0.82, 0.62, -6)):
        for i in range(4):
            a = math.radians(turn - 54 + 36 * i)
            c, s, long = math.cos(a), math.sin(a), 0.30 if i in (1, 2) else 0.25
            f.limb('leib', (x, y, 0.17), 'leib', (x + 0.60 * long * c, y + 0.60 * long * s, 0.15), 0.070, 0.044, 14)
            f.limb('leib', (x + 0.60 * long * c, y + 0.60 * long * s, 0.15), 'leib', (x + long * c, y + long * s, 0.03), 0.046, 0.026, 12)
    for x, y, z, long in ((0.44, 0.76, 0.74, 0.34), (0.24, 0.62, 0.90, 0.26), (0.24, -0.72, 0.74, 0.30), (0.14, -0.56, 0.88, 0.24), (0.36, 0.12, 1.02, 0.34), (0.36, -0.14, 1.02, 0.24)):  # Faeden
        f.limb('leib', (x, y, z), 'leib', (x, y, z - long), 0.06, 0.018, 16)
    for x, y, z, r in ((-0.22, -0.20, 1.34, 0.15), (-0.26, 0.16, 1.38, 0.17), (-0.06, 0.05, 1.50, 0.13), (-0.30, -0.02, 1.08, 0.22), (-0.10, -0.36, 1.18, 0.16)):  # Buckel
        f.blob('leib', (x, y, z), (r, r, r))
    for i in range(16):  # Sehnen und Rinnsale: geben dem Schwarz Form
        a = 2 * math.pi * i / 16 + rng.uniform(-0.15, 0.15)
        c, s, top = math.cos(a), math.sin(a), rng.uniform(0.75, 1.15)
        f.limb('leib', (0.36 * c, 0.43 * s, top), 'leib', ((0.50 + 0.12 * rng.random()) * c, (0.54 + 0.12 * rng.random()) * s, 0.10), rng.uniform(0.050, 0.075), rng.uniform(0.045, 0.07), 26)
    # Auge
    k.joint('auge', 'leib', (0.31, -0.03, 1.24))
    k.rot('auge', 6, twist=-14)
    k.ball('auge', 'eis', (0, 0, 0), 0.225, scale=(0.75, 1, 1), line='auge')
    for s in (-1, 1):  # Lider aus Schleim
        q = np.linspace(0, math.pi, 9)
        ash.wulst(k, 'auge', 'schleim', [(0.02 + 0.03 * math.sin(v), -0.232 * math.cos(v), s * 0.222 * math.sin(v)) for v in q], 0.036, line='lid%d' % s)
    rng = np.random.default_rng(12)
    for i in range(9):
        a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
        last = None
        for r in (0.0, 0.065, 0.125, 0.190):
            a += rng.uniform(-0.42, 0.42)
            p = (0.172 * math.sqrt(max(0.0, 1 - (r / 0.228) ** 2)), 0.050 * (1 - r / 0.19) + r * math.cos(a), 0.045 * (1 - r / 0.19) + r * math.sin(a))
            if last:
                void.rod(k, 'auge', 'riss', last, p, 0.0050, 0.0030, line='riss')
            last = p
