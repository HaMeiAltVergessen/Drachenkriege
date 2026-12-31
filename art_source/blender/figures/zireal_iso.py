"""Kacheln Ziraels: Reihenfolge wie MapView.KIND_ATLAS (Boden, Pfad, Pfad-Feld, Rand-Feld, Bau-Slot, Blockiert), je Zeile eine Spielart.
Gerendert wird immer ein Feld aus 3 x 3 gleichen Kacheln, ausgeschnitten die mittlere: Schatten und Pinselstriche laufen ueber die Kante weiter."""
import math

import numpy as np

import paint
import tiles
import zirael

FILES = {'tiles/zireal_iso': 0}
SETUP = tiles.SETUP
ROWS = 3


def build(k, variant):
    zirael.mats(k)
    k.soft('erde', '#7a6546', '#4c3b27', light='#90795a', second='#74683a', rough=0.95, spec=0.03, ao=0.05, tone=True)
    k.soft('gras', '#7d7440', '#3d381c', light='#a39a5c', rough=0.9)
    k.soft('geroell', '#4d3d2a', '#1d150d', light='#6d583e', rough=0.95, spec=0.04, ao=0.12, bump=(9, 0.6))
    k.lit('blau', '#4f7fa8', 0.12)
    k.lit('weiss', '#cfc7b4', 0.08)


def sheet(k, shoot):
    return tiles.sheet(k, shoot, ROWS, ground='erde', slab='sandstein', slab2='sandstein2', rock='geroell', tuft='gras', gold='gold', blue='blau', white='weiss')
