"""Pfahlwall, drei Ausbaustufen: angespitzte Pfaehle, dahinter eine Speerschleuder aus Holz, Knochen und Leder; mit Eisen beschlagen, zuletzt auf einem Turm."""
import math

import numpy as np

import ash
import north
import void

FILES = {'buildings/gol_stake_wall': 1, 'buildings/gol_stake_wall_2': 2, 'buildings/gol_stake_wall_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=0.7)


def thrower(k, level):
    """Speerschleuder am Gelenk lauf, zielt nach +x: Bogenarme aus Walrippen, Lederkoecher, schwerer Speer."""
    k.box('lauf', 'balken2', (0.04, 0, 0), (1.16, 0.13, 0.10), bevel=0.015, line='schiene')
    k.box('lauf', 'balken', (0.42, 0, 0.02), (0.15, 0.50, 0.20), bevel=0.02, line='rahmen')
    for y in (-1, 1):
        k.cyl('lauf', 'seil', (0.42, y * 0.18, 0.03), 0.060, 0.26, verts=12, line='spanner%d' % y)
        for z in (-0.11, 0.17):
            k.cyl('lauf', 'eisen', (0.42, y * 0.18, z), 0.068, 0.035, line='kappe%d' % y)
        for i in range(2 if level == 3 else 1):
            z = 0.04 + 0.10 * i
            arm = [(0.43, y * 0.20, z), (0.45, y * 0.40, z + 0.03), (0.22, y * 0.66, z + 0.02)]
            ash.wulst(k, 'lauf', 'knochen', arm, 0.034, line='arm%d%d' % (y, i))
            void.rod(k, 'lauf', 'seil', arm[-1], (-0.34, 0, 0.085 + 0.04 * i), 0.0105, line='sehne%d' % y)
            north.fringe(k, (0.44, y * 0.30, z), (0.40, y * 0.46, z), 0.10, count=6, joint='lauf', seed=3)
    for i in range(3 if level == 3 else 1):
        y = (0, -0.075, 0.075)[i]
        north.spear(k, (-0.34, y, 0.095), (0.80, y, 0.095), r=0.019, blade=0.26, mat='hell', joint='lauf')
    north.hide(k, [(-0.42, -0.085, 0.045), (-0.10, -0.085, 0.045), (-0.10, -0.115, -0.17), (-0.42, -0.115, -0.17)], 'leder', 'schuerze', rag=0.2, joint='lauf', thick=0.014)
    k.ring('lauf', 'eisen', (-0.46, -0.10, 0.0), 0.095, 0.013, rot=(90, 0, 0), line='kurbel')


def build(k, level):
    north.mats(k)
    k.glow('glut', '#ff8a2a', 1.6)
    k.joint('bau', 'root', (0, 0, 0))
    z = north.ground(k, level)
    rng = np.random.default_rng(5)
    high = 0.52 + 0.06 * level
    lines = [((0.55, -0.54), (0.55, 0.56)), ((-0.56, -0.55), (0.50, -0.55))]
    for n, (a, b) in enumerate(lines):  # Palisade an beiden sichtbaren Seiten, die Front niedriger
        a, b = np.array(a), np.array(b)
        count, out = 11, np.array([0.10, 0.0]) if n == 0 else np.array([0.0, -0.08])
        for i in range(count):
            p = a + (b - a) * i / (count - 1)
            t = high * rng.uniform(0.86, 1.08) * (0.80 if n == 0 else 0.92)
            north.stake(k, (p[0], p[1], z - 0.05), (p[0] + out[0], p[1] + out[1], z + t), rng.uniform(0.043, 0.054), 'balken' if i % 2 else 'balken2', line='pfahl%d%d' % (n, i % 3))
        for h in (0.16, 0.36):
            q = out * h / high + (np.array([0.050, 0]) if n == 0 else np.array([0, -0.050]))
            north.log(k, (*(a + q), z + h), (*(b + q), z + h), 0.024, 'eisen' if level > 1 and h > 0.3 else 'balken', line='riegel%d' % n)
    for i in range(3 + 2 * level):  # Spitzen schraeg nach aussen
        y = -0.50 + 1.02 * i / (2 + 2 * level)
        north.stake(k, (0.56, y, z - 0.02), (0.83, y + rng.uniform(-0.04, 0.04), z + 0.30), 0.034, 'balken2', line='sporn%d' % (i % 2))
    north.hide(k, [(-0.50, -0.655, z + 0.42), (-0.06, -0.655, z + 0.42), (-0.08, -0.675, z + 0.08), (-0.48, -0.675, z + 0.08)], 'fell', 'haut_w', rag=0.18, seed=3)
    north.fringe(k, (-0.49, -0.675, z + 0.11), (-0.09, -0.675, z + 0.11), 0.07, count=16)
    north.skull(k, (0.655, -0.56, z + high * 0.86), 0.062, turn=-40, horns=0.13)
    if level > 1:
        north.skull(k, (0.13, -0.645, z + high * 0.92), 0.050, turn=-80)
        north.shield(k, (0.24, -0.655, z + 0.27), r=0.125, turn=-90, lean=6)
    # Turm aus Balken, je Stufe hoeher
    top = z + (0.30, 0.44, 0.66)[level - 1]
    for x in (-1, 1):
        for y in (-1, 1):
            north.log(k, (-0.10 + x * 0.34, 0.06 + y * 0.32, z), (-0.10 + x * 0.29, 0.06 + y * 0.27, top + (0.20 if level > 1 else 0)), 0.042, line='turm%d%d' % (x, y))
    for s in (-1, 1):
        north.log(k, (-0.10 + s * 0.30, -0.24, z + 0.02), (-0.10 - s * 0.30, -0.24, top - 0.04), 0.026, 'balken2', line='kreuz%d' % s)
    for i in range(7):
        k.box('bau', 'balken2' if i % 2 else 'balken', (-0.10, -0.24 + 0.10 * i, top), (0.80, 0.094, 0.042), bevel=0.006, line='bohle%d' % (i % 2))
    north.icicles(k, (-0.48, -0.29, top - 0.02), (0.28, -0.29, top - 0.02), 9, 0.10)
    k.joint('fuss', 'bau', (-0.10, 0.06, top + 0.02))
    k.cyl('fuss', 'eisen', (0, 0, 0.02), 0.17, 0.045, line='teller')
    for y in (-1, 1):
        void.rod(k, 'fuss', 'balken', (-0.05, y * 0.15, 0.03), (0, y * 0.085, 0.27), 0.036, line='stuetze%d' % y)
    k.joint('lauf', 'fuss', (0, 0, 0.32))
    k.rot('lauf', -6)
    k.joints['lauf'].scale = (0.92 + 0.06 * level,) * 3
    thrower(k, level)
    if level == 3:
        north.banner(k, -0.52, -0.05, z, 1.55)
        north.brazier(k, (0.40, 0.50, z + 0.36), r=0.07, high=0.18, light=5)
        north.log(k, (0.40, 0.50, z), (0.40, 0.50, z + 0.36), 0.05, line='saeule')
        for y in (-0.45, 0.45):
            k.box('bau', 'eisen', (0.62, y, z + 0.30), (0.02, 0.10, 0.36), rot=(0, 9, 0), bevel=0.004, line='beschlag')
