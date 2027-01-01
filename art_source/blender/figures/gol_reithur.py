"""Reithur ej gor nach dem gemalten Portraet: alt, breit und fett, vernarbtes Gesicht mit zerschundenem rechten Auge, gelbe Augen, Bartzoepfe, Schuppenpanzer, Knochen im Fell, runder Holzschild.
Held und Boss sind dasselbe Bild. Portraet ist gemalt, daher kein PORTRAIT."""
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

FILES = {'units/heroes/gol_reithur': 'held', 'units/enemies/gol_boss_reithur': 'boss'}
SETUP = dict(ppm=218.0)
PAINT = surface.brush(fine=clan.FINE + ('schuppe', 'knochen'), quiet=clan.QUIET)


class Old(person.Giant):
    """Dicker Leib, kraeftige Glieder."""
    LIMBS = dict(arm=1.16, fore=1.14, thigh=1.18, shin=1.12)
    WIDE = 0.040


def scars(b):
    e, head = b.bone['eye_r'][0], b.head_of('head')
    w = b.v[:, 1:] - [0, e[2]]
    cut = np.zeros(len(w), bool)
    for p, q in (((-0.055, 0.075), (-0.040, -0.050)), ((-0.080, 0.020), (-0.020, -0.012)), ((-0.075, -0.035), (-0.030, -0.030)), ((-0.010, 0.060), (0.060, 0.082)), ((0.030, 0.035), (0.075, 0.055)), ((0.050, -0.025), (0.082, -0.045))):
        p, d = np.array(p), np.array(q) - p
        u = np.clip((w - p) @ d / (d @ d), 0, 1)
        cut |= np.linalg.norm(w - p - u[:, None] * d, axis=1) < 0.0040
    sore = 0.55 * np.exp(-(((b.v[:, 1:] - e[1:]) ** 2).sum(1)) / 0.026 ** 2)
    return np.where((b.of['head'] > 0.5) & (b.v[:, 0] > head[0]), np.maximum(0.75 * cut, sore), 0.0)


def tusk(k, at, turn, long=0.13):
    """Knochen mit Lederband, steckt im Fellkragen."""
    key = 'zier%d' % len(k.joints)
    k.joint(key, 'chest', at)
    k.rot(key, 0, roll=turn)
    void.rod(k, key, 'knochen', (0, 0, long * 0.45), (0, 0, -long * 0.55), 0.0135, 0.003, line='knochen', verts=8)
    for y in (-1, 1):
        k.ball(key, 'knochen', (0, y * 0.013, long * 0.50), 0.0165, line='knochen')
    k.cyl(key, 'leder', (0, 0, 0.0), 0.020, 0.030, line='knochenband')


def build(k, variant):
    h = clan.build(k, size=0.97, skin=('#bd8468', '#5c3426', '#e4b394'), hair=('#4f4a45', '#1b1816', '#b1aaa1'), pelt_=('#54463a', '#1a130e', '#96846f'), cloth=('#3f3d33', '#14130e', '#6f6b58'),
                   arms='kette', beard=0.115, sides=0.0, back=0.15, collar=0.09, long=0.11, paint=scars, kind=Old, belt=-0.050, mark='#8e3226')
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    k.glow('gelb', '#e8b83a', 0.85)
    person.gaze(k, h, 'gelb', 0.44)
    surface.steel(k, 'schuppen', '#5f5a55', '#2c1d14', '#c3bcb0', dents=0.3, scale=9, amount=0.8)
    e = clan.eye_at(h)
    for y, long, r in ((0.0, 0.20, 0.030), (-0.062, 0.16, 0.021), (0.062, 0.16, 0.021)):
        gear.braid(k, 'haar', corpse.on(k, 'head', (e[0] + 0.030 - 0.026 * (y != 0), y, e[2] - 0.150)), st, long, r=r, ring='kante', seed=int(6 + y * 100))
    clan.scales(k, h, 'schuppen', hips + 0.17, neck - 0.09, wide=0.20, off=0.046)
    front = gear.Front(h, 0.066)
    front.line(k, 'riemen', 'leder', [(-0.19, neck - 0.09), (0.02, neck - 0.27), (0.20, hips + 0.20)], 0.022, flat=0.35, tip=1.0, steps=40)
    front.buckle(k, 'schnalle_r', 'kante', (0.005, neck - 0.26), -42, wide=0.026, high=0.034)
    clan.pauldrons(k, h, r=0.140, count=3)
    k.ball('chest', 'stahl', (0.250, -0.125, 0.185), 0.050, scale=(0.40, 1, 1), line='fibel')
    tusk(k, (0.262, -0.105, 0.235), 24)
    tusk(k, (0.262, 0.135, 0.205), -38)
    for i in range(5):  # Knochen am Guertel
        a = math.radians(-64 + 32 * i)
        void.rod(k, 'hips', 'knochen', (0.262 * math.cos(a), 0.275 * math.sin(a), 0.060), (0.268 * math.cos(a), 0.280 * math.sin(a), -0.035), 0.0110, 0.003, line='knochen', verts=7)
    clan.round_shield(k, r=0.42, paint=None)
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=0.60, grip=0.16, reach=0.22, high=0.17, r=0.022)
    k.joints['axt'].location = (0.20, -0.56, 0.96)
    k.rot('axt', 20, roll=12)
    k.joints['schild'].location = (0.46, 0.28, 0.92)
    k.rot('schild', -5, twist=-6)
    h.pose(P(person.STAND, twist=-10, fr=(-0.20, 0, 0), fl=(0.24, 0, 0), z=-0.07, neck=0, head=-2))
    grasp.hold(h, 'r', 'axt', -0.04, elbow=(-0.8, -0.6, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
