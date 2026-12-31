"""Kacheln Gol'dagaths: schwarzes Eis, Schneeverwehungen, Platten aus schwarzem Stein, Eisbrocken als Sperre. Reihenfolge und Ausschnitt wie zireal_iso."""
import math

import numpy as np

import ash
import tiles
import void

FILES = {'tiles/goldagath_iso': 0}
SETUP = tiles.SETUP
ROWS = 3


def build(k, variant):
    ash.light(k, key=3.6, rim=3.6, fill=1.0, world=0.55, exposure=-0.20)
    ash.stone(k, 'stein', '#545c67', '#171b21', '#87929e', moss='#a3b4c6', cell=3.0, green=0.16, crack=0.022)
    ash.stone(k, 'stein2', '#3d444d', '#101419', '#6d7782', moss='#92a4b6', cell=3.8, green=0.14, crack=0.022)
    k.soft('erde', '#27303b', '#11161d', light='#3f4c5b', second='#36434f', rough=0.42, spec=0.40, ao=0.05, tone=True)
    k.soft('schnee', '#9fb0c4', '#566678', light='#cddae8', rough=0.9, spec=0.1, ao=0.10)
    k.soft('geroell', '#141a22', '#06080b', light='#2a3440', rough=0.3, spec=0.5, ao=0.12, bump=(9, 0.5))
    k.soft('eis', '#4f6c84', '#1b2a38', light='#a9c6d8', rough=0.18, spec=0.8, ao=0.14)
    k.soft('sprung', '#7f97ab', '#4f6679', light='#a5bccd', rough=0.6)
    k.lit('gold', '#c79a4a', 0.12)
    k.lit('blau', '#6fa6cc', 0.16)
    k.lit('weiss', '#e4ebf0', 0.08)


def drift(k, rng, count, size):
    for i in range(count):
        x, y = rng.uniform(-0.48, 0.48, 2)
        s = size * rng.uniform(0.6, 1.3)
        k.ball('platte', 'schnee', (x, y, -0.02), s, scale=(1.5, 0.75, 0.24), rot=(0, 0, rng.uniform(20, 60)), line='wehe%d' % i)


def sheet(k, shoot):
    def extra(kind, row):
        rng = np.random.default_rng(90 + row)
        if kind == 'boden':  # Spruenge im Eis
            for i in range((2, 3, 1)[row]):
                p, a = rng.uniform(-0.36, 0.36, 2), rng.uniform(0, 2 * math.pi)
                for j in range(rng.integers(3, 6)):
                    a += rng.normal(0, 0.45)
                    q = np.clip(p + rng.uniform(0.08, 0.17) * np.array([math.cos(a), math.sin(a)]), -0.50, 0.50)
                    void.rod(k, 'platte', 'sprung', (*p, 0.021), (*q, 0.021), 0.0050, 0.0035, line='sprung')
                    p = q
        elif kind == 'sperre':
            for i in range(8):  # Eisschollen, die aus dem Boden stehen
                x, y = rng.uniform(-0.40, 0.40, 2)
                s = rng.uniform(0.20, 0.42)
                k.box('platte', 'eis', (x, y, s * 0.28), (s * 0.55, s * 0.40, s), rot=(rng.uniform(-28, 28), rng.uniform(-28, 28), rng.uniform(0, 180)), top=(0.35, 0.15), bevel=0.014, line='scholle%d' % i)
            drift(k, rng, 3, 0.14)
    return tiles.sheet(k, shoot, ROWS, extra, ground='erde', slab='stein', slab2='stein2', rock='geroell', tuft=None, gold='gold', blue='blau', white='weiss', boulders=False)
