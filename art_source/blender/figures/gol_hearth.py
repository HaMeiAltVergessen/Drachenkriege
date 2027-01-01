"""Feuerstelle der Halle, drei Ausbaustufen: Holzstoss wie der Berg in der Halle der Feuer, oben ein Knochenkorb voller Flammen."""
import math

import numpy as np

import north
import void

FILES = {'buildings/gol_hearth': 1, 'buildings/gol_hearth_2': 2, 'buildings/gol_hearth_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=1.0)


def build(k, level):
    north.mats(k)
    k.glow('glut', '#ff6a1c', 2.0)
    k.joint('bau', 'root', (0, 0, 0))
    z = north.ground(k, level)
    rng = np.random.default_rng(level)
    k.cyl('bau', 'fels', (0, 0, z + 0.03), 0.56, 0.10, r2=0.52, verts=22, line='ring')
    for i in range(17):  # Steinkreis
        a = 2 * math.pi * i / 17
        north.blob(k, 'fels', (0.55 * math.cos(a), 0.55 * math.sin(a), z + 0.05), (0.085, 0.085, 0.080), seed=i, rough=0.2, line='kreis%d' % (i % 4))
    # Holzberg: Scheite im Kreuzstoss, nach oben schmaler, zwischen ihnen Glut
    layers, r = 4 + 2 * level, 0.047
    top = z + 0.08
    for i in range(layers):
        w = 0.44 - 0.25 * i / (layers - 1)
        n = max(3, round(2 * w / 0.17) + 1)
        for j in range(n):
            q = -w + 2 * w * j / (n - 1)
            e, t = rng.uniform(-0.03, 0.05, 2), rng.uniform(-0.025, 0.025, 2)
            a, b = (-w - 0.05 - e[0], q + t[0], top + r), (w + 0.05 + e[1], q + t[1], top + r)
            if i % 2:
                a, b = (q + t[0], -w - 0.05 - e[0], top + r), (q + t[1], w + 0.05 + e[1], top + r)
            north.log(k, a, b, r * rng.uniform(0.9, 1.08), 'balken' if (i + j) % 3 else 'balken2', line='scheit%d' % ((i + j) % 4))
        k.box('bau', 'glut', (0, 0, top + r), (2 * w * 0.82, 2 * w * 0.82, r * 1.5), bevel=0.0, line='glut_%d' % i)
        top += r * 1.86
    # Stangen lehnen am Stoss
    for i in range(6 + 2 * level):
        a = 2 * math.pi * (i + 0.5) / (6 + 2 * level)
        c, s = math.cos(a), math.sin(a)
        north.log(k, (0.50 * c, 0.50 * s, z + 0.03), (0.17 * c, 0.17 * s, top + rng.uniform(-0.04, 0.05)), 0.027, 'balken2', line='lehne%d' % (i % 3))
    # Knochenkorb
    k.cyl('bau', 'eisen', (0, 0, top + 0.03), 0.17, 0.07, r2=0.21, verts=18, line='schale')
    k.ball('bau', 'glut', (0, 0, top + 0.07), 0.18, scale=(1, 1, 0.35), line='glut_k')
    ribs = 8 + 2 * level
    size = 0.85 + 0.12 * level
    for i in range(ribs):
        a = 2 * math.pi * i / ribs
        c, s = math.cos(a), math.sin(a)
        north.rib(k, [(0.17 * c, 0.17 * s, top), (0.31 * size * c, 0.31 * size * s, top + 0.13 * size), (0.33 * size * c, 0.33 * size * s, top + 0.28 * size), (0.22 * size * c, 0.22 * size * s, top + 0.44 * size)], r=0.025, line='rippe%d' % (i % 3))
    k.ring('bau', 'eisen', (0, 0, top + 0.15 * size), 0.322 * size, 0.013, line='reif')
    for a in ((-45,) if level == 1 else (-90, -45, 0, 45, -135)):
        q = math.radians(a)
        north.skull(k, (0.35 * size * math.cos(q), 0.35 * size * math.sin(q), top + 0.17 * size), 0.052, turn=a, horns=0.12 if a == -45 else 0)
    north.fire(k, (0, 0, top + 0.08), 0.62 + 0.14 * level, 0.20 + 0.02 * level, light=16 + 6 * level, sparks=10 + 4 * level)
    # Umfeld
    north.hide(k, [(0.36, -0.60, z + 0.015), (0.62, -0.44, z + 0.015), (0.60, -0.62, z + 0.015), (0.46, -0.66, z + 0.015)], 'fell_h', 'sitzfell', rag=0.1)
    for i in range(3):
        north.log(k, (-0.62, -0.50 + 0.09 * i, z + 0.04), (-0.34, -0.60 + 0.09 * i, z + 0.04), 0.038, line='vorrat')
    if level > 1:
        for x, y in ((0.60, 0.44), (-0.44, -0.62)):  # Pfaehle mit Schaedeln und Leder
            north.stake(k, (x, y, z), (x, y, z + 0.72), 0.036, line='mal')
            north.skull(k, (x, y, z + 0.66), 0.062, turn=-45, horns=0.14)
            north.fringe(k, (x - 0.05, y - 0.045, z + 0.52), (x + 0.05, y - 0.045, z + 0.52), 0.20, count=7, mat='leder', r=0.015)
            north.rope(k, (x, y, z + 0.50), 0.042)
    if level == 3:
        for x, y in ((0.62, -0.62), (-0.62, 0.60), (0.62, 0.62)):
            north.brazier(k, (x, y, z), r=0.075, high=0.24, light=4, seed=int(9 + 3 * x))
        for x, y, lx, ly in ((0.52, -0.52, -0.30, 0.30), ):
            north.bone(k, (x + 0.05, y - 0.10, z + 0.03), (x - 0.13, y - 0.07, z + 0.03))
