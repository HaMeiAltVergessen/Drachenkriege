"""Schemen: ein Schatten zwischen den Lichtern. Schmaler Leib aus Rauchfetzen, blasse Augen, lange Klauen; schwebt."""
import math

import numpy as np

import corpse
import slime
import void
from body import Flesh, Strands

FILES = {'units/enemies/myr_wraith': 0}
SETUP = dict(ppm=172.0)
PORTRAIT = (0.10, 0.0, 1.66, 0.90)
PAINT = slime.paint(glow=('blick',), halo=0.70, fine=('blick', 'klaue', 'fetzen'), quiet=('blick', 'fetzen'), ink=np.array([0.27, 0.27, 0.36], np.float32))


def build(k, variant):
    slime.mats(k)
    k.soft('schatten', '#1b1b26', '#07070b', light='#4a4a60', rough=0.55, spec=0.35, bump=(7, 0.5))
    k.soft('fetzen', '#232331', '#0a0a10', light='#5c5c78', rough=0.8, spec=0.15)
    k.soft('klaue', '#5d5d72', '#1c1c26', light='#a9a9c0', rough=0.35, spec=0.6)
    k.glow('blick', '#e4eef6', 2.6)
    k.joint('leib', 'root', (0, 0, 0.10))
    k.rot('leib', 7)
    f = Flesh(k, 'schatten', 'schatten', voxel=0.010, smooth=7)
    f.limb('leib', (-0.10, 0, 0.72), 'leib', (-0.04, 0, 1.08), 0.095, 0.120, 12).limb('leib', (-0.04, 0, 1.08), 'leib', (0.0, 0, 1.32), 0.130, 0.165, 10)
    f.limb('leib', (-0.02, -0.22, 1.40), 'leib', (-0.02, 0.22, 1.40), 0.085, 0.085, 12).limb('leib', (0.02, 0, 1.40), 'leib', (0.10, 0, 1.56), 0.075, 0.070, 8)
    f.blob('leib', (0.13, 0, 1.68), (0.115, 0.098, 0.135)).blob('leib', (0.04, 0, 1.74), (0.120, 0.105, 0.115))  # Kopf unter einer Haube aus Schatten
    f.blob('leib', (-0.04, 0, 1.70), (0.12, 0.10, 0.12))
    for y in (-1, 1):  # Haubenrand
        f.limb('leib', (0.16, y * 0.02, 1.84), 'leib', (0.17, y * 0.115, 1.70), 0.036, 0.034, 10).limb('leib', (0.17, y * 0.115, 1.70), 'leib', (0.08, y * 0.10, 1.50), 0.034, 0.045, 10)
    # Arme: der rechte erhoben, der linke greift nach vorn
    for a, b, c, turn, drop in (((-0.02, -0.24, 1.40), (-0.02, -0.56, 1.30), (0.26, -0.64, 1.54), -6, -0.30), ((-0.02, 0.24, 1.40), (0.12, 0.50, 1.12), (0.52, 0.42, 1.16), -10, 0.18)):
        f.limb('leib', a, 'leib', b, 0.062, 0.042, 16).limb('leib', b, 'leib', c, 0.042, 0.034, 16)
        for i in range(4):
            w = math.radians(turn - 33 + 22 * i)
            mid = np.array(c) + [0.13 * math.cos(w), 0.13 * math.sin(w), -0.13 * drop + 0.02]
            end = mid + np.array([0.24 * math.cos(w), 0.24 * math.sin(w), -0.24 * drop - 0.09])
            f.limb('leib', c, 'leib', tuple(mid), 0.028, 0.017, 8)
            void.rod(k, 'leib', 'klaue', tuple(mid), tuple(end), 0.0165, 0.002, line='klaue%d%d' % (a[1] > 0, i), verts=7)
    for y in (-1, 1):
        k.ball('leib', 'blick', (0.235, y * 0.040, 1.700), 0.024, scale=(0.6, 1.30, 0.50), rot=(y * 24, 0, 0), line='blick%d' % y)
    # Fetzen: Mantel vom Hals, Schleppe statt Beinen, Streifen an den Armen
    rng = np.random.default_rng(6)
    st = dict(phase=0.15, wind=0.42)
    roots = []
    for z, rx, ry, count, long in ((1.42, 0.13, 0.24, 22, 0.80), (1.10, 0.13, 0.15, 24, 0.85), (0.80, 0.11, 0.12, 24, 0.72)):
        for i in range(count):
            a = 2 * math.pi * i / count + rng.uniform(-0.1, 0.1)
            roots.append((corpse.on(k, 'leib', (rx * math.cos(a) - 0.04, ry * math.sin(a), z + rng.uniform(-0.04, 0.04))), long * rng.uniform(0.65, 1.15), rng.random()))
    for (a, b, c) in (((-0.02, -0.24, 1.40), (-0.02, -0.56, 1.30), (0.26, -0.64, 1.54)), ((-0.02, 0.24, 1.40), (0.12, 0.50, 1.12), (0.52, 0.42, 1.16))):
        for t in np.linspace(0.1, 1.7, 13):
            p = np.array(a) + (np.array(b) - a) * t if t < 1 else np.array(b) + (np.array(c) - b) * (t - 1)
            roots.append((corpse.on(k, 'leib', tuple(p)), rng.uniform(0.22, 0.52), rng.random()))
    for i in range(16):  # Rauch zieht vom Kopf nach hinten weg
        roots.append((corpse.on(k, 'leib', (rng.uniform(-0.14, 0.06), rng.uniform(-0.09, 0.09), rng.uniform(1.66, 1.82))), rng.uniform(0.28, 0.50), rng.random()))
    corpse.shreds(k, 'fetzen', 'fetzen', roots, st, radius=0.042, links=12, flat=0.35)
