"""Daemonenwichtel in drei Formen (drc_imp, _b, _c): gehoernt und geduckt, hundeartig auf allen vieren, mit Rost und Obsidian gepanzert."""
import math

import numpy as np

import ash
import demon
import gear
import grasp
import person
import surface
import void
from body import Flesh
from demon import horn, spike
from person import P

FILES = {'units/enemies/drc_imp': 'horn', 'units/enemies/drc_imp_b': 'hund', 'units/enemies/drc_imp_c': 'panzer'}
NO_FACE = ('units/enemies/drc_imp_b', 'units/enemies/drc_imp_c')  # weitere Gestalten, nur auf dem Feld
PORTRAIT = (0.30, 0.0, 1.12, 0.92)
PAINT = surface.brush(glow=('glut', 'flamme'), halo=0.70, fine=('zahn', 'kralle', 'dorn', 'ohr', 'horn'), quiet=('zahn', 'kralle', 'dorn'), deep=(0.120, 0.050, 0.040), ink=np.array([0.085, 0.042, 0.035], np.float32))


def loin(k, h, s):
    ash.drape(k, 'schurz', 'lumpen', ash.around(k, 'hips', 0.175 * s, 0.200 * s, 0.05, 0.0, arc=(-178, 178)), 0.36 * s, h.state, rows=20, cols=70, rag=0.60, sway=0.03, tone=ash.folds(11, 0.9), out=0.06, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.06), 0.180 * s, 0.022, line='guertel')


def upright(k, armored):
    big, person.HEAD = person.HEAD, 1.36  # grosser Kopf auf kleinem Leib
    h = person.make(k, size=0.80 if not armored else 0.84)
    person.HEAD = big
    demon.mats(k)
    surface.studio(k, key=5.0, rim=5.0, ground='#5a2c18')
    s = h.body.size
    e = demon.body(k, h, hand_r='griff' if armored else 'schale')
    demon.ears(k, e, s)
    demon.fangs(k, e, s * 1.17, out=0.020)
    demon.tail(k, s, y=0.25)
    loin(k, h, s)
    for i in range(4):  # Rueckengrat
        spike(k, 'chest', (-0.125 * s, 0, (0.26 - 0.10 * i) * s), (-0.27 * s, 0, (0.36 - 0.10 * i) * s), 0.034 * s, 'horn')
    x, z = e[0] - 0.045 * s, e[2] + 0.070 * s
    for y in (-1, 1):
        if armored:  # Stierhoerner, seitlich
            horn(k, 'head', [(x - 0.02 * s, y * 0.070 * s, z), (x - 0.01 * s, y * 0.19 * s, z + 0.02 * s), (x + 0.05 * s, y * 0.25 * s, z + 0.13 * s), (x + 0.08 * s, y * 0.21 * s, z + 0.24 * s)], 0.036 * s)
        else:  # nach hinten geschwungen
            horn(k, 'head', [(x, y * 0.045 * s, z), (x + 0.03 * s, y * 0.085 * s, z + 0.11 * s), (x - 0.07 * s, y * 0.13 * s, z + 0.22 * s), (x - 0.21 * s, y * 0.15 * s, z + 0.24 * s)], 0.034 * s)
    if not armored:
        h.pose(P(person.STAND, x=0.0, z=-0.27, tilt=16, waist=20, chest=16, twist=-10, neck=-14, head=-22, turn=4, fr=(-0.20, 0, 0), fl=(0.22, 0, 0)))
        grasp.turn(h, 'r', (0.24, -0.58, 0.80), (0.75, -0.05, 0.40), (0.45, 0.65, -0.50), elbow=(-0.6, -0.9, 0.0))
        grasp.turn(h, 'l', (0.52, 0.34, 0.62), (0.80, -0.15, -0.25), (0.10, -0.70, -0.60), elbow=(-0.4, 0.9, 0.1))
        return
    # Rost und Obsidian, in die Haut gewachsen
    neck, hips = h.body.head_of('neck')[2], h.body.head_of('hips')[2]
    person.cuirass(k, h, 'brust', 'obsidian', hips + 0.16 * s, neck - 0.03, push=0.036)
    front = gear.Front(h, 0.044)
    front.line(k, 'glut_f', 'glut', [(0.03 * s, neck - 0.10 * s), (-0.03 * s, neck - 0.18 * s), (0.04 * s, neck - 0.25 * s), (-0.02 * s, neck - 0.35 * s)], 0.011, tip=0.3)
    front.line(k, 'glut_f', 'glut', [(-0.03 * s, neck - 0.18 * s), (-0.10 * s, neck - 0.22 * s), (-0.14 * s, neck - 0.20 * s)], 0.008, tip=0.2)
    for side, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + side, 'obsidian', (0, y * 0.03 * s, 0.05 * s), 0.140 * s, scale=(1.05, 1, 0.8), rot=(y * -14, 0, 0), line='schulter' + side)
        for w, up in ((-0.05, 0.27), (0.06, 0.31)):
            spike(k, 'arm_' + side, (w * s, y * 0.05 * s, 0.13 * s), (w * 1.5 * s, y * 0.14 * s, up * s), 0.036 * s)
        ash.plate(k, 'fore_' + side, 'obsidian', [(0.02 * s, 0.084 * s, 0.082 * s), (-0.22 * s, 0.060 * s, 0.058 * s)], line='schiene' + side, trim='kante', trim_r=0.008)
        ash.plate(k, 'shin_' + side, 'obsidian', [(0.04 * s, 0.092 * s, 0.088 * s), (-0.30 * s, 0.066 * s, 0.064 * s)], line='beinschiene' + side, trim='kante', trim_r=0.008, beak=0.12)
        spike(k, 'shin_' + side, (0.07 * s, 0, 0.03 * s), (0.17 * s, 0, 0.12 * s), 0.036 * s)
    ash.plate(k, 'head', 'obsidian', [(e[2] + 0.028 * s, 0.142 * s, 0.116 * s), (e[2] + 0.075 * s, 0.136 * s, 0.112 * s), (e[2] + 0.118 * s, 0.108 * s, 0.088 * s), (e[2] + 0.148 * s, 0.060 * s, 0.050 * s), (e[2] + 0.158 * s, 0.004, 0.004)], loc=(e[0] - 0.100 * s, 0, 0), line='schaedel', beak=0.15)
    k.joint('beil', 'root', (0, 0, 1))  # schartiges Hackmesser
    q = np.linspace(0.08, 0.60, 14)
    ash.blade(k, 'beil', 'obsidian', np.stack([0 * q, q], 1), np.stack([0 * q + 0.022, np.interp(q, [0.08, 0.16, 0.50, 0.60], [0.03, 0.085, 0.125, 0.02])], 1), thick=0.018, notch=0.5)
    k.cyl('beil', 'leder', (0, 0, 0), 0.020, 0.22, line='heft')
    for i in range(3):
        person.bolt(k, 'beil', [(0.045 + (-1) ** j * 0.012, -0.020, 0.16 + 0.13 * i + 0.030 * j) for j in range(4)], r=0.006, mat='glut')
    k.joints['beil'].location = (0.22, -0.46, 0.86)
    k.rot('beil', 24, roll=14)
    h.pose(P(person.STAND, x=0.0, z=-0.16, tilt=8, waist=12, chest=10, twist=-12, neck=-8, head=-14, turn=4, fr=(-0.20, 0, 0), fl=(0.22, 0, 0)))
    grasp.hold(h, 'r', 'beil', 0.0, elbow=(-0.7, -0.7, 0.0))
    grasp.turn(h, 'l', (0.46, 0.36, 0.86), (0.80, -0.10, 0.20), (0.15, -0.75, -0.40), elbow=(-0.4, 0.9, 0.0))


def hound(k):
    demon.mats(k)
    surface.studio(k, key=5.0, rim=5.0, ground='#5a2c18')
    demon.ember_hide(k, 'fell')
    k.joint('leib', 'root', (0, 0, 0))
    f = Flesh(k, 'fell', 'fell', voxel=0.010, smooth=6)
    f.blob('leib', (0.22, 0, 0.66), (0.27, 0.20, 0.25)).blob('leib', (0.0, 0, 0.66), (0.24, 0.155, 0.19)).blob('leib', (-0.26, 0, 0.64), (0.20, 0.145, 0.17))
    f.limb('leib', (0.30, 0, 0.78), 'leib', (0.55, 0, 0.92), 0.17, 0.115, 12)
    f.blob('leib', (0.60, 0, 0.95), (0.145, 0.120, 0.115)).limb('leib', (0.66, 0, 0.935), 'leib', (0.86, 0, 0.885), 0.082, 0.050, 12)  # Schaedel und Schnauze
    f.limb('leib', (0.62, 0, 0.84), 'leib', (0.80, 0, 0.745), 0.058, 0.034, 12)  # Unterkiefer
    for y in (-1, 1):
        f.blob('leib', (0.71, y * 0.060, 1.005), (0.055, 0.032, 0.028), (0, 18, 0))  # Brauen
        front, back = 0.10 if y < 0 else -0.10, -0.12 if y < 0 else 0.08
        for (x, z), (kx, kz), (ax, az), (tx, tz), r in (((0.26, 0.62), (0.20 + front, 0.40), (0.24 + front * 1.5, 0.12), (0.34 + front * 1.5, 0.035), 0.085), ((-0.28, 0.60), (-0.18 + back, 0.38), (-0.38 + back, 0.18), (-0.28 + back, 0.035), 0.105)):
            q = y * 0.155
            f.limb('leib', (x, q * 0.85, z), 'leib', (kx, q * 1.10, kz), r, r * 0.62, 12).limb('leib', (kx, q * 1.10, kz), 'leib', (ax, q * 1.12, az), r * 0.60, 0.036, 12).limb('leib', (ax, q * 1.12, az), 'leib', (tx, q * 1.15, tz), 0.038, 0.042, 8)
            for i in (-1, 0, 1):
                void.rod(k, 'leib', 'zahn', (tx + 0.02, q * 1.15 + 0.032 * i, tz), (tx + 0.115, q * 1.15 + 0.048 * i, 0.012), 0.018, 0.002, line='kralle')
        horn(k, 'leib', [(0.58, y * 0.065, 1.04), (0.56, y * 0.13, 1.16), (0.42, y * 0.18, 1.24), (0.24, y * 0.16, 1.22)], 0.036)
        void.rod(k, 'leib', 'fell', (0.52, y * 0.10, 1.0), (0.38, y * 0.24, 1.02), 0.034, 0.003, line='ohr%d' % y, verts=8)
        k.ball('leib', 'glutkern', (0.715, y * 0.082, 0.965), 0.021, scale=(1.3, 0.7, 0.75), line='glut_a%d' % y)
        for i in range(6):  # Zaehne
            x = 0.70 + 0.030 * i
            void.rod(k, 'leib', 'zahn', (x, y * (0.056 - 0.005 * i), 0.880 - 0.006 * i), (x + 0.005, y * (0.052 - 0.005 * i), 0.880 - (0.075 if i == 4 else 0.045)), 0.0095, 0.001, line='zahn')
            void.rod(k, 'leib', 'zahn', (x - 0.02, y * (0.044 - 0.004 * i), 0.822 - 0.014 * i), (x - 0.02, y * (0.044 - 0.004 * i), 0.858 - 0.010 * i), 0.0080, 0.001, line='zahn')
        for i in range(5):  # Rippen
            x = 0.16 - 0.075 * i
            f.limb('leib', (x + 0.03, y * 0.10, 0.83), 'leib', (x, y * (0.195 - 0.008 * i), 0.66), 0.030, 0.026, 9).limb('leib', (x, y * (0.195 - 0.008 * i), 0.66), 'leib', (x + 0.05, y * 0.11, 0.50), 0.026, 0.018, 9)
        f.blob('leib', (0.27, y * 0.150, 0.72), (0.13, 0.085, 0.17), (0, 15, 0)).blob('leib', (-0.27, y * 0.125, 0.66), (0.14, 0.085, 0.15))  # Schulter, Keule
        for i in range(5):  # Dornenmaehne
            x, z = 0.50 - 0.085 * i, 0.98 - 0.022 * i
            spike(k, 'leib', (x, y * 0.075, z), (x - 0.17, y * (0.17 + 0.012 * i), z + 0.10 - 0.012 * i), 0.030, 'horn')
    k.ball('leib', 'glut', (0.70, 0, 0.850), 0.040, scale=(2.2, 0.9, 0.5), line='glut_m')
    for i in range(7):
        x = 0.44 - 0.135 * i
        z = 0.92 - 0.10 * min(i, 1) + 0.01 * (i > 3) - 0.015 * i
        spike(k, 'leib', (x, 0, z - 0.03), (x - 0.12, 0, z + 0.13 - 0.010 * i), 0.036, 'horn')
    t = np.linspace(0, 1, 9)
    pts = np.stack([-0.42 - 0.42 * t, 0.10 * np.sin(3 * t), 0.66 + 0.10 * t + 0.34 * t ** 2], 1)
    for i in range(8):
        void.rod(k, 'leib', 'fell', tuple(pts[i]), tuple(pts[i + 1]), 0.044 - 0.004 * i, 0.040 - 0.004 * i, line='schwanz', verts=9)
    gear.flame(k, 'leib', tuple(pts[-1]), high=0.20, wide=0.050, light=2.0, sparks=4)


def build(k, variant):
    if variant == 'hund':
        hound(k)
    else:
        upright(k, variant == 'panzer')
