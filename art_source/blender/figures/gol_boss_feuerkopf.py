"""Feuerkopf nach dem gemalten Portraet: feuerrote Maehne, geflochtener Bart, schwarzer Plattenstahl ueber Kette, Baerenfell mit Scheibenfibeln, riesiger kantiger Hammer auf der Schulter.
Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import person
import surface
import void
from person import P

FILES = {'units/enemies/gol_boss_feuerkopf': 0}
SETUP = dict(ppm=212.0)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def scars(b):
    e = b.bone['eye_r'][0]
    w = b.v[:, 1:] - [0, e[2]]
    cut = np.zeros(len(w), bool)
    for p, q in (((-0.012, 0.050), (0.002, 0.090)), ((-0.070, -0.030), (-0.045, -0.052)), ((0.045, 0.045), (0.060, 0.075)), ((-0.010, -0.020), (0.014, -0.030))):
        p, d = np.array(p), np.array(q) - p
        u = np.clip((w - p) @ d / (d @ d), 0, 1)
        cut |= np.linalg.norm(w - p - u[:, None] * d, axis=1) < 0.0036
    return np.where(cut & (b.of['head'] > 0.5) & (b.v[:, 0] > b.head_of('head')[0]), 0.55, 0.0)


def hammer(k, joint):
    """Kantiger Kopf quer zum Stiel, beide Bahnen verdickt."""
    void.rod(k, joint, 'holz', (0, 0, -0.34), (0, 0, 0.86), 0.0225, line='stiel', verts=10)
    k.box(joint, 'eisen', (0, 0, 0.72), (0.40, 0.170, 0.190), bevel=0.020, line='hammer')
    for x in (-1, 1):
        k.box(joint, 'eisen', (x * 0.185, 0, 0.72), (0.140, 0.225, 0.250), bevel=0.034, line='bahn%d' % x)
    k.cyl(joint, 'stahl', (0, 0, 0.59), 0.040, 0.09, line='tuelle')
    for z in (0.35, -0.16, -0.32):
        k.cyl(joint, 'stahl', (0, 0, z), 0.030, 0.045, line='zwinge')
    for i in range(9):
        k.ring(joint, 'leder', (0, 0, -0.13 + 0.030 * i), 0.0225, 0.0055, rot=(0, 16, 0), line='heft')


def build(k, variant):
    h = clan.build(k, size=1.10, skin=('#cf9478', '#6e3b2c', '#f3c4a6'), hair=('#a8431a', '#3f1005', '#e0713a'), pelt_=('#4d4035', '#17110c', '#8d7c69'), cloth=('#3b3431', '#130f0e', '#665b55'),
                   arms='kette', chest='stahl', left='faust', beard=0.19, sides=0.40, back=0.44, collar=0.16, long=0.16, paint=scars)
    b, st, s = h.body, h.state, h.body.size
    neck = b.head_of('neck')[2]
    surface.steel(k, 'eisen', '#4a4d53', '#2a1d18', '#b9bec5', dents=0.8, scale=5, amount=0.8)
    e = clan.eye_at(h)
    gear.braid(k, 'haar', corpse.on(k, 'head', (e[0] + 0.035, 0, e[2] - 0.215 * s)), st, 0.30, r=0.038, ring='leder', seed=5)
    clan.pauldrons(k, h, r=0.140, count=4)
    clan.straps(k, h)
    for y in (-1, 1):  # Scheibenfibeln auf dem Fell
        k.ball('chest', 'stahl', (0.232, y * 0.128, 0.215), 0.050, scale=(0.42, 1, 1), line='fibel%d' % y)
        for i in range(6):
            a = math.pi * i / 3
            k.ball('chest', 'kante', (0.246, y * 0.128 + 0.034 * math.cos(a), 0.215 + 0.034 * math.sin(a)), 0.0070, line='niete')
    clan.fur(k, 'fellmantel', 'chest', st, [(0.26 - 0.13 * i, (0.200 + 0.004 * i) * s, (0.250 - 0.008 * i) * s) for i in range(8)], (88, 272), 46, 0.27 * s, radius=0.0125, seed=8)
    for q in 'lr':
        ash.plate(k, 'shin_' + q, 'stahl', [(0.02, 0.092, 0.088), (-0.10, 0.096, 0.090), (-0.32, 0.076, 0.074)], line='beinschiene' + q, trim='kante', trim_r=0.008, beak=0.12)
        k.ball('shin_' + q, 'stahl', (0.055, 0, 0.03), 0.074, scale=(0.7, 1, 1.05), line='knie' + q)
    k.joint('hammer', 'root', (0, 0, 1))
    hammer(k, 'hammer')
    k.joints['hammer'].location = (0.34, -0.36, 1.60)
    k.rot('hammer', -74, roll=2)
    h.pose(P(person.STAND, twist=-6, fr=(-0.20, 0, 0), fl=(0.24, 0, 0), z=-0.07, neck=0, head=-2, turn=-2))
    grasp.hold(h, 'r', 'hammer', 0.0, elbow=(0.1, -0.5, -1.0))
    grasp.turn(h, 'l', (0.20, 0.46, 0.98), (0.55, -0.15, -0.90), (-0.2, -1.0, 0.0), elbow=(-0.5, 0.9, 0.0))
