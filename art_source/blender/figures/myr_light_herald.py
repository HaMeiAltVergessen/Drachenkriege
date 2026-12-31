"""Herold des Lichts, Ascharams Stimme: grosse leere Ruestung mit Strahlenkranz, zerrissenem Umhang und Stab."""
import math

import ash
import grasp
import person
import servant
import surface
import void
from person import P

FILES = {'units/enemies/myr_light_herald': 0}
SETUP = dict(ppm=150.0)
PORTRAIT = (0.06, 0.0, 1.92, 1.10)
PAINT = surface.brush(glow=('licht', 'rune', 'glut', 'riss', 'kranzlicht'), halo=1.0, fine=('ranke', 'helm', 'wange', 'nase', 'band', 'kranz'), quiet=('ranke', 'band'))


def build(k, variant):
    h = servant.build(k, herald=True)
    s = h.body.size
    ash.drape(k, 'umhang', 'tuch', ash.around(k, 'chest', 0.190 * s, 0.250 * s, 0.24, -0.02, arc=(110, 250)), 1.25, h.state, rows=44, cols=60, rag=0.55, sway=0.08, tone=ash.folds(9, 0.98), out=-0.20, seed=8, holes=0.015)
    ash.drape(k, 'schaerpe', 'tuch', ash.around(k, 'hips', 0.215 * s, 0.235 * s, 0.10, 0.0, arc=(-150, 150)), 0.74, h.state, rows=40, cols=80, rag=0.60, sway=0.05, tone=ash.folds(13, 0.98), out=0.02, seed=4, holes=0.02)
    for y, z in ((1, 0), (-1, 0), (0.62, 0.55), (-0.62, 0.55), (0.62, -0.55), (-0.62, -0.55)):  # Licht bricht aus dem Helm
        void.rod(k, 'helm', 'licht', (0.10 * s, 0, 0.012 * s), (0.13 * s, 0.27 * s * y, (0.012 + 0.27 * z) * s), 0.008, 0.001, line='licht_f')
    # Strahlenkranz hinter dem Helm
    k.joint('kranz', 'helm', (-0.15 * s, 0, 0.05 * s))
    k.ring('kranz', 'kante', (0, 0, 0), 0.310 * s, 0.014, rot=(0, 90, 0), line='kranz')
    k.ring('kranz', 'licht', (0.012, 0, 0), 0.272 * s, 0.0075, rot=(0, 90, 0), line='kranzlicht')
    for i in range(20):
        a = 2 * math.pi * i / 20
        r = (0.62 if i % 5 == 0 else 0.47 if i % 2 else 0.41) * s
        void.rod(k, 'kranz', 'kante' if i % 2 == 0 else 'licht', (0, 0.31 * s * math.cos(a), 0.31 * s * math.sin(a)), (0, r * math.cos(a), r * math.sin(a)), 0.015 if i % 2 == 0 else 0.007, 0.002, line='kranzstrahl' if i % 2 == 0 else 'kranzlicht')
    servant.lance(k, long=2.10, blade=0.34, wide=0.060, bands=1.8, low=1.05)
    k.joints['speer'].location = (0.16, -0.66, 1.40)
    k.rot('speer', 4, roll=4)
    h.pose(P(person.STAND, x=0.0, z=0.20, tilt=0, twist=-6, waist=0, chest=-4, neck=0, head=-2, turn=2, fr=(-0.10, 0.24, 44), fl=(0.08, 0.18, 38)))
    grasp.hold(h, 'r', 'speer', 0.0, elbow=(-0.6, -0.8, -0.1))
    grasp.turn(h, 'l', (0.44, 0.44, 1.66), (0.30, 0.15, 0.93), (0.92, -0.10, -0.30), elbow=(-0.1, 0.6, -0.9))
