"""Regiment in Ungnade, drei Ausbaustufen: kleines Torhaus aus rotem Stein mit abgerissenem Banner, Schilde und Speere; das Regiment richtet sich wieder auf, zuletzt mit Gold und neuer Fahne."""
import math

import numpy as np

import ash
import azar
import north
import void

FILES = {'buildings/aza_barracks_regiment': 1, 'buildings/aza_barracks_regiment_2': 2, 'buildings/aza_barracks_regiment_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=0.7)


def gate(k, x, y0, y1, z, level, metal):
    """Spitzbogentor in der Vorderseite (x): dunkle Oeffnung, Rahmen aus Basalt, Gitter."""
    w, h = (y1 - y0) / 2, 0.40 + 0.05 * level
    c = (y0 + y1) / 2
    t = np.linspace(0, 1, 9)
    arch = [(c - w, z), (c - w, z + h * 0.55)] + [(c - w * (1 - q), z + h * (0.55 + 0.45 * math.sin(q * math.pi / 2) ** 0.8)) for q in t[1:]] + [(c + w * q, z + h * (0.55 + 0.45 * math.cos(q * math.pi / 2) ** 0.8)) for q in t[1:]] + [(c + w, z)]
    ash.slab(k, 'bau', 'hoehle', arch, x + 0.006, 0.02, bevel=0, line='oeffnung')
    for a, b in zip(arch[:-1], arch[1:]):
        void.rod(k, 'bau', 'fels', (x + 0.012, *a), (x + 0.012, *b), 0.030, line='torrahmen', verts=7)
    for i in range(5):  # halb hochgezogenes Fallgitter
        y = c - w * 0.72 + w * 0.36 * i
        top = z + h * (0.96 - 0.55 * (abs(y - c) / w) ** 2)
        void.rod(k, 'bau', 'eisen', (x + 0.020, y, top), (x + 0.020, y, z + h * 0.50), 0.011, line='gitter')
        void.rod(k, 'bau', 'eisen', (x + 0.020, y, z + h * 0.50), (x + 0.020, y, z + h * 0.42), 0.011, 0.001, line='gitter')
    void.rod(k, 'bau', 'eisen', (x + 0.022, c - w * 0.9, z + h * 0.60), (x + 0.022, c + w * 0.9, z + h * 0.60), 0.010, line='gitter')
    k.box('bau', metal, (x + 0.022, c, z + h * 1.02), (0.030, 0.080, 0.085), bevel=0.010, line='schlussstein')


def build(k, level):
    azar.mats(k)
    z = azar.ground(k, level)
    metal = ('eisen', 'kupfer', 'gold')[level - 1]
    trim = None if level == 1 else metal
    high = 0.56 + 0.10 * level
    x1 = 0.30
    # Torhaus: Koerper mit zwei sichtbaren Mauern
    k.box('bau', 'mauer2', (-0.14, 0.06, z + high / 2), (0.78, 0.80, high), bevel=0.01, line='kernbau')
    azar.wall(k, (x1, -0.38), (x1, 0.50), z, high, 0.10, trim=trim, merlons=level > 1)
    azar.wall(k, (-0.56, -0.38), (x1, -0.38), z, high, 0.10, trim=trim, merlons=level > 1)
    k.box('bau', 'fels', (-0.13, 0.06, z + high + 0.012), (0.84, 0.86, 0.035), bevel=0.01, line='dachplatte')
    if level == 1:  # halb zerfallene Zinnen
        for i, (x, y, h) in enumerate(((0.30, -0.36, 0.13), (0.30, -0.12, 0.07), (0.30, 0.28, 0.12), (-0.05, -0.38, 0.11), (-0.44, -0.38, 0.06))):
            k.box('bau', 'mauer' if i % 2 else 'mauer2', (x, y, z + high + h / 2), (0.12, 0.13, h), rot=(0, 0, 4 * i), bevel=0.016, line='zinne%d' % i)
        for i, (x, y) in enumerate(((0.52, 0.40), (0.60, 0.50), (0.50, 0.55))):
            k.box('bau', 'mauer', (x, y, z + 0.04), (0.11, 0.09, 0.08), rot=(8 * i, 10, 30 * i), bevel=0.014, line='truemmer%d' % i)
    gate(k, x1 + 0.055, -0.10, 0.30, z, level, metal)
    for i, x in enumerate((-0.38, -0.05)):  # Schiessscharten an der Seite
        k.box('bau', 'hoehle', (x, -0.436, z + high * 0.64), (0.040, 0.012, 0.17), bevel=0, line='scharte')
        k.box('bau', 'fels', (x, -0.438, z + high * 0.50), (0.10, 0.030, 0.030), bevel=0.006, line='bank')
    if level == 3:  # zwei Ecktuerme
        for x, y in ((0.30, -0.40), (0.30, 0.52)):
            azar.tower(k, x, y, z, 0.145, high + 0.16, sides=8, trim='gold')
        north.brazier(k, (0.30, -0.40, z + high + 0.20), r=0.060, high=0.10, light=5)
        north.brazier(k, (0.30, 0.52, z + high + 0.20), r=0.060, high=0.10, light=4, seed=6)
    # Banner: abgerissen, spaeter neu
    azar.flag(k, -0.18, 0.02, z + high, 0.74 + 0.12 * level, torn=(1.0, 0.45, 0.0)[level - 1])
    if level > 1:
        north.hide(k, [(-0.34, -0.450, z + high * 0.92), (-0.10, -0.450, z + high * 0.92), (-0.11, -0.450, z + high * 0.34), (-0.33, -0.450, z + high * (0.44 if level == 2 else 0.34))], 'rot', 'behang', rag=0.35 if level == 2 else 0.06, thick=0.012)
    # Schilde und Speere
    spots = [((0.62, 0.10, z + 0.14), 0), ((-0.30, -0.66, z + 0.14), -90), ((0.64, -0.16, z + 0.14), -8), ((-0.52, -0.66, z + 0.14), -84), ((0.05, -0.66, z + 0.14), -96)][:1 + 2 * level if level < 3 else 5]
    for at, turn in spots[1 if level > 1 else 0:]:
        north.shield(k, at, r=0.125, turn=turn, lean=14, mat='rot' if level > 1 else 'leder')
    north.rack(k, 0.50, -0.60, z, count=2 + level, long=0.74, mat=None, along='x') if level < 3 else north.rack(k, 0.34, -0.63, z, count=5, long=0.80, mat='rot', along='x')
    for i, (x, y) in enumerate(((0.58, 0.58), (0.46, 0.62))):
        k.cyl('bau', 'balken', (x, y, z + 0.09), 0.066, 0.18, verts=14, line='fass%d' % i)
        for h in (0.04, 0.14):
            k.ring('bau', metal, (x, y, z + h), 0.068, 0.007, line='fassreif')
    if level == 2:
        north.brazier(k, (0.60, -0.34, z), r=0.065, high=0.24, light=4)
    if level > 1:
        for y in (-0.18, 0.38):
            azar.lantern(k, (x1 + 0.085, y, z + high * 0.80), 1.1)
