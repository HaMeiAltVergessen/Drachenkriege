"""Kacheln des Reichs der Nebel nach dem gemalten Bild (raw/Reich der Nebel.png): grau in grau, nasse dunkle Steine, mattes Gruen, Wurzeln wie Klauen.
Reihenfolge und Ausschnitt wie zireal_iso."""
import math

import numpy as np

import ash
import tiles

FILES = {'tiles/fog_iso': 0}
SETUP = tiles.SETUP
ROWS = 3


def build(k, variant):
    ash.light(k, key=3.4, rim=2.4, fill=1.1, world=0.62, exposure=-0.25)
    ash.stone(k, 'stein', '#6f7371', '#26292a', '#9da3a0', moss='#5d6752', cell=3.0, green=0.30, crack=0.024)
    ash.stone(k, 'stein2', '#555a59', '#1d2021', '#858b88', moss='#525c49', cell=3.8, green=0.35, crack=0.024)
    k.soft('erde', '#4c4d45', '#2a2b27', light='#66685e', second='#8b918d', rough=0.8, spec=0.12, ao=0.05, tone=True)
    k.soft('gras', '#59624c', '#272c21', light='#7d8769', rough=0.9)
    k.soft('geroell', '#2c2d2a', '#0f100f', light='#474a46', rough=0.7, spec=0.15, ao=0.12, bump=(9, 0.6))
    k.metal('wurzel', '#6a6052', dirt='#231d17', edge='#9b9182', dirt_amount=0.45, scale=9, metallic=0.0, rough=0.85)
    k.lit('gold', '#b8a878', 0.10)
    k.lit('blau', '#5f8299', 0.12)
    k.lit('weiss', '#c9cdca', 0.08)


def claw(k, x, y, turn, long, high, r, name):
    """Wurzel, die aus dem Boden greift und sich wieder senkt."""
    c, s = math.cos(turn), math.sin(turn)
    pts = [(x + c * long * t, y + s * long * t, high * math.sin(math.pi * min(t * 1.05, 1.0)) - 0.02) for t in np.linspace(0, 1, 6)]
    ash.wulst(k, 'platte', 'wurzel', pts, r, line=name)


def sheet(k, shoot):
    def extra(kind, row):
        rng = np.random.default_rng(80 + row)
        if kind == 'sperre':
            for i in range(7):  # einzelne Wurzeln, kreuz und quer, alle grob in eine Richtung greifend
                x, y = rng.uniform(-0.34, 0.30, 2)
                a = 0.5 + rng.normal(0, 0.75) + math.pi * (i % 3 == 2)
                claw(k, x - 0.22 * math.cos(a), y - 0.22 * math.sin(a), a, rng.uniform(0.40, 0.62), rng.uniform(0.12, 0.30), rng.uniform(0.026, 0.052), 'wurzel%d' % i)
    return tiles.sheet(k, shoot, ROWS, extra, ground='erde', slab='stein', slab2='stein2', rock='geroell', tuft='gras', gold='gold', blue='blau', white='weiss', boulders=False)
