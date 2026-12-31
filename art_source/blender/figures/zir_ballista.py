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
    top = zirael.plinth(k, level)
    if level > 1:  # Zinnen an den Ecken
        q = 0.50 - 0.035 * level
        for x in (-1, 1):
            for y in (-1, 1):
                zirael.merlon(k, x * q, y * q, top, gold=level == 3)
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
    zirael.gun(k, level)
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
