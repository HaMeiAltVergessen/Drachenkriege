"""Klippenspringer: schlank, geduckt, Wolfskopf ueber der Stirn, zwei Beile, graues Fell auf dem Ruecken."""
import numpy as np

import ash
import clan
import grasp
import person
import surface
from person import P

FILES = {'units/enemies/gol_cliff_jumper': 0}
PORTRAIT = (0.22, 0.0, 1.30, 0.72)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def stripes(b):
    """Dunkler Streifen ueber die Augen."""
    e = b.bone['eye_r'][0]
    return np.where((np.abs(b.v[:, 2] - e[2] + 0.004 * np.sin(60 * b.v[:, 1])) < 0.020) & (b.of['head'] > 0.5) & (b.v[:, 0] > b.head_of('head')[0]), 0.85, 0.0)


def build(k, variant):
    h = clan.build(k, size=0.92, head='wolf', arms='nackt', beard=0.085, collar=0.10, long=0.12, paint=stripes, pelt_=('#8d8c8c', '#35343a', '#d9d8d4'))
    s = h.body.size
    clan.fur(k, 'fellmantel', 'chest', h.state, [(0.24 - 0.10 * i, (0.185 - 0.004 * i) * s, (0.225 - 0.012 * i) * s) for i in range(6)], (92, 268), 40, 0.24 * s, radius=0.012, seed=8)
    clan.straps(k, h, cross=False)
    for q, y in (('r', -1), ('l', 1)):
        k.joint('beil_' + q, 'root', (0, 0, 1))
        clan.axe(k, 'beil_' + q, long=0.40, grip=0.11, reach=0.145, high=0.095, r=0.0165)
    k.joints['beil_r'].location = (0.10, -0.56, 1.32)
    k.rot('beil_r', -42, roll=14)
    k.joints['beil_l'].location = (0.50, 0.28, 0.86)
    k.rot('beil_l', 48, roll=-10)
    h.pose(P(person.STAND, x=0.02, z=-0.27, tilt=16, waist=16, chest=12, twist=-14, neck=-12, head=-18, turn=6, fr=(-0.34, 0, 0), fl=(0.30, 0, 0)))
    grasp.hold(h, 'r', 'beil_r', -0.03, elbow=(-0.6, -0.9, -0.5))
    grasp.hold(h, 'l', 'beil_l', -0.03, elbow=(-0.3, 0.9, -0.1))
