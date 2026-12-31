"""Diener des Lichts: leere Ruestung nach Ascharams Vorbild (raw/Ascharam.jpeg), innen nur Licht, Fluegel aus Metallfedern.
Kleine Diener und der Herold teilen Ruestung, Helm und Fluegel; die Krone traegt nur Ascharam."""
import math

import bpy
import numpy as np

import ash
import gear
import grasp
import person
import surface
import void
from person import P
from skin import unit


def feather(k, joint, mat, a, b, wide, face=(1, 0, 0), thick=0.010, line='feder'):
    """Metallfeder von a nach b: flache Klinge mit Grat, breite Seite nach `face`."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    side = unit(np.cross(unit(d), np.array(face, float)))
    out = np.cross(side, unit(d))
    v, f = [], []
    rows = ((0.0, 0.45), (0.12, 0.85), (0.45, 1.0), (0.78, 0.86), (0.92, 0.52), (1.0, 0.03))
    for t, w in rows:
        c = a + d * t - out * 0.05 * np.linalg.norm(d) * t * t
        v += [c + side * wide * w, c + out * thick, c - side * wide * w * 0.85, c - out * thick]
    for i in range(len(rows) - 1):
        f += [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for j in range(4)]
    me = bpy.data.meshes.new('feder')
    me.from_pydata([tuple(p) for p in v], [], f)
    o = bpy.data.objects.new('feder', me)
    k.scene.collection.objects.link(o)
    return k._finish(o, joint, mat, (0, 0, 0), (0, 0, 0), 0, line)


def wing(k, y, size=1.0, count=9, spread=1.0):
    """Fluegel am Gelenk chest: Goldbogen, lange Schwingen, kurze Deckfedern."""
    q = np.linspace(0, 1, count)
    arm = np.array([(-0.15, 0.09, 0.10), (-0.26, 0.30, 0.38), (-0.30, 0.56, 0.52), (-0.32, 0.86, 0.46)]) * [1, y * spread, 1] * [size, size, size]
    at = lambda t: np.array([np.interp(t, np.linspace(0, 1, 4), arm[:, i]) for i in range(3)])
    for lage, (mat, long, wide, off, name) in enumerate((('platte', 0.74, 0.056, 0.0, 'schwinge'), ('kante', 0.36, 0.050, 0.030, 'deckfeder'))):
        for i, t in enumerate(q):
            a = math.radians(-96 + 78 * t ** 1.3)  # innen nach unten, aussen zur Seite
            way = np.array([-0.10 - 0.05 * t, y * math.cos(a), math.sin(a)])
            stretch = (0.62 + 0.50 * math.sin(math.pi * min(1.0, 0.25 + 0.62 * t))) * size
            root = at(t) + [off * size + 0.004 * i, 0, 0]
            feather(k, 'chest', mat, root - way * 0.02, root + way * long * stretch, wide * size, (1, 0, 0), 0.009 * size, line='%s%d%d' % (name, y, i))
    dense = np.linspace(0, 1, 9)
    for i, (t, u) in enumerate(zip(dense, dense[1:])):
        void.rod(k, 'chest', 'kante', tuple(at(t) + [0.035 * size, 0, 0]), tuple(at(u) + [0.035 * size, 0, 0]), (0.040 - 0.026 * t) * size, (0.040 - 0.026 * u) * size, line='bogen%d' % y, verts=10)
    void.rod(k, 'chest', 'kante', tuple(at(1.0) + [0.035 * size, 0, 0]), tuple(at(1.0) + np.array([0.02, y * 0.13, 0.09]) * size), 0.018 * size, 0.002, line='bogen%d' % y)


def helmet(k, h, herald):
    """Leerer Helm mit spitzen Wangenplatten; wo ein Gesicht waere, steht nur Licht."""
    b = h.body
    s = b.size
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')
    k.joint('helm', 'head', (e[0] - 0.078 * s, 0, e[2]))
    k.joints['helm'].scale = (1.12, 1.12, 1.12)
    k.ball('helm', 'licht', (0.020 * s, 0, -0.005 * s), 0.098 * s, scale=(0.95, 0.88, 1.12), line='licht_g')
    k.ball('helm', 'kern', (0.085 * s, 0, 0.012 * s), 0.046 * s, scale=(0.7, 1.15, 0.8), line='licht_k')
    r = 0.132 * s
    ash.plate(k, 'helm', 'platte', [(-0.135 * s, r * 0.92, r * 0.90), (-0.04 * s, r, r * 0.97), (0.050 * s, r * 1.02, r)], arc=(52, 308), line='helm_b', trim='kante', trim_rows=(0,), trim_r=0.007 * s)
    k.ball('helm', 'platte', (0, 0, 0.052 * s), r * 1.03, scale=(1.02, 0.99, 0.86), line='helm_k')
    ash.plate(k, 'helm', 'kante', [(0.040 * s, r * 1.07, r * 1.04), (0.078 * s, r * 1.05, r * 1.02)], line='stirnreif', beak=0.10)
    for y in (-1, 1):  # Wangenplatten, laufen vorn spitz nach unten
        feather(k, 'helm', 'platte', (r * 0.66, y * r * 0.84, 0.055 * s), (r * 0.98, y * r * 0.60, -0.215 * s), 0.036 * s, (0.75, y * 0.70, 0), 0.010 * s, line='wange%d' % y)
        void.rod(k, 'helm', 'kante', (r * 0.90, y * r * 0.62, 0.040 * s), (r * 1.08, y * r * 0.50, -0.205 * s), 0.0075 * s, 0.003, line='wangenrand%d' % y)
    feather(k, 'helm', 'kante', (r * 1.08, 0, 0.085 * s), (r * 1.12, 0, 0.000), 0.020 * s, line='nase')
    n = 6 if herald else 4
    for i in range(n):  # Kamm aus Federn
        a = math.radians(58 + (100 if herald else 85) * i / (n - 1))
        root = np.array([math.cos(a) * r, 0, 0.052 * s + math.sin(a) * r * 0.86])
        way = np.array([math.cos(a) - 0.75, 0, math.sin(a) + 0.35])
        feather(k, 'helm', 'kante' if i % 2 else 'platte', root, root + unit(way) * (0.24 if herald else 0.17) * s * (1 - 0.06 * i), 0.030 * s, (0, 1, 0), 0.008 * s, line='kamm%d' % i)


def lance(k, long=1.75, blade=0.40, wide=0.052, bands=1.3, low=0.75):
    """Speer mit Ascharams gewundenen Baendern; Gelenk 'speer', Mitte des Griffs bei z 0, Spitze oben."""
    k.joint('speer', 'root', (0, 0, 1))
    top = long - low - blade
    void.rod(k, 'speer', 'schaft', (0, 0, -low), (0, 0, top + 0.06), 0.0175, line='schaft')
    void.rod(k, 'speer', 'kante', (0, 0, -low), (0, 0, -low - 0.14), 0.026, 0.002, line='schuh', verts=8)
    q = np.array([0.0, 0.05, 0.10, 0.30, 0.72, 1.0])
    half = np.array([0.30, 0.55, 1.0, 0.82, 0.62, 0.02]) * wide
    ash.blade(k, 'speer', 'klinge', np.stack([0 * q, top + q * blade], 1), np.stack([half, half], 1), thick=0.016)
    for y in (-1, 1):
        void.rod(k, 'speer', 'klinge', (y * 0.02, 0, top + 0.01), (y * 0.105, 0, top + 0.065), 0.016, 0.002, line='dorn')
        t = np.linspace(0, 1, 30)
        a = 2 * math.pi * bands * t + (0 if y > 0 else math.pi)
        r = 0.040 * np.sin(math.pi * np.clip(t, 0.06, 0.94)) + 0.010
        ash.wulst(k, 'speer', 'kante', np.stack([r * np.cos(a), r * np.sin(a), top - 0.36 + 0.37 * t], 1), 0.0095, line='band%d' % y)
    k.ball('speer', 'licht', (0, 0, top - 0.17), 0.021, scale=(1, 1, 5.5), line='licht_s')
    person.bolt(k, 'speer', [((-1) ** j * 0.008, -0.018, top + 0.10 + 0.030 * j) for j in range(6)], r=0.0055, mat='licht')


def build(k, herald=False):
    h = person.make(k, size=1.06 if herald else 0.90)
    b, st = h.body, h.state
    s = b.size
    surface.studio(k, key=4.8, sky='#a6abb6')
    surface.steel(k, 'platte', '#a99f86', '#3f3220', '#fff8e4', dents=0.45, scale=7, amount=0.75)
    surface.steel(k, 'kante', '#c59a45', '#53380f', '#ffeab0', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#cfcdc6', '#6a6250', '#ffffff', dents=0.12, amount=0.3)
    surface.steel(k, 'schaft', '#7c6338', '#33230f', '#d8bb7c', dents=0.2, amount=0.5)
    surface.cloth(k, 'tuch', '#6b5e4e', '#241c15', '#b3a186', second='#d8c48c', soil=0.6, worn=0.8)
    k.lit('innen', '#e8b95c', 0.55)
    k.glow('licht', '#ffe9a0', 2.2)
    k.glow('kern', '#fffdf2', 3.0)
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'locker' if herald else 'griff')
    person.coat(k, h, 'innen', 'innen', None)  # das Licht in der Ruestung
    k.cyl('neck', 'innen', (0.01, 0, 0.05), 0.058 * s, 0.22 * s, line='innenhals')
    person.cuirass(k, h, 'brust', 'platte', hips + 0.09 * s, neck - 0.015)
    helmet(k, h, herald)
    ash.plate(k, 'neck', 'platte', [(0.070 * s, 0.112 * s, 0.114 * s), (0.005, 0.114 * s, 0.122 * s), (-0.045 * s, 0.152 * s, 0.178 * s)], loc=(0.012, 0, 0), arc=(24, 336), line='halsberge', trim='kante', trim_rows=(0,), trim_r=0.009)
    front, t = gear.Front(h, 0.047), np.linspace(0, 1, 9)
    for y in (-1, 1):
        front.line(k, 'borte', 'kante', np.stack([y * 0.19 * s * t, neck + (-0.17 + 0.10 * t) * s], 1), 0.0095, tip=1.0)
        front.line(k, 'borte', 'kante', np.stack([y * 0.17 * s * t, neck + (-0.36 + 0.09 * t ** 2) * s], 1), 0.0085, tip=1.0)
        front.vine(k, 'kante', (y * 0.075 * s, neck - 0.215 * s), 0.060 * s, y)
    front.line(k, 'grat', 'kante', [(0, neck - 0.17 * s), (0, hips + 0.23 * s)], 0.009, tip=0.8)
    front.line(k, 'glut_f', 'licht', [(0.02, neck - 0.20 * s), (0.055 * s, neck - 0.27 * s), (0.035 * s, neck - 0.33 * s), (0.085 * s, neck - 0.42 * s)], 0.0085, tip=0.3)  # Fuge, durch die es scheint
    front.runes(k, 'licht', [(-0.125 * s, neck - 0.125 * s), (-0.065 * s, neck - 0.145 * s), (0.065 * s, neck - 0.145 * s), (0.125 * s, neck - 0.125 * s)], size=0.052 * s, r=0.0062)
    # Schossplatten rundum, darunter bleibt es hell
    for i in range(2):
        ash.plate(k, 'hips', 'platte', [((0.04 - 0.085 * i) * s, (0.200 + 0.018 * i) * s, (0.220 + 0.018 * i) * s), ((0.135 - 0.085 * i) * s, (0.178 + 0.018 * i) * s, (0.198 + 0.018 * i) * s)], loc=(0.005, 0, 0), line='schoss%d' % i, trim='kante', trim_rows=(0,), trim_r=0.008)
    for a in (0, -52, 52, -104, 104, 180):
        c, q = math.cos(math.radians(a)), math.sin(math.radians(a))
        feather(k, 'hips', 'platte', (0.205 * s * c, 0.225 * s * q, -0.02 * s), (0.270 * s * c, 0.290 * s * q, (-0.36 if a in (0, 180) else -0.29) * s), 0.066 * s, (c, q, 0.0), 0.012, line='lamelle%d' % a)
    for side, y in (('l', 1), ('r', -1)):
        at, tilt = (0, y * 0.030 * s, 0), (y * -16, 0, 0)
        k.ball('arm_' + side, 'platte', (0, y * 0.030 * s, 0.050 * s), 0.140 * s, scale=(1.05, 1, 0.80), rot=tilt, line='schulter' + side)
        ash.plate(k, 'arm_' + side, 'platte', [(-0.055 * s, 0.166 * s, 0.162 * s), (0.030 * s, 0.146 * s, 0.140 * s)], loc=at, rot=tilt, line='rand' + side, trim='kante', trim_rows=(0, 1), trim_r=0.010)
        feather(k, 'arm_' + side, 'kante', (0.02, y * 0.07 * s, 0.10 * s), (-0.05, y * 0.16 * s, (0.34 if herald else 0.27) * s), 0.042 * s, (1, 0, 0), line='zacke' + side)
        person.glyphs(k, 'arm_' + side, 'licht', (0, y * 0.030 * s, 0.050 * s), (0.154 * s, 0.148 * s, 0.118 * s), [(-70, 18), (-20, 18)], r=0.0065, size=24)
        for i in range(4):
            r = (0.106 - 0.005 * i) * s
            ash.plate(k, 'arm_' + side, 'platte', [((-0.125 - 0.055 * i) * s, r, r), ((-0.060 - 0.055 * i) * s, r * 0.88, r * 0.88)], line='oberarm%d%s' % (i, side), trim='kante', trim_rows=(0,), trim_r=0.006)
        k.ball('fore_' + side, 'platte', (-0.02, 0, 0.0), 0.078 * s, line='ellbogen' + side)
        ash.plate(k, 'fore_' + side, 'platte', [(-0.035 * s, 0.086 * s, 0.083 * s), (-0.10 * s, 0.074 * s, 0.072 * s), (-0.235 * s, 0.056 * s, 0.054 * s)], line='schiene' + side, trim='kante', trim_r=0.008)
        ash.plate(k, 'thigh_' + side, 'platte', [(-0.34 * s, 0.092 * s, 0.088 * s), (-0.12 * s, 0.112 * s, 0.104 * s)], line='diechling' + side, trim='kante', trim_rows=(0,), trim_r=0.007)
        k.ball('shin_' + side, 'kante', (0.050 * s, 0, 0.02), 0.064 * s, scale=(0.7, 1, 1.1), line='knie' + side)
        ash.plate(k, 'shin_' + side, 'platte', [(0.0, 0.090 * s, 0.086 * s), (-0.12 * s, 0.090 * s, 0.084 * s), (-0.35 * s, 0.062 * s, 0.060 * s)], line='beinschiene' + side, trim='kante', trim_r=0.008, beak=0.12)
        wing(k, y, 1.10 * s if herald else 1.0 * s, 10 if herald else 8)
    gear.boots(k, h, 'platte', 'kante', top=0.40)
    person.hands(k, h, 'platte')
    gear.glow_lamp(k, 'helm', (0.24 * s, -0.05, 0.02), '#ffe2a0', 5.0 if herald else 3.0)
    return h
