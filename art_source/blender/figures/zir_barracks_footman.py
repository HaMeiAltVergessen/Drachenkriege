"""Kaserne der Fusssoldaten, drei Ausbaustufen: Feldlager, gemauertes Haus, Wachhaus mit Zinnen. Kennzeichen: Rundschilde und Schwerter."""
import math

import void
import zirael

FILES = {'buildings/zir_barracks_footman': 1, 'buildings/zir_barracks_footman_2': 2, 'buildings/zir_barracks_footman_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)


def tent(k, x, y, z, w, d, h):
    """Firstzelt, Eingang nach +x: Plane, Purpurstreifen, offene Klappen, Spannseile."""
    k.box('bau', 'plane', (x, y, z + h / 2), (w, d, h), top=(1, 0.02), bevel=0.01, line='zelt')
    slope = math.degrees(math.atan2(h, d / 2))
    long = math.hypot(h, d / 2)
    for s in (-1, 1):
        for t in (-0.36, 0.36):
            k.box('bau', 'purpur', (x + t * w, y + s * d / 4 * 1.02, z + h / 2 + 0.006), (0.075, long * 0.99, 0.010), rot=(-s * slope, 0, 0), bevel=0, line='streifen')
        void.rod(k, 'bau', 'seil', (x + w / 2, y + s * d * 0.30, z + h * 0.40), (x + w / 2 + 0.12, y + s * (d / 2 + 0.06), z), 0.008, line='seil')
    k.box('bau', 'dunkel', (x + w / 2 + 0.002, y, z + h * 0.34), (0.012, d * 0.46, h * 0.68), top=(1, 0.05), bevel=0, line='eingang')
    for s in (-1, 1):  # zurueckgeschlagene Klappen
        k.box('bau', 'plane', (x + w / 2 + 0.035, y + s * d * 0.215, z + h * 0.30), (0.030, d * 0.13, h * 0.60), rot=(s * 20, 0, s * 25), bevel=0.008, line='klappe%d' % s)
    void.rod(k, 'bau', 'holz', (x - w / 2 - 0.05, y, z + h), (x + w / 2 + 0.09, y, z + h), 0.022, line='firststange')
    k.ball('bau', 'gold', (x + w / 2 + 0.10, y, z + h), 0.032, line='firstknauf')


def build(k, level):
    zirael.mats(k)
    k.joint('bau', 'root', (0, 0, 0))
    z = zirael.ground(k, level)
    if level == 1:
        tent(k, -0.14, 0.12, z, 0.92, 0.86, 0.80)
        zirael.swords(k, 0.36, -0.44, z)
        zirael.shield(k, 0.50, 0.46, z)
        zirael.shield(k, 0.54, 0.24, z, r=0.11, mat='purpur')
        zirael.banner(k, -0.50, -0.52, z, mast=1.10)
    elif level == 2:
        zirael.wall(k, (-0.16, 0.10, z), (0.90, 0.92, 0.62), courses=4)
        zirael.gable(k, (-0.16, 0.10, z + 0.62), (0.90, 0.92, 0.42))
        zirael.door(k, 0.29, 0.10, z, gold=False)
        k.box('bau', 'dunkel', (-0.16, -0.362, z + 0.36), (0.12, 0.02, 0.20), bevel=0, line='fenster')
        k.box('bau', 'purpur', (0.42, 0.10, z + 0.60), (0.32, 0.56, 0.020), rot=(0, 24, 0), bevel=0.004, line='vordach')
        for s in (-1, 1):
            void.rod(k, 'bau', 'holz', (0.55, 0.10 + s * 0.25, z), (0.55, 0.10 + s * 0.25, z + 0.55), 0.018, line='vorpfosten%d' % s)
        zirael.shield(k, 0.36, 0.48, z, r=0.13)
        zirael.swords(k, 0.40, -0.44, z)
        zirael.banner(k, -0.44, -0.52, z, mast=1.42)
    else:
        zirael.wall(k, (-0.10, 0.08, z), (1.00, 1.02, 0.66), courses=4)
        k.box('bau', 'gold', (-0.10, 0.08, z + 0.675), (1.05, 1.07, 0.04), bevel=0.012, line='sims_a')
        zirael.wall(k, (-0.16, 0.12, z + 0.69), (0.80, 0.82, 0.50), courses=3, name='obergeschoss')
        k.box('bau', 'gold', (-0.16, 0.12, z + 1.205), (0.88, 0.90, 0.05), bevel=0.012, line='sims_b')
        for x, y in ((0.22, -0.27), (0.22, 0.50), (-0.54, -0.27), (-0.54, 0.50)):
            zirael.merlon(k, x, y, z + 1.22, gold=True)
        for x, y in ((0.22, 0.115), (-0.16, -0.27)):
            k.box('bau', 'sandstein', (x, y, z + 1.30), (0.17, 0.17, 0.15), top=(0.9, 0.9), bevel=0.02, line='zinne_m')
        zirael.door(k, 0.40, 0.08, z, wide=0.30, high=0.48, gold=True)
        k.joint('wappen', 'bau', (0.27, 0.12, z + 0.95))
        k.cyl('wappen', 'purpur', (0, 0, 0), 0.19, 0.05, rot=(0, 90, 0), verts=28, line='wappen')
        k.ring('wappen', 'gold', (0.02, 0, 0), 0.19, 0.020, rot=(0, 90, 0), line='wappenrand')
        zirael.sun(k, 'wappen', 'gold', 0.034, 0.115)
        for x in (-0.40, 0.08):
            k.box('bau', 'dunkel', (x, -0.432, z + 0.36), (0.10, 0.02, 0.24), bevel=0, line='fenster')
        k.box('bau', 'dunkel', (-0.16, -0.292, z + 0.94), (0.10, 0.02, 0.22), bevel=0, line='fenster')
        for y in (-0.32, 0.48):
            zirael.shield(k, 0.46, y, z, r=0.12)
        zirael.swords(k, 0.52, -0.52, z, count=2, wide=0.20)
        zirael.banner(k, -0.52, 0.12, z + 1.20, mast=0.92, long=0.42)
