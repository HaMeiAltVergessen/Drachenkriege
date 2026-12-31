"""Lichtpriester: ein verblendeter Mensch, keine leere Ruestung. Weissgoldene Robe, leere weisse Augen, Haende, von denen Schwarzes Wasser tropft."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import person
import surface
import void
from person import P

FILES = {'units/enemies/myr_light_priest': 0}
SETUP = dict(ppm=208.0)
PORTRAIT = (0.05, 0.0, 1.58, 0.72)
PAINT = surface.brush(glow=('licht', 'leer'), halo=0.75, fine=('strahl', 'borte', 'kranz', 'tropf'), quiet=('strahl', 'kranz'))


def build(k, variant):
    h = person.make(k, size=0.98, skin='#c7a896', shade='#6a4d47', light='#efdbcd')
    surface.studio(k, key=4.8, sky='#a6abb6')
    gold = lambda u, q: np.maximum(np.abs(q - 0.95) < 0.022, np.abs(q - 0.89) < 0.008) * 1.0
    edge = lambda u, q: np.maximum(gold(u, q), np.maximum(u < 0.05, u > 0.95)) * 1.0
    surface.cloth(k, 'robe', '#d9d2c2', '#7d7464', '#fffaf0', second='#c08f34', soil=0.05, worn=0.1, crease=0.3)
    surface.cloth(k, 'stola', '#c79a45', '#5c3f16', '#f3d791', second='#fff6dc', soil=0.0, worn=0.1)
    surface.steel(k, 'gold', '#cfa24a', '#5f421a', '#ffe9a8', dents=0.2, scale=12)
    k.soft('schleim', '#0b0b10', '#030305', light='#2a2a36', rough=0.10, spec=1.0)
    k.glow('leer', '#fbfbf4', 1.5)
    k.glow('licht', '#ffe9a0', 1.8)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'schale')
    person.face(k, h, iris='leer')
    person.gaze(k, h, 'leer', 0.95)
    e = clan.eye_at(h)
    # Schwarzes Wasser rinnt unter den Augen hervor
    for y in (-1, 1):
        for i, (dy, long) in enumerate(((0.030, 0.085), (0.042, 0.050))):
            pts = [(e[0] + (0.016 - 0.10 * t) * s, y * (dy + 0.012 * t) * s, e[2] - (0.012 + long * t) * s) for t in np.linspace(0, 1, 5)]
            ash.wulst(k, 'head', 'schleim', pts, 0.0036 * s, line='tropf_a')
    person.coat(k, h, 'robe', 'robe', None)
    gear.boots(k, h, 'stola', 'gold', top=0.35)
    person.hands(k, h, 'schleim')
    person.cuirass(k, h, 'brust', 'robe', hips - 0.02, neck - 0.02, push=0.032)
    ash.drape(k, 'rock', 'robe', ash.around(k, 'hips', 0.212 * s, 0.232 * s, 0.05, 0.0, arc=(-179, 179)), 0.96 * s, st, rows=54, cols=120, rag=0.02, sway=0.05, tone=ash.folds(21, 0.99, gold), out=0.04, seed=3)
    for y in (-1, 1):  # Stola ueber beide Schultern bis zum Knie
        ash.drape(k, 'stola%d' % y, 'stola', ash.around(k, 'hips', 0.222 * s, 0.240 * s, 0.09, 0.0, arc=sorted((y * 6, y * 32))), 0.66 * s, st, rows=44, cols=16, rag=0.02, sway=0.04, tone=ash.folds(3, 0.98, edge), out=0.08, seed=6 + y)
    front = gear.Front(h, 0.046)
    for y in (-1, 1):
        front.line(k, 'stola_o', 'stola', [(y * 0.110 * s, neck - 0.03 * s), (y * 0.080 * s, neck - 0.22 * s), (y * 0.070 * s, hips + 0.08 * s)], 0.036, flat=0.24, tip=1.0, steps=40)
    k.ring('hips', 'gold', (0.004, 0, 0.090), 0.196 * s, 0.013, line='guertel')
    for side in 'rl':  # weite Aermel, Saum schon schwarz getraenkt
        ash.drape(k, 'aermel' + side, 'robe', ash.around(k, 'fore_' + side, 0.078 * s, 0.078 * s, -0.05, arc=(-179, 179)), 0.34 * s, st, rows=24, cols=44, rag=0.10, sway=0.03, tone=ash.folds(9, 0.98, gold), out=0.0, seed=20 + ord(side))
    ash.drape(k, 'umhang', 'robe', ash.around(k, 'chest', 0.170 * s, 0.220 * s, 0.25, -0.02, arc=(96, 264)), 1.18 * s, st, rows=48, cols=66, rag=0.03, sway=0.06, tone=ash.folds(11, 0.99, edge), out=-0.14, seed=8)
    ash.drape(k, 'kragen', 'stola', ash.around(k, 'chest', 0.135 * s, 0.178 * s, 0.290, 0.0, arc=(-179, 179)), 0.15, st, rows=18, cols=90, rag=0.02, sway=0.015, tone=ash.folds(13, 0.98, gold), out=0.24, seed=7)
    ash.plate(k, 'neck', 'robe', [(0.065 * s, 0.092 * s, 0.090 * s), (0.005, 0.090 * s, 0.092 * s), (-0.040 * s, 0.120 * s, 0.132 * s)], loc=(0.008, 0, 0), line='halskragen', trim='gold', trim_rows=(0,), trim_r=0.007)
    # Haube mit Strahlenkranz dahinter
    rows = [(e[2] + 0.180, 0.012, 0.012, -0.060), (e[2] + 0.158, 0.082, 0.078, -0.034), (e[2] + 0.098, 0.142, 0.130, -0.004), (e[2] + 0.02, 0.160, 0.148, 0.002), (e[2] - 0.08, 0.152, 0.150, -0.01), (e[2] - 0.18, 0.150, 0.168, -0.02)]
    rows = [(z, x * s, y * s, o) for z, x, y, o in rows]
    ash.hood(k, 'head', 'robe', rows, arc=(56, 304), thick=0.016, line='haube', folds=5, lumpy=0.03, seed=5)
    ash.hood(k, 'head', 'robe', [(z, x * 1.03, y, o) for z, x, y, o in rows[:3]], thick=0.016, line='haube', folds=5, lumpy=0.02, seed=5)
    for a, c in zip(rows[2:], rows[3:]):  # Goldsaum
        for v in (-1, 1):
            q = math.radians(56 * v)
            void.rod(k, 'head', 'gold', (a[3] + a[1] * math.cos(q), a[2] * math.sin(q), a[0]), (c[3] + c[1] * math.cos(q), c[2] * math.sin(q), c[0]), 0.011, 0.011, line='borte', verts=8)
    ash.wulst(k, 'head', 'gold', [(rows[2][3] + rows[2][1] * 1.04 * math.cos(q), rows[2][2] * 1.02 * math.sin(q), rows[2][0]) for q in np.radians(np.linspace(-56, 56, 11))], 0.011, line='borte')
    k.ball('head', 'gold', (e[0] + 0.052 * s, 0, e[2] + 0.098), 0.024 * s, scale=(0.5, 1, 1), line='stirn')
    k.joint('kranz', 'head', (e[0] - 0.200 * s, 0, e[2] + 0.05 * s))
    k.ring('kranz', 'gold', (0, 0, 0), 0.225 * s, 0.0105, rot=(0, 90, 0), line='kranz')
    for i in range(16):
        a = 2 * math.pi * i / 16
        r = (0.345 if i % 2 == 0 else 0.290) * s
        void.rod(k, 'kranz', 'gold', (0, 0.225 * s * math.cos(a), 0.225 * s * math.sin(a)), (0, r * math.cos(a), r * math.sin(a)), 0.012, 0.002, line='strahl')
    # Stab mit Lichtscheibe
    k.joint('stab', 'root', (0, 0, 1))
    void.rod(k, 'stab', 'gold', (0, 0, -1.02), (0, 0, 0.66), 0.0155, line='stab', verts=10)
    k.ring('stab', 'gold', (0, 0, 0.80), 0.120, 0.013, rot=(0, 90, 0), line='kranz_s')
    k.ball('stab', 'licht', (0, 0, 0.80), 0.058, line='licht')
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        void.rod(k, 'stab', 'gold', (0, 0.12 * math.cos(a), 0.80 + 0.12 * math.sin(a)), (0, 0.19 * math.cos(a), 0.80 + 0.19 * math.sin(a)), 0.011, 0.002, line='strahl')
    k.joints['stab'].location = (0.20, -0.52, 1.06)
    k.rot('stab', 2, roll=3, twist=-40)
    h.pose(P(person.STAND, twist=-4, tilt=0, waist=0, chest=-2, neck=-2, head=-6, z=-0.02, fr=(-0.03, 0, 0), fl=(0.07, 0, 0), turn=2))
    grasp.hold(h, 'r', 'stab', 0.06, elbow=(-0.6, -0.8, -0.1))
    grasp.turn(h, 'l', (0.44, 0.30, 1.20), (0.88, -0.15, 0.10), (0.0, -0.15, 1.0), elbow=(-0.3, 0.7, -0.4))
    # Es tropft von beiden Haenden
    k.joint('nass', 'root', (0, 0, 0))
    grasp.set_at(k, 'nass', grasp.palm_at(h, 'l', 0.04, 0.0))
    for x, y, long in ((0.05, -0.040, 0.30), (0.00, -0.052, 0.19), (0.085, 0.0, 0.24), (-0.03, 0.045, 0.14)):
        void.rod(k, 'nass', 'schleim', (x, y, 0.01), (x, y, -long), 0.0130, 0.0045, line='tropf', verts=8)
        k.ball('nass', 'schleim', (x, y, -long - 0.02), 0.0145, scale=(1, 1, 1.5), line='tropf')
    for z, a in ((-0.02, 0.4), (-0.10, 2.2), (-0.20, -1.2)):  # am Stab hinab
        void.rod(k, 'stab', 'schleim', (0.012 * math.cos(a), 0.012 * math.sin(a), z), (0.015 * math.cos(a), 0.015 * math.sin(a), z - 0.24), 0.0110, 0.0050, line='tropf', verts=8)
    gear.glow_lamp(k, 'stab', (0.10, -0.10, 0.80), '#ffe2a0', 4.0)
