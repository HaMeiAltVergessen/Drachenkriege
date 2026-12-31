"""Kessa nach dem gemalten Portraet: kurzes schwarzes Haar, geflicktes Leder ueber hellem Hemd, violettes Tuch, schwere Armbrust im Anschlag. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import gear
import grasp
import hero
import person
import surface
import void
from person import P

FILES = {'units/heroes/zir_archer': 'held'}
PAINT = surface.brush(fine=('naht', 'sehne', 'bolzen', 'niete'), quiet=('naht', 'niete'))
SKIN = ('#c99676', '#6d4030', '#efc6a6')


def crossbow(k, joint):
    """Schwere Armbrust laengs +z, Bolzen auf der Seite -x (oben, wenn das Gelenk um 90 Grad nach vorn kippt)."""
    k.box(joint, 'holz', (0.004, 0, 0.19), (0.052, 0.046, 0.72), top=(0.95, 0.9), bevel=0.012, line='schaft')
    k.box(joint, 'holz', (0.030, 0, -0.275), (0.100, 0.044, 0.25), top=(0.52, 1), rot=(0, 6, 0), bevel=0.014, line='kolben')
    k.box(joint, 'stahl', (-0.026, 0, 0.26), (0.010, 0.022, 0.52), bevel=0.002, line='rinne')
    k.box(joint, 'stahl', (-0.004, 0, 0.06), (0.066, 0.056, 0.085), bevel=0.006, line='schloss')
    k.box(joint, 'stahl', (0.0, 0, 0.50), (0.074, 0.062, 0.085), bevel=0.008, line='beschlag')
    void.rod(k, joint, 'stahl', (0.03, 0, 0.06), (0.105, 0, -0.10), 0.0085, 0.006, line='abzug')
    for y in (-1, 1):
        t = np.linspace(0, 1, 9)
        arm = np.stack([0 * t, y * (0.03 + 0.41 * np.sin(1.25 * t) / math.sin(1.25)), 0.515 - 0.155 * t ** 1.8], 1)
        for i in range(8):
            void.rod(k, joint, 'stahl', tuple(arm[i]), tuple(arm[i + 1]), 0.0225 - 0.0013 * i, 0.0212 - 0.0013 * i, line='bogen%d' % y, verts=8)
        k.ball(joint, 'kante', tuple(arm[-1]), 0.018, line='bogenende')
        void.rod(k, joint, 'sehne', (-0.030, 0, 0.12), tuple(arm[-1] + [-0.012, 0, 0]), 0.0062, line='sehne')
    ash.wulst(k, joint, 'stahl', [(0.0, -0.045, 0.545), (0.0, -0.062, 0.62), (0.0, -0.030, 0.675), (0.0, 0.030, 0.675), (0.0, 0.062, 0.62), (0.0, 0.045, 0.545)], 0.0095, line='steigbuegel')
    void.rod(k, joint, 'holz', (-0.040, 0, 0.13), (-0.040, 0, 0.56), 0.0075, line='bolzen')
    void.rod(k, joint, 'kante', (-0.040, 0, 0.56), (-0.040, 0, 0.64), 0.015, 0.002, line='bolzen')


def build(k, variant):
    h = person.make(k, size=0.94, skin=SKIN[0], shade=SKIN[1], light=SKIN[2], kind=person.Woman)
    hero.skin(k, *SKIN, dead='#a04a3a')  # zweite Hautfarbe = Schrammen
    surface.studio(k)
    surface.cloth(k, 'hemd', '#a08f71', '#4b3e2b', '#cfc19f', soil=0)
    surface.cloth(k, 'tuch', '#5b3d60', '#211226', '#8f6d94', soil=0)
    surface.cloth(k, 'hose', '#41372f', '#18120e', '#6b5c4d', soil=0.5)
    surface.leather(k, 'leder', '#4b3626', '#180e08', '#8b6a4b')
    surface.leather(k, 'riemen', '#6b4325', '#28150a', '#a87346')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.locks(k, 'haar', '#1c1716', '#070505', '#4a3d3a')
    surface.steel(k, 'stahl', '#74787e', '#332c29', '#dcdedd', amount=0.5)
    surface.steel(k, 'kante', '#a4a8ac', '#403a37', '#ffffff', dents=0.2, scale=12)
    surface.wood(k, 'holz', '#7c5029', '#2a1609', '#b98750')
    k.soft('faden', '#b59a6c', '#5c4a2e')
    k.soft('sehne', '#c9b98f', '#6d5f42')
    k.soft('iris', '#5a3a22', '#23140b')
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    e = b.bone['eye_l'][0]
    v = b.v
    cuts = np.zeros(len(v), bool)
    for y0, z0, y1, z1 in ((-0.045, -0.018, -0.020, -0.026), (0.000, -0.030, 0.030, -0.020), (-0.085, -0.040, -0.080, -0.055)):
        p, q, w = np.array([y0, z0]), np.array([y1, z1]), v[:, 1:] - e[1:]
        u = np.clip((w - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
        cuts |= np.linalg.norm(w - p - u[:, None] * (q - p), axis=1) < 0.0038
    b.tone[:, 2] = np.where(cuts & (v[:, 0] > b.head_of('head')[0]), 0.8, 0.0)
    person.face(k, h, keep=b.of['hand_l'] + b.of['hand_r'] > 0.45)
    person.gaze(k, h, 'iris', 0.42)
    roots = b.roots(b.scalp, 0.0100, seed=5)
    gear.tint(person.crop(k, 'haar', b, b.roots(b.scalp, 0.0090), 0.075, 0.0080, 0.25, 0.9), 1)
    top = roots[:, 0] > b.head_of('head')[0] + 0.055
    gear.tint(hero.hair(k, 'nacken', 'haar', b, st, roots[~top], 0.115, r=0.0080, back=0.12, down=0.95, wave=0.006, curl=0.004, seed=7), 2)
    gear.tint(hero.hair(k, 'stirn', 'haar', b, st, roots[top][::2], 0.075, r=0.0062, back=-0.30, down=0.80, wave=0.006, curl=0.006, seed=11), 4)
    # Hemd, darueber das Lederwams mit groben Naehten
    person.coat(k, h, 'hemd', 'hose', None)
    gear.boots(k, h, 'leder', 'sohle', top=0.90, cuff='leder', straps='riemen', buckle='stahl')
    person.cuirass(k, h, 'brust', 'leder', hips + 0.02, neck - 0.015, push=0.034)
    front, t = gear.Front(h, 0.042), np.linspace(0, 1, 12)
    front.line(k, 'naht', 'sohle', np.stack([0.02 + 0.03 * t, neck - 0.10 - 0.36 * t], 1), 0.0055, tip=1.0)
    for i in range(8):
        z = neck - 0.13 - 0.042 * i
        y = 0.022 + 0.0035 * i
        front.line(k, 'naht', 'faden', [(y - 0.022, z), (y + 0.022, z - 0.012)], 0.0048, tip=0.9)
    front.off = 0.052
    front.line(k, 'gurt', 'riemen', [(0.145, neck - 0.06), (0.02, neck - 0.235), (-0.125, hips + 0.10)], 0.022, flat=0.32, tip=1.0, steps=40)
    front.buckle(k, 'schnalle', 'kante', (0.0, neck - 0.258), 40, wide=0.026, high=0.032)
    ash.drape(k, 'schoss', 'leder', ash.around(k, 'hips', 0.170, 0.190, 0.08, 0.0, arc=(-178, 178)), 0.30, st, rows=14, cols=48, rag=0.16, sway=0.02, tone=ash.folds(11, 0.0), out=0.05, seed=3)
    k.ring('hips', 'riemen', (0.0, 0, 0.100), 0.183, 0.024, line='guertel')
    k.box('hips', 'kante', (0.206, 0, 0.100), (0.014, 0.062, 0.058), bevel=0.005, line='schnalle_g')
    k.box('hips', 'riemen', (0.212, 0, 0.100), (0.014, 0.034, 0.030), bevel=0.003, line='schnalle_i')
    for y, turn, at in ((-0.165, -62, (0.110, 0.030)), (-0.200, -100, (-0.015, 0.025)), (0.165, 60, (0.110, 0.030))):  # Taschen
        k.box('hips', 'riemen', (at[0], y, at[1]), (0.090, 0.055, 0.110), rot=(0, 0, turn), bevel=0.016, line='tasche%d' % (y * 100 + turn))
        k.box('hips', 'leder', (at[0] * 1.06, y * 1.06, at[1] + 0.032), (0.096, 0.058, 0.050), rot=(0, 0, turn), bevel=0.012, line='klappe%d' % (y * 100 + turn))
    for q, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'arm_' + q, 'leder', [(-0.150, 0.088, 0.086), (-0.060, 0.094, 0.092), (0.020, 0.088, 0.086), (0.064, 0.054, 0.054)], loc=(0, y * 0.012, 0), rot=(y * -12, 0, 0), line='schulter' + q, trim='sohle', trim_rows=(0,), trim_r=0.007)
        gear.rivets(k, 'arm_' + q, 'kante', -0.125, 0.094, 0.092, range(-150, 180, 48), 0.008, (0, y * 0.012, 0), (y * -12, 0, 0))
        for a in range(-140, 160, 24):  # genaehte Kante
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            void.rod(k, 'arm_' + q, 'faden', (0.097 * c, y * 0.012 + 0.095 * s, -0.045), (0.095 * c, y * 0.012 + 0.093 * s, 0.000), 0.0045, line='naht_s' + q)
        ash.plate(k, 'fore_' + q, 'leder', [(-0.075, 0.064, 0.062), (-0.225, 0.048, 0.046)], line='schiene' + q, trim='riemen', trim_r=0.006)
        k.ring('fore_' + q, 'riemen', (0, 0, -0.145), 0.058, 0.007, line='armriemen' + q)
    # Violettes Halstuch: zwei Wuelste und ein Zipfel auf der Brust
    ash.hood(k, 'neck', 'tuch', [(0.062, 0.088, 0.086), (0.030, 0.122, 0.120), (-0.005, 0.105, 0.108)], line='halstuch', folds=9, lumpy=0.16, seed=3)
    ash.hood(k, 'chest', 'tuch', [(0.350, 0.115, 0.112), (0.318, 0.165, 0.180), (0.275, 0.182, 0.215)], line='halstuch2', folds=11, lumpy=0.16, seed=6)
    ash.drape(k, 'zipfel', 'tuch', ash.around(k, 'chest', 0.186, 0.205, 0.285, 0.0, arc=(-62, 62)), 0.21, st, rows=16, cols=40, rag=0.55, sway=0.03, tone=ash.folds(11, 0.98), out=0.10, seed=7)
    k.box('hips', 'sohle', (-0.13, 0.155, 0.02), (0.080, 0.080, 0.30), rot=(14, -16, 0), bevel=0.012, line='koecher')  # Bolzenkoecher
    for i in range(4):
        void.rod(k, 'hips', 'holz', (-0.17 + 0.02 * i, 0.12, 0.16), (-0.20 + 0.02 * i, 0.10, 0.24), 0.007, line='bolzen_k')
    k.joint('armbrust', 'root', (0, 0, 1))
    crossbow(k, 'armbrust')
    k.joints['armbrust'].location = (0.27, -0.17, 1.24)
    k.rot('armbrust', 84, twist=-4)
    h.pose(P(person.STAND, twist=-24, tilt=2, waist=3, chest=3, fr=(-0.24, 0, 0), fl=(0.24, 0, 0), z=-0.07, turn=16, neck=4, head=0))
    grasp.hold(h, 'r', 'armbrust', -0.10, elbow=(-0.4, -0.9, -0.2))
    grasp.hold(h, 'l', 'armbrust', 0.33, elbow=(0.0, 0.8, -0.7), x=0.012)
