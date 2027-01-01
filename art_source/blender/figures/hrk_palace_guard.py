"""Palastwache und ihr Hauptmann: vergoldeter Lamellenpanzer, Turbanhelm mit Kettenschleier, Hellebarde. Der Hauptmann groesser, roter Umhang, Federbusch, Grossschwert."""
import numpy as np

import ash
import clan
import gear
import grasp
import person
import south
import void
from person import P

FILES = {'units/enemies/hrk_palace_guard': 'wache', 'units/enemies/hrk_palace_captain': 'hauptmann'}
SETUP = dict(ppm=172.0)
PORTRAIT = (0.06, 0.0, 1.66, 0.76)
PAINT = south.paint(fine=('lamelle', 'nase'))


def build(k, variant):
    global PORTRAIT
    boss = variant == 'hauptmann'
    PORTRAIT = (0.08, 0.0, 1.84, 0.84) if boss else (0.06, 0.0, 1.66, 0.76)
    h = south.build(k, size=1.12 if boss else 1.0, top='kette', skin=('#98674a', '#452717', '#c99672'), beard=0.030, shave=0.5, gold=('#b98532', '#4d2e10', '#ffe09a'), hemd=('#5b1a22', '#1c070a', '#93404a'), hose=('#4b1a20', '#16070a', '#7f3c42'), dunkel=('#2a2030', '#0b080d', '#54445c'))
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    south.turban_helm(k, h, mat='gold', wrap='rot' if boss else 'dunkel', trim='bronze' if boss else 'stahl', plume='rot' if boss else None, high=1.12 if boss else 1.0)
    person.cuirass(k, h, 'brust', 'rot', hips + 0.06 * s, neck - 0.01, push=0.034)
    south.lamellae(k, h, 'gold', hips + 0.13 * s, neck - 0.06 * s, wide=0.160 * s, off=0.050, size=1.08 * s, lace='rot')
    south.robe(k, h, 'hemd', long=0.84, rx=0.178, ry=0.198, rag=0.04, count=19, flare=0.6, border=None)
    south.lames(k, 'hips', 'gold', 0.045 * s, 4, 0.190 * s, 0.208 * s, arc=(18, 342), high=0.095 * s, flare=0.016, lace='rot', trim='bronze', line='schurz')
    for q, y in (('l', 1), ('r', -1)):
        south.lames(k, 'arm_' + q, 'gold', 0.030 * s, 3 + boss, 0.112 * s, 0.108 * s, high=0.070 * s, flare=0.008, trim='bronze', loc=(0, y * 0.012, 0), rot=(y * -10, 0, 0), line='schulter' + q)
        k.ball('arm_' + q, 'gold', (0, y * 0.006, 0.022 * s), 0.106 * s, scale=(1, 1, 0.72), line='schulterk' + q)
        ash.plate(k, 'shin_' + q, 'gold', [(0.05 * s, 0.085 * s, 0.082 * s), (-0.10 * s, 0.088 * s, 0.083 * s), (-0.30 * s, 0.068 * s, 0.066 * s)], arc=(-110, 110), line='beinschiene' + q, trim='bronze', trim_r=0.007, beak=0.12)
    south.bracers(k, h, 'gold', 'bronze')
    south.sash(k, h, 'rot' if boss else 'dunkel', z=0.100, r=0.192)
    if boss:
        south.cape(k, h, 'rot', long=1.24, arc=(74, 286), rag=0.06, out=-0.20, ry=0.262, border=(0.92, 0.96))
        k.ring('chest', 'gold', (0.215 * s, 0, 0.10 * s), 0.060 * s, 0.012 * s, rot=(0, 80, 0), line='abzeichen')
        k.ball('chest', 'blut', (0.220 * s, 0, 0.10 * s), 0.036 * s, scale=(0.5, 1, 1), line='abzeichen')
        k.joint('schwert', 'root', (0, 0, 1))
        south.curved(k, 'schwert', 'klinge', 0.05, 1.22, 0.058, 0.20, tip=0.20, belly=0.55, thick=0.020)
        south.heft(k, 'schwert', 'rot', 'gold', hilt=0.34, rings=10, knob=0.036)
        for q in (-1, 1):
            void.rod(k, 'schwert', 'gold', (0, 0, 0.042), (q * 0.135, 0, 0.055), 0.021, 0.014, line='parier')
            k.ball('schwert', 'gold', (q * 0.142, 0, 0.058), 0.021, line='parier')
        k.joints['schwert'].location = (0.32, -0.20, 1.10)
        k.rot('schwert', 48, roll=-6)
        h.pose(P(person.STAND, twist=-14, tilt=2, fr=(-0.26, 0, 0), fl=(0.28, 0, 0), z=-0.08, neck=2, head=-2, turn=10))
        grasp.both(h, 'schwert', -0.045, -0.180, elbow_r=(-0.7, -0.9, 0.0), elbow_l=(-0.2, 0.9, -0.3))
        return
    south.cape(k, h, 'dunkel', long=0.95, arc=(95, 265), rag=0.06, out=-0.12, ry=0.225, border=(0.94,))
    k.joint('hellebarde', 'root', (0, 0, 1))
    south.halberd(k, 'hellebarde')
    k.joints['hellebarde'].location = (0.26, -0.46, 1.06)
    k.rot('hellebarde', 6, roll=5)
    h.pose(P(person.STAND, twist=-4, tilt=-1, fr=(-0.12, 0, 0), fl=(0.16, 0, 0), z=-0.03, neck=0, head=0, turn=4))
    grasp.hold(h, 'r', 'hellebarde', 0.02, elbow=(-0.8, -0.7, 0.0))
    grasp.turn(h, 'l', (0.14, 0.34, 1.02), (0.55, -0.55, -0.60), (-0.15, -0.95, 0.20), elbow=(-0.6, 0.9, 0.0))
