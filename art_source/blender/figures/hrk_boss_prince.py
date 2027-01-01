"""Der Prinz nach dem gemalten Portraet: dunkle Locken, Goldkrone, bleiche Haut mit violetten Adern, rote Seide mit Goldranken und Haengeaermeln, Krummsaebel. Hinter ihm steht ein gehoernter Schatten.
Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import demon
import gear
import grasp
import person
import south
import surface
import void
from body import Flesh
from hrk_harkim import veins
from person import P

FILES = {'units/enemies/hrk_boss_prince': 0}
SETUP = dict(ppm=158.0)
PAINT = south.paint(glow=('iris', 'blick'), halo=0.6, fine=('ranke', 'borte', 'krone'), quiet=('ranke', 'borte'), deep=(0.070, 0.045, 0.080))


def crown(k, h):
    s, e = h.body.size, clan.eye_at(h)
    k.joint('krone', 'head', (e[0] - 0.092 * s, 0, e[2] + 0.080 * s))
    k.rot('krone', -7)
    r = 0.124 * s
    ash.plate(k, 'krone', 'gold', [(-0.018 * s, r, r * 0.95), (0.034 * s, r * 1.05, r * 1.0)], line='krone', trim='gold', trim_r=0.007 * s)
    for i in range(9):
        a = 2 * math.pi * i / 9
        c, d, high = math.cos(a), math.sin(a), (0.130 if i == 0 else 0.095 if i % 2 else 0.075) * s
        void.rod(k, 'krone', 'gold', (r * 1.04 * c, r * 0.99 * d, 0.02 * s), (r * 1.16 * c, r * 1.10 * d, 0.02 * s + high), 0.020 * s, 0.003, line='krone_z', verts=5)
        k.ball('krone', 'gold', (r * 1.16 * c, r * 1.10 * d, 0.024 * s + high), 0.0085 * s, line='krone_z')
        k.ball('krone', 'stein', (r * 1.06 * c, r * 1.01 * d, 0.008 * s), 0.013 * s, scale=(1, 1, 1.2), line='krone_s')


def shadow(k):
    """Gehoernter Schatten: groesser als er, Haende ueber seinen Schultern, violetter Blick."""
    k.joint('schatten', 'root', (-0.40, 0.10, 0))
    f = Flesh(k, 'schatten', 'schatten', voxel=0.016, smooth=9)
    for a, b, r, q, n in (((0.02, 0, 0.30), (0.0, 0, 1.0), 0.16, 0.19, 14), ((0.0, 0, 1.0), (0.02, 0, 1.62), 0.19, 0.25, 14), ((0.02, 0, 1.62), (0.06, 0, 1.96), 0.12, 0.10, 8), ((0.0, 0, 0.32), (-0.14, 0.10, 0.05), 0.14, 0.05, 10), ((0.0, 0, 0.32), (0.05, -0.16, 0.06), 0.13, 0.05, 10)):
        f.limb('schatten', a, 'schatten', b, r, q, n)
    f.blob('schatten', (0.09, 0, 2.06), (0.135, 0.120, 0.155))
    rng = np.random.default_rng(4)
    for i in range(26):  # Schwaden loesen sich von Ruecken, Schultern und Armen
        a, z = rng.uniform(1.3, 5.0), rng.uniform(0.5, 2.0)
        c, d, r = math.cos(a), math.sin(a), 0.20 if z < 1.7 else 0.10
        t = np.linspace(0, 1, 7)
        up = rng.uniform(0.18, 0.40)
        ash.wulst(k, 'schatten', 'schatten', np.stack([r * c * (1 + 0.9 * t), r * d * (1 + 0.9 * t) + 0.03 * np.sin(6 * t + i), z + up * t ** 1.3], 1), 0.034 * rng.uniform(0.6, 1.1), line='schwade%d' % (i % 4))
    for y in (-1, 1):
        f.limb('schatten', (0.0, y * 0.20, 1.70), 'schatten', (0.02, y * 0.44, 1.52), 0.11, 0.070, 12).limb('schatten', (0.02, y * 0.44, 1.52), 'schatten', (0.30, y * 0.34, 1.74), 0.068, 0.045, 12)
        for i in range(4):
            f.limb('schatten', (0.30, y * 0.34, 1.74), 'schatten', (0.47, y * (0.24 + 0.055 * i), 1.70 - 0.02 * i), 0.030, 0.011, 9)
        demon.horn(k, 'schatten', [(0.07, y * 0.075, 2.17), (0.04, y * 0.17, 2.25), (0.0, y * 0.235, 2.40), (0.06, y * 0.20, 2.56)], 0.042, mat='schatten')
        k.ball('schatten', 'blick', (0.205, y * 0.045, 2.085), 0.019, scale=(0.5, 1.4, 0.7), line='blick')


def build(k, variant):
    def stuff(k):
        surface.cloth(k, 'seide', '#8a1620', '#2c050b', '#d04a4c', second='#d9a548', dirt='#6a3424', soil=0.15, crease=0.25, worn=0.3)
        surface.cloth(k, 'futter', '#4a1a52', '#15061a', '#7d4288', second='#c8963e', soil=0, crease=0.3)
        k.soft('stein', '#5b1f8a', '#1c0730', light='#a65fe0', rough=0.15, spec=0.9)
        k.soft('schatten', '#0d0912', '#030205', light='#231733', rough=0.9, spec=0.05, bump=(5, 0.9))
        k.glow('iris', '#b06aff', 1.5)
        k.glow('blick', '#b45cff', 2.2)
    h = south.build(k, size=0.99, skin=('#c9aa9c', '#63424c', '#eed8cc'), hair=('#241a17', '#090605', '#5b463c'), mark='#6a2fb0', tone=veins, gaze=('iris', 0.52), mane=dict(sides=0.11, back=0.15, cap=0.105, brow=0.045, loose=34, swept=0.5), top='seide', left='locker', hose=('#4a151c', '#17050a', '#7d3038'), stuff=stuff)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    crown(k, h)
    person.cuirass(k, h, 'brust', 'seide', hips + 0.02, neck + 0.01, push=0.038)
    south.robe(k, h, 'seide', long=1.00, rag=0.03, count=23, border=(0.86, 0.91, 0.95), flare=0.72)
    front, t = gear.Front(h, 0.046), np.linspace(0, 1, 12)
    for y in (-1, 1):
        front.line(k, 'borte', 'gold', np.stack([0 * t + y * 0.036, neck - 0.05 + (hips + 0.12 - neck + 0.05) * t], 1), 0.0070, tip=1.0)
        for i in range(5):
            front.vine(k, 'gold', (y * 0.090, neck - 0.085 - 0.066 * i), 0.032, y if i % 2 else -y, r=0.0045)
    for i in range(7):
        front.line(k, 'knopf', 'gold', [(0, neck - 0.075 - 0.050 * i), (0, neck - 0.082 - 0.050 * i)], 0.0095, tip=0.9)
    ash.plate(k, 'neck', 'seide', [(0.060, 0.092, 0.094), (0.0, 0.090, 0.095), (-0.040, 0.112, 0.130)], loc=(0.010, 0, 0), line='stehkragen', trim='gold', trim_rows=(0,), trim_r=0.007)
    south.sash(k, h, 'futter', z=0.105, r=0.176)
    for q, y in (('l', 1), ('r', -1)):  # Haengeaermel vom Oberarm bis zum Knie
        ash.drape(k, 'haengeaermel' + q, 'seide', ash.around(k, 'arm_' + q, 0.094, 0.094, -0.12, 0.0, arc=(95, 265)), 0.86, st, rows=46, cols=34, rag=0.05, sway=0.05, tone=ash.folds(7, 0.99, lambda u, t: ((np.abs(t - 0.94) < 0.014) | (np.minimum(u, 1 - u) < 0.045)) * 1.0), out=-0.08, seed=20 + ord(q))
        ash.plate(k, 'arm_' + q, 'seide', [(-0.135, 0.098, 0.096), (-0.04, 0.112, 0.110), (0.040, 0.098, 0.096), (0.075, 0.060, 0.060)], loc=(0, y * 0.012, 0), rot=(y * -12, 0, 0), line='schulter' + q, trim='gold', trim_rows=(0,), trim_r=0.008)
        ash.plate(k, 'fore_' + q, 'futter', [(-0.10, 0.066, 0.064), (-0.235, 0.050, 0.049)], line='stulpe' + q, trim='gold', trim_r=0.007)
    south.cape(k, h, 'futter', long=1.16, arc=(108, 252), rag=0.05, out=-0.20, ry=0.22, border=(0.95,))
    south.beads(k, h, 'gold', south.loop(h, 0.085, 0.16), r=0.011, count=22, off=0.058)
    k.joint('saebel', 'root', (0, 0, 1))
    south.scimitar(k, 'saebel', long=0.90, wide=0.034, bend=0.24, grip='futter')
    k.joints['saebel'].location = (0.26, -0.46, 1.00)
    k.rot('saebel', 66, roll=8)
    shadow(k)
    h.pose(P(person.STAND, twist=-8, tilt=0, fr=(-0.16, 0, 0), fl=(0.18, 0, 0), z=-0.04, neck=3, head=6, turn=6))
    grasp.hold(h, 'r', 'saebel', -0.05, elbow=(-0.8, -0.6, 0.0))
    grasp.turn(h, 'l', (0.24, 0.42, 1.00), (0.55, 0.05, -0.75), (0.05, -0.98, 0.0), elbow=(-0.6, 0.8, 0.0))
