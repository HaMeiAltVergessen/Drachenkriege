"""Myrk-Brut: aufgedunsener Myrk, der seine Jungen in sich traegt. Ein Hauptauge, die Augen der Jungen schimmern durch den Bauch."""
import math

import numpy as np

import slime
import void
from body import Flesh

FILES = {'units/enemies/myr_myrk_brood': 0}
SETUP = dict(ppm=150.0)
PORTRAIT = (0.1, 0.0, 1.10, 1.60)
PAINT = slime.paint(glow=('auge', 'kind'), fine=('auge', 'riss', 'kind'), quiet=('auge', 'riss', 'kind'))


def build(k, variant):
    slime.mats(k)
    k.soft('trueb', '#5f7480', '#1c262d', light='#a9c0ca', rough=0.25, spec=0.8)
    k.soft('film', '#1b2028', '#08090d', light='#3a4654', rough=0.10, spec=1.0)
    k.joint('leib', 'root', (0, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.014, smooth=9)
    rng = np.random.default_rng(6)
    f.blob('leib', (0, 0, 0.09), (0.72, 0.74, 0.14))
    slime.puddle(f, 'leib', 14, 0.62, 0.80, rng, (0.12, 0.20))
    f.blob('leib', (0.03, 0, 0.66), (0.63, 0.67, 0.58)).blob('leib', (-0.14, 0, 1.10), (0.42, 0.46, 0.40)).blob('leib', (0.0, 0, 1.44), (0.27, 0.28, 0.26))
    f.blob('leib', (-0.18, 0.10, 1.60), (0.15, 0.14, 0.14)).blob('leib', (-0.20, -0.14, 1.54), (0.13, 0.13, 0.13))
    # Junge: Beulen in der Haut, darin truebe Augen
    way = [(-62, 0.62, 0.118), (-18, 0.80, 0.135), (-40, 0.98, 0.095), (22, 0.58, 0.110), (-78, 0.92, 0.090), (-40, 0.42, 0.105), (0, 0.36, 0.085), (44, 0.84, 0.095), (-100, 0.60, 0.085), (12, 1.02, 0.075)]
    for i, (a, z, r) in enumerate(way):
        q = math.radians(a)
        c = np.array([math.cos(q), math.sin(q), (z - 0.66) * 0.9])
        wide = math.sqrt(max(0.05, 1 - ((z - 0.66) / 0.58) ** 2))
        p = np.array([0.03 + 0.60 * wide * math.cos(q), 0.64 * wide * math.sin(q), z])
        f.blob('leib', p, (r * 1.15, r * 1.15, r * 1.15))
        n = c / np.linalg.norm(c)
        k.ball('leib', 'film', tuple(p + n * r * 0.42), r * 0.86, line='kind%d' % i)
        k.ball('leib', 'trueb', tuple(p + n * r * 0.80), r * 0.58, line='kind_a%d' % i)
        side = np.cross(n, [0, 0, 1.0])
        for j in range(3):  # jedes Auge gesprungen
            b = 2.1 * j + i
            d = side * math.cos(b) + np.array([0, 0, 1.0]) * math.sin(b)
            void.rod(k, 'leib', 'riss', tuple(p + n * r * 1.375), tuple(p + n * r * 1.27 + d * r * 0.42), 0.0050, 0.0030, line='riss')
    # Arme, zu kurz fuer den Leib
    for y, elbow, wrist, turn in ((-1, (0.10, -0.86, 0.80), (0.34, -0.98, 0.34), -40), (1, (0.22, 0.84, 0.86), (0.58, 0.88, 0.44), 14)):
        f.limb('leib', (-0.06, y * 0.40, 1.16), 'leib', elbow, 0.17, 0.115, 20).limb('leib', elbow, 'leib', wrist, 0.115, 0.095, 18)
        slime.hand(f, 'leib', wrist, turn, 0.30, 0.065, drop=0.45)
        for i in range(3):
            t = 0.25 + 0.25 * i
            p = np.array((-0.06, y * 0.40, 1.16)) * (1 - t) + np.array(elbow) * t
            f.limb('leib', tuple(p - [0, 0, 0.08]), 'leib', tuple(p - [0, 0, 0.32 + 0.08 * (i % 2)]), 0.055, 0.016, 14)
    for i in range(12):
        a = 2 * math.pi * i / 12 + rng.uniform(-0.15, 0.15)
        f.limb('leib', (0.40 * math.cos(a) - 0.05, 0.44 * math.sin(a), rng.uniform(1.0, 1.25)), 'leib', (0.66 * math.cos(a), 0.70 * math.sin(a), 0.10), 0.052, 0.060, 26)
    slime.eye(k, 'leib', (0.165, -0.03, 1.46), 0.185, pitch=4, twist=-20)
