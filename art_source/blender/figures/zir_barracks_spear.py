"""Kaserne der Speertraeger, drei Ausbaustufen: Uebungsplatz mit Sonnensegel, Halle, Akademie mit Saeulen. Kennzeichen: Speerstaender, Purpurbahnen."""
import math

import void
import zirael

FILES = {'buildings/zir_barracks_spear': 1, 'buildings/zir_barracks_spear_2': 2, 'buildings/zir_barracks_spear_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)


def dummy(k, x, y, z):
    """Uebungspuppe aus Stroh."""
    void.rod(k, 'bau', 'holz', (x, y, z), (x, y, z + 0.52), 0.024, line='pfahl')
    k.cyl('bau', 'seil', (x, y, z + 0.34), 0.085, 0.26, r2=0.10, line='stroh')
    k.ball('bau', 'seil', (x, y, z + 0.55), 0.070, line='strohkopf')
    void.rod(k, 'bau', 'holz', (x, y - 0.18, z + 0.42), (x, y + 0.18, z + 0.42), 0.020, line='puppenarm')
    k.cyl('bau', 'purpur', (x + 0.09, y, z + 0.35), 0.055, 0.012, rot=(0, 90, 0), line='ziel')


def column(k, x, y, z, high, gold):
    k.box('bau', 'sandstein2', (x, y, z + 0.025), (0.15, 0.15, 0.05), bevel=0.01, line='basis')
    k.cyl('bau', 'sandstein', (x, y, z + high / 2), 0.056, high - 0.08, r2=0.047, verts=12, line='saeule%d%d' % (x * 10, y * 10))
    k.box('bau', 'gold' if gold else 'sandstein2', (x, y, z + high - 0.025), (0.15, 0.15, 0.05), bevel=0.01, line='kapitell')


def build(k, level):
    zirael.mats(k)
    k.joint('bau', 'root', (0, 0, 0))
    z = zirael.ground(k, level)
    if level == 1:
        x0, y0 = -0.14, 0.14
        for x in (-1, 1):
            for y in (-1, 1):
                void.rod(k, 'bau', 'holz', (x0 + x * 0.42, y0 + y * 0.42, z), (x0 + x * 0.42, y0 + y * 0.42, z + 0.72), 0.026, line='stange%d%d' % (x, y))
        k.box('bau', 'purpur', (x0, y0, z + 0.88), (1.02, 1.02, 0.34), top=(0.03, 0.03), bevel=0.006, line='segel')
        for i in range(6):  # Zackensaum
            for x, y, turn in ((x0 + 0.51, y0 - 0.425 + 0.17 * i, 0), (x0 - 0.425 + 0.17 * i, y0 - 0.51, 90)):
                k.box('bau', 'plane' if i % 2 else 'purpur', (x, y, z + 0.67), (0.014, 0.168, 0.11), rot=(0, 0, turn), bottom=(1, 0.1), bevel=0, line='zacke%d' % (i % 2))
        k.ball('bau', 'gold', (x0, y0, z + 1.08), 0.045, line='knauf')
        dummy(k, -0.12, 0.12, z)
        zirael.spears(k, 0.48, -0.36, z, count=4)
        zirael.shield(k, 0.50, 0.46, z, r=0.10, mat='purpur')
    elif level == 2:
        zirael.wall(k, (-0.22, 0.14, z), (0.82, 0.94, 0.70), courses=4)
        zirael.gable(k, (-0.10, 0.14, z + 0.70), (1.06, 0.94, 0.36), mat='purpur')
        zirael.door(k, 0.19, 0.14, z)
        for y in (-0.27, 0.55):
            column(k, 0.36, y, z, 0.70, False)
        k.box('bau', 'purpur', (-0.22, -0.345, z + 0.36), (0.24, 0.016, 0.52), bevel=0.003, line='bahn')
        k.box('bau', 'gold', (-0.22, -0.350, z + 0.12), (0.24, 0.018, 0.03), bevel=0.002, line='bahnsaum')
        zirael.spears(k, 0.54, -0.40, z, count=4, long=0.98)
        dummy(k, -0.46, -0.52, z)
    else:
        for i in range(2):
            k.box('bau', 'sandstein2', (-0.04, 0.04, z + 0.035 + 0.06 * i), (1.20 - 0.10 * i, 1.20 - 0.10 * i, 0.07), bevel=0.012, line='treppe%d' % i)
        z += 0.13
        zirael.wall(k, (-0.16, 0.16, z), (0.72, 0.72, 0.92), courses=5)
        zirael.door(k, 0.20, 0.16, z, wide=0.28, high=0.56, gold=True)
        for y in (-0.42, -0.10, 0.42):
            column(k, 0.42, y, z, 0.92, True)
        for x in (-0.50, -0.04):
            column(k, x, -0.42, z, 0.92, True)
        k.box('bau', 'sandstein', (-0.05, 0.05, z + 0.98), (1.12, 1.12, 0.12), bevel=0.015, line='gebaelk')
        k.box('bau', 'gold', (-0.05, 0.05, z + 1.055), (1.16, 1.16, 0.035), bevel=0.010, line='goldsims')
        zirael.gable(k, (-0.05, 0.05, z + 1.07), (1.02, 1.04, 0.34), mat='purpur')
        k.joint('giebelsonne', 'bau', (0.47, 0.05, z + 1.18))
        zirael.sun(k, 'giebelsonne', 'gold', 0.01, 0.115, rays=8)
        for x in (-0.27,):
            k.box('bau', 'purpur', (x, -0.425, z + 0.56), (0.24, 0.016, 0.66), bevel=0.003, line='bahn')
            k.box('bau', 'gold', (x, -0.430, z + 0.24), (0.24, 0.018, 0.03), bevel=0.002, line='bahnsaum')
            k.joint('bahnsonne', 'bau', (x, -0.43, z + 0.60))
            k.rot('bahnsonne', 0, twist=-90)
            zirael.sun(k, 'bahnsonne', 'gold', 0.008, 0.075, rays=8)
        zirael.spears(k, 0.60, -0.46, z - 0.13, count=3, long=0.98, wide=0.28)
        zirael.shield(k, 0.56, 0.24, z - 0.10, r=0.11, mat='purpur')
