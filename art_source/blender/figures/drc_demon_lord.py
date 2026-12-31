"""Daemonenfuerst: massiger Daemon mit Widderhoernern, Obsidianplatten, zerrissenen Schwingen und Feuer in der Brust, behaengt mit geraubtem Gold."""
import math

import numpy as np

import ash
import corpse
import demon
import gear
import grasp
import person
import surface
import void
from demon import horn, spike
from person import P

FILES = {'units/enemies/drc_demon_lord': 0}
SETUP = dict(ppm=140.0)
PORTRAIT = (0.16, 0.0, 2.12, 1.20)
PAINT = surface.brush(glow=('glut', 'flamme'), halo=0.85, fine=('zahn', 'kralle', 'dorn', 'horn', 'muenze', 'kette_g'), quiet=('zahn', 'kralle', 'dorn', 'muenze'), deep=(0.120, 0.050, 0.040), ink=np.array([0.085, 0.042, 0.035], np.float32))
S = 1.26


def build(k, variant):
    big, person.HEAD = person.HEAD, 1.24
    h = person.make(k, size=S)
    person.HEAD = big
    demon.mats(k)
    surface.cloth(k, 'flughaut', '#4a1a14', '#140605', '#8a3a26', soil=0, worn=0.8)
    surface.cloth(k, 'mantel', '#5a1f1c', '#1b0807', '#8f4236', second='#c99a3c', soil=0.5, worn=0.7)
    surface.studio(k, key=5.2, rim=5.0, ground='#5a2c18')
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    e = demon.body(k, h, hand_r='griff', hand_l='schale', nails=1.0)
    demon.ears(k, e, S, 0.12)
    demon.fangs(k, e, S * 1.07, 7, out=0.014)
    x, z = e[0] - 0.055 * S, e[2] + 0.060 * S
    for y in (-1, 1):  # Widderhoerner
        horn(k, 'head', [(x, y * 0.060 * S, z), (x - 0.03 * S, y * 0.17 * S, z + 0.13 * S), (x - 0.15 * S, y * 0.27 * S, z + 0.06 * S), (x - 0.10 * S, y * 0.32 * S, z - 0.11 * S), (x + 0.06 * S, y * 0.34 * S, z - 0.12 * S), (x + 0.15 * S, y * 0.36 * S, z - 0.01 * S)], 0.062 * S, rings='gold')
        horn(k, 'head', [(x + 0.055 * S, y * 0.030 * S, z - 0.01 * S), (x + 0.10 * S, y * 0.045 * S, z + 0.05 * S), (x + 0.09 * S, y * 0.050 * S, z + 0.12 * S)], 0.018 * S)
    # Brustplatte mit Feuer dahinter
    person.cuirass(k, h, 'brust', 'obsidian', hips + 0.22 * S, neck - 0.01, push=0.040)
    front = gear.Front(h, 0.050)
    c = neck - 0.215 * S
    k.ball('chest', 'glutkern', (0.200 * S, 0, c - b.head_of('chest')[2]), 0.050 * S, scale=(0.6, 0.75, 1.4), line='glut_k')
    for path, r in (([(0, c + 0.10), (0.02, c + 0.05), (-0.02, c - 0.05), (0.01, c - 0.13), (-0.03, c - 0.22)], 0.017), ([(0.02, c + 0.03), (0.09, c + 0.06), (0.14, c + 0.02), (0.20, c + 0.06)], 0.012),
                    ([(-0.02, c + 0.01), (-0.09, c + 0.05), (-0.15, c + 0.01), (-0.21, c + 0.07)], 0.012), ([(-0.01, c - 0.08), (-0.10, c - 0.10), (-0.16, c - 0.17)], 0.011), ([(0.01, c - 0.10), (0.10, c - 0.13), (0.15, c - 0.10)], 0.011)):
        front.line(k, 'glut_f', 'glut', path, r, tip=0.2)
    # Geraubtes Gold: Ketten mit Muenzen, Siegeln und Edelsteinen
    k.soft('stein', '#8c1f2a', '#2a060b', light='#e0606a', rough=0.15, spec=0.9)
    front.off = 0.070
    for deep, wide, count in ((0.16, 0.17, 7), (0.30, 0.19, 9)):
        t = np.linspace(-1, 1, 25)
        pts = np.stack([t * wide * S, neck - 0.02 * S - deep * S * (1 - t ** 2)], 1)
        front.line(k, 'kette_g', 'gold', pts, 0.0125, tip=1.0, steps=70)
        at, _ = front.at(*(np.stack([np.linspace(-0.8, 0.8, count) * wide * S, neck - 0.045 * S - deep * S * (1 - np.linspace(-0.8, 0.8, count) ** 2)], 0)))
        for i, p in enumerate(at - b.head_of('chest')):
            k.cyl('chest', 'gold', tuple(p), 0.030 if i != count // 2 else 0.052, 0.012, rot=(0, 82, 0), verts=18, line='muenze%d' % i)
        k.ball('chest', 'stein', tuple(at[count // 2] - b.head_of('chest') + [0.012, 0, 0]), 0.026, scale=(0.5, 1, 1), line='stein')
    # Guertel, Mantelreste, gestohlene Kronen am Guertel
    ash.drape(k, 'schurz', 'mantel', ash.around(k, 'hips', 0.200 * S, 0.220 * S, 0.05, 0.0, arc=(-178, 178)), 0.62 * S, st, rows=40, cols=90, rag=0.45, sway=0.04, tone=ash.folds(13, 0.97, lambda u, t: np.abs(t - 0.50) < 0.018), out=0.05, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.075), 0.208 * S, 0.036, line='guertel')
    k.cyl('hips', 'gold', (0.235 * S, 0, 0.07), 0.085, 0.03, rot=(0, 90, 0), line='schnalle')
    k.ball('hips', 'stein', (0.250 * S, 0, 0.07), 0.040, scale=(0.5, 1, 1), line='stein')
    for a in (-62, -98):
        q = math.radians(a)
        key = 'krone%d' % -a
        k.joint(key, 'hips', (0.235 * S * math.cos(q), 0.262 * S * math.sin(q), -0.05))
        k.rot(key, 0, roll=20)
        k.ring(key, 'gold', (0, 0, 0), 0.078, 0.014, line=key)
        for i in range(8):
            v = 2 * math.pi * i / 8
            void.rod(k, key, 'gold', (0.078 * math.cos(v), 0.078 * math.sin(v), 0), (0.090 * math.cos(v), 0.090 * math.sin(v), 0.085), 0.014, 0.003, line=key)
    for side, y in (('l', 1), ('r', -1)):
        at, tilt = (0, y * 0.045 * S, 0.02), (y * -14, 0, 0)
        k.ball('arm_' + side, 'obsidian', (0, y * 0.040 * S, 0.065 * S), 0.162 * S, scale=(1.05, 1, 0.8), rot=tilt, line='schulter' + side)
        for i in range(2):
            ash.plate(k, 'arm_' + side, 'obsidian', [((-0.055 - 0.06 * i) * S, (0.178 - 0.022 * i) * S, (0.174 - 0.022 * i) * S), ((0.03 - 0.06 * i) * S, (0.156 - 0.022 * i) * S, (0.152 - 0.022 * i) * S)], loc=at, rot=tilt, line='rand%d%s' % (i, side), trim='gold' if i == 0 else 'kante', trim_rows=(0,), trim_r=0.012)
        for w, up in ((-0.09, 0.30), (0.02, 0.38), (0.12, 0.30)):
            spike(k, 'arm_' + side, (w * S, y * 0.05 * S, 0.15 * S), (w * 1.5 * S, y * 0.15 * S, up * S), 0.046 * S)
        person.glyphs(k, 'arm_' + side, 'glut', (0, y * 0.040 * S, 0.02), (0.186 * S, 0.180 * S, 0.110 * S), [(-85, -12), (-45, -12)], r=0.009, size=20)
        ash.plate(k, 'fore_' + side, 'obsidian', [(0.03 * S, 0.092 * S, 0.090 * S), (-0.10 * S, 0.084 * S, 0.080 * S), (-0.235 * S, 0.060 * S, 0.058 * S)], line='schiene' + side, trim='gold', trim_r=0.010)
        for i in range(2):
            spike(k, 'fore_' + side, (-0.03, y * 0.07 * S, (-0.04 - 0.09 * i) * S), (-0.09, y * 0.17 * S, (0.03 - 0.09 * i) * S), 0.030)
        ash.plate(k, 'shin_' + side, 'obsidian', [(0.04 * S, 0.096 * S, 0.092 * S), (-0.12 * S, 0.092 * S, 0.088 * S), (-0.33 * S, 0.068 * S, 0.066 * S)], line='beinschiene' + side, trim='kante', trim_r=0.010, beak=0.12)
        spike(k, 'shin_' + side, (0.07 * S, 0, 0.03 * S), (0.18 * S, 0, 0.13 * S), 0.042 * S)
        # Schwingen: Arm, vier Finger, zerrissene Haut
        root, wrist = np.array([-0.17, y * 0.13, 0.22]), np.array([-0.46, y * 0.78, 0.86])
        tips = [np.array(t) * [1, y, 1] for t in ((-0.54, 1.62, 0.62), (-0.48, 1.58, 0.02), (-0.42, 1.20, -0.48), (-0.34, 0.68, -0.72), (-0.18, 0.13, -0.30))]
        void.rod(k, 'chest', 'horn', tuple(root), tuple(wrist), 0.060, 0.042, line='schwinge%d' % y, verts=10)
        spike(k, 'chest', wrist, wrist + [0.04, y * 0.03, 0.22], 0.042, 'horn')
        for i, t in enumerate(tips[:4]):
            void.rod(k, 'chest', 'horn', tuple(wrist), tuple(t), 0.030, 0.004, line='finger%d%d' % (y, i), verts=8)
        demon.membrane(k, 'chest', 'flughaut', wrist, tips, bay=0.22, rag=0.20, seed=5 + y, line='haut_w%d' % y)
    demon.tail(k, S, long=0.75, y=0.35)
    # Grosse Axt aus Obsidian mit gluehender Schneide
    k.joint('axt', 'root', (0, 0, 1))
    void.rod(k, 'axt', 'leder', (0, 0, -0.55), (0, 0, 0.86), 0.0225, line='schaft', verts=10)
    for z in (-0.52, 0.50, 0.84):
        k.cyl('axt', 'gold', (0, 0, z), 0.040, 0.05, line='zwinge')
    for y in (-1, 1):
        q = np.linspace(-1, 1, 15)
        back, edge = np.stack([0 * q + y * 0.03, 0.67 + 0.075 * q], 1), np.stack([y * (0.33 - 0.10 * q ** 2), 0.67 + 0.29 * q], 1)
        mid = (back + edge) / 2
        way = np.linalg.norm(edge - back, axis=1) / 2
        ash.blade(k, 'axt', 'obsidian', mid, np.stack([way, way], 1), thick=0.030, notch=0.0, line='blatt%d' % y)
        ash.wulst(k, 'axt', 'glut', [(x_, 0, z_) for x_, z_ in edge], 0.010, line='glut_s')
    spike(k, 'axt', (0, 0, 0.86), (0, 0, 1.08), 0.040)
    k.joints['axt'].location = (0.46, -0.64, 1.24)
    k.rot('axt', -4, roll=16)
    h.pose(P(person.STAND, z=-0.10, tilt=4, twist=-8, waist=6, chest=6, neck=-4, head=-8, turn=2, fr=(-0.26, 0, 0), fl=(0.28, 0, 0)))
    grasp.hold(h, 'r', 'axt', 0.0, elbow=(-0.7, -0.7, -0.3))
    grasp.turn(h, 'l', (0.52, 0.52, 1.36), (0.85, 0.10, 0.10), (0.05, -0.10, 0.99), elbow=(-0.5, 0.8, -0.3))
    k.joint('feuer', 'root', (0, 0, 1))
    grasp.set_at(k, 'feuer', grasp.palm_at(h, 'l', 0.04, 0.13))
    gear.flame(k, 'feuer', (0, 0, 0), high=0.36, wide=0.085, light=8.0)
