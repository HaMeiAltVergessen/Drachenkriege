"""Tiefen-Myrk: seit Jahrhunderten am Grund. Gesprungenes Eisauge, Rachen voller Nadelzaehne, Fangarme, Leuchtkoeder, Krusten aus Eis und Muscheln."""
import math

import numpy as np

import corpse
import slime
import void
from body import Flesh
from demon import curve

FILES = {'units/enemies/myr_deep_myrk': 0}
SETUP = dict(ppm=142.0)
PORTRAIT = (0.40, 0.0, 1.45, 1.45)
PAINT = slime.paint(glow=('auge', 'leucht'), halo=0.6, fine=('auge', 'riss', 'zahn', 'muschel', 'saug'), quiet=('auge', 'riss', 'zahn', 'saug'))


def shell(k, at, out, r, seed):
    """Seepocke: kleiner Krater."""
    from mathutils import Vector
    turn = [math.degrees(v) for v in Vector(out).to_track_quat('Z', 'Y').to_euler()]
    k.cyl('leib', 'muschel', tuple(at), r, r * 1.3, r2=r * 0.55, rot=turn, verts=9, line='muschel%d' % (seed % 3))
    k.ball('leib', 'riss', tuple(np.array(at) + np.array(out) * r * 0.62), r * 0.44, line='muschel_i')


def build(k, variant):
    slime.mats(k)
    k.soft('zahn', '#b9c3bd', '#48534f', light='#eef4ec', rough=0.25, spec=0.7)
    k.soft('schlund', '#1d0f1c', '#080309', light='#4b2a45', rough=0.12, spec=1.0)
    k.soft('muschel', '#8a8f88', '#363a38', light='#cfd4ca', rough=0.8, spec=0.2, bump=(30, 0.6))
    k.soft('saug', '#4a4f5e', '#181a22', light='#8b91a4', rough=0.2, spec=0.8)
    k.metal('kruste', '#9fc3d2', dirt='#4a6c80', edge='#eefaff', dirt_amount=0.3, scale=5, metallic=0.0, rough=0.15)
    k.glow('leucht', '#8fe6ff', 2.2)
    k.joint('leib', 'root', (-0.10, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.014, smooth=8)
    rng = np.random.default_rng(9)
    f.blob('leib', (0, 0, 0.09), (0.60, 0.60, 0.13))
    slime.puddle(f, 'leib', 13, 0.50, 0.66, rng, (0.11, 0.18))
    f.blob('leib', (-0.05, 0, 0.52), (0.42, 0.44, 0.48)).blob('leib', (-0.14, 0, 1.00), (0.42, 0.48, 0.42)).blob('leib', (0.02, 0, 1.44), (0.40, 0.42, 0.36))
    f.blob('leib', (0.10, 0, 1.72), (0.31, 0.32, 0.22))
    # Rachen: Ober- und Unterkiefer als dicke Boegen, dazwischen Schlund
    k.ball('leib', 'schlund', (0.30, 0, 1.24), 0.27, scale=(0.80, 1.05, 0.85), line='schlund')
    q = np.radians(np.linspace(-82, 82, 15))
    up = np.stack([0.14 + 0.37 * np.cos(q), 0.37 * np.sin(q), 1.45 - 0.05 * np.cos(q)], 1)
    low = np.stack([0.12 + 0.44 * np.cos(q), 0.36 * np.sin(q), 1.12 - 0.17 * np.cos(q)], 1)
    for line, r in ((up, 0.088), (low, 0.080)):
        for a, b in zip(line, line[1:]):
            f.limb('leib', tuple(a), 'leib', tuple(b), r, r, 4)
    for i in range(27):
        t = i / 26 * 14
        j = min(int(t), 13)
        for line, sign in ((up, -1), (low, 1)):
            p = line[j] + (line[j + 1] - line[j]) * (t - j)
            long = rng.uniform(0.10, 0.17) * (1.45 if i % 5 == 2 else 1.0)
            p = p + [0.012, 0, sign * 0.055]
            void.rod(k, 'leib', 'zahn', tuple(p), tuple(p + [0.030 * (i % 3 - 1), 0, sign * long]), 0.0135, 0.001, line='zahn')
    slime.eye(k, 'leib', (0.335, -0.02, 1.715), 0.175, pitch=2, twist=-16, cracks=15)
    corpse.shard(k, 'auge', 'kruste', (0.10, 0.08, 0.10), (0.7, 0.4, 0.6), 0.13, 0.035, seed=3, line='splitter_a')
    # Angel mit Koeder
    rod = curve([(-0.02, 0.0, 1.92), (0.06, -0.02, 2.26), (0.40, -0.10, 2.40), (0.72, -0.18, 2.20)], 16)
    for i in range(15):
        f.limb('leib', tuple(rod[i]), 'leib', tuple(rod[i + 1]), 0.040 - 0.0014 * i, 0.040 - 0.0014 * (i + 1), 4)
    k.ball('leib', 'leucht', tuple(rod[-1] + [0.01, 0, -0.07]), 0.070, line='leucht')
    import gear
    gear.glow_lamp(k, 'leib', tuple(rod[-1] + [0.03, -0.08, -0.12]), '#8fe6ff', 7.0)
    # Fangarme: vier, mit Saugnaepfen
    arms = [[(0.02, -0.40, 1.02), (0.18, -0.82, 1.22), (0.46, -1.02, 0.84), (0.60, -0.86, 0.34), (0.88, -0.98, 0.10), (1.02, -0.78, 0.20)],
            [(0.02, 0.40, 1.02), (0.12, 0.88, 1.32), (0.42, 1.02, 1.66), (0.72, 0.84, 1.62), (0.74, 0.66, 1.38)],
            [(0.10, -0.32, 0.60), (0.52, -0.42, 0.52), (0.74, -0.24, 0.16), (1.00, -0.18, 0.07), (1.10, -0.02, 0.20)],
            [(0.04, 0.36, 0.62), (0.40, 0.72, 0.60), (0.66, 0.72, 0.18), (0.96, 0.62, 0.07), (1.06, 0.44, 0.16)]]
    for j, pts in enumerate(arms):
        way = curve(pts, 34)
        r = np.linspace(0.145 if j < 2 else 0.110, 0.022, 34)
        tan = np.gradient(way, axis=0)
        tan /= np.linalg.norm(tan, axis=1, keepdims=True)
        for i in range(33):
            f.limb('leib', tuple(way[i]), 'leib', tuple(way[i + 1]), r[i], r[i + 1], 3)
        under = np.cross(tan, np.cross([0.55, -0.60, 0.0], tan))  # Seite zur Kamera
        under /= np.linalg.norm(under, axis=1, keepdims=True) + 1e-9
        across = np.cross(tan, under)
        for i in range(6, 32, 2):
            for s in (-1, 1):
                d = under[i] * 0.86 + across[i] * 0.50 * s
                k.ball('leib', 'saug', tuple(way[i] + d * r[i] * 0.94), r[i] * 0.27, line='saug')
    # Krusten: Eis auf Ruecken und Schultern, Muscheln dazwischen
    for i, (at, way, long, thick) in enumerate((((-0.30, -0.22, 1.32), (-0.55, -0.45, 0.8), 0.46, 0.095), ((-0.36, 0.10, 1.40), (-0.6, 0.1, 0.9), 0.56, 0.11), ((-0.24, 0.32, 1.28), (-0.4, 0.6, 0.8), 0.42, 0.09), ((-0.08, -0.38, 1.20), (-0.1, -0.9, 0.7), 0.34, 0.08),
                                                ((-0.12, 0.16, 1.80), (-0.4, 0.3, 0.9), 0.30, 0.07), ((-0.14, -0.16, 1.78), (-0.4, -0.3, 0.9), 0.26, 0.06), ((-0.42, -0.10, 1.02), (-0.9, -0.3, 0.4), 0.38, 0.09))):
        corpse.shard(k, 'leib', 'kruste', at, way, long, thick, seed=i, line='eis%d' % i)
    for i in range(26):
        a, z = math.radians(rng.uniform(-125, 60)), rng.uniform(0.35, 1.08)
        r = 0.43 + 0.03 * math.sin(6 * z)
        out = np.array([math.cos(a), math.sin(a), 0.15])
        shell(k, (-0.09 + r * math.cos(a), r * 1.06 * math.sin(a), z), out / np.linalg.norm(out), rng.uniform(0.026, 0.055), i)
