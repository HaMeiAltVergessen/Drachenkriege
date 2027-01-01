"""Fala nach dem gemalten Portraet: Riese, langes schwarzes Haar, violette Augen, taetowierte nackte Brust, dunkles Fell ueber der linken Schulter, Zweihaender Grimm mit roten Runen.
Boss (der Ertrunkene): eine Koerperhaelfte ist Schwarzes Wasser mit blindem Eisauge an der Schulter, das Gesicht bleibt seins, Grimm trieft. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import person
import slime
import surface
import void
from body import Flesh
from person import P

FILES = {'units/heroes/gol_fala': 'held', 'units/enemies/myr_boss_fala': 'ertrunken'}
SETUP = dict(ppm=194.0)


def PAINT(variant):
    kw = dict(glow=('rune_g', 'glut', 'auge'), halo=0.60, fine=clan.FINE + ('rune',), quiet=clan.QUIET + ('rune', 'riss'))
    return surface.brush(**kw, **(dict(deep=(0.050, 0.050, 0.085)) if variant == 'ertrunken' else {}))


def wounds(b):
    """Frische Schnitte auf Brust und Armen."""
    rng, cut = np.random.default_rng(8), np.zeros(len(b.v), bool)
    body = np.where((b.of['chest'] + b.of['waist'] + sum(b.of[j + q] for j in ('arm_', 'fore_') for q in 'lr') > 0.6) & (b.n[:, 0] > 0.2))[0]
    for i in rng.choice(body, 26):
        p, d = b.v[i], np.array([0, rng.normal(0, 0.5), rng.normal(0, 1.0)])
        d = d / np.linalg.norm(d) * rng.uniform(0.03, 0.06)
        u = np.clip((b.v - p) @ d / (d @ d), 0, 1)
        cut |= np.linalg.norm(b.v - p - u[:, None] * d, axis=1) < 0.0042
    return 0.8 * cut


def grimm(k, wet):
    """Breiter Zweihaender, schartig, rote Runen auf beiden Seiten; wet = schwarze Tropfen."""
    k.joint('grimm', 'root', (0, 0, 1))
    person.sword(k, 'grimm', 'klinge', 'kante', 'leder', long=1.36, wide=0.074, hilt=0.40, guard=0.175, notch=0.30, thick=0.022, waist=0.5)
    for i in range(11):
        k.ring('grimm', 'leder', (0, 0, -0.005 - 0.032 * i), 0.0195, 0.0055, rot=(0, 16, 0), line='heft')
    for i in range(7):
        for line in person.RUNES[(i * 5 + 2) % 6]:
            for side in (-1, 1):
                pts = [(q[0] * 0.068, side * 0.0245, 0.30 + 0.125 * i + q[1] * 0.082) for q in line]
                for p, q in zip(pts, pts[1:]):
                    void.rod(k, 'grimm', 'rune', p, q, 0.0060, line='rune_g')


def drips(k, joint, rng, count, long, down):
    """Tropfen, die von der Klinge fallen; down = Weltrichtung nach unten im Gelenk."""
    for i in range(count):
        z = rng.uniform(0.25, 1.30)
        a = np.array([down[0] * 0.05, 0, z])
        void.rod(k, joint, 'schleim', tuple(a), tuple(a + np.array(down) * long * rng.uniform(0.4, 1.2)), 0.0125, 0.003, line='tropf', verts=7)


def build(k, variant):
    wet = variant == 'ertrunken'
    h = clan.build(k, size=1.15, skin=('#c08c6e', '#5b382b', '#e8bd9d') if not wet else ('#ac8a7c', '#4b3835', '#d3b9ad'), hair=('#17151a', '#050406', '#454250'), pelt_=('#3f352d', '#120d0a', '#7d6d5d'), cloth=('#2f2b29', '#0e0c0b', '#57504b'),
                   arms='nackt', chest=None, beard=0, head='', collar=0, paint=wounds, mark='#a02a20', bracers='leder' if not wet else None)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    k.soft('tinte', '#2b2a30', '#141318', rough=0.8)
    k.glow('violett', '#8a55ff', 1.8)
    k.glow('rune', '#ff2f22', 1.9)
    surface.steel(k, 'klinge', '#53545b', '#1b1517', '#c4c7ce', dents=0.5, amount=0.8, scale=7)
    person.gaze(k, h, 'violett', 0.50)
    gear.mane(k, h, 'haar', sides=0.42, back=0.52, cap=0.13, brow=0.0, loose=40, swept=0.75)
    front = gear.Front(h, 0.004)
    spots = [(y * 0.085, neck - 0.150) for y in (-1.55, -0.6, 0.6, 1.55)] + [(y * 0.080, neck - 0.265) for y in (-1.3, 0, 1.3)] + [(y * 0.060, neck - 0.400) for y in (-1.5, -0.5, 0.5, 1.5)]
    if wet:
        spots = [q for q in spots if q[0] > 0]
    front.runes(k, 'tinte', spots, size=0.066, r=0.0050)
    for q in 'l' if wet else 'lr':
        person.limb_runes(k, h, 'arm_' + q, 'tinte', (-0.10, -0.20), count=4, size=0.060, r=0.0055)
        person.limb_runes(k, h, 'fore_' + q, 'tinte', (-0.05,), count=4, size=0.050, r=0.0050)
    # Fell ueber der linken Schulter, laeuft hinten herab
    clan.fur(k, 'fellmantel', 'chest', st, [(0.285 - 0.105 * i, (0.170 + 0.012 * min(i, 3)) * s, (0.225 + 0.022 * min(i, 3)) * s) for i in range(9)], (72, 262), 60, 0.26 * s, radius=0.0125, seed=8)
    clan.fur(k, 'kragen', 'arm_l', st, [(0.085, 0.085 * s, 0.085 * s), (0.030, 0.118 * s, 0.116 * s)], (-180, 180), 52, 0.17 * s, radius=0.0105, seed=5)
    gear.tint(clan.pelt(k, 'kragen', b, 0.24, 0.17, gap=0.0120, r=0.0075, side=1), 8)
    grimm(k, wet)
    rng = np.random.default_rng(4)
    if not wet:
        k.soft('schleim', '#0c0a0c', '#030303', light='#2c2226', rough=0.10, spec=1.0)
        k.joints['grimm'].location = (0.34, -0.30, 1.62)
        k.rot('grimm', -66, roll=2)
        drips(k, 'grimm', rng, 7, 0.10, (-0.91, 0, -0.41))
        h.pose(P(person.STAND, twist=-6, fr=(-0.18, 0, 0), fl=(0.22, 0, 0), z=-0.06, neck=-2, head=-4, turn=-2))
        grasp.hold(h, 'r', 'grimm', -0.10, elbow=(-0.6, -0.5, -1.0))
        grasp.turn(h, 'l', (0.20, 0.46, 1.04), (0.45, -0.05, -0.88), (-0.1, -1.0, 0.0), elbow=(-0.6, 0.8, 0.0))
        return
    # Der Ertrunkene: rechte Haelfte (zur Kamera) aus Schleim
    k.soft('schleim', '#0b0b10', '#030305', light='#23232f', rough=0.12, spec=1.0, bump=(9, 0.40))
    k.soft('eis', '#cfdde2', '#6f8794', light='#f2f8fa', rough=0.18, spec=0.8)
    k.soft('riss', '#48606e', '#1c2a33', rough=0.4)
    side = b.v[:, 1] + 0.035 * np.sin(b.v[:, 2] * 23) + 0.020 * np.sin(b.v[:, 2] * 61 + 1)
    drowned = (side < -0.010) & (b.of['head'] < 0.35) & (b.of['thigh_r'] + b.of['shin_r'] + b.of['foot_r'] < 0.7)
    b.hide(k, 'schleimhaut', 'schleim', drowned)
    f = Flesh(k, 'schleim', 'schleim', voxel=0.013, smooth=7)
    f.limb('arm_r', (0, 0, 0.03), 'fore_r', (0, 0, 0), 0.105 * s, 0.092 * s, 12).limb('fore_r', (0, 0, 0), 'fore_r', (0, 0, -0.24 * s), 0.092 * s, 0.075 * s, 10)
    f.blob('arm_r', (0, -0.03, 0.05), (0.175 * s, 0.165 * s, 0.160 * s))
    for x, y, z, r in ((0.10, -0.12, 0.16, 0.10), (0.02, -0.16, 0.20, 0.13), (0.13, -0.11, 0.02, 0.10), (0.12, -0.10, -0.12, 0.09), (-0.10, -0.14, 0.08, 0.13), (0.07, -0.05, 0.25, 0.07)):
        f.blob('chest', (x * s, y * s, z * s), (r * s, r * s, r * s))
    for i in range(9):  # Rinnsale ueber Brust und Bauch
        y0, long = rng.uniform(-0.19, 0.0), rng.uniform(0.25, 0.50)
        f.limb('chest', ((0.150 + 0.01 * rng.random()) * s, y0 * s, 0.10 * s), 'waist', ((0.150) * s, (y0 - 0.01) * s, (0.05 - long * 0.5) * s), 0.034 * s, 0.017 * s, 16)
    for z, x, y, long in ((-0.05, 0.03, -0.09, 0.30), (-0.14, -0.02, -0.08, 0.36), (-0.21, 0.03, -0.05, 0.26)):
        f.limb('fore_r', (x * s, y * s, z * s), 'fore_r', (x * s, (y - 0.02) * s, (z - long) * s), 0.032 * s, 0.009 * s, 14)
    k.joint('pfuetze', 'root', (0, 0, 0))
    slime.puddle(f, 'pfuetze', 10, 0.22, 0.48, rng, (0.08, 0.17))
    f.limb('hips', (0.05 * s, -0.18 * s, 0.05), 'shin_r', (0, 0, 0), 0.075 * s, 0.085 * s, 16).limb('shin_r', (0, 0, 0), 'foot_r', (0, 0, 0), 0.088 * s, 0.080 * s, 14)
    f.blob('chest', (0.09 * s, -0.205 * s, 0.165 * s), (0.125 * s, 0.120 * s, 0.120 * s))
    slime.eye(k, 'chest', (0.155 * s, -0.235 * s, 0.175 * s), 0.088 * s, pitch=4, twist=-38, cracks=9)
    for x, y in ((0.075, -0.045), (0.060, -0.072), (0.030, -0.088)):  # Adern den Hals und die Wange hinauf
        ash.wulst(k, 'head', 'schleim', [(x * s + 0.012, y * s, -0.05), (x * s + 0.022, y * s * 1.02, 0.01), (x * s + 0.018, y * s * 0.98, 0.055)], 0.0055, line='ader')
    k.joints['grimm'].location = (0.34, -0.48, 0.96)
    k.rot('grimm', 118, roll=-4)
    drips(k, 'grimm', rng, 12, 0.17, (0.88, 0, 0.47))
    h.pose(P(person.STAND, tilt=5, waist=5, chest=5, twist=-10, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.09, neck=-4, head=-10, turn=2))
    grasp.hold(h, 'r', 'grimm', -0.10, elbow=(-0.6, -0.8, 0.0))
    grasp.turn(h, 'l', (0.36, 0.44, 1.22), (0.75, -0.10, 0.05), (0.05, -0.95, 0.10), elbow=(-0.5, 0.9, -0.1))
