"""Feuergeister Azars als Dschinn. Feuergeist: maechtiger Oberkoerper aus Rauch und Glut, goldene Armreifen, unten ein Flammenwirbel, Feuersaebel.
Funkengeist: schmaler, schleudert Glut."""
import math

import numpy as np

import ash
import clan
import demon
import gear
import grasp
import person
import south
import void
from aza_kevthar import Gaunt
from person import P

FILES = {'units/enemies/aza_spirit_blade': 'gross', 'units/enemies/aza_spirit_spark': 'schmal'}



SETUP = dict(ppm=150.0)
PORTRAIT = (0.06, 0.0, 1.72, 0.84)
PAINT = south.paint(glow=('glut', 'flamme', 'haut', 'haar_f', 'bart_f', 'wirbel', 'klinge', 'funke'), halo=1.0, quiet=('haar_f', 'bart_f', 'wirbel'), deep=(0.085, 0.048, 0.040))
FIRE = (('#c8340f', 1.4, 1.0), ('#ff8a24', 1.7, 0.72), ('#ffdf8c', 2.0, 0.42))


def whirl(k, h, wide, seed=3):
    """Unterleib: Flammen winden sich von der Huefte abwaerts zu einer Spitze."""
    rng, s = np.random.default_rng(seed), h.body.size
    top = h.body.head_of('hips')[2] + 0.06 * s
    k.joint('wirbel', 'root', (0.02, 0, 0))
    for lage, (color, watt, size) in enumerate(FIRE):
        k.glow('feuer%d' % lage, color, watt)
        for i in range((9, 7, 5)[lage]):
            a0 = 2 * math.pi * i / (9, 7, 5)[lage] + 0.4 * lage
            t = np.linspace(0, 1, 18)
            r = wide * (1 - t) ** 0.75 * (1.0 + 0.45 * np.sin(math.pi * t)) + 0.012
            r = r * (1.0 + 0.10 * lage)
            a = a0 + (4.2 + 0.7 * lage) * t
            z = 0.16 + (top - 0.16) * (1 - t) ** 1.05
            pts = np.stack([r * np.cos(a) + 0.10 * np.sin(3 * t) * t, r * np.sin(a), z], 1)
            for j in range(17):
                w = ((0.070, 0.050, 0.030)[lage] * (1 - 0.80 * t[j]) * (0.55 + 0.45 * math.sin(3 * t[j])), (0.070, 0.050, 0.030)[lage] * (1 - 0.80 * t[j + 1]) * (0.55 + 0.45 * math.sin(3 * t[j + 1])))
                void.rod(k, 'wirbel', 'feuer%d' % lage, tuple(pts[j]), tuple(pts[j + 1]), w[0], w[1], line='wirbel%d%d' % (lage, i % 3), verts=7)
        n = (16, 12, 8)[lage]
        a, z = rng.uniform(0, 6.28, n), rng.uniform(0.35, top - 0.05, n)
        r = wide * ((z - 0.10) / (top - 0.10)) ** 0.6
        roots = np.stack([r * np.cos(a), r * np.sin(a), z], 1)
        demon.tongues(k, 'wirbel_z%d' % lage, 'feuer%d' % lage, 'wirbel', roots, np.stack([np.cos(a + 0.9), np.sin(a + 0.9), 0.2 + 0 * a], 1), 0.30 * size, 0.034 * size, seed=seed + lage, rise=0.55)
    for i in range(7):  # Rauch zwischen den Flammen
        t = np.linspace(0, 1, 18)
        a = 2 * math.pi * i / 7 + 0.3 + 3.6 * t
        r = wide * 1.06 * (1 - t) ** 0.75 * (1.0 + 0.45 * np.sin(math.pi * t)) + 0.014
        pts = np.stack([r * np.cos(a) + 0.10 * np.sin(3 * t) * t, r * np.sin(a), 0.14 + (top + 0.02 - 0.14) * (1 - t) ** 1.05], 1)
        for j in range(17):
            void.rod(k, 'wirbel', 'rauch', tuple(pts[j]), tuple(pts[j + 1]), 0.050 * (1 - 0.8 * t[j]), 0.050 * (1 - 0.8 * t[j + 1]), line='rauch%d' % (i % 3), verts=7)
    gear.glow_lamp(k, 'wirbel', (0.35, -0.30, 0.55), '#ff8a30', 8.0)


def crest(k, h, high, beard):
    """Haar und Bart aus Feuer."""
    rng, s, e = np.random.default_rng(5), h.body.size, clan.eye_at(h)
    for lage, (_, _, size) in enumerate(FIRE):
        n = 34
        a, u = rng.uniform(1.0, 5.3, n), rng.uniform(0.0, 1, n)
        q = np.sqrt(np.clip(1 - u ** 2, 0, 1))
        way = np.stack([q * np.cos(a), q * np.sin(a), u], 1)
        demon.tongues(k, 'haar_f%d' % lage, 'feuer%d' % lage, 'head', way * 0.105 * s + [e[0] - 0.085 * s, 0, e[2] + 0.045 * s], way * 0.8 + [-0.35, 0, 0.4], high * size, 0.029 * size, seed=lage + 3, rise=0.60)
        if beard:
            y = rng.uniform(-0.052, 0.052, 13) * s
            demon.tongues(k, 'bart_f%d' % lage, 'feuer%d' % lage, 'head', np.stack([e[0] + 0.014 - 6 * y ** 2, y, e[2] - 0.088 * s - 2 * y ** 2], 1), np.stack([0.30 + 0 * y, 3 * y, -1 + 0 * y], 1), beard * size, 0.021 * size, seed=lage + 9, rise=0.10)


def embers(k, joint, count, far, seed):
    rng = np.random.default_rng(seed)
    for i in range(count):
        d = rng.normal(0, 1, 3)
        d = d / np.linalg.norm(d) * far * rng.uniform(0.5, 1.0)
        k.ball(joint, 'feuer%d' % (1 + i % 2), tuple(d), rng.uniform(0.010, 0.024), line='funke')


def build(k, variant):
    global PORTRAIT
    big = variant == 'gross'
    PORTRAIT = (0.08, 0.0, 2.02, 0.90) if big else (0.06, 0.0, 1.82, 0.84)
    h = person.make(k, size=1.12 if big else 0.98, kind=person.Giant if big else Gaunt)
    south.mats(k)
    demon.mats(k, tones=('#3a211c', '#0e0605', '#7a4a3a') if big else ('#4f2418', '#150705', '#96523a'), hot=2.8)
    k.soft('rauch', '#2e1a18', '#0c0606', light='#6e4438', rough=0.9, spec=0.1)
    b, st, s = h.body, h.state, h.body.size
    grasp.fingers(b, 'griff' if big else 'schale', 'schale' if big else 'offen')
    heat = ash.cracks(b.v, 0.090 * s, (0.0085 if big else 0.0100) * s, 5)
    b.tone[:, 2] = np.clip(heat * np.clip(ash.cloud(b.v, 0.18, 3) * 1.4 + (0.75 if big else 1.0), 0, 1), 0, 1)
    low = np.clip((b.head_of('waist')[2] + 0.04 - b.v[:, 2]) / (0.16 * s), 0, 1) * (b.of['arm_l'] + b.of['arm_r'] + b.of['fore_l'] + b.of['fore_r'] + b.of['hand_l'] + b.of['hand_r'] < 0.3)
    b.tone[:, 2] = np.maximum(b.tone[:, 2], low)  # Leib geht unten in Glut ueber
    legs = sum(b.of[j + q] for j in ('thigh_', 'shin_', 'foot_', 'toe_') for q in 'lr')
    b.hide(k, 'haut', 'haut', legs < 0.35)
    person.gaze(k, h, 'glutkern', 0.75)
    whirl(k, h, 0.22 * s if big else 0.15 * s, 3 if big else 8)
    crest(k, h, 0.30 if big else 0.42, 0.20 if big else 0)
    for q in 'lr':  # Armreifen
        for j, z, r in (('arm_', -0.14, 0.076 if big else 0.046), ('fore_', -0.17, 0.060 if big else 0.040)):
            ash.plate(k, j + q, 'gold', [((z + 0.030) * s, r * s * 1.04, r * s), ((z - 0.030) * s, r * s, r * s * 0.97)], line='reif' + j + q, trim='bronze', trim_r=0.008)
            k.ball(j + q, 'blut', (r * s * 1.05, 0, z * s), 0.018 * s, scale=(0.6, 1, 1), line='stein')
    for a in (-1, 1):
        k.ring('head', 'gold', (clan.eye_at(h)[0] - 0.088 * s, a * 0.094 * s, clan.eye_at(h)[2] - 0.080 * s), 0.024, 0.005, rot=(90, 0, 24 * a), line='ohrring%d' % a)
    south.sash(k, h, 'rot', z=0.130, r=0.196 if big else 0.140, tails=True)
    if big:
        ash.plate(k, 'neck', 'gold', [(-0.010, 0.120 * s, 0.140 * s), (-0.060, 0.150 * s, 0.185 * s)], line='halsreif', trim='bronze', trim_r=0.009)
        e = clan.eye_at(h)
        for y in (-1, 1):
            demon.horn(k, 'head', [(e[0] - 0.030 * s, y * 0.064 * s, e[2] + 0.085 * s), (e[0] - 0.040 * s, y * 0.120 * s, e[2] + 0.130 * s), (e[0] - 0.050 * s, y * 0.135 * s, e[2] + 0.225 * s)], 0.030 * s, rings='gold')
        k.joint('saebel', 'root', (0, 0, 1))
        k.glow('heiss', '#ff7a22', 2.0)
        south.scimitar(k, 'saebel', long=1.02, wide=0.046, bend=0.26, mat='heiss', grip='leder')
        u = np.linspace(0.03, 0.95, 24)
        ash.wulst(k, 'saebel', 'feuer2', np.stack([-0.26 * u ** 2 + 0.016, 0 * u, 0.05 + 0.97 * u], 1), 0.012, line='klinge_k')
        for i, z in enumerate((0.35, 0.62, 0.88)):
            gear.flame(k, 'saebel', (-0.26 * z ** 2, 0, z), high=0.18, wide=0.036, light=1.2, seed=4 + i, sparks=3)
        k.joints['saebel'].location = (0.34, -0.60, 1.52)
        k.rot('saebel', 30, roll=18)
        h.pose(P(person.STAND, x=0, z=0.20, tilt=4, waist=0, chest=-2, twist=-16, neck=-2, head=-6, turn=14))
        grasp.hold(h, 'r', 'saebel', -0.05, elbow=(-0.6, -0.9, 0.0))
        grasp.turn(h, 'l', (0.46, 0.50, 1.50), (0.80, 0.10, 0.25), (-0.15, -0.20, 0.92), elbow=(-0.4, 0.9, -0.2))
        south.hand_joint(k, h, 'feuer', 'l', 0.045)
        gear.flame(k, 'feuer', (0, 0, 0), high=0.30, wide=0.070, light=4.0, seed=8, sparks=7)
        return
    h.pose(P(person.STAND, x=0, z=0.18, tilt=-4, waist=-6, chest=-4, twist=-30, neck=0, head=-4, turn=28))
    grasp.turn(h, 'r', (-0.06, -0.52, 1.86), (0.15, -0.35, 0.90), (0.85, 0.20, 0.25), elbow=(-0.5, -0.9, 0.1))
    grasp.turn(h, 'l', (0.56, 0.24, 1.44), (0.92, 0.10, 0.15), (0.10, -0.30, -0.90), elbow=(-0.2, 0.9, -0.2))
    south.hand_joint(k, h, 'glutball', 'r', 0.075, 0.10)
    k.ball('glutball', 'feuer1', (0, 0, 0), 0.082, line='glut_b')
    k.ball('glutball', 'feuer2', (0.03, -0.02, 0.02), 0.064, line='glut_b')
    gear.flame(k, 'glutball', (0, 0, 0.0), high=0.36, wide=0.095, light=6.0, seed=8, sparks=8)
    embers(k, 'glutball', 14, 0.30, 4)
    k.joint('spur', 'chest', (0.25, 0.1, 0.1))
    embers(k, 'spur', 12, 0.50, 7)
