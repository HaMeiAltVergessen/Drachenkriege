"""Fusssoldat Ziraels: grosser Setzschild in Purpur mit goldener Sonne, kurzes Schwert."""
import numpy as np

import ash
import gear
import grasp
import person
import soldier
import surface
import zirael
from person import P

FILES = {'units/enemies/zir_footman': 0}
PORTRAIT = (0.05, 0.0, 1.60, 0.62)
PAINT = surface.brush(fine=('strahl', 'sonnenring', 'helm', 'nase', 'nieten'), quiet=('strahl', 'sonnenring', 'nieten'))


def build(k, variant):
    h = soldier.build(k)
    k.joint('schild', 'root', (0, 0, 1))
    ash.plate(k, 'schild', 'purpur', [(-0.50, 0.40, 0.40), (0.0, 0.41, 0.41), (0.42, 0.40, 0.40)], arc=(-47, 47), thick=0.030, loc=(-0.38, 0, 0), line='schild', trim='gold', trim_r=0.017)
    for y in (-1, 1):
        ash.wulst(k, 'schild', 'gold', [(-0.38 + 0.41 * np.cos(np.radians(47)), y * 0.41 * np.sin(np.radians(47)), z) for z in (-0.50, 0.0, 0.42)], 0.017, line='schildrand')
    k.ball('schild', 'gold', (0.045, 0, 0.0), 0.080, scale=(0.6, 1, 1), line='buckel')
    zirael.sun(k, 'schild', 'gold', 0.035, 0.150)
    soldier.grip(k, 'schild', (-0.075, 0, 0))
    k.joint('schwert', 'root', (0, 0, 1))
    q = np.linspace(0.06, 0.70, 14)
    half = np.interp(q, [0.06, 0.52, 0.70], [0.036, 0.034, 0.002])
    ash.blade(k, 'schwert', 'klinge', np.stack([0 * q, q], 1), np.stack([half, half], 1), thick=0.015)
    k.box('schwert', 'gold', (0, 0, 0.050), (0.18, 0.040, 0.034), bevel=0.010, line='parier')
    k.cyl('schwert', 'leder', (0, 0, -0.040), 0.0185, 0.16, line='heft')
    k.ball('schwert', 'gold', (0, 0, -0.130), 0.031, line='knauf')
    k.joints['schwert'].location = (0.10, -0.50, 1.00)
    k.rot('schwert', 16, roll=12)
    k.joints['schild'].location = (0.42, 0.22, 0.92)
    k.rot('schild', -3, twist=-4)
    h.pose(P(person.STAND, twist=-16, fr=(-0.24, 0, 0), fl=(0.24, 0, 0), z=-0.075))
    grasp.hold(h, 'r', 'schwert', -0.040, elbow=(-0.8, -0.5, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
