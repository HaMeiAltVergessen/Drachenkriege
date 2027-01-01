"""Harkim nach dem gemalten Portraet: schulterlanges schwarzes Haar, violette Adern um die Augen, Gewand in Schwarz, Violett und Weinrot mit Goldborten, Amtskette, goldener Totenkopfkelch.
_form (der Splitter erwacht): ganz Daemon. Hoerner, Glutrisse, Schwingen, in der offenen Brust brennt der Splitter; kein Violett mehr, das Gewand haengt in Fetzen. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import demon
import gear
import grasp
import hero
import north
import person
import south
import surface
import void
from corpse import shard
from person import P

FILES = {'units/enemies/hrk_harkim': 'mensch', 'units/enemies/hrk_harkim_form': 'drache'}
SETUP = dict(ppm=166.0)


def PAINT(variant=None):
    if variant == 'drache':
        return south.paint(glow=('glut', 'flamme', 'haut', 'finger', 'splitter', 'haar_f'), halo=0.85, fine=('zahn', 'kralle', 'dorn'), quiet=('zahn', 'kralle', 'haar_f'), deep=(0.080, 0.045, 0.040))
    return south.paint(glow=('glut', 'iris', 'wein'), halo=0.45, fine=('ranke', 'borte', 'kette_m'), quiet=('ranke', 'borte'), deep=(0.070, 0.045, 0.085))


def veins(h):
    """Violette Adern von den Augen ueber Schlaefen und Wangen, dazu an Hals und Haenden."""
    b = h.body
    t = np.zeros((len(b.v), 3))
    for s, y in (('l', 1), ('r', -1)):
        eye = b.bone['eye_' + s][0]
        hero.veins(b, t, eye + [0.02, y * 0.012, -0.012], reach=0.105 * b.size, count=9, seed=4 + y, channel=2)
    t[:, 2] *= b.of['head'] > 0.4
    line = ash.cracks(b.v, 0.055 * b.size, 0.0065 * b.size, 7)
    return np.maximum(t[:, 2], 0.9 * line * (b.of['neck'] + b.of['hand_l'] + b.of['hand_r'] > 0.5))


def goblet(k):
    """Totenkopf aus Gold auf hohem Fuss, randvoll."""
    k.joint('kelch', 'root', (0, 0, 1))
    k.cyl('kelch', 'gold', (0, 0, -0.115), 0.058, 0.018, line='fuss')
    k.cyl('kelch', 'gold', (0, 0, 0.0), 0.016, 0.22, line='stiel')
    for z in (-0.06, 0.055):
        k.ball('kelch', 'gold', (0, 0, z), 0.027, scale=(1, 1, 0.7), line='knoten')
    k.mats['knochen_alt'], k.mats['knochen'] = k.mats['knochen'], k.mats['gold']
    k.soft('hoehle', '#1a0d06', '#070302')
    north.skull(k, (0, 0, 0.170), 0.066, turn=-45, joint='kelch')
    k.mats['knochen'] = k.mats['knochen_alt']
    k.ring('kelch', 'gold', (0, 0, 0.238), 0.060, 0.010, line='rand_k')
    k.cyl('kelch', 'wein', (0, 0, 0.240), 0.057, 0.010, verts=28, line='wein')


def wings(k, size=1.0):
    """Drachenschwingen: gluehende Finger, verbrannte Haut, weit geoeffnet."""
    for y in (-1, 1):
        fore = 0.28 if y > 0 else 0.06  # ferne Schwinge nach vorn, sonst steht sie hinter dem Leib
        root, wrist = np.array([-0.14, y * 0.11, 0.18]) * size, np.array([-0.34 + fore, y * 0.52, 0.66]) * size
        tips = [(np.array(t) * [1, y, 1] + [fore * q, 0, 0]) * size for t, q in (((-0.52, 1.02, 0.62), 1), ((-0.56, 1.10, 0.16), 1), ((-0.52, 0.90, -0.30), 0.8), ((-0.40, 0.54, -0.58), 0.5), ((-0.18, 0.14, -0.28), 0))]
        void.rod(k, 'chest', 'haut2', tuple(root), tuple(wrist), 0.055 * size, 0.034 * size, line='knochen_w%d' % y, verts=9)
        void.rod(k, 'chest', 'horn', tuple(wrist), tuple(wrist + np.array([0.03, y * 0.05, 0.20]) * size), 0.030 * size, 0.002, line='dorn')
        for i, t in enumerate(tips[:4]):
            line = demon.curve([wrist, (wrist + t) / 2 + np.array([0, y * 0.08, 0.08]) * size, t], 7)
            for j in range(6):
                void.rod(k, 'chest', 'haut2', tuple(line[j]), tuple(line[j + 1]), (0.021 - 0.0028 * j) * size, (0.0185 - 0.0028 * j) * size, line='fingerknochen%d%d' % (y, i), verts=7)
                void.rod(k, 'chest', 'glut', tuple(line[j] + [0.016, 0, 0]), tuple(line[j + 1] + [0.014, 0, 0]), (0.010 - 0.0013 * j) * size, (0.0085 - 0.0013 * j) * size, line='finger%d%d' % (y, i), verts=6)
        demon.membrane(k, 'chest', 'flughaut', wrist, tips, bay=0.24, rag=0.28, seed=5 + y, line='haut_w%d' % y)


def man(k):
    h = south.build(k, size=1.04, skin=('#b08a76', '#54363a', '#dcbba8'), hair=('#15131a', '#050407', '#454052'), mark='#6a2fb0', tone=veins, beard=0.016, mane=dict(sides=0.30, back=0.36, cap=0.13, brow=0.0, loose=26, swept=0.8), top='samt', hose=('#241d29', '#0a070c', '#4a3e52'),
                    gaze=('iris', 0.50), left='offen', rot=('#54121f', '#1a050a', '#85303e'), stuff=robes)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    front = gear.Front(h, 0.036)
    south.robe(k, h, 'samt', long=1.02, rx=0.170, ry=0.190, rag=0.03, count=23, border=(0.90, 0.94), flare=0.70)
    # Uebergewand: violett, vorn offen, weite Aermel
    ash.garment(k, 'obergewand', 'violett', b, (b.of['chest'] + b.of['waist'] + sum(b.of[j + q] for j in ('arm_', 'fore_') for q in 'lr') > 0.55) & ~((b.n[:, 0] > 0.15) & (np.abs(b.v[:, 1]) < 0.072)) & (b.v[:, 2] < neck + 0.01), None, rounds=24, push=0.042)
    south.robe(k, h, 'violett', long=1.06, rx=0.186, ry=0.206, arc=(34, 326), rag=0.04, count=17, border=(0.93, 0.97), flare=0.85, name='oberrock', seed=7)
    for q in 'lr':
        ash.sleeve(k, q, 'violett', st, long=0.42, r=0.096, at=-0.06, seed=20 + ord(q), rag=0.06, tone=ash.folds(9, 0.99, lambda u, t: (np.abs(t - 0.90) < 0.03)))
        k.ring('fore_' + q, 'gold', (0, 0, -0.215 * s), 0.052, 0.010, line='armreif' + q)
    south.cape(k, h, 'rot', long=1.24, arc=(104, 256), rag=0.05, out=-0.20, rx=0.190, ry=0.250, border=(0.94, 0.97))
    ash.plate(k, 'neck', 'rot', [(0.110 * s, 0.150 * s, 0.155 * s, -0.030), (0.030 * s, 0.116 * s, 0.128 * s, -0.008), (-0.045 * s, 0.128 * s, 0.168 * s, 0.0)], arc=(52, 308), line='hochkragen', thick=0.016, trim='gold', trim_rows=(0,), trim_r=0.008)
    front.off = 0.060
    for y in (-1, 1):
        front.line(k, 'borte%d' % y, 'gold', [(y * 0.080, neck - 0.02), (y * 0.078, hips + 0.12)], 0.0125, flat=0.5, tip=1.0, steps=40)
        for i in range(4):
            front.vine(k, 'gold', (y * 0.118, neck - 0.095 - 0.075 * i), 0.030, y, r=0.0042)
    # Amtskette aus Medaillons
    front.off = 0.075
    pts = south.loop(h, 0.125, 0.27, n=11)
    for i, (y, z) in enumerate(pts):
        a = np.linspace(0, 2 * math.pi, 14)
        front.line(k, 'kette_m', 'gold', np.stack([y + 0.021 * np.cos(a), z + 0.021 * np.sin(a)], 1), 0.0068, tip=1.0, steps=26)
        front.line(k, 'kette_r', 'stein', [(y, z + 0.007), (y, z - 0.007)], 0.0115, tip=0.9)
    low = pts[:, 1].min()
    front.line(k, 'kette_m', 'gold', [(0, low - 0.03), (0, low - 0.085)], 0.030, flat=0.4, tip=0.5)
    front.off = 0.095
    front.line(k, 'kette_r', 'stein', [(0, low - 0.045), (0, low - 0.062)], 0.014, tip=0.8)
    south.sash(k, h, 'rot', z=0.100, r=0.176)
    for q, side in (('r', -1), ('l', 1)):  # Ringe
        m = b.bind['hand_' + q]
        p = (np.linalg.inv(m) @ [*(b.bone['middle_01_' + q][0] + b.open[0] * 0), 1])[:3]
        k.ball('hand_' + q, 'gold', tuple(p), 0.0125, line='ring_h')
    goblet(k)
    k.joints['kelch'].location = (0.40, -0.34, 1.34)
    k.rot('kelch', 6, roll=4)
    h.pose(P(person.STAND, tilt=-1, waist=-1, chest=-2, twist=-4, fr=(-0.12, 0, 0), fl=(0.14, 0, 0), z=-0.03, neck=-1, head=-3, turn=2))
    grasp.hold(h, 'r', 'kelch', 0.0, elbow=(-0.6, -0.8, -0.4))
    grasp.turn(h, 'l', (0.36, 0.46, 1.14), (0.75, 0.40, 0.10), (0.15, -0.20, 0.95), elbow=(-0.5, 0.8, -0.2))


def robes(k):
    surface.cloth(k, 'samt', '#1f1a24', '#060408', '#463b52', second='#b0842f', soil=0, crease=0.3)
    surface.cloth(k, 'violett', '#351f48', '#0d0615', '#614080', second='#c8963e', dirt='#5a3424', soil=0.25, crease=0.35)
    k.soft('stein', '#5b1f8a', '#1c0730', light='#a65fe0', rough=0.15, spec=0.9)
    k.glow('iris', '#b06aff', 1.3)
    k.glow('wein', '#8d1a2c', 0.35)


class Huge(person.Giant):
    LIMBS = dict(arm=1.12, fore=1.16, thigh=1.12, shin=1.08)
    WIDE = 0.030

    def shape(self):
        super().shape()
        w = self.of
        self.v[:, 1] *= 1 - 0.14 * w['waist']
        self.v[:, 0] *= 1 - 0.22 * w['waist']


def dragon(k):
    h = person.make(k, size=1.10, kind=Huge)
    demon.mats(k, tones=('#4a201a', '#130605', '#8c4836'), hot=3.0)
    south.mats(k, ('#17110f', '#050303', '#4a3530'))
    robes(k)
    surface.cloth(k, 'violett', '#2e1d1c', '#0c0606', '#5e3c36', second='#b5762e', dirt='#1a0d0a', soil=0.6, worn=0.8)
    demon.ember_hide(k, 'haut2', scale=7.0, hot=2.6, tones=('#3c1a15', '#100504', '#743a2c'))
    demon.ember_hide(k, 'flughaut', scale=5.0, hot=2.2, tones=('#4a1712', '#140505', '#85352a'), spread=-0.02)
    k.soft('horn', '#332a28', '#0c0807', light='#8a786c', rough=0.4, spec=0.5, bump=(24, 0.35))
    k.soft('zahn', '#a89c88', '#3a2f28', light='#e6dcc8', rough=0.4, spec=0.4)
    k.glow('glut', '#ff6a1c', 2.4)
    k.glow('glutkern', '#ffc25a', 1.9)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    front0 = b.v[:, [1, 2]] - [0, neck - 0.215 * s]  # offene Brust: die Haut glueht rund um den Splitter
    near = np.clip(1.5 - np.hypot(front0[:, 0], front0[:, 1] * 0.8) / (0.105 * s), 0, 1) * (b.n[:, 0] > 0) * (b.of['chest'] > 0.3)
    e = demon.body(k, h, nails=0.85)
    for part in k.parts:
        if part.ob.name.split('.')[0] == 'haut':
            k.parts.remove(part)
            k.scene.collection.objects.unlink(part.ob)
            break
    b.tone[:, 2] = np.clip(np.maximum(b.tone[:, 2], near * (0.45 + 0.75 * ash.cracks(b.v, 0.055 * s, 0.018 * s, 9))), 0, 1)
    head = b.of['head'] > 0.6
    b.tone[:, 2] = np.where(head, 0.85 * ash.cracks(b.v, 0.095 * s, 0.0058 * s, 5) * np.clip(ash.cloud(b.v, 0.15, 3) + 0.9, 0, 1), b.tone[:, 2])
    b.hide(k, 'haut', 'haut', np.ones(len(b.v), bool))
    gear.mane(k, h, 'haar', sides=0.30, back=0.40, cap=0.12, loose=36, swept=0.9)
    demon.fangs(k, e, s, count=5)
    for y in (-1, 1):
        x, z = e[0] - 0.035 * s, e[2] + 0.085 * s
        demon.horn(k, 'head', [(x, y * 0.066 * s, z), (x - 0.02 * s, y * 0.135 * s, z + 0.075 * s), (x - 0.09 * s, y * 0.185 * s, z + 0.200 * s), (x - 0.04 * s, y * 0.170 * s, z + 0.340 * s)], 0.040 * s)
        demon.horn(k, 'head', [(x - 0.03 * s, y * 0.092 * s, z - 0.045 * s), (x - 0.08 * s, y * 0.145 * s, z - 0.030 * s), (x - 0.16 * s, y * 0.165 * s, z + 0.03 * s)], 0.022 * s)
        for i in range(3):
            void.rod(k, 'arm_' + ('l' if y > 0 else 'r'), 'horn', (-0.03 * s, y * 0.05 * s, (0.09 - 0.07 * i) * s), (-0.10 * s, y * (0.19 - 0.02 * i) * s, (0.20 - 0.09 * i) * s), 0.030 * s, 0.002, line='dorn')
    # Der Splitter in der Brust
    for i, (dy, dz, long, lean) in enumerate(((0.0, 0.0, 0.20, 0.0), (-0.035, -0.02, 0.12, -0.5), (0.035, -0.015, 0.13, 0.5), (0.012, 0.045, 0.10, 0.25), (-0.016, -0.055, 0.10, -0.2))):
        shard(k, 'chest', 'glutkern' if i == 0 else 'glut', (0.125 * s, dy * s, (0.055 + dz) * s), (1.0, lean, 0.55 - 0.3 * i), long * s, 0.032 * s, seed=i, line='splitter%d' % i)
    gear.glow_lamp(k, 'chest', (0.34 * s, -0.05, 0.06 * s), '#ffa040', 9.0)
    wings(k, 0.98)
    demon.tail(k, s, long=0.62, up=0.20, y=-0.15)
    # Was vom Gewand blieb
    south.robe(k, h, 'violett', long=0.74, rx=0.172, ry=0.192, z=0.05, rag=0.85, count=15, holes=0.03, flare=0.45, border=(0.5,))
    south.robe(k, h, 'rot', long=0.60, rx=0.180, ry=0.200, z=0.05, arc=(60, 300), rag=0.85, count=11, holes=0.03, flare=0.5, name='fetzenrock', seed=9)
    k.ring('hips', 'gold', (0.003, 0, 0.060), 0.155 * s, 0.020, line='guertel')
    south.beads(k, h, 'gold', south.loop(h, 0.13, 0.13), r=0.014, count=16, off=0.022)
    for q in 'lr':
        corpse.shreds(k, 'fetzen_a' + q, 'violett', [(corpse.on(k, 'fore_' + q, (0.06 * math.cos(a), 0.06 * math.sin(a), -0.05)), 0.20 + 0.05 * (i % 3), 0.2 * i) for i, a in enumerate(np.linspace(0, 5.5, 8))], st, radius=0.024)
    for i, (joint, at, high) in enumerate((('chest', (-0.13, -0.17, 0.27), 0.26), ('chest', (-0.13, 0.16, 0.27), 0.22))):
        gear.flame(k, joint, at, high=high, wide=0.050, light=2.0, seed=5 + i, sparks=5)
    h.pose(P(person.STAND, x=0.0, z=-0.13, tilt=8, waist=3, chest=-4, twist=-10, neck=-4, head=-6, turn=8, fr=(-0.34, 0.02, 14), fl=(0.30, 0, 0)))
    grasp.turn(h, 'r', (0.30, -0.64, 1.22), (0.75, -0.25, 0.35), (-0.15, 0.55, 0.75), elbow=(-0.7, -0.8, -0.1))
    grasp.turn(h, 'l', (0.52, 0.52, 1.34), (0.80, 0.20, 0.40), (-0.20, -0.50, 0.75), elbow=(-0.4, 0.9, -0.2))


def build(k, variant):
    (dragon if variant == 'drache' else man)(k)
