"""Speertraeger der Akademie: langer Speer mit Purpurwimpel, kleiner Rundschild, kurzer Purpurumhang, Helmbusch."""
import math

import numpy as np

import ash
import grasp
import person
import soldier
import surface
import void
import zirael
from person import P

FILES = {'units/enemies/zir_spearman': 0}
SETUP = dict(ppm=196.0)
PORTRAIT = (0.02, 0.0, 1.60, 0.66)
PAINT = surface.brush(fine=('strahl', 'sonnenring', 'helm', 'nase', 'niete'), quiet=('strahl', 'sonnenring', 'niete'))


def build(k, variant):
    h = soldier.build(k, spear=True)
    ash.drape(k, 'umhang', 'purpur', ash.around(k, 'chest', 0.180, 0.235, 0.25, -0.02, arc=(82, 278)), 0.86, h.state, rows=40, cols=64, rag=0.05, sway=0.05, tone=ash.folds(9, 0.99, lambda u, t: np.abs(t - 0.94) < 0.03), out=-0.16, seed=8)
    for y in (-1, 1):
        k.ball('chest', 'gold', (0.150, y * 0.145, 0.235), 0.036, scale=(0.45, 1, 1), line='fibel')
    k.joint('schild', 'root', (0, 0, 1))
    r = 0.27
    k.cyl('schild', 'purpur', (0, 0, 0), r, 0.040, rot=(0, 90, 0), verts=36, line='schild')
    k.ring('schild', 'stahl', (0.008, 0, 0), r, 0.024, rot=(0, 90, 0), line='rand_s')
    for i in range(10):
        a = 2 * math.pi * i / 10
        k.ball('schild', 'gold', (0.030, r * math.cos(a), r * math.sin(a)), 0.013, line='niete')
    zirael.sun(k, 'schild', 'gold', 0.026, 0.145)
    soldier.grip(k, 'schild', (-0.075, 0, 0))
    k.joint('speer', 'root', (0, 0, 1))
    void.rod(k, 'speer', 'holz', (0, 0, -0.95), (0, 0, 0.98), 0.0175, line='schaft')
    void.rod(k, 'speer', 'stahl', (0, 0, -0.98), (0, 0, -1.10), 0.022, 0.002, line='schuh')
    q = np.array([0.0, 0.10, 0.30, 0.75, 1.0])
    half = np.array([0.35, 1.0, 0.85, 0.50, 0.02]) * 0.046
    ash.blade(k, 'speer', 'klinge', np.stack([0 * q, 1.02 + q * 0.32], 1), np.stack([half, half], 1), thick=0.015)
    k.cyl('speer', 'gold', (0, 0, 1.01), 0.026, 0.07, line='tuelle')
    k.box('speer', 'purpur', (-0.115, 0, 0.875), (0.21, 0.010, 0.13), rot=(0, 6, 0), bevel=0.002, line='wimpel')
    k.joints['speer'].location = (0.20, -0.52, 1.06)
    k.rot('speer', 7, roll=3)
    k.joints['schild'].location = (0.36, 0.26, 1.10)
    k.rot('schild', -4, twist=-6)
    h.pose(P(person.STAND, twist=-8, fr=(-0.16, 0, 0), fl=(0.20, 0, 0), z=-0.055))
    grasp.hold(h, 'r', 'speer', 0.0, elbow=(-0.7, -0.7, -0.1))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
