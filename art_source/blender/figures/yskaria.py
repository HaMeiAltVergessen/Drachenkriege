"""Yskaria nach dem gemalten Portraet: Kriegspriesterin, rote Zoepfe mit Metallringen, weisses Schultertuch, Kettenhemd, Waffenrock halb weiss, halb purpurn mit
goldener Sonne, zwei Flammberge gekreuzt auf dem Ruecken. Ueber ihrer Hand steht die Heilflamme: Gold mit rotem Rand. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import corpse
import gear
import hero
import person
import surface
from person import P

FILES = {'units/heroes/zir_mender': 'held'}
PAINT = dict(brush=5.0, bristle=0.06, lines=0.42, mute=0.04, contrast=1.08, rest=0.30, form=0.50, sharp=0.50, deep=(0.105, 0.070, 0.085), touch=2.2, glow=('flamme',), halo=0.9,
             fine=('haut', 'augapfel', 'pupille', 'glut', 'flamme', 'sonne', 'strahl', 'schnalle', 'zopf', 'fibel', 'borte', 'nieten'),
             quiet=('haar', 'seiten', 'nacken', 'lose', 'stirn', 'flamme', 'sonnenring', 'strahl', 'borte', 'nieten', 'augapfel', 'pupille', 'glut', 'schaft', 'schuh', 'heft'))
SKIN = ('#d8a184', '#7d4335', '#f4cdb2')


def hem(at=0.90, wide=0.035, teeth=26):
    """Goldstickerei nahe am Saum: Band mit Zacken."""
    def stain(u, t):
        wave = at - 0.035 + 0.022 * np.abs(((u * teeth) % 1) * 2 - 1)
        return np.maximum(np.abs(t - at) < wide * 0.35, np.abs(t - wave) < wide * 0.30) * 1.0
    return stain


def build(k, variant):
    h = person.make(k, size=0.96, skin=SKIN[0], shade=SKIN[1], light=SKIN[2], kind=person.Woman)
    hero.skin(k, *SKIN, dead='#5f9db8')  # zweite Hautfarbe = Kriegsbemalung
    surface.studio(k)
    surface.cloth(k, 'weiss', '#c9bda6', '#6d5d4c', '#f3ecdc', second='#b8862e')
    surface.cloth(k, 'umhang', '#b7a98f', '#574839', '#e6dcc6', second='#a87c30', soil=0.75, worn=0.7)
    surface.cloth(k, 'purpur', '#6e1a34', '#260812', '#a8334f', second='#c8963a', dirt='#3a2026')
    surface.cloth(k, 'hose', '#4a3d32', '#1c1511', '#75624f', soil=0.4)
    surface.leather(k, 'leder', '#5b361f', '#24130a', '#94623a')
    surface.leather(k, 'sohle', '#2c1f17', '#120b07', '#4d392b')
    surface.mail(k, 'kette')
    surface.steel(k, 'stahl', '#a2a5ad', '#4c4038', '#f1f0ea')
    surface.steel(k, 'klinge', '#b9bcc4', '#5c5a5e', '#ffffff', dents=0.15, amount=0.3)
    surface.steel(k, 'gold', '#cf9a3e', '#5e3b16', '#ffe59c', dents=0.25, scale=14)
    surface.locks(k, 'haar', '#8e2c14', '#360d08', '#cf5c2a')
    k.glow('iris', '#3f9dff', 1.3)
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    b.palm = (0.0, 0.85)
    # Kriegsbemalung: gezackte Streifen ueber und unter dem rechten Auge
    x, y, z = b.v.T
    eye = b.bone['eye_r'][0]
    dy, dz = y - eye[1], z - eye[2]
    over = (dz > 0.024) & (dz < 0.090) & (np.abs(dy + 0.10 * (dz - 0.05)) < 0.017 - 0.10 * np.abs(dz - 0.050) + 0.004 * np.sin(dz * 320))
    under = (dz < -0.014) & (dz > -0.062) & (np.abs(dy + 0.004) < 0.0085)
    b.tone[:, 2] = np.where((over | under) & (b.of['head'] > 0.5) & (x > b.head_of('head')[0]), 0.80, 0.0)
    person.face(k, h, keep=b.of['hand_l'] + b.of['hand_r'] > 0.45)
    person.gaze(k, h, 'iris', 0.40)
    gear.mane(k, h, 'haar', sides=0.24, back=0.30, cap=0.13)
    for i, side in enumerate((-1, 1)):
        gear.braid(k, 'haar', corpse.on(k, 'head', (0.092, side * 0.120, -0.015)), st, 0.37, r=0.036, ring='stahl', seed=3 + i)
    # Kettenhemd; unter dem Waffenrock ausgespart, damit nichts durchsticht
    under = (np.abs(y) < 0.125) & (x > 0.03) & (z > hips + 0.12) & (z < neck - 0.06)
    person.coat(k, h, 'kette', 'hose', None, cut=under)
    gear.boots(k, h, 'leder', 'sohle', top=0.84, cuff='leder', straps='sohle', buckle='stahl')
    ash.plate(k, 'neck', 'kette', [(0.060, 0.090, 0.088), (0.010, 0.090, 0.092), (-0.040, 0.125, 0.140)], loc=(0.010, 0, 0), arc=(16, 344), line='halskette', trim='leder', trim_rows=(0,), trim_r=0.007)
    ash.drape(k, 'kettenrock', 'kette', ash.around(k, 'hips', 0.168, 0.190, 0.08, 0.0, arc=(-179, 179)), 0.40, st, rows=14, cols=60, rag=0.03, sway=0.012, out=0.02, seed=2)
    # Waffenrock: rechte Haelfte (zur Kamera) weiss, linke purpurn
    for name, mat, arc in (('rock_r', 'weiss', (-66, 0)), ('rock_l', 'purpur', (0, 66))):
        left = arc[1] > 0
        person.cuirass(k, h, 'brust' + name, mat, hips + 0.08, neck - 0.03, push=0.050, side=1 if left else -1, wide=0.150)

        def stain(u, t, left=left):
            edge = u if left else 1 - u  # 0 = Mitte
            r, a = np.hypot(edge * 0.245, (t - 0.32) * 0.80), np.arctan2((t - 0.32) * 0.80, edge * 0.245)
            ring = np.abs(r - 0.070) < 0.012
            ray = (r > 0.092) & (r < 0.165) & (np.cos(12 * a + 0.9 * np.sin((r - 0.088) * 100)) > 0.0 + 0.9 * (r - 0.088) / 0.075)
            border = (np.abs(edge - 0.93) < 0.030)
            return np.maximum(ring | ray | border, hem(0.93)(u, t))
        ash.drape(k, name, mat, ash.around(k, 'hips', 0.206, 0.212, 0.12, 0.0, arc=arc), 0.80, st, rows=120, cols=60, rag=0.10, sway=0.035, tone=ash.folds(5, 0.98, stain), out=0.15, seed=5 if left else 8)
    front = gear.Front(h, 0.060)
    for side in (-1, 1):
        t = np.linspace(0, 1, 8)
        front.line(k, 'borte%d' % side, 'gold', np.stack([side * (0.120 - 0.012 * t), neck - 0.11 - (neck - 0.11 - hips - 0.14) * t], 1), 0.0055, tip=1.0)
    # Gekreuzte Gurte mit Schnallen, Guertel
    belt = gear.Front(h, 0.072)
    for side in (-1, 1):
        belt.off = 0.070 + 0.008 * (side < 0)
        belt.line(k, 'gurt%d' % side, 'leder', [(side * 0.165, neck - 0.100), (side * 0.03, neck - 0.265), (-side * 0.110, hips + 0.150)], 0.021, flat=0.30, tip=1.0, steps=40)
    belt.buckle(k, 'schnalle', 'stahl', (0.0, neck - 0.300), 38, wide=0.027, high=0.031)
    k.ring('hips', 'leder', (0.0, 0, 0.115), 0.190, 0.024, line='guertel')
    k.box('hips', 'stahl', (0.214, 0, 0.115), (0.016, 0.070, 0.066), bevel=0.006, line='schnalle_g')
    k.box('hips', 'leder', (0.220, 0, 0.115), (0.016, 0.040, 0.036), bevel=0.003, line='schnalle_i')
    k.box('hips', 'leder', (0.120, -0.175, 0.045), (0.085, 0.055, 0.105), rot=(0, 0, -55), bevel=0.016, line='tasche')
    # Umhang und Schultertuch mit Stickerei und Fibel
    ash.hood(k, 'chest', 'weiss', [(0.372, 0.108, 0.102), (0.325, 0.158, 0.178), (0.272, 0.196, 0.250)], line='kragen', folds=7, lumpy=0.10, seed=3)
    ash.drape(k, 'tuch', 'weiss', ash.around(k, 'chest', 0.196, 0.262, 0.286, 0.015, arc=(-178, 178), n=25), 0.165, st, rows=24, cols=110, rag=0.30, sway=0.03, tone=ash.folds(17, 0.98, hem(0.62, 0.16, 40)), out=0.03, seed=4)
    ash.drape(k, 'umhang', 'umhang', ash.around(k, 'chest', 0.175, 0.245, 0.25, -0.02, arc=(86, 274)), 1.14, st, rows=40, cols=64, rag=0.24, sway=0.07, tone=ash.folds(9, 0.98, hem(0.92, 0.03, 30)), out=-0.13, seed=8, holes=0.006)
    k.ball('chest', 'gold', (0.236, -0.060, 0.262), 0.036, scale=(0.35, 1, 1), line='fibel')
    k.ring('chest', 'gold', (0.243, -0.060, 0.262), 0.027, 0.005, rot=(0, 90, 0), line='fibelring')
    for s, side in (('l', 1), ('r', -1)):
        at, tilt = (0, side * 0.018, 0), (side * -14, 0, 0)
        k.ball('arm_' + s, 'stahl', (0, side * 0.018, 0.022), 0.108, scale=(1.05, 1, 0.80), rot=tilt, line='schulter' + s)
        ash.plate(k, 'arm_' + s, 'gold', [(-0.062, 0.124, 0.120), (-0.022, 0.117, 0.113)], loc=at, rot=tilt, line='rand' + s, thick=0.010)
        gear.rivets(k, 'arm_' + s, 'stahl', -0.042, 0.127, 0.123, range(-150, 180, 30), 0.0085, at, tilt)
        for i, mat in enumerate(('stahl', 'stahl', 'leder')):
            r = 0.100 - 0.005 * i
            ash.plate(k, 'arm_' + s, mat, [(-0.112 - 0.046 * i, r, r), (-0.056 - 0.046 * i, r - 0.012, r - 0.012)], line='geschiebe%d%s' % (i, s), trim=mat, trim_rows=(0,), trim_r=0.005)
            gear.rivets(k, 'arm_' + s, 'stahl', -0.088 - 0.046 * i, r, r, (-100, -20, 60), 0.0075)
        ash.plate(k, 'fore_' + s, 'stahl', [(-0.02, 0.066, 0.064), (-0.12, 0.060, 0.058), (-0.225, 0.048, 0.046)], line='schiene' + s, trim='gold', trim_r=0.0065)
        for q in (-0.075, -0.165):
            k.ring('fore_' + s, 'leder', (0, 0, q), 0.064 + 0.09 * (q + 0.07), 0.0085, line='armriemen' + s)
        ash.plate(k, 'shin_' + s, 'stahl', [(0.045, 0.086, 0.080), (-0.02, 0.092, 0.086), (-0.29, 0.066, 0.064)], arc=(-100, 100), line='beinschiene' + s, trim='gold', trim_r=0.0065, beak=0.12)
        # Flammberge gekreuzt auf dem Ruecken: Griffe ueber den Schultern, Klingen ragen seitlich am Umhang vorbei
        name = 'flammberg_' + s
        k.joint(name, 'chest', (-0.215 - 0.035 * (side > 0), side * 0.215, 0.300))
        gear.flamberge(k, name, 'klinge', 'stahl', 'leder')
        k.joints[name].rotation_euler = (math.radians(180 - side * 40), math.radians(11), 0)
    # Heilflamme ueber der linken Hand
    k.joint('segen', 'root', (0.41, 0.19, 1.225))
    gear.flame(k, 'segen', (0, 0, 0), high=0.34, wide=0.080)
    h.pose(P(person.STAND, hr=(0.10, -0.36, 0.88), hl=(0.36, 0.20, 1.18), el=(-0.3, 0.7, -0.3), twist=4, fr=(-0.14, 0, 0), fl=(0.16, 0, 0), z=-0.03, neck=-2.0, head=-4.0, turn=-4.0, hand=10.0))
