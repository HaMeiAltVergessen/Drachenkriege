"""Mak'gorax nach dem gemalten Bild (raw/makgorax.jpeg): kahler, vernarbter Menschenleib auf einem Skorpion, Maul in der Brust, Glutauge im Bauch,
Klingenschwingen, Krallenhaende, acht Beine, Stachel. Obsidian und Rost, Glut in den Rissen."""
import math

import numpy as np

import ash
import gear
import grasp
import hero
import person
import surface
import void
from skin import unit

FILES = {'units/enemies/drc_makgorax': 0}
SETUP = dict(ppm=104.0, yaw=45.0)
PORTRAIT = (0.42, 0.0, 2.02, 1.10)
PAINT = surface.brush(glow=('glut',), halo=0.85, fine=('zahn', 'dorn', 'kralle', 'lid'), quiet=('zahn', 'dorn', 'kralle'), deep=(0.110, 0.055, 0.045), ink=np.array([0.075, 0.045, 0.040], np.float32))
S = 1.38


def spike(k, joint, a, b, r, mat='kante'):
    void.rod(k, joint, mat, tuple(a), tuple(b), r, 0.003, line='dorn')


def leg(k, i, y):
    """Bein: Huefte, hohes Knie mit Panzer und Dorn, spitzer Fuss."""
    out = (0.95, 0.35, -0.30, -0.90)[i]
    p = [np.array([0.28 - 0.30 * i, y * 0.30, 0.70]), np.array([0.28 - 0.30 * i + 0.34 * out, y * 0.88, 1.10 - 0.03 * i]), np.array([0.28 - 0.30 * i + 0.72 * out, y * 1.16, 0.52]), np.array([0.28 - 0.30 * i + 0.86 * out, y * 1.24, 0.02])]
    for j, (r, q) in enumerate(((0.095, 0.080), (0.105, 0.060), (0.070, 0.010))):
        void.rod(k, 'leib', 'obsidian', tuple(p[j]), tuple(p[j + 1]), r, q, line='bein%d%d%d' % (i, y, j), verts=9)
    for j, r in ((1, 0.115), (2, 0.080)):
        k.ball('leib', 'obsidian', tuple(p[j]), r, line='knie%d%d%d' % (i, y, j))
    up = unit(p[1] - p[0] + [0, 0, 0.45])
    spike(k, 'leib', p[1], p[1] + up * 0.34, 0.060)
    way = p[2] - p[1]
    for t in (0.35, 0.70):
        spike(k, 'leib', p[1] + way * t, p[1] + way * t + np.array([0.02, y * 0.17, 0.12]), 0.035)
    void.rod(k, 'leib', 'glut', tuple(p[1] + way * 0.22 + [0.02, -0.085, 0.02]), tuple(p[1] + way * 0.50 + [0.0, -0.075, 0.0]), 0.012, 0.005, line='glut_b')


def claws(k, b, side, rest):
    """Krallen an den Fingerspitzen; rest = Fingerversatz der offenen Ruhehand."""
    back = np.linalg.inv(b.bind['hand_' + side])
    flat, now = b.v + rest * b.size, b.v + b.open
    for n in ('thumb',) + grasp.FINGERS:
        base, tip = b.bone['%s_03_%s' % (n, side)]
        i, j = (np.argmin(np.linalg.norm(flat - p, axis=1)) for p in (base, tip))
        way = unit(now[j] - now[i])
        a, c = now[j] - way * 0.015, now[j] + way * 0.085
        void.rod(k, 'hand_' + side, 'zahn', tuple((back @ [*a, 1])[:3]), tuple((back @ [*c, 1])[:3]), 0.021, 0.002, line='kralle')


def build(k, variant):
    h = person.make(k, size=S, skin='#5a463c', shade='#1a0f0b', light='#94796a')
    surface.studio(k, key=5.4, rim=5.0, sky='#9a8f8c', ground='#5a2c18')
    hero.skin(k, '#5a463c', '#1a0f0b', '#94796a', dead='#7a3a1c')  # zweite Hautfarbe = Rost, der in die Haut waechst
    surface.steel(k, 'obsidian', '#4a4444', '#6e3315', '#b9aca2', dents=0.8, scale=5, amount=0.95)
    surface.steel(k, 'kante', '#7a6c64', '#6e3315', '#dccfc2', dents=0.3, scale=9, amount=0.7)
    surface.mail(k, 'kette', '#1a1514', '#6d625c', size=0.040)
    surface.cloth(k, 'fleisch', '#43302a', '#140a08', '#7a5a4c', soil=0, worn=0.9, crease=1.0)
    surface.cloth(k, 'haeute', '#4a2018', '#140806', '#7c3a26', soil=0, worn=0.8)
    k.soft('zahn', '#a89c88', '#3a2f28', light='#e6dcc8', rough=0.4, spec=0.4)
    k.soft('schlund', '#120605', '#050201')
    k.glow('glut', '#ff6a1c', 2.0)
    k.glow('glutkern', '#ffc04a', 2.2)
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    k.joint('leib', 'root', (0, 0, 0))
    # Hinterleib: Schilde mit gezacktem Grat
    for i in range(5):
        t = i / 4
        x, z, r = 0.22 - 0.30 * i, 0.74 + 0.08 * math.sin(math.pi * t), 0.46 - 0.13 * t
        k.ball('leib', 'obsidian', (x, 0, z), r, scale=(0.52, 1.02, 0.72), rot=(0, 14, 0), line='schild%d' % i)
        for y in (-1, 0, 1):
            spike(k, 'leib', (x - 0.05, y * r * 0.72, z + r * (0.66 if y == 0 else 0.45)), (x - 0.20, y * r * 1.15, z + r * (1.12 if y == 0 else 0.72)), 0.045)
        void.crack(k, 'leib', (x, 0, z), (r * 0.54, r * 1.05, r * 0.74), [(-120, 35), (-95, 22), (-105, 8), (-80, -8)], r=0.014, mat='glut')
    # Schwanz im Bogen
    a = np.radians(np.linspace(248, 22, 14))
    pts = [np.array([-0.98 + 0.62 * math.cos(q), 0.0, 1.56 + 0.80 * math.sin(q)]) for q in a]
    for i, p in enumerate(pts):
        r = 0.200 - 0.0045 * i
        k.ball('leib', 'obsidian', tuple(p), r, scale=(0.95, 0.90, 0.72), rot=(0, math.degrees(math.atan2(math.cos(a[i]), -math.sin(a[i]))), 0), line='schwanz%d' % i)
        out = np.array([math.cos(a[i]), 0, math.sin(a[i])])
        spike(k, 'leib', p + out * r * 0.6, p + out * (r + 0.17), 0.048)
        for y in (-1, 1):
            spike(k, 'leib', p + [0, y * r * 0.6, 0], p + out * 0.10 + [0, y * (r + 0.11), 0], 0.036)
    tip = pts[-1]
    k.ball('leib', 'obsidian', tuple(tip + [0.06, 0, -0.14]), 0.165, scale=(0.9, 0.9, 1.25), line='blase')
    ash.wulst(k, 'leib', 'zahn', [tuple(tip + [0.08, 0, -0.26]), tuple(tip + [0.16, 0, -0.44]), tuple(tip + [0.34, 0, -0.56])], 0.050, line='stachel')
    spike(k, 'leib', tip + [0.30, 0, -0.54], tip + [0.52, 0, -0.58], 0.046, 'zahn')
    for i in range(4):
        for y in (-1, 1):
            leg(k, i, y)
    # Bauch mit dem grossen Glutauge
    k.ball('leib', 'fleisch', (0.40, 0, 0.98), 0.37, scale=(0.95, 1.0, 1.0), line='bauch')
    eye = np.array([0.665, -0.05, 1.02])
    k.joint('auge', 'leib', tuple(eye))
    k.rot('auge', 0, twist=-12)
    k.ball('auge', 'glut', (0, 0, 0), 0.150, scale=(0.55, 1.25, 0.80), line='glut_a')
    k.ball('auge', 'glutkern', (0.040, 0, 0), 0.085, scale=(0.62, 1, 1.05), line='glut_k')
    k.ball('auge', 'schlund', (0.080, 0, 0), 0.050, scale=(0.5, 0.42, 1.55), line='pupille')
    q = np.linspace(0, math.pi, 7)
    for s in (-1, 1):
        ash.wulst(k, 'auge', 'fleisch', [(0.045 + 0.035 * math.sin(v), -0.215 * math.cos(v), s * 0.125 * math.sin(v)) for v in q], 0.024, line='lid%d' % s)
    for i, w in enumerate(np.radians((25, 65, 110, 150, 205, 250, 290, 335))):
        ring = [np.array([0.40, 0, 0.98]) + 0.375 * unit(np.array([0.74 - 0.28 * m, -0.10 + math.cos(w) * m * 0.95, 0.10 + math.sin(w) * m * 0.80])) for m in (0.62, 0.80 + 0.05 * (i % 2), 1.05)]
        for p, n, r in zip(ring, ring[1:], (0.014, 0.009)):
            void.rod(k, 'leib', 'glut', tuple(p), tuple(n + [0, 0.025 * (-1) ** i, 0]), r, r * 0.6, line='glut_r')
    # Oberleib: Harnisch, Kettenarme, Schultern, Kragen
    rest = b.open.copy() / b.size
    grasp.fingers(b, 'schale', 'schale')
    e = b.bone['eye_l'][0]
    y, z = b.v[:, 1], b.v[:, 2]
    b.tone[:, 2] = np.where((np.sin(41 * y + 3 * np.sin(33 * z)) + np.sin(37 * z + 9 * y) > 0.95) & (z > e[2] + 0.02), 0.7, 0.0)
    person.face(k, h)
    person.gaze(k, h, 'glut', 0.46)
    arms = sum(b.of[j + s] for j in ('arm_', 'fore_') for s in 'lr') > 0.45
    ash.garment(k, 'aermel', 'kette', b, arms, None, rounds=12, push=0.024)
    person.cuirass(k, h, 'brust', 'obsidian', hips + 0.02, neck + 0.01, push=0.050)
    person.hands(k, h, 'obsidian')
    for s in 'lr':
        claws(k, b, s, rest)
    front, t = gear.Front(h, 0.062), np.linspace(0, 1, 9)
    mouth = neck - 0.215 * S
    k.ball('chest', 'schlund', (0.222 * S, 0, mouth - b.head_of('chest')[2]), 0.112 * S, scale=(0.62, 1.30, 0.66), line='schlund')
    for i in range(9):  # Zaehne rund um das Maul
        u = -1 + i / 4
        for s in (-1, 1):
            edge = np.array([0.292 * S - 0.075 * S * u * u, 0.135 * S * u, mouth - b.head_of('chest')[2] + s * 0.066 * S * math.sqrt(1.12 - u * u)])
            void.rod(k, 'chest', 'zahn', tuple(edge), tuple(edge + [0.018, -0.02 * u, -s * (0.052 + 0.020 * (i % 2)) * S]), 0.018, 0.002, line='zahn')
    for y in (-1, 1):
        front.line(k, 'borte', 'kante', np.stack([y * 0.17 * S * t, neck - 0.085 * S + 0.05 * S * t], 1), 0.013, tip=1.0)
        front.runes(k, 'glut', [(y * 0.055 * S, neck - 0.125 * S), (y * 0.120 * S, neck - 0.110 * S)], size=0.050 * S, r=0.0075)
    front.line(k, 'glut_f', 'glut', [(-0.17 * S, neck - 0.22 * S), (-0.13 * S, neck - 0.30 * S), (-0.15 * S, neck - 0.36 * S), (-0.09 * S, neck - 0.42 * S)], 0.011, tip=0.3)
    ash.plate(k, 'neck', 'obsidian', [(0.10, 0.185, 0.200), (0.02, 0.165, 0.185), (-0.05, 0.215, 0.265)], loc=(0.010, 0, 0), arc=(35, 325), line='kragen', trim='kante', trim_rows=(0,), trim_r=0.012)
    for s, y in (('l', 1), ('r', -1)):
        at, tilt = (0, y * 0.045, 0.02), (y * -14, 0, 0)
        k.ball('arm_' + s, 'obsidian', (0, y * 0.045, 0.085), 0.205, scale=(1.05, 1, 0.80), rot=tilt, line='schulter' + s)
        for i in range(3):
            ash.plate(k, 'arm_' + s, 'obsidian', [(-0.07 - 0.075 * i, 0.225 - 0.030 * i, 0.220 - 0.030 * i), (0.03 - 0.075 * i, 0.200 - 0.030 * i, 0.195 - 0.030 * i)], loc=at, rot=tilt, line='rand%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.011)
        for w, up in ((-0.10, 0.36), (0.07, 0.44)):
            spike(k, 'arm_' + s, (w, y * 0.06, 0.20), (w * 1.6, y * 0.16, up), 0.055)
        person.glyphs(k, 'arm_' + s, 'glut', (0, y * 0.045, 0.02), (0.235, 0.230, 0.140), [(-95, -14), (-55, -14), (-15, -14)], r=0.0085, size=17)
        ash.plate(k, 'fore_' + s, 'obsidian', [(0.05, 0.118, 0.114), (-0.10, 0.108, 0.104), (-0.32, 0.078, 0.075)], line='schiene' + s, trim='kante', trim_r=0.011)
        for i in range(3):
            spike(k, 'fore_' + s, (-0.04, y * 0.09, -0.03 - 0.10 * i), (-0.10, y * 0.21, 0.05 - 0.10 * i), 0.034)
        # Klingenschwinge mit zerrissener Haut
        root, elbow, end = np.array([-0.10, y * 0.24, 1.72]), np.array([-0.30, y * 0.92, 1.98]), np.array([-0.16, y * 1.52, 1.10])
        arcs = [root + (elbow - root) * v for v in np.linspace(0, 1, 5)] + [elbow + (end - elbow) * v + np.array([0, y * 0.20, 0.10]) * math.sin(math.pi * v) for v in np.linspace(0, 1, 8)[1:]]
        for i, (p, n) in enumerate(zip(arcs, arcs[1:])):
            r = np.interp([i, i + 1], [0, 4, 11], [0.070, 0.085, 0.004])
            void.rod(k, 'leib', 'obsidian', tuple(p), tuple(n), r[0], r[1], line='klinge%d%d' % (y, i), verts=8)
            if i % 2 == 0 and i < 9:
                spike(k, 'leib', p, p + [0, y * 0.05, 0.20], 0.040)
        line = np.array(arcs)
        ash.drape(k, 'haut_f%d' % y, 'haeute', (lambda u, c=line[1:-1]: hang(k, c, u)), 0.62, st, rows=26, cols=50, rag=0.60, sway=0.05, tone=ash.folds(7, 0.98), out=-0.05, seed=5 + y, holes=0.02)
    h.pose(person.P(person.STAND, x=0.30, z=1.02 - hips, twist=-4, turn=-4, waist=4, chest=2, neck=0, head=-4))
    grasp.turn(h, 'r', (0.66, -0.62, 1.10), (0.70, 0.25, -0.65), (0.25, 0.75, -0.25), elbow=(-0.5, -0.9, -0.2))
    grasp.turn(h, 'l', (0.72, 0.60, 1.30), (0.85, -0.25, 0.30), (0.15, -0.75, 0.55), elbow=(-0.4, 0.9, -0.2))


def hang(k, pts, u):
    """Haengt eine Stoffkante an feste Punkte des Leibs."""
    m = np.array(k.joints['leib'].matrix_world)
    n = np.linspace(0, 1, len(pts))
    pts = np.stack([np.interp(u, n, pts[:, i]) for i in range(3)], 1)
    return pts @ m[:3, :3].T + m[:3, 3]
