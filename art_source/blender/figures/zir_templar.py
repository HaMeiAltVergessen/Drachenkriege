"""Templer Ziraels: schwerer geweihter Stahl, geschlossener Topfhelm mit Goldkreuz und Strahlenkranz, grosser Dreiecksschild, Streitkolben mit Sonnenkopf."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import person
import soldier
import surface
import void
import zirael
from person import P

FILES = {'units/enemies/zir_templar': 0}
SETUP = dict(ppm=196.0)
PORTRAIT = (0.05, 0.0, 1.66, 0.72)
PAINT = surface.brush(fine=('strahl', 'sonnenring', 'niete', 'borte', 'ranke', 'loch'), quiet=('strahl', 'sonnenring', 'niete', 'ranke', 'loch'))


def great_helm(k, h):
    s, e = h.body.size, clan.eye_at(h)
    k.joint('helm', 'head', (e[0] - 0.080 * s, 0, e[2]))
    r = 0.142 * s
    ash.plate(k, 'helm', 'stahl', [(-0.170 * s, r * 0.90, r * 0.84), (-0.06 * s, r * 1.02, r * 0.96), (0.075 * s, r, r * 0.95), (0.140 * s, r * 0.82, r * 0.80), (0.160 * s, 0.004, 0.004)], line='helm', beak=0.10, thick=0.012)
    k.ring('helm', 'gold', (0, 0, -0.165 * s), r * 0.90, 0.010, line='helmrand')
    x = r * 1.10
    k.box('helm', 'gold', (x + 0.004, 0, 0.012 * s), (0.016, 0.034 * s, 0.330 * s), rot=(0, -3, 0), bevel=0.004, line='kreuz')  # Kreuz: senkrechte Schiene, Sehschlitze
    for y in (-1, 1):
        k.box('helm', 'loch', (r * 0.93, y * r * 0.48, 0.012 * s), (0.030, 0.098 * s, 0.020 * s), rot=(0, 0, y * 32), bevel=0, line='loch%d' % y)
        k.box('helm', 'gold', (r * 0.94, y * r * 0.48, 0.040 * s), (0.026, 0.120 * s, 0.018 * s), rot=(0, 0, y * 32), bevel=0.003, line='kreuz')
        k.box('helm', 'gold', (r * 0.95, y * r * 0.48, -0.016 * s), (0.026, 0.120 * s, 0.012 * s), rot=(0, 0, y * 32), bevel=0.003, line='kreuz')
        for i in range(6):
            k.ball('helm', 'loch', (r * (0.98 - 0.05 * (i % 2)), y * (0.040 + 0.028 * (i % 2)) * s, (-0.060 - 0.022 * (i // 2)) * s), 0.0075, line='loch')
    for i in range(9):  # Strahlen der Sonne als Kamm
        a = math.radians(-64 + 16 * i)
        long = 0.19 if i % 2 == 0 else 0.13
        void.rod(k, 'helm', 'gold', (-0.02 * s, 0.10 * s * math.sin(a), (0.075 + 0.075 * math.cos(a)) * s), (-0.05 * s, (0.10 + long) * s * math.sin(a), (0.075 + (0.075 + long) * math.cos(a)) * s), 0.015, 0.003, line='zacke%d' % (i % 2))


def shield(k):
    """Dreiecksschild: Purpur, Goldrand, Sonne."""
    k.joint('schild', 'root', (0, 0, 1))
    rows = []
    for z, w in ((-0.62, 1), (-0.50, 7), (-0.30, 14.5), (-0.05, 20.5), (0.20, 23), (0.42, 23.5), (0.50, 23)):
        rows.append((z, w))
    import bpy
    v, f, n = [], [], 11
    rad = 0.80
    for z, w in rows:
        for a in np.radians(np.linspace(-w, w, n)):
            v.append((rad * math.cos(a) - rad, rad * math.sin(a), z))
    for i in range(len(rows) - 1):
        f += [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for j in range(n - 1)]
    me = bpy.data.meshes.new('schild')
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new('schild', me)
    k.scene.collection.objects.link(o)
    k._finish(o, 'schild', 'purpur', (0, 0, 0), (0, 0, 0), 0, 'schild')
    d = o.modifiers.new('dick', 'SOLIDIFY')
    d.thickness, d.offset = 0.034, 0
    edge = [v[i * n] for i in range(len(rows) - 1, -1, -1)] + [v[i * n + n - 1] for i in range(len(rows))] + [v[(len(rows) - 1) * n + j] for j in range(n - 1, -1, -1)]
    ash.wulst(k, 'schild', 'gold', edge, 0.022, line='schildrand')
    k.joint('sonne_s', 'schild', (0, 0, 0.12))
    zirael.sun(k, 'sonne_s', 'gold', 0.030, 0.20, rays=16)
    for z in (0.40, -0.24, -0.38):
        k.box('schild', 'stahl', (0.022, 0, z), (0.018, 0.050, 0.050), rot=(45, 0, 0), bevel=0.006, line='raute')
    soldier.grip(k, 'schild', (-0.085, 0, 0.05))


def mace(k):
    k.joint('kolben', 'root', (0, 0, 1))
    void.rod(k, 'kolben', 'stahl', (0, 0, -0.16), (0, 0, 0.52), 0.0195, line='schaft')
    k.cyl('kolben', 'leder', (0, 0, -0.02), 0.024, 0.22, line='wicklung')
    k.ball('kolben', 'gold', (0, 0, -0.18), 0.034, line='knauf')
    k.cyl('kolben', 'gold', (0, 0, 0.36), 0.036, 0.03, line='zwinge')
    k.ball('kolben', 'gold', (0, 0, 0.55), 0.062, line='kern')
    for i in range(8):  # Schlagblaetter wie Sonnenstrahlen
        a = 45 * i
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ash.wulst(k, 'kolben', 'stahl', [(0.045 * c, 0.045 * s, 0.44), (0.110 * c, 0.110 * s, 0.50), (0.135 * c, 0.135 * s, 0.57), (0.085 * c, 0.085 * s, 0.64), (0.040 * c, 0.040 * s, 0.66)], 0.015, line='blatt%d' % (i % 2))
    void.rod(k, 'kolben', 'gold', (0, 0, 0.58), (0, 0, 0.76), 0.026, 0.002, line='spitze')


def build(k, variant):
    h = person.make(k, size=1.05)
    soldier.mats(k)
    surface.steel(k, 'stahl', '#a3a6aa', '#474039', '#ffffff', dents=0.25, amount=0.45)
    surface.cloth(k, 'weiss', '#d8cbad', '#75664a', '#fbf3dd', second='#54203f', soil=0.2, crease=0.25)
    k.soft('loch', '#0d0a08', '#040303', rough=0.9, spec=0.0)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    great_helm(k, h)
    person.coat(k, h, 'kette', 'kette', None)
    gear.boots(k, h, 'stahl', 'sohle', top=0.50)
    person.hands(k, h, 'stahl')
    person.cuirass(k, h, 'brust', 'stahl', hips + 0.08 * s, neck - 0.02)
    ash.plate(k, 'neck', 'stahl', [(0.065 * s, 0.118 * s, 0.118 * s), (0.005, 0.122 * s, 0.130 * s), (-0.045 * s, 0.155 * s, 0.182 * s)], loc=(0.012, 0, 0), line='halsberge', trim='gold', trim_rows=(2,), trim_r=0.009)
    front, t = gear.Front(h, 0.050), np.linspace(0, 1, 9)
    front.sun(k, 'gold', (0.0, neck - 0.215 * s), 0.105 * s, thick=0.0090)
    for y in (-1, 1):
        front.line(k, 'borte', 'gold', np.stack([y * 0.19 * s * t, neck + (-0.40 + 0.06 * t ** 2) * s], 1), 0.0095, tip=1.0)
        front.line(k, 'borte', 'gold', np.stack([y * 0.18 * s * t, neck + (-0.075 + 0.03 * t ** 2) * s], 1), 0.0095, tip=1.0)
        front.vine(k, 'gold', (y * 0.105 * s, neck - 0.330 * s), 0.048 * s, y)
    stripe = lambda u, q: (np.abs(q - 0.93) < 0.035) | (np.abs(u - 0.5) < 0.012)
    ash.drape(k, 'schurz', 'weiss', ash.around(k, 'hips', 0.200 * s, 0.222 * s, 0.05, 0.0, arc=(-178, 178)), 0.62 * s, st, rows=50, cols=110, rag=0.05, sway=0.03, tone=ash.folds(15, 0.99, stripe), out=0.10, seed=3)
    for i in range(2):  # Bauchreifen
        ash.plate(k, 'hips', 'stahl', [((0.055 - 0.070 * i) * s, (0.214 + 0.012 * i) * s, (0.234 + 0.012 * i) * s), ((0.140 - 0.070 * i) * s, (0.196 + 0.012 * i) * s, (0.214 + 0.012 * i) * s)], loc=(0.004, 0, 0), line='schoss%d' % i, trim='gold', trim_rows=(0,), trim_r=0.008)
    k.ring('hips', 'leder', (0.005, 0, 0.140 * s), 0.202 * s, 0.024, line='guertel')
    k.ball('hips', 'gold', (0.228 * s, 0, 0.135 * s), 0.045, scale=(0.5, 1, 1), line='schnalle')
    ash.drape(k, 'umhang', 'purpur', ash.around(k, 'chest', 0.190 * s, 0.240 * s, 0.25, -0.02, arc=(98, 262)), 1.16 * s, st, rows=44, cols=64, rag=0.10, sway=0.06, tone=ash.folds(11, 0.98, lambda u, q: np.abs(q - 0.95) < 0.02), out=-0.16, seed=8)
    for side, y in (('l', 1), ('r', -1)):
        at, tilt = (0, y * 0.030 * s, 0), (y * -14, 0, 0)
        k.ball('arm_' + side, 'stahl', (0, y * 0.028 * s, 0.050 * s), 0.142 * s, scale=(1.04, 1, 0.80), rot=tilt, line='schulter' + side)
        for i in range(3):
            r = (0.160 - 0.014 * i) * s
            ash.plate(k, 'arm_' + side, 'stahl', [((-0.050 - 0.058 * i) * s, r, r * 0.98), ((0.022 - 0.058 * i) * s, r * 0.88, r * 0.86)], loc=at, rot=tilt, line='geschiebe%d%s' % (i, side), trim='gold', trim_rows=(0,), trim_r=0.009 if i == 0 else 0.006)
        ash.wulst(k, 'arm_' + side, 'gold', [(0.11 * s * math.cos(a), y * 0.03 * s + 0.105 * s * math.sin(a), 0.135 * s) for a in np.linspace(0, 2 * math.pi, 17)], 0.008, line='schulterring' + side)
        k.ball('fore_' + side, 'stahl', (-0.02, 0, 0.0), 0.080 * s, line='ellbogen' + side)
        ash.plate(k, 'fore_' + side, 'stahl', [(-0.035 * s, 0.088 * s, 0.085 * s), (-0.10 * s, 0.076 * s, 0.074 * s), (-0.235 * s, 0.060 * s, 0.058 * s)], line='schiene' + side, trim='gold', trim_r=0.008)
        ash.plate(k, 'thigh_' + side, 'stahl', [(-0.37 * s, 0.090 * s, 0.086 * s), (-0.27 * s, 0.094 * s, 0.090 * s)], line='diechling' + side, trim='gold', trim_rows=(0,), trim_r=0.007)
        k.ball('shin_' + side, 'gold', (0.050 * s, 0, 0.02), 0.066 * s, scale=(0.7, 1, 1.1), line='knie' + side)
        ash.plate(k, 'shin_' + side, 'stahl', [(0.0, 0.092 * s, 0.088 * s), (-0.12 * s, 0.092 * s, 0.086 * s), (-0.35 * s, 0.066 * s, 0.064 * s)], line='beinschiene' + side, trim='gold', trim_r=0.008, beak=0.12)
    shield(k)
    mace(k)
    k.joints['kolben'].location = (0.24, -0.52, 1.10)
    k.rot('kolben', 12, roll=10)
    k.joints['schild'].location = (0.44, 0.24, 0.94)
    k.rot('schild', -4, twist=-8)
    h.pose(P(person.STAND, twist=-12, fr=(-0.20, 0, 0), fl=(0.22, 0, 0), z=-0.06))
    grasp.hold(h, 'r', 'kolben', -0.03, elbow=(-0.8, -0.6, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
