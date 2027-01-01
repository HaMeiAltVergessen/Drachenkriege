"""Sahir, Anfuehrer der Alar: wie das gemalte Alar-Bild, nur groesser, schwerer geruestet, goldene Abzeichen, grosse Gleve."""
import numpy as np

import alar
import ash
import gear
import grasp
import person
import south
import void
from person import P

FILES = {'units/enemies/hrk_boss_sahir': 0}
SETUP = dict(ppm=166.0)
PORTRAIT = (0.06, 0.0, 1.78, 0.80)
PAINT = south.paint(fine=alar.FINE)


def build(k, variant):
    h = alar.build(k, size=1.12, beard=0.045, plates=4, r=0.160, hair=('#2b2624', '#0b0908', '#8a8078'), skirt=0.84, left='schale')
    b, s = h.body, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    south.lamellae(k, h, 'nacht', hips + 0.13 * s, neck - 0.17 * s, wide=0.085 * s, off=0.048, size=1.15, lace='gold')
    k.ring('chest', 'gold', (0.198 * s, 0, 0.070 * s), 0.055 * s, 0.011 * s, rot=(0, 80, 0), line='abzeichen')
    k.ball('chest', 'blut', (0.205 * s, 0, 0.070 * s), 0.030 * s, scale=(0.5, 1, 1), line='abzeichen_r')
    for a in range(0, 360, 45):
        c, d = np.cos(np.radians(a)), np.sin(np.radians(a))
        void.rod(k, 'chest', 'gold', (0.198 * s, 0.060 * s * c, (0.070 + 0.060 * d) * s), (0.196 * s, 0.092 * s * c, (0.070 + 0.092 * d) * s), 0.010 * s, 0.002, line='abzeichen')
    for q, y in (('l', 1), ('r', -1)):  # goldene Dornen auf den Schultern
        for i, a in enumerate((-50, 0, 50)):
            c, d = np.cos(np.radians(a)), np.sin(np.radians(a))
            void.rod(k, 'arm_' + q, 'gold', (0.07 * s * c, y * 0.10 * s + 0.05 * s * d, 0.12 * s), (0.10 * s * c, y * 0.17 * s + 0.08 * s * d, 0.215 * s), 0.022 * s, 0.002, line='schulterdorn%d' % i)
    k.joint('gleve', 'root', (0, 0, 1))
    south.glaive(k, 'gleve', low=-1.08, high=0.72, blade=0.72, wide=0.090, metal='gold', st=h.state)
    k.joints['gleve'].location = (0.24, -0.48, 1.16)
    k.rot('gleve', 8, roll=8)
    h.pose(P(person.STAND, twist=-10, tilt=-1, chest=-1, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.07, neck=2, head=2, turn=8))
    grasp.hold(h, 'r', 'gleve', 0.0, elbow=(-0.8, -0.7, 0.0))
    grasp.turn(h, 'l', (0.40, 0.44, 1.22), (0.85, 0.10, 0.20), (0.0, -0.35, 0.90), elbow=(-0.4, 0.9, -0.2))
