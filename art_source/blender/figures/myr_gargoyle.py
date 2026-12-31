"""Diener des Lichts: kleine leere Ruestung mit Metallfluegeln und Speer, schwebt."""
import grasp
import person
import servant
import surface
from person import P

FILES = {'units/enemies/myr_gargoyle': 0}
SETUP = dict(ppm=172.0)
PORTRAIT = (0.06, 0.0, 1.76, 0.86)
PAINT = surface.brush(glow=('licht', 'rune', 'glut', 'riss'), halo=0.75, fine=('ranke', 'helm', 'wange', 'nase', 'band'), quiet=('ranke', 'band'))


def build(k, variant):
    h = servant.build(k)
    servant.lance(k, long=1.72, low=0.72)
    k.joints['speer'].location = (0.34, -0.26, 1.24)
    k.rot('speer', 108, roll=0)
    h.pose(P(person.STAND, x=0.02, z=0.30, tilt=9, twist=-14, waist=3, chest=0, neck=-3, head=-5, turn=4, fr=(-0.30, 0.42, 52), fl=(-0.06, 0.30, 46)))
    grasp.both(h, 'speer', -0.16, 0.26, elbow_r=(-0.8, -0.6, 0.2), elbow_l=(-0.1, 0.9, -0.3))
