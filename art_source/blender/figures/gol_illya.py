"""Illya nach den gemalten Portraets: schwarzblaues Haar, bleiche Haut, gluehende Eisaugen, dunkler Kuerass aus dem Schwarzen Wasser mit Reif, zwei Schwerter (Turdrac und Yrsa).
_form (Dracul): kleine Hoerner, Risse aus eisblauem Licht, Schwingen aus Frost und Rauch, der Boden gefriert. Portraets sind gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import demon
import gear
import grasp
import hero
import north
import person
import surface
import void
from corpse import shard
from kit import srgb
from person import P

FILES = {'units/heroes/gol_illya': 'held', 'units/heroes/gol_illya_form': 'dracul'}
SKIN = ('#cdb9b4', '#6f5a64', '#f6ebe8')


class Lithe(person.Woman):
    """Junge Kriegerin: schmaler Leib, geformter Kuerass."""
    def shape(self):
        super().shape()
        w, (x, y, z) = self.of, self.v.T
        neck = self.head_of('neck')[2]
        self.v[:, 1] = y * (1 - 0.13 * w['chest'] - 0.17 * w['waist'] + 0.03 * w['hips'])
        for q, side in (('l', 1), ('r', -1)):  # schmalere Schultern
            self.v[:, 1] -= side * 0.022 * sum(w[j + q] for j in ('arm_', 'fore_', 'hand_'))
            for n in self.bone:
                if n.endswith('_' + q) and n[:-2].split('_')[0] in ('upperarm', 'lowerarm', 'hand', 'grip', 'thumb', 'index', 'middle', 'ring', 'pinky'):
                    self.bone[n] = self.bone[n] - [0, side * 0.022, 0]
        bust = np.exp(-((np.abs(y) - 0.070) / 0.052) ** 2 - ((z - neck + 0.205) / 0.060) ** 2) * (x > 0.02)
        self.v[:, 0] = x * (1 - 0.10 * w['chest'] - 0.10 * w['waist']) + 0.020 * bust


def PAINT(variant):
    form = variant == 'dracul'
    return surface.brush(glow=('glut', 'iris', 'rune') + (('schwinge', 'finger') if form else ()), halo=0.85 if form else 0.45, fine=('fell', 'kragen', 'niete', 'reif', 'zapfen'), quiet=('fell', 'kragen', 'niete', 'reif'),
                         deep=(0.045, 0.055, 0.095))


def ice_cracks(k, b):
    """Dritter Hautton leuchtet eisblau: Risse ueber Gesicht, Hals und Arme."""
    mat = ash.cinder(k, 'haut', *SKIN[:2], light=SKIN[2], hot=2.6, rough=0.6, spec=0.25, ao=0.06)
    ramp = next(n for n in mat.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
    for e, c in zip(sorted(ramp, key=lambda e: e.position), ('#000000', '#0c2f4a', '#2583b8', '#66c8f0', '#d9f6ff')):
        e.color = srgb(c)
    heat = ash.cracks(b.v, 0.070, 0.0125, 4)
    spots = np.clip(ash.cloud(b.v, 0.22, 5) * 1.6 + 1.3, 0, 1)
    b.tone[:, 2] = heat * spots
    b.tone[:, 0] = np.maximum(b.tone[:, 0], 0.5 * np.clip(ash.cracks(b.v, 0.075, 0.024, 4), 0, 1) * spots)


def sword(k, name, seed):
    """Kaltes Schwert: dunkler Stahl, Runen, Kristallknauf, Zapfen an der Parierstange."""
    k.joint(name, 'root', (0, 0, 1))
    person.sword(k, name, 'klinge', 'kante', 'leder', long=0.98, wide=0.037, hilt=0.20, guard=0.135, thick=0.014, waist=0.4)
    for i in range(5):
        k.ring(name, 'leder', (0, 0, 0.015 - 0.032 * i), 0.0195, 0.0050, rot=(0, 16, 0), line='heft')
    shard(k, name, 'eis', (0, 0, -0.175), (0, 0, -1), 0.075, 0.030, seed=seed, line='knauf_e')
    for x in (-0.12, -0.075, 0.08, 0.125):
        void.rod(k, name, 'eis', (x, 0, 0.028), (x * 1.04, 0, -0.03), 0.010, 0.001, line='zapfen')
    for i in range(4):
        for line in person.RUNES[(i + seed) % 6]:
            pts = [(q[0] * 0.034, -0.016, 0.20 + 0.105 * i + q[1] * 0.062) for q in line]
            for p, q in zip(pts, pts[1:]):
                void.rod(k, name, 'glut', p, q, 0.0042, line='rune')


def wings(k, s):
    """Schwingen aus Frost: dunkle Haut, leuchtende Finger."""
    for y in (-1, 1):
        fore = 0.30 if y > 0 else 0.12  # Ferne Schwinge nach vorn, sonst steht sie hinter dem Leib
        root, wrist = np.array([-0.15, y * 0.09, 0.16]), np.array([-0.38 + fore, y * 0.46, 0.44])
        tips = [np.array(t) * [1, y, 1] + [fore * q, 0, 0] for t, q in (((-0.60, 0.86, 0.38), 1), ((-0.58, 0.96, 0.08), 1), ((-0.52, 0.78, -0.34), 0.8), ((-0.38, 0.46, -0.58), 0.5), ((-0.18, 0.12, -0.25), 0))]
        for a, b, r0, r1 in ((root, wrist, 0.042, 0.028), (wrist, wrist + [0.02, y * 0.05, 0.15], 0.026, 0.002)):
            void.rod(k, 'chest', 'horn', tuple(a), tuple(b), r0, r1, line='knochen_w%d' % y, verts=9)
        for i, t in enumerate(tips[:4]):
            bow = demon.curve([wrist, (wrist + t) / 2 + np.array([0, y * 0.07, 0.07]), t], 7)
            for j in range(6):
                void.rod(k, 'chest', 'glut', tuple(bow[j]), tuple(bow[j + 1]), 0.0135 - 0.002 * j, 0.0115 - 0.002 * j, line='finger%d%d' % (y, i), verts=7)
        demon.membrane(k, 'chest', 'frosthaut', wrist, tips, bay=0.26, rag=0.30, seed=5 + y, line='haut_w%d' % y)


def build(k, variant):
    form = variant == 'dracul'
    h = person.make(k, size=0.98, skin=SKIN[0], shade=SKIN[1], light=SKIN[2], kind=Lithe)
    hero.skin(k, *SKIN, dead='#9a4a50')
    surface.studio(k, key=4.7, rim=5.0, sky='#8fa4c4')
    surface.steel(k, 'stahl', '#3f434b', '#1a1614', '#b4bdc8', dents=0.7, scale=6, amount=0.7)
    surface.steel(k, 'kante', '#6f757f', '#2a2524', '#e2eaf2', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#8d97a6', '#2f343e', '#f4fbff', dents=0.15, amount=0.5)
    surface.leather(k, 'leder', '#4a2f20', '#170c07', '#815a3b')
    surface.leather(k, 'sohle', '#231a15', '#0b0806', '#43362c')
    surface.cloth(k, 'wams', '#2b2a2d', '#0c0b0d', '#4f4d52', soil=0)
    surface.cloth(k, 'hose', '#2f2b2b', '#0f0d0d', '#56504e', soil=0.4)
    surface.cloth(k, 'tuch', '#1c2330', '#06080e', '#3f4d66', soil=0.4, worn=0.7)
    surface.locks(k, 'haar', '#0f1320', '#030409', '#34436a')
    surface.locks(k, 'fell', '#4a4340', '#161211', '#938a84')
    k.soft('eis', '#b5dcec', '#4f86a2', light='#f4fcff', rough=0.12, spec=0.9)
    k.soft('eisboden', '#3f7391', '#173246', light='#6fa9c6', rough=0.15, spec=0.9, bump=(7, 0.5))
    k.soft('reif', '#dfeaf0', '#9fb6c4', light='#ffffff', rough=0.7)
    k.soft('horn', '#232a3a', '#080a12', light='#6c86a8', rough=0.35, spec=0.6, bump=(24, 0.35))
    k.glow('iris', '#a8e4ff', 2.6 if form else 1.9)
    k.glow('glut', '#6fcfff', 2.4 if form else 1.3)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    b.tone[:, 2] = 0.0
    if form:
        ice_cracks(k, b)
    bare = sum(b.of[j + q] for j in ('arm_', 'fore_', 'hand_') for q in 'lr') > 0.4
    person.face(k, h, keep=bare)
    person.gaze(k, h, 'iris', 0.66 if form else 0.54)
    gear.mane(k, h, 'haar', sides=0.56, back=0.56, cap=0.13, loose=40, swept=0.60)
    person.coat(k, h, 'wams', 'hose', None, sleeves=False)
    gear.boots(k, h, 'leder', 'sohle', top=0.92, cuff=None, straps='sohle', buckle='kante')
    for q in 'lr':
        clan.fur(k, 'fell_s' + q, 'shin_' + q, st, [(-0.035, 0.084, 0.080)], (-180, 180), 40, 0.080, radius=0.0080, seed=ord(q))
    # Kuerass, Halsausschnitt mit Rand, Riemen zu den Schultern
    person.cuirass(k, h, 'brust', 'stahl', hips + 0.10, neck - 0.055, push=0.036)
    front, t = gear.Front(h, 0.046), np.linspace(0, 1, 12)
    front.line(k, 'borte', 'kante', np.stack([0.115 * np.cos(math.pi * t), neck - 0.075 - 0.055 * np.sin(math.pi * t)], 1), 0.0085, tip=1.0)
    for y in (-1, 1):
        front.line(k, 'borte', 'kante', np.stack([y * 0.15 * t, hips + 0.135 + 0.055 * t ** 1.5], 1), 0.0085, tip=1.0)
        front.line(k, 'borte', 'kante', np.stack([y * 0.14 * t, neck - 0.285 + 0.050 * t], 1), 0.0060, tip=0.8)
        front.line(k, 'riemen%d' % y, 'leder', [(y * 0.120, neck - 0.045), (y * 0.138, neck - 0.130)], 0.020, flat=0.35, tip=1.0)
        front.buckle(k, 'schnalle_r%d' % y, 'kante', (y * 0.130, neck - 0.100), 0, wide=0.022, high=0.020)
    rng = np.random.default_rng(6)
    for i in range(22):  # Reif in den Kanten
        y0, z0 = rng.uniform(-0.13, 0.13), neck - rng.choice([0.090, 0.29, 0.40]) + rng.normal(0, 0.010)
        front.line(k, 'reif', 'reif', [(y0, z0), (y0 + rng.normal(0, 0.012), z0 - rng.uniform(0.008, 0.030))], rng.uniform(0.004, 0.008), tip=0.1)
    clan.pauldrons(k, h, r=0.094, count=3)
    for q, y in (('l', 1), ('r', -1)):
        for i in range(5):
            a = math.radians(rng.uniform(-150, 60))
            void.rod(k, 'arm_' + q, 'eis', (0.099 * math.cos(a), y * 0.02 + 0.098 * math.sin(a), -0.115), (0.101 * math.cos(a), y * 0.02 + 0.100 * math.sin(a), -0.115 - rng.uniform(0.03, 0.06)), 0.0085, 0.001, line='zapfen')
        ash.plate(k, 'fore_' + q, 'leder', [(-0.060, 0.062, 0.060), (-0.225, 0.047, 0.045)], line='schiene' + q, trim='sohle', trim_r=0.006)
        for z in (-0.095, -0.180):
            k.ring('fore_' + q, 'sohle', (0, 0, z), 0.060 + 0.08 * (z + 0.09), 0.0070, line='armriemen' + q)
        ash.plate(k, 'thigh_' + q, 'stahl', [(-0.160, 0.112, 0.104), (-0.02, 0.112, 0.104)], loc=(0.010, y * 0.014, 0), arc=(-115, 115), line='tassette' + q, trim='kante', trim_rows=(0,), trim_r=0.007)
        ash.plate(k, 'shin_' + q, 'stahl', [(0.035, 0.082, 0.078), (-0.10, 0.084, 0.079), (-0.30, 0.064, 0.062)], arc=(-110, 110), line='beinschiene' + q, trim='kante', trim_r=0.0065, beak=0.12)
    # Schossteil: dunkles Tuch hinten, Fell und Guertel
    ash.drape(k, 'rock', 'tuch', ash.around(k, 'hips', 0.160, 0.182, 0.07, 0.0, arc=(36, 324)), 0.66, st, rows=34, cols=80, rag=0.45, sway=0.05, tone=ash.folds(13, 0.98), out=-0.08, seed=5, holes=0.008)
    clan.fur(k, 'fellschurz', 'hips', st, [(0.062, 0.166, 0.190), (0.020, 0.172, 0.196)], (-180, 180), 90, 0.11, radius=0.0080)
    for i, r in enumerate((0.168, 0.174)):
        k.ring('hips', 'leder', (0.0, 0, 0.112 - 0.040 * i), r, 0.018, rot=(0, 3 - 9 * i, 0), line='guertel%d' % i)
    k.box('hips', 'kante', (0.190, 0, 0.112), (0.014, 0.058, 0.052), bevel=0.005, line='schnalle')
    k.box('hips', 'leder', (0.196, 0, 0.112), (0.014, 0.032, 0.027), bevel=0.003, line='schnalle_i')
    sword(k, 'turdrac', 1)
    sword(k, 'yrsa', 4)
    if form:
        k.soft('frosthaut', '#1d3a55', '#060d18', light='#5fa6cc', rough=0.35, spec=0.5, bump=(9, 0.6))
        e = clan.eye_at(h)
        for y in (-1, 1):  # Hoerner wachsen aus dem Haar
            x, z = e[0] - 0.050, e[2] + 0.075
            demon.horn(k, 'head', [(x, y * 0.075, z), (x - 0.035, y * 0.108, z + 0.050), (x - 0.095, y * 0.122, z + 0.090), (x - 0.165, y * 0.120, z + 0.105)], 0.025)
            demon.horn(k, 'head', [(x - 0.02, y * 0.095, z - 0.035), (x - 0.06, y * 0.130, z - 0.022), (x - 0.11, y * 0.142, z + 0.005)], 0.016)
        wings(k, s)
        k.joint('boden', 'root', (0, 0, 0))
        north.blob(k, 'eisboden', (0.02, 0, 0.0), (0.42, 0.40, 0.018), seed=4, joint='boden', line='eisflaeche', rough=0.22)
        for i in range(22):  # Eis bricht aus dem Boden
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0.28, 0.48)
            c, d = math.cos(a), math.sin(a)
            shard(k, 'boden', 'eis', (r * c, r * d, 0.0), (0.55 * c, 0.55 * d, 0.9), rng.uniform(0.07, 0.20), rng.uniform(0.018, 0.034), seed=i, line='eis%d' % (i % 4))
        gear.glow_lamp(k, 'chest', (0.45, -0.35, 0.10), '#7fd0ff', 9.0)
    k.joints['turdrac'].location = (0.10, -0.45, 0.98)
    k.rot('turdrac', 122 if not form else 112, roll=-6)
    k.joints['yrsa'].location = (0.22, 0.42, 1.04)
    k.rot('yrsa', 38, roll=-14)
    h.pose(P(person.STAND, twist=-8, tilt=2, waist=1, chest=0, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.085, neck=-4, head=-10, turn=0))
    grasp.hold(h, 'r', 'turdrac', -0.045, elbow=(-0.8, -0.6, 0.0))
    grasp.hold(h, 'l', 'yrsa', -0.045, elbow=(-0.7, 0.8, 0.0))
