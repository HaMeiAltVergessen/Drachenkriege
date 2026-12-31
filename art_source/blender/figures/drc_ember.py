"""Glutling: springender Funke mit Fratze. Ein Klumpen Glut mit Flammenschopf, zwei Aermchen, zwei Beinchen."""
import math

import numpy as np

import demon
import gear
import surface
import void
from body import Flesh

FILES = {'units/enemies/drc_ember': 0}
SETUP = dict(ppm=250.0)
PORTRAIT = (0.0, 0.0, 0.70, 1.02)
PAINT = surface.brush(glow=('glut', 'flamme', 'funke'), halo=1.0, fine=('zahn', 'kralle'), quiet=('zahn', 'kralle'), deep=(0.150, 0.050, 0.025), ink=np.array([0.10, 0.035, 0.02], np.float32))


def build(k, variant):
    demon.mats(k)
    surface.studio(k, key=4.5, rim=5.0, ground='#7a3a16')
    demon.ember_hide(k, 'kruste', 13.0, hot=3.6, tones=('#6b2410', '#240804', '#c0562a'), spread=0.16)
    k.soft('dunkel', '#1a0603', '#0a0201')
    k.joint('leib', 'root', (0, 0, 0.56))
    k.rot('leib', 6, roll=-8, twist=-30)
    f = Flesh(k, 'kruste', 'kruste', voxel=0.008, smooth=5)
    f.blob('leib', (0, 0, 0), (0.205, 0.215, 0.200)).blob('leib', (0.02, 0, -0.06), (0.185, 0.200, 0.150)).blob('leib', (-0.02, 0, 0.12), (0.150, 0.150, 0.130))
    # Gesicht: grosse schraege Augen, breites gezacktes Maul
    on = lambda a, z, r=0.212: (r * math.cos(math.radians(a)) * math.sqrt(max(0.0, 1 - (z / 0.215) ** 2)), r * math.sin(math.radians(a)) * math.sqrt(max(0.0, 1 - (z / 0.215) ** 2)), z)
    for y in (-1, 1):
        k.ball('leib', 'dunkel', on(y * 27, 0.050, 0.202), 0.060, scale=(0.55, 1.05, 0.90), rot=(y * 24, 0, y * 27), line='augenhoehle%d' % y)
        k.ball('leib', 'glutkern', on(y * 26, 0.045, 0.232), 0.032, scale=(0.5, 1.0, 1.0), line='glut_a%d' % y)
        a, b = np.array(on(y * 8, 0.082, 0.225)), np.array(on(y * 46, 0.135, 0.225))
        void.rod(k, 'leib', 'kruste', tuple(a), tuple(b), 0.026, 0.018, line='braue%d' % y, verts=8)
        # Aermchen und Beinchen
        s, e, h = (0.03, y * 0.19, 0.00), (0.08, y * 0.31, 0.03 if y > 0 else -0.06), (0.16, y * 0.36, 0.14 if y > 0 else 0.00)
        f.limb('leib', s, 'leib', e, 0.046, 0.034, 9).limb('leib', e, 'leib', h, 0.034, 0.040, 9)
        for i in (-1, 0, 1):
            void.rod(k, 'leib', 'glut', h, tuple(np.array(h) + [0.055, 0.035 * i, 0.055]), 0.018, 0.002, line='kralle_g')
        hip, knee, foot = (0.0, y * 0.10, -0.17), (0.08 * y + 0.02, y * 0.14, -0.27), (0.08 * y - 0.05, y * 0.14, -0.37)
        f.limb('leib', hip, 'leib', knee, 0.056, 0.038, 9).limb('leib', knee, 'leib', foot, 0.036, 0.034, 9)
        for i in (-1, 0, 1):
            void.rod(k, 'leib', 'zahn', foot, tuple(np.array(foot) + [0.075, 0.034 * i, -0.020]), 0.017, 0.002, line='kralle')
    q = np.linspace(-1, 1, 11)
    lip = [np.array(on(38 * u, -0.095 + 0.045 * u * u, 0.206)) for u in q]
    for a, b in zip(lip, lip[1:]):
        void.rod(k, 'leib', 'glutkern', tuple(a), tuple(b), 0.028, 0.028, line='glut_m', verts=8)
    for i, p in enumerate(lip[1:-1]):  # Zacken von oben und unten
        out = np.array([p[0], p[1], 0]) / np.linalg.norm(p[:2]) * 0.030
        v = 1 if i % 2 else -1
        void.rod(k, 'leib', 'dunkel', tuple(p + out * 0.7 + [0, 0, v * 0.036]), tuple(p + out - [0, 0, v * 0.014]), 0.018, 0.002, line='zahn', verts=5)
    gear.flame(k, 'leib', (-0.03, 0, 0.12), high=0.46, wide=0.125, light=7.0, sparks=12, power=(1.6, 1.8, 2.2))
    rng = np.random.default_rng(3)
    for i in range(9):  # Funkenspur unter dem Sprung
        k.ball('root', 'glut', (rng.uniform(-0.28, 0.02), rng.uniform(-0.22, 0.22), rng.uniform(0.02, 0.18)), rng.uniform(0.007, 0.015), line='funke')
