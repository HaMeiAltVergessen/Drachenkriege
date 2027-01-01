"""Wallschuetze, drei Ausbaustufen: ein Stueck der Hohen Mauer aus rotem Stein mit Zinnen, darauf eine grosse Standarmbrust; mit Kupfer beschlagen, zuletzt auf einem Turm mit zwei Bogen."""
import math

import numpy as np

import ash
import azar
import north
import void

FILES = {'buildings/aza_wall_bow': 1, 'buildings/aza_wall_bow_2': 2, 'buildings/aza_wall_bow_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=0.7)


def crossbow(k, level):
    """Standarmbrust am Gelenk lauf, zielt nach +x: doppelt geschwungene Bogenarme, Schiene, schwerer Bolzen."""
    metal = ('eisen', 'kupfer', 'gold')[level - 1]
    k.box('lauf', 'balken2', (0.04, 0, 0), (1.10, 0.14, 0.10), bevel=0.015, line='schiene')
    for y in (-1, 1):
        k.box('lauf', metal, (0.04, y * 0.068, 0.045), (1.06, 0.018, 0.026), bevel=0.004, line='leiste')
    k.box('lauf', 'balken', (0.46, 0, 0.02), (0.14, 0.24, 0.19), bevel=0.02, line='rahmen')
    for x in (0.40, 0.52):
        k.box('lauf', metal, (x, 0, 0.02), (0.022, 0.255, 0.205), bevel=0.006, line='beschlag')
    for i in range(2 if level == 3 else 1):
        z = 0.05 + 0.085 * i
        for y in (-1, 1):
            t = np.linspace(0, 1, 14)
            arm = np.stack([0.50 + 0.10 * np.sin(t * 2.2) - 0.42 * t ** 2 + 0.16 * np.clip(t - 0.8, 0, 1) * 2, y * (0.10 + 0.60 * t), z + 0.02 * np.sin(t * 3)], 1)
            for j in range(13):
                r = 0.040 - 0.022 * t[j]
                void.rod(k, 'lauf', 'balken' if j < 9 else 'knochen', tuple(arm[j]), tuple(arm[j + 1]), r, r - 0.002, line='arm%d%d' % (y, i), verts=8)
            for j in (3, 6):
                k.ring('lauf', 'seil', tuple(arm[j]), 0.034, 0.010, rot=(90, 0, -14 * y * j / 3), line='wicklung')
            void.rod(k, 'lauf', 'seil', tuple(arm[-1]), (-0.30, 0, 0.080 + 0.05 * i), 0.0095, line='sehne%d' % y)
    for i in range(level):
        y = ((0,), (-0.035, 0.035), (0, -0.055, 0.055))[level - 1][i]
        north.spear(k, (-0.30, y, 0.085), (0.76, y, 0.085), r=0.017, blade=0.20, mat=None, joint='lauf')
        if level > 1:
            k.ball('lauf', 'glut', (0.80, y, 0.085), 0.020, line='glut_s')
    k.ring('lauf', metal, (-0.44, -0.10, 0.0), 0.085, 0.013, rot=(90, 0, 0), line='kurbel')
    for a in (0, 60, 120):
        c, s = 0.085 * math.cos(math.radians(a)), 0.085 * math.sin(math.radians(a))
        void.rod(k, 'lauf', metal, (-0.44 - c, -0.10, -s), (-0.44 + c, -0.10, s), 0.008, line='kurbel')


def build(k, level):
    azar.mats(k)
    z = azar.ground(k, level)
    trim = (None, 'kupfer', 'gold')[level - 1]
    high = 0.26 + 0.07 * level
    azar.wall(k, (0.54, -0.60), (0.54, 0.60), z, high, 0.17, trim=trim)
    azar.wall(k, (-0.60, -0.54), (0.44, -0.54), z, high, 0.17, trim=trim)
    azar.tower(k, 0.52, -0.52, z, 0.19, high + 0.14, trim=trim)
    # Plattform
    top = z + (0.34, 0.48, 0.66)[level - 1]
    if level < 3:
        azar.wall(k, (-0.46, -0.20), (0.24, -0.20), z, top - z, 0.12, merlons=False)
        azar.wall(k, (0.22, -0.20), (0.22, 0.44), z, top - z, 0.12, merlons=False)
        k.box('bau', 'mauer2', (-0.11, 0.13, (z + top) / 2), (0.62, 0.62, top - z - 0.02), bevel=0.01, line='kernbau')
        k.box('bau', 'fels', (-0.11, 0.12, top + 0.015), (0.84, 0.80, 0.045), bevel=0.012, line='platte')
    else:
        top = azar.tower(k, -0.10, 0.10, z, 0.44, top - z, sides=12, trim='gold', merlons=True) + 0.005
    k.joint('fuss', 'bau', (-0.10, 0.10, top + 0.02))
    k.cyl('fuss', ('eisen', 'kupfer', 'gold')[level - 1], (0, 0, 0.02), 0.17, 0.045, line='teller')
    for y in (-1, 1):
        void.rod(k, 'fuss', 'balken', (-0.05, y * 0.15, 0.03), (0, y * 0.085, 0.29), 0.036, line='stuetze%d' % y)
    k.joint('lauf', 'fuss', (0, 0, 0.34))
    k.rot('lauf', -6)
    k.joints['lauf'].scale = (0.94 + 0.05 * level,) * 3
    crossbow(k, level)
    # Umfeld
    for i in range(3 + level):  # Bolzen lehnen an der Mauer
        north.spear(k, (-0.50 + 0.07 * i, -0.70, z), (-0.48 + 0.07 * i, -0.64, z + 0.44), r=0.012, blade=0.10, mat=None)
    if level > 1:
        azar.flag(k, -0.54, -0.30, z, 1.25 + 0.20 * level, torn=0.0)
        north.brazier(k, (0.52, -0.52, z + high + 0.19), r=0.070, high=0.12, light=5)
        north.shield(k, (0.02, -0.655, z + 0.20), r=0.12, turn=-90, lean=6, mat='rot')
    if level == 3:
        north.shield(k, (0.655, 0.12, z + 0.24), r=0.13, turn=0, lean=6, mat='rot')
        north.brazier(k, (0.54, 0.52, z + high + 0.12), r=0.065, high=0.12, light=4, seed=5)
        azar.lantern(k, (0.66, -0.20, z + 0.42), 1.0)
