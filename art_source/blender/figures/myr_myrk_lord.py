"""Myrk-Fuerst und Fuerstling: dieselbe Art, beide mit Krone aus Eis und Knochen. Der Fuerst ist massig, der Fuerstling schmal und noch nicht fertig."""
import math

import numpy as np

import ash
import corpse
import slime
import void
from body import Flesh
from demon import curve, horn

FILES = {'units/enemies/myr_myrk_lord': 'fuerst', 'units/enemies/myr_boss_lordling': 'spross'}
SETUP = dict(ppm=126.0)
PORTRAIT = (0.20, 0.0, 1.95, 1.50)
PAINT = slime.paint(glow=('auge',), fine=('auge', 'riss', 'knochen'), quiet=('auge', 'riss'))


def crown(k, at, r, spikes, seed, gaps=()):
    """Reif aus Knochen, Zacken abwechselnd Eis und Rippe."""
    k.joint('krone', 'leib', at)
    k.rot('krone', 8, twist=-14)
    rng = np.random.default_rng(seed)
    for i in range(spikes):
        if i in gaps:
            continue
        a, b = 2 * math.pi * i / spikes, 2 * math.pi * (i + 1) / spikes
        p, q = np.array([r * math.cos(a), r * math.sin(a), 0.0]), np.array([r * math.cos(b), r * math.sin(b), 0.0])
        void.rod(k, 'krone', 'knochen', tuple(p), tuple(q), 0.040, 0.036, line='knochen_r%d' % (i % 2), verts=9)
        k.ball('krone', 'knochen', tuple(p), 0.052, scale=(1, 1, 0.9), line='knochen_k%d' % (i % 3))
        out = np.array([math.cos(a), math.sin(a), 0.0])
        if i % 2 == 0:
            corpse.shard(k, 'krone', 'kruste', tuple(p), tuple(out * 0.30 + [0, 0, 1]), 0.50 * rng.uniform(0.85, 1.15) * r / 0.33, 0.072, seed=seed + i, line='eis%d' % i)
        else:
            horn(k, 'krone', [p, p + out * 0.10 + [0, 0, 0.14], p + out * 0.11 + [0, 0, 0.27], p + out * 0.03 + [0, 0, 0.40]], 0.034, 'knochen')


def build(k, variant):
    big = variant == 'fuerst'
    slime.mats(k)
    k.soft('knochen', '#b7ad97', '#4a4234', light='#ece4cf', rough=0.55, spec=0.3, bump=(20, 0.5))
    k.metal('kruste', '#9fc3d2', dirt='#4a6c80', edge='#eefaff', dirt_amount=0.3, scale=5, metallic=0.0, rough=0.15)
    k.joint('leib', 'root', (-0.10, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.016, smooth=9)
    rng = np.random.default_rng(4)
    w = 1.0 if big else 0.70
    f.blob('leib', (0, 0, 0.10), (0.78 * w, 0.80 * w, 0.15))
    slime.puddle(f, 'leib', 15, 0.66 * w, 0.84 * w, rng, (0.13, 0.22))
    # Leib wie ein Mantel, nach oben breite Schultern
    for z, rx, ry, rz in ((0.45, 0.50, 0.54, 0.44), (0.95, 0.42, 0.50, 0.44), (1.38, 0.42, 0.62, 0.36)):
        f.blob('leib', (-0.04, 0, z), (rx * w, ry * w, rz))
    head = np.array([0.16, 0.0, 1.86 if big else 1.80])
    f.limb('leib', (0.0, 0, 1.50), 'leib', tuple(head - [0.06, 0, 0.05]), 0.27 * (w + 0.1), 0.24 * (w + 0.1), 12).blob('leib', tuple(head), (0.30 * (w + 0.12), 0.30 * (w + 0.12), 0.30 * (w + 0.12)))
    for i in range(18):  # Mantelfalten aus Schleim
        a = 2 * math.pi * i / 18 + rng.uniform(-0.1, 0.1)
        c, s = math.cos(a), math.sin(a)
        f.limb('leib', (0.36 * w * c - 0.04, 0.54 * w * s, rng.uniform(1.25, 1.50)), 'leib', ((0.66 + 0.12 * rng.random()) * w * c, (0.70 + 0.12 * rng.random()) * w * s, 0.10), 0.075 * (w + 0.1), 0.080 * (w + 0.1), 30)
    reach = 1.0 if big else 0.86
    # Rechter Arm gebietend erhoben, linker haengt bis zum Boden
    sh, el, wr = np.array([0.0, -0.56 * w, 1.48]), np.array([-0.10, -1.12 * reach, 1.32]), np.array([-0.12, -1.34 * reach, 1.80])
    f.limb('leib', tuple(sh), 'leib', tuple(el), 0.215 * (w + 0.05), 0.140 * (w + 0.05), 20).limb('leib', tuple(el), 'leib', tuple(wr), 0.140 * (w + 0.05), 0.105 * (w + 0.05), 18)
    slime.hand(f, 'leib', tuple(wr), -45, 0.42 * reach, 0.078 * (w + 0.1), spread=44, drop=-0.75, curl=0.10)
    if big:
        sh, el, wr = np.array([0.0, 0.56, 1.48]), np.array([0.30, 1.00, 1.10]), np.array([0.70, 0.96, 0.62])
        f.limb('leib', tuple(sh), 'leib', tuple(el), 0.215, 0.145, 20).limb('leib', tuple(el), 'leib', tuple(wr), 0.145, 0.115, 20)
        slime.hand(f, 'leib', tuple(wr), 0, 0.42, 0.085, drop=0.70, curl=0.12)
    else:  # der zweite Arm ist noch nicht geformt: Stumpf, aus dem es rinnt
        sh, el = np.array([0.0, 0.40, 1.46]), np.array([0.20, 0.74, 1.16])
        f.limb('leib', tuple(sh), 'leib', tuple(el), 0.155, 0.125, 18).blob('leib', tuple(el), (0.14, 0.14, 0.15))
        for dx, dy, long in ((0.02, 0.05, 0.72), (0.09, -0.02, 0.48), (-0.05, 0.00, 0.60), (0.05, 0.09, 0.34)):
            f.limb('leib', tuple(el + [dx, dy, -0.05]), 'leib', tuple(el + [dx * 1.3, dy * 1.3, -long]), 0.070, 0.022, 24)
            f.blob('leib', tuple(el + [dx * 1.3, dy * 1.3, -long]), (0.036, 0.036, 0.050))
        for i in range(4):  # offene Seite: Knochen schimmern durch
            z = 1.30 - 0.12 * i
            ash.wulst(k, 'leib', 'knochen', [(0.085 + 0.25 * math.cos(q), 0.31 * math.sin(q), z + 0.05 * math.cos(q)) for q in np.radians(np.linspace(-80, 5, 8))], 0.024, line='knochen_b%d' % i)
    for p, long in ((sh * 0.5 + el * 0.5, 0.42), (el, 0.40), (np.array([-0.05, -0.80 * reach, 1.36]), 0.46), (np.array([-0.10, -1.06 * reach, 1.28]), 0.36), (np.array([0.28, 0.12, 1.62]), 0.44), (np.array([0.28, -0.12, 1.62]), 0.32)):
        f.limb('leib', tuple(p), 'leib', tuple(p - [0, 0, long]), 0.070, 0.018, 18)
    r = 0.225 if big else 0.185
    slime.eye(k, 'leib', tuple(head + [0.30 * (w + 0.12) * 0.70, -0.03, 0.0]), r, pitch=4, twist=-16, cracks=11)
    crown(k, tuple(head + [-0.04, 0, 0.20 * (w + 0.12)]), 0.305 if big else 0.235, 12 if big else 10, 3, gaps=() if big else (3, 4, 7))
    if big:  # Eisplatten auf den Schultern, Brustkette aus Wirbeln
        for y in (-1, 1):
            for i, (x, dy, z, long) in enumerate(((-0.10, 0.44, 1.66, 0.46), (0.08, 0.56, 1.62, 0.36), (-0.22, 0.58, 1.50, 0.42))):
                corpse.shard(k, 'leib', 'kruste', (x, y * dy, z), (-0.25, y * 0.75, 0.75), long, 0.095, seed=20 + i, line='eis_s%d%d' % (y, i))
        chain = curve([(0.18, -0.50, 1.52), (0.40, -0.30, 1.30), (0.45, 0.0, 1.18), (0.40, 0.30, 1.30), (0.18, 0.50, 1.52)], 17)
        for i, p in enumerate(chain):
            k.ball('leib', 'knochen', tuple(p), 0.045, scale=(0.8, 1, 1), line='knochen_w%d' % (i % 2))
            void.rod(k, 'leib', 'knochen', tuple(p), tuple(p + [0.04, 0, -0.10]), 0.018, 0.004, line='knochen_d')
