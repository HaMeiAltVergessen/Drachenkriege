"""Feldheiler: Menschen in Ziraels Farben, kein Gewand des Lichts. Heller Waffenrock, breite Purpurschaerpe, Tasche mit Binden, Laterne mit warmem Licht."""
import math

import numpy as np

import ash
import corpse
import gear
import grasp
import person
import soldier
import surface
import void
from person import P

FILES = {'units/enemies/zir_field_healer': 0}
SETUP = dict(ppm=212.0)
PORTRAIT = (0.05, 0.0, 1.50, 0.60)
PAINT = surface.brush(glow=('flamme', 'schein'), halo=0.75, fine=('strahl', 'sonnenring', 'naht', 'laterne'), quiet=('strahl', 'sonnenring', 'naht'))


def lantern(k, joint):
    """Laterne; Buegel bei z 0, sie haengt darunter."""
    k.ring(joint, 'gold', (0, 0, -0.050), 0.050, 0.007, rot=(90, 0, 0), line='buegel')
    k.cyl(joint, 'gold', (0, 0, -0.120), 0.070, 0.050, r2=0.020, verts=8, line='laterne_d')
    k.cyl(joint, 'gold', (0, 0, -0.300), 0.072, 0.022, verts=8, line='laterne_b')
    for i in range(8):
        a = 2 * math.pi * i / 8
        void.rod(k, joint, 'gold', (0.062 * math.cos(a), 0.062 * math.sin(a), -0.295), (0.062 * math.cos(a), 0.062 * math.sin(a), -0.140), 0.0060, line='laterne%d' % i)
    k.ball(joint, 'schein', (0, 0, -0.222), 0.046, scale=(0.8, 0.8, 1.35), line='schein')


def build(k, variant):
    h = person.make(k, size=0.93, skin='#cf9b7c', shade='#6f4334', light='#f2c9ab', kind=person.Woman)
    soldier.mats(k)
    surface.locks(k, 'haar', '#7d5631', '#321d0e', '#ba8a55')
    surface.cloth(k, 'binde', '#d9cfb8', '#80735a', '#fbf5e4', soil=0.15)
    surface.cloth(k, 'schuerze', '#dcd0b6', '#7c6d52', '#faf3df', second='#8c2f2a', soil=0.45, crease=0.3)
    k.soft('faden', '#7d6c4a', '#3b301e')
    k.glow('schein', '#ff9d3c', 1.5)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'offen')
    person.face(k, h, iris='auge', keep=b.of['hand_l'] + b.of['hand_r'] > 0.45)
    gear.mane(k, h, 'haar', sides=0.16, back=0.10, cap=0.11, loose=20, swept=0.9)
    gear.braid(k, 'haar', corpse.on(k, 'head', (-0.10 * s, -0.050 * s, 0.05 * s)), st, 0.44, r=0.034, ring='gold', seed=5)
    person.coat(k, h, 'rock', 'hose', None)
    gear.boots(k, h, 'leder', 'sohle', top=0.80, cuff='leder', straps='sohle')
    person.cuirass(k, h, 'waffenrock', 'rock', hips - 0.02, neck - 0.02, push=0.034)
    stripe = lambda u, q: (np.abs(q - 0.93) < 0.030)
    ash.drape(k, 'schurz', 'rock', ash.around(k, 'hips', 0.186 * s, 0.208 * s, 0.05, 0.0, arc=(-178, 178)), 0.70 * s, st, rows=44, cols=100, rag=0.05, sway=0.03, tone=ash.folds(15, 0.99, stripe), out=0.10, seed=3)
    # Schuerze mit alten Blutflecken
    spots = ((0.30, 0.55, 0.10), (0.55, 0.72, 0.13), (0.70, 0.40, 0.08), (0.22, 0.85, 0.07), (0.48, 0.30, 0.05))
    stain = lambda u, q: np.max([np.hypot(u - a, (q - c) * 0.9) < r * (1 + 0.35 * np.sin(9 * np.arctan2(q - c, u - a) + 7 * a)) for a, c, r in spots], 0) * 0.85
    ash.drape(k, 'schuerze', 'schuerze', ash.around(k, 'hips', 0.208 * s, 0.226 * s, 0.06, 0.0, arc=(-52, 40)), 0.50 * s, st, rows=60, cols=60, rag=0.05, sway=0.03, tone=ash.folds(7, 0.99, stain), out=0.12, seed=6)
    front = gear.Front(h, 0.044)
    front.sun(k, 'gold', (0.045 * s, neck - 0.180 * s), 0.052 * s, thick=0.0060)
    front.off = 0.054
    front.line(k, 'gurt', 'leder', [(0.150 * s, neck - 0.05 * s), (0.02 * s, neck - 0.29 * s), (-0.125 * s, hips + 0.08 * s)], 0.018, flat=0.34, tip=1.0, steps=40)
    ash.plate(k, 'hips', 'purpur', [(0.030, 0.212 * s, 0.228 * s), (0.085, 0.200 * s, 0.216 * s), (0.145, 0.190 * s, 0.206 * s)], loc=(0.004, 0, 0), line='schaerpe', trim='purpur', trim_r=0.010)
    ash.drape(k, 'schaerpenende', 'purpur', ash.around(k, 'hips', 0.215 * s, 0.232 * s, 0.07, 0.0, arc=(44, 74)), 0.52 * s, st, rows=30, cols=16, rag=0.22, sway=0.05, tone=ash.folds(5, 0.98, lambda u, q: np.abs(q - 0.90) < 0.04), out=0.05, seed=9)
    # Kurzer Umhang
    ash.drape(k, 'gugel', 'purpur', ash.around(k, 'chest', 0.135 * s, 0.175 * s, 0.290, 0.0, arc=(-179, 179)), 0.19, st, rows=18, cols=90, rag=0.06, sway=0.02, tone=ash.folds(15, 0.98, lambda u, q: np.abs(q - 0.86) < 0.05), out=0.24, seed=7)
    ash.hood(k, 'neck', 'purpur', [(0.055, 0.088, 0.086), (0.025, 0.112, 0.112), (-0.005, 0.104, 0.108)], line='kragen', folds=9, lumpy=0.12, seed=3)
    # Tasche mit Binden und Flaeschchen
    k.joint('tasche', 'hips', (0.05, -0.255 * s, -0.030))
    k.rot('tasche', 0, roll=-4, twist=-80)
    k.box('tasche', 'leder', (0, 0, 0), (0.090, 0.200, 0.165), bevel=0.020, line='tasche')
    k.box('tasche', 'sohle', (0.036, 0, 0.040), (0.040, 0.210, 0.090), bevel=0.012, line='klappe')
    k.box('tasche', 'gold', (0.060, 0, 0.0), (0.012, 0.030, 0.040), bevel=0.004, line='schnalle_t')
    for i, y in enumerate((-0.055, 0.010)):
        k.cyl('tasche', 'binde', (0.0, y, 0.105), 0.034, 0.055, line='binde%d' % i)
        k.ring('tasche', 'faden', (0.0, y, 0.132), 0.018, 0.003, line='naht')
    k.soft('glas', '#2f6b4a', '#0d2418', light='#7fc79b', rough=0.12, spec=0.9)
    k.cyl('tasche', 'glas', (0.0, 0.070, 0.105), 0.020, 0.060, line='flasche')
    k.ball('tasche', 'holz', (0.0, 0.070, 0.142), 0.014, line='korken')
    for side, y in (('l', 1), ('r', -1)):  # Binden um die Unterarme
        for i in range(5):
            k.ring('fore_' + side, 'binde', (0, 0, (-0.075 - 0.030 * i) * s), (0.063 - 0.0035 * i) * s, 0.015, rot=(8 * (-1) ** i, 6, 0), line='wickel%d%s' % (i % 2, side))
    soldier.armband(k, 'l', r=0.080 * s)
    # Laterne an kurzem Stab
    k.joint('stab', 'root', (0, 0, 1))
    void.rod(k, 'stab', 'holz', (0, 0, -0.96), (0, 0, 0.62), 0.0170, line='stab')
    ash.wulst(k, 'stab', 'gold', [(0, 0, 0.60), (0.03, 0, 0.70), (0.13, 0, 0.72), (0.18, 0, 0.64), (0.17, 0, 0.60)], 0.0115, line='haken')
    k.joints['stab'].location = (0.26, -0.46, 1.00)
    k.rot('stab', 3, roll=3, twist=-75)
    h.pose(P(person.STAND, twist=-6, waist=2, chest=2, fr=(-0.14, 0, 0), fl=(0.18, 0, 0), z=-0.035, neck=1, head=-3, turn=4))
    grasp.hold(h, 'r', 'stab', 0.10, elbow=(-0.6, -0.8, -0.1))
    grasp.turn(h, 'l', (0.44, 0.30, 1.10), (0.90, -0.10, 0.12), (0.0, -0.15, 1.0), elbow=(-0.4, 0.7, -0.3))
    k.joint('laterne', 'root', (0, 0, 1))
    grasp.set_at(k, 'laterne', _point(k, 'stab', (0.170, 0, 0.605)))
    lantern(k, 'laterne')
    gear.glow_lamp(k, 'laterne', (0.02, -0.10, -0.22), '#ffbf6a', 9.0)


def _point(k, joint, at):
    from mathutils import Vector
    k.scene.view_layers[0].update()
    return np.array(k.joints[joint].matrix_world @ Vector(at))
