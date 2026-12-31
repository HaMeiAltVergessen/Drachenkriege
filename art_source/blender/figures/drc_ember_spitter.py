"""Glutspeier: geduckter, gehoernter Daemon. Der Kehlsack ist prall voll Glut, aus dem Maul schlaegt schon die Flamme."""

import numpy as np

import ash
import demon

import grasp
import person
import surface
import void
from demon import horn, spike
from person import P

FILES = {'units/enemies/drc_ember_spitter': 0}
SETUP = dict(ppm=215.0)
PORTRAIT = (0.36, 0.0, 1.08, 0.95)
PAINT = surface.brush(glow=('glut', 'flamme', 'sack'), halo=0.85, fine=('zahn', 'kralle', 'dorn', 'horn', 'ader'), quiet=('zahn', 'kralle', 'dorn'), deep=(0.120, 0.050, 0.040), ink=np.array([0.085, 0.042, 0.035], np.float32))


def build(k, variant):
    big, person.HEAD = person.HEAD, 1.44
    h = person.make(k, size=0.92, kind=person.Giant)
    person.HEAD = big
    demon.mats(k, tones=('#5a3326', '#1a0b07', '#a06a4c'))
    surface.studio(k, key=5.0, rim=5.0, ground='#5a2c18')
    s, st = h.body.size, h.state
    e = demon.body(k, h, nails=1.0)
    x, z = e[0], e[2]
    # Kehlsack: haengt vom Kiefer bis auf die Brust
    demon.ember_hide(k, 'sack', 8.0, hot=3.4, tones=('#c9571c', '#5c1b08', '#ffb768'), spread=0.12)
    k.ball('head', 'sack', (x - 0.015 * s, 0, z - 0.222 * s), 0.128 * s, scale=(1.0, 1.16, 0.90), line='sack')
    for y, a, r in ((0.075, -0.275, 0.070), (-0.080, -0.265, 0.074), (0.0, -0.302, 0.078)):  # prall und beulig
        k.ball('head', 'sack', (x + 0.030 * s, y * s, z + a * s), r * s, line='sack')
    # Maul weit offen
    k.ball('head', 'glutkern', (x + 0.022 * s, 0, z - 0.100 * s), 0.062 * s, scale=(0.6, 1.2, 0.72), line='glut_m')
    for i in range(9):
        u = 2 * i / 8 - 1
        for v in (-1, 1):
            a, c = (x + (0.058 - 0.045 * u * u) * s, u * 0.076 * s, z + (-0.100 + v * 0.046 * (1 - 0.4 * u * u)) * s), 0.036 * s * (1.5 if i in (1, 7) else 1)
            void.rod(k, 'head', 'zahn', a, (a[0] + 0.008, a[1], a[2] - v * c), 0.0095 * s, 0.001, line='zahn')
    demon.ears(k, e, s, 0.14)
    for y in (-1, 1):  # Hoerner wie ein Widder nach vorn, dazu Kinnstacheln
        horn(k, 'head', [(x - 0.06 * s, y * 0.070 * s, z + 0.075 * s), (x - 0.14 * s, y * 0.17 * s, z + 0.16 * s), (x - 0.10 * s, y * 0.25 * s, z + 0.10 * s), (x + 0.03 * s, y * 0.26 * s, z + 0.03 * s), (x + 0.12 * s, y * 0.23 * s, z + 0.08 * s)], 0.046 * s)
        for i in range(3):
            spike(k, 'head', (x + (0.02 - 0.05 * i) * s, y * (0.07 + 0.022 * i) * s, z + (-0.165 + 0.045 * i) * s), (x + (0.02 - 0.09 * i) * s, y * (0.15 + 0.040 * i) * s, z + (-0.185 + 0.050 * i) * s), 0.018 * s, 'horn')
    for i in range(6):  # Rueckenstacheln in zwei Reihen
        for y in (-1, 1):
            spike(k, 'chest', (-0.120 * s, y * 0.055 * s, (0.30 - 0.085 * i) * s), (-0.29 * s, y * 0.13 * s, (0.42 - 0.095 * i) * s), 0.032 * s, 'horn')
    demon.tail(k, s, long=0.62, y=0.30)
    ash.drape(k, 'schurz', 'lumpen', ash.around(k, 'hips', 0.195 * s, 0.225 * s, 0.05, 0.0, arc=(-178, 178)), 0.32 * s, st, rows=20, cols=70, rag=0.60, sway=0.03, tone=ash.folds(11, 0.9), out=0.06, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.06), 0.205 * s, 0.024, line='guertel')
    h.pose(P(person.STAND, x=0.0, z=-0.40, tilt=18, waist=14, chest=10, twist=-8, neck=-26, head=-40, turn=4, fr=(-0.12, 0, 0), fl=(0.20, 0, 0)))
    grasp.turn(h, 'r', (0.40, -0.56, 0.46), (0.70, 0.05, -0.45), (0.0, 0.35, -0.9), elbow=(-0.6, -0.9, 0.2))
    grasp.turn(h, 'l', (0.56, 0.46, 0.60), (0.85, -0.05, 0.15), (0.0, -0.50, -0.85), elbow=(-0.4, 0.9, 0.2))
    demon.breath(k, 'head', (x + 0.070 * s, 0, z - 0.100 * s), (1.0, 0, 0.05), 0.40, 0.090, light=6.0)
