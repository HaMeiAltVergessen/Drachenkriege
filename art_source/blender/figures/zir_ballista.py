"""Balliste, drei Ausbaustufen: Sockel, dann Steinplattform mit Schutzwand, dann Turm mit Goldbeschlag und Banner."""
import math

import ash
import void
import zirael

FILES = {'buildings/zir_ballista': 1, 'buildings/zir_ballista_2': 2, 'buildings/zir_ballista_3': 3}
SETUP = dict(size=(512, 640), foot=136, yaw=45.0)


def build(k, level):
    zirael.mats(k)
    k.joint('bau', 'root', (0, 0, 0))
    # Unterbau
    k.box('bau', 'sandstein2', (0, 0, 0.06), (1.42, 1.42, 0.12), bevel=0.03, line='stufe')
    top = 0.12
    for i in range(level):
        w, high = 1.24 - 0.08 * i, 0.20 + 0.03 * (level - 1)
        k.box('bau', 'sandstein', (0, 0, top + high / 2), (w, w, high), top=(0.96, 0.96), bevel=0.025, line='block%d' % i)
        for a in (-1, 1):  # sichtbare Fugen
            for j in range(1, 4):
                k.box('bau', 'sandstein2', (w / 2 - 0.004, -w / 2 + w * j / 4, top + high / 2), (0.022, 0.014, high * 0.9), bevel=0, line='fuge')
                k.box('bau', 'sandstein2', (-w / 2 + w * j / 4, -w / 2 + 0.004, top + high / 2), (0.014, 0.022, high * 0.9), bevel=0, line='fuge')
        top += high
        if level > 1:
            k.box('bau', 'gold' if level == 3 else 'sandstein2', (0, 0, top + 0.012), (w * 1.02, w * 1.02, 0.035), bevel=0.012, line='sims%d' % i)
            top += 0.03
    k.box('bau', 'sandstein', (0, 0, top + 0.012), (w * 0.93, w * 0.93, 0.03), bevel=0.012, line='boden')
    top += 0.025
    if level > 1:  # Zinnen an den Ecken
        q = 0.50 - 0.035 * level
        for x in (-1, 1):
            for y in (-1, 1):
                k.box('bau', 'sandstein', (x * q, y * q, top + 0.09), (0.17, 0.17, 0.16), top=(0.9, 0.9), bevel=0.02, line='zinne%d%d' % (x, y))
                if level == 3:
                    k.cyl('bau', 'gold', (x * q, y * q, top + 0.24), 0.085, 0.13, r2=0.005, verts=8, line='spitze%d%d' % (x, y))
    # Geschuetz: Drehfuss, Lauf, Bogenarme, Sehne, Bolzen
    size = 1.0 + 0.08 * (level - 1)
    k.joint('fuss', 'bau', (0, 0, top))
    k.cyl('fuss', 'eisen', (0, 0, 0.03), 0.20, 0.06, line='teller')
    for y in (-1, 1):
        void.rod(k, 'fuss', 'holz', (-0.05, y * 0.17, 0.04), (0.0, y * 0.09, 0.44 * size), 0.042, line='stuetze%d' % y)
        void.rod(k, 'fuss', 'holz', (0.26, y * 0.14, 0.04), (0.02, y * 0.09, 0.40 * size), 0.034, line='strebe%d' % y)
    k.joint('lauf', 'fuss', (0, 0, 0.48 * size))
    k.rot('lauf', -7)
    k.joints['lauf'].scale = (size,) * 3
    k.box('lauf', 'holz', (0.06, 0, 0.0), (1.30, 0.13, 0.11), bevel=0.02, line='schiene')
    k.box('lauf', 'eisen', (0.06, 0, 0.06), (1.26, 0.045, 0.02), bevel=0.004, line='rille')
    k.box('lauf', 'holz', (0.46, 0, 0.03), (0.15, 0.58, 0.24), bevel=0.025, line='rahmen')
    for y in (-1, 1):
        k.cyl('lauf', 'seil', (0.46, y * 0.205, 0.04), 0.062, 0.31, verts=12, line='spanner%d' % y)
        k.cyl('lauf', 'gold' if level > 1 else 'eisen', (0.46, y * 0.205, 0.20), 0.072, 0.04, line='kappe%d' % y)
        for pair in range(2 if level == 3 else 1):
            z = 0.05 + 0.11 * pair
            arm = [(0.47, y * 0.22, z), (0.42, y * 0.46, z), (0.24, y * 0.68, z)]
            ash.wulst(k, 'lauf', 'holz', arm, 0.036, line='arm%d%d' % (y, pair))
            k.ball('lauf', 'eisen', arm[-1], 0.046, line='armkopf%d%d' % (y, pair))
            void.rod(k, 'lauf', 'seil', arm[-1], (-0.32, 0, 0.09 + 0.05 * pair), 0.011, line='sehne%d%d' % (y, pair))
    void.rod(k, 'lauf', 'holz', (-0.32, 0, 0.095), (0.80, 0, 0.095), 0.022, line='bolzen')
    k.cyl('lauf', 'eisen', (0.90, 0, 0.095), 0.055, 0.20, rot=(0, 90, 0), r2=0.002, verts=6, line='bolzenspitze')
    for r in (0, 120, 240):
        a = math.radians(r)
        k.box('lauf', 'purpur', (-0.24, 0.04 * math.sin(a), 0.095 + 0.04 * math.cos(a)), (0.16, 0.012, 0.07), rot=(r, 0, 0), bevel=0, line='feder%d' % r)
    k.ring('lauf', 'eisen', (-0.50, -0.11, 0.0), 0.10, 0.014, rot=(90, 0, 0), line='kurbel')
    k.ring('lauf', 'eisen', (-0.50, 0.11, 0.0), 0.10, 0.014, rot=(90, 0, 0), line='kurbel')
    if level > 1:  # Schutzwand mit Sonne vor dem Rahmen
        k.joint('wand', 'lauf', (0.57, 0, -0.03))
        for y in (-1, 1):
            k.box('wand', 'holz', (0, y * 0.20, 0.02), (0.035, 0.24, 0.34), rot=(0, -8, 0), bevel=0.01, line='wand%d' % y)
            k.box('wand', 'eisen', (0.02, y * 0.20, 0.13), (0.02, 0.25, 0.03), rot=(0, -8, 0), bevel=0.004, line='beschlag%d' % y)
    if level == 3:  # Banner hinten, Sonne an der Front
        k.joint('sonne', 'bau', (0.0, 0, 0.26))
        zirael.sun(k, 'sonne', 'gold', 0.635, 0.11)
        void.rod(k, 'bau', 'holz', (-0.50, 0.34, top), (-0.50, 0.34, top + 1.05), 0.024, line='mast')
        k.ball('bau', 'gold', (-0.50, 0.34, top + 1.10), 0.045, line='knauf')
        ash.plate(k, 'bau', 'purpur', [(top + 0.52, 0.9, 0.9), (top + 0.76, 0.88, 0.88), (top + 0.98, 0.9, 0.9)], arc=(-23, 4), loc=(-1.40, 0.34, 0), line='banner', thick=0.014, trim='gold', trim_r=0.010)
