"""Klingenlaeufer: Spaeher Ziraels in Kapuze und dunklem Leder, geduckt im Lauf, zwei geschwungene Klingen."""

import numpy as np

import ash
import clan
import gear
import grasp
import person
import soldier
import surface
from person import P

FILES = {'units/enemies/zir_bladerunner': 0}
SETUP = dict(ppm=212.0)
PORTRAIT = (0.16, 0.0, 1.38, 0.66)
PAINT = surface.brush(fine=('strahl', 'sonnenring', 'niete', 'klinge'), quiet=('strahl', 'sonnenring', 'niete'))


def curved(k, joint):
    """Saebel, nach vorn geschwungen."""
    k.joint(joint, 'root', (0, 0, 1))
    q = np.linspace(0, 1, 20)
    ash.blade(k, joint, 'klinge', np.stack([0.13 * q ** 2.0 - 0.012, 0.05 + 0.56 * q], 1), np.stack([np.interp(q, [0, 0.6, 1], [0.017, 0.020, 0.002]), np.interp(q, [0, 0.65, 1], [0.017, 0.032, 0.002])], 1), thick=0.013, line='klinge_' + joint)
    k.cyl(joint, 'gold', (0, 0, 0.045), 0.046, 0.016, line='parier_' + joint)
    k.cyl(joint, 'sohle', (0, 0, -0.035), 0.0175, 0.15, line='heft_' + joint)
    k.ball(joint, 'gold', (0, 0, -0.118), 0.026, line='knauf_' + joint)


def build(k, variant):
    h = person.make(k, size=0.94, skin='#b07c5c', shade='#543326', light='#d6a684')
    soldier.mats(k)
    surface.leather(k, 'ruestung', '#3f3028', '#140d09', '#75604f')
    surface.cloth(k, 'kapuze', '#4d1f3c', '#180811', '#7c3c5f', second='#c79a3e', soil=0.3, worn=0.6)
    surface.cloth(k, 'wams_d', '#857757', '#37301f', '#b9aa84', soil=0)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='auge')
    e = clan.eye_at(h)
    # Kapuze und Halstuch bis ueber die Nase
    rows = [(e[2] + 0.170, 0.012, 0.012, -0.055), (e[2] + 0.150, 0.082, 0.078, -0.030), (e[2] + 0.095, 0.142, 0.128, -0.002), (e[2] + 0.02, 0.160, 0.146, 0.004), (e[2] - 0.08, 0.152, 0.148, -0.01), (e[2] - 0.17, 0.150, 0.165, -0.02)]
    rows = [(z, x * s, y * s, o) for z, x, y, o in rows]
    ash.hood(k, 'head', 'kapuze', rows, arc=(52, 308), thick=0.016, line='kapuze', folds=5, lumpy=0.05, seed=5)
    ash.hood(k, 'head', 'kapuze', [(z, x * 1.03, y, o) for z, x, y, o in rows[:3]], thick=0.016, line='kapuze', folds=5, lumpy=0.03, seed=5)
    ash.plate(k, 'head', 'purpur', [(e[2] - 0.130 * s, 0.096 * s, 0.090 * s), (e[2] - 0.075 * s, 0.120 * s, 0.095 * s), (e[2] - 0.024 * s, 0.112 * s, 0.092 * s)], loc=(e[0] - 0.086 * s, 0, 0), arc=(-120, 120), line='maske', beak=0.24)
    person.coat(k, h, 'wams_d', 'hose', None)
    gear.boots(k, h, 'ruestung', 'sohle', top=0.94, cuff='ruestung', straps='sohle', buckle='gold')
    person.hands(k, h, 'ruestung')
    person.cuirass(k, h, 'brust', 'ruestung', hips + 0.02, neck - 0.02, push=0.034)
    front = gear.Front(h, 0.046)
    front.sun(k, 'gold', (0.0, neck - 0.17 * s), 0.055 * s, thick=0.006)
    for y in (-1, 1):  # gekreuzte Riemen mit Wurfmessern
        front.line(k, 'gurt%d' % y, 'sohle', [(y * 0.150 * s, neck - 0.05 * s), (y * 0.02 * s, neck - 0.29 * s), (-y * 0.13 * s, hips + 0.10 * s)], 0.018, flat=0.34, tip=1.0, steps=40)
    front.off = 0.060
    for i in range(3):
        c = np.array([-0.020 - 0.045 * i, neck - (0.31 + 0.055 * i) * s])
        front.line(k, 'messer%d' % i, 'klinge', [c, c + np.array([0.030, -0.075])], 0.010, flat=0.5, tip=0.1)
        front.line(k, 'messergriff%d' % i, 'gold', [c, c + np.array([-0.014, 0.035])], 0.008, tip=1.0)
    ash.drape(k, 'schoss', 'ruestung', ash.around(k, 'hips', 0.176 * s, 0.196 * s, 0.07, 0.0, arc=(-178, 178)), 0.26 * s, st, rows=14, cols=48, rag=0.10, sway=0.02, tone=ash.folds(11, 0.0), out=0.06, seed=3)
    ash.drape(k, 'schaerpe', 'purpur', ash.around(k, 'hips', 0.205 * s, 0.225 * s, 0.07, 0.0, arc=(-75, -20)), 0.52 * s, st, rows=30, cols=22, rag=0.25, sway=0.06, tone=ash.folds(7, 0.98, lambda u, q: np.abs(q - 0.90) < 0.04), out=0.02, seed=9)
    k.ring('hips', 'sohle', (0.003, 0, 0.090), 0.184 * s, 0.026, line='guertel')
    k.box('hips', 'gold', (0.210 * s, 0, 0.090), (0.014, 0.058, 0.056), bevel=0.005, line='schnalle')
    ash.drape(k, 'umhang', 'kapuze', ash.around(k, 'chest', 0.165, 0.215, 0.27, -0.02, arc=(100, 260)), 0.74, st, rows=40, cols=56, rag=0.35, sway=0.10, tone=ash.folds(9, 0.98), out=-0.55, seed=8)
    ash.drape(k, 'schulterkragen', 'kapuze', ash.around(k, 'chest', 0.130 * s, 0.165 * s, 0.300, 0.0, arc=(-179, 179)), 0.17, st, rows=14, cols=80, rag=0.12, sway=0.02, tone=ash.folds(13, 0.98), out=0.20, seed=7)
    for side, y in (('l', 1), ('r', -1)):
        for i in range(3):
            ash.plate(k, 'arm_' + side, 'ruestung', [((-0.075 - 0.050 * i) * s, (0.106 - 0.006 * i) * s, (0.104 - 0.006 * i) * s), ((-0.010 - 0.050 * i) * s, (0.094 - 0.006 * i) * s, (0.092 - 0.006 * i) * s)], loc=(0, y * 0.012, 0.02), rot=(y * -12, 0, 0), line='schulter%d%s' % (i, side), trim='sohle', trim_rows=(0,), trim_r=0.006)
        ash.plate(k, 'fore_' + side, 'stahl', [(-0.04, 0.076 * s, 0.074 * s), (-0.23 * s, 0.056 * s, 0.054 * s)], line='schiene' + side, trim='gold', trim_r=0.007)
        k.ball('shin_' + side, 'stahl', (0.052, 0, 0.022), 0.056 * s, scale=(0.7, 1, 1.05), line='knie' + side)
        curved(k, 'saebel_' + side)
    k.joints['saebel_r'].location = (0.10, -0.60, 0.98)
    k.rot('saebel_r', 62, roll=10)
    k.joints['saebel_l'].location = (0.52, 0.26, 1.02)
    k.rot('saebel_l', 20, roll=-34)
    h.pose(P(person.STAND, x=0.02, z=-0.20, tilt=20, waist=8, chest=6, twist=-18, neck=-12, head=-16, turn=12, fr=(-0.40, 0.05, 26), fl=(0.34, 0, 0)))
    grasp.hold(h, 'r', 'saebel_r', -0.035, elbow=(-0.8, -0.6, 0.1))
    grasp.hold(h, 'l', 'saebel_l', -0.035, elbow=(-0.5, 0.8, 0.0))
