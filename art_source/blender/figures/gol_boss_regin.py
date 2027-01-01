"""Regin Skorrisson nach dem gemalten Portraet: glattes dunkles Haar, gestutzter Bart, falsches Laecheln, schwerer Pelzumhang mit Wolfsspange aus Silber, Halsberge, poliertes Kettenhemd,
schlankes Schwert. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import hero
import person
import surface
import void
from person import P

FILES = {'units/enemies/gol_boss_regin': 0}
PAINT = surface.brush(fine=clan.FINE + ('spange', 'gravur'), quiet=clan.QUIET + ('gravur',))


def clasp(k, at, turn):
    """Silberne Wolfsspange: Scheibe mit Knoten, Wolfskopf nach aussen."""
    k.joint('spange', 'chest', at)
    k.rot('spange', -14, twist=turn)
    k.cyl('spange', 'silber', (0, 0, 0), 0.046, 0.016, rot=(0, 90, 0), verts=20, line='spange')
    for a in range(0, 360, 60):
        q = math.radians(a)
        k.ring('spange', 'silber', (0.011, 0.020 * math.cos(q), 0.020 * math.sin(q)), 0.018, 0.0042, rot=(0, 90, 0), line='spange_k')
    k.ball('spange', 'silber', (0.010, -0.058, 0.008), 0.026, scale=(0.7, 1.15, 0.9), line='spange_w')
    k.ball('spange', 'silber', (0.012, -0.088, -0.002), 0.014, scale=(0.8, 1.5, 0.8), line='spange_w')
    for z in (0.0, 0.016):
        void.rod(k, 'spange', 'silber', (0.004, -0.044, 0.026 + z * 0.3), (0.0, -0.032 + z, 0.058), 0.010, 0.001, line='spange_o')


def build(k, variant):
    h = clan.build(k, size=1.0, skin=('#c38f72', '#603c2c', '#eabf9f'), hair=('#231c1a', '#090606', '#5d4f49'), pelt_=('#4b3524', '#160d07', '#8f6d4c'), cloth=('#26262b', '#08080a', '#4b4c55'),
                   arms='kette', chest='kette', beard=0.026, head='', collar=0, skirt=False, left='locker')
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    surface.steel(k, 'silber', '#b9bdc4', '#4d4a4c', '#ffffff', dents=0.1, scale=14, amount=0.35)
    surface.cloth(k, 'umhang', '#232326', '#070708', '#46474e', second='#6d5a3a', soil=0.35)
    # Zurueckgekaemmt, glatt, bis zum Nacken
    gear.tint(person.crop(k, 'haar', b, b.roots(b.scalp, 0.0088), 0.15, 0.0066, 1.3, 0.25), 1)
    gear.tint(hero.hair(k, 'nacken', 'haar', b, st, clan._nape(b), 0.20, r=0.0075, back=0.08, down=1.0, wave=0.006, curl=0.004, seed=9), 3)
    ash.drape(k, 'kettenrock', 'kette', ash.around(k, 'hips', 0.186, 0.208, 0.06, 0.0, arc=(-179, 179)), 0.34, st, rows=14, cols=60, rag=0.03, sway=0.012, out=0.02, seed=2)
    ash.plate(k, 'neck', 'leder', [(0.075, 0.094, 0.092), (0.010, 0.092, 0.094)], loc=(0.010, 0, 0), line='kragen_l', trim='sohle', trim_rows=(0,), trim_r=0.006)
    ash.plate(k, 'neck', 'silber', [(0.030, 0.112, 0.114), (-0.030, 0.140, 0.165), (-0.090, 0.186, 0.200)], loc=(0.010, 0, 0), arc=(-78, 78), line='halsberge', trim='silber', trim_r=0.0065, beak=0.12)
    gear.rivets(k, 'neck', 'kante', -0.070, 0.184, 0.196, range(-60, 61, 20), 0.0070, (0.010, 0, 0))
    front = gear.Front(h, 0.060)
    front.line(k, 'riemen', 'leder', [(-0.165, neck - 0.075), (0.0, neck - 0.130), (0.165, neck - 0.160)], 0.022, flat=0.32, tip=1.0, steps=40)
    k.ball('chest', 'silber', (0.240, 0.140, 0.165), 0.028, scale=(0.4, 1, 1), line='knopf')
    # Umhang vorn offen, Pelz am Kragen und an beiden Kanten
    ash.drape(k, 'umhang', 'umhang', ash.around(k, 'chest', 0.195, 0.290, 0.235, -0.01, arc=(62, 298)), 1.26, st, rows=54, cols=96, rag=0.10, sway=0.07, tone=ash.folds(13, 0.98), out=-0.12, seed=8)
    gear.tint(clan.pelt(k, 'kragen', b, 0.125, 0.080, gap=0.0092, r=0.0056), 8)
    for i, (z, x, y) in enumerate(((0.200, 0.200, 0.290), (0.130, 0.214, 0.312))):
        gear.tint(clan.fur(k, 'fell_u%d' % i, 'chest', st, [(z, x, y)], (58, 302), 110, 0.105, radius=0.0060, seed=6 + i), 5 + i)
    for y, a in ((-1, 300), (1, 60)):
        for i in range(17):
            gear.tint(clan.fur(k, 'fell_v%d' % y, 'chest', st, [(0.06 - 0.064 * i, 0.228 + 0.001 * i, 0.305 - 0.001 * i)], (a - 9, a + 9), 11, 0.105, radius=0.0060, seed=30 + i), i)
    clasp(k, (0.268, -0.120, 0.235), -28)
    # Schlankes Schwert mit Gravur
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'klinge', 'silber', 'leder', long=0.96, wide=0.036, hilt=0.18, guard=0.125, thick=0.015)
    for i in range(5):
        k.ring('schwert', 'leder', (0, 0, 0.012 - 0.030 * i), 0.0195, 0.0050, rot=(0, 16, 0), line='heft')
    for i in range(6):
        a = np.linspace(0, math.pi, 7)
        ash.wulst(k, 'schwert', 'stahl', np.stack([0.013 * np.sin(a) * (-1) ** i, 0 * a - 0.0165, 0.11 + 0.055 * i + 0.055 * a / math.pi], 1), 0.0034, line='gravur')
    k.joints['schwert'].location = (0.30, -0.46, 0.98)
    k.rot('schwert', 118, roll=-4)
    h.pose(P(person.STAND, twist=4, chest=-3, fr=(-0.12, 0, 0), fl=(0.18, 0, 0), z=-0.03, neck=-2, head=-3, turn=-6))
    grasp.hold(h, 'r', 'schwert', -0.045, elbow=(-0.5, -0.9, 0.0))
    grasp.turn(h, 'l', (0.30, 0.42, 1.06), (0.80, 0.25, 0.05), (0.20, -0.50, 0.85), elbow=(-0.5, 0.9, 0.0))
