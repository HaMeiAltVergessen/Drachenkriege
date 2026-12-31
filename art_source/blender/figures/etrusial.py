"""Etrusial nach dem gemalten Portraet: schwarze, zerbeulte Platten, zerrissene Kapuze, schwarze Locken, violettes Licht in Augen und Klinge.
Boss 'waffe': dieselbe Gestalt, aber die Klinge fuehrt ihn: Risse ueber den ganzen Leib, schwarzer Rauch. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import corpse
import gear
import grasp
import person
import surface
import void
from person import P

FILES = {'units/heroes/zir_etrusial': 'held', 'units/enemies/myr_boss_etrusial': 'waffe'}


def PAINT(variant):
    return surface.brush(glow=('blitz', 'stein', 'glut'), halo=0.95 if variant == 'waffe' else 0.60, deep=(0.070, 0.060, 0.110), ink=np.array([0.10, 0.09, 0.14], np.float32))  # kalte Kontur, sonst verschwindet Schwarz auf dunklem Boden


def build(k, variant):
    foe = variant == 'waffe'
    h = person.make(k, size=1.0, skin='#c9b3a6' if not foe else '#a9a3ad', shade='#5d4648', light='#e8d8cc')
    surface.studio(k, key=5.2, rim=5.4, sky='#8f95ac', ground='#2c2630')
    surface.cloth(k, 'stoff', '#24242c', '#09090c', '#45454f', soil=0.5)
    surface.cloth(k, 'mantel', '#3a3432', '#100e0e', '#6b615d', soil=0.7, worn=0.8, crease=0.8)
    surface.mail(k, 'kette', '#17171c', '#7c7e88')
    surface.leather(k, 'leder', '#40281b', '#150c08', '#6f4d34')
    surface.locks(k, 'haar', '#1b181e', '#060507', '#56536a')
    surface.steel(k, 'stahl', '#565862', '#2c2020', '#c9ccd8', dents=0.7, scale=6, amount=0.75)
    surface.steel(k, 'kante', '#8b8d98', '#2b2626', '#dcdde6', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#5a5c68', '#1d1b22', '#d4d5e2', dents=0.1, scale=5, amount=0.4)
    k.glow('blitz', '#8f5cff', 2.6 if foe else 1.8)
    k.glow('iris', '#a868ff', 3.0 if foe else 1.6)
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='iris')
    person.gaze(k, h, 'iris', 0.62 if foe else 0.46)
    gear.mane(k, h, 'haar', sides=0.30, back=0.10, cap=0.12, brow=0.13, loose=20, swept=0.6)
    person.coat(k, h, 'kette', 'stoff', None)
    gear.boots(k, h, 'stahl', 'leder', top=0.86)
    # Umhang im Ruecken, Kragen und Kapuze
    ash.drape(k, 'umhang', 'mantel', ash.around(k, 'chest', 0.200, 0.290, 0.25, -0.02, arc=(75, 285)), 1.10, st, rows=46, cols=70, rag=0.40, sway=0.05, tone=ash.folds(11, 0.98), out=-0.16, seed=8, holes=0.012)
    ash.hood(k, 'chest', 'mantel', [(0.395, 0.125, 0.125), (0.345, 0.170, 0.190), (0.290, 0.205, 0.260)], arc=(40, 320), line='kragen', folds=9, lumpy=0.06, seed=3)
    ash.hood(k, 'head', 'mantel', [(0.300, 0.030, 0.030), (0.285, 0.105, 0.095), (0.225, 0.165, 0.150), (0.12, 0.190, 0.172), (0.00, 0.185, 0.170), (-0.10, 0.165, 0.165)], arc=(74, 286), line='kapuze', folds=6, lumpy=0.05, seed=5)
    # Brustpanzer mit Grat, Bauchplatten, Guertel und zerrissener Schoss
    person.cuirass(k, h, 'brust', 'stahl', hips + 0.17, neck - 0.02)
    front, t = gear.Front(h, 0.048), np.linspace(0, 1, 9)
    front.line(k, 'borte', 'kante', [(0, neck - 0.10), (0, neck - 0.24), (0, hips + 0.20)], 0.009, tip=1.0)
    for y in (-1, 1):
        front.line(k, 'borte', 'kante', np.stack([y * 0.17 * t, neck - 0.09 + 0.045 * t], 1), 0.0085, tip=1.0)
        front.line(k, 'borte', 'kante', np.stack([y * 0.17 * t, neck - 0.32 + 0.06 * t ** 2], 1), 0.0075, tip=1.0)
    for i in range(2):
        ash.plate(k, 'hips', 'stahl', [(0.03 - 0.07 * i, 0.205 + 0.008 * i, 0.215 + 0.008 * i), (-0.05 - 0.07 * i, 0.214 + 0.008 * i, 0.226 + 0.008 * i)], arc=(-70, 70), line='bauch%d' % i, trim='kante', trim_rows=(1,), trim_r=0.007)
    ash.drape(k, 'schurz', 'stoff', ash.around(k, 'hips', 0.185, 0.208, 0.06, 0.0, arc=(-178, 178)), 0.46, st, rows=34, cols=90, rag=0.35, sway=0.02, tone=ash.folds(15, 0.98), out=0.03, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.080), 0.194, 0.026, line='guertel')
    k.ball('hips', 'kante', (0.215, 0, 0.080), 0.036, scale=(0.45, 1, 1), line='schnalle')
    # Grosse, kantige Schultern mit Stehkragen, geschobene Arme, Panzerhandschuhe, Beinschienen
    for s, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + s, 'stahl', (0, y * 0.030, 0.050), 0.142, scale=(1.05, 1, 0.78), rot=(y * -16, 0, 0), line='schulter' + s)
        ash.plate(k, 'arm_' + s, 'stahl', [(-0.045, 0.158, 0.154), (0.030, 0.146, 0.140)], loc=(0, y * 0.030, 0), rot=(y * -16, 0, 0), line='rand' + s, trim='kante', trim_rows=(0,), trim_r=0.011)
        gear.rivets(k, 'arm_' + s, 'kante', -0.020, 0.158, 0.154, range(-150, 180, 30), 0.0085, (0, y * 0.030, 0), (y * -16, 0, 0))
        for i in range(3):  # Dornen am Rand
            a = math.radians(-90 + 50 * i if y < 0 else 40 * i)
            void.rod(k, 'arm_' + s, 'kante', (0.150 * math.cos(a), y * 0.030 + 0.150 * math.sin(a), -0.02), (0.215 * math.cos(a), y * 0.030 + 0.215 * math.sin(a), 0.03), 0.017, 0.003, line='dorn_s%d%s' % (i, s))
        for i in range(2):
            ash.plate(k, 'arm_' + s, 'stahl', [(-0.100 - 0.060 * i, 0.108 - 0.008 * i, 0.106 - 0.008 * i), (-0.030 - 0.060 * i, 0.096, 0.094)], loc=(0, y * 0.010, 0), rot=(y * -6, 0, 0),
                      line='geschiebe%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.007)
        ash.plate(k, 'fore_' + s, 'stahl', [(0.03, 0.082, 0.080), (-0.08, 0.076, 0.074), (-0.25, 0.058, 0.056)], line='schiene' + s, trim='kante', trim_r=0.008)
        ash.plate(k, 'shin_' + s, 'stahl', [(0.04, 0.092, 0.088), (-0.10, 0.092, 0.086), (-0.32, 0.070, 0.068)], line='beinschiene' + s, trim='kante', trim_r=0.008)
        k.ball('shin_' + s, 'stahl', (0.055, 0, 0.03), 0.070, scale=(0.7, 1, 1.05), line='knie' + s)
    person.hands(k, h, 'stahl')
    # Zweihaender: breite Klinge mit Kehlung am Ansatz, sichelfoermige Parierstange
    k.joint('schwert', 'root', (0, 0, 1))
    q = np.linspace(0.05, 1.24, 24)
    half = np.interp(q, [0.05, 0.13, 0.20, 0.25, 1.00, 1.24], [0.046, 0.066, 0.040, 0.062, 0.052, 0.002])
    ash.blade(k, 'schwert', 'klinge', np.stack([0 * q, q], 1), np.stack([half, half], 1), thick=0.017, notch=0.12)
    for side in (-1, 1):
        void.rod(k, 'schwert', 'kante', (0, 0, 0.045), (side * 0.135, 0, 0.030), 0.024, 0.018, line='parier%d' % side)
        void.rod(k, 'schwert', 'kante', (side * 0.130, 0, 0.022), (side * 0.175, 0, 0.100), 0.020, 0.004, line='horn%d' % side)
        void.rod(k, 'schwert', 'kante', (side * 0.130, 0, 0.035), (side * 0.165, 0, -0.030), 0.018, 0.004, line='dorn%d' % side)
    k.ball('schwert', 'blitz', (0, -0.024, 0.045), 0.020, scale=(0.8, 0.6, 1.5), line='stein')
    k.cyl('schwert', 'leder', (0, 0, -0.130), 0.0190, 0.32, line='heft')
    for i in range(9):
        k.ring('schwert', 'leder', (0, 0, 0.0 - 0.031 * i), 0.0190, 0.0050, rot=(0, 16, 0), line='heft')
    k.ball('schwert', 'kante', (0, 0, -0.310), 0.036, scale=(1, 1, 1.35), line='knauf')
    rng = np.random.default_rng(7)
    for i in range(5 if foe else 3):  # Risse auf der Klinge, Kameraseite
        a = 0.14 + (0.20 if foe else 0.32) * i
        person.bolt(k, 'schwert', [((-1) ** j * rng.uniform(0.008, 0.028), -0.021, a + 0.058 * j) for j in range(5)], r=0.0085 if foe else 0.0065)
    # Violette Blitze ueber Ruestung
    marks = [('arm_r', (0, -0.030, 0.050), (0.156, 0.150, 0.118), [(-88, 48), (-66, 30), (-74, 12), (-50, -4)]),
             ('fore_r', (0, 0, -0.10), (0.088, 0.086, 0.150), [(-70, 45), (-40, 20), (-62, -10), (-34, -40)]),
             ('shin_l', (0, 0, -0.14), (0.102, 0.098, 0.200), [(-60, 45), (-30, 15), (-52, -10), (-28, -40)])]
    if foe:
        marks += [('arm_l', (0, 0.030, 0.050), (0.156, 0.150, 0.118), [(-10, 50), (14, 30), (0, 10), (22, -6)]),
                  ('fore_l', (0, 0, -0.10), (0.088, 0.086, 0.150), [(-50, 45), (-20, 20), (-42, -10), (-14, -40)]),
                  ('shin_r', (0, 0, -0.14), (0.102, 0.098, 0.200), [(-60, 45), (-30, 15), (-52, -10), (-28, -40)]),
                  ('hips', (0.012, 0, -0.04), (0.235, 0.255, 0.20), [(-50, 20), (-38, 0), (-52, -20), (-36, -45)])]
    for joint, at, radii, path in marks:
        void.crack(k, joint, at, radii, path, r=0.011 if foe else 0.008, mat='blitz')
    front.off = 0.054
    front.line(k, 'blitz', 'blitz', [(-0.19, neck - 0.12), (-0.13, neck - 0.16), (-0.15, neck - 0.20), (-0.07, neck - 0.27), (-0.09, neck - 0.33)], 0.0075, tip=0.3)
    front.line(k, 'blitz', 'blitz', [(-0.13, neck - 0.16), (-0.07, neck - 0.14)], 0.0055, tip=0.2)
    if foe:
        front.line(k, 'blitz', 'blitz', [(0.03, neck - 0.09), (0.08, neck - 0.15), (0.05, neck - 0.20), (0.13, neck - 0.26), (0.10, neck - 0.32)], 0.0090, tip=0.3)
        front.line(k, 'blitz', 'blitz', [(0.08, neck - 0.15), (0.16, neck - 0.13)], 0.0070, tip=0.2)
    if foe:
        k.soft('rauch', '#121016', '#040405', light='#2c2638', rough=0.9)
        roots = [('chest', (-0.18, 0.16 * math.sin(i * 2.4), 0.10 - 0.05 * (i % 4)), (-0.55, 0.5 * math.sin(i * 1.7), 0.8), 0.34 + 0.05 * (i % 5)) for i in range(12)]
        roots += [('schwert', (0.02 * (-1) ** i, 0, 0.35 + 0.11 * i), (-0.35, 0.10, 0.9), 0.20 + 0.03 * (i % 3)) for i in range(8)]
        void.wisps(k, 'rauch', 'rauch', roots, st, radius=0.026)
    # Held: Klinge vor sich aufgestuetzt wie im Portraet. Waffe: Klinge erhoben, zum Schlag bereit.
    person.hold(k, 'schwert', (0.38, -0.08, 1.10) if foe else (0.40, -0.02, 1.25), 38.0 if foe else 180.0)
    h.pose(P(person.STAND, twist=-14 if foe else 0, fr=(-0.24 if foe else -0.10, 0, 0), fl=(0.26 if foe else 0.14, 0, 0), z=-0.09 if foe else -0.02, neck=-3.0, head=-4.0 if foe else -7.0))
    if foe:
        grasp.both(h, 'schwert', -0.060, -0.200)
    else:
        grasp.both(h, 'schwert', -0.110, -0.215, elbow_r=(-0.3, -1.0, -0.4), elbow_l=(-0.3, 1.0, -0.4), flip=True)
