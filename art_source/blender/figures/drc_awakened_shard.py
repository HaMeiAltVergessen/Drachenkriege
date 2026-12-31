"""Ke Baché, Halbdaemon: hochgewachsen, elegant und voll geruestet. Geschwungene Hoerner, Schuppen, Echsenbeine, Schweif, Gleve mit gluehender Schneide."""
import math

import numpy as np

import ash
import demon
import gear
import grasp
import person
import surface
import void
from demon import horn, spike
from person import P

FILES = {'units/enemies/drc_awakened_shard': 0}
SETUP = dict(ppm=182.0)
PORTRAIT = (0.05, 0.0, 1.80, 0.74)
PAINT = surface.brush(glow=('glut', 'flamme'), halo=0.70, fine=('horn', 'zahn', 'kralle', 'ranke', 'schuppe', 'borte'), quiet=('zahn', 'kralle', 'ranke'), deep=(0.080, 0.045, 0.050), ink=np.array([0.060, 0.036, 0.040], np.float32))


def glaive(k):
    k.joint('gleve', 'root', (0, 0, 1))
    void.rod(k, 'gleve', 'schaft', (0, 0, -0.98), (0, 0, 0.66), 0.0170, line='schaft', verts=10)
    void.rod(k, 'gleve', 'gold', (0, 0, -0.98), (0, 0, -1.12), 0.024, 0.002, line='schuh')
    for z in (-0.30, 0.30, 0.64):
        k.cyl('gleve', 'gold', (0, 0, z), 0.026, 0.030, line='zwinge')
    q = np.linspace(0, 1, 22)
    x = 0.02 + 0.16 * q ** 2.0 - 0.03 * np.sin(math.pi * q)
    front, back = np.interp(q, [0, 0.12, 0.6, 1], [0.030, 0.062, 0.060, 0.002]), np.interp(q, [0, 0.12, 0.6, 1], [0.030, 0.026, 0.022, 0.002])
    ash.blade(k, 'gleve', 'klinge', np.stack([x, 0.64 + 0.62 * q], 1), np.stack([back, front], 1), thick=0.014, line='klinge')
    ash.wulst(k, 'gleve', 'glut', [(a + b, 0, 0.64 + 0.62 * c) for a, b, c in zip(x[2:], front[2:], q[2:])], 0.0062, line='glut_s')
    ash.wulst(k, 'gleve', 'klinge', [(-0.01, 0, 0.72), (-0.09, 0, 0.75), (-0.12, 0, 0.84)], 0.012, line='dorn')


def build(k, variant):
    h = person.make(k, size=1.10, kind=person.Woman)
    demon.mats(k, tones=('#8d5a4c', '#33160f', '#cf9a84'), hot=1.6)
    surface.studio(k, key=5.0, rim=5.4, ground='#5a2c18')
    surface.steel(k, 'ruestung', '#35303a', '#120d10', '#a3959c', dents=0.25, scale=8, amount=0.7)
    surface.steel(k, 'klinge', '#6f6a70', '#2a2022', '#e8dcd8', dents=0.15, amount=0.4)
    surface.steel(k, 'schaft', '#7a2a24', '#260a08', '#c4685a', dents=0.2, amount=0.5)
    surface.cloth(k, 'seide', '#6d1420', '#22050a', '#a93040', second='#c08a34', soil=0.05, worn=0.25)
    surface.cloth(k, 'hose', '#2b2226', '#0d090b', '#574850', soil=0.0)
    surface.locks(k, 'haar', '#2b1d22', '#0c0709', '#6d4a4e')
    demon.scaly(k, 'schuppen', '#5b2a26', '#190807', '#a8604c', 20.0)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    # Feine Glutrisse nur an Schlaefen und Hals
    heat = ash.cracks(b.v, 0.050 * s, 0.0060 * s, 4)
    b.tone[:, 2] = heat * np.clip((np.abs(b.v[:, 1]) - 0.055 * s) * 40, 0, 1) * (b.of['head'] + b.of['neck'] > 0.5) * 0.8
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='glut')
    person.gaze(k, h, 'glutkern', 0.62)
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')
    gear.mane(k, h, 'haar', sides=0.42, back=0.62, cap=0.12, loose=18, swept=1.0)
    x, z = e[0] - 0.050 * s, e[2] + 0.080 * s
    for y in (-1, 1):  # lange Hoerner, in einem Schwung nach hinten und oben
        horn(k, 'head', [(x, y * 0.050 * s, z), (x - 0.05 * s, y * 0.105 * s, z + 0.09 * s), (x - 0.20 * s, y * 0.165 * s, z + 0.13 * s), (x - 0.33 * s, y * 0.190 * s, z + 0.19 * s), (x - 0.38 * s, y * 0.170 * s, z + 0.30 * s)], 0.036 * s, rings='gold')
        void.rod(k, 'head', 'haut', (e[0] - 0.085 * s, y * 0.082 * s, e[2] - 0.015 * s), (e[0] - 0.155 * s, y * 0.185 * s, e[2] + 0.055 * s), 0.024 * s, 0.002, line='ohr%d' % y, verts=8)
    # Geschlossene Ruestung: Harnisch, hoher Kragen, Schulterplatten
    person.coat(k, h, 'hose', 'schuppen', None)
    feet = sum(b.of[j + q] for j in ('foot_', 'toe_', 'shin_') for q in 'lr') > 0.5
    ash.garment(k, 'fuesse', 'schuppen', b, feet & (b.whole[0][:, 2] < 0.30), None, rounds=1, push=0.004)
    person.cuirass(k, h, 'brust', 'ruestung', hips + 0.06 * s, neck - 0.010, push=0.036)
    ash.plate(k, 'neck', 'ruestung', [(0.055 * s, 0.092 * s, 0.092 * s), (0.005, 0.090 * s, 0.096 * s), (-0.045 * s, 0.135 * s, 0.150 * s)], loc=(0.006, 0, 0), arc=(14, 346), line='halsberge', trim='gold', trim_rows=(0, 2), trim_r=0.007)
    front, t = gear.Front(h, 0.048), np.linspace(0, 1, 9)
    for y in (-1, 1):
        front.line(k, 'borte', 'gold', np.stack([y * 0.15 * s * t, neck + (-0.30 + 0.12 * t ** 1.5) * s], 1), 0.0080, tip=1.0)
        front.line(k, 'borte', 'gold', np.stack([y * 0.13 * s * t, neck + (-0.42 + 0.09 * t ** 1.5) * s], 1), 0.0070, tip=1.0)
        front.vine(k, 'gold', (y * 0.070 * s, neck - 0.185 * s), 0.052 * s, y)
    front.line(k, 'grat', 'ruestung', [(0, neck - 0.08 * s), (0, hips + 0.12 * s)], 0.012, tip=0.8)
    front.line(k, 'glut_f', 'glut', [(0, neck - 0.17 * s), (0.012, neck - 0.215 * s), (0, neck - 0.26 * s)], 0.0100, tip=0.2)
    # Lange Schoesse aus Seide, vorn offen, damit man die Beine sieht
    stain = lambda u, q: np.maximum(np.abs(q - 0.93) < 0.018, np.maximum(u < 0.035, u > 0.965)) * 1.0
    ash.drape(k, 'schoss_h', 'seide', ash.around(k, 'hips', 0.178 * s, 0.196 * s, 0.08, 0.0, arc=(62, 298)), 0.98 * s, st, rows=54, cols=90, rag=0.08, sway=0.09, tone=ash.folds(11, 0.98, stain), out=-0.20, seed=4)
    ash.drape(k, 'schoss_v', 'seide', ash.around(k, 'hips', 0.196 * s, 0.206 * s, 0.07, 0.0, arc=(-20, 20)), 0.72 * s, st, rows=44, cols=26, rag=0.06, sway=0.04, tone=ash.folds(3, 0.98, stain), out=0.05, seed=6)
    for i, a in enumerate((-46, 46, -80, 80)):
        ash.plate(k, 'hips', 'ruestung', [(-0.200 * s, 0.232 * s, 0.248 * s), (-0.05 * s, 0.216 * s, 0.232 * s), (0.055 * s, 0.186 * s, 0.202 * s)], arc=(a - 17, a + 17), loc=(0.003, 0, 0), line='tassette%d' % i, trim='gold', trim_r=0.0065)
    k.ring('hips', 'gold', (0.003, 0, 0.085), 0.180 * s, 0.015, line='guertel')
    k.ball('hips', 'glutkern', (0.198 * s, 0, 0.085), 0.026, scale=(0.5, 1, 1.2), line='glut_g')
    k.ring('hips', 'gold', (0.200 * s, 0, 0.085), 0.030, 0.007, rot=(0, 90, 0), line='fassung')
    for side, y in (('l', 1), ('r', -1)):
        at, tilt = (0, y * 0.016 * s, 0.010), (y * -14, 0, 0)
        for i in range(3):
            r = (0.114 - 0.012 * i) * s
            ash.plate(k, 'arm_' + side, 'ruestung', [((-0.045 - 0.052 * i) * s, r * 1.08, r * 1.06), ((0.030 - 0.052 * i) * s, r * 0.94, r * 0.92), ((0.075 - 0.052 * i) * s, r * 0.55, r * 0.52)], loc=at, rot=tilt, line='schulter%d%s' % (i, side), trim='gold', trim_rows=(0,), trim_r=0.0065)
        spike(k, 'arm_' + side, (-0.01, y * 0.05 * s, 0.075 * s), (-0.07 * s, y * 0.15 * s, 0.23 * s), 0.026 * s, 'ruestung')
        ash.plate(k, 'fore_' + side, 'ruestung', [(-0.005 * s, 0.070 * s, 0.068 * s), (-0.10 * s, 0.060 * s, 0.058 * s), (-0.225 * s, 0.047 * s, 0.045 * s)], line='schiene' + side, trim='gold', trim_r=0.0065)
        spike(k, 'fore_' + side, (-0.045, y * 0.03, -0.02 * s), (-0.12 * s, y * 0.06, 0.09 * s), 0.018 * s, 'ruestung')
        # Echsenbein: Schiene, Sporn an der Ferse, Krallen
        ash.plate(k, 'shin_' + side, 'ruestung', [(0.050 * s, 0.076 * s, 0.072 * s), (-0.10 * s, 0.078 * s, 0.074 * s), (-0.24 * s, 0.062 * s, 0.060 * s)], arc=(-105, 105), line='beinschiene' + side, trim='gold', trim_r=0.007, beak=0.16)
        spike(k, 'shin_' + side, (-0.045 * s, 0, -0.33 * s), (-0.19 * s, 0, -0.24 * s), 0.024 * s, 'horn')
        for i in (-1, 0, 1):
            k.cyl('toe_' + side, 'zahn', (0.095 * s, 0.032 * i * s, -0.010), 0.0185 * s, 0.115 * s, r2=0.002, rot=(0, 106, 10 * i), verts=7, line='kralle_f')
    person.hands(k, h, 'ruestung')
    tail = demon.curve([(-0.10 * s, 0, 0.0), (-0.34 * s, 0.05, -0.22 * s), (-0.60 * s, 0.22, -0.55 * s), (-0.86 * s, 0.45, -0.62 * s), (-1.02 * s, 0.52, -0.36 * s)], 18)
    for i in range(17):
        r0, r1 = (0.070 * (1 - i / 18.5)) * s, (0.070 * (1 - (i + 1) / 18.5)) * s
        void.rod(k, 'hips', 'schuppen', tuple(tail[i]), tuple(tail[i + 1]), r0, r1, line='schwanz', verts=11)
        if i % 2 == 0:
            spike(k, 'hips', tail[i] + [0, 0, r0 * 0.7], tail[i] + [-0.05, 0, r0 + 0.055 * (1 - i / 20)], 0.014, 'horn')
    glaive(k)
    k.joints['gleve'].location = (0.12, -0.66, 1.24)
    k.rot('gleve', 6, roll=9)
    h.pose(P(person.STAND, x=0.0, z=0.015, tilt=2, waist=2, chest=-1, twist=-10, neck=2, head=-4, turn=6, fr=(-0.20, 0.10, 42), fl=(0.18, 0.09, 38)))
    grasp.hold(h, 'r', 'gleve', 0.02, elbow=(-0.7, -0.8, -0.1))
    grasp.turn(h, 'l', (0.30, 0.42, 1.10), (0.70, 0.05, -0.62), (0.10, -0.60, -0.70), elbow=(-0.5, 0.8, -0.1))
