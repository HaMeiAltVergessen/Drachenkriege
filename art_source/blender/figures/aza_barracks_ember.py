"""Lager der Glutklingen, drei Ausbaustufen: Stoffdach ueber einer Schmiede, Esse mit Glut, Amboss, gluehende Klingen im Staender."""
import math

import numpy as np

import ash
import azar
import north
import void

FILES = {'buildings/aza_barracks_ember': 1, 'buildings/aza_barracks_ember_2': 2, 'buildings/aza_barracks_ember_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut', 'heiss'), halo=0.9)


def katana(k, a, b, mat='heiss'):
    """Klinge von a (Griff) nach b (Spitze), leicht gebogen."""
    a, b = np.array(a, float), np.array(b, float)
    t = np.linspace(0, 1, 9)[:, None]
    side = np.array([0.0, 0.0, 1.0]) if abs((b - a)[2]) < 0.2 else np.array([0.35, -0.35, 0.0])
    p = a + (b - a) * (0.26 + 0.74 * t) + side * 0.07 * (t * (1 - t))
    for i in range(8):
        void.rod(k, 'bau', mat, tuple(p[i]), tuple(p[i + 1]), 0.0135, 0.0135 if i < 7 else 0.002, line='heiss', verts=6)
    void.rod(k, 'bau', 'schwarz', tuple(a), tuple(a + (b - a) * 0.24), 0.0155, line='griff', verts=8)
    k.ball('bau', 'gold', tuple(a + (b - a) * 0.25), 0.024, scale=(1, 1, 0.6), line='stichblatt')


def build(k, level):
    azar.mats(k)
    k.glow('heiss', '#ff8a30', 2.1)
    z = azar.ground(k, level)
    metal = ('eisen', 'kupfer', 'gold')[level - 1]
    k.box('bau', 'fels', (-0.10, 0.08, z + 0.02), (1.06, 1.06, 0.05), bevel=0.012, line='boden')
    z += 0.045
    # Rueckwaende aus rotem Stein
    hw = 0.34 + 0.08 * level
    azar.wall(k, (-0.56, 0.56), (0.40, 0.56), z, hw, 0.12, merlons=level == 3, trim=metal if level > 1 else None)
    azar.wall(k, (-0.56, -0.44), (-0.56, 0.50), z, hw, 0.12, merlons=level == 3, trim=metal if level > 1 else None)
    # Dach: Pfosten, zwei Stoffbahnen
    lo, hi = z + 0.66 + 0.05 * level, z + 0.94 + 0.09 * level
    posts = ((0.40, -0.44), (0.40, 0.54), (-0.54, -0.44), (-0.54, 0.54))
    for i, (x, y) in enumerate(posts):
        north.log(k, (x, y, z), (x, y, lo), 0.030, line='pfosten%d' % i)
        k.ring('bau', metal, (x, y, lo - 0.05), 0.034, 0.010, line='pfostenring')
    for y in (-0.47, 0.57):
        void.rod(k, 'bau', 'balken2', (-0.07, y, lo), (-0.07, y, hi), 0.020, line='giebel')
        for x in (-0.54, 0.40):
            void.rod(k, 'bau', 'balken2', (x, y, lo), (-0.07, y, hi), 0.018, line='sparren')
    void.rod(k, 'bau', 'balken', (-0.07, -0.56, hi), (-0.07, 0.64, hi), 0.026, line='first')
    main, side = ('tuch', 'rot', 'rot')[level - 1], ('tuch', 'rot', 'rot')[level - 1]
    st = () if level == 1 else (0.06, 0.94) if level == 2 else (0.06, 0.28, 0.50, 0.72, 0.94)
    azar.cloth(k, [(-0.05, -0.55, hi + 0.02), (-0.05, 0.63, hi + 0.02), (0.50, 0.63, lo - 0.05), (0.50, -0.55, lo - 0.05)], main, 'dach_v', stripes=st, sag=0.05)
    azar.cloth(k, [(-0.09, 0.63, hi + 0.02), (-0.09, -0.55, hi + 0.02), (-0.64, -0.55, lo - 0.05), (-0.64, 0.63, lo - 0.05)], side, 'dach_h', stripes=(), sag=0.05, seed=3)
    for i in range(12):  # Fransen
        y = -0.53 + 1.14 * i / 11
        void.rod(k, 'bau', 'ocker' if i % 2 else 'rot', (0.50, y, lo - 0.05), (0.515, y, lo - 0.13), 0.017, 0.008, line='franse%d' % (i % 2))
    # Esse an der Rueckwand
    k.box('bau', 'mauer2', (-0.28, 0.30, z + 0.16), (0.44, 0.36, 0.32), bevel=0.014, line='esse')
    k.box('bau', metal, (-0.28, 0.30, z + 0.325), (0.47, 0.39, 0.028), bevel=0.006, line='essenrand')
    k.ball('bau', 'glut', (-0.28, 0.30, z + 0.33), 0.19, scale=(1, 0.8, 0.30), line='glut_e')
    k.box('bau', 'glut', (-0.055, 0.30, z + 0.14), (0.014, 0.18, 0.13), bevel=0.01, line='glut_t')
    north.fire(k, (-0.28, 0.30, z + 0.34), 0.26 + 0.05 * level, 0.085, light=12 + 3 * level, sparks=7)
    # Amboss mit Klinge
    k.cyl('bau', 'balken', (0.18, -0.16, z + 0.085), 0.095, 0.17, verts=14, line='klotz')
    k.box('bau', 'eisen', (0.18, -0.16, z + 0.195), (0.10, 0.13, 0.05), bevel=0.008, line='amboss')
    k.box('bau', 'eisen', (0.18, -0.16, z + 0.245), (0.13, 0.28, 0.060), bevel=0.012, line='amboss_o')
    void.rod(k, 'bau', 'eisen', (0.18, -0.29, z + 0.248), (0.18, -0.42, z + 0.262), 0.034, 0.004, line='horn')
    katana(k, (0.28, -0.44, z + 0.300), (0.06, 0.20, z + 0.292))
    # Klingenstaender vorn
    n = 2 + 2 * level
    x0, y0 = 0.60, -0.34
    for s in (-1, 1):
        north.log(k, (x0, y0 + 0.28 + s * (0.06 * n + 0.03), z - 0.03), (x0, y0 + 0.28 + s * (0.06 * n + 0.03), z + 0.40), 0.020, line='staender')
    for h in (0.14, 0.34):
        void.rod(k, 'bau', metal if level > 1 else 'balken2', (x0, y0 + 0.28 - 0.06 * n - 0.05, z + h), (x0, y0 + 0.28 + 0.06 * n + 0.05, z + h), 0.016, line='querstab')
    for i in range(n):
        y = y0 + 0.28 + 0.115 * (i - (n - 1) / 2)
        katana(k, (x0 + 0.035, y, z + 0.02), (x0 + 0.005, y, z + 0.60))
    # Loeschtrog, Kohle
    k.box('bau', 'balken2', (-0.24, -0.62, z + 0.05), (0.32, 0.15, 0.13), bevel=0.012, line='trog')
    k.box('bau', 'hell', (-0.24, -0.62, z + 0.112), (0.28, 0.115, 0.012), bevel=0, line='wasser')
    for i in range(7):
        north.blob(k, 'schwarz', (0.10 + 0.055 * (i % 3), -0.63 + 0.05 * (i // 3), z + 0.02 + 0.03 * (i > 4)), (0.040, 0.036, 0.034), seed=i, rough=0.25, line='kohle%d' % (i % 3))
    if level > 1:
        azar.flag(k, -0.62, -0.58, z - 0.03, 1.25 + 0.18 * level, mat='ocker' if level == 2 else 'rot')
        for y in (-0.40, 0.48):
            azar.lantern(k, (0.50, y, lo - 0.06), 1.15)
    if level == 3:
        north.brazier(k, (0.58, -0.62, z), r=0.070, high=0.26, light=4, seed=7)
        north.brazier(k, (0.58, 0.62, z), r=0.070, high=0.26, light=4, seed=8)
        k.ball('bau', 'gold', (-0.07, -0.58, hi), 0.050, line='firstknauf')
        k.ball('bau', 'gold', (-0.07, 0.66, hi), 0.050, line='firstknauf')
