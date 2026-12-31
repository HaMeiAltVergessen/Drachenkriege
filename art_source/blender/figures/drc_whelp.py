"""Wyver: klassischer roter Feuerdrache im Flug. Zwei Beine, zwei Hautfluegel, Hoerner, Glut in Kehle und Rachen."""

import numpy as np

import ash
import demon

import surface
import void
from body import Flesh
from demon import curve, horn, spike
from skin import unit

FILES = {'units/enemies/drc_whelp': 0}
SETUP = dict(ppm=150.0)
PORTRAIT = (0.86, 0.0, 1.62, 0.95)
PAINT = surface.brush(glow=('glut', 'flamme'), halo=0.70, fine=('zahn', 'kralle', 'dorn', 'horn', 'schild'), quiet=('zahn', 'kralle', 'dorn'), deep=(0.120, 0.050, 0.040), ink=np.array([0.085, 0.030, 0.025], np.float32))


def build(k, variant):
    demon.mats(k)
    surface.studio(k, key=5.0, rim=5.0, ground='#5a2c18')
    demon.scaly(k, 'schuppen', '#8c2218', '#2a0706', '#d8593a', 15.0)
    k.soft('schild', '#b98a56', '#4a2a16', light='#ebc890', rough=0.5, spec=0.3)
    k.soft('flughaut', '#a8341f', '#3a0d08', light='#e07a3f', rough=0.7, spec=0.2, bump=(14, 0.5))
    k.joint('leib', 'root', (-0.05, 0, 1.20))
    k.rot('leib', 4, roll=17)
    f = Flesh(k, 'leib_f', 'schuppen', voxel=0.011, smooth=5)
    way = curve([(-1.25, 0.34, 0.10), (-0.95, 0.10, -0.10), (-0.55, 0.0, -0.08), (-0.18, 0, 0.0), (0.18, 0, 0.06), (0.42, 0, 0.24), (0.56, 0, 0.44), (0.76, 0, 0.52)], 64)
    r = np.interp(np.linspace(0, 1, 64), [0, 0.18, 0.36, 0.50, 0.60, 0.74, 0.88, 1.0], [0.014, 0.040, 0.095, 0.165, 0.190, 0.115, 0.080, 0.085])
    for i in range(0, 62, 2):
        f.limb('leib', tuple(way[i]), 'leib', tuple(way[i + 2]), r[i], r[i + 2], 4)
    tan = unit(np.gradient(way, axis=0))
    side = np.array([0, 1.0, 0])
    up = unit(np.cross(tan, side))
    up = np.where(up[:, 2:] < 0, -up, up)
    for i in range(12, 62, 2):  # Bauchschilde und Rueckenkamm
        a = np.radians(np.linspace(-52, 52, 7))[:, None]
        ash.wulst(k, 'leib', 'schild', way[i] + r[i] * 0.985 * (-np.cos(a) * up[i] + np.sin(a) * np.cross(up[i], tan[i])), 0.015 + 0.035 * r[i], line='schild%d' % (i % 4))
    for i in range(4, 60, 3):
        high = 0.05 + 0.55 * r[i]
        spike(k, 'leib', way[i] + up[i] * r[i] * 0.85, way[i] + up[i] * (r[i] + high) - tan[i] * high * 0.8, 0.012 + 0.10 * r[i], 'horn')
    for v in (-1, 0, 1):  # Schwanzspitze
        void.rod(k, 'leib', 'horn', tuple(way[1]), tuple(way[0] - tan[0] * (0.15 if v == 0 else 0.03) + np.array([0, v * 0.09, 0.02])), 0.026, 0.002, line='schwanzspitze')
    # Kopf
    f.blob('leib', (0.80, 0, 0.54), (0.135, 0.098, 0.088)).limb('leib', (0.84, 0, 0.535), 'leib', (1.10, 0, 0.475), 0.072, 0.042, 12)
    f.limb('leib', (0.76, 0, 0.47), 'leib', (1.02, 0, 0.340), 0.050, 0.030, 12)
    k.ball('leib', 'glut', (0.93, 0, 0.440), 0.045, scale=(2.3, 0.85, 0.65), rot=(0, 20, 0), line='glut_m')
    for y in (-1, 1):
        f.blob('leib', (0.88, y * 0.052, 0.605), (0.068, 0.026, 0.024), (0, 14, 0)).blob('leib', (1.10, y * 0.024, 0.510), (0.026, 0.018, 0.016))
        k.ball('leib', 'glutkern', (0.900, y * 0.070, 0.572), 0.0185, scale=(1.3, 0.7, 0.75), line='glut_a%d' % y)
        horn(k, 'leib', [(0.74, y * 0.055, 0.60), (0.64, y * 0.100, 0.70), (0.46, y * 0.130, 0.76), (0.28, y * 0.120, 0.74)], 0.034)
        horn(k, 'leib', [(0.76, y * 0.085, 0.53), (0.66, y * 0.150, 0.54), (0.54, y * 0.185, 0.58)], 0.020)
        for i in range(8):
            t = i / 7
            x, z = 0.90 + 0.19 * t, 0.488 - 0.042 * t
            void.rod(k, 'leib', 'zahn', (x, y * (0.056 - 0.026 * t), z), (x + 0.004, y * (0.054 - 0.026 * t), z - (0.055 if i in (5, 6) else 0.032)), 0.0085, 0.001, line='zahn')
            x, z = 0.84 + 0.17 * t, 0.455 - 0.085 * t
            void.rod(k, 'leib', 'zahn', (x, y * (0.042 - 0.020 * t), z), (x + 0.008, y * (0.042 - 0.020 * t), z + 0.036), 0.0075, 0.001, line='zahn')
        for i in range(3):  # Glut schimmert durch die Kehle
            c = 40 + 6 * i
            k.ball('leib', 'glut', tuple(way[c] - up[c] * r[c] * 0.45 + np.array([0.01, y * r[c] * 0.80, 0])), 0.020, scale=(1.7, 0.45, 0.6), rot=(0, -45, 0), line='glut_k')
        # Beine: angezogen, Krallen nach vorn
        hip, knee, heel, foot = np.array([-0.20, y * 0.10, -0.06]), np.array([0.04, y * 0.20, -0.20]), np.array([-0.16, y * 0.21, -0.40]), np.array([-0.02, y * 0.22, -0.50])
        f.limb('leib', tuple(hip), 'leib', tuple(knee), 0.105, 0.060, 10).limb('leib', tuple(knee), 'leib', tuple(heel), 0.055, 0.032, 10).limb('leib', tuple(heel), 'leib', tuple(foot), 0.032, 0.034, 8)
        spike(k, 'leib', knee, knee + [0.10, y * 0.02, 0.06], 0.022, 'horn')
        for i in (-1, 0, 1):
            toe = foot + np.array([0.115, 0.050 * i, -0.045])
            f.limb('leib', tuple(foot), 'leib', tuple(toe), 0.026, 0.018, 6)
            ash.wulst(k, 'leib', 'zahn', [toe, toe + [0.040, 0.008 * i, -0.010], toe + [0.056, 0.010 * i, -0.052]], 0.011, line='kralle')
        ash.wulst(k, 'leib', 'zahn', [foot, foot + [-0.06, 0, -0.02], foot + [-0.075, 0, -0.06]], 0.011, line='kralle')
        # Fluegel
        root, elbow, wrist = np.array([0.18, y * 0.13, 0.16]), np.array([0.02, y * 0.44, 0.34]), np.array([0.28, y * 0.76, 0.46])
        f.limb('leib', tuple(root), 'leib', tuple(elbow), 0.070, 0.044, 12).limb('leib', tuple(elbow), 'leib', tuple(wrist), 0.042, 0.030, 12).blob('leib', (0.14, y * 0.13, 0.10), (0.13, 0.08, 0.11))
        tips = [np.array(t) * [1, y, 1] for t in ((0.02, 1.62, 0.46), (-0.46, 1.44, 0.22), (-0.72, 1.04, 0.06), (-0.70, 0.60, 0.00), (-0.44, 0.09, 0.04))]
        for i, t in enumerate(tips[:4]):
            c = curve([wrist, (wrist + t) / 2 + [0.02, 0, 0.07], t], 9)
            for a in range(8):
                void.rod(k, 'leib', 'schuppen', tuple(c[a]), tuple(c[a + 1]), 0.024 - 0.0025 * a, 0.0215 - 0.0025 * a, line='finger%d%d' % (y, i), verts=8)
        ash.wulst(k, 'leib', 'zahn', [wrist, wrist + [0.07, y * 0.01, 0.06], wrist + [0.13, y * 0.01, 0.03]], 0.017, line='kralle')
        demon.membrane(k, 'leib', 'flughaut', wrist, tips, bay=0.20, rag=0.05, seed=5 + y, line='haut_w%d' % y)
        demon.membrane(k, 'leib', 'flughaut', elbow, [wrist, wrist * 0.4 + tips[4] * 0.6, tips[4], root], bay=0.02, rag=0.0, seed=9, line='haut_i%d' % y)
    demon.breath(k, 'leib', (1.05, 0, 0.425), (1.0, 0, -0.42), 0.36, 0.085)
