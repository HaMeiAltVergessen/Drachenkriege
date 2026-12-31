"""Grosser Myrk: Berg aus Schleim auf zwei riesigen Faeusten, in dem die Truemmer der Bauwerke stecken, die er eingerissen hat."""
import math

import numpy as np

import slime
import zirael
from body import Flesh

FILES = {'units/enemies/myr_colossus': 0}
SETUP = dict(ppm=114.0)
PORTRAIT = (0.45, 0.0, 1.42, 1.60)
PAINT = slime.paint(glow=('auge',), halo=0.35)


def build(k, variant):
    slime.mats(k)
    k.metal('sandstein', '#a8916a', dirt='#5a4630', edge='#e2d2ac', dirt_amount=0.5, scale=5, metallic=0.0, rough=0.9)
    k.metal('balken', '#6b4a30', dirt='#24160d', edge='#a27a50', dirt_amount=0.4, scale=8, metallic=0.0, rough=0.85)
    k.joint('leib', 'root', (-0.18, 0.06, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.019, smooth=11)
    rng = np.random.default_rng(8)
    f.blob('leib', (-0.15, 0, 0.12), (0.95, 0.90, 0.20)).blob('leib', (-0.18, 0, 0.62), (0.72, 0.76, 0.62)).blob('leib', (-0.05, 0, 1.20), (0.74, 0.88, 0.56))
    f.blob('leib', (-0.25, 0, 1.72), (0.62, 0.78, 0.46)).blob('leib', (0.36, 0, 1.36), (0.40, 0.44, 0.40))  # Buckel, tief sitzender Kopf
    slime.puddle(f, 'leib', 16, 0.80, 0.98, rng, (0.18, 0.30))
    for y, knee, fist in ((-1, (0.42, -1.16, 1.10), (0.78, -1.02, 0.30)), (1, (0.44, 1.12, 1.16), (0.98, 0.98, 0.30))):
        f.limb('leib', (-0.05, y * 0.62, 1.62), 'leib', knee, 0.36, 0.25, 26).limb('leib', knee, 'leib', fist, 0.25, 0.27, 24)
        for i in range(11):  # Beulen, damit der Arm kein Rohr ist
            t = rng.uniform(0.05, 1.9)
            p = np.array((-0.05, y * 0.62, 1.62)) * (1 - t) + np.array(knee) * t if t < 1 else np.array(knee) * (2 - t) + np.array(fist) * (t - 1)
            r = rng.uniform(0.13, 0.20)
            f.blob('leib', p + rng.normal(0, 0.115, 3), (r, r, r * 1.2))
        x, q, z = fist
        f.blob('leib', (x + 0.04, q, 0.27), (0.33, 0.33, 0.26))
        for i in range(4):  # Knoechel der Faust
            f.limb('leib', (x + 0.18, q - 0.225 + 0.15 * i, 0.36), 'leib', (x + 0.36, q - 0.24 + 0.16 * i, 0.11), 0.105, 0.085, 12)
        for i in range(3):
            f.limb('leib', (knee[0] - 0.08 + 0.10 * i, knee[1], knee[2] - 0.12), 'leib', (knee[0] - 0.08 + 0.10 * i, knee[1], knee[2] - rng.uniform(0.45, 0.72)), 0.085, 0.022, 20)
    for x, y, z, r in ((-0.50, -0.35, 1.95, 0.26), (-0.55, 0.30, 2.00, 0.28), (-0.20, 0.0, 2.10, 0.24), (-0.70, 0.0, 1.55, 0.34), (-0.10, -0.62, 1.88, 0.24), (0.02, 0.58, 1.92, 0.22)):
        f.blob('leib', (x, y, z), (r, r, r))
    for i in range(20):
        a = 2 * math.pi * i / 20 + rng.uniform(-0.12, 0.12)
        c, s, top = math.cos(a), math.sin(a), rng.uniform(0.9, 1.5)
        f.limb('leib', (0.56 * c - 0.12, 0.70 * s, top), 'leib', ((0.78 + 0.14 * rng.random()) * c - 0.12, (0.82 + 0.14 * rng.random()) * s, 0.12), rng.uniform(0.08, 0.12), rng.uniform(0.07, 0.11), 28)
    for y, z, long in ((-0.24, 1.10, 0.42), (0.02, 1.06, 0.55), (0.24, 1.10, 0.36)):  # Geifer unter dem Kopf
        f.limb('leib', (0.58, y, z), 'leib', (0.62, y, z - long), 0.075, 0.020, 20)
    slime.eye(k, 'leib', (0.655, -0.02, 1.42), 0.250, pitch=8, twist=-12, cracks=12)
    # Truemmer: Quader, Zinne, Balken
    for x, y, z, w, turn in ((-0.02, -0.74, 1.98, 0.36, (20, 35, 15)), (-0.42, -0.62, 1.52, 0.30, (-30, 20, 40)), (0.20, 0.66, 2.02, 0.34, (15, -25, 60)), (-0.42, 0.10, 2.28, 0.40, (25, 15, 20)), (0.40, -0.66, 0.72, 0.26, (40, 10, 25))):
        k.box('leib', 'sandstein', (x, y, z), (w, w * 0.72, w * 0.60), rot=turn, bevel=0.022, line='quader%d' % (x * 100))
    for a, b in (((-0.55, -0.40, 1.95), (-0.95, -0.72, 2.42)), ((-0.10, 0.35, 2.10), (-0.05, 0.62, 2.62)), ((-0.30, -0.95, 1.0), (-0.42, -1.26, 1.34))):
        d = np.array(b) - a
        turn = [math.degrees(v) for v in __import__('mathutils').Vector(d).to_track_quat('Z', 'Y').to_euler()]
        k.box('leib', 'balken', tuple((np.array(a) + b) / 2), (0.10, 0.10, float(np.linalg.norm(d)) * 1.3), rot=turn, top=(0.7, 0.35), bevel=0.012, line='balken%d' % (b[1] * 100))
