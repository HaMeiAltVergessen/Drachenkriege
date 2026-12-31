"""Ballista als Einheit: fahrbares Geschuetz auf zwei Raedern, ein Mann schiebt an den Holmen, einer traegt die Bolzen."""
import math

import numpy as np

import crew
import grasp
import person
import soldier
import surface
import void
import zirael
from person import P

FILES = {'units/enemies/zir_ballista': 0}
SETUP = dict(ppm=150.0)
PORTRAIT = (0.35, -0.10, 1.05, 1.60)
PAINT = surface.brush(fine=('strahl', 'sonnenring', 'niete', 'sehne', 'speiche'), quiet=('strahl', 'sonnenring', 'niete'))


def wheel(k, y, r=0.44):
    k.joint('rad%d' % y, 'root', (0.10, y * 0.46, r))
    j = 'rad%d' % y
    k.ring(j, 'holz', (0, 0, 0), r - 0.045, 0.040, rot=(90, 0, 0), line='felge%d' % y)
    k.ring(j, 'eisen', (0, 0, 0), r - 0.012, 0.016, rot=(90, 0, 0), line='reifen%d' % y)
    k.cyl(j, 'holz', (0, 0, 0), 0.075, 0.17, rot=(90, 0, 0), line='nabe%d' % y)
    k.cyl(j, 'gold', (0, y * 0.09, 0), 0.050, 0.03, rot=(90, 0, 0), line='nabenkappe%d' % y)
    for i in range(10):
        a = 2 * math.pi * (i + 0.3) / 10
        void.rod(k, j, 'holz', (0.05 * math.cos(a), 0, 0.05 * math.sin(a)), ((r - 0.06) * math.cos(a), 0, (r - 0.06) * math.sin(a)), 0.021, 0.016, line='speiche%d%d' % (y, i))


def build(k, variant):
    soldier.mats(k)
    surface.steel(k, 'eisen', '#6d6a68', '#2a2422', '#bdb7ae', amount=0.6)
    k.soft('seil', '#b8a27a', '#5b4a30', rough=0.9, bump=(50, 0.5))
    for y in (-1, 1):
        wheel(k, y)
        # Holme laufen nach hinten hoch zu den Griffen
        void.rod(k, 'root', 'holz', (0.62, y * 0.18, 0.40), (-0.72, y * 0.25, 0.62), 0.042, 0.034, line='holm%d' % y)
        void.rod(k, 'root', 'holz', (-0.70, y * 0.25, 0.60), (-0.92, y * 0.25, 0.86), 0.034, 0.024, line='holm%d' % y)
        void.rod(k, 'root', 'holz', (0.10, y * 0.20, 0.50), (0.12, y * 0.10, 0.95), 0.040, line='stuetze%d' % y)
        void.rod(k, 'root', 'holz', (0.48, y * 0.19, 0.46), (0.16, y * 0.10, 0.90), 0.030, line='strebe%d' % y)
    k.joint('quer', 'root', (-0.92, 0, 0.88))  # Querholz zum Schieben
    k.rot('quer', 0, roll=90)
    void.rod(k, 'quer', 'holz', (0, 0, -0.36), (0, 0, 0.36), 0.0205, line='quer')
    void.rod(k, 'root', 'eisen', (0.10, -0.52, 0.44), (0.10, 0.52, 0.44), 0.032, line='achse')
    k.box('root', 'holz', (0.05, 0, 0.51), (0.95, 0.36, 0.07), rot=(0, 9, 0), bevel=0.015, line='lafette')
    k.joint('lauf', 'root', (0.12, 0, 1.00))
    k.rot('lauf', -9)
    k.joints['lauf'].scale = (1.18,) * 3
    zirael.gun(k, 2)
    # Schutzwand mit Sonne
    k.joint('wand', 'lauf', (0.60, 0, -0.01))
    for y in (-1, 1):
        k.box('wand', 'purpur', (0, y * 0.20, 0.0), (0.040, 0.26, 0.36), rot=(0, -6, 0), bevel=0.012, line='wand%d' % y)
        for z in (-0.17, 0.17):
            k.box('wand', 'gold', (0.012, y * 0.20, z), (0.036, 0.28, 0.030), rot=(0, -6, 0), bevel=0.005, line='beschlag%d%d' % (y, z > 0))
        k.joint('sonne%d' % y, 'wand', (0.0, y * 0.20, 0.0))
        zirael.sun(k, 'sonne%d' % y, 'gold', 0.028, 0.075)
    # Der Mann an den Holmen
    m = crew.man(k, 0, -1.22, 0.0)
    h = soldier.build(m, stuff=False)
    m.joints['quer'] = k.joints['quer']
    h.pose(P(person.STAND, tilt=13, waist=5, chest=4, neck=-8, head=-10, z=-0.10, fr=(-0.26, 0, 8), fl=(0.24, 0, 0), turn=2))
    grasp.hold(h, 'r', 'quer', 0.24, elbow=(-0.6, -0.7, -0.2))
    grasp.hold(h, 'l', 'quer', -0.24, elbow=(-0.6, 0.7, -0.2))
    # Der Mann mit den Bolzen
    m = crew.man(k, 1, -0.30, 1.06)
    h = soldier.build(m, spear=True, stuff=False)
    m.joint('bolzen', 'root', (0.02, 0.19, 1.60))
    m.rot('bolzen', 74)
    for i, (x, y) in enumerate(((0, 0), (0.052, 0.012), (0.020, 0.052))):
        void.rod(m, 'bolzen', 'holz', (x, y, -0.55), (x, y, 0.62), 0.021, line='bolzen_t%d' % i)
        m.cyl('bolzen', 'eisen', (x, y, 0.70), 0.042, 0.18, r2=0.002, verts=6, line='spitze_t%d' % i)
        for r in (0, 120, 240):
            a = math.radians(r)
            m.box('bolzen', 'purpur', (x + 0.030 * math.cos(a), y + 0.030 * math.sin(a), -0.46), (0.056, 0.010, 0.15), rot=(0, 0, r), bevel=0, line='feder_t%d' % i)
    h.pose(P(person.STAND, tilt=3, twist=-4, neck=2, head=-3, z=-0.06, fr=(0.20, 0, 0), fl=(-0.20, 0, 0), turn=-10))
    grasp.hold(h, 'l', 'bolzen', 0.18, elbow=(0.2, 0.6, -0.9))
    grasp.turn(h, 'r', (-0.16, 0.70, 0.92), (0.45, 0.0, -0.9), (0.1, 1.0, 0.0), elbow=(-0.7, -0.7, 0.0))
