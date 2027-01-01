"""Kacheln Azars: rote Erde mit Sandverwehungen, Platten aus schwarzem Basalt, Sperren aus Fels mit Glutrissen. Reihenfolge und Ausschnitt wie zireal_iso."""
import math

import numpy as np

import ash
import tiles
import void

FILES = {'tiles/azar_iso': 0}
SETUP = tiles.SETUP
ROWS = 3


def build(k, variant):
    ash.light(k, key=4.0, rim=3.2, fill=0.9, world=0.50, exposure=-0.20, warm=True)
    ash.stone(k, 'stein', '#4b4547', '#151112', '#7c7270', moss='#8a5a3c', cell=3.0, green=0.14, crack=0.022)
    ash.stone(k, 'stein2', '#383335', '#0e0b0c', '#635a59', moss='#7c4f35', cell=3.8, green=0.12, crack=0.022)
    k.soft('erde', '#6a3826', '#3a1b12', light='#8c5439', second='#94694a', rough=0.95, spec=0.08, ao=0.06, tone=True, bump=(18, 0.35))
    k.soft('sand', '#8a5a3c', '#5c3722', light='#a87550', rough=0.95, spec=0.05, ao=0.10)
    ash.stone(k, 'fels', '#3b2c2a', '#120b0a', '#67504a', moss='#7a4630', cell=2.6, green=0.12, crack=0.030)
    k.soft('geroell', '#21140f', '#0a0605', light='#3d261d', rough=0.9, spec=0.1, ao=0.12, bump=(9, 0.5))
    k.glow('glut', '#ff6420', 1.1)
    k.soft('halm', '#8a6c3c', '#3f2e18', light='#bd9c60', rough=0.9)
    k.lit('gold', '#d9a54a', 0.14)
    k.lit('blau', '#6fa6cc', 0.16)
    k.lit('weiss', '#ece0cd', 0.08)


def sheet(k, shoot):
    def extra(kind, row):
        rng = np.random.default_rng(90 + row)
        if kind == 'boden':
            for i in range((3, 1, 2)[row]):  # Sandverwehungen
                x, y = rng.uniform(-0.36, 0.36, 2)
                k.ball('platte', 'sand', (x, y, -0.022), rng.uniform(0.15, 0.26), scale=(1.6, 0.7, 0.15), rot=(0, 0, rng.uniform(25, 50)), line='wehe%d' % i)
        elif kind == 'sperre':
            for i in range(6):  # Bloecke mit Glut in den Spalten
                x, y = rng.uniform(-0.38, 0.38, 2)
                s = rng.uniform(0.24, 0.44)
                k.box('platte', 'fels', (x, y, s * 0.16), (s, s * 0.8, s * 0.75), rot=(rng.uniform(-18, 18), rng.uniform(-18, 18), rng.uniform(0, 180)), top=(0.6, 0.6), bevel=0.02, line='fels%d' % i)
            for i in range(5):
                p, a = np.array(rng.uniform(-0.38, 0.38, 2)), rng.uniform(0, 2 * math.pi)
                for j in range(rng.integers(3, 6)):
                    a += rng.normal(0, 0.6)
                    q = np.clip(p + rng.uniform(0.07, 0.14) * np.array([math.cos(a), math.sin(a)]), -0.50, 0.50)
                    void.rod(k, 'platte', 'glut', (*p, 0.050), (*q, 0.050), 0.011, 0.008, line='riss')
                    p = q
    return tiles.sheet(k, shoot, ROWS, extra, ground='erde', slab='stein', slab2='stein2', rock='geroell', tuft='halm', gold='gold', blue='blau', white='weiss', boulders=False)
