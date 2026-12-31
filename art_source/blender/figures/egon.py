"""Egon Lund als Streiter der Menschen nach dem gemalten Portraet: weissgoldene Platten voller Lichtrunen, leere weisse Augen, steht wie die Statue eines Heiligen.
Boss 'pakt': Ascharams Licht bricht aus Ruestung und Klinge, zum Sprung bereit. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import person
import void
import zirael
from person import P

FILES = {'units/heroes/zir_bladesinger': 'held', 'units/enemies/zir_boss_egon': 'pakt'}


def build(k, variant):
    foe = variant == 'pakt'
    h = person.make(k, size=1.0, skin='#cdae9a', shade='#6a4c42', light='#eed9c8')
    ash.light(k, key=5.0, rim=4.4, fill=0.6, world=0.28, exposure=-0.05)
    k.soft('stoff', '#3b3631', '#141110', light='#5d554b', tone=True)
    k.soft('tuch', '#c9bfa8', '#5d5342', light='#efe8d6', tone=True)
    k.soft('leder', '#4a3221', '#190f09', light='#73522f', rough=0.6, tone=True)
    k.soft('haar', '#6b5138', '#2a1d14', light='#a3835b', rough=0.5)
    k.metal('platte', '#b9a87c', dirt='#54452c', edge='#f7edcb', dirt_amount=0.25, scale=6, metallic=0.45, rough=0.34)
    k.metal('kante', '#d9c384', dirt='#6b5527', edge='#fff6d2', dirt_amount=0.12, scale=10, metallic=0.5, rough=0.3)
    k.metal('klinge', '#c3c1b8', dirt='#6a6250', edge='#fffbe8', dirt_amount=0.12, scale=4, metallic=0.55, rough=0.25)
    k.glow('licht', '#fff0b4', 2.4 if foe else 1.5)
    k.glow('blick', '#ffffff', 2.2 if foe else 1.6)
    b, st = h.body, h.state
    person.face(k, h)
    person.gaze(k, h, 'blick', 0.72)
    person.hair(k, h, 'haar', long=0.11, r=0.013, gap=0.012, back=0.75, down=0.6)
    person.locks(k, h, 'haar', 0.27, brow=0.0, side=0.085)
    person.mane(k, h, 'haar', 0.28)
    person.coat(k, h, 'stoff', 'stoff', 'platte')
    ash.drape(k, 'umhang', 'tuch', ash.around(k, 'chest', 0.190, 0.270, 0.26, -0.02, arc=(85, 275)), 1.20, st, rows=22, cols=34, rag=0.30 if foe else 0.08, sway=0.05, tone=ash.folds(11, 0.0), out=-0.34 if foe else -0.14, seed=8)
    # Harnisch mit Halsberge und Grat, Bauchreifen, Schossplatten ueber weissem Tuch
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    person.cuirass(k, h, 'brust', 'platte', hips + 0.17, neck - 0.015)
    ash.plate(k, 'neck', 'platte', [(0.075, 0.108, 0.108), (0.010, 0.112, 0.118), (-0.045, 0.150, 0.175)], loc=(0.012, 0, 0), arc=(20, 340), line='halsberge', trim='kante', trim_rows=(0,), trim_r=0.009)
    for i, y in enumerate((-1, 1)):  # Zierleisten: Ausschnitt und Bogen unter der Brust
        t = np.linspace(0, 1, 14)
        person.on_skin(k, h, 'leiste%d' % i, 'kante', y * 0.17 * t, neck - 0.10 + 0.05 * t, 0.009, 0.042)
        person.on_skin(k, h, 'bogen%d' % i, 'kante', y * 0.17 * t, neck - 0.30 + 0.06 * t ** 2, 0.008, 0.042)
    for i in range(2):
        ash.plate(k, 'waist', 'platte', [(0.05 - 0.07 * i, 0.186 + 0.006 * i, 0.190 + 0.006 * i), (-0.03 - 0.07 * i, 0.194 + 0.006 * i, 0.198 + 0.006 * i)], line='bauch%d' % i, trim='kante', trim_rows=(1,), trim_r=0.007)
    ash.drape(k, 'schurz', 'tuch', ash.around(k, 'hips', 0.185, 0.205, 0.05, 0.0, arc=(-178, 178)), 0.62, st, rows=14, cols=40, rag=0.10, sway=0.02, tone=ash.folds(13, 0.0), out=0.03, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.080), 0.192, 0.026, line='guertel')
    zirael.sun(k, 'hips', 'kante', 0.215, 0.050)
    for s, y in (('l', 1), ('r', -1)):
        for i in range(3):
            ash.plate(k, 'thigh_' + s, 'platte', [(-0.08 - 0.065 * i, 0.128 - 0.004 * i, 0.118 - 0.004 * i), (0.0 - 0.065 * i, 0.120 - 0.004 * i, 0.110 - 0.004 * i)], loc=(0.012, y * 0.012, 0), arc=(-120, 120), line='tassette%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.007)
        k.ball('arm_' + s, 'platte', (0, y * 0.030, 0.050), 0.142, scale=(1.05, 1, 0.80), rot=(y * -16, 0, 0), line='schulter' + s)
        ash.plate(k, 'arm_' + s, 'platte', [(-0.050, 0.162, 0.158), (0.030, 0.148, 0.142)], loc=(0, y * 0.030, 0), rot=(y * -16, 0, 0), line='rand' + s, trim='kante', trim_rows=(0, 1), trim_r=0.011)
        ash.plate(k, 'arm_' + s, 'platte', [(-0.160, 0.092, 0.090), (-0.050, 0.098, 0.096)], line='oberarm' + s, trim='kante', trim_rows=(0,), trim_r=0.007)
        ash.plate(k, 'fore_' + s, 'platte', [(0.03, 0.080, 0.078), (-0.08, 0.074, 0.072), (-0.25, 0.056, 0.054)], line='schiene' + s, trim='kante', trim_r=0.008)
        ash.plate(k, 'shin_' + s, 'platte', [(0.04, 0.092, 0.088), (-0.10, 0.092, 0.086), (-0.32, 0.070, 0.068)], line='beinschiene' + s, trim='kante', trim_r=0.008)
        k.ball('shin_' + s, 'kante', (0.055, 0, 0.03), 0.068, scale=(0.7, 1, 1.05), line='knie' + s)
        k.ball('foot_' + s, 'platte', (0.080, 0, -0.026), 0.114, scale=(1.45, 0.68, 0.62), line='schuh' + s)
        # Lichtrunen
        person.glyphs(k, 'arm_' + s, 'licht', (0, y * 0.030, 0.050), (0.156, 0.150, 0.120), [(-78, 14), (-38, 14), (0, 14)], r=0.0075, size=24)
        person.glyphs(k, 'shin_' + s, 'licht', (0, 0, -0.14), (0.100, 0.096, 0.200), [(-38, 8)], r=0.0065, size=30)
    person.runes(k, h, 'licht', [(-0.115, neck - 0.17), (-0.04, neck - 0.18), (0.04, neck - 0.18), (0.115, neck - 0.17), (0.0, neck - 0.38)], size=0.062, r=0.0065, off=0.046)
    person.hands(k, h, 'platte')
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'klinge', 'kante', 'leder', long=1.02, wide=0.036, hilt=0.26, guard=0.13, waist=0.6)
    for i in range(4 if foe else 3):
        person.bolt(k, 'schwert', [((-1) ** j * 0.007, -0.020, 0.18 + 0.19 * i + 0.032 * j) for j in range(5)], r=0.006, mat='licht')
    if foe:
        rng = np.random.default_rng(4)
        for i in range(7):  # Licht bricht aus den Fugen
            y = -0.20 + 0.066 * i
            person.arc(k, 'chest', (-0.02, y, 0.34), (-0.12 + 0.10 * rng.normal(), y * 2.0, 0.62 + 0.10 * rng.random()), rng, r=0.0075, mat='licht', wild=0.025)
        r, l = person.hold(k, 'schwert', (0.46, -0.18, 1.12), 62.0, left=0.19)
        h.pose(P(person.STAND, hr=r, hl=l, twist=-20, waist=8.0, fr=(-0.34, 0, 0), fl=(0.32, 0, 0), z=-0.15, neck=-4.0, head=-6.0))
    else:
        r, l = person.hold(k, 'schwert', (0.42, -0.04, 1.00), 0.0, left=0.17)
        h.pose(P(person.STAND, hr=r, hl=l, twist=0, fr=(-0.08, 0, 0), fl=(0.12, 0, 0), z=-0.01, waist=0, chest=0, neck=0.0, head=-3.0, turn=-4.0))
