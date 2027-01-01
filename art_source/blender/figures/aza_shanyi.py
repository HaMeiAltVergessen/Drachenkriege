"""Shanyi nach dem gemalten Portraet: dunkles Haar mit Tuch im Zopf, ungefaerbtes Leinen, ausgefranstes Schultertuch, eine weisse Flamme in beiden Haenden. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import person
import south
from person import P

FILES = {'units/heroes/aza_shanyi': 0}
PAINT = south.paint(glow=('flamme',), halo=0.9)


def build(k, variant):
    h = south.build(k, size=0.95, kind=person.Woman, skin=('#b78463', '#593828', '#e6b996'), hair=('#2a201b', '#0c0807', '#5f4b3f'), left='schale', right='schale', mane=dict(sides=0.10, back=0.20, cap=0.11, brow=0.0, loose=16, swept=0.9),
                    hemd=('#b9a88a', '#5d4d38', '#ece0c6'), tuch=('#7a6a58', '#2e251c', '#a99a85'), hose=('#8d7c62', '#403425', '#c0ae90'))
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    south.robe(k, h, 'hemd', long=1.06, rx=0.158, ry=0.176, z=0.10, rag=0.10, out=0.10, count=23)
    south.robe(k, h, 'hemd', long=0.52, rx=0.166, ry=0.184, z=0.11, rag=0.18, out=0.12, count=17, seed=9, name='ueberrock')
    for i in range(3):
        k.ring('hips', 'tuch', (0, 0, 0.085 + 0.030 * i), 0.168 - 0.002 * i, 0.019, rot=(0, 4 - 4 * i, 0), line='guertel%d' % i)
    front = gear.Front(h, 0.034)
    for y in (-1, 1):  # gewickeltes Hemd
        front.line(k, 'borte', 'hemd', [(y * 0.100, neck - 0.02), (-y * 0.060, hips + 0.17)], 0.014, flat=0.5, tip=1.0, steps=30)
    south.scarf(k, h, 'tuch', long=0.27, rolls=2, rag=0.6, wide=0.95)
    for q in 'lr':
        ash.sleeve(k, q, 'hemd', st, long=0.20, r=0.070, at=-0.11, seed=20 + ord(q), rag=0.15, tone=ash.folds(9, 0.99))
    e = clan.eye_at(h)
    gear.braid(k, 'haar', corpse.on(k, 'head', (0.055, -0.118, -0.050)), st, 0.40, r=0.032, ring='tuch', seed=4, lean=(0.150, -0.020))
    a = np.linspace(0, 2 * np.pi, 30, endpoint=False)  # Tuchband im Haar
    ash.wulst(k, 'head', 'tuch', np.stack([e[0] - 0.088 + 0.117 * np.cos(a), 0.108 * np.sin(a), e[2] + 0.070 - 0.035 * np.cos(a)], 1) * [1, s, 1], 0.014, closed=True, line='haarband')
    h.pose(P(person.STAND, twist=0, fr=(-0.10, 0, 0), fl=(0.12, 0, 0), z=-0.02, neck=4, head=6, turn=0))
    grasp.turn(h, 'r', (0.285, -0.120, 1.10), (0.62, 0.66, 0.10), (-0.25, 0.10, 0.95), elbow=(-0.5, -0.9, -0.3))
    grasp.turn(h, 'l', (0.285, 0.120, 1.10), (0.62, -0.66, 0.10), (-0.25, -0.10, 0.95), elbow=(-0.5, 0.9, -0.3))
    p, q = grasp.palm_at(h, 'r', 0.045, 0.10), grasp.palm_at(h, 'l', 0.045, 0.10)
    k.joint('feuer', 'root', (0, 0, 0))
    grasp.set_at(k, 'feuer', (p + q) / 2)
    gear.flame(k, 'feuer', (0, 0, 0), high=0.40, wide=0.078, colors=('#a8c4e8', '#e9f2ff', '#ffffff'), power=(1.1, 1.3, 1.6), light=7.0, sparks=9)
