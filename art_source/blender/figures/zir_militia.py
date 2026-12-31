"""Landwehr in drei Gestalten (zir_militia, _b, _c): Dorfleute mit dem, was in der Scheune hing. Nur das Purpurband macht sie zu Soldaten.
gabel = junger Mann mit Mistgabel, sense = aelterer mit gerade geschmiedeter Sense, knueppel = Frau mit Nagelkeule und Bretterschild."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import hero
import person
import soldier
import surface
import void
from person import P

FILES = {'units/enemies/zir_militia': 'gabel', 'units/enemies/zir_militia_b': 'sense', 'units/enemies/zir_militia_c': 'knueppel'}
NO_FACE = ('units/enemies/zir_militia_b', 'units/enemies/zir_militia_c')
SETUP = dict(ppm=212.0)
PORTRAIT = (0.04, 0.0, 1.52, 0.62)
PAINT = surface.brush(fine=('naht', 'niete', 'stroh', 'fuge', 'zinke'), quiet=('naht', 'niete', 'stroh', 'fuge'))
LOOK = dict(gabel=dict(size=0.93, skin=('#cf9b78', '#70432f', '#f0c8a4'), hair=('#8a6236', '#3a2512', '#c99a5c'), tunic=('#9a8a68', '#453823', '#cdbd95'), vest=('#5b4128', '#1d1209', '#8f6a42')),
            sense=dict(size=0.96, skin=('#b98664', '#57382a', '#dcae8b'), hair=('#8d8880', '#3b3733', '#d6d0c6'), tunic=('#6f6a5a', '#2c2920', '#a29c86'), vest=('#4b4034', '#181310', '#7a6a56')),
            knueppel=dict(size=0.91, skin=('#c79274', '#6a4030', '#eabf9f'), hair=('#6a3f22', '#28140a', '#a86e40'), tunic=('#a5784c', '#4a301b', '#d6a877'), vest=('#6b5a44', '#28201a', '#9d8867')))


def _below(b, z):
    """Haaransatz nur unter dem Kopftuch."""
    r = b.roots(b.scalp, 0.0095)
    return r[r[:, 2] < b.head_of('head')[2] + z]


def straw_hat(k, h):
    """Strohhut mit breiter Krempe."""
    s, e = h.body.size, clan.eye_at(h)
    k.joint('hut', 'head', (e[0] - 0.112 * s, 0, e[2] + 0.098 * s))
    k.rot('hut', -24)
    rows = [(-0.022, 0.238, 0.246), (-0.004, 0.200, 0.204), (0.006, 0.150, 0.146), (0.070, 0.138, 0.134), (0.115, 0.110, 0.106), (0.128, 0.004, 0.004)]
    ash.plate(k, 'hut', 'stroh', [(z * s, x * s, y * s) for z, x, y in rows], line='hut', thick=0.012)
    for i, r in enumerate((0.240, 0.222, 0.204, 0.186, 0.168)):  # Flechtringe
        k.ring('hut', 'stroh', (0, 0, (-0.018 + 0.0050 * i) * s), r * s, 0.0068, line='stroh%d' % (i % 2))
    k.ring('hut', 'purpur', (0, 0, 0.022 * s), 0.146 * s, 0.016, line='hutband')


def fork(k):
    k.joint('waffe', 'root', (0, 0, 1))
    void.rod(k, 'waffe', 'holz', (0, 0, -0.92), (0, 0, 0.66), 0.0175, line='schaft')
    k.cyl('waffe', 'stahl', (0, 0, 0.66), 0.024, 0.13, line='tuelle')
    for y in (-1, 0, 1):
        pts = [(0, 0.0, 0.70), (0.0, y * 0.125, 0.76), (0.022, y * 0.135, 0.92), (0.0, y * 0.125, 1.14)] if y else [(0, 0, 0.70), (0.022, 0, 0.90), (0.0, 0, 1.16)]
        for a, b in zip(pts, pts[1:]):
            void.rod(k, 'waffe', 'stahl', a, b, 0.0125, 0.0125 if b is not pts[-1] else 0.002, line='zinke%d' % y)


def scythe(k):
    """Kriegssense: das Blatt steht gerade in Richtung des Schafts."""
    k.joint('waffe', 'root', (0, 0, 1))
    void.rod(k, 'waffe', 'holz', (0, 0, -0.95), (0, 0, 0.62), 0.0180, line='schaft')
    q = np.linspace(0, 1, 18)
    ash.blade(k, 'waffe', 'klinge', np.stack([0.02 + 0.10 * np.sin(1.7 * q) - 0.02 * q, 0.50 + 0.72 * q], 1), np.stack([0 * q + 0.018, np.interp(q, [0, 0.1, 0.75, 1], [0.03, 0.068, 0.050, 0.002])], 1), thick=0.013, notch=0.25)
    for z in (0.50, 0.57):
        k.ring('waffe', 'stahl', (0.006, 0, z), 0.026, 0.009, line='band')


def club(k):
    k.joint('waffe', 'root', (0, 0, 1))
    void.rod(k, 'waffe', 'holz', (0, 0, -0.14), (0, 0, 0.26), 0.020, 0.030, line='schaft', verts=9)
    void.rod(k, 'waffe', 'holz', (0, 0, 0.24), (0, 0, 0.54), 0.034, 0.060, line='keule', verts=9)
    k.ball('waffe', 'holz', (0, 0, 0.55), 0.062, scale=(1, 1, 0.6), line='keule')
    rng = np.random.default_rng(4)
    for i in range(14):
        a, z = 2.4 * i, rng.uniform(0.33, 0.55)
        r = np.interp(z, [0.24, 0.54], [0.032, 0.058])
        void.rod(k, 'waffe', 'stahl', (r * math.cos(a), r * math.sin(a), z), ((r + 0.045) * math.cos(a), (r + 0.045) * math.sin(a), z + 0.012), 0.0075, 0.002, line='niete')


def board(k):
    """Schild aus Scheunenbrettern."""
    k.joint('schild', 'root', (0, 0, 1))
    for i, (low, high) in enumerate(((-0.27, 0.29), (-0.33, 0.33), (-0.31, 0.36), (-0.28, 0.30))):
        k.box('schild', 'brett', (0.004 * (i % 2), -0.21 + 0.14 * i, (low + high) / 2), (0.030, 0.132, high - low), bevel=0.006, line='brett%d' % i)
    for z in (-0.17, 0.17):
        k.box('schild', 'brett2', (0.026, 0, z), (0.024, 0.55, 0.070), rot=(3 if z > 0 else -2, 0, 0), bevel=0.006, line='leiste%d' % (z > 0))
        for i in range(4):
            k.ball('schild', 'stahl', (0.042, -0.21 + 0.14 * i, z), 0.0125, line='niete')
    soldier.grip(k, 'schild', (-0.075, 0, 0))


def build(k, variant):
    p = LOOK[variant]
    woman = variant == 'knueppel'
    h = person.make(k, size=p['size'], skin=p['skin'][0], shade=p['skin'][1], light=p['skin'][2], kind=person.Woman if woman else person.Person)
    soldier.mats(k)
    surface.locks(k, 'haar', *p['hair'])
    surface.cloth(k, 'kittel', *p['tunic'], soil=0.7, worn=0.8)
    surface.leather(k, 'weste', *p['vest'])
    surface.wood(k, 'brett', '#7f5c38', '#2b1a0c', '#b88f5e', grain=(1, 1, 0.07))
    surface.wood(k, 'brett2', '#5f4327', '#20130a', '#94703f', grain=(1, 0.07, 1))
    k.soft('stroh', '#a98444', '#4e3819', light='#d3b270', rough=0.9, bump=(40, 0.6))
    k.soft('faden', '#c2a878', '#5c4a2e')
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    keep = b.of['hand_l'] + b.of['hand_r'] > 0.45
    if variant == 'sense':  # hochgekrempelte Aermel
        keep |= b.of['fore_l'] + b.of['fore_r'] > 0.5
    person.face(k, h, iris='auge', keep=keep)
    if variant == 'gabel':
        gear.mane(k, h, 'haar', sides=0.10, back=0.12, cap=0.10, loose=14)
        straw_hat(k, h)
    elif variant == 'sense':
        gear.mane(k, h, 'haar', sides=0.13, back=0.17, cap=0.09, loose=22, swept=0.9)
        gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0080), 0.085, r=0.0060, back=-0.22, down=1.0, wave=0.008), 6)
        ash.plate(k, 'head', 'purpur', [(clan.eye_at(h)[2] + z * s, r * s, r * 0.90 * s) for z, r in ((0.040, 0.128), (0.066, 0.128), (0.086, 0.123))], loc=(clan.eye_at(h)[0] - 0.093 * s, 0, 0), line='stirnband')
    else:
        gear.tint(person.crop(k, 'haar', b, _below(b, clan.eye_at(h)[2] + 0.050 * s), 0.12, 0.0085, 0.9, 0.35), 1)
        gear.braid(k, 'haar', corpse.on(k, 'head', (-0.10 * s, -0.045 * s, 0.03 * s)), st, 0.34, r=0.030, seed=5)
        ash.hood(k, 'head', 'purpur', [((clan.eye_at(h)[2] + z) * s, x * s, y * s) for z, x, y in ((0.072, 0.128, 0.114), (0.105, 0.120, 0.106), (0.140, 0.088, 0.078), (0.158, 0.004, 0.004))], arc=(-180, 180), line='kopftuch', folds=6, lumpy=0.05)
    person.coat(k, h, 'kittel', 'hose', None, sleeves='kurz' if variant == 'sense' else True)
    gear.boots(k, h, 'leder', 'sohle', top=0.62, straps='sohle')
    if variant != 'gabel':
        person.cuirass(k, h, 'weste', 'weste', hips + 0.02, neck - 0.03, push=0.034)
    front, t = gear.Front(h, 0.044), np.linspace(0, 1, 9)
    if variant == 'gabel':  # Latz mit Hosentraegern
        for y in (-1, 1):
            front.line(k, 'traeger%d' % y, 'weste', [(y * 0.105 * s, neck - 0.03), (y * 0.090 * s, neck - 0.20 * s), (y * 0.075 * s, hips + 0.05)], 0.019, flat=0.35, tip=1.0, steps=30)
        front.line(k, 'quer', 'weste', [(-0.09 * s, neck - 0.215 * s), (0.09 * s, neck - 0.215 * s)], 0.018, flat=0.35, tip=1.0)
    else:
        for i in range(6):  # grobe Schnuerung
            z = neck - (0.10 + 0.055 * i) * s
            front.line(k, 'naht', 'faden', [(-0.026, z), (0.026, z - 0.020)], 0.0052, tip=0.9)
            front.line(k, 'naht', 'faden', [(0.026, z), (-0.026, z - 0.020)], 0.0052, tip=0.9)
    front.off = 0.056  # Purpurschaerpe
    front.line(k, 'schaerpe', 'purpur', [(0.155 * s, neck - 0.05 * s), (0.03 * s, neck - 0.23 * s), (-0.130 * s, hips + 0.10 * s)], 0.036, flat=0.28, tip=1.0, steps=40)
    ash.drape(k, 'kittelschoss', 'kittel', ash.around(k, 'hips', 0.180 * s, 0.203 * s, 0.05, 0.0, arc=(-178, 178)), (0.62 if woman else 0.34) * s, st, rows=36, cols=90, rag=0.16, sway=0.03, tone=ash.folds(15, 0.98), out=0.07, seed=3)
    k.ring('hips', 'leder', (0.004, 0, 0.080), 0.182 * s, 0.021, line='guertel')
    k.box('hips', 'stahl', (0.207 * s, 0, 0.080), (0.014, 0.052, 0.050), bevel=0.005, line='schnalle')
    k.box('hips', 'leder', (0.06, -0.205 * s, 0.015), (0.105, 0.060, 0.115), rot=(0, 0, -75), bevel=0.018, line='beutel')
    soldier.armband(k, 'l', r=0.078 * s)
    soldier.armband(k, 'r', r=0.078 * s)
    dict(gabel=fork, sense=scythe, knueppel=club)[variant](k)
    if variant == 'gabel':
        k.joints['waffe'].location = (0.30, -0.20, 1.06)
        k.rot('waffe', 58, roll=4, twist=52)
        h.pose(P(person.STAND, twist=-26, tilt=5, waist=4, chest=4, fr=(-0.24, 0, 0), fl=(0.25, 0, 0), z=-0.085, turn=18, neck=0, head=-4))
        grasp.hold(h, 'r', 'waffe', -0.26, elbow=(-0.8, -0.6, 0.0))
        grasp.hold(h, 'l', 'waffe', 0.22, elbow=(-0.1, 0.8, -0.6))
    elif variant == 'sense':
        k.joints['waffe'].location = (0.24, -0.42, 1.04)
        k.rot('waffe', 6, roll=5)
        h.pose(P(person.STAND, twist=-10, tilt=3, waist=4, chest=5, fr=(-0.14, 0, 0), fl=(0.20, 0, 0), z=-0.05, turn=8, neck=2, head=-3))
        grasp.hold(h, 'r', 'waffe', 0.10, elbow=(-0.7, -0.7, -0.1))
        grasp.turn(h, 'l', (0.10, 0.36, 0.90), (0.55, -0.10, -0.80), (0.1, -0.95, 0.0), elbow=(-0.7, 0.7, 0.0))
    else:
        board(k)
        k.joints['waffe'].location = (0.20, -0.46, 1.16)
        k.rot('waffe', -14, roll=14)
        k.joints['schild'].location = (0.40, 0.24, 1.02)
        k.rot('schild', -5, twist=-6)
        h.pose(P(person.STAND, twist=-14, tilt=2, waist=3, chest=3, fr=(-0.20, 0, 0), fl=(0.22, 0, 0), z=-0.065, turn=10, neck=0, head=-2))
        grasp.hold(h, 'r', 'waffe', -0.06, elbow=(-0.8, -0.6, 0.0))
        grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
