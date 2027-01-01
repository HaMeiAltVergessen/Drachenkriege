"""Lager der Eisbeisser, drei Ausbaustufen: Zelte aus hellem Fell und Leder ueber Rippen, Speere im Schnee, Trophaeen, Eis."""
import math

import numpy as np

import north
import void

FILES = {'buildings/gol_barracks_cliff': 1, 'buildings/gol_barracks_cliff_2': 2, 'buildings/gol_barracks_cliff_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=0.7)


def trophy(k, x, y, z, high=0.80):
    """Mal aus Speer und Tierschaedel mit hellen Tuechern."""
    north.log(k, (x, y, z), (x, y, z + high), 0.026, line='mal')
    north.skull(k, (x, y, z + high), 0.075, turn=-45, horns=0.20)
    north.rope(k, (x, y, z + high - 0.13), 0.032)
    north.fringe(k, (x - 0.045, y - 0.03, z + high - 0.13), (x + 0.045, y - 0.03, z + high - 0.13), 0.24, count=6, mat='hell', r=0.015)


def crag(k, x, y, z, high, seed):
    """Klippe aus Eis und Fels."""
    rng = np.random.default_rng(seed)
    for i in range(6):
        a, d = rng.uniform(0, 6.28), rng.uniform(0.0, 0.11)
        h = high * rng.uniform(0.45, 1.0) * (1 - d * 3)
        k.box('bau', 'eis' if i % 3 else 'fels', (x + d * math.cos(a), y + d * math.sin(a), z + h / 2 - 0.02), (0.13, 0.12, h), rot=(rng.uniform(-9, 9), rng.uniform(-9, 9), rng.uniform(0, 90)), top=(0.35, 0.3), bevel=0.008, line='klippe%d' % i)


def build(k, level):
    north.mats(k)
    k.glow('glut', '#ff8a2a', 1.8)
    k.joint('bau', 'root', (0, 0, 0))
    z = north.ground(k, level)
    if level == 1:
        north.tent(k, -0.10, 0.10, z, 0.44, 0.88)
        north.rack(k, 0.50, 0.30, z, count=3)
        trophy(k, 0.40, -0.50, z, 0.62)
    elif level == 2:
        north.tent(k, -0.22, 0.24, z, 0.43, 1.02, seed=3)
        north.tent(k, 0.34, 0.40, z, 0.25, 0.62, seed=8, mats=('leder_h', 'fell_h'))
        north.rack(k, -0.26, -0.50, z, count=4, along='x', long=0.86)
        trophy(k, 0.56, -0.44, z, 0.76)
        crag(k, -0.56, -0.20, z, 0.46, 3)
    else:
        crag(k, -0.50, 0.46, z, 1.05, 4)
        crag(k, -0.60, 0.05, z, 0.72, 6)
        k.box('bau', 'fels', (-0.14, 0.20, z + 0.09), (0.98, 0.92, 0.20), top=(0.94, 0.94), bevel=0.04, line='absatz')
        k.box('bau', 'schnee', (-0.14, 0.20, z + 0.193), (0.90, 0.84, 0.022), bevel=0.010, line='absatzschnee')
        north.icicles(k, (0.32, -0.20, z + 0.17), (0.32, 0.58, z + 0.17), 8, 0.10)
        north.icicles(k, (-0.56, -0.23, z + 0.17), (0.28, -0.23, z + 0.17), 8, 0.10)
        q = z + 0.20
        north.tent(k, -0.16, 0.22, q, 0.42, 1.08, seed=3)
        for s in (-1, 1):  # Tor aus Rippen
            c = np.array([0.23, -0.17, q - 0.18]) + np.array([0.7071, 0.7071, 0]) * s * 0.20
            north.rib(k, [c, c + [0.05 + 0.03 * s, -0.05 + 0.03 * s, 0.30], c + [0.03 - 0.03 * s, -0.03 - 0.03 * s, 0.58], np.array([0.27, -0.21, q + 0.58])], r=0.034, line='tor%d' % s)
        north.skull(k, (0.28, -0.22, q + 0.56), 0.080, turn=-45, horns=0.22)
        north.tent(k, 0.52, 0.52, z, 0.19, 0.50, seed=8, mats=('leder_h', 'fell_h'))
        north.rack(k, -0.32, -0.52, z, count=5, along='x', long=0.92)
        trophy(k, 0.60, -0.10, z, 0.72)
        north.brazier(k, (0.50, -0.54, z), r=0.085, high=0.20, light=6)
    if level < 3:
        for i in range(4 + level):  # kleines Feuer
            a = 2 * math.pi * i / (4 + level)
            north.blob(k, 'fels', (0.20 + 0.10 * math.cos(a), -0.42 + 0.10 * math.sin(a), z + 0.02), (0.04, 0.04, 0.035), seed=i, line='feuerkreis')
        for a in (0, 60, 120):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            north.log(k, (0.20 - 0.08 * c, -0.42 - 0.08 * s, z + 0.03), (0.20 + 0.08 * c, -0.42 + 0.08 * s, z + 0.05), 0.017, line='scheit')
        north.fire(k, (0.20, -0.42, z + 0.04), 0.20 + 0.03 * level, 0.055, light=5, sparks=5)
    for x, y in ((0.02, -0.60), (0.63, 0.12)):  # Speere im Schnee
        north.spear(k, (x, y, z - 0.02), (x + 0.05, y - 0.03, z + 0.56))
