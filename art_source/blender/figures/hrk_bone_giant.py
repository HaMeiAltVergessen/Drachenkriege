"""Knochenkoloss: ein Riese aus vielen Skeletten. Knochenfuerst: dazu Helme, Schilde und Zinnen des Wachturms, aus dem er gemacht ist, und eine Krone."""
import math

import numpy as np

import ash
import clan
import grasp
import north
import person
import risen
import south
import void
from person import P

FILES = {'units/enemies/hrk_bone_giant': 'koloss', 'units/enemies/hrk_boss_bone_lord': 'fuerst'}
SETUP = dict(ppm=138.0)
PORTRAIT = (0.16, 0.0, 2.10, 1.15)
PAINT = south.paint(glow=('glut_auge', 'kalt'), halo=0.6, fine=('rippe', 'zahn', 'wirbel', 'knochen'), quiet=('zahn',))


class Hulk(risen.Dead):
    """Breite Schultern, lange Arme: nur die Gelenke zaehlen, die Haut bleibt unsichtbar."""
    LIMBS = dict(arm=1.0, fore=1.0, thigh=1.0, shin=1.0)

    def shape(self):
        super().shape()
        w, b = self.of, self.bone
        for q, y in (('l', 1), ('r', -1)):
            arm = sum(w[j + q] for j in ('arm_', 'fore_', 'hand_'))
            self.v[:, 1] += y * 0.14 * arm
            for n in b:
                if n.endswith('_' + q) and n[:-2].split('_')[0] in ('upperarm', 'lowerarm', 'hand', 'grip', 'thumb', 'index', 'middle', 'ring', 'pinky'):
                    b[n] = b[n] + [0, y * 0.14, 0]


def bundle(k, joint, long, r, count, seed, bone=0.021):
    """Ein Glied aus vielen Arm- und Beinknochen, leicht verdreht, mit Sehnen umwickelt."""
    rng = np.random.default_rng(seed)
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-0.3, 0.3)
        d = a + rng.uniform(0.3, 0.8)
        z0, z1 = rng.uniform(-0.02, 0.05), -long + rng.uniform(-0.05, 0.02)
        north.bone(k, (r * math.cos(a), r * math.sin(a), z0), (r * 0.72 * math.cos(d), r * 0.72 * math.sin(d), z1), bone * rng.uniform(0.85, 1.25), joint)
    void.rod(k, joint, 'dunkel', (0, 0, 0.0), (0, 0, -long), r * 0.80, r * 0.55, line='kern' + joint, verts=10)
    for z in (-0.25, -0.72):
        for j in range(3):
            k.ring(joint, 'sehne', (0, 0, long * z - 0.018 * j), r * (1.14 + 0.24 * z), 0.011, rot=(rng.uniform(-9, 9), rng.uniform(-9, 9), 0), line='sehne' + joint)


def claw(k, q, s, grip=False):
    """Hand aus Unterschenkeln und Rippen, die Finger laufen in Spitzen aus."""
    j = 'hand_' + q
    k.ball(j, 'knochen', (0, 0, -0.06 * s), 0.085 * s, scale=(0.75, 1.0, 1.0), line='faust' + q)
    if grip:  # Faust um einen Mast laengs der y-Achse
        for i, y in enumerate((-0.078, -0.026, 0.026, 0.078)):
            p = np.array([(-0.005, y, -0.09), (0.005, y, -0.185), (0.070, y, -0.225), (0.130, y, -0.175), (0.128, y, -0.110)]) * s
            for a, m in zip(p[:-1], p[1:]):
                void.rod(k, j, 'knochen', tuple(a), tuple(m), 0.026 * s, 0.022 * s, line='finger%d' % i, verts=8)
                k.ball(j, 'knochen', tuple(m), 0.027 * s, line='finger%d' % i)
        d = 1 if q == 'r' else -1
        p = np.array([(0.02, d * 0.085, -0.05), (0.10, d * 0.070, -0.070), (0.145, d * 0.020, -0.125)]) * s
        for a, m in zip(p[:-1], p[1:]):
            void.rod(k, j, 'knochen', tuple(a), tuple(m), 0.026 * s, 0.020 * s, line='daumen', verts=8)
            k.ball(j, 'knochen', tuple(m), 0.024 * s, line='daumen')
        return
    for i, y in enumerate((-0.075, -0.025, 0.025, 0.075)):
        a, m = np.array([0.02, y, -0.11]) * s, np.array([0.045, y * 1.5, -0.23]) * s
        void.rod(k, j, 'knochen', tuple(a), tuple(m), 0.026 * s, 0.021 * s, line='finger%d' % i, verts=8)
        k.ball(j, 'knochen', tuple(m), 0.028 * s, line='finger%d' % i)
        void.rod(k, j, 'knochen', tuple(m), tuple(m + np.array([0.085, y * 0.2, -0.125]) * s), 0.021 * s, 0.003, line='finger%d' % i, verts=8)
    y = 1 if q == 'r' else -1
    void.rod(k, j, 'knochen', (0.03 * s, y * 0.07 * s, -0.05 * s), (0.11 * s, y * 0.12 * s, -0.13 * s), 0.026 * s, 0.016 * s, line='daumen', verts=8)
    void.rod(k, j, 'knochen', (0.11 * s, y * 0.12 * s, -0.13 * s), (0.17 * s, y * 0.08 * s, -0.21 * s), 0.018 * s, 0.003, line='daumen', verts=8)


def block(k, joint, at, size, rot=(0, 0, 0), line='zinne'):
    k.box(joint, 'mauer', at, size, rot=rot, bevel=0.018, line=line)


def build(k, variant):
    lord = variant == 'fuerst'
    s = 1.34 if not lord else 1.44
    h = person.make(k, size=s, kind=Hulk)
    south.mats(k, dunkel=('#2c2019', '#0a0705', '#57443a'))
    k.soft('knochen', '#9d8a67', '#33261b', light='#d9c8a2', rough=0.6, spec=0.2, bump=(16, 0.7))
    k.soft('hoehle', '#120c09', '#050302')
    k.glow('toten', '#9a5cff', 2.4)
    ash.stone(k, 'mauer', '#8a4a36', '#33160f', '#c07c60', moss='#a98560', cell=4.0, green=0.25, crack=0.03)
    b, st = h.body, h.state
    ln = b.len
    at = lambda j, p: tuple(np.array(p, float) * s - b.head_of(j))
    risen.skeleton(k, h, thick=1.75, arms=False, legs=False, head=False, hands=False)
    rng = np.random.default_rng(6)
    for q in 'lr':
        bundle(k, 'arm_' + q, ln['upper'], 0.088 * s, 8, ord(q))
        bundle(k, 'fore_' + q, ln['fore'], 0.082 * s, 8, ord(q) + 3)
        bundle(k, 'thigh_' + q, ln['thigh'], 0.092 * s, 8, ord(q) + 5, 0.024)
        bundle(k, 'shin_' + q, ln['shin'], 0.080 * s, 7, ord(q) + 7, 0.023)
        claw(k, q, s, grip=lord and q == 'r')
        y = 1 if q == 'l' else -1
        for i, (x, v, z, r, t) in enumerate(((0.045, 0.045, 0.050, 0.080, 25), (-0.055, 0.060, 0.045, 0.070, 110), (0.060, -0.045, 0.065, 0.068, -20), (0.0, 0.015, 0.125, 0.074, 0))):  # Schulter aus Schaedeln
            north.skull(k, (x * s, y * v * s, z * s), r * s, turn=t * y - 20, nod=-10, joint='arm_' + q)
        north.skull(k, (0.060 * s, 0, 0.005), 0.074 * s, turn=0, joint='shin_' + q)
        north.skull(k, (0.050 * s, y * 0.03 * s, 0.0), 0.066 * s, turn=20 * y, joint='fore_' + q)
        k.ball('foot_' + q, 'knochen', (0.02 * s, 0, -0.03 * s), 0.075 * s, scale=(1.3, 1, 0.7), line='fuss' + q)
        for i in range(4):
            v = (i - 1.5) * 0.045 * s
            void.rod(k, 'foot_' + q, 'knochen', (0.06 * s, v, -0.035 * s), (0.25 * s, v * 1.7, -0.062 * s), 0.024 * s, 0.006, line='zehe%d' % (i % 2), verts=8)
    # Rumpf: Leiber im Brustkorb, Schaedel in der Huefte
    void.rod(k, 'chest', 'dunkel', at('chest', (0.0, 0, 1.34)), at('chest', (-0.01, 0, 1.60)), 0.115 * s, 0.100 * s, line='kern_b', verts=12)
    void.rod(k, 'waist', 'dunkel', at('waist', (-0.02, 0, 1.10)), at('waist', (-0.01, 0, 1.38)), 0.090 * s, 0.100 * s, line='kern_w', verts=12)
    for i in range(12):
        a, z = rng.uniform(-1.3, 1.3), rng.uniform(1.17, 1.36)
        c, d = math.cos(a), math.sin(a)
        north.bone(k, at('waist', (0.10 * c, 0.13 * d, z)), at('waist', (0.10 * math.cos(a + 0.7), 0.13 * math.sin(a + 0.7), z + rng.uniform(-0.10, 0.10))), 0.019 * s, 'waist')
    for x, y, z, r, t in ((0.075, 0.045, 1.52, 0.062, 15), (0.080, -0.050, 1.47, 0.060, -20), (0.085, 0.010, 1.40, 0.058, 0), (0.095, -0.085, 1.16, 0.066, -25), (0.105, 0.035, 1.17, 0.070, 5), (0.075, 0.120, 1.17, 0.060, 35)):
        j = 'chest' if z > 1.38 else 'hips'
        north.skull(k, at(j, (x, y, z)), r * s, turn=t, joint=j)
    for i, (a, z) in enumerate(((-35, 1.60), (30, 1.61), (150, 1.58), (210, 1.60), (180, 1.48))):  # Arme greifen aus Schultern und Ruecken
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = np.array([0.08 * c, 0.17 * d, z])
        m = p + np.array([0.13 * c, 0.10 * d, 0.13])
        north.bone(k, at('chest', p), at('chest', m), 0.018 * s, 'chest')
        t = m + np.array([0.11 * c, 0.03 * d, 0.06])
        north.bone(k, at('chest', m), at('chest', t), 0.014 * s, 'chest')
        for v in (-0.02, 0, 0.02):
            void.rod(k, 'chest', 'knochen', at('chest', t), at('chest', t + np.array([0.05 * c, v, 0.045])), 0.0075 * s, 0.003, line='knochenhand', verts=6)
    # Kopf: ein grosser Schaedel, darunter Zaehne aus Rippen
    e = clan.eye_at(h)
    for i in range(3):
        k.ball('neck', 'knochen', (0.02 * i * s, 0, 0.030 * i * s), 0.050 * s, scale=(1.1, 1.1, 0.65), line='halswirbel')
    head = north.skull(k, (e[0] - 0.050 * s, 0, e[2] - 0.010), 0.128 * s, joint='head')
    for y in (-1, 1):
        k.ball(head, 'toten', (0.128 * s * 0.98, y * 0.128 * s * 0.40, 0.003), 0.017 * s, line='glut_auge')
        ash.wulst(k, head, 'knochen', [(0.134 * s, y * 0.012 * s, 0.022 * s), (0.128 * s, y * 0.052 * s, 0.046 * s), (0.092 * s, y * 0.098 * s, 0.056 * s)], 0.019 * s, line='braue%d' % y)
        k.ball(head, 'hoehle', (0.085 * s, y * 0.070 * s, -0.060 * s), 0.030 * s, scale=(1, 0.6, 1.1), line='wangenloch')
        for i in range(3):
            void.rod(k, head, 'knochen', (0.13 * s, y * (0.025 + 0.028 * i) * s, -0.115 * s), (0.155 * s, y * (0.024 + 0.030 * i) * s, -0.165 * s), 0.012 * s, 0.003, line='zahn', verts=6)
    south.robe(k, h, 'tuch', long=0.52, rx=0.150, ry=0.175, rag=0.95, holes=0.04, flare=0.4, count=9)
    if lord:
        crown(k, head, s)
        # Zinnen des Wachturms auf den Schultern, Mauerstuecke an Arm und Bein
        for q, y in (('l', 1), ('r', -1)):
            k.joint('zinne_' + q, 'chest', at('chest', (-0.03, y * 0.34, 1.71)))
            k.rot('zinne_' + q, 0, roll=-y * 10)
            block(k, 'zinne_' + q, (0, 0, 0.03 * s), (0.30 * s, 0.25 * s, 0.11 * s))
            for x in (-1, 1):
                for v in (-1, 1):
                    block(k, 'zinne_' + q, (x * 0.100 * s, v * 0.080 * s, 0.125 * s), (0.090 * s, 0.080 * s, 0.095 * s), line='zinnen%d%d' % (x, v))
            block(k, 'shin_' + q, (0.060 * s, 0, -0.18 * s), (0.085 * s, 0.17 * s, 0.24 * s), line='mauer_b')
            for z in (-0.12, -0.25):
                k.ring('shin_' + q, 'stahl', (0.02, 0, z * s), 0.108 * s, 0.012 * s, line='band_b')
        # Schilde und Helme der Gefallenen
        for j, loc, r, t in (('fore_l', (0.035, 0.10, -0.16), 0.17, 62), ('hips', (0.15, -0.14, 0.02), 0.13, -38), ('thigh_l', (0.095, 0.03, -0.16), 0.13, 12)):
            shield(k, j, np.array(loc) * s, r * s, t)
        for j, loc, t in (('chest', at('chest', (0.13, 0.10, 1.55)), 20), ('fore_r', (0.07 * s, -0.03 * s, 0.02 * s), -20), ('hips', at('hips', (0.13, 0.055, 1.20)), 10)):
            helmet(k, j, loc, 0.078 * s, t)
        # Fahnenmast als Keule: Balken mit Mauerblock
        k.joint('keule', 'hand_r', (0.066 * s, 0, -0.150 * s))
        void.rod(k, 'keule', 'holz', (0, 0, -0.45 * s), (0, 0, 0.62 * s), 0.036 * s, 0.046 * s, line='balken', verts=10)
        block(k, 'keule', (0, 0, 0.62 * s), (0.25 * s, 0.25 * s, 0.30 * s), line='kopfblock')
        for x in (-1, 1):
            for v in (-1, 1):
                block(k, 'keule', (x * 0.082 * s, v * 0.082 * s, 0.80 * s), (0.080 * s, 0.080 * s, 0.090 * s), line='kopfzinne%d%d' % (x, v))
        for z in (0.53, 0.71):
            for x in (-1, 1):
                k.box('keule', 'stahl', (x * 0.128 * s, 0, z * s), (0.014 * s, 0.27 * s, 0.040 * s), bevel=0.004, line='beschlag')
                k.box('keule', 'stahl', (0, x * 0.128 * s, z * s), (0.27 * s, 0.014 * s, 0.040 * s), bevel=0.004, line='beschlag')
    h.pose(P(person.STAND, tilt=12, waist=8, chest=6, twist=-10, fr=(-0.30, -0.04, -6), fl=(0.30, 0.04, 6), z=-0.16, neck=-4, head=-20, turn=10))
    if lord:
        grasp.turn(h, 'r', (0.40, -0.72, 1.30), (0.92, 0.05, -0.15), (0.10, 0.95, 0.20), elbow=(-0.8, -0.9, 0.0))
        up = np.array(k.joints['hand_r'].matrix_world)[2, 1] > 0  # Mastkopf nach oben
        k.joints['keule'].rotation_mode = 'XYZ'
        k.joints['keule'].rotation_euler = (math.radians(-90 if up else 90), 0, 0)
    else:
        grasp.turn(h, 'r', (0.52, -0.62, 1.02), (0.75, 0.10, -0.60), (0.0, 0.95, -0.1), elbow=(-0.5, -0.9, 0.3))
    grasp.turn(h, 'l', (0.70, 0.52, 1.36), (0.90, -0.10, 0.15), (0.10, -0.60, -0.75), elbow=(-0.3, 0.9, 0.2))


def crown(k, head, s):
    r = 0.128 * s
    ash.plate(k, head, 'gold', [(0.080 * s, r * 1.06, r * 0.95), (0.125 * s, r * 1.02, r * 0.92)], line='krone', trim='gold', trim_r=0.008 * s)
    for i in range(9):
        a = 2 * math.pi * i / 9
        c, d = math.cos(a), math.sin(a)
        void.rod(k, head, 'gold', (r * 1.02 * c, r * 0.92 * d, 0.115 * s), (r * 1.14 * c, r * 1.03 * d, (0.225 if i % 2 == 0 else 0.185) * s), 0.022 * s, 0.004, line='krone_z', verts=5)


def helmet(k, joint, at, r, turn):
    key = 'helm%d' % len(k.joints)
    k.joint(key, joint, tuple(at))
    k.rot(key, 14, twist=turn)
    q = np.linspace(0, 1, 8)
    ash.plate(k, key, 'stahl', [(r * 1.5 * t, r * max(1 - t ** 2.2, 0.03), r * max(1 - t ** 2.2, 0.03)) for t in q], line='helm_g')
    ash.plate(k, key, 'bronze', [(-0.010, r * 1.05, r * 1.05), (0.022, r * 1.04, r * 1.04)], line='helmreif_g')
    north.skull(k, (0.01, 0, -0.030), r * 0.86, joint=key)


def shield(k, joint, at, r, turn):
    key = 'rund%d' % len(k.joints)
    k.joint(key, joint, tuple(at))
    k.rot(key, 0, twist=turn)
    k.ball(key, 'rot', (0, 0, 0), r, scale=(0.22, 1, 1), line='rundschild')
    k.ring(key, 'stahl', (0, 0, 0), r, 0.016, rot=(0, 90, 0), line='rundrand')
    k.ball(key, 'stahl', (r * 0.18, 0, 0), r * 0.28, scale=(0.6, 1, 1), line='rundbuckel')
