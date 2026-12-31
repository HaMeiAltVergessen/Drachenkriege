"""Geweihter Falke Ziraels im Sturzflug: goldene Haube mit Federbusch, Brustschild mit Sonne, Purpurbaender an den Faengen."""
import math

import numpy as np

import ash
import surface
import void
import zirael
from body import Flesh
from servant import feather
from skin import unit

FILES = {'units/enemies/zir_falcon': 0}
SETUP = dict(ppm=172.0)
PORTRAIT = (0.40, 0.0, 1.16, 0.66)
PAINT = surface.brush(fine=('feder', 'strahl', 'sonnenring', 'kralle', 'auge'), quiet=('strahl', 'sonnenring', 'auge'))


def wing(k, y):
    """Angewinkelter Fluegel: Arm nach oben aussen, Handschwingen nach hinten."""
    root, wrist, tip = np.array([0.13, y * 0.09, 0.10]), np.array([0.27, y * 0.44, 0.24]), np.array([-0.06, y * 0.90, 0.34])
    at = lambda t: root + (wrist - root) * min(1, t * 2) if t < 0.5 else wrist + (tip - wrist) * (t - 0.5) * 2
    face = unit(np.array([0.10, -y * 0.30, 0.95]))
    n = 17
    for i in range(n):  # Schwingen
        t = i / (n - 1)
        way = unit(np.array([-0.95, y * (0.02 + 0.62 * t ** 2), -0.10 + 0.22 * t ** 2]))
        long = 0.34 + 0.40 * t ** 1.2
        feather(k, 'leib', 'schwinge' if i % 2 else 'schwinge2', at(t) + face * 0.004 * (i % 2), at(t) + way * long, 0.050, face, 0.005, line='feder_s%d%d' % (y, i))
    for row, (long, wide, off, m) in enumerate(((0.26, 0.042, 0.016, 14), (0.15, 0.034, 0.030, 15))):  # Deckfedern
        for i in range(m):
            t = i / (m - 1) * 0.94
            way = unit(np.array([-0.95, y * (0.05 + 0.50 * t ** 2), -0.10 + 0.18 * t ** 2]))
            feather(k, 'leib', 'gefieder' if (i + row) % 2 else 'decke', at(t) + face * off, at(t) + face * off + way * long, wide, face, 0.006, line='feder_d%d%d%d' % (row, y, i))
    for a, b, r0, r1 in ((root, wrist, 0.052, 0.036), (wrist, tip, 0.036, 0.010)):
        void.rod(k, 'leib', 'gefieder', tuple(a + face * 0.012), tuple(b + face * 0.012), r0, r1, line='arm%d' % y, verts=10)


def build(k, variant):
    surface.studio(k)
    surface.steel(k, 'gold', '#cfa24a', '#5f421a', '#ffe9a8', dents=0.2, scale=12)
    surface.cloth(k, 'purpur', '#54203f', '#1d0915', '#7f3b60', second='#c79a3e', soil=0.2)
    surface.leather(k, 'leder', '#543520', '#1c0f08', '#8d623c')
    for name, tones in (('gefieder', ('#6b5b4e', '#241c17', '#a8957f')), ('decke', ('#8d7a66', '#37291e', '#c9b498')), ('schwinge', ('#3f352e', '#120d0a', '#75675a')), ('schwinge2', ('#544840', '#1a1411', '#8d7d6e')), ('bauch', ('#d5c19c', '#6a5638', '#f7ebd0'))):
        k.soft(name, *tones[:2], light=tones[2], rough=0.75, spec=0.15, bump=(60, 0.35))
    k.soft('haut', '#d0a03c', '#5e4212', light='#f2d280', rough=0.5)
    k.soft('kralle', '#26201c', '#0a0706', light='#6b5d50', rough=0.25, spec=0.8)
    k.soft('auge', '#1b120a', '#050302', light='#c98a2c', rough=0.05, spec=1.0)
    k.joint('leib', 'root', (0.0, 0, 1.02))
    k.rot('leib', 24, roll=20, twist=2)
    f = Flesh(k, 'rumpf', 'gefieder', voxel=0.008, smooth=5)
    f.limb('leib', (0.16, 0, 0.02), 'leib', (-0.26, 0, 0.0), 0.140, 0.070, 14).limb('leib', (0.16, 0, 0.03), 'leib', (0.34, 0, 0.09), 0.115, 0.086, 10).blob('leib', (0.38, 0, 0.105), (0.098, 0.086, 0.088))
    rng = np.random.default_rng(4)
    for ring in range(9):  # Brust- und Bauchgefieder, in Reihen
        x = 0.30 - 0.062 * ring
        r = np.interp(x, [-0.26, 0.16, 0.34], [0.070, 0.140, 0.090]) + 0.004
        for j in range(9):
            a = math.radians(-160 + 40 * j + 20 * (ring % 2))
            c, s = math.cos(a), math.sin(a)
            low = s < 0.25
            root = np.array([x, r * c, 0.02 + r * s])
            feather(k, 'leib', 'bauch' if low else ('decke' if rng.random() < 0.5 else 'gefieder'), root, root + np.array([-0.120, 0.012 * c, 0.012 * s]), 0.040, (0, c, s), 0.007, line='feder_r%d%d' % (ring, j))
            if low and ring > 1:  # Sperberung
                void.rod(k, 'leib', 'schwinge', tuple(root + [-0.085, 0.016 * c - 0.018 * s, 0.016 * s + 0.018 * c]), tuple(root + [-0.085, 0.016 * c + 0.018 * s, 0.016 * s - 0.018 * c]), 0.0065, 0.003, line='feder_q')
    for y in (-1, 1):
        wing(k, y)
        # Faenge nach vorn gestreckt
        hip, foot = np.array([-0.02, y * 0.075, -0.10]), np.array([0.26, y * 0.115, -0.285])
        void.rod(k, 'leib', 'bauch', tuple(hip), tuple(hip + (foot - hip) * 0.55), 0.062, 0.030, line='hose%d' % y, verts=10)
        void.rod(k, 'leib', 'haut', tuple(hip + (foot - hip) * 0.5), tuple(foot), 0.019, 0.017, line='bein%d' % y, verts=9)
        for a, long in ((-26, 0.085), (0, 0.095), (26, 0.085), (180, 0.060)):
            q = math.radians(a)
            way = np.array([math.cos(q), math.sin(q), -0.15])
            end = foot + way * long
            void.rod(k, 'leib', 'haut', tuple(foot), tuple(end), 0.0155, 0.0125, line='zehe%d%d' % (y, a), verts=8)
            ash.wulst(k, 'leib', 'kralle', [end, end + way * 0.030 + [0, 0, -0.006], end + way * 0.040 + [0, 0, -0.040]], 0.0095, line='kralle')
        k.ring('leib', 'gold', tuple(foot + (hip - foot) * 0.22), 0.024, 0.010, rot=(0, 50, 0), line='ring%d' % y)
        t = np.linspace(0, 1, 8)[:, None]
        base = foot + (hip - foot) * 0.22
        for q in (-1, 1):  # Baender flattern nach hinten
            pts = base + t * [-0.50, y * 0.06 + 0.05 * q, 0.02] + np.sin(t * 7 + q) * [0, 0.02, 0.032]
            for i in range(7):
                k.box('leib', 'purpur', tuple((pts[i] + pts[i + 1]) / 2), (np.linalg.norm(pts[i + 1] - pts[i]) * 1.12, 0.007, 0.050), rot=(0, math.degrees(math.atan2(pts[i][2] - pts[i + 1][2], pts[i + 1][0] - pts[i][0])), 0), bevel=0, line='band%d%d' % (y, q))
        k.ball('leib', 'auge', (0.428, y * 0.068, 0.128), 0.019, scale=(1, 0.6, 1), line='auge')
        ash.wulst(k, 'leib', 'gold', [(0.398, y * 0.082, 0.150), (0.430, y * 0.078, 0.157), (0.465, y * 0.058, 0.146)], 0.0090, line='braue%d' % y)
    for i in range(7):  # Stoss
        a = math.radians(-24 + 8 * i)
        feather(k, 'leib', 'schwinge' if i % 2 else 'schwinge2', (-0.24, 0.03 * math.sin(a), 0.012 * (i % 2)), (-0.24 - 0.40 * math.cos(a), 0.44 * math.sin(a), 0.012 * (i % 2)), 0.046, (0, 0, 1), 0.006, line='feder_t%d' % i)
    # Schnabel
    ash.wulst(k, 'leib', 'haut', [(0.455, 0, 0.115), (0.490, 0, 0.112)], 0.030, line='wachs')
    ash.wulst(k, 'leib', 'kralle', [(0.488, 0, 0.114), (0.520, 0, 0.102), (0.532, 0, 0.066)], 0.021, line='kralle')
    # Goldene Haube: Schale ueber dem Schaedel, Busch aus Purpur
    ash.plate(k, 'leib', 'gold', [(0.150, 0.093, 0.083), (0.176, 0.078, 0.070), (0.196, 0.044, 0.040), (0.202, 0.004, 0.004)], loc=(0.372, 0, 0), line='haube', trim='gold', trim_rows=(0,), trim_r=0.007)
    ash.plate(k, 'leib', 'gold', [(0.045, 0.100, 0.092), (0.100, 0.103, 0.094), (0.150, 0.096, 0.086)], arc=(70, 290), loc=(0.372, 0, 0), line='haube_n', trim='gold', trim_r=0.006)
    for i in range(5):
        feather(k, 'leib', 'purpur', (0.355 - 0.012 * i, 0, 0.195), (0.20 - 0.050 * i, 0.012 * (i - 2), 0.345 - 0.040 * i), 0.024, (0, 1, 0), 0.006, line='busch%d' % i)
    # Brustschild am Riemen
    k.joint('brustschild', 'leib', (0.262, 0, -0.030))
    k.rot('brustschild', 32)
    k.ball('brustschild', 'gold', (0.055, 0, 0), 0.080, scale=(0.35, 1, 1), line='schildchen')
    zirael.sun(k, 'brustschild', 'gold', 0.082, 0.070)
    k.ring('leib', 'leder', (0.250, 0, 0.045), 0.118, 0.012, rot=(0, 68, 0), line='riemen')
