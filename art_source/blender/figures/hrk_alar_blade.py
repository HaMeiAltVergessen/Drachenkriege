"""Alar, Klinge: offenes, zerschnittenes Gesicht unter der roten Kapuze, breite Gleve in beiden Haenden."""
import alar
import grasp
import person
import south
from person import P

FILES = {'units/enemies/hrk_alar_blade': 0}
SETUP = dict(ppm=178.0)
PORTRAIT = (0.06, 0.0, 1.60, 0.72)
PAINT = south.paint(fine=alar.FINE)


def build(k, variant):
    h = alar.build(k, size=1.03)
    k.joint('gleve', 'root', (0, 0, 1))
    south.glaive(k, 'gleve', low=-0.95, high=0.62, blade=0.56, wide=0.070, st=h.state)
    k.joints['gleve'].location = (0.30, -0.36, 1.00)
    k.rot('gleve', 64, roll=-16)
    h.pose(P(person.STAND, twist=-20, tilt=2, fr=(-0.26, 0, 0), fl=(0.28, 0, 0), z=-0.085, neck=2, head=0, turn=14))
    grasp.both(h, 'gleve', -0.26, 0.14, elbow_r=(-0.8, -0.7, 0.0), elbow_l=(-0.2, 0.9, -0.4))
