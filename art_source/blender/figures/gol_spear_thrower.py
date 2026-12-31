"""Speerwerfer: zum Wurf ausgeholt, Speerbuendel auf dem Ruecken, blonder Zopf."""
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

FILES = {'units/enemies/gol_spear_thrower': 0}
SETUP = dict(ppm=196.0)
PORTRAIT = (0.05, 0.0, 1.58, 0.70)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def spear(k, joint, low=-0.70, high=0.70, tag=''):
    void.rod(k, joint, 'holz', (0, 0, low), (0, 0, high), 0.0165, line='schaft' + tag, verts=10)
    q = np.array([0.0, 0.12, 0.35, 0.75, 1.0])
    half = np.array([0.35, 1.0, 0.85, 0.48, 0.02]) * 0.044
    ash.blade(k, joint, 'klinge', np.stack([0 * q, high + 0.02 + q * 0.27], 1), np.stack([half, half], 1), thick=0.015, line='klinge' + tag)
    k.cyl(joint, 'leder', (0, 0, high), 0.024, 0.07, line='tuelle' + tag)


def build(k, variant):
    h = clan.build(k, size=0.98, hair=('#a98a52', '#4b3719', '#e6cc8e'), arms='wams', left='offen', beard=0.090, sides=0.15, back=0.20, collar=0.10)
    b, st = h.body, h.state
    gear.braid(k, 'haar', corpse.on(k, 'head', (-0.085, 0.0, 0.04)), st, 0.42, r=0.036, ring='kante', seed=4)
    clan.straps(k, h, cross=False)
    for i, (y, tilt) in enumerate(((-0.10, 14), (0.0, 18), (0.10, 23))):  # Buendel auf dem Ruecken
        j = 'vorrat%d' % i
        k.joint(j, 'chest', (-0.215, y, 0.10))
        k.rot(j, -6, roll=tilt)
        spear(k, j, -0.55, 0.52, str(i))
    k.joint('speer', 'root', (0, 0, 1))
    spear(k, 'speer', -0.78, 0.72)
    for i in range(5):
        k.ring('speer', 'leder', (0, 0, -0.07 + 0.035 * i), 0.0165, 0.005, rot=(0, 16, 0), line='heft')
    k.joints['speer'].location = (-0.16, -0.50, 1.78)
    k.rot('speer', 78, twist=-10)
    h.pose(P(person.STAND, twist=-34, tilt=-4, waist=-3, chest=-3, fr=(-0.34, 0, 0), fl=(0.32, 0, 0), z=-0.12, turn=26, neck=4, head=0))
    grasp.hold(h, 'r', 'speer', 0.0, elbow=(-0.5, -0.9, -0.2))
    grasp.turn(h, 'l', (0.50, 0.24, 1.36), (0.95, -0.05, 0.15), (0.0, -0.3, -0.95), elbow=(-0.2, 0.8, -0.4))
