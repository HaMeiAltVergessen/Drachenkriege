"""Surt, Illyas Vater: ein Baer von einem Mann ohne Fell. Kahle verbrannte Haut mit Glutrissen, Hoerner, Bart und Haar aus Feuer, nordisches Eisen, riesige alte Axt,
Illyas eisblaue Augen. Letzte Phase (_form): er verbrennt, uebrig ist nur Flamme in der alten Ruestung."""
import math

import numpy as np

import ash
import clan
import demon
import gear
import grasp
import person
import surface
import void
from demon import horn, spike, tongues
from person import P

FILES = {'units/enemies/drc_surt': 'mann', 'units/enemies/drc_surt_form': 'flamme'}
NO_FACE = ('units/enemies/drc_surt_form',)
SETUP = dict(ppm=164.0)
PORTRAIT = (0.10, 0.0, 1.90, 1.00)
PAINT = surface.brush(glow=('glut', 'flamme', 'feuer', 'eis'), halo=0.85, fine=('niete', 'rune', 'zahn', 'horn', 'knoten'), quiet=('niete', 'rune', 'knoten'), deep=(0.100, 0.045, 0.035), ink=np.array([0.075, 0.038, 0.030], np.float32))


def great_axe(k):
    k.joint('axt', 'root', (0, 0, 1))
    void.rod(k, 'axt', 'holz', (0, 0, -0.98), (0, 0, 0.92), 0.026, line='stiel', verts=10)
    for z in (-0.96, 0.42, 0.90):
        k.cyl('axt', 'stahl', (0, 0, z), 0.038, 0.05, line='zwinge')
    for z in np.linspace(-0.12, 0.16, 8):
        k.ring('axt', 'leder', (0, 0, z), 0.027, 0.008, rot=(0, 14, 0), line='wicklung')
    for y in (-1, 1):
        clan.axe_head(k, 'axt', 0.68, reach=0.44 if y > 0 else 0.15, high=0.36 if y > 0 else 0.11, mat='klinge', back=y < 0)
        for i, (x, z) in enumerate(() if y < 0 else ((0.12, 0.60), (0.19, 0.68), (0.12, 0.76))):  # gluehende Runen auf dem Blatt
            for side in (-1, 1):
                zig = [(y * (x + dx), side * 0.030, z + dz) for dx, dz in ((-0.022, -0.030), (-0.022, 0.030), (0.022, 0.006), (-0.022, -0.012))]
                ash.wulst(k, 'axt', 'glut', zig, 0.0055, line='rune')
    spike(k, 'axt', (0, 0, 0.90), (0, 0, 1.12), 0.032, 'stahl')


def armour(k, h, s, st, burning):
    """Nordisches Eisen: Bauchgurt, eine grosse Schulter, Schienen, Stiefel, Kette quer ueber der Brust."""
    ash.drape(k, 'schurz', 'schuerze', ash.around(k, 'hips', 0.240 * s, 0.264 * s, 0.05, 0.0, arc=(-178, 178)), 0.52 * s, st, rows=36, cols=90, rag=0.45, sway=0.04, tone=ash.folds(13, 0.98, lambda u, t: np.clip((t - 0.7) * 3, 0, 1)), out=0.06, seed=3)
    for i in range(3):  # Bauchreifen
        ash.plate(k, 'hips', 'stahl', [((0.020 + 0.075 * i) * s, (0.262 - 0.004 * i) * s, (0.282 - 0.004 * i) * s), ((0.105 + 0.075 * i) * s, (0.254 - 0.004 * i) * s, (0.272 - 0.004 * i) * s)], loc=(0.012, 0, 0), line='bauch%d' % i, trim='kante', trim_rows=(0,), trim_r=0.008)
        gear.rivets(k, 'hips', 'kante', (0.062 + 0.075 * i) * s, 0.266 * s, 0.286 * s, range(-165, 180, 30), 0.0110, (0.012, 0, 0), line='niete')
    k.cyl('hips', 'kante', (0.294 * s, 0, 0.085 * s), 0.092 * s, 0.030, rot=(0, 90, 0), verts=24, line='schnalle')
    for a in range(4):  # Knoten auf der Schnalle
        q = math.radians(45 + 90 * a)
        k.ring('hips', 'stahl', (0.294 * s + 0.018, 0.032 * s * math.cos(q), 0.085 * s + 0.032 * s * math.sin(q)), 0.030 * s, 0.0070, rot=(0, 90, 0), line='knoten')
    for side, y in (('l', 1), ('r', -1)):
        if side == 'l' or burning:
            k.ball('arm_' + side, 'stahl', (0, y * 0.030 * s, 0.055 * s), 0.168 * s, scale=(1.05, 1, 0.78), rot=(y * -14, 0, 0), line='schulter' + side)
            for i in range(3):
                r = (0.186 - 0.014 * i) * s
                ash.plate(k, 'arm_' + side, 'stahl', [((-0.050 - 0.062 * i) * s, r, r * 0.98), ((0.025 - 0.062 * i) * s, r * 0.88, r * 0.86)], loc=(0, y * 0.030 * s, 0), rot=(y * -14, 0, 0), line='geschiebe%d%s' % (i, side), trim='kante', trim_rows=(0,), trim_r=0.010)
            for w in (-0.07, 0.03, 0.12):
                spike(k, 'arm_' + side, (w * s, y * 0.05 * s, 0.165 * s), (w * 1.4 * s, y * 0.12 * s, 0.30 * s), 0.030 * s)
        ash.plate(k, 'fore_' + side, 'stahl', [(-0.01 * s, 0.112 * s, 0.108 * s), (-0.12 * s, 0.102 * s, 0.098 * s), (-0.235 * s, 0.076 * s, 0.074 * s)], line='schiene' + side, trim='kante', trim_r=0.010)
        for z in (-0.055, -0.165):
            gear.rivets(k, 'fore_' + side, 'kante', z * s, 0.106 * s + 0.16 * (z + 0.055) * s, 0.103 * s + 0.16 * (z + 0.055) * s, range(-150, 180, 60), 0.0105, line='niete')
        ash.plate(k, 'shin_' + side, 'stahl', [(0.030 * s, 0.112 * s, 0.106 * s), (-0.12 * s, 0.108 * s, 0.102 * s), (-0.36 * s, 0.082 * s, 0.078 * s)], line='beinschiene' + side, trim='kante', trim_r=0.010, beak=0.12)


def build(k, variant):
    burning = variant == 'flamme'
    big, person.HEAD = person.HEAD, 1.18
    h = person.make(k, size=1.20, kind=person.Giant)
    person.HEAD = big
    if burning:
        demon.mats(k, tones=('#ff9a30', '#d9480f', '#ffe08a'), hot=2.4)
    else:
        demon.mats(k, tones=('#6b3a2c', '#200d08', '#b57a5c'), hot=2.6)
    surface.studio(k, key=5.0, rim=5.4, ground='#6a3216')
    surface.steel(k, 'stahl', '#565458', '#241a18', '#c6bfba', dents=0.7, scale=6, amount=0.75)
    surface.steel(k, 'kante', '#85807c', '#3a2a22', '#eae2d8', dents=0.3, scale=10)
    surface.steel(k, 'klinge', '#6a6666', '#2c1d18', '#ded6d0', dents=0.8, scale=6, amount=0.7)
    surface.cloth(k, 'schuerze', '#43302a', '#150c09', '#75594a', second='#0d0807', soil=0.8, worn=0.9)
    surface.cloth(k, 'hose', '#33241f', '#100908', '#5f483c', soil=0.5)
    surface.wood(k, 'holz', '#4a3022', '#170c07', '#80573c')
    k.glow('eis', '#a9dcff', 2.2)
    for name, color, watt in (('feuer0', '#e04a16', 1.4), ('feuer1', '#ff9a2a', 1.7), ('feuer2', '#ffe08c', 2.0)):
        k.glow(name, color, watt)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    demon.burnt(b, cell=0.13, width=0.016, amount=0.62)
    if burning:
        k.lit('haut', '#f0600f', 0.95)
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='eis', keep=np.ones(len(b.v), bool))
    person.gaze(k, h, 'eis', 0.62 if not burning else 0.95)
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')
    if not burning:
        clan.trousers(k, h)
    x, z = e[0] - 0.055 * s, e[2] + 0.070 * s
    for y in (-1, 1):  # schwere Stierhoerner
        horn(k, 'head', [(x, y * 0.070 * s, z), (x - 0.02 * s, y * 0.20 * s, z + 0.03 * s), (x + 0.03 * s, y * 0.31 * s, z + 0.12 * s), (x + 0.09 * s, y * 0.32 * s, z + 0.27 * s), (x + 0.11 * s, y * 0.26 * s, z + 0.38 * s)], 0.056 * s, rings='stahl')
    # Haar und Bart aus Feuer, je drei Lagen
    rng = np.random.default_rng(7)
    head = np.array([e[0] - 0.090 * s, 0, e[2] + 0.030 * s])
    for lage, (count, long, r, push) in enumerate(((95, 0.30, 0.034, 0.0), (75, 0.25, 0.026, 0.012), (40, 0.17, 0.016, 0.024))):
        a, u = rng.uniform(75, 285, count), rng.uniform(-0.35, 1.0, count)
        top = rng.random(count) < 0.35  # auch ueber den Scheitel
        a = np.where(top, rng.uniform(-60, 60, count), a)
        u = np.where(top, rng.uniform(0.72, 1.0, count), u)
        q = np.radians(a)
        out = np.stack([np.sqrt(1 - u ** 2) * np.cos(q), np.sqrt(1 - u ** 2) * np.sin(q), u], 1)
        tongues(k, 'feuerhaar%d' % lage, 'feuer%d' % lage, 'head', head + out * [0.118 * s, 0.100 * s, 0.128 * s], out * [1, 1, 0.4] + [-1.1, 0, 0.10], long * s, r * s, seed=5 + lage)
        count = int(count * 0.85)
        q, v = np.radians(rng.uniform(-88, 88, count)), rng.random(count)
        root = np.stack([e[0] - 0.080 * s + (0.112 - 0.020 * v) * s * np.cos(q) + push * s, 0.096 * s * np.sin(q), e[2] + (-0.088 - 0.055 * v) * s], 1)
        way = np.stack([0.55 * np.cos(q) + 0.15, 0.55 * np.sin(q), -0.95 + 0 * q], 1)
        tongues(k, 'feuerbart%d' % lage, 'feuer%d' % lage, 'head', root, way, (long + 0.05) * s, r * 0.95 * s, seed=15 + lage, rise=0.10)
    k.soft('braue', '#1c0e0a', '#0a0504')
    for y in (-1, 1):
        for lage in (1, 2):
            tongues(k, 'braue%d%d' % (y, lage), 'feuer%d' % lage, 'head', np.array([[e[0] + 0.012 * s, y * t * s, e[2] + 0.030 * s] for t in (0.018, 0.034, 0.050, 0.064)]), np.array([[0.35, y * 0.8, 0.5]] * 4), 0.060 * s, 0.011 * s, seed=lage)
    gear.boots(k, h, 'stahl', 'kante', top=0.45)
    armour(k, h, s, st, burning)
    # Kette quer ueber die Brust, Riemen der Schulter
    front = gear.Front(h, 0.020)
    front.line(k, 'riemen', 'leder', [(0.185 * s, neck - 0.06 * s), (0.03 * s, neck - 0.26 * s), (-0.20 * s, hips + 0.26 * s)], 0.030, flat=0.34, tip=1.0, steps=50)
    front.off = 0.045
    for i in range(6):
        t = (i + 0.5) / 6
        front.line(k, 'niete', 'kante', [(0.185 * s - 0.385 * s * t - 0.006, neck - 0.06 * s - (neck - hips - 0.32 * s) * t), (0.185 * s - 0.385 * s * t + 0.006, neck - 0.06 * s - (neck - hips - 0.32 * s) * t)], 0.014, tip=1.0)
    if burning:  # Flammen schlagen aus Hals, Schultern, Armen, Guertel und Beinen
        for joint, at, high, wide in (('arm_l', (0, 0.05, -0.16), 0.34, 0.09), ('arm_r', (0, -0.05, -0.16), 0.34, 0.09), ('fore_l', (0, 0, -0.02), 0.26, 0.07), ('fore_r', (0, 0, -0.02), 0.26, 0.07),
                                      ('hips', (0.10, -0.14, 0.24), 0.30, 0.10), ('hips', (0.06, 0.18, 0.24), 0.30, 0.09), ('shin_r', (0.02, 0, -0.02), 0.26, 0.08), ('shin_l', (0.02, 0, -0.02), 0.26, 0.08)):
            gear.flame(k, joint, at, high=high * s, wide=wide * s, light=2.5, sparks=6, seed=int(100 * high) + len(joint))
    great_axe(k)
    if burning:
        k.joints['axt'].location = (0.44, -0.74, 1.42)
        k.rot('axt', 14, roll=16, twist=-135)
        h.pose(P(person.STAND, tilt=9, waist=6, chest=6, twist=-10, neck=-6, head=-12, turn=6, z=-0.13, fr=(-0.32, 0, 0), fl=(0.32, 0, 0)))
        grasp.hold(h, 'r', 'axt', 0.0, elbow=(-0.7, -0.8, 0.0))
        grasp.turn(h, 'l', (0.62, 0.52, 1.22), (0.80, -0.10, 0.35), (0.0, -0.95, 0.10), elbow=(-0.4, 0.9, -0.1))
        k.joint('faust', 'root', (0, 0, 0))
        grasp.set_at(k, 'faust', grasp.palm_at(h, 'l', 0.03, 0.06))
        gear.flame(k, 'faust', (0, 0, 0), high=0.34, wide=0.09, light=4.0, sparks=8, seed=6)
        gear.flame(k, 'axt', (0.10, 0, 0.72), high=0.42, wide=0.12, light=4.0, sparks=10, seed=9)
        return
    k.joints['axt'].location = (0.40, -0.68, 1.30)
    k.rot('axt', 5, roll=12, twist=-135)
    h.pose(P(person.STAND, tilt=3, waist=3, chest=3, twist=-8, neck=0, head=-6, turn=4, z=-0.09, fr=(-0.24, 0, 0), fl=(0.26, 0, 0)))
    grasp.hold(h, 'r', 'axt', 0.03, elbow=(-0.7, -0.8, 0.0))
    grasp.turn(h, 'l', (0.34, 0.52, 1.04), (0.75, -0.15, -0.35), (0.05, -0.95, 0.0), elbow=(-0.5, 0.9, 0.0))
