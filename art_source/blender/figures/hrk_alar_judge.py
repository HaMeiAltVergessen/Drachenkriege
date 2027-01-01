"""Alar, Richter: Eisenmaske unter der Kapuze, gespannter Bogen mit brennendem Pfeil, Urteilsrolle am Guertel."""
import numpy as np

import alar
import ash
import gear
import grasp
import person
import south
import void
from person import P
from skin import mat4

FILES = {'units/enemies/hrk_alar_judge': 0}
SETUP = dict(ppm=184.0)
PORTRAIT = (0.06, 0.0, 1.60, 0.72)
PAINT = south.paint(glow=('flamme',), halo=0.7, fine=alar.FINE)


def build(k, variant):
    h = alar.build(k, size=1.0, face=None, beard=0.0, plates=2, r=0.130)
    alar.mask(k, h)
    for a in (-52, -34):  # Schriftrolle mit Siegel
        void.rod(k, 'hips', 'stola', (0.17, -0.20 if a < -40 else -0.13, 0.05), (0.21, -0.20 if a < -40 else -0.13, -0.24), 0.034, line='rolle%d' % a, verts=12)
        for z in (0.05, -0.245):
            k.ball('hips', 'gold', (0.17 if z > 0 else 0.212, -0.20 if a < -40 else -0.13, z), 0.026, line='rollenknauf')
        k.ring('hips', 'rot', (0.19, -0.20 if a < -40 else -0.13, -0.09), 0.036, 0.010, rot=(0, 8, 0), line='rollenband')
    south.quiver(k, loc=(-0.250, 0.150, 0.02), roll=-22, mat='nacht', trim='gold')
    k.joint('bogen', 'root', (0, 0, 1))
    nock = south.bow(k, 'bogen', 1.05, draw=0.85, wrap='rot', horn='gold')
    tip = np.array([0.34, 0, 0.0])
    south.arrow(k, 'bogen', tuple(nock), tuple(tip), tip='stahl')
    k.joints['bogen'].location = (0.52, 0.10, 1.44)
    k.rot('bogen', -4, roll=-14, twist=-4)
    gear.flame(k, 'bogen', tuple(tip + [0.02, 0, -0.02]), high=0.26, wide=0.050, light=4.0, seed=4, sparks=6)
    h.pose(P(person.STAND, twist=-52, tilt=0, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.075, neck=0, head=-2, turn=48))
    grasp.hold(h, 'l', 'bogen', 0.0, x=0.135, elbow=(0.0, 0.9, -0.3))
    m = mat4(k.joints['bogen'].matrix_world)
    p = (m @ [*nock, 1])[:3]
    back = np.linalg.inv(np.array(__import__('mathutils').Matrix.Rotation(k.yaw, 3, 'Z')))
    grasp.turn(h, 'r', tuple(back @ p + [-0.095, -0.015, 0.0]), (1.0, 0.10, 0.02), (0.0, 1.0, 0.0), elbow=(-0.9, -0.6, 0.15))
