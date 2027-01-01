"""Ibraham nach dem gemalten Portraet: graues Haar und Vollbart, verbeulter Stahlpanzer mit Messingnieten, grauer Umhang, kantiger Holzschild mit Eisenrahmen, Schwert. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import clan
import gear
import grasp
import person
import south
import void
from person import P

FILES = {'units/heroes/aza_ibraham': 0}
SETUP = dict(ppm=208.0)
PAINT = south.paint(fine=('brett',))


def shield(k):
    """Kantiger Setzschild: Bretter, Eisenrahmen, Querbaender, Buckel; viele Kerben."""
    k.joint('schild', 'root', (0, 0, 1))
    w, t = 0.30, 0.46
    rim = [(-w, -t * 0.72), (0, -t), (w, -t * 0.72), (w, t * 0.90), (w * 0.6, t), (-w * 0.6, t), (-w, t * 0.90)]
    ash.slab(k, 'schild', 'holz', rim, 0.0, 0.045, line='brett')
    for v in (-0.20, -0.10, 0.0, 0.10, 0.20):
        void.rod(k, 'schild', 'schlitz', (0.004, v, -t * 0.80), (0.004, v, t * 0.95), 0.0055, line='fuge')
    for (y0, z0), (y1, z1) in zip(rim, rim[1:] + rim[:1]):
        void.rod(k, 'schild', 'stahl', (-0.015, y0, z0), (-0.015, y1, z1), 0.034, line='rand', verts=8)
        k.ball('schild', 'gold', (0.022, y0 * 0.98, z0 * 0.98), 0.015, line='niete')
    for z in (-0.20, 0.24):
        k.box('schild', 'stahl', (0.006, 0, z), (0.018, 2 * w, 0.070), bevel=0.004, line='band%d' % (z > 0))
        for v in (-0.22, -0.10, 0.10, 0.22):
            k.ball('schild', 'gold', (0.018, v, z), 0.013, line='niete')
    k.ring('schild', 'stahl', (0.006, 0, 0.02), 0.120, 0.018, rot=(0, 90, 0), line='buckelring')
    k.ball('schild', 'stahl', (0.006, 0, 0.02), 0.095, scale=(0.8, 1, 1), line='buckel')
    rng = np.random.default_rng(3)
    for i in range(9):  # Hiebe
        y, z, d = rng.uniform(-0.22, 0.22), rng.uniform(-0.36, 0.38), rng.uniform(-0.07, 0.07)
        void.rod(k, 'schild', 'schlitz', (0.006, y, z), (0.006, y + d, z + 0.08), 0.0075, 0.002, line='hieb')
    clan.back_grip(k, 'schild')


def build(k, variant):
    h = south.build(k, size=1.02, top='kette', skin=('#a37555', '#4a2c1f', '#d2a683'), hair=('#85817b', '#33302d', '#d5d1c9'), beard=0.085, mane=dict(sides=0.10, back=0.20, cap=0.13, brow=0.0, loose=18, swept=0.95),
                    tone=lambda h: south.face_cuts(h, (((-0.050, 0.030), (-0.030, -0.035)), ((0.050, 0.075), (0.030, 0.045)))) * 0.7, mark='#d9a88c', stahl=('#74757a', '#3a2c24', '#dcdad6'), tuch=('#56585c', '#1c1d20', '#8a8c90'), gold=('#a87e3c', '#4a3014', '#e8c98a'))
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    person.cuirass(k, h, 'brust', 'stahl', hips + 0.07, neck - 0.01, push=0.044)
    front = gear.Front(h, 0.056)
    for z in (neck - 0.065, neck - 0.27, hips + 0.13):
        front.line(k, 'borte', 'kante', [(-0.17, z + 0.012), (0, z - 0.012), (0.17, z + 0.012)], 0.0085, tip=1.0, steps=30)
        for y in np.linspace(-0.15, 0.15, 7):
            front.line(k, 'niete', 'gold', [(y, z - 0.026), (y, z - 0.020)], 0.0095, tip=0.9)
    front.line(k, 'grat', 'kante', [(0, neck - 0.09), (0, hips + 0.14)], 0.0095, tip=0.8)
    ash.plate(k, 'neck', 'stahl', [(0.035, 0.112, 0.115), (-0.030, 0.120, 0.135)], loc=(0.010, 0, 0), line='halsberge', trim='kante', trim_rows=(0,), trim_r=0.008)
    clan.pauldrons(k, h, r=0.142, count=3)
    south.lames(k, 'hips', 'stahl', 0.06, 3, 0.190, 0.208, high=0.090, flare=0.014, trim='kante', line='schurz')
    south.robe(k, h, 'tuch', long=0.50, rx=0.170, ry=0.190, z=0.0, rag=0.4, out=0.06)
    k.ring('hips', 'leder', (0.005, 0, 0.085), 0.196, 0.026, line='guertel')
    south.bracers(k, h, 'stahl', 'kante')
    for q in 'lr':
        ash.plate(k, 'shin_' + q, 'stahl', [(0.05, 0.085, 0.082), (-0.10, 0.088, 0.083), (-0.30, 0.068, 0.066)], arc=(-110, 110), line='beinschiene' + q, trim='kante', trim_r=0.007, beak=0.12)
    south.cape(k, h, 'tuch', long=1.16, rag=0.35, out=-0.16, holes=0.008, arc=(72, 288), ry=0.245)
    south.scarf(k, h, 'tuch', long=0.0, rolls=2, high=0.05)
    beads = np.array([(-0.13, neck - 0.07), (-0.05, neck - 0.19), (0.05, neck - 0.19), (0.13, neck - 0.07)])
    south.beads(k, h, 'kante', beads, r=0.012, count=18, off=0.075)
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'klinge', 'kante', 'leder', long=0.92, wide=0.040, hilt=0.19, guard=0.13, notch=0.25, waist=0.2)
    for i in range(5):
        k.ring('schwert', 'leder', (0, 0, 0.015 - 0.030 * i), 0.0195, 0.0050, rot=(0, 16, 0), line='heft')
    shield(k)
    k.joints['schild'].location = (0.42, 0.24, 0.90)
    k.rot('schild', -5, twist=-8)
    k.joints['schwert'].location = (0.16, -0.48, 1.02)
    k.rot('schwert', 36, roll=14)
    h.pose(P(person.STAND, twist=-12, tilt=3, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.075, neck=0, head=-3, turn=4))
    grasp.hold(h, 'r', 'schwert', -0.045, elbow=(-0.8, -0.5, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
