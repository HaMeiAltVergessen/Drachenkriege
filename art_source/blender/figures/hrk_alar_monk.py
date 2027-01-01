"""Alar, Blutmoench: rote Kutte ohne Ruestung, verbundene Augen mit roten Flecken, offene Schnitte an den Unterarmen, Blutschale und Opferdolch."""
import math

import numpy as np

import alar
import ash
import clan
import grasp
import person
import south
import surface
import void
from person import P

FILES = {'units/enemies/hrk_alar_monk': 0}
SETUP = dict(ppm=190.0)
PORTRAIT = (0.06, 0.0, 1.57, 0.70)
PAINT = south.paint(fine=alar.FINE + ('binde',))


def blindfold(k, h):
    s, e = h.body.size, clan.eye_at(h)
    a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    rows = [(e[2] - 0.030 * s, 0.126 * s, 0.104 * s, e[0] - 0.088 * s), (e[2] + 0.002, 0.131 * s, 0.107 * s, e[0] - 0.088 * s), (e[2] + 0.034 * s, 0.128 * s, 0.106 * s, e[0] - 0.088 * s)]
    ash.hood(k, 'head', 'binde_t', rows, thick=0.012, line='binde', folds=5, lumpy=0.02, seed=2, n=40)
    for y in (-1, 1):  # Blut laeuft unter der Binde hervor
        p = (e[0] + 0.040 * s, y * 0.036 * s, e[2] + 0.002)
        k.ball('head', 'blut', (p[0] + 0.001, p[1], p[2]), 0.020 * s, scale=(0.35, 1.1, 0.8), line='binde_b')
        for d, long in ((-0.006, 0.075), (0.008, 0.050)):
            ash.wulst(k, 'head', 'blut', [(p[0] + (0.010 - 0.06 * t) * s, p[1] + d + y * 0.006 * t, p[2] - 0.012 * s - long * t * s) for t in np.linspace(0, 1, 6)], 0.0040 * s, line='binde_b')


def build(k, variant):
    arm = lambda h: np.maximum(south.cuts(h.body, ('fore_l', 'fore_r'), 34, seed=4, long=(0.03, 0.06), wide=0.0062, down=0.5), south.face_cuts(h, (((-0.050, -0.035), (-0.034, -0.070)), ((0.050, -0.035), (0.036, -0.075)))))
    h = alar.build(k, size=0.97, armor=False, beard=0.0, tone=arm, shave=0.35, bare=('hand_', 'fore_'), sleeves='kurz', right='griff', left='schale', rot=('#6a1519', '#22060a', '#a23c3c'))
    b, st, s = h.body, h.state, h.body.size
    surface.cloth(k, 'binde_t', '#c9bb9c', '#6b5c42', '#efe6cf', soil=0)
    blindfold(k, h)
    south.robe(k, h, 'rot', long=1.02, rx=0.172, ry=0.190, rag=0.22, count=23)
    for i in range(3):
        k.ring('hips', 'sehne', (0, 0, 0.075 + 0.028 * i), 0.180, 0.013, rot=(0, 5 - 5 * i, 0), line='strick%d' % i)
    for i, x in enumerate((-0.10, -0.055)):
        void.rod(k, 'hips', 'sehne', (0.17, x, 0.08), (0.24 + 0.02 * i, x, -0.34 + 0.07 * i), 0.012, line='strick')
        k.ball('hips', 'sehne', (0.24 + 0.02 * i, x, -0.35 + 0.07 * i), 0.022, line='strick')
    for q in 'lr':
        ash.sleeve(k, q, 'rot', st, long=0.22, r=0.088, at=0.03, seed=20 + ord(q), rag=0.35, tone=ash.folds(9, 0.99))
    k.joint('dolch', 'root', (0, 0, 1))
    south.dagger(k, 'dolch', long=0.44, grip='rot', metal='gold', bend=0.10, wide=0.026)
    k.joints['dolch'].location = (0.38, -0.44, 1.18)
    k.rot('dolch', 42, roll=18)
    h.pose(P(person.STAND, twist=-4, tilt=3, waist=3, chest=2, fr=(-0.14, 0, 0), fl=(0.18, 0, 0), z=-0.04, neck=0, head=-8, turn=4))
    grasp.hold(h, 'r', 'dolch', -0.040, elbow=(-0.7, -0.8, -0.1))
    grasp.turn(h, 'l', (0.38, 0.20, 1.14), (0.90, -0.25, 0.10), (-0.10, 0.0, 1.0), elbow=(-0.5, 0.8, -0.3))
    south.hand_joint(k, h, 'schale', 'l', 0.045, 0.10)
    ash.plate(k, 'schale', 'bronze', [(0.0, 0.045, 0.045), (0.022, 0.095, 0.095), (0.060, 0.125, 0.125)], line='schale', trim='gold', trim_rows=(1,), trim_r=0.008)
    k.cyl('schale', 'bronze', (0, 0, 0.0), 0.05, 0.02, line='schale')
    k.cyl('schale', 'blut', (0, 0, 0.044), 0.112, 0.010, verts=32, line='blut_s')
    rng = np.random.default_rng(3)
    for i in range(7):
        a = rng.uniform(-1.9, 0.7)
        c, d = math.cos(a), math.sin(a)
        void.rod(k, 'schale', 'blut', (0.128 * c, 0.128 * d, 0.058), (0.105 * c, 0.105 * d, 0.058 - rng.uniform(0.04, 0.10)), 0.0085, 0.004, line='blut_s')
