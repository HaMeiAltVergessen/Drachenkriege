"""Feuerschale, drei Ausbaustufen: Kupferschale auf einer Basaltsaeule, darin Geisterfeuer; je Stufe hoeher, mit Gold und Nebenschalen."""
import math

import numpy as np

import ash
import azar
import north
import void

FILES = {'buildings/aza_fire_bowl': 1, 'buildings/aza_fire_bowl_2': 2, 'buildings/aza_fire_bowl_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=1.0)


def bowl(k, x, y, z, r, metal, trim):
    rows = [(0.0, r * 0.30, r * 0.30), (r * 0.16, r * 0.72, r * 0.72), (r * 0.40, r * 0.98, r * 0.98), (r * 0.58, r * 1.05, r * 1.05)]
    ash.plate(k, 'bau', metal, rows, loc=(x, y, z), line='schale', thick=0.022, trim=trim, trim_r=0.018 * r / 0.3)
    for i in range(round(r * 52)):  # getriebene Buckel
        a = 2 * math.pi * i / round(r * 52)
        k.ball('bau', trim, (x + r * 0.90 * math.cos(a), y + r * 0.90 * math.sin(a), z + r * 0.30), 0.045 * r, line='buckel')
    k.ball('bau', 'glut', (x, y, z + r * 0.42), r * 0.88, scale=(1, 1, 0.22), line='glut_k')
    for i in range(round(r * 30)):
        a = i * 2.4
        q = r * 0.75 * math.sqrt((i + 0.5) / round(r * 30))
        north.blob(k, 'fels', (x + q * math.cos(a), y + q * math.sin(a), z + r * 0.56), (0.11 * r, 0.10 * r, 0.09 * r), seed=i, rough=0.25, line='kohle%d' % (i % 3))


def build(k, level):
    azar.mats(k)
    z = azar.ground(k, level)
    metal, trim = ('kupfer', 'kupfer', 'kupfer')[level - 1], ('eisen', 'gold', 'gold')[level - 1]
    # Stufen und Saeule aus Basalt
    for i in range(level):
        w = 0.98 - 0.22 * i
        k.box('bau', 'fels', (0, 0, z + 0.05 + 0.10 * i), (w, w, 0.10), rot=(0, 0, 0), bevel=0.016, line='stufe%d' % i)
        if level > 1:
            for s in ((w / 2 + 0.002, 0, 0.006, w * 0.86), (0, -w / 2 - 0.002, w * 0.86, 0.006)):
                k.box('bau', 'glut', (s[0], s[1], z + 0.055 + 0.10 * i), (s[2], s[3], 0.012), bevel=0, line='glut_f%d' % i)
    base = z + 0.10 * level
    tall = 0.28 + 0.10 * level
    rng = np.random.default_rng(4)
    n = 7
    for i in range(n):  # Saeule aus sechseckigen Basaltprismen
        a = 2 * math.pi * i / (n - 1)
        q = 0.0 if i == n - 1 else 0.125
        h = tall * (1.0 if i == n - 1 else rng.uniform(0.72, 0.98))
        k.cyl('bau', 'fels', (q * math.cos(a), q * math.sin(a), base + h / 2), 0.078, h, verts=6, line='prisma%d' % i)
    for zz in ((0.5,) if level == 1 else (0.30, 0.68)):
        k.ring('bau', trim, (0, 0, base + tall * zz), 0.205, 0.016, line='reif')
    top = base + tall
    for i in range(4):  # Arme tragen die Schale
        a = math.pi / 4 + math.pi / 2 * i
        c, s = math.cos(a), math.sin(a)
        ash.wulst(k, 'bau', metal, [(0.16 * c, 0.16 * s, top - 0.16), (0.30 * c, 0.30 * s, top - 0.06), (0.28 * c, 0.28 * s, top + 0.10)], 0.022, line='arm%d' % i)
    r = 0.33 + 0.045 * level
    bowl(k, 0, 0, top - 0.02, r, metal, trim)
    north.fire(k, (0, 0, top + r * 0.5), 0.50 + 0.12 * level, 0.17 + 0.03 * level, light=16 + 5 * level, sparks=9 + 4 * level)
    if level == 3:
        for i, a in enumerate((-90, -45, 0, 90, 180)):  # Nebenflammen: das Feuer steht hoeher als die Schale
            q = math.radians(a)
            north.fire(k, (0.25 * math.cos(q), 0.25 * math.sin(q), top + r * 0.5), (0.36, 0.28, 0.40, 0.52, 0.48)[i], 0.085, seed=11 + i, light=2, sparks=4)
    # Umfeld: Opfergaben, Nebenschalen
    spots = {1: (), 2: ((0.56, 0.50), (-0.50, -0.56)), 3: ((0.58, 0.56), (-0.56, -0.58), (0.58, -0.58))}[level]
    for i, (x, y) in enumerate(spots):
        k.cyl('bau', 'fels', (x, y, z + 0.13), 0.060, 0.26, verts=6, line='nebensaeule')
        bowl(k, x, y, z + 0.25, 0.115, metal, trim)
        north.fire(k, (x, y, z + 0.30), 0.24, 0.060, seed=5 + i, light=3, sparks=3)
    for i, (x, y) in enumerate(((0.50, -0.30), (0.56, -0.14), (-0.20, -0.58))[:1 + level]):  # Oelkruege
        k.ball('bau', 'mauer', (x, y, z + 0.065), 0.062, scale=(1, 1, 1.1), line='krug%d' % i)
        k.cyl('bau', 'mauer', (x, y, z + 0.145), 0.026, 0.05, r2=0.036, verts=12, line='krug%d' % i)
    for i in range(3):
        north.log(k, (-0.62, -0.30 + 0.085 * i, z + 0.04), (-0.34, -0.38 + 0.085 * i, z + 0.04), 0.034, line='scheit')
