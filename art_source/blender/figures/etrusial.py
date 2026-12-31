"""Etrusial nach dem gemalten Portraet: schwarze, zerbeulte Platten, zerrissene Kapuze, schwarze Locken, violettes Licht in Augen und Klinge.
Boss 'waffe': dieselbe Gestalt, aber die Klinge fuehrt ihn: Risse ueber den ganzen Leib, schwarzer Rauch. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import corpse
import hero
import person
import void
from person import P

FILES = {'units/heroes/zir_etrusial': 'held', 'units/enemies/myr_boss_etrusial': 'waffe'}
PAINT = dict(lines=0.25, ink=np.array([0.13, 0.12, 0.17], np.float32))  # kalte Kontur, sonst verschwindet Schwarz auf dunklem Boden


def bolt(k, joint, pts, r=0.008, mat='blitz'):
    """Blitz: Zickzack durch pts, laeuft an beiden Enden spitz zu."""
    n = len(pts) - 1
    wide = [r * (0.3 + 0.7 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        void.rod(k, joint, mat, pts[i], pts[i + 1], wide[i], wide[i + 1], line='blitz')


def build(k, variant):
    foe = variant == 'waffe'
    h = person.make(k, size=1.0, skin='#c9b3a6' if not foe else '#a9a3ad', shade='#5d4648', light='#e8d8cc')
    ash.light(k, key=5.4, rim=4.6, fill=0.7, world=0.30, exposure=0.0)  # kuehler als sonst, damit der Stahl nicht braun wird
    k.soft('stoff', '#1f1f27', '#09090c', light='#3b3b49', tone=True)
    k.soft('mantel', '#322d2c', '#0f0d0e', light='#5a5250', tone=True)
    k.soft('leder', '#40281b', '#150c08', light='#64442e', rough=0.6, tone=True)
    k.soft('stiefel', '#241c1a', '#0b0808', light='#43383a', rough=0.5, tone=True)
    k.soft('haar', '#17151a', '#060507', light='#3c3a48', rough=0.4)
    k.metal('stahl', '#62646f', dirt='#1f1c20', edge='#c3c5d0', dirt_amount=0.40, scale=6, metallic=0.45, rough=0.38)
    k.metal('kante', '#8b8d98', dirt='#2b2626', edge='#c9cad2', dirt_amount=0.2, scale=10, metallic=0.5, rough=0.34)
    k.metal('klinge', '#4a4b55', dirt='#1d1b22', edge='#c4c4d2', dirt_amount=0.2, scale=5, metallic=0.55, rough=0.28)
    k.glow('blitz', '#8f5cff', 2.6 if foe else 1.8)
    k.glow('iris', '#a868ff', 3.0 if foe else 1.6)
    b, st = h.body, h.state
    person.face(k, h, iris='iris')
    for s in 'lr':  # auf dem Feld nur wenige Bildpunkte gross, darum groesser als eine Iris
        eye = b.bone['eye_' + s]
        size = np.abs(eye[1] - eye[0]).max()
        k.ball('head', 'iris', eye[0] - b.head_of('head') + [size * 1.0, 0, 0], size * (0.62 if foe else 0.46), scale=(0.6, 1.25, 0.8), line='glut' + s)
    person.hair(k, h, 'haar', long=0.12, r=0.015, gap=0.013, back=0.6, down=0.7)
    roots, head = b.roots(b.scalp, 0.022), b.head_of('head')
    side = roots[(roots[:, 0] > head[0] - 0.02) & (np.abs(roots[:, 1]) > 0.075)]
    hero.hair(k, 'locken', 'haar', b, st, side, 0.27, r=0.013, back=-0.05, down=1.0, wave=0.014, curl=0.018)
    brow = roots[(roots[:, 0] > head[0] + 0.06) & (np.abs(roots[:, 1]) < 0.075)]
    hero.hair(k, 'stirn', 'haar', b, st, brow[::7], 0.13, r=0.008, back=-0.10, down=0.9, wave=0.010, curl=0.012)
    person.coat(k, h, 'stoff', 'stoff', 'stiefel')
    # Umhang im Ruecken, Kragen und Kapuze
    ash.drape(k, 'umhang', 'mantel', ash.around(k, 'chest', 0.215, 0.245, 0.13, -0.02, arc=(75, 285)), 1.02, st, rows=20, cols=34, rag=0.40, sway=0.05, tone=ash.folds(11, 0.0), out=-0.16, seed=8, holes=0.02)
    ash.hood(k, 'chest', 'mantel', [(0.27, 0.120, 0.120), (0.215, 0.155, 0.165), (0.165, 0.195, 0.205)], line='kragen', folds=9, lumpy=0.06, seed=3)
    ash.hood(k, 'head', 'mantel', [(0.300, 0.030, 0.030), (0.285, 0.105, 0.095), (0.225, 0.165, 0.150), (0.12, 0.190, 0.172), (0.00, 0.185, 0.170), (-0.10, 0.165, 0.165)], arc=(74, 286), line='kapuze', folds=6, lumpy=0.05, seed=5)
    # Brustpanzer mit Grat, Bauchplatten, Guertel und zerrissener Schoss
    ash.plate(k, 'chest', 'stahl', [(0.15, 0.195, 0.200), (0.06, 0.245, 0.235), (-0.06, 0.238, 0.228), (-0.17, 0.200, 0.200)], line='brust', thick=0.02, trim='kante', trim_r=0.009, beak=0.06)
    for i in range(2):
        ash.plate(k, 'waist', 'stahl', [(0.05 - 0.07 * i, 0.190 + 0.006 * i, 0.195 + 0.006 * i), (-0.03 - 0.07 * i, 0.198 + 0.006 * i, 0.202 + 0.006 * i)], line='bauch%d' % i, trim='kante', trim_rows=(1,), trim_r=0.007)
    ash.drape(k, 'schurz', 'stoff', ash.around(k, 'hips', 0.185, 0.208, 0.06, 0.0, arc=(-178, 178)), 0.46, st, rows=14, cols=40, rag=0.35, sway=0.02, tone=ash.folds(13, 0.0), out=0.03, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.080), 0.194, 0.026, line='guertel')
    k.ball('hips', 'kante', (0.215, 0, 0.080), 0.036, scale=(0.45, 1, 1), line='schnalle')
    # Grosse, kantige Schultern mit Stehkragen, geschobene Arme, Panzerhandschuhe, Beinschienen
    for s, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + s, 'stahl', (0, y * 0.030, 0.050), 0.142, scale=(1.05, 1, 0.78), rot=(y * -16, 0, 0), line='schulter' + s)
        ash.plate(k, 'arm_' + s, 'stahl', [(-0.045, 0.158, 0.154), (0.030, 0.146, 0.140)], loc=(0, y * 0.030, 0), rot=(y * -16, 0, 0), line='rand' + s, trim='kante', trim_rows=(0,), trim_r=0.011)
        for i in range(2):
            ash.plate(k, 'arm_' + s, 'stahl', [(-0.100 - 0.060 * i, 0.108 - 0.008 * i, 0.106 - 0.008 * i), (-0.030 - 0.060 * i, 0.096, 0.094)], loc=(0, y * 0.010, 0), rot=(y * -6, 0, 0),
                      line='geschiebe%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.007)
        ash.plate(k, 'fore_' + s, 'stahl', [(0.03, 0.082, 0.080), (-0.08, 0.076, 0.074), (-0.25, 0.058, 0.056)], line='schiene' + s, trim='kante', trim_r=0.008)
        ash.plate(k, 'shin_' + s, 'stahl', [(0.04, 0.092, 0.088), (-0.10, 0.092, 0.086), (-0.32, 0.070, 0.068)], line='beinschiene' + s, trim='kante', trim_r=0.008)
        k.ball('shin_' + s, 'stahl', (0.055, 0, 0.03), 0.070, scale=(0.7, 1, 1.05), line='knie' + s)
        k.ball('foot_' + s, 'stahl', (0.065, 0, -0.030), 0.105, scale=(1.45, 0.66, 0.60), line='schuh' + s)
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
    k.cyl('schwert', 'leder', (0, 0, -0.130), 0.020, 0.32, line='heft')
    k.ball('schwert', 'kante', (0, 0, -0.310), 0.036, scale=(1, 1, 1.35), line='knauf')
    rng = np.random.default_rng(7)
    for i in range(5 if foe else 3):  # Risse auf der Klinge, Kameraseite
        a = 0.14 + (0.20 if foe else 0.32) * i
        bolt(k, 'schwert', [((-1) ** j * rng.uniform(0.008, 0.028), -0.021, a + 0.058 * j) for j in range(5)], r=0.0085 if foe else 0.0065)
    # Violette Blitze ueber Ruestung
    marks = [('arm_r', (0, -0.030, 0.050), (0.156, 0.150, 0.118), [(-88, 48), (-66, 30), (-74, 12), (-50, -4)]),
             ('chest', (0.012, 0, 0.0), (0.262, 0.250, 0.235), [(-42, 30), (-26, 14), (-34, -4), (-14, -22)]),
             ('fore_r', (0, 0, -0.10), (0.088, 0.086, 0.150), [(-70, 45), (-40, 20), (-62, -10), (-34, -40)]),
             ('shin_l', (0, 0, -0.14), (0.102, 0.098, 0.200), [(-60, 45), (-30, 15), (-52, -10), (-28, -40)])]
    if foe:
        marks += [('arm_l', (0, 0.030, 0.050), (0.156, 0.150, 0.118), [(-10, 50), (14, 30), (0, 10), (22, -6)]),
                  ('chest', (0.012, 0, 0.0), (0.262, 0.250, 0.235), [(8, 34), (-4, 14), (14, 0), (2, -26)]),
                  ('fore_l', (0, 0, -0.10), (0.088, 0.086, 0.150), [(-50, 45), (-20, 20), (-42, -10), (-14, -40)]),
                  ('shin_r', (0, 0, -0.14), (0.102, 0.098, 0.200), [(-60, 45), (-30, 15), (-52, -10), (-28, -40)]),
                  ('hips', (0.012, 0, -0.04), (0.235, 0.255, 0.20), [(-50, 20), (-38, 0), (-52, -20), (-36, -45)])]
    for joint, at, radii, path in marks:
        void.crack(k, joint, at, radii, path, r=0.011 if foe else 0.008, mat='blitz')
    if foe:
        k.soft('rauch', '#121016', '#040405', light='#2c2638', rough=0.9)
        roots = [('chest', (-0.18, 0.16 * math.sin(i * 2.4), 0.10 - 0.05 * (i % 4)), (-0.55, 0.5 * math.sin(i * 1.7), 0.8), 0.34 + 0.05 * (i % 5)) for i in range(12)]
        roots += [('schwert', (0.02 * (-1) ** i, 0, 0.35 + 0.11 * i), (-0.35, 0.10, 0.9), 0.20 + 0.03 * (i % 3)) for i in range(8)]
        void.wisps(k, 'rauch', 'rauch', roots, st, radius=0.026)
    # Held: Klinge gesenkt. Waffe: Klinge erhoben, zum Schlag bereit.
    a, at = (38.0, np.array([0.44, -0.20, 1.10])) if foe else (120.0, np.array([0.48, -0.20, 0.92]))
    k.joints['schwert'].location = tuple(at)
    k.rot('schwert', a)
    u = np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))])
    r, l = at - 0.045 * u, at - 0.235 * u
    h.pose(P(person.STAND, hr=tuple(r), hl=tuple(l + [0, 0.02, 0]), twist=-14, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.09 if foe else -0.06, neck=-3.0, head=-4.0 if foe else -10.0))
