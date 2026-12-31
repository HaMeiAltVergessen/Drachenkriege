"""Grom Schwarzwasser nach dem gemalten Portraet: klein und breit, genietete Lederkapuze, brauner Bart mit drei Zoepfen, Turmschild, zwei Aexte, Krug am Guertel.
Held und Boss sind dasselbe Bild (Grom bleibt Grom). Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import person
import surface
import void
from person import P

FILES = {'units/heroes/gol_grom': 'held', 'units/enemies/gol_boss_grom': 'boss'}
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def mug(k, joint):
    k.cyl(joint, 'brett', (0, 0, 0), 0.058, 0.130, r2=0.052, verts=14, bevel=0.004, line='krug')
    for z in (-0.042, 0.040):
        k.ring(joint, 'stahl', (0, 0, z), 0.057, 0.008, line='krugband')
    ash.wulst(k, joint, 'brett', [(0.052, 0, 0.040), (0.100, 0, 0.034), (0.104, 0, -0.026), (0.054, 0, -0.038)], 0.010, line='henkel')


def build(k, variant):
    big, person.HEAD = person.HEAD, 1.34  # klein, aber breit
    h = clan.build(k, size=0.90, skin=('#c58667', '#653a2b', '#edb898'), hair=('#6b472b', '#24140b', '#a8794d'), pelt_=('#7a6a55', '#2a2017', '#c9bba2'), arms='kette', beard=0.15, head='', collar=0.15, long=0.13)
    person.HEAD = big
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    surface.leather(k, 'kapuze', '#5a4a36', '#1f1710', '#93805f')
    # Kapuze: Leder mit Nieten, vorn offen
    e = clan.eye_at(h)
    q = 1.34 / 1.16
    rows = [(e[2] + 0.165 * q, 0.012, 0.012, -0.03), (e[2] + 0.145 * q, 0.085, 0.080, -0.01), (e[2] + 0.095 * q, 0.140, 0.128, 0.0), (e[2] + 0.02 * q, 0.158, 0.146, 0.0), (e[2] - 0.08 * q, 0.150, 0.148, -0.01), (e[2] - 0.17 * q, 0.150, 0.165, -0.02)]
    rows = [(z, x * q * s, y * q * s, o) for z, x, y, o in rows]
    ash.hood(k, 'head', 'kapuze', rows, arc=(58, 302), thick=0.018, line='kapuze', folds=5, lumpy=0.05, seed=5)
    ash.hood(k, 'head', 'kapuze', [(z, x * 1.02, y, o) for z, x, y, o in rows[:3]], thick=0.018, line='kapuze', folds=5, lumpy=0.03, seed=5)
    for z, x, y, o in rows[2:5]:
        for a in range(70, 300, 24):
            k.ball('head', 'kante', (o + (x + 0.012) * math.cos(math.radians(a)), (y + 0.012) * math.sin(math.radians(a)), z), 0.0105, line='niete')
    # Bartzoepfe mit Ringen
    chin = e + np.array([0.012, 0, -0.185 * q * s])
    for i, (y, long, r) in enumerate(((0.0, 0.27, 0.036), (-0.072, 0.20, 0.025), (0.072, 0.20, 0.025))):
        gear.braid(k, 'haar', corpse.on(k, 'head', (chin[0] + 0.045 - 0.028 * abs(i > 0), y, chin[2] + 0.03)), st, long, r=r, ring='kante', seed=5 + i)
    clan.straps(k, h)
    front = gear.Front(h, 0.046)
    for j in range(4):  # genietete Plaettchen
        for y in (-0.105, -0.035, 0.035, 0.105):
            front.line(k, 'platte%d%d' % (j, y * 200), 'stahl', [(y - 0.028, neck - 0.215 - 0.062 * j), (y + 0.028, neck - 0.215 - 0.062 * j)], 0.026, flat=0.25, tip=1.0, steps=6)
    clan.pauldrons(k, h, mat='leder', r=0.136, count=3)
    for i, y in enumerate((-0.150, 0.150)):  # Tasche, Krug
        if i == 0:
            k.box('hips', 'leder', (0.115, y * 1.15, 0.030), (0.095, 0.060, 0.115), rot=(0, 0, -58), bevel=0.016, line='tasche')
            k.box('hips', 'kante', (0.135, y * 1.32, 0.030), (0.030, 0.012, 0.030), rot=(0, 0, -58), bevel=0.003, line='schnalle_t')
    k.joint('krug', 'hips', (-0.015, -0.265, 0.00))
    k.rot('krug', 0, roll=-6, twist=-100)
    mug(k, 'krug')
    k.joint('ruecken', 'chest', (-0.215, 0.04, 0.02))  # zweite Axt auf dem Ruecken
    k.rot('ruecken', -4, roll=26)
    clan.axe(k, 'ruecken', long=0.52, grip=0.22, reach=0.19, high=0.14)
    clan.tower_shield(k, high=1.00, wide=0.60)
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=0.50, grip=0.14, reach=0.20, high=0.15, r=0.021)
    k.joints['axt'].location = (0.20, -0.50, 0.90)
    k.rot('axt', 22, roll=14)
    k.joints['schild'].location = (0.42, 0.25, 0.72)
    k.rot('schild', -5, twist=-6)
    h.pose(P(person.STAND, twist=-10, fr=(-0.20, 0, 0), fl=(0.24, 0, 0), z=-0.09, neck=-2, head=-4))
    grasp.hold(h, 'r', 'axt', -0.03, elbow=(-0.8, -0.6, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
