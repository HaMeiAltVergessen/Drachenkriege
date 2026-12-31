"""Egon Lund als Streiter der Menschen nach dem gemalten Portraet: weissgoldene Platten voller Lichtrunen und Ranken, leere weisse Augen, steht wie die
Statue eines Heiligen. Boss 'pakt': Ascharams Licht bricht aus Ruestung und Klinge, zum Sprung bereit. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import gear
import grasp
import person
import surface
import zirael
from person import P

FILES = {'units/heroes/zir_bladesinger': 'held', 'units/enemies/zir_boss_egon': 'pakt'}


def PAINT(variant):
    return surface.brush(glow=('rune', 'blitz', 'glut'), halo=0.95 if variant == 'pakt' else 0.40, fine=('ranke',), quiet=('ranke',))


def hem(u, t):
    """Goldborte am Saum."""
    return (np.abs(t - 0.93) < 0.014) | (np.abs(t - 0.88 - 0.018 * np.sin(u * 95)) < 0.009)


def build(k, variant):
    foe = variant == 'pakt'
    h = person.make(k, size=1.0, skin='#d2b39f', shade='#6f5046', light='#f2dfd0')
    surface.studio(k, key=4.8, sky='#a6abb6')
    surface.cloth(k, 'stoff', '#3d3731', '#141110', '#665d52', soil=0)
    surface.cloth(k, 'tuch', '#cdc2ab', '#6a5e4c', '#f4eddd', second='#b8862e', soil=0.5)
    surface.leather(k, 'leder', '#4e3524', '#190f09', '#83603d')
    surface.steel(k, 'platte', '#cdbd92', '#6b5530', '#fff6da', dents=0.35, scale=7, amount=0.55)
    surface.steel(k, 'kante', '#dcb65e', '#6b4a1c', '#fff0b8', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#cfcdc6', '#6a6250', '#ffffff', dents=0.12, amount=0.3)
    surface.locks(k, 'haar', '#7a5f42', '#2b1e14', '#c4a679')
    k.glow('licht', '#ffe9a0', 2.4 if foe else 1.5)
    k.glow('blick', '#ffffff', 2.2 if foe else 1.6)
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h)
    person.gaze(k, h, 'blick', 0.72)
    gear.mane(k, h, 'haar', sides=0.27, back=0.27, cap=0.12, swept=0.75)
    person.coat(k, h, 'stoff', 'stoff', None)
    gear.boots(k, h, 'platte', 'leder', top=0.86)
    ash.drape(k, 'umhang', 'tuch', ash.around(k, 'chest', 0.190, 0.270, 0.26, -0.02, arc=(85, 275)), 1.20, st, rows=44, cols=70, rag=0.30 if foe else 0.07, sway=0.06,
              tone=ash.folds(11, 0.98, hem), out=-0.34 if foe else -0.14, seed=8)
    # Harnisch, Halsberge, Schossplatten ueber weissem Tuch
    person.cuirass(k, h, 'brust', 'platte', hips + 0.17, neck - 0.015)
    ash.plate(k, 'neck', 'platte', [(0.075, 0.108, 0.108), (0.010, 0.112, 0.118), (-0.045, 0.150, 0.175)], loc=(0.012, 0, 0), arc=(20, 340), line='halsberge', trim='kante', trim_rows=(0,), trim_r=0.009)
    front = gear.Front(h, 0.046)
    for i, y in enumerate((-1, 1)):
        t = np.linspace(0, 1, 9)
        front.line(k, 'borte', 'kante', np.stack([y * 0.19 * t, neck - 0.10 + 0.05 * t], 1), 0.0085, tip=1.0)
        front.line(k, 'borte', 'kante', np.stack([y * 0.17 * t, neck - 0.315 + 0.06 * t ** 2], 1), 0.0080, tip=1.0)
        for j in range(2):
            front.line(k, 'borte', 'kante', np.stack([y * 0.15 * t, hips + 0.300 - 0.065 * j + 0.02 * t ** 2], 1), 0.0060, tip=1.0)
        front.vine(k, 'kante', (y * 0.055, neck - 0.225), 0.052, y)
        front.vine(k, 'kante', (y * 0.155, neck - 0.220), 0.040, -y)
    front.off = 0.049
    front.runes(k, 'licht', [(-0.115, neck - 0.165), (-0.04, neck - 0.170), (0.04, neck - 0.170), (0.115, neck - 0.165)], size=0.060, r=0.0066)
    ash.drape(k, 'schurz', 'tuch', ash.around(k, 'hips', 0.185, 0.205, 0.05, 0.0, arc=(-178, 178)), 0.62, st, rows=60, cols=110, rag=0.07, sway=0.025, tone=ash.folds(15, 0.98, hem), out=0.03, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.080), 0.194, 0.026, line='guertel')
    zirael.sun(k, 'hips', 'kante', 0.220, 0.050)
    for s, y in (('l', 1), ('r', -1)):
        for i in range(3):
            ash.plate(k, 'thigh_' + s, 'platte', [(-0.08 - 0.065 * i, 0.128 - 0.004 * i, 0.118 - 0.004 * i), (0.0 - 0.065 * i, 0.120 - 0.004 * i, 0.110 - 0.004 * i)], loc=(0.012, y * 0.012, 0), arc=(-120, 120), line='tassette%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.007)
        at, tilt = (0, y * 0.030, 0), (y * -16, 0, 0)
        k.ball('arm_' + s, 'platte', (0, y * 0.030, 0.050), 0.142, scale=(1.05, 1, 0.80), rot=tilt, line='schulter' + s)
        ash.plate(k, 'arm_' + s, 'platte', [(-0.050, 0.162, 0.158), (0.030, 0.148, 0.142)], loc=at, rot=tilt, line='rand' + s, trim='kante', trim_rows=(0, 1), trim_r=0.011)
        gear.rivets(k, 'arm_' + s, 'kante', -0.012, 0.160, 0.155, range(-150, 180, 30), 0.0085, at, tilt)
        for i in range(2):
            r = 0.104 - 0.006 * i
            ash.plate(k, 'arm_' + s, 'platte', [(-0.120 - 0.055 * i, r, r), (-0.055 - 0.055 * i, r - 0.012, r - 0.012)], line='oberarm%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.006)
        k.ball('fore_' + s, 'platte', (-0.030, 0, 0.0), 0.075, scale=(1, 1, 0.9), line='ellbogen' + s)
        ash.plate(k, 'fore_' + s, 'platte', [(-0.02, 0.080, 0.078), (-0.10, 0.074, 0.072), (-0.24, 0.056, 0.054)], line='schiene' + s, trim='kante', trim_r=0.008)
        ash.plate(k, 'shin_' + s, 'platte', [(0.04, 0.092, 0.088), (-0.10, 0.092, 0.086), (-0.32, 0.070, 0.068)], line='beinschiene' + s, trim='kante', trim_r=0.008, beak=0.10)
        k.ball('shin_' + s, 'kante', (0.055, 0, 0.03), 0.068, scale=(0.7, 1, 1.05), line='knie' + s)
        person.glyphs(k, 'arm_' + s, 'licht', (0, y * 0.030, 0.050), (0.156, 0.150, 0.120), [(-78, 20), (-38, 20), (0, 20)], r=0.0070, size=24)
        person.glyphs(k, 'shin_' + s, 'licht', (0, 0, -0.14), (0.106, 0.098, 0.200), [(-38, 8)], r=0.0065, size=30)
    person.hands(k, h, 'platte')
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'klinge', 'kante', 'leder', long=1.02 if foe else 0.86, wide=0.038, hilt=0.30, guard=0.13, waist=0.6)
    for i in range(8):
        k.ring('schwert', 'leder', (0, 0, -0.005 - 0.032 * i), 0.0190, 0.0050, rot=(0, 16, 0), line='heft')
    for i in range(4 if foe else 3):
        person.bolt(k, 'schwert', [((-1) ** j * 0.009, -0.020, 0.18 + 0.19 * i + 0.032 * j) for j in range(5)], r=0.006, mat='licht')
    if foe:
        rng = np.random.default_rng(4)
        for i in range(7):  # Licht bricht aus den Fugen
            y = -0.20 + 0.066 * i
            person.arc(k, 'chest', (-0.02, y, 0.34), (-0.12 + 0.10 * rng.normal(), y * 2.0, 0.62 + 0.10 * rng.random()), rng, r=0.0075, mat='licht', wild=0.025)
        person.hold(k, 'schwert', (0.40, -0.06, 1.10), 62.0)
        h.pose(P(person.STAND, twist=-20, waist=3.0, fr=(-0.34, 0, 0), fl=(0.32, 0, 0), z=-0.15, neck=-4.0, head=-6.0))
        grasp.both(h, 'schwert', -0.055, -0.165)
    else:
        person.hold(k, 'schwert', (0.40, -0.03, 1.10), 0.0)
        h.pose(P(person.STAND, twist=0, fr=(-0.08, 0, 0), fl=(0.12, 0, 0), z=-0.01, waist=0, chest=0, neck=0.0, head=-3.0, turn=-4.0))
        grasp.both(h, 'schwert', -0.055, -0.165, elbow_r=(-0.5, -0.9, -0.2), elbow_l=(-0.5, 0.9, -0.2))
