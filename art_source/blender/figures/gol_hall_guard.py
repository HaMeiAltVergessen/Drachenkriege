"""Hallenwaechter: von Kopf bis Fuss in schwarzem Stahl, Setzschild im Eisenrahmen, lange Bartaxt."""
import numpy as np

import ash
import clan
import gear
import grasp
import person
import surface
from person import P

FILES = {'units/enemies/gol_hall_guard': 0}
SETUP = dict(ppm=200.0)
PORTRAIT = (0.05, 0.0, 1.66, 0.74)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def build(k, variant):
    h = clan.build(k, size=1.06, head='voll', arms='kette', chest='stahl', beard=0, collar=0.12, bracers='stahl', cloth=('#35424f', '#10161d', '#5f7386'))
    b, s = h.body, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    person.hands(k, h, 'leder')
    clan.pauldrons(k, h, r=0.134, count=3)
    ash.plate(k, 'neck', 'stahl', [(0.070, 0.112, 0.112), (0.010, 0.118, 0.124), (-0.050, 0.160, 0.185)], loc=(0.012, 0, 0), line='halsberge', trim='kante', trim_rows=(0,), trim_r=0.008)
    front, t = gear.Front(h, 0.050), np.linspace(0, 1, 10)
    for i in range(3):
        for y in (-1, 1):
            front.line(k, 'borte%d' % i, 'kante', np.stack([y * 0.17 * t, hips + (0.17 + 0.10 * i) * s + 0.03 * t], 1), 0.0085, tip=1.0)
    for q, y in (('l', 1), ('r', -1)):
        for i in range(2):
            ash.plate(k, 'thigh_' + q, 'stahl', [(-0.10 - 0.09 * i, 0.134, 0.124), (0.0 - 0.09 * i, 0.124, 0.114)], loc=(0.012, y * 0.012, 0), arc=(-120, 120), line='tassette%d%s' % (i, q), trim='kante', trim_rows=(0,), trim_r=0.007)
        ash.plate(k, 'shin_' + q, 'stahl', [(0.04, 0.094, 0.090), (-0.10, 0.094, 0.088), (-0.32, 0.072, 0.070)], line='beinschiene' + q, trim='kante', trim_r=0.008, beak=0.12)
        k.ball('shin_' + q, 'kante', (0.055, 0, 0.03), 0.070, scale=(0.7, 1, 1.05), line='knie' + q)
    clan.tower_shield(k)
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=0.98, grip=0.98, reach=0.20, high=0.19, r=0.0195)
    k.joints['axt'].location = (0.20, -0.52, 1.04)
    k.rot('axt', -6, roll=-3, twist=165)  # Blatt nach aussen, sonst geht es vor dem Harnisch unter
    k.joints['schild'].location = (0.39, 0.24, 0.86)
    k.rot('schild', -4, twist=-6)
    h.pose(P(person.STAND, twist=-8, fr=(-0.18, 0, 0), fl=(0.22, 0, 0), z=-0.06))
    grasp.hold(h, 'r', 'axt', 0.05, elbow=(-0.7, -0.7, -0.1))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
