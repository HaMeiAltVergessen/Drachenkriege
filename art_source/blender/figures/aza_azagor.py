"""Azagor nach dem gemalten Portraet: dunkle Haut mit Glutrissen, gerippte Widderhoerner, wildes weisses Haar und Bart, Sackleinen, Ketten aus Knochen und Zaehnen, Tonflasche, kleine Flammen.
Boss: aufrecht und frei brennend, Haar und Bart aus Feuer, offene Glutrisse, geschmolzener Sand, keine Flasche. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import demon
import gear
import grasp
import north
import person
import south
import void
from person import P

FILES = {'units/heroes/aza_azagor': 'held', 'units/enemies/drc_boss_azagor': 'boss'}
SETUP = dict(ppm=182.0)


def PAINT(variant=None):
    return south.paint(glow=('flamme', 'glut', 'haar_f', 'bart_f', 'mantel_f') + (('haut',) if variant == 'boss' else ()), halo=0.9 if variant == 'boss' else 0.55, fine=('zahn', 'horn'), quiet=('zahn', 'haar_f', 'bart_f'), deep=(0.085, 0.050, 0.042))


def horns(k, h):
    """Widderhoerner: aus der Stirn nach aussen, hinten hinab, Spitzen wieder nach vorn oben."""
    e, s = clan.eye_at(h), h.body.size
    for y in (-1, 1):
        x, z = e[0] - 0.040, e[2] + 0.085 * s
        demon.horn(k, 'head', [(x, y * 0.070, z), (x - 0.045, y * 0.135, z + 0.085), (x - 0.110, y * 0.205, z + 0.060), (x - 0.090, y * 0.240, z - 0.040), (x - 0.005, y * 0.255, z - 0.060), (x + 0.050, y * 0.285, z + 0.010)], 0.044, rings='bronze')


def build(k, variant):
    boss = variant == 'boss'
    h = south.build(k, size=1.0 if not boss else 1.04, skin=south.DARK, hair=('#c9c2b6', '#69625a', '#ffffff'), top='hemd' if not boss else None, right='griff' if not boss else 'schale', left='griff' if not boss else 'schale',
                    gaze=None, beard=0.0 if boss else 0.19, mane=None if boss else dict(sides=0.30, back=0.36, cap=0.15, brow=0.0, loose=60, swept=0.35), boots=None, hemd=('#6b5136', '#2a1c10', '#9c7c56'), tuch=('#5a432d', '#20150c', '#876a4a'))
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    demon.mats(k, tones=('#6d4430', '#26130c', '#a5765a') if not boss else ('#4a2a1e', '#150906', '#8a5a42'), hot=2.2 if not boss else 3.2)
    k.soft('horn', '#4a3d33', '#17100c', light='#96836f', rough=0.5, spec=0.35, bump=(26, 0.5))
    heat = ash.cracks(b.v, 0.085, 0.0075 if not boss else 0.0120, 5)
    head = b.of['head'] + b.of['neck'] > 0.5
    spots = np.clip(ash.cloud(b.v, 0.20, 5) * 1.5 + (0.45 if not boss else 1.3), 0, 1)
    eye = clan.eye_at(h)[2] + b.head_of('head')[2]
    b.tone[:, 2] = heat * spots * np.where(head & (b.v[:, 2] < eye + 0.02), 0.45, 1.0)
    for part in list(k.parts):  # Haut wurde vor den Rissen gebaut: neu anlegen
        if part.ob.name.split('.')[0] == 'haut':
            k.parts.remove(part)
            k.scene.collection.objects.unlink(part.ob)
    keep = b.of['hand_l'] + b.of['hand_r'] + sum(b.of[j + q] for j in ('foot_', 'toe_') for q in 'lr') > 0.4
    if boss:
        keep = np.ones(len(b.v), bool)
    b.hide(k, 'haut', 'haut', (b.of['head'] + b.of['neck'] > 0.4) | keep)
    person.gaze(k, h, 'glutkern', 0.60)
    k.soft('hoehle', '#120c09', '#050302')
    horns(k, h)
    if not boss:
        south.robe(k, h, 'hemd', long=0.98, rag=0.35, holes=0.006, out=0.10)
        south.cape(k, h, 'tuch', long=1.10, rag=0.5, holes=0.01, arc=(58, 302), out=-0.12)
        south.scarf(k, h, 'tuch', long=0.22, rolls=2, rag=0.6)
        for q in 'lr':
            ash.sleeve(k, q, 'hemd', st, long=0.24, r=0.080, at=-0.10, seed=20 + ord(q), rag=0.5, tone=ash.folds(9, 0.99))
        k.ring('hips', 'sehne', (0, 0, 0.09), 0.176, 0.018, line='strick')
    else:
        south.robe(k, h, 'lumpen', long=0.80, rag=0.75, holes=0.02, out=0.05)
        clan.trousers(k, h)
        k.ring('hips', 'sehne', (0, 0, 0.09), 0.158, 0.018, line='strick')
    off = 0.070 if not boss else 0.016
    low = 0.34 if not boss else 0.26
    south.beads(k, h, 'bronze', south.loop(h, 0.105, low), r=0.012, count=30, off=off)
    south.beads(k, h, 'knochen', south.loop(h, 0.125, low + 0.09), r=0.014, count=26, off=off)
    front = gear.Front(h, off + 0.012)
    for i, y in enumerate(np.linspace(-0.09, 0.09, 7)):  # Zaehne und Vogelschaedel
        z = neck - (low + 0.085) * math.sqrt(max(0.05, 1 - (y / 0.125) ** 2))
        front.line(k, 'zahn', 'knochen', [(y, z), (y * 1.05, z - (0.085 if i != 3 else 0.02))], 0.012, tip=0.08)
    skull = north.skull(k, (0.205 if not boss else 0.165, 0.0, -0.085), 0.034, joint='chest')
    void.rod(k, skull, 'knochen', (0.02, 0, -0.016), (0.085, 0, -0.045), 0.014, 0.002, line='schnabel')
    rng = np.random.default_rng(3)
    if boss:
        mat_at = lambda z0, n, r: np.stack([r * np.cos(rng.uniform(0, 6.28, n)), r * np.sin(rng.uniform(0, 6.28, n)), rng.uniform(*z0, n)], 1)
        e = clan.eye_at(h)
        for lage, (color, watt, size) in enumerate((('#d8401a', 1.5, 1.0), ('#ff9a30', 1.8, 0.72), ('#ffe7a4', 2.0, 0.42))):
            k.glow('feuer%d' % lage, color, watt)
            a, u = rng.uniform(0.9, 5.4, 46), rng.uniform(-0.1, 1, 46)
            q = np.sqrt(np.clip(1 - u ** 2, 0, 1))
            way = np.stack([q * np.cos(a), q * np.sin(a), u], 1)
            demon.tongues(k, 'haar_f%d' % lage, 'feuer%d' % lage, 'head', way * 0.105 * s + [e[0] - 0.085, 0, e[2] + 0.045], way * 0.9 + [-0.3, 0, 0.3], 0.40 * size, 0.030 * size, seed=lage + 3, rise=0.60)
            y = rng.uniform(-0.055, 0.055, 15)
            demon.tongues(k, 'bart_f%d' % lage, 'feuer%d' % lage, 'head', np.stack([e[0] + 0.018 - 6 * y ** 2, y, e[2] - 0.088 - 2 * y ** 2], 1), np.stack([0.30 + 0 * y, 3 * y, -1 + 0 * y], 1), 0.25 * size, 0.022 * size, seed=lage + 9, rise=0.10)
            p = np.stack([rng.uniform(-0.12, 0.02, 20), rng.choice([-1, 1], 20) * rng.uniform(0.10, 0.20, 20), rng.uniform(0.14, 0.25, 20)], 1)
            demon.tongues(k, 'mantel_f%d' % lage, 'feuer%d' % lage, 'chest', p, np.stack([-0.6 + 0 * p[:, 0], p[:, 1] * 2, 0.4 + 0 * p[:, 0]], 1), 0.46 * size, 0.040 * size, seed=lage + 15, rise=0.55)
        gear.glow_lamp(k, 'head', (0.10, -0.15, 0.30), '#ff9a40', 9.0)
        k.joint('boden', 'root', (0, 0, 0))  # geschmolzener Sand
        demon.ember_hide(k, 'schmelze', scale=7.0, hot=3.0, tones=('#3a1c12', '#120705', '#6b3a26'), spread=0.25)
        for i in range(12):
            a, r = rng.uniform(0, 6.28), 0.0 if i == 0 else rng.uniform(0.16, 0.30)
            k.cyl('boden', 'schmelze', (r * math.cos(a), r * math.sin(a), 0.004), 0.30 if i == 0 else rng.uniform(0.11, 0.20), 0.018, verts=40, line='boden')
        h.pose(P(person.STAND, tilt=-3, waist=-3, chest=-5, twist=0, fr=(-0.16, 0, 0), fl=(0.18, 0, 0), z=-0.04, neck=-4, head=-8, turn=4))
        grasp.turn(h, 'r', (0.26, -0.56, 1.20), (0.70, -0.45, 0.40), (-0.10, 0.25, 0.95), elbow=(-0.6, -0.8, -0.3))
        grasp.turn(h, 'l', (0.34, 0.52, 1.36), (0.70, 0.35, 0.55), (-0.10, -0.25, 0.95), elbow=(-0.4, 0.8, -0.4))
        for q, n in (('r', 4), ('l', 6)):
            south.hand_joint(k, h, 'feuer_' + q, q, 0.035)
            gear.flame(k, 'feuer_' + q, (0, 0, 0), high=0.40, wide=0.085, light=5.0, seed=n, sparks=8)
        return
    e = clan.eye_at(h)
    for i, (joint, at, high) in enumerate((('head', (e[0] - 0.10, -0.07, e[2] + 0.15), 0.15), ('head', (e[0] - 0.13, 0.06, e[2] + 0.14), 0.12), ('chest', (-0.03, -0.21, 0.27), 0.16), ('chest', (-0.03, 0.20, 0.28), 0.13))):
        gear.flame(k, joint, at, high=high, wide=0.028, light=1.6, seed=5 + i, sparks=3)
    # Knorriger Stab mit Glocken und Knochen, Tonflasche an der linken Hand
    k.joint('stab', 'root', (0, 0, 1))
    t = np.linspace(0, 1, 13)
    p = np.stack([0.022 * np.sin(t * 11), 0.014 * np.cos(t * 9), -1.02 + 1.72 * t], 1)
    for i in range(12):
        void.rod(k, 'stab', 'holz', tuple(p[i]), tuple(p[i + 1]), 0.020 + 0.006 * t[i], 0.020 + 0.006 * t[i + 1], line='stab', verts=9)
    for y in (-1, 1):
        demon.horn(k, 'stab', [(p[-1][0], 0, 0.68), (y * 0.10, 0, 0.78), (y * 0.13, 0, 0.90), (y * 0.06, 0, 0.98)], 0.024)
    gear.flame(k, 'stab', (0, 0, 0.74), high=0.22, wide=0.045, light=3.0, seed=9, sparks=5)
    for i, a in enumerate((0.3, 2.2, 4.3)):
        c, d = 0.03 * math.cos(a), 0.03 * math.sin(a)
        void.rod(k, 'stab', 'sehne', (c, d, 0.64), (c * 2, d * 2, 0.50 - 0.04 * i), 0.004, line='schnur')
        void.rod(k, 'stab', 'knochen', (c * 2, d * 2, 0.50 - 0.04 * i), (c * 2, d * 2, 0.40 - 0.04 * i), 0.013, 0.006, line='zahn')
    k.joint('flasche', 'root', (0, 0, 1))
    k.soft('ton', '#8a5136', '#3a1c10', light='#c08561', rough=0.7, spec=0.25, bump=(12, 0.3))
    k.cyl('flasche', 'ton', (0, 0, 0.0), 0.021, 0.15, line='hals')
    k.ring('flasche', 'ton', (0, 0, 0.075), 0.022, 0.009, line='hals')
    k.ball('flasche', 'ton', (0, 0, -0.165), 0.092, scale=(1, 1, 1.15), line='bauch')
    for z in (-0.11, -0.19):
        k.ring('flasche', 'sehne', (0, 0, z), 0.088, 0.007, line='schnur')
    k.joints['stab'].location = (0.24, -0.42, 1.04)
    k.rot('stab', 5, roll=4)
    k.joints['flasche'].location = (0.30, 0.36, 1.00)
    k.rot('flasche', 14, roll=-8)
    h.pose(P(person.STAND, tilt=5, waist=6, chest=6, twist=-6, fr=(-0.14, 0, 0), fl=(0.20, 0, 0), z=-0.07, neck=-4, head=-12, turn=6))
    grasp.hold(h, 'r', 'stab', 0.0, elbow=(-0.7, -0.7, -0.1))
    grasp.hold(h, 'l', 'flasche', 0.005, elbow=(-0.6, 0.8, -0.1))
