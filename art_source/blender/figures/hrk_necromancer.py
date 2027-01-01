"""Totenbeschwoerer: dunkle Robe mit violettem Saum, tiefe Kapuze, Stab mit Schaedel und kaltem Licht, Ketten aus Knochen."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import north
import person
import south
import surface
import void
from person import P

FILES = {'units/enemies/hrk_necromancer': 0}
SETUP = dict(ppm=178.0)
PORTRAIT = (0.08, 0.0, 1.62, 0.76)
PAINT = south.paint(glow=('flamme', 'blick', 'kalt'), halo=0.8, fine=('zahn', 'borte'), deep=(0.060, 0.050, 0.085))
COLD = ('#3b2c9c', '#7f86ff', '#e6ecff')


def build(k, variant):
    def stuff(k):
        surface.cloth(k, 'robe', '#25212c', '#08070b', '#4d4658', second='#6a3aa0', soil=0.2, crease=0.35)
        surface.cloth(k, 'saum', '#4b2878', '#170a28', '#8256b8', second='#c8963e', soil=0.1)
        k.soft('hoehle', '#120c09', '#050302')
        k.glow('blick', '#9a7cff', 2.0)
        k.glow('kalt', '#aab4ff', 2.0)
    h = south.build(k, size=1.0, skin=('#9c8a80', '#40323a', '#cfc0b2'), mark='#4a2a6a', tone=lambda h: 0.8 * ash.cracks(h.body.v, 0.06, 0.005, 4) * (h.body.of['hand_l'] + h.body.of['hand_r'] + h.body.of['neck']), hair=('#6b655f', '#26221f', '#b4ada4'), beard=0.16, mane=None, gaze=('blick', 0.50), top='robe', left='schale', stuff=stuff)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    south.robe(k, h, 'robe', long=1.05, rx=0.168, ry=0.188, rag=0.10, count=23, flare=0.75, border=(0.88, 0.94))
    south.robe(k, h, 'robe', long=0.72, rx=0.180, ry=0.200, arc=(28, 332), rag=0.25, count=15, flare=0.65, name='ueberrock', seed=9, border=(0.90,))
    south.cape(k, h, 'robe', long=1.20, arc=(78, 282), rag=0.25, out=-0.18, border=(0.94,))
    south.scarf(k, h, 'robe', long=0.22, rolls=2, rag=0.5)
    south.hood(k, h, 'robe')
    for q in 'lr':
        ash.sleeve(k, q, 'robe', st, long=0.38, r=0.088, at=-0.06, seed=20 + ord(q), rag=0.25, tone=ash.folds(9, 0.99, lambda u, t: np.abs(t - 0.88) < 0.04))
    south.sash(k, h, 'saum', z=0.100, r=0.178)
    ash.drape(k, 'bahn', 'saum', ash.around(k, 'hips', 0.215, 0.215, 0.08, 0.0, arc=(-16, 16)), 0.84, st, rows=40, cols=14, rag=0.08, sway=0.03, tone=ash.folds(5, 0.9, lambda u, t: (np.minimum(u, 1 - u) < 0.08) | (np.abs(t - 0.95) < 0.012)), out=0.10, seed=12)
    south.beads(k, h, 'knochen', south.loop(h, 0.115, 0.26), r=0.013, count=26, off=0.072)
    north.skull(k, (0.215, 0, -0.04), 0.036, joint='chest')
    for i, a in enumerate((-58, 48)):  # kleine Schaedel am Guertel
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        void.rod(k, 'hips', 'sehne', (0.20 * c, 0.20 * d, 0.09), (0.225 * c, 0.225 * d, 0.0), 0.005, line='schnur')
        north.skull(k, (0.232 * c, 0.232 * d, -0.045), 0.043, turn=a, joint='hips')
    k.joint('stab', 'root', (0, 0, 1))
    t = np.linspace(0, 1, 13)
    p = np.stack([0.016 * np.sin(t * 9), 0.012 * np.cos(t * 7), -1.04 + 1.70 * t], 1)
    for i in range(12):
        void.rod(k, 'stab', 'dunkelholz', tuple(p[i]), tuple(p[i + 1]), 0.020, 0.020, line='stab', verts=9) if 'dunkelholz' in k.mats else void.rod(k, 'stab', 'holz', tuple(p[i]), tuple(p[i + 1]), 0.020, 0.020, line='stab', verts=9)
    for z in (0.40, 0.58):
        k.ring('stab', 'gold', (0, 0, z), 0.024, 0.010, line='zwinge')
    for y in (-1, 1):  # Rippen tragen den Schaedel
        for x in (-0.06, 0.06):
            north.rib(k, [(0, 0, 0.60), (x, y * 0.11, 0.68), (x, y * 0.14, 0.82), (x * 0.6, y * 0.08, 0.95)], r=0.015, joint='stab', line='rippe%d' % y)
    key = north.skull(k, (0.0, 0, 0.79), 0.080, turn=0, joint='stab')
    for y in (-1, 1):
        k.ball(key, 'kalt', (0.066, y * 0.032, 0.002), 0.017, line='kalt')
    gear.flame(k, 'stab', (-0.01, 0, 0.84), high=0.34, wide=0.065, colors=COLD, power=(1.2, 1.5, 1.8), light=5.0, seed=5, sparks=7)
    k.joints['stab'].location = (0.28, -0.46, 1.06)
    k.rot('stab', 5, roll=6)
    h.pose(P(person.STAND, twist=-6, tilt=4, waist=4, chest=3, fr=(-0.12, 0, 0), fl=(0.16, 0, 0), z=-0.04, neck=0, head=-8, turn=6))
    grasp.hold(h, 'r', 'stab', 0.02, elbow=(-0.8, -0.7, 0.0))
    grasp.turn(h, 'l', (0.40, 0.36, 1.24), (0.80, 0.05, 0.35), (-0.30, -0.10, 0.92), elbow=(-0.4, 0.8, -0.3))
    south.hand_joint(k, h, 'feuer', 'l', 0.045)
    gear.flame(k, 'feuer', (0, 0, 0), high=0.26, wide=0.055, colors=COLD, power=(1.2, 1.5, 1.8), light=3.0, seed=8, sparks=6)
