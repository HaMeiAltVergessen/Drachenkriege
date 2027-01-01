"""Glutklinge, Schueler Azagors: gewickeltes Gewand mit Schaerpe, weite Hosen, Stirnband, zwei gluehende Katanas."""
import numpy as np

import ash
import clan
import gear
import grasp
import person
import south
from person import P

FILES = {'units/enemies/aza_emberblade': 0}
SETUP = dict(ppm=188.0)
PORTRAIT = (0.06, 0.0, 1.55, 0.70)
PAINT = south.paint(glow=('klinge', 'flamme'), halo=0.8)


def build(k, variant):
    def stuff(k):
        k.glow('heiss', '#ff7a22', 2.0)
        k.glow('kern', '#ffd070', 2.0)
    h = south.build(k, size=0.97, skin=('#a87152', '#4e2d1e', '#d8a27e'), hair=('#1e1917', '#080606', '#4f443e'), shave=0.25, mane=dict(sides=0.0, back=0.0, cap=0.09, brow=0.0, loose=6, swept=1.0), stuff=stuff, hemd=('#b9a684', '#54442f', '#e8dabb'), hose=('#4a2320', '#170908', '#7f4a42'), rot=('#8a3118', '#300d06', '#c4623a'))
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    e = clan.eye_at(h)
    # Haarknoten und Stirnband
    k.ball('head', 'haar', (e[0] - 0.150 * s, 0, e[2] + 0.115 * s), 0.044 * s, scale=(1, 1, 0.9), line='knoten')
    a = np.linspace(0, 2 * np.pi, 30, endpoint=False)
    ash.wulst(k, 'head', 'rot', np.stack([e[0] - 0.088 * s + 0.119 * s * np.cos(a), 0.103 * s * np.sin(a), e[2] + 0.050 * s - 0.006 * np.cos(a)], 1), 0.0125, closed=True, line='stirnband')
    for i, y in enumerate((-0.02, 0.02)):
        ash.drape(k, 'bandende%d' % i, 'rot', ash.around(k, 'head', 0.125, 0.11, e[2] + 0.05, e[0] - 0.088, arc=(172 + 8 * i, 182 + 8 * i)), 0.34 - 0.06 * i, st, rows=20, cols=6, rag=0.1, sway=0.08, out=-0.30, seed=3 + i)
    # Gewand ueber Kreuz
    front = gear.Front(h, 0.034)
    for y, r in ((1, 0.024), (-1, 0.024)):
        front.line(k, 'revers%d' % y, 'rot', [(y * 0.088, neck - 0.005), (y * 0.030, neck - 0.13), (-y * 0.090, hips + 0.16)], r, flat=0.35, tip=1.0, steps=36)
        front.off += 0.010
    south.robe(k, h, 'hemd', long=0.52, rx=0.164, ry=0.184, rag=0.10, count=15, flare=0.55, border=(0.92,))
    south.robe(k, h, 'hose', long=0.84, rx=0.150, ry=0.170, z=0.02, rag=0.06, count=19, flare=0.75, name='hakama', seed=9)
    south.sash(k, h, 'rot', z=0.105, r=0.172, buckle=None)
    ash.plate(k, 'arm_r', 'leder', [(-0.13, 0.094, 0.092), (-0.04, 0.108, 0.106), (0.04, 0.094, 0.092), (0.07, 0.058, 0.058)], loc=(0, -0.012, 0), rot=(12, 0, 0), line='schulter', trim='bronze', trim_rows=(0,), trim_r=0.008)
    for i in range(4):
        front.line(k, 'riemen', 'leder', [(-0.150, neck - 0.08), (0.02, neck - 0.20), (0.150, hips + 0.17)], 0.017, flat=0.35, tip=1.0, steps=40) if i == 0 else None
    for q in 'lr':
        ash.sleeve(k, q, 'hemd', st, long=0.24, r=0.076, at=-0.02, seed=20 + ord(q), rag=0.10, tone=ash.folds(9, 0.99))
        for i in range(5):
            k.ring('fore_' + q, 'rot', (0, 0, -0.145 - 0.018 * i), 0.050 - 0.0015 * i, 0.0105, rot=(0, 10 if i % 2 else -10, 0), line='binde' + q)
    for q, at, tilt, roll, seed in (('r', (0.30, -0.42, 1.16), 34, 16, 4), ('l', (0.38, 0.34, 1.02), 74, -14, 7)):
        n = 'katana_' + q
        k.joint(n, 'root', (0, 0, 1))
        south.katana(k, n, mat='heiss', long=0.90)
        u = np.linspace(0.02, 0.97, 24)
        ash.wulst(k, n, 'kern', np.stack([-0.085 * u ** 2 + 0.012, 0 * u, 0.05 + 0.85 * u], 1), 0.0085, line='klinge_k')
        for i, z in enumerate((0.30, 0.55, 0.78)):
            gear.flame(k, n, (-0.085 * (z / 0.9) ** 2, 0, z), high=0.10, wide=0.020, light=1.2, seed=seed + i, sparks=2)
        k.joints[n].location = at
        k.rot(n, tilt, roll=roll)
    h.pose(P(person.STAND, twist=-20, tilt=4, fr=(-0.30, 0, 0), fl=(0.30, 0, 0), z=-0.12, neck=0, head=-4, turn=16))
    grasp.hold(h, 'r', 'katana_r', -0.055, elbow=(-0.6, -0.9, 0.0))
    grasp.hold(h, 'l', 'katana_l', -0.055, elbow=(-0.4, 0.9, 0.0))
