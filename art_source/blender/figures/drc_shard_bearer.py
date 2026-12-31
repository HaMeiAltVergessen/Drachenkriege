"""Az Ar Gull, vom Feuer Verschlungener: Drachenjuenger, fast noch ein Mensch. Verkohlte Haut mit Glutrissen, Reste einer Kutte, zwei lange Klauen."""
import math

import numpy as np

import ash
import demon
import gear
import grasp
import person
import surface
import void
from person import P

FILES = {'units/enemies/drc_shard_bearer': 0}
SETUP = dict(ppm=212.0)
PORTRAIT = (0.20, 0.0, 1.38, 0.72)
PAINT = surface.brush(glow=('glut', 'flamme'), halo=0.75, fine=('zahn', 'kralle', 'dorn', 'kette_k', 'zeichen'), quiet=('zahn', 'kralle'), deep=(0.080, 0.045, 0.040), ink=np.array([0.060, 0.038, 0.034], np.float32))


def talons(k, b, side, rest, long=0.19):
    """Lange geschwungene Klauen an drei Fingern und Daumen, aus Obsidian mit gluehender Schneide."""
    back = np.linalg.inv(b.bind['hand_' + side])
    flat, now = b.v + rest * b.size, b.v + b.open
    for n, size in (('thumb', 0.62), ('index', 1.0), ('middle', 1.08), ('ring', 0.98), ('pinky', 0.72)):
        base, tip = b.bone['%s_03_%s' % (n, side)]
        i, j = (np.argmin(np.linalg.norm(flat - p, axis=1)) for p in (base, tip))
        way = demon.unit(now[j] - now[i])
        pts = [now[j] + way * long * size * t for t in np.linspace(-0.06, 1, 7)]
        curl = demon.unit(np.cross(way, np.array([0, 1.0, 0]))) * (0.10 * long)
        pts = [(back @ [*(p + curl * math.sin(math.pi * t)), 1])[:3] for p, t in zip(pts, np.linspace(0, 1, 7))]
        for i in range(6):
            void.rod(k, 'hand_' + side, 'obsidian', tuple(pts[i]), tuple(pts[i + 1]), 0.0230 * (1 - (i / 6.4) ** 1.6), 0.0230 * (1 - ((i + 1) / 6.4) ** 1.6), line='kralle_%s%s' % (n, side), verts=7)


def build(k, variant):
    h = person.make(k, size=0.98, kind=person.Person)
    demon.mats(k, tones=('#332a28', '#0d0908', '#6f5f58'), hot=2.8)
    surface.studio(k, key=5.0, rim=5.0, ground='#5a2c18')
    surface.cloth(k, 'kutte', '#5b241c', '#1a0806', '#8f4a34', second='#0f0a09', soil=0.7, worn=0.9)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    demon.burnt(b, cell=0.085, amount=0.75)
    b.tone[:, 2] = np.maximum(b.tone[:, 2], (b.of['head'] > 0.6) * (b.v[:, 2] > 0) * demon.ash.cracks(b.v, 0.110 * s, 0.0050 * s, 5) * 0.75)
    rest = b.open.copy() / s
    grasp.fingers(b, 'schale', 'schale')
    person.face(k, h, iris='glut', keep=np.ones(len(b.v), bool))
    person.gaze(k, h, 'glutkern', 0.70)
    for side in 'rl':
        talons(k, b, side, rest)
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')
    # Kapuze: verbrannt, nur der hintere Teil steht noch
    rows = [(e[2] + 0.165, 0.012, 0.012, -0.055), (e[2] + 0.145, 0.082, 0.078, -0.030), (e[2] + 0.095, 0.138, 0.126, -0.004), (e[2] + 0.02, 0.156, 0.144, 0.0), (e[2] - 0.08, 0.150, 0.148, -0.01), (e[2] - 0.17, 0.150, 0.165, -0.02)]
    rows = [(z, x * s, y * s, o) for z, x, y, o in rows]
    ash.hood(k, 'head', 'kutte', rows, arc=(66, 294), thick=0.014, line='kapuze', folds=6, lumpy=0.08, seed=5)
    ash.hood(k, 'head', 'kutte', [(z, x * 1.03, y, o) for z, x, y, o in rows[:3]], thick=0.014, line='kapuze', folds=6, lumpy=0.05, seed=5)
    char = lambda u, q: np.clip((q - 0.62) * 3.0, 0, 1)
    ash.drape(k, 'schulter', 'kutte', ash.around(k, 'chest', 0.140 * s, 0.185 * s, 0.290, 0.0, arc=(-150, 178)), 0.27, st, rows=30, cols=100, rag=0.75, sway=0.03, tone=ash.folds(15, 0.98, char), out=0.20, seed=7, holes=0.03)
    ash.drape(k, 'kutte_u', 'kutte', ash.around(k, 'hips', 0.178 * s, 0.198 * s, 0.06, 0.0, arc=(-178, 178)), 0.86 * s, st, rows=50, cols=110, rag=0.72, sway=0.06, tone=ash.folds(13, 0.98, char), out=0.0, seed=4, holes=0.02)
    ash.drape(k, 'ruecken', 'kutte', ash.around(k, 'chest', 0.160 * s, 0.200 * s, 0.24, -0.02, arc=(110, 250)), 0.90 * s, st, rows=44, cols=60, rag=0.65, sway=0.10, tone=ash.folds(9, 0.98, char), out=-0.45, seed=8, holes=0.03)
    k.ring('hips', 'leder', (0.003, 0, 0.075), 0.180 * s, 0.018, line='strick')
    void.rod(k, 'hips', 'leder', (0.185 * s, 0.03, 0.07), (0.200 * s, 0.04, -0.20), 0.013, 0.010, line='strick')
    # Brandmal auf der Brust: Drachenauge, dort soll einmal ein Splitter sitzen
    front = gear.Front(h, 0.006)
    c = np.array([0.0, neck - 0.235 * s])
    t = np.linspace(-1, 1, 11)
    for v in (-1, 1):
        front.line(k, 'zeichen', 'glut', np.stack([c[0] + 0.075 * s * t, c[1] + v * 0.034 * s * (1 - t ** 2)], 1), 0.0062, tip=0.6)
    front.line(k, 'zeichen', 'glutkern', [(0, c[1] + 0.034 * s), (0, c[1] - 0.034 * s)], 0.0085, tip=0.3)
    for a in range(5):
        q = math.radians(180 + 36 * a + 18)
        front.line(k, 'zeichen', 'glut', [(0.060 * s * math.cos(q), c[1] + 0.048 * s * math.sin(q)), (0.105 * s * math.cos(q), c[1] + 0.105 * s * math.sin(q))], 0.0050, tip=0.2)
    h.pose(P(person.STAND, x=0.0, z=-0.17, tilt=18, waist=10, chest=8, twist=-16, neck=-10, head=-18, turn=10, fr=(-0.38, 0.04, 24), fl=(0.30, 0, 0)))
    grasp.turn(h, 'r', (0.22, -0.60, 1.18), (0.70, -0.10, 0.62), (0.55, 0.55, -0.55), elbow=(-0.7, -0.8, -0.1))
    grasp.turn(h, 'l', (0.62, 0.30, 0.92), (0.88, -0.15, -0.22), (0.10, -0.75, -0.60), elbow=(-0.4, 0.9, 0.1))
    gear.flame(k, 'chest', (-0.16, 0.10, 0.27), high=0.20, wide=0.045, light=3.0, sparks=8)
