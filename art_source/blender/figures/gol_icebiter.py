"""Eisbeisser, Klippenspringer aus Iskors Clan: Weiss und Eisblau, helle Fellkapuze, langer Speer zum Stoss gesenkt, Steigeisen."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import person
import surface
import void
from gol_spear_thrower import spear
from person import P

FILES = {'units/enemies/gol_icebiter': 0}
SETUP = dict(ppm=214.0)
PORTRAIT = (0.05, 0.0, 1.56, 0.66)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def fur_hood(k, h):
    """Lederkapuze mit dickem hellem Pelzrand ums Gesicht."""
    e, s = clan.eye_at(h), h.body.size
    rows = [(0.165, 0.012, 0.012, -0.03), (0.145, 0.085, 0.080, -0.01), (0.095, 0.136, 0.124, 0.0), (0.02, 0.152, 0.140, -0.004), (-0.08, 0.148, 0.146, -0.012), (-0.17, 0.150, 0.165, -0.02)]
    rows = [(e[2] + z * s, x * s, y * s, o) for z, x, y, o in rows]
    ash.hood(k, 'head', 'kapuze', rows, arc=(56, 304), thick=0.018, line='kapuze', folds=5, lumpy=0.05, seed=5)
    ash.hood(k, 'head', 'kapuze', [(z, x * 1.02, y, o) for z, x, y, o in rows[:3]], thick=0.018, line='kapuze', folds=5, lumpy=0.03, seed=5)
    a = np.linspace(-0.62, math.pi + 0.62, 150)  # Oval um das Gesicht
    rng = np.random.default_rng(3)
    c = np.stack([e[0] - 0.012 + 0.030 * np.sin(a) + rng.uniform(-0.024, 0.014, 150), 0.122 * s * np.cos(a), e[2] - 0.022 + 0.142 * s * np.sin(a)], 1)
    way = np.stack([0.75 + 0 * a, 1.0 * np.cos(a), 0.9 * np.sin(a)], 1) + rng.normal(0, 0.25, (150, 3))
    clan.fur_rim(k, 'fell_k', 'head', c, way, 0.085, r=0.0080, seed=4)


def stuff(k):
    surface.cloth(k, 'wams', '#6d8494', '#22303a', '#a9c0ce', soil=0)
    surface.cloth(k, 'hose', '#5c5f63', '#1f2124', '#93989e', soil=0.4)
    surface.leather(k, 'leder', '#7d7163', '#2d261e', '#bdb09b')


def build(k, variant):
    h = clan.build(k, size=0.97, head='', arms='wams', beard=0.050, hair=('#b7a076', '#554427', '#eedfb4'), pelt_=('#b9bfc4', '#5a656e', '#ffffff'), cloth=('#7fa9bd', '#28414e', '#c6e2ee'), collar=0.11, long=0.10, stuff=stuff)
    surface.leather(k, 'kapuze', '#8a7a64', '#352a1e', '#c4b397')
    fur_hood(k, h)
    clan.straps(k, h, cross=False)
    for q, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'arm_' + q, 'leder', [(-0.120, 0.092, 0.090), (-0.040, 0.100, 0.098), (0.030, 0.092, 0.090), (0.070, 0.055, 0.055)], loc=(0, y * 0.012, 0), rot=(y * -12, 0, 0), line='schulter' + q, trim='sohle', trim_rows=(0,), trim_r=0.007)
        for x in (0.02, 0.07, 0.12):  # Steigeisen
            for w in (-1, 1):
                void.rod(k, 'foot_' + q, 'stahl', (x, w * 0.038, -0.070), (x + 0.008, w * 0.050, -0.100), 0.0085, 0.002, line='steigeisen')
    for i, a in enumerate((-70, -48, 48)):  # Haken und Seil fuer die Klippen
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        void.rod(k, 'hips', 'stahl', (0.215 * c, 0.235 * d, 0.07), (0.225 * c, 0.245 * d, -0.06), 0.0095, 0.002, line='haken%d' % i)
    for i in range(4):
        k.ring('hips', 'leder', (0.02, 0.235, 0.0 - 0.006 * i), 0.066 - 0.004 * i, 0.010, rot=(90, 8 * i, 0), line='seil_h')
    k.joint('speer', 'root', (0, 0, 1))
    spear(k, 'speer', -0.80, 0.82)
    for z in (-0.32, 0.18):
        for i in range(5):
            k.ring('speer', 'leder', (0, 0, z - 0.06 + 0.030 * i), 0.0165, 0.005, rot=(0, 16, 0), line='heft')
    k.joints['speer'].location = (0.22, -0.20, 1.12)
    k.rot('speer', 76, twist=16)
    h.pose(P(person.STAND, twist=-26, tilt=5, waist=4, chest=3, fr=(-0.32, 0, 0), fl=(0.34, 0, 0), z=-0.15, turn=16, neck=0, head=-8))
    grasp.both(h, 'speer', -0.32, 0.18, elbow_r=(-0.8, -0.7, 0.0), elbow_l=(-0.2, 0.8, -0.5))
