"""Russritter (Welt 1, Tempel von Xy, Elite): leere, verrusste Plattenruestung. Niemand steckt mehr darin, nur die Glut, die ihn verbrannt hat; sie scheint
aus Visier und Fugen. Versengter Wappenrock mit dem Auge von Xy, Zweihaender. Linker Arm frei: er zeigt auf Murum."""
import math

import numpy as np

import ash
import corpse
import husk
from husk import P, blend, flow, loop

SETUP = dict(pixel=2, height=2.4, yaw=32.0)
COLORS, KEEP, FINISH = 48, ash.COAL, ash.finish(ash.EMBER, form=0.6)
H = {}
LONG = 1.42  # Klinge


def mats(k):
    ash.light(k, key=4.8, rim=4.6, warm=True)
    k.metal('stahl', '#46464a', dirt='#141214', edge='#8f8a82', dirt_amount=0.75, scale=5, metallic=0.30, rough=0.62)
    k.metal('stahl2', '#323135', dirt='#0f0d0f', edge='#6c6763', dirt_amount=0.7, scale=6, metallic=0.25, rough=0.70)
    k.metal('bronze', '#6d6238', dirt='#3a5548', edge='#d3ac5c', dirt_amount=0.5, scale=14, metallic=0.5, rough=0.4)
    k.metal('klinge', '#56545a', dirt='#1a1517', edge='#d0ccc6', dirt_amount=0.6, scale=4, metallic=0.6, rough=0.35)
    k.soft('leder', '#3a2820', '#110b09', light='#59402f', rough=0.7)
    ash.coal(k, 'innen', scale=8, amount=0.55)
    k.soft('rock', '#5a2620', '#190b0a', light='#7d3a2d', second='#b58a3c', ao=0.06, rough=0.95, spec=0.05, tone=True)
    k.soft('mantel', '#2c2828', '#0c0a0b', light='#484140', second='#120e0e', ao=0.06, rough=0.95, spec=0.05, tone=True)
    k.glow('glut', '#ff9a3c', 1.0)
    ash.coal(k, 'glut2', scale=11, amount=0.75)
    for m in ('stahl', 'stahl2', 'klinge'):
        ash.dent(k, m)


def limb(k, s, y):
    """Arm und Bein aus Schalen; in den Gelenken Glut."""
    a, f, h, t, n, o = ('%s_%s' % (j, s) for j in ('arm', 'fore', 'hand', 'thigh', 'shin', 'foot'))
    # Schulter: drei Geschuebe uebereinander
    for i in range(3):
        k_z, r = 0.075 - 0.075 * i, 0.155 - 0.014 * i
        ash.plate(k, a, 'stahl', [(k_z - 0.075, r * 1.02, r * 1.0), (k_z - 0.02, r * 1.0, r * 0.98), (k_z + 0.045, r * 0.80, r * 0.80), (k_z + 0.075, r * 0.40, r * 0.42)], loc=(0, y * 0.025, 0),
                  rot=(y * -14, 0, 0), line='schulter%d%s' % (2 - i, s), trim='bronze' if i == 2 else None, trim_rows=(0,), trim_r=0.012)
    ash.plate(k, a, 'stahl2', [(-0.10, 0.092, 0.092), (-0.18, 0.086, 0.086), (-0.27, 0.074, 0.074)], line='oberarm' + s)
    k.ball(f, 'glut2', (0, 0, 0.0), 0.062, line='ellglut' + s)
    k.ball(f, 'stahl', (-0.022, 0, 0.0), 0.080, scale=(0.85, 1.05, 0.95), line='ellbogen' + s)
    k.cyl(f, 'stahl', (-0.115, 0, 0.0), 0.030, 0.10, rot=(0, -90, 0), r2=0.002, line='dorn' + s)
    ash.plate(k, f, 'stahl', [(-0.055, 0.082, 0.082), (-0.14, 0.088, 0.086), (-0.26, 0.066, 0.064)], line='unterarm' + s, trim='bronze', trim_rows=(0,), trim_r=0.009)
    ash.plate(k, h, 'stahl', [(0.07, 0.092, 0.092), (0.0, 0.066, 0.064), (-0.05, 0.062, 0.058)], line='stulpe' + s)
    # Panzerhandschuh: Handruecken, Finger
    k.box(h, 'stahl2', (0.0, 0, -0.085), (0.085, 0.075, 0.10), top=(0.9, 0.9), bevel=0.02, line='hand' + s)
    # Bein
    ash.plate(k, t, 'stahl2', [(0.02, 0.128, 0.118), (-0.16, 0.122, 0.112), (-0.34, 0.100, 0.094), (-0.44, 0.088, 0.086)], line='schenkel' + s)
    k.ball(n, 'glut2', (0.0, 0, 0.0), 0.076, line='knieglut' + s)
    k.ball(n, 'stahl', (0.040, 0, 0.005), 0.088, scale=(0.85, 1.0, 1.15), line='knie' + s)
    k.ball(n, 'bronze', (0.108, 0, 0.005), 0.030, scale=(0.6, 1, 1), line='kniebuckel' + s)
    ash.plate(k, n, 'stahl', [(-0.075, 0.098, 0.094), (-0.18, 0.104, 0.096, -0.012), (-0.34, 0.080, 0.076), (-0.50, 0.070, 0.066)], line='schiene' + s, beak=0.14, trim='bronze', trim_rows=(0,), trim_r=0.009)
    k.box(o, 'stahl2', (0.075, 0, -0.030), (0.30, 0.125, 0.085), top=(0.72, 0.75), bevel=0.02, line='schuh' + s)
    k.box(o, 'stahl', (0.03, 0, 0.018), (0.16, 0.115, 0.07), top=(0.65, 0.8), bevel=0.02, line='rist' + s)
    k.box(o, 'stahl', (0.205, 0, -0.045), (0.12, 0.10, 0.055), top=(0.4, 0.8), rot=(0, 8, 0), bevel=0.015, line='spitze' + s)


def fingers(k, joint, y, grip):
    """Finger des Handschuhs: um das Heft (grip) oder zeigend (nur Zeigefinger lang)."""
    out = []
    for i in range(4):
        long = not grip and i == 0
        yy = 0.030 - 0.020 * i if y > 0 else -0.030 + 0.020 * i
        if long:
            out.append(k.cyl(joint, 'stahl', (0.034, 0.0, -0.20), 0.016, 0.15, r2=0.010, verts=8, line='zeig' + joint))
        else:
            out.append(k.box(joint, 'stahl', (0.030 - 0.004 * i, yy, -0.145 + 0.006 * i), (0.085, 0.019, 0.045), rot=(0, 20, 0), bevel=0.008, line='finger%d%s' % (i, joint)))
    out.append(k.box(joint, 'stahl', (0.055, -y * 0.035, -0.095), (0.035, 0.03, 0.08), bevel=0.01, line='daumen' + joint))
    return out


def build(k):
    mats(k)
    h = H['h'] = husk.Husk(k, stretch=dict(arm=1.05, fore=1.05), size=1.10)
    st = h.state
    st.update(hot=1.0)
    # Rumpf: Harnisch mit Grat, darunter Geschuebe; dazwischen glimmt es
    k.ball('chest', 'glut2', (0.03, 0, -0.02), 0.165, scale=(0.9, 1.05, 0.5), line='brustglut')
    k.ball('waist', 'innen', (0.02, 0, 0.04), 0.15, scale=(0.9, 1.05, 1.2), line='bauch')
    ash.plate(k, 'chest', 'stahl', [(-0.02, 0.150, 0.172, 0.01), (0.06, 0.196, 0.215, 0.015), (0.16, 0.212, 0.245, 0.01), (0.25, 0.180, 0.235, 0.0), (0.32, 0.120, 0.170, 0.0), (0.345, 0.095, 0.115, 0.01)],
              line='harnisch', beak=0.10, square=2.3, trim='bronze', trim_rows=(0, 5), trim_r=0.012)
    for i in range(3):
        z = -0.005 - 0.062 * i
        ash.plate(k, 'waist', 'stahl2', [(z + 0.085, 0.142 + 0.006 * i, 0.165 + 0.006 * i, 0.01), (z + 0.03, 0.150 + 0.008 * i, 0.176 + 0.008 * i, 0.01)], line='bauch%d' % i, thick=0.016)
    for i in range(4):  # Beckenschurz
        z, r = 0.02 - 0.062 * i, 0.165 + 0.020 * i
        ash.plate(k, 'hips', 'stahl' if i % 2 else 'stahl2', [(z + 0.05, r * 0.92, r * 1.10), (z - 0.03, r * 1.02, r * 1.20)], line='schurz%d' % i, thick=0.016, trim='bronze' if i == 3 else None, trim_rows=(1,), trim_r=0.010)
    k.ring('hips', 'leder', (0, 0, 0.085), 0.172, 0.022, line='riemen')
    # Halsberge und Helm mit Kreuzvisier; innen nur Glut
    ash.plate(k, 'neck', 'stahl2', [(-0.06, 0.135, 0.150), (0.03, 0.100, 0.110), (0.10, 0.092, 0.098)], line='halsberge', trim='bronze', trim_rows=(0,), trim_r=0.010)
    k.cyl('head', 'glut', (0.030, 0, 0.115), 0.098, 0.12, line='glutkopf')
    ash.plate(k, 'head', 'stahl', [(-0.065, 0.085, 0.082, 0.045), (-0.02, 0.118, 0.106, 0.035), (0.085, 0.132, 0.116, 0.030)], line='visier', beak=0.30, thick=0.018)
    ash.plate(k, 'head', 'stahl', [(0.118, 0.134, 0.118, 0.030), (0.19, 0.126, 0.114, 0.022), (0.255, 0.090, 0.086, 0.010), (0.285, 0.020, 0.020, 0.0)], line='glocke', beak=0.12, thick=0.018, trim='bronze', trim_rows=(0,), trim_r=0.011)
    ash.plate(k, 'head', 'stahl2', [(0.07, 0.136, 0.120, 0.028), (0.14, 0.136, 0.120, 0.028)], arc=(48, 312), line='nacken', thick=0.018)
    k.box('head', 'bronze', (0.176, 0, 0.045), (0.02, 0.016, 0.13), rot=(0, 6, 0), bevel=0.004, line='nasal')
    for s in (-1, 1):  # Atemloecher
        for i in range(3):
            k.ball('head', 'glut2', (0.142 - 0.018 * i, s * (0.052 + 0.016 * i), 0.012), 0.0085, line='atem')
    # Kamm aus Bronze, hinten abgebrochen
    a = np.radians(np.linspace(38, 150, 16))
    ash.blade(k, 'head', 'bronze', np.stack([0.012 + 0.140 * np.cos(a), 0.135 + 0.165 * np.sin(a)], 1), np.stack([0.055 * np.sin(np.linspace(0.3, 2.6, 16)) * (1 + 0.35 * (np.arange(16) % 3 == 0)), np.full(16, 0.02)], 1), thick=0.012, line='kamm')
    limb(k, 'r', -1)
    limb(k, 'l', 1)
    fingers(k, 'hand_r', -1, True)
    H['zeig'], H['greif'] = fingers(k, 'hand_l', 1, False), fingers(k, 'hand_l', 1, True)
    # Wappenrock vorn mit dem Auge, versengter Mantel hinten
    rim = [corpse.on(k, 'hips', (0.235 * math.cos(q), 0.262 * math.sin(q), 0.02)) for q in np.radians(np.linspace(-78, 42, 9))]

    def front(u):
        p = np.array([f() for f in rim])
        return np.stack([np.interp(u, np.linspace(0, 1, 9), p[:, i]) for i in range(3)], 1)

    def tone(u, t):
        eye = ash.eye_of_xy(u, t, at=(0.42, 0.34), size=(0.34, 0.15))
        edge = (np.abs(u - 0.5) > 0.44) * 0.9
        return 0.6 * corpse.ramp(-np.cos(9 * math.pi * u), 0.2, 0.9) * (eye < 0.2), 0.2 * corpse.ramp(np.cos(9 * math.pi * u), 0.4, 1), np.maximum(eye, edge) * (1 - corpse.ramp(t, 0.6, 0.85))
    ash.drape(k, 'rock', 'rock', front, 0.92, st, rows=26, cols=26, rag=0.34, sway=0.05, tone=tone, seed=4, out=0.06)
    a, b = corpse.on(k, 'chest', (-0.130, -0.235, 0.265)), corpse.on(k, 'chest', (-0.130, 0.235, 0.265))
    mid = corpse.on(k, 'chest', (-0.235, 0.0, 0.25))

    def back(u):
        u = u[:, None]
        return (1 - u) ** 2 * a() + 2 * u * (1 - u) * (2 * mid() - (a() + b()) / 2) + u ** 2 * b()
    ash.drape(k, 'mantel', 'mantel', back, 1.42, st, rows=22, cols=24, rag=0.42, sway=0.09, tone=lambda u, t: (0.7 * corpse.ramp(-np.cos(11 * math.pi * u), 0.1, 0.9), 0.4 * corpse.ramp(np.cos(11 * math.pi * u), 0.4, 1), corpse.ramp(t, 0.45, 0.9)), seed=9, out=-0.22, holes=0.02)
    # Zweihaender
    k.joint('schwert', 'root', (0, 0, 1.0))
    n = 26
    z = np.linspace(0.10, LONG, n)
    half = np.interp(z, [0.10, 0.2, LONG - 0.16, LONG], [0.062, 0.066, 0.050, 0.003])
    ash.blade(k, 'schwert', 'klinge', np.stack([0 * z, z], 1), np.stack([half, half], 1), thick=0.017, line='klinge', notch=0.35)
    k.box('schwert', 'innen', (0, 0, 0.50), (0.020, 0.040, 0.72), bevel=0.004, line='hohlkehle')
    k.box('schwert', 'bronze', (0, 0, 0.085), (0.44, 0.045, 0.045), top=(1.0, 1), bevel=0.012, line='parier')
    for s in (-1, 1):
        k.ball('schwert', 'bronze', (s * 0.225, 0, 0.085), 0.034, line='parierknauf%d' % s)
    k.cyl('schwert', 'leder', (0, 0, -0.11), 0.021, 0.36, line='heft')
    k.ball('schwert', 'bronze', (0, 0, -0.315), 0.046, scale=(1, 0.8, 1), line='knauf')
    on = corpse.on
    joints = [on(k, j) for j in ('chest', 'neck', 'arm_r', 'fore_r', 'shin_r', 'shin_l', 'waist')]
    ash.flakes(k, 'funken', 'glut', lambda: [q() + [0, -0.16, 0.04] for q in joints], st, count=9, size=0.010, rise=0.8, seed=8)
    k.haze = lambda: dict(puffs=h.feet(0.17, 1.1), phase=st['phase'], color=ash.DUST)


# sword = (x, y, z, Winkel): Griffpunkt der rechten Hand und Richtung der Klinge (0 = oben, 90 = vorn, 180 = unten); two = linke Hand am Heft
STAND = dict(x=0.0, z=-0.05, tilt=3.0, waist=5.0, chest=6.0, twist=-6.0, neck=4.0, head=-6.0, nod=0.0, al=(16.0, 24.0, 12.0), er=(-0.7, -0.6, 0.1), el=(-0.7, 0.6, 0.1),
             fr=(-0.24, 0.0, 0.0), fl=(0.24, 0.0, 0.0), hand=0.0, sword=(0.44, -0.22, 1.43, 177.0), two=1.0, point=0.0, look=1.0, hot=1.0)
S = lambda **kw: P(STAND, **kw)


def pose(k, p):
    h = H['h']
    x, y, z, a = p['sword']
    a = math.radians(a)
    way = np.array([math.sin(a), 0.0, math.cos(a)])
    grip = np.array([x, y, z])
    q = dict(p, hr=tuple(grip - way * 0.02 + (0, -0.02, 0)))
    if p['two'] > 0.5:
        q['hl'] = tuple(grip - way * 0.19 + (0, 0.02, 0))
    k.joints['schwert'].location = tuple(grip)
    k.rot('schwert', math.degrees(a))
    for n, on in (('zeig', p['point'] > 0.5), ('greif', p['point'] <= 0.5)):
        for o in H[n]:
            o.hide_render = not on
    k.set_glow('glut', p['hot'])
    for m in ('glut2', 'innen'):
        ash.set_hot(k, m, p['hot'])
    h.state['rock'] = p.get('rock', 0.0)  # Knie schiebt den Wappenrock vor
    h.pose(q)


DRAG = dict(two=0.0, sword=(-0.12, -0.42, 0.98, 233.0))


def walk():
    """Schwer: das Schwert schleift hinter ihm her."""
    out = []
    for i in range(8):
        q, a = i / 8, 2 * math.pi * i / 8

        def foot(s):
            s %= 1.0
            return (0.25 - 0.50 * s / 0.64, 0.0, 0.0) if s < 0.64 else (-0.25 + 0.50 * (s - 0.64) / 0.36, 0.10 * math.sin(math.pi * (s - 0.64) / 0.36), 12.0)
        out.append(S(z=-0.07 + 0.025 * math.cos(2 * a), tilt=8, waist=8, roll=2.5 * math.sin(a), fr=foot(q), fl=foot(q + 0.5), al=(20 + 18 * math.cos(a), 34, 12), wind=0.35, rock=0.42,
                     two=0.0, sword=(-0.14, -0.42, 0.98 + 0.02 * math.cos(2 * a), 233 + 1.5 * math.cos(2 * a))))
    return flow(out)


LIFT = S(x=-0.10, tilt=-2, waist=0, chest=-4, twist=-26, head=2, sword=(-0.05, -0.34, 1.55, -30.0))
HIGH = S(x=-0.14, z=-0.03, tilt=-7, waist=-6, chest=-8, twist=-14, head=10, sword=(-0.10, -0.12, 2.18, -62.0), fr=(-0.34, 0, 0), wind=-0.1, hot=1.0)
SMASH = S(x=0.14, z=-0.24, tilt=16, waist=22, chest=14, twist=10, head=-34, sword=(0.92, -0.10, 0.86, 112.0), fr=(-0.44, 0.03, 16), fl=(0.44, 0, 0), wind=0.9)
SIDE = S(x=-0.06, z=-0.10, tilt=2, waist=4, twist=-40, sword=(-0.24, -0.42, 1.20, -78.0), fr=(-0.32, 0, 0), fl=(0.28, 0, 0))
SLASH = S(x=0.12, z=-0.16, tilt=12, waist=14, chest=10, twist=30, head=-22, sword=(0.86, -0.20, 1.28, 80.0), fr=(-0.40, 0.03, 14), fl=(0.40, 0, 0), wind=0.8)
ACCUSE = S(tilt=2, waist=2, chest=2, twist=-20, neck=2, head=-6, hl=(0.92, 0.14, 1.98), el=(-0.2, 0.3, -1.0), point=1.0, two=0.0, sword=(0.16, -0.46, 1.40, 185.0))
BROKEN = S(x=-0.06, z=-0.34, tilt=8, waist=26, chest=22, neck=20, head=8, two=0.0, sword=(0.46, -0.34, 0.96, 132.0), al=(40, 14, 16), fr=(-0.44, 0.03, 30), fl=(0.34, 0, 0), hot=0.35)
HURT = S(x=-0.10, tilt=-9, waist=-4, chest=-4, twist=-10, head=8, nod=12, two=0.0, al=(36, 44, 36), sword=(0.24, -0.46, 1.12, 40.0), wind=-0.4)
ACCUSES = {n: P(ACCUSE, hl=(0.92 - 0.10 * abs(z - 1.98), 0.14, z), head=h) for n, z, h in (('up', 2.36, -20), ('mid', 1.98, -6), ('down', 1.50, 10))}
KNEEL = P(BROKEN, z=-0.52, waist=34, chest=28, head=24, sword=(0.52, -0.34, 0.74, 118.0), fr=(-0.56, 0.06, 50), hot=0.12, look=0.0)
PACKAGES = {
    'idle': loop([(0, S()), (1.5, S(z=-0.065, waist=7, chest=8, head=-2, hot=0.8)), (3.0, S())], 3.0),
    'walk': walk(),
    'wuchtschlag': flow([LIFT, HIGH, P(HIGH, x=-0.17, tilt=-10, hot=1.5), SMASH, P(SMASH, z=-0.27, wind=0.3), P(SMASH, z=-0.24, wind=0.0), blend(SMASH, S(), 0.6)], 0.8),
    'klingenhieb': flow([blend(S(), SIDE, 0.6), P(SIDE, hot=1.3), SLASH, P(SLASH, wind=0.3, twist=36), blend(SLASH, S(), 0.6)], 0.7),
    'accuse': flow([blend(P(S(), two=0.0, al=(20, 24, 12)), P(ACCUSE, point=0.0, hl=None, al=(56, 20, 6)), 0.6)] + [q for n in ('up', 'mid', 'down') for q in (ACCUSES[n], P(ACCUSES[n], z=-0.06, hot=0.8))], 0.6),
    'parry_broken': flow([HURT, blend(HURT, BROKEN, 0.6), BROKEN, P(BROKEN, z=-0.36, waist=29, hot=0.5)], 0.6),
    'hurt_death': flow([HURT, P(BROKEN, hot=0.5), KNEEL, P(KNEEL, hot=0.03, fade=0.34), P(KNEEL, hot=0.0, fade=0.66)], 0.8),
}
STILLS = [S(), walk()[2], HIGH, SMASH, SIDE, SLASH, ACCUSE, BROKEN]
