"""Blutsonne, Koenig von Gol'dagath, nach dem gemalten Portraet: massig, rote Kriegsbemalung, hohe Krone aus Eisen, Knochen und Schaedeln, geflochtener Bart, schwere Felle an Eisenringen,
Schuppenpanzer ueber Kette, doppelte Koenigsaxt. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import north
import person
import surface
import void
from person import P

FILES = {'units/enemies/gol_boss_blutsonne': 0}
SETUP = dict(ppm=189.0)
PAINT = surface.brush(fine=clan.FINE + ('krone', 'knochen', 'kiefer', 'hirn', 'zahnluecke', 'schuppe'), quiet=clan.QUIET + ('zahnluecke',))


class King(person.Giant):
    LIMBS = dict(arm=1.14, fore=1.14, thigh=1.16, shin=1.12)
    WIDE = 0.050

    def shape(self):
        super().shape()
        w = self.of
        self.v[:, 0] *= 1 - 0.20 * w['waist']
        self.v[:, 1] *= 1 - 0.14 * w['waist']


def paint(b):
    """Rote Baender ueber Stirn, Augen, Wangen und Nase, verwischt."""
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2
    x, y, z = b.v.T
    dy, dz = np.abs(y - e[1]), z - e[2]
    on = (dz > 0.040) & (np.abs(np.mod(dz + 0.35 * dy, 0.036) - 0.018) < 0.0105)
    on |= (dz < 0.012) & (dz > -0.075) & (dy > 0.016) & (np.abs(np.mod(dz + 0.55 * dy, 0.034) - 0.017) < 0.0095)
    on |= (dy < 0.011) & (dz < 0.010) & (dz > -0.045)
    return 0.92 * on * np.clip(ash.cloud(b.v, 0.03, 3) * 0.6 + 1.0, 0.45, 1) * (b.of['head'] > 0.5) * (x > b.head_of('head')[0] - 0.01)


def crown(k, h, s):
    """Eisenreif, darauf abwechselnd hohe Zacken und Knochen, davor Schaedel und Reisszaehne."""
    e = clan.eye_at(h)
    k.joint('krone', 'head', (e[0] - 0.088 * s, 0, e[2] + 0.075 * s))
    k.rot('krone', -4)
    r = 0.139 * s
    ash.plate(k, 'krone', 'stahl', [(-0.012 * s, r * 1.07, r * 1.0), (0.060 * s, r * 1.10, r * 1.03)], line='krone_reif', trim='kante', trim_r=0.0085)
    for i in range(12):
        a = 2 * math.pi * i / 12
        c, d = math.cos(a), math.sin(a)
        long = (0.33 if i == 0 else 0.23 if i % 2 == 0 else 0.15) * s
        wide = (0.030 if i == 0 else 0.022) * s
        root = np.array([r * 1.12 * c, r * 1.05 * d, 0.030 * s])
        tip = np.array([r * 1.30 * c, r * 1.24 * d, 0.060 * s + long])
        mid = root * 0.55 + tip * 0.45
        void.rod(k, 'krone', 'stahl' if i % 2 == 0 else 'knochen', tuple(root), tuple(mid), wide * 0.75, wide, line='krone_z%d' % (i % 2), verts=4 if i % 2 == 0 else 8)
        void.rod(k, 'krone', 'stahl' if i % 2 == 0 else 'knochen', tuple(mid), tuple(tip), wide, 0.001, line='krone_z%d' % (i % 2), verts=4 if i % 2 == 0 else 8)
    for a in (-62, 62, -128, 128):
        q = math.radians(a)
        north.skull(k, (r * 1.24 * math.cos(q), r * 1.17 * math.sin(q), 0.055 * s), size=0.036 * s, turn=a, joint='krone')
    for a in (-32, -16, 16, 32):  # Reisszaehne haengen ueber die Stirn
        q = math.radians(a)
        void.rod(k, 'krone', 'knochen', (r * 1.14 * math.cos(q), r * 1.07 * math.sin(q), 0.035 * s), (r * 1.17 * math.cos(q), r * 1.10 * math.sin(q), -0.045 * s), 0.0115 * s, 0.001, line='krone_zahn', verts=7)


def build(k, variant):
    h = clan.build(k, size=1.13, skin=('#b9805f', '#59311f', '#e3b08c'), hair=('#2e211a', '#0d0806', '#6b5240'), pelt_=('#6d5a45', '#231810', '#bfa98a'), cloth=('#5a1f1c', '#1c0807', '#8f4038'),
                   arms='kette', beard=0.19, sides=0.42, back=0.44, collar=0.17, long=0.17, paint=paint, mark='#a3150f', kind=King, belt=-0.035, bracers='stahl')
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    k.soft('hoehle', '#120c09', '#050302')
    surface.steel(k, 'schuppen', '#54524f', '#2b1a12', '#c4beb4', dents=0.3, scale=9, amount=0.85)
    crown(k, h, s)
    e = clan.eye_at(h)
    for y, long, r in ((0.0, 0.40, 0.042), (-0.070, 0.30, 0.025), (0.070, 0.30, 0.025), (-0.110, 0.34, 0.020), (0.110, 0.34, 0.020)):
        gear.braid(k, 'haar', corpse.on(k, 'head', (e[0] + 0.040 - 0.70 * abs(y), y, e[2] - (0.190 if abs(y) < 0.1 else 0.10) * s)), st, long, r=r, ring='kante', seed=int(20 + y * 100), lean=(0.08, 0.0))
    clan.scales(k, h, 'schuppen', hips + 0.17, neck - 0.14, wide=0.20, size=1.15, off=0.050)
    front = gear.Front(h, 0.070)
    front.line(k, 'riemen', 'leder', [(-0.18, neck - 0.10), (0.02, neck - 0.29), (0.19, hips + 0.20)], 0.026, flat=0.35, tip=1.0, steps=40)
    front.buckle(k, 'schnalle_r', 'kante', (0.0, neck - 0.27), -42, wide=0.030, high=0.038)
    clan.pauldrons(k, h, r=0.146, count=3)
    for y in (-1, 1):  # Fellmantel haengt an Eisenringen
        k.ring('chest', 'kante', (0.275, y * 0.150, 0.170), 0.040, 0.0100, rot=(0, 78, y * 18), line='ring')
        k.box('chest', 'leder', (0.262, y * 0.175, 0.225), (0.016, 0.040, 0.090), rot=(y * 24, 0, y * 18), bevel=0.004, line='riemen_m%d' % y)
        k.ring('chest', 'kante', (0.290, y * 0.150, 0.110), 0.017, 0.0065, rot=(90, 0, 0), line='kettenglied')
        void.rod(k, 'chest', 'knochen', (0.292, y * 0.150, 0.095), (0.296, y * 0.150, 0.010), 0.0125, 0.001, line='knochen', verts=7)
    clan.fur(k, 'fellmantel', 'chest', st, [(0.28 - 0.115 * i, (0.215 + 0.004 * i) * s, (0.275 - 0.004 * i) * s) for i in range(10)], (84, 276), 58, 0.27 * s, radius=0.0125, seed=8)
    for q in 'lr':
        ash.plate(k, 'shin_' + q, 'stahl', [(0.02, 0.108, 0.102), (-0.12, 0.108, 0.102), (-0.34, 0.086, 0.084)], line='beinschiene' + q, trim='kante', trim_r=0.009, beak=0.12)
        k.ball('shin_' + q, 'stahl', (0.062, 0, 0.03), 0.080, scale=(0.7, 1, 1.05), line='knie' + q)
    north.skull(k, (0.262 * s, 0, 0.092), size=0.050 * s, joint='hips')  # Schaedel als Guertelschnalle
    surface.steel(k, 'klinge', '#a9aeb5', '#4b3a34', '#ffffff', dents=0.3, amount=0.45, scale=8)
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=1.12, grip=0.96, reach=0.30, high=0.25, double=True, r=0.024)
    void.rod(k, 'axt', 'stahl', (0, 0, 1.11), (0, 0, 1.27), 0.030, 0.002, line='dorn_o', verts=4)
    for z in (0.40, -0.50, -0.94):
        k.cyl('axt', 'stahl', (0, 0, z), 0.034, 0.05, line='zwinge')
    k.joints['axt'].location = (0.30, -0.60, 1.00)
    k.rot('axt', -9, roll=13, twist=42)
    h.pose(P(person.STAND, twist=-4, chest=-2, fr=(-0.16, 0, 0), fl=(0.22, 0, 0), z=-0.05, neck=0, head=-4, turn=-2))
    grasp.hold(h, 'r', 'axt', 0.16, elbow=(-0.6, -0.8, -0.1))
    grasp.turn(h, 'l', (0.20, 0.45, 1.02), (0.55, -0.35, -0.75), (-0.1, -0.9, 0.4), elbow=(-0.6, 0.9, 0.0))
