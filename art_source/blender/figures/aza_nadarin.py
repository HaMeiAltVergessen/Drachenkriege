"""Nadarin nach dem gemalten Portraet: schwarzes Haar im losen Zopf, goldene Ohrringe, Narben, brauner Ledermantel voller Wurfmesser, helles Hemd, Messer in der erhobenen Hand. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import person
import south
import surface
import void
from person import P

FILES = {'units/heroes/aza_nadarin': 0}
PAINT = south.paint(fine=('messer',), quiet=('messer',))


def knife(k, joint, a, b, wide=0.011):
    """Kleines Wurfmesser mit Ringknauf von a (Ring) nach b (Spitze)."""
    a, b = np.array(a, float), np.array(b, float)
    m = a + (b - a) * 0.42
    void.rod(k, joint, 'dunkel', tuple(a), tuple(m), 0.0085, line='messer')
    void.rod(k, joint, 'klinge', tuple(m), tuple(b), wide, 0.001, line='messer', verts=4)
    k.ball(joint, 'kante', tuple(a), 0.011, line='messer')


def build(k, variant):
    h = south.build(k, size=0.96, kind=person.Woman, skin=('#b27c59', '#553223', '#e2b18c'), mark='#dca08c', tone=lambda h: south.face_cuts(h, (((-0.012, -0.012), (0.014, -0.022)), ((-0.050, -0.028), (-0.034, -0.046)), ((0.046, -0.020), (0.040, -0.044))), 0.0032),
                    mane=dict(sides=0.07, back=0.26, cap=0.13, brow=0.05, loose=46, swept=0.65), left='griff', right='griff', hemd=('#b5a789', '#574a36', '#e9ddc2'), hose=('#3b302a', '#130e0b', '#695a4e'), tuch=('#7a2f26', '#2a0d09', '#ae5a46'),
                    leder=('#5f3b23', '#1f0f07', '#996a41'), boot_top=0.95)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    st['wind'] = 0.10
    surface.cloth(k, 'mantel', '#5b3c25', '#1e1009', '#93683f', second='#8c6334', dirt='#6a3a26', soil=0.3, worn=0.7)
    # Ledermantel: Ruecken, Schoesse, Aermel, Revers
    south.cape(k, h, 'mantel', long=1.18, arc=(62, 298), rag=0.10, out=-0.16, rx=0.150, ry=0.205, z=0.235, border=(0.95,))
    ash.garment(k, 'mantel_o', 'mantel', b, (b.of['chest'] + b.of['waist'] + sum(b.of[j + q] for j in ('arm_', 'fore_') for q in 'lr') > 0.55) & ~((b.n[:, 0] > 0.2) & (np.abs(b.v[:, 1]) < 0.062)) & (b.v[:, 2] < neck + 0.01), None, rounds=16, push=0.036)
    ash.plate(k, 'neck', 'mantel', [(0.055, 0.100, 0.118), (-0.035, 0.104, 0.128)], arc=(55, 305), loc=(0.0, 0, 0), line='kragen_m', thick=0.018)
    front = gear.Front(h, 0.052)
    for y in (-1, 1):
        front.line(k, 'revers%d' % y, 'mantel', [(y * 0.060, neck - 0.03), (y * 0.092, neck - 0.12), (y * 0.070, neck - 0.24), (y * 0.055, hips + 0.15)], 0.030, flat=0.35, tip=0.8, steps=40)
        front.off += 0.018
        for i in range(3):  # je drei Messer am Revers
            z = neck - 0.105 - 0.070 * i
            p = [(y * 0.112, z + 0.026), (y * 0.072, z - 0.006)]
            front.line(k, 'messer_g', 'dunkel', p, 0.0075, tip=1.0)
            front.line(k, 'messer_k', 'klinge', [p[1], (y * 0.040, z - 0.032)], 0.0105, flat=0.4, tip=0.05)
        front.off -= 0.018
    for q in 'lr':
        ash.plate(k, 'fore_' + q, 'mantel', [(-0.150, 0.056, 0.055), (-0.215, 0.064, 0.063)], line='aufschlag' + q, trim='bronze', trim_rows=(0,), trim_r=0.006)
    south.sash(k, h, 'tuch', z=0.115, r=0.160)
    k.ring('hips', 'leder', (0.01, 0, 0.050), 0.178, 0.018, rot=(6, 8, 0), line='messergurt')
    for a in (-74, -58, -42, -8, 10, 28):  # Dolche am Guertel
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        knife(k, 'hips', (0.192 * c, 0.204 * d, 0.085), (0.205 * c, 0.216 * d, -0.090), 0.015)
    e = clan.eye_at(h)
    for y in (-1, 1):
        k.ring('head', 'gold', (e[0] - 0.088, y * 0.092 * s, e[2] - 0.085), 0.028, 0.0050, rot=(90, 0, 24 * y), line='creole%d' % y)
    gear.braid(k, 'haar', corpse.on(k, 'head', (-0.055, -0.060, -0.03)), st, 0.44, r=0.034, ring='bronze', seed=4, lean=(0.02, -0.16))
    south.beads(k, h, 'gold', south.loop(h, 0.045, 0.11), r=0.007, count=20, off=0.036)
    k.joint('wurf', 'root', (0, 0, 1))
    south.dagger(k, 'wurf', long=0.28, metal='bronze', grip='dunkel', wide=0.020, bend=0.02)
    k.joint('dolch', 'root', (0, 0, 1))
    south.dagger(k, 'dolch', long=0.34, metal='bronze', grip='dunkel', wide=0.024, bend=0.09)
    k.joints['wurf'].location = (-0.02, -0.46, 1.62)
    k.rot('wurf', -38, roll=8)
    k.joints['dolch'].location = (0.34, 0.34, 1.08)
    k.rot('dolch', 64, roll=-10)
    h.pose(P(person.STAND, twist=-22, tilt=1, fr=(-0.26, 0, 0), fl=(0.26, 0, 0), z=-0.085, neck=2, head=-2, turn=18))
    grasp.hold(h, 'r', 'wurf', -0.040, elbow=(-0.2, -1.0, -0.2))
    grasp.hold(h, 'l', 'dolch', -0.040, elbow=(-0.6, 0.8, -0.1))
