"""Iskor Hvitur dautha nach dem gemalten Portraet: weisses Haar mit duennen Zoepfen, kurzer Bart, Schulterplatten, gestepptes Leder, Fell; Speer wurfbereit, Bogen und Koecher auf dem Ruecken.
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

FILES = {'units/heroes/gol_iskor': 'held', 'units/enemies/gol_boss_iskor': 'boss'}
SETUP = dict(ppm=208.0)
PAINT = surface.brush(fine=clan.FINE + ('naht',), quiet=clan.QUIET + ('naht',))


def great_spear(k, joint, low=-0.74, high=0.36):
    """Schwerer Wurfspeer mit langem Blatt, umwickelter Tuelle und Lederbaendern."""
    void.rod(k, joint, 'holz', (0, 0, low), (0, 0, high), 0.0185, line='schaft', verts=10)
    q = np.array([0.0, 0.06, 0.16, 0.38, 0.75, 1.0])
    half = np.array([0.40, 0.80, 1.0, 0.86, 0.46, 0.02]) * 0.056
    ash.blade(k, joint, 'klinge', np.stack([0 * q, high + 0.05 + q * 0.36], 1), np.stack([half, half], 1), thick=0.018, line='klinge')
    k.cyl(joint, 'stahl', (0, 0, high + 0.02), 0.027, 0.11, line='tuelle')
    for i in range(7):
        k.ring(joint, 'leder', (0, 0, high - 0.055 - 0.022 * i), 0.0205, 0.0065, rot=(0, 18 if i % 2 else -18, 0), line='wicklung')
    for i in range(5):
        k.ring(joint, 'leder', (0, 0, -0.07 + 0.035 * i), 0.0185, 0.0055, rot=(0, 16, 0), line='heft')


def bow(k, joint):
    """Entspannter Bogen: geschwungene Arme, umwickelter Griff, Sehne."""
    t = np.linspace(-1, 1, 21)
    p = np.stack([0.17 * (1 - t ** 2) - 0.07 * np.clip(np.abs(t) - 0.72, 0, 1) * 3.0, 0 * t, 0.62 * t], 1)
    for i in range(20):
        void.rod(k, joint, 'holz', tuple(p[i]), tuple(p[i + 1]), 0.021 - 0.011 * abs(t[i]), 0.021 - 0.011 * abs(t[i + 1]), line='bogen', verts=8)
    for z in (-0.40, -0.05, 0.0, 0.05, 0.40):
        i = int(np.argmin(np.abs(p[:, 2] - z)))
        k.ring(joint, 'leder', tuple(p[i]), 0.021, 0.008, line='bogenband')
    void.rod(k, joint, 'sehne', tuple(p[0]), tuple(p[-1]), 0.0035, line='sehne')


def build(k, variant):
    h = clan.build(k, size=1.03, skin=('#c79377', '#65402f', '#edc3a6'), hair=('#c9c5bb', '#6d6963', '#ffffff'), pelt_=('#75624c', '#271c13', '#bda88b'), cloth=('#4b4a3f', '#17170f', '#7f7d69'),
                   arms='wams', left='offen', beard=0.055, sides=0.26, back=0.30, collar=0.13, long=0.12)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    k.soft('sehne', '#b7a67d', '#5c4f36')
    k.soft('feder', '#d9d4c8', '#7d766a', light='#ffffff', rough=0.8)
    e = clan.eye_at(h)
    for y, long, r in ((-0.118, 0.34, 0.026), (0.118, 0.30, 0.022)):
        gear.braid(k, 'haar', corpse.on(k, 'head', (e[0] - 0.035, y, e[2] - 0.055)), st, long, r=r, ring='kante' if y < 0 else None, seed=6)
    front = gear.Front(h, 0.040)
    for i in range(-3, 4):  # Steppnaehte im Harnisch
        for d in (-1, 1):
            t = np.linspace(0, 1, 8)
            pts = np.stack([np.clip(0.062 * i + d * 0.16 * (t - 0.5), -0.165, 0.165), neck - 0.12 - 0.30 * t], 1)
            front.line(k, 'naht', 'sohle', pts, 0.0042, tip=1.0)
    clan.straps(k, h, off=0.052)
    clan.pauldrons(k, h, r=0.130, count=4)
    k.joint('koecher', 'chest', (-0.215, -0.110, 0.02))
    k.rot('koecher', -8, roll=20)
    k.cyl('koecher', 'leder', (0, 0, 0.02), 0.058, 0.50, r2=0.070, verts=16, line='koecher')
    for z in (-0.20, 0.05, 0.255):
        k.ring('koecher', 'sohle', (0, 0, z), 0.064 + 0.014 * z, 0.0085, line='koecherband')
    for i in range(6):
        a = 2 * math.pi * i / 6
        x, y = 0.035 * math.cos(a), 0.035 * math.sin(a)
        void.rod(k, 'koecher', 'holz', (x, y, 0.20), (x * 1.5, y * 1.5, 0.46), 0.0065, line='pfeil')
        for r in (0, 120, 240):
            c, d = math.cos(math.radians(r + 40 * i)), math.sin(math.radians(r + 40 * i))
            k.box('koecher', 'feder', (x * 1.42 + 0.014 * c, y * 1.42 + 0.014 * d, 0.415), (0.030, 0.0045, 0.105), rot=(0, 0, r + 40 * i), bevel=0.001, line='feder%d' % i)
    k.joint('bogen', 'chest', (-0.250, 0.055, 0.05))
    k.rot('bogen', -4, roll=-24, twist=90)
    bow(k, 'bogen')
    k.joint('speer', 'root', (0, 0, 1))
    great_spear(k, 'speer')
    k.joints['speer'].location = (-0.34, -0.58, 1.78)
    k.rot('speer', 70, twist=-4)
    h.pose(P(person.STAND, twist=-32, tilt=-3, waist=-2, chest=-2, fr=(-0.32, 0, 0), fl=(0.32, 0, 0), z=-0.11, turn=26, neck=4, head=0))
    grasp.hold(h, 'r', 'speer', 0.0, elbow=(-0.5, -0.9, -0.2))
    grasp.turn(h, 'l', (0.50, 0.26, 1.34), (0.95, -0.05, 0.10), (0.0, -0.3, -0.95), elbow=(-0.2, 0.8, -0.4))
