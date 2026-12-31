"""Armbrustschuetze Ziraels: Eisenhut, gestepptes Wams mit Sonne, Purpurgugel, schwere Armbrust, Setzschild auf dem Ruecken."""

import numpy as np

import ash
import clan
import gear
import grasp
import hero
import person
import soldier
import surface
import void
import zirael
from kessa import crossbow
from person import P

FILES = {'units/enemies/zir_crossbow': 0}
SETUP = dict(ppm=205.0)
PORTRAIT = (0.05, 0.0, 1.55, 0.64)
PAINT = surface.brush(fine=('strahl', 'sonnenring', 'niete', 'sehne', 'bolzen', 'stepp'), quiet=('strahl', 'sonnenring', 'niete', 'stepp'))


def build(k, variant):
    h = person.make(k, size=0.96, skin='#b98563', shade='#5a3829', light='#dfb18e')
    soldier.mats(k)
    surface.cloth(k, 'wams_z', '#c4b590', '#5f5138', '#ece2c6', soil=0.4, crease=0.5, worn=0.4)
    surface.steel(k, 'kante', '#a4a8ac', '#403a37', '#ffffff', dents=0.2, scale=12)
    k.soft('sehne', '#c9b98f', '#6d5f42')
    k.soft('naht', '#7d6c4a', '#3b301e')
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='auge')
    gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0055), 0.012, r=0.0032, back=-0.45, down=1.0, wave=0.004), 6)
    # Eisenhut mit breiter Krempe
    e = clan.eye_at(h)
    k.joint('helm', 'head', (e[0] - 0.108 * s, 0, e[2] + 0.080 * s))
    k.rot('helm', -17)
    rows = [(-0.032, 0.206, 0.210), (-0.014, 0.180, 0.180), (0.002, 0.146, 0.140), (0.045, 0.138, 0.132), (0.092, 0.112, 0.107), (0.122, 0.062, 0.060), (0.132, 0.004, 0.004)]
    ash.plate(k, 'helm', 'stahl', [(z * s, x * s, y * s) for z, x, y in rows], line='helm', trim='gold', trim_rows=(0,), trim_r=0.007)
    k.ring('helm', 'gold', (0, 0, 0.008 * s), 0.146 * s, 0.009, line='helmreif')
    void.rod(k, 'helm', 'stahl', (0.13 * s, 0, 0.04 * s), (0, 0, 0.140 * s), 0.009, line='grat')
    gear.rivets(k, 'helm', 'gold', -0.019 * s, 0.192 * s, 0.194 * s, range(-170, 180, 40), 0.008, line='niete')
    person.coat(k, h, 'wams_z', 'hose', None)
    gear.boots(k, h, 'leder', 'sohle', top=0.86, cuff='leder', straps='sohle')
    person.hands(k, h, 'leder')
    person.cuirass(k, h, 'waffenrock', 'wams_z', hips - 0.02, neck - 0.02, push=0.036)
    front = gear.Front(h, 0.040)
    for y in np.linspace(-0.17, 0.17, 9):  # Steppnaehte
        front.line(k, 'stepp', 'naht', [(y * s, neck - 0.06 * s), (y * 1.02 * s, hips + 0.08 * s)], 0.0042, tip=1.0, steps=30)
    front.off = 0.046
    front.sun(k, 'gold', (0.0, neck - 0.235 * s), 0.080 * s, thick=0.0075)
    front.off = 0.058
    front.line(k, 'gurt', 'leder', [(-0.150 * s, neck - 0.05 * s), (-0.02 * s, neck - 0.33 * s), (0.10 * s, hips + 0.10 * s)], 0.020, flat=0.32, tip=1.0, steps=40)
    ash.drape(k, 'schurz', 'wams_z', ash.around(k, 'hips', 0.190 * s, 0.210 * s, 0.05, 0.0, arc=(-178, 178)), 0.34 * s, st, rows=30, cols=90, rag=0.04, sway=0.02, tone=ash.folds(17, 0.99, lambda u, q: np.abs(q - 0.90) < 0.05), out=0.07, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.085), 0.188 * s, 0.025, line='guertel')
    k.box('hips', 'gold', (0.217 * s, 0, 0.085), (0.016, 0.064, 0.060), bevel=0.006, line='schnalle')
    # Gugel: Kragen in Purpur
    ash.hood(k, 'neck', 'purpur', [(0.062, 0.088, 0.086), (0.030, 0.118, 0.116), (-0.005, 0.108, 0.110)], line='gugel', folds=9, lumpy=0.12, seed=3)
    ash.drape(k, 'gugelkragen', 'purpur', ash.around(k, 'chest', 0.130 * s, 0.165 * s, 0.300, 0.0, arc=(-179, 179)), 0.20, st, rows=14, cols=80, rag=0.10, sway=0.02, tone=ash.folds(15, 0.98), out=0.32, seed=7)
    for side, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'fore_' + side, 'leder', [(-0.05, 0.090 * s, 0.088 * s), (-0.23 * s, 0.068 * s, 0.066 * s)], line='schiene' + side, trim='sohle', trim_r=0.007)
        ash.plate(k, 'arm_' + side, 'stahl', [(-0.085, 0.120 * s, 0.118 * s), (0.0, 0.126 * s, 0.124 * s), (0.065, 0.084 * s, 0.084 * s), (0.085, 0.004, 0.004)], loc=(0, y * 0.016, 0), rot=(y * -14, 0, 0), line='schulter' + side, trim='gold', trim_rows=(0,), trim_r=0.008)
        k.ball('shin_' + side, 'leder', (0.050, 0, 0.022), 0.062 * s, scale=(0.7, 1, 1.05), line='knie' + side)
    # Setzschild auf dem Ruecken, Koecher an der Huefte
    k.joint('pavese', 'chest', (-0.255, 0.0, 0.02))
    k.rot('pavese', 6, twist=180)
    ash.plate(k, 'pavese', 'purpur', [(-0.42, 0.50, 0.50), (0.0, 0.51, 0.51), (0.36, 0.50, 0.50)], arc=(-31, 31), thick=0.026, loc=(-0.47, 0, 0), line='pavese', trim='gold', trim_r=0.015)
    zirael.sun(k, 'pavese', 'gold', 0.050, 0.140)
    k.box('hips', 'sohle', (0.02, -0.225, 0.0), (0.110, 0.070, 0.22), rot=(8, -8, 0), bevel=0.014, line='koecher')
    for i in range(5):
        void.rod(k, 'hips', 'holz', (-0.02 + 0.022 * i, -0.215, 0.09), (-0.035 + 0.022 * i, -0.205, 0.18), 0.0065, line='bolzen_k')
        k.box('hips', 'purpur', (-0.034 + 0.022 * i, -0.206, 0.175), (0.016, 0.006, 0.040), bevel=0, line='bolzenfeder')
    k.joint('armbrust', 'root', (0, 0, 1))
    crossbow(k, 'armbrust')
    k.joints['armbrust'].location = (0.27, -0.17, 1.26)
    k.rot('armbrust', 82, twist=-4)
    h.pose(P(person.STAND, twist=-24, tilt=1, waist=3, chest=3, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.07, turn=16, neck=4, head=0))
    grasp.hold(h, 'r', 'armbrust', -0.10, elbow=(-0.4, -0.9, -0.2))
    grasp.hold(h, 'l', 'armbrust', 0.33, elbow=(0.0, 0.8, -0.7), x=0.012)
