"""Aasvogel: grosser, halb verwester Geier im Gleitflug. Kahler Hals, Rippen liegen frei, in den Schwingen fehlen Federn, Augen violett."""
import math

import numpy as np

import ash
import corpse
import north
import south
import surface
import void
from body import Flesh
from servant import feather
from skin import unit

FILES = {'units/enemies/hrk_carrion': 0}
SETUP = dict(ppm=158.0)
PORTRAIT = (0.44, 0.0, 1.16, 0.74)
PAINT = south.paint(glow=('blick',), halo=0.4, fine=('feder', 'rippe', 'kralle'), quiet=('blick',))


def wing(k, y, rng):
    """Breite Schwinge mit Luecken; am Arm liegt der Knochen frei."""
    root, wrist, tip = np.array([0.10, y * 0.10, 0.10]), np.array([0.22, y * 0.50, 0.30]), np.array([0.02, y * 1.04, 0.36])
    at = lambda t: root + (wrist - root) * min(1, t * 2) if t < 0.5 else wrist + (tip - wrist) * (t - 0.5) * 2
    face = unit(np.array([0.10, -y * 0.30, 0.95]))
    n = 17
    for i in range(n):
        if i in (5, 9, 13):  # ausgefallen
            continue
        t = i / (n - 1)
        way = unit(np.array([-0.95, y * (0.02 + 0.85 * t ** 2), -0.08 + 0.18 * t ** 2]))
        long = (0.38 + 0.34 * t) * rng.uniform(0.70, 1.05)
        feather(k, 'leib', 'schwinge' if i % 2 else 'schwinge2', at(t) + face * 0.004 * (i % 2), at(t) + way * long, 0.052, face, 0.005, line='feder_s%d%d' % (y, i))
        void.rod(k, 'leib', 'kiel', tuple(at(t) + face * 0.008), tuple(at(t) + way * long * 0.8 + face * 0.008), 0.0055, 0.002, line='kiel')
    for row, (long, wide, off, m) in enumerate(((0.26, 0.044, 0.016, 13), (0.15, 0.036, 0.030, 13))):
        for i in range(m):
            t = i / (m - 1) * 0.92
            if rng.random() < 0.22 + 0.25 * (0.25 < t < 0.5):
                continue
            way = unit(np.array([-0.95, y * (0.05 + 0.60 * t ** 2), -0.08 + 0.15 * t ** 2]))
            feather(k, 'leib', 'gefieder' if (i + row) % 2 else 'decke', at(t) + face * off, at(t) + face * off + way * long * rng.uniform(0.8, 1.1), wide, face, 0.006, line='feder_d%d%d%d' % (row, y, i))
    north.bone(k, root + face * 0.030, wrist + face * 0.030, 0.021, 'leib')
    void.rod(k, 'leib', 'fleisch', tuple(root + face * 0.012), tuple(root + (wrist - root) * 0.6 + face * 0.014), 0.046, 0.022, line='sehne%d' % y, verts=9)
    north.bone(k, wrist + face * 0.030, wrist + (tip - wrist) * 0.55 + face * 0.028, 0.017, 'leib')


def build(k, variant):
    south.mats(k)
    for name, tones in (('gefieder', ('#3b332f', '#0f0c0b', '#6e6259')), ('decke', ('#4e433c', '#16110f', '#85776b')), ('schwinge', ('#26211f', '#080606', '#544a45')), ('schwinge2', ('#332c29', '#0c0908', '#62564f')), ('kiel', ('#8d8170', '#3c3328', '#c9bda6'))):
        k.soft(name, *tones[:2], light=tones[2], rough=0.8, spec=0.12, bump=(60, 0.35))
    k.soft('haut', '#8d5a50', '#33151a', light='#c99486', rough=0.5, spec=0.3, bump=(34, 0.6))
    k.soft('fleisch', '#5a1a16', '#190505', light='#93392e', rough=0.35, spec=0.5, bump=(30, 0.6))
    k.soft('horn', '#3a322c', '#100c0a', light='#8b7d6c', rough=0.3, spec=0.7)
    k.soft('hoehle', '#120c09', '#050302')
    k.glow('blick', '#a86cff', 2.2)
    rng = np.random.default_rng(8)
    k.joint('leib', 'root', (0.0, 0, 1.04))
    k.rot('leib', 16, roll=16, twist=2)
    f = Flesh(k, 'rumpf', 'gefieder', voxel=0.009, smooth=5)
    f.limb('leib', (-0.02, 0, 0.05), 'leib', (-0.30, 0, 0.02), 0.110, 0.060, 14).limb('leib', (0.16, 0, 0.07), 'leib', (-0.02, 0, 0.06), 0.100, 0.100, 10)
    void.rod(k, 'leib', 'fleisch', (0.20, 0, 0.0), (-0.16, 0, -0.03), 0.085, 0.070, line='eingeweide', verts=12)
    for i in range(7):  # Brustkorb liegt frei
        x = 0.235 - 0.062 * i
        r = np.interp(i, [0, 2, 6], [0.115, 0.142, 0.095])
        for y in (-1, 1):
            north.rib(k, [(x, y * 0.02, 0.13), (x - 0.01, y * r, 0.05), (x + 0.02, y * r * 0.85, -0.075), (x + 0.05, y * 0.025, -0.125)], r=0.0165, joint='leib', line='rippe%d%d' % (y, i % 3))
    void.rod(k, 'leib', 'knochen', (0.29, 0, -0.115), (-0.08, 0, -0.130), 0.021, 0.010, line='brustbein')
    for i in range(40):  # Gefieder auf Ruecken und Flanken, lueckig
        x, a = rng.uniform(-0.28, 0.20), math.radians(rng.uniform(15, 165))
        r = np.interp(x, [-0.30, 0.0, 0.2], [0.065, 0.115, 0.110])
        c, s = math.cos(a), math.sin(a)
        p = np.array([x, r * c, 0.05 + r * s])
        feather(k, 'leib', 'decke' if i % 2 else 'gefieder', p, p + np.array([-0.13, 0.03 * c, 0.02 * s + 0.01]), 0.040, (0, c, s), 0.007, line='feder_r%d' % (i % 9))
    # Hals: kahl, gebogen, Wirbel druecken durch; Krause aus Federn
    t = np.linspace(0, 1, 12)
    neck = np.stack([0.20 + 0.26 * t, 0 * t, 0.08 + 0.10 * np.sin(t * 2.6) + 0.06 * t], 1)
    ash.wulst(k, 'leib', 'haut', neck, 0.046, line='hals')
    for i in range(1, 11):
        k.ball('leib', 'haut', tuple(neck[i] + [0, 0, 0.036]), 0.021, line='halswirbel')
    for i in range(26):
        a = 2 * math.pi * i / 26
        c, s = math.cos(a), math.sin(a)
        feather(k, 'leib', 'decke' if i % 2 else 'kiel', np.array([0.215, 0.060 * c, 0.095 + 0.060 * s]), np.array([0.235 - 0.03 * (i % 3), 0.150 * c, 0.095 + 0.150 * s]), 0.026, (1, 0, 0), 0.006, line='feder_k%d' % (i % 5))
    # Kopf: halb Haut, halb Schaedel
    h = Flesh(k, 'kopf', 'haut', voxel=0.006, smooth=4)
    h.blob('leib', (0.485, 0, 0.170), (0.078, 0.060, 0.062)).limb('leib', (0.50, 0, 0.165), 'leib', (0.575, 0, 0.150), 0.048, 0.034, 8)
    k.ball('leib', 'knochen', (0.462, -0.014, 0.196), 0.058, scale=(1.15, 0.80, 0.80), line='schaedel')
    for y in (-1, 1):
        k.ball('leib', 'hoehle', (0.515, y * 0.046, 0.185), 0.029, scale=(1.15, 0.7, 0.9), line='augenhoehle')
        k.ball('leib', 'blick', (0.523, y * 0.058, 0.187), 0.0135, line='blick')
    ash.wulst(k, 'leib', 'horn', [(0.565, 0, 0.165), (0.625, 0, 0.160), (0.668, 0, 0.130), (0.672, 0, 0.078)], 0.031, line='schnabel')
    ash.wulst(k, 'leib', 'horn', [(0.560, 0, 0.118), (0.610, 0, 0.098), (0.640, 0, 0.088)], 0.018, line='schnabel_u')
    void.rod(k, 'leib', 'horn', (0.668, 0, 0.110), (0.660, 0, 0.040), 0.018, 0.002, line='haken')
    state = dict(phase=0.1, wind=0.3)
    corpse.shreds(k, 'hautfetzen', 'fleisch', [(corpse.on(k, 'leib', p), long, i * 0.3) for i, (p, long) in enumerate((((0.60, 0.0, 0.085), 0.16), ((0.34, 0.03, 0.10), 0.13), ((0.12, -0.10, -0.09), 0.22), ((-0.02, -0.08, -0.10), 0.18), ((-0.10, 0.07, -0.09), 0.24), ((0.20, 0.08, -0.10), 0.15)))], state, radius=0.013, links=8)
    for y in (-1, 1):
        wing(k, y, rng)
        hip, foot = np.array([-0.10, y * 0.070, -0.07]), np.array([0.06, y * 0.120, -0.330])
        void.rod(k, 'leib', 'gefieder', tuple(hip), tuple(hip + (foot - hip) * 0.45), 0.058, 0.030, line='hose%d' % y, verts=10)
        north.bone(k, hip + (foot - hip) * 0.40, foot, 0.014, 'leib')
        for a, long in ((-28, 0.085), (0, 0.100), (28, 0.085), (180, 0.060)):
            q = math.radians(a)
            way = np.array([math.cos(q), math.sin(q), -0.25])
            end = foot + way * long
            void.rod(k, 'leib', 'haut', tuple(foot), tuple(end), 0.0165, 0.0130, line='zehe%d%d' % (y, a), verts=8)
            ash.wulst(k, 'leib', 'horn', [end, end + way * 0.030 + [0, 0, -0.010], end + way * 0.036 + [0, 0, -0.055]], 0.0115, line='kralle')
    for i in range(7):  # Stoss, zwei Federn fehlen
        if i in (1, 4):
            continue
        a = math.radians(-27 + 9 * i)
        feather(k, 'leib', 'schwinge' if i % 2 else 'schwinge2', (-0.28, 0.03 * math.sin(a), 0.03 + 0.010 * (i % 2)), (-0.28 - 0.34 * math.cos(a), 0.40 * math.sin(a), 0.02 + 0.010 * (i % 2)), 0.050, (0, 0, 1), 0.006, line='feder_t%d' % i)
