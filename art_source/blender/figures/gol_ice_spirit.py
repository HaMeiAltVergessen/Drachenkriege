"""Eisgeist: ein Schneesturm in Menschengestalt. Heller Leib aus Reif, Krone und Klauen aus Eis, unten nur wirbelnde Splitter; tiefblaue Augen (nie weiss wie bei Myrkur)."""
import math

import numpy as np

import corpse
import gear
import surface
import void
from body import Flesh

FILES = {'units/enemies/gol_ice_spirit': 0}
SETUP = dict(ppm=185.0)
PORTRAIT = (0.08, 0.0, 1.66, 0.95)
PAINT = surface.brush(glow=('blick', 'kern'), halo=0.45, fine=('eis', 'reif', 'zapfen'), quiet=('reif', 'schnee'), deep=(0.080, 0.130, 0.210), ink=np.array([0.13, 0.21, 0.33], np.float32))


def frost(k, name, color, shade, light, glow=0.10, rough=0.35):
    """Eis mit etwas eigenem Licht, damit es durchscheinend wirkt."""
    mat = k.soft(name, color, shade, light=light, rough=rough, spec=0.8, bump=(18, 0.35))
    b = mat.node_tree.nodes.get('Principled BSDF')
    b.inputs['Emission Color'].default_value = (0.35, 0.62, 0.95, 1)
    b.inputs['Emission Strength'].default_value = glow
    return mat


def build(k, variant):
    corpse.light(k, key=4.6, rim=6.0, fill=0.9, world=0.40, exposure=0.0)
    frost(k, 'reif', '#7d9fb9', '#22405e', '#d8ecf8', 0.05)
    frost(k, 'eis', '#6a9dc4', '#173a60', '#e4f6ff', 0.12, rough=0.10)
    frost(k, 'tief', '#2c5478', '#0c1f36', '#6fa4cc', 0.05)
    k.glow('blick', '#1a4dff', 1.6)
    k.glow('kern', '#8fbcff', 1.0)
    k.joint('leib', 'root', (0, 0, 0.12))
    k.rot('leib', 8)
    f = Flesh(k, 'reif', 'reif', voxel=0.011, smooth=5)
    f.limb('leib', (-0.12, 0, 0.62), 'leib', (-0.05, 0, 1.02), 0.075, 0.115, 12).limb('leib', (-0.05, 0, 1.02), 'leib', (0.0, 0, 1.32), 0.125, 0.180, 10)
    f.limb('leib', (-0.02, -0.25, 1.42), 'leib', (-0.02, 0.25, 1.42), 0.095, 0.095, 12).limb('leib', (0.02, 0, 1.42), 'leib', (0.08, 0, 1.58), 0.070, 0.062, 8)
    f.pair('leib', (0.178, 0.040, 1.744), (0.034, 0.040, 0.013), (-14, 10, 0)).pair('leib', (0.160, 0.052, 1.672), (0.034, 0.028, 0.020))  # Brauen, Wangen
    f.blob('leib', (0.10, 0, 1.70), (0.098, 0.082, 0.125)).blob('leib', (0.05, 0, 1.765), (0.118, 0.098, 0.110))
    arms = (((-0.02, -0.27, 1.42), (-0.10, -0.60, 1.24), (0.20, -0.74, 1.46), -4, -0.35), ((-0.02, 0.27, 1.42), (0.14, 0.54, 1.16), (0.54, 0.44, 1.26), -8, 0.05))
    for n, (a, b, c, turn, drop) in enumerate(arms):
        f.limb('leib', a, 'leib', b, 0.074, 0.046, 16).limb('leib', b, 'leib', c, 0.050, 0.040, 16)
        for i in range(4):  # Eisklauen
            w = math.radians(turn - 36 + 24 * i)
            way = np.array([math.cos(w), math.sin(w), -drop])
            corpse.shard(k, 'leib', 'eis', tuple(np.array(c) + way * 0.035), tuple(way), 0.27 - 0.03 * abs(i - 1.5), 0.022, seed=i + 4 * n, line='eis_k%d%d' % (n, i))
        for i in range(5):  # Splitter brechen aus Schulter und Unterarm
            t = i / 4
            p = np.array(b) * (1 - t) + np.array(c) * t
            corpse.shard(k, 'leib', 'eis', tuple(p), (-0.5, (-0.5 if a[1] < 0 else 0.5), 0.9), 0.15 - 0.012 * i, 0.026, seed=20 + i, line='eis_a%d' % n)
            corpse.shard(k, 'leib', 'eis', (a[0] - 0.04 + 0.03 * i, a[1] * (0.75 + 0.14 * i), 1.47), (-0.35, a[1] * (0.6 + 0.6 * i), 1.0), 0.30 - 0.03 * i, 0.040, seed=30 + i, line='eis_s%d%d' % (n, i))
    for y in (-1, 1):  # tiefe Augenhoehlen, blaues Licht darin
        k.ball('leib', 'tief', (0.166, y * 0.036, 1.715), 0.031, scale=(0.75, 0.95, 0.55), rot=(y * 14, 0, 0), line='hoehle%d' % y)
        k.ball('leib', 'blick', (0.180, y * 0.037, 1.713), 0.0165, scale=(0.75, 1.20, 0.45), rot=(y * 14, 0, 0), line='blick%d' % y)
    k.ball('leib', 'tief', (0.186, 0, 1.628), 0.028, scale=(0.5, 0.75, 1.35), line='mund')
    for i in range(26):  # Krone aus Eiszapfen: zwei Kraenze, hinten laenger
        a, ring = math.radians(-165 + 330 * (i % 13) / 12), i // 13
        c, s = math.cos(a), math.sin(a)
        corpse.shard(k, 'leib', 'eis', (0.045 + (0.105 - 0.045 * ring) * c, (0.088 - 0.036 * ring) * s, 1.795 + 0.040 * ring), (0.75 * c - 0.45, 0.95 * s, 0.75 + 0.5 * ring), (0.17 + 0.05 * (i % 2)) * (1.25 - 0.35 * c), 0.026, seed=50 + i, line='eis_kr%d' % i)
    for i in range(9):  # Bart aus Zapfen
        y = -0.056 + 0.014 * i
        void.rod(k, 'leib', 'eis', (0.165 - 6 * y * y, y, 1.600), (0.185 - 6 * y * y, y * 1.1, 1.44 + 0.9 * abs(y)), 0.0125, 0.001, line='zapfen')
    # Brust: Kern hinter Rippen aus Eis
    k.ball('leib', 'kern', (0.150, 0, 1.30), 0.050, scale=(0.6, 1, 1.3), line='kern')
    for y in (-1, 1):
        for i in range(4):
            corpse.shard(k, 'leib', 'eis', (0.10, y * 0.150, 1.40 - 0.075 * i), (0.85, -y * 0.85, -0.10), 0.18, 0.018, seed=70 + i, line='eis_r%d%d' % (y, i))
    # Unten: Wirbel aus Splittern und Schneefahnen
    rng = np.random.default_rng(6)
    for i in range(64):
        t = (i + rng.random()) / 64
        a, r = 13.0 * t + rng.uniform(-0.3, 0.3), 0.10 + 0.40 * (1 - t) ** 0.8 * rng.uniform(0.75, 1.1)
        at = np.array([r * math.cos(a) - 0.10, r * math.sin(a), 0.02 + 0.98 * t])
        corpse.shard(k, 'leib', 'eis' if i % 3 else 'reif', tuple(at), (-math.sin(a), math.cos(a), 0.45), rng.uniform(0.07, 0.19), rng.uniform(0.014, 0.032), seed=100 + i, line='eis_w%d' % (i % 9))
    roots = []
    for z, rx, ry, count, long in ((1.40, 0.13, 0.27, 26, 0.60), (1.06, 0.12, 0.14, 30, 0.72), (0.78, 0.10, 0.11, 30, 0.66)):
        for i in range(count):
            a = 2 * math.pi * i / count + rng.uniform(-0.1, 0.1)
            roots.append((corpse.on(k, 'leib', (rx * math.cos(a) - 0.05, ry * math.sin(a), z + rng.uniform(-0.04, 0.04))), long * rng.uniform(0.6, 1.1), rng.random()))
    for a, b, c, *_ in arms:
        for t in np.linspace(0.3, 1.9, 13):
            p = np.array(a) + (np.array(b) - a) * t if t < 1 else np.array(b) + (np.array(c) - b) * (t - 1)
            roots.append((corpse.on(k, 'leib', tuple(p)), rng.uniform(0.14, 0.34), rng.random()))
    corpse.shreds(k, 'schnee', 'reif', roots, dict(phase=0.15, wind=0.38), radius=0.026, links=10, flat=0.45)
    gear.glow_lamp(k, 'leib', (0.30, 0, 1.25), '#7fb0ff', 4.0)
