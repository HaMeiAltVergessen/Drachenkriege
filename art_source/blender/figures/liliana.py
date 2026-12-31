"""Liliana nach dem gemalten Portraet: nachtblaue Gelehrtenrobe mit goldenen Borten, brauner Zopf, blauer Anhaenger; gruene Blitze zwischen ihren Haenden,
die sie selbst erschrecken. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import corpse
import hero
import person
import void
from person import P

FILES = {'units/heroes/zir_liliana': 'held'}


def build(k, variant):
    h = person.make(k, size=0.94, skin='#c9987c', shade='#7a4a3c', light='#f3d3bf', kind=person.Woman)
    ash.light(k, key=5.2, rim=4.2, fill=0.7, world=0.30, exposure=0.0)
    k.soft('robe', '#22385c', '#0a1222', light='#45679a', tone=True)
    k.soft('mantel', '#1b2b49', '#080e1b', light='#38557f', tone=True)
    k.soft('leder', '#46301f', '#170f09', light='#6d4e31', rough=0.6, tone=True)
    k.soft('haar', '#4c3122', '#1b100b', light='#80583e', rough=0.5)
    k.metal('borte', '#a98a4e', dirt='#4a3a1c', edge='#e9d08e', dirt_amount=0.2, scale=12, metallic=0.4, rough=0.45)
    k.lit('stein', '#3d5cff', 0.8)
    k.glow('iris', '#6dff9a', 1.8)
    k.glow('blitz', '#5cf08c', 2.0)
    k.glow('kern', '#d2ffdd', 1.5)
    k.glow('funke', '#ff8a3a', 2.0)
    b, st = h.body, h.state
    b.palm = (0.75, 0.75)
    person.face(k, h, keep=b.of['hand_l'] + b.of['hand_r'] > 0.45)
    person.gaze(k, h, 'iris', 0.50)
    person.hair(k, h, 'haar', long=0.12, r=0.015, gap=0.013, back=0.75, down=0.7)
    person.locks(k, h, 'haar', 0.24, brow=0.0, side=0.085)
    person.mane(k, h, 'haar', 0.30)
    hero.braid(k, 'haar', corpse.on(k, 'head', (0.105, -0.120, -0.05)), st, 0.36, r=0.036)
    k.ball('head', 'haar', (-0.10, 0, 0.05), 0.080, line='knoten')
    person.coat(k, h, 'robe', 'mantel', 'leder')
    person.shoes(k, 'leder', 0.88)
    # Rock bis zum Boden, darueber vorn offene Ueberrobe mit Borten, weite Aermel
    ash.drape(k, 'rock', 'robe', ash.around(k, 'hips', 0.165, 0.185, 0.10, 0.0, arc=(-179, 179)), 1.06, st, rows=24, cols=48, rag=0.04, sway=0.04, tone=ash.folds(25, 0.0), seed=5, out=0.10)
    ash.drape(k, 'ueber', 'mantel', ash.around(k, 'waist', 0.180, 0.195, 0.04, 0.0, arc=(38, 322)), 1.02, st, rows=24, cols=44, rag=0.06, sway=0.05, tone=ash.folds(17, 0.0), seed=9, out=-0.18)
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    ash.plate(k, 'neck', 'mantel', [(0.085, 0.100, 0.098), (0.020, 0.088, 0.090), (-0.030, 0.110, 0.125)], loc=(0.010, 0, 0), arc=(28, 332), line='stehkragen', trim='borte', trim_rows=(0,), trim_r=0.008)
    t = np.linspace(0, 1, 24)
    for y in (-1, 1):
        person.on_skin(k, h, 'borte%d' % y, 'borte', y * (0.075 - 0.045 * t), neck - 0.04 + (hips + 0.13 - neck + 0.04) * t, 0.010, 0.032)
    person.on_skin(k, h, 'kette', 'borte', 0.075 * np.cos(np.pi * t), neck - 0.05 - 0.115 * np.sin(np.pi * t), 0.005, 0.038)
    k.ring('hips', 'leder', (0.0, 0, 0.115), 0.172, 0.022, line='guertel')
    k.ball('hips', 'borte', (0.180, 0, 0.115), 0.030, scale=(0.45, 1, 1), line='schnalle')
    k.ball('chest', 'borte', (0.215, 0, 0.170), 0.034, scale=(0.4, 1, 1), line='fassung')
    k.ball('chest', 'stein', (0.229, 0, 0.170), 0.022, scale=(0.5, 1, 1), line='anhaenger')
    for s, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'arm_' + s, 'mantel', [(-0.060, 0.092, 0.090), (0.010, 0.094, 0.092), (0.060, 0.062, 0.062)], loc=(0, y * 0.008, 0), rot=(y * -10, 0, 0), line='schulter' + s, trim='borte', trim_rows=(0,), trim_r=0.007)
        ash.sleeve(k, s, 'robe', st, long=0.26, r=0.080, at=-0.10, seed=20 + ord(s), rag=0.05, tone=ash.folds(9, 0.0))
        k.ring('fore_' + s, 'borte', (0, 0, -0.10), 0.080, 0.009, line='aermelborte' + s)
    # Kraft zwischen den Haenden: Kern, Blitze nach aussen, Funken
    c = np.array([0.42, -0.04, 1.13])
    k.joint('kraft', 'root', tuple(c))
    k.ball('kraft', 'kern', (0, 0, 0), 0.042, line='kern')
    rng = np.random.default_rng(11)
    for i in range(11):
        a, e = 2 * np.pi * i / 11 + rng.uniform(-0.2, 0.2), rng.uniform(-0.5, 0.9)
        way = np.array([0.5 * np.cos(a) + 0.15, np.sin(a), e])
        person.arc(k, 'kraft', (0, 0, 0), way / np.linalg.norm(way) * rng.uniform(0.24, 0.46), rng, r=0.0095, wild=0.030)
    for i in range(12):
        p = rng.normal(0, 1, 3)
        k.ball('kraft', 'funke', tuple(p / np.linalg.norm(p) * rng.uniform(0.16, 0.34)), rng.uniform(0.007, 0.012), scale=(1, 1, 1.8), line='funke%d' % i)
    h.pose(P(person.STAND, hr=(0.36, -0.17, 1.10), hl=(0.38, 0.12, 1.10), er=(-0.4, -0.7, 0.2), el=(-0.4, 0.7, 0.2), twist=0, fr=(-0.10, 0, 0), fl=(0.12, 0, 0), z=-0.02, chest=-3.0, neck=-2.0, head=-4.0, turn=-8.0, hand=-20.0))
