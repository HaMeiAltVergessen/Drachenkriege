"""Berserker: blosse Brust voller Narben und Bemalung, wilde Maehne, grosse Doppelaxt ueber dem Kopf."""
import numpy as np

import clan
import grasp
import hero
import person
import surface
from person import P

FILES = {'units/enemies/gol_berserker': 0}
SETUP = dict(ppm=205.0)
PORTRAIT = (0.08, 0.0, 1.62, 0.74)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def warpaint(b):
    x, y, z = b.v.T
    e, neck = b.bone['eye_r'][0], b.head_of('neck')[2]
    wild = 0.006 * np.sin(70 * z) + 0.005 * np.sin(45 * y + 3)
    face = (b.of['head'] > 0.5) & (x > b.head_of('head')[0]) & (np.abs(np.abs(y) - 0.034 + wild) < 0.013) & (z < e[2] + 0.075) & (z > e[2] - 0.10)
    d = neck - z
    chest = (b.of['chest'] + b.of['waist'] > 0.5) & (x > 0) & ((np.abs(d - 0.12 - 0.55 * np.abs(y) + wild) < 0.016) | (np.abs(d - 0.19 - 0.55 * np.abs(y) + wild) < 0.013) | (np.abs(d - 0.26 - 0.55 * np.abs(y) + wild) < 0.010))
    arms = 0 * z
    for s in 'lr':
        a, c = b.head_of('arm_' + s), b.head_of('fore_' + s)
        u = (b.v - a) @ (c - a) / ((c - a) @ (c - a))
        arms = np.maximum(arms, (b.of['arm_' + s] > 0.5) & ((np.abs(u - 0.62 + wild) < 0.045) | (np.abs(u - 0.80 + wild) < 0.030)))
    return np.maximum(np.maximum(face, chest), arms) * 0.9


def build(k, variant):
    h = clan.build(k, size=1.06, hair=('#6e3a1c', '#250f07', '#b56f3a'), arms='nackt', chest=None, bracers=None, collar=0, beard=0.15, sides=0.30, back=0.34, paint=warpaint)
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=0.62, grip=0.46, reach=0.23, high=0.19, double=True, r=0.021)
    person.hold(k, 'axt', (0.02, -0.30, 1.72), -62.0)
    h.pose(P(person.STAND, twist=-18, tilt=-3, waist=-4, chest=-4, neck=6, head=4, fr=(-0.32, 0, 0), fl=(0.32, 0, 0), z=-0.13))
    grasp.both(h, 'axt', 0.02, -0.30, elbow_r=(-0.5, -0.9, 0.1), elbow_l=(0.1, 0.9, 0.0))
