"""Besessener: ein Lebender, dem Harkims Wille durch die Adern laeuft. Verdreht, rasend, zwei Messer, zerrissenes Hemd."""
import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import hero
import person
import risen
import south
from aza_kevthar import Gaunt
from person import P

FILES = {'units/enemies/hrk_possessed': 0}
SETUP = dict(ppm=200.0)
PORTRAIT = (0.16, 0.0, 1.44, 0.66)
PAINT = south.paint(glow=('blick',), halo=0.45, fine=('zahn',))


def veins(h):
    b = h.body
    line = np.maximum(ash.cracks(b.v, 0.075, 0.0062, 7), 0.8 * ash.cracks(b.v, 0.045, 0.0038, 12))
    on = b.of['neck'] + b.of['chest'] + sum(b.of[j + q] for j in ('arm_', 'fore_', 'hand_') for q in 'lr')
    t = np.zeros((len(b.v), 3))
    for q, y in (('l', 1), ('r', -1)):
        hero.veins(b, t, b.bone['eye_' + q][0] + [0.02, y * 0.012, -0.012], reach=0.12, count=10, seed=6 + y, channel=2)
    return np.maximum(t[:, 2], 0.95 * line * np.clip(on, 0, 1))


def build(k, variant):
    def stuff(k):
        k.glow('blick', '#b45cff', 2.0)
        k.soft('hoehle', '#1a0808', '#050202')
    h = south.build(k, size=0.98, kind=Gaunt, skin=('#b08468', '#523228', '#dcb296'), mark='#5a2399', tone=veins, hair=('#2b211b', '#0a0706', '#62503f'), shave=0.6, mane=dict(sides=0.17, back=0.20, cap=0.12, brow=0.05, loose=60, swept=0.3), sleeves='kurz', bare=('hand_', 'fore_', 'foot_', 'toe_'), gaze=('blick', 0.55), stuff=stuff,
                    cut=lambda b: (b.n[:, 0] > 0.0) & (np.abs(b.v[:, 1] - 0.02) < 0.085 + 0.02 * np.sin(b.v[:, 2] * 60)) & (b.of['chest'] + b.of['waist'] + b.of['neck'] > 0.5), boots=None,
                    hemd=('#8c7b62', '#372b20', '#bda98a'), hose=('#5a3a30', '#1f100c', '#8c6252'))
    b, st = h.body, h.state
    south.robe(k, h, 'hemd', long=0.34, rx=0.156, ry=0.172, rag=0.8, holes=0.02, flare=0.4)
    south.sash(k, h, 'rot', z=0.095, r=0.156, buckle=None)
    for q in 'lr':
        risen.rags(k, h, 'arm_' + q, 'hemd', r=0.056, z=-0.20, long=0.14)
        risen.rags(k, h, 'shin_' + q, 'hose', r=0.060, z=-0.22, long=0.08)
        k.ring('fore_' + q, 'stahl', (0, 0, -0.205), 0.040, 0.011, line='schelle' + q)  # gerissene Fesseln
        for i in range(3):
            k.ring('fore_' + q, 'stahl', (0.045, 0, -0.225 - 0.030 * i), 0.016, 0.0055, rot=(90 * (i % 2), 90, 0), line='kettenglied')
    for n in ('mess_r', 'mess_l'):
        k.joint(n, 'root', (0, 0, 1))
        south.dagger(k, n, long=0.40, metal='kante', grip='dunkel', wide=0.027, bend=0.05)
    k.joints['mess_r'].location = (0.16, -0.60, 1.52)
    k.rot('mess_r', -8, roll=22)
    k.joints['mess_l'].location = (0.52, 0.34, 1.12)
    k.rot('mess_l', 78, roll=-12)
    h.pose(P(person.STAND, tilt=14, waist=8, chest=2, twist=-24, fr=(-0.34, 0, 0), fl=(0.32, 0.02, 0), z=-0.16, neck=-4, head=-14, turn=26))
    grasp.hold(h, 'r', 'mess_r', -0.040, elbow=(-0.3, -1.0, -0.2))
    grasp.hold(h, 'l', 'mess_l', -0.040, elbow=(-0.3, 0.9, 0.0))
