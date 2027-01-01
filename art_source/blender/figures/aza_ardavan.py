"""Ardavan nach dem gemalten Portraet: kurzes schwarzes Haar, Bernsteinaugen, zerrissener Sandumhang ueber rotbraunen Lederplatten und Kettenaermeln. Falkenschwert, Bogen und Koecher auf dem Ruecken,
Krummklinge rechts, Feuer in der linken Hand. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import clan
import gear
import grasp
import person
import south
import surface
import void
from person import P

FILES = {'units/heroes/aza_ardavan': 0}
SETUP = dict(ppm=208.0)
PAINT = south.paint(glow=('flamme', 'glut', 'auge_g'), halo=0.75)


def falcon(k):
    """Schwert mit Falkenkopf ueber der rechten Schulter."""
    k.joint('falke', 'chest', (-0.205, -0.190, 0.315))
    k.rot('falke', -168, roll=-24)
    void.rod(k, 'falke', 'leder', (0, 0, 0.02), (0, 0, 0.78), 0.040, 0.028, line='scheide', verts=8)
    k.ring('falke', 'bronze', (0, 0, 0.05), 0.040, 0.012, line='scheidenring')
    k.cyl('falke', 'dunkel', (0, 0, -0.085), 0.019, 0.17, line='heft')
    for s in (-1, 1):
        void.rod(k, 'falke', 'bronze', (0, 0, 0.0), (s * 0.085, 0, -0.005), 0.018, 0.013, line='parier')
        void.rod(k, 'falke', 'bronze', (s * 0.085, 0, -0.005), (s * 0.130, 0, 0.040), 0.013, 0.003, line='parier')
    k.ball('falke', 'bronze', (0, 0, -0.195), 0.036, scale=(1.1, 0.8, 1.0), line='falkenkopf')
    void.rod(k, 'falke', 'bronze', (0.025, 0, -0.200), (0.075, 0, -0.180), 0.018, 0.002, line='falkenkopf')
    for y in (-1, 1):
        k.ball('falke', 'schlitz', (0.018, y * 0.027, -0.205), 0.008, line='falkenauge')


def build(k, variant):
    def stuff(k):
        surface.leather(k, 'platte', '#6f3422', '#210c06', '#a55f3e')
    h = south.build(k, size=1.0, top='kette', left='schale', gaze=None, shave=0.75, mane=dict(sides=0.0, back=0.0, cap=0.075, brow=0.055, loose=18, swept=0.55), stuff=stuff,
                    hose=('#33292a', '#100c0b', '#5b4c48'), tuch=('#a58763', '#46341f', '#dbc198'))
    k.glow('bernstein', '#ffb13c', 1.3)
    k.glow('glut', '#ff6a1c', 1.6)
    person.gaze(k, h, 'bernstein', 0.46)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    person.cuirass(k, h, 'brust', 'platte', hips + 0.08, neck - 0.03, push=0.036)
    clan.scales(k, h, 'platte', hips + 0.15, neck - 0.10, size=2.1, wide=0.16, off=0.044)
    front, rng = gear.Front(h, 0.070), np.random.default_rng(4)
    for i in range(16):  # Nieten auf den Platten, Glut in den Ritzen
        y, z = rng.uniform(-0.15, 0.15), rng.uniform(hips + 0.15, neck - 0.10)
        front.line(k, 'niete', 'bronze', [(y, z), (y, z + 0.006)], 0.0085, tip=0.9)
    front.off = 0.056
    for i in range(7):
        y, z = rng.uniform(-0.13, 0.12), rng.uniform(hips + 0.18, neck - 0.14)
        front.line(k, 'glut', 'glut', [(y, z), (y + 0.018, z - 0.022), (y + 0.010, z - 0.050)], 0.0040, tip=0.2)
    front.off = 0.078
    front.line(k, 'riemen', 'leder', [(-0.155, neck - 0.075), (0.0, neck - 0.250), (0.155, hips + 0.13)], 0.022, flat=0.35, tip=1.0, steps=40)
    front.buckle(k, 'schnalle_r', 'bronze', (-0.030, neck - 0.215), -48, wide=0.030, high=0.032)
    south.lames(k, 'hips', 'platte', 0.05, 3, 0.182, 0.200, high=0.105, flare=0.012, trim='leder', line='schurz')
    k.ring('hips', 'leder', (0.005, 0, 0.085), 0.190, 0.026, line='guertel')
    k.box('hips', 'bronze', (0.222, 0, 0.085), (0.016, 0.066, 0.060), bevel=0.006, line='schnalle')
    south.bracers(k, h)
    for q, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'arm_' + q, 'platte', [(-0.120, 0.100, 0.098), (-0.040, 0.112, 0.110), (0.035, 0.100, 0.098), (0.075, 0.060, 0.060)], loc=(0, y * 0.012, 0), rot=(y * -12, 0, 0), line='schulter' + q, trim='leder', trim_rows=(0,), trim_r=0.009)
        ash.plate(k, 'shin_' + q, 'platte', [(0.03, 0.082, 0.078), (-0.10, 0.084, 0.080), (-0.28, 0.066, 0.064)], arc=(-100, 100), line='beinschiene' + q, trim='leder', trim_r=0.007)
    south.cape(k, h, 'tuch', long=1.02, rag=0.50, holes=0.015, out=-0.22, arc=(70, 292))
    south.scarf(k, h, 'tuch', long=0.20, rolls=3, rag=0.35)
    falcon(k)
    south.quiver(k, loc=(-0.235, 0.140, 0.03), roll=-22)
    k.joint('bogen', 'chest', (-0.300, 0.02, 0.02))
    k.rot('bogen', -4, roll=34, twist=180)
    south.bow(k, 'bogen', 1.02)
    k.joint('klinge', 'root', (0, 0, 1))
    south.scimitar(k, 'klinge', long=0.74, wide=0.036, metal='bronze', bend=0.18)
    k.joints['klinge'].location = (0.28, -0.44, 1.02)
    k.rot('klinge', 52, roll=10)
    h.pose(P(person.STAND, twist=-16, tilt=3, fr=(-0.26, 0, 0), fl=(0.28, 0, 0), z=-0.085, neck=0, head=-4, turn=8))
    grasp.hold(h, 'r', 'klinge', -0.05, elbow=(-0.8, -0.6, 0.0))
    grasp.turn(h, 'l', (0.38, 0.36, 1.24), (0.80, 0.05, 0.40), (-0.35, -0.10, 0.92), elbow=(-0.4, 0.8, -0.4))
    south.hand_joint(k, h, 'feuer', 'l', 0.035)
    gear.flame(k, 'feuer', (0, 0, 0), high=0.36, wide=0.072, light=6.0, sparks=9)


