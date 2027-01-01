"""Erweckte in drei Gestalten nach raw/erweckte.jpeg: Bauer mit Sichel, Frau im Grabtuch, Soldat mit zerbrochenem Saebel. Graue Haut, Knochen, offene Wunden, violett glimmende Augen."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import person
import risen
import south
import void
from person import P

FILES = {'units/enemies/hrk_risen': 'bauer', 'units/enemies/hrk_risen_b': 'frau', 'units/enemies/hrk_risen_c': 'soldat'}
NO_FACE = ('units/enemies/hrk_risen_b', 'units/enemies/hrk_risen_c')
SETUP = dict(ppm=200.0)
PORTRAIT = (0.10, 0.0, 1.50, 0.66)
PAINT = south.paint(glow=('glut_auge', 'auge_g'), halo=0.35, fine=('rippe', 'zahn'), quiet=('zahn',))


class DeadWoman(risen.Dead):
    LIMBS = dict(arm=0.52, fore=0.60, thigh=0.66, shin=0.64)

    def shape(self):
        super().shape()
        w = self.of
        self.v[:, 1] *= 1 - 0.10 * w['chest'] - 0.06 * w['waist'] - 0.10 * w['neck']


def farmer(k):
    h = risen.build(k, size=0.98, top='hemd', legs='hose', mane=dict(sides=0.05, back=0.12, cap=0.07, brow=0.0, loose=8, swept=1.0), right='griff', left='offen', hemd=('#9a8d74', '#3a3026', '#c9bb9c'), hose=('#4c4034', '#17110d', '#7c6c58'),
                    cut=lambda b: (b.n[:, 0] > 0.1) & (np.abs(b.v[:, 1] + 0.03) < 0.062) & (b.v[:, 2] > b.head_of('neck')[2] - 0.30) & (b.of['chest'] + b.of['waist'] + b.of['neck'] > 0.4))
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    risen.jaw(k, h)
    risen.wound(k, h, -0.035, neck - 0.20, 0.050, 0.120, 4)
    # Weste ueber dem Leinenhemd
    ash.garment(k, 'weste', 'leder', b, (b.of['chest'] + b.of['waist'] > 0.6) & ~((b.n[:, 0] > 0.1) & (np.abs(b.v[:, 1] + 0.02) < 0.085)), None, rounds=18, push=0.034)
    front = gear.Front(h, 0.040)
    for i in range(4):
        z = neck - 0.15 - 0.055 * i
        front.line(k, 'schnuerung', 'sehne', [(-0.105, z), (0.065, z - 0.030)], 0.0062, tip=1.0)
    south.robe(k, h, 'hemd', long=0.34, rx=0.155, ry=0.172, rag=0.8, holes=0.02, flare=0.35)
    k.ring('hips', 'sehne', (0, 0, 0.09), 0.158, 0.016, line='strick')
    for q in 'lr':
        risen.rags(k, h, 'arm_' + q, 'hemd', r=0.055, z=-0.20, long=0.15)
        risen.rags(k, h, 'shin_' + q, 'hose', r=0.058, z=-0.20, long=0.10)
        risen.wraps(k, h, 'shin_' + q, 'hemd', z=(-0.26, -0.40), count=5, r=0.052, loose=0, seed=ord(q))
    k.joint('sichel', 'root', (0, 0, 1))
    k.cyl('sichel', 'holz', (0, 0, 0.01), 0.019, 0.32, line='heft')
    a = np.linspace(-2.6, 0.5, 26)
    path = np.stack([0.02 + 0.175 * (1 + np.cos(a)) - 0.02, 0.24 + 0.175 * np.sin(a)], 1)
    u = np.linspace(0, 1, 26)
    ash.blade(k, 'sichel', 'klinge', path[::1], np.stack([0.004 + 0 * u, 0.030 * np.clip((1 - u) / 0.5, 0.05, 1)], 1), thick=0.010, line='klinge', notch=0.4)
    k.joints['sichel'].location = (0.34, -0.46, 1.06)
    k.rot('sichel', 48, roll=10)
    h.pose(P(person.STAND, tilt=8, waist=6, chest=5, twist=-10, fr=(-0.26, 0, 0), fl=(0.24, 0.02, 0), z=-0.10, neck=0, head=-22, turn=4))
    grasp.hold(h, 'r', 'sichel', -0.04, elbow=(-0.8, -0.7, 0.0))
    grasp.turn(h, 'l', (0.60, 0.26, 1.36), (0.88, -0.10, 0.25), (0.20, 0.0, -0.95), elbow=(-0.2, 0.9, -0.4))


def woman(k):
    h = risen.build(k, size=0.93, skin=risen.GREEN, kind=DeadWoman, flesh=0.5, seed=8, top='tuch', legs='hose', mane=dict(sides=0.30, back=0.42, cap=0.12, brow=0.0, loose=30, swept=0.75), right='offen', left='offen', hair=('#3a3330', '#0f0c0b', '#786d64'),
                    tuch=('#6d5a5a', '#241a1b', '#a08a86'), hose=('#4a3d3a', '#16100f', '#77655f'), stola=('#b9ac8d', '#4f4430', '#e4dabd'))
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    risen.jaw(k, h)
    south.robe(k, h, 'tuch', long=1.00, rx=0.150, ry=0.168, rag=0.45, holes=0.025, count=19, flare=0.75)
    south.robe(k, h, 'stola', long=0.60, rx=0.158, ry=0.176, arc=(-70, 110), rag=0.6, holes=0.03, count=11, name='grabtuch', seed=9)
    risen.wound(k, h, 0.045, neck - 0.27, 0.050, 0.085, 3, off=0.030)
    front = gear.Front(h, 0.038)
    for i in range(6):  # Grabbinden quer ueber die Brust
        z = neck - 0.06 - 0.055 * i
        front.line(k, 'binde%d' % (i % 2), 'stola', [(-0.15, z + 0.030 * (-1) ** i), (0, z), (0.15, z - 0.026 * (-1) ** i)], 0.022, flat=0.35, tip=0.95, steps=24) if i not in (3, 4) else None
    k.ring('hips', 'stola', (0, 0, 0.09), 0.160, 0.018, line='guertel')
    for q in 'lr':
        risen.wraps(k, h, 'fore_' + q, 'stola', z=(-0.03, -0.17), count=5, r=0.046, loose=0.30, seed=ord(q))
        risen.rags(k, h, 'arm_' + q, 'tuch', r=0.050, z=-0.20, long=0.16)
    south.cape(k, h, 'stola', long=0.95, arc=(95, 265), rag=0.7, holes=0.03, ry=0.190)
    h.pose(P(person.STAND, tilt=9, waist=6, chest=8, twist=-10, fr=(-0.14, 0, 0), fl=(0.16, 0.02, 8), z=-0.06, neck=0, head=-18, turn=-4))
    grasp.turn(h, 'r', (0.58, -0.30, 1.30), (0.85, 0.10, -0.10), (0.05, 0.0, -1.0), elbow=(-0.2, -0.9, -0.3))
    grasp.turn(h, 'l', (0.56, 0.24, 1.46), (0.85, -0.05, 0.25), (0.20, 0.0, -0.95), elbow=(-0.1, 0.9, -0.3))


def soldier(k):
    h = risen.build(k, size=1.02, flesh=0.65, seed=5, top='dunkel', legs='hose', mane=None, right='griff', left='locker', boots='leder', dunkel=('#45302c', '#140c0b', '#74544c'), hose=('#3b322c', '#110d0b', '#64574c'))
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    risen.jaw(k, h)
    south.turban_helm(k, h, mat='stahl', wrap=None, trim='bronze', veil=None)
    south.lamellae(k, h, 'stahl', hips + 0.24, neck - 0.07, wide=0.145, off=0.036, lace='leder')
    risen.wound(k, h, 0.065, hips + 0.19, 0.055, 0.110, 3, off=0.028)
    south.lames(k, 'hips', 'stahl', 0.04, 2, 0.176, 0.194, arc=(-100, 60), high=0.100, flare=0.014, trim='bronze', line='schurz')
    south.robe(k, h, 'rot', long=0.48, rx=0.160, ry=0.178, rag=0.9, holes=0.03, flare=0.4)
    k.ring('hips', 'leder', (0, 0, 0.085), 0.176, 0.024, line='guertel')
    ash.plate(k, 'arm_r', 'stahl', [(-0.13, 0.094, 0.092), (-0.04, 0.108, 0.106), (0.04, 0.094, 0.092), (0.07, 0.058, 0.058)], loc=(0, -0.012, 0), rot=(12, 0, 0), line='schulter', trim='bronze', trim_rows=(0,), trim_r=0.008)
    for q in 'lr':
        risen.rags(k, h, 'arm_' + q, 'dunkel', r=0.055, z=-0.20, long=0.14)
    risen.wraps(k, h, 'fore_l', 'stola', count=5, r=0.050, loose=0.24, seed=4)
    for i, (a, z) in enumerate(((0.10, -0.06), (0.05, -0.16))):  # Pfeile stecken noch
        south.arrow(k, 'chest', (0.52, a + 0.14, z + 0.10), (0.10, a, z))
    k.joint('saebel', 'root', (0, 0, 1))
    south.curved(k, 'saebel', 'klinge', 0.045, 0.52, 0.036, 0.06, tip=0.10, notch=0.6)
    south.heft(k, 'saebel', 'leder', 'bronze')
    void.rod(k, 'saebel', 'bronze', (-0.10, 0, 0.042), (0.10, 0, 0.042), 0.015, line='parier')
    k.joints['saebel'].location = (0.30, -0.44, 1.04)
    k.rot('saebel', 56, roll=8)
    h.pose(P(person.STAND, tilt=8, waist=6, chest=6, twist=-14, fr=(-0.26, 0, 0), fl=(0.24, 0, 0), z=-0.10, neck=0, head=-16, turn=12))
    grasp.hold(h, 'r', 'saebel', -0.05, elbow=(-0.8, -0.6, 0.0))
    grasp.turn(h, 'l', (0.34, 0.42, 1.10), (0.80, -0.10, -0.15), (-0.05, -0.75, -0.65), elbow=(-0.4, 0.9, -0.1))


def build(k, variant):
    dict(bauer=farmer, frau=woman, soldat=soldier)[variant](k)
