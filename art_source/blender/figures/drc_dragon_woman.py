"""Die Frau vom Isnef nach dem gemalten Portraet: nasses schwarzes Haar, eisblaue Augen ohne Pupille, Schuppen an Hals und Wange, Glut in der Kehle, langer nasser Pelzumhang mit Eisenring.
Das schwarze Wasser folgt ihr. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import hero
import person
import surface
import void
from body import Flesh
from person import P

FILES = {'units/enemies/drc_dragon_woman': 0}
PAINT = surface.brush(glow=('iris', 'glut'), halo=0.40, fine=('fell', 'kragen', 'welle'), quiet=('fell', 'kragen'), deep=(0.050, 0.060, 0.085))


def scales(b):
    """Rautenmuster an Hals und linker wie rechter Wange, nach vorn auslaufend."""
    x, y, z = b.v.T
    head, neck = b.head_of('head'), b.head_of('neck')
    a = np.arctan2(y, x - neck[0]) * 0.075
    u, v = (a + z) / 0.0165, (a - z) / 0.0165
    cell = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v)))
    side = np.clip((np.abs(np.arctan2(y, x - neck[0])) - 0.75) / 0.5, 0, 1)
    low = np.clip((head[2] + 0.085 - z) / 0.05, 0, 1)
    return np.where(cell > 0.13, 0.85, 0.15) * side * low * (b.of['head'] + b.of['neck'] + b.of['chest'] > 0.5)


def build(k, variant):
    skin = ('#b8917d', '#573a35', '#e6c6b4')
    h = person.make(k, size=1.0, skin=skin[0], shade=skin[1], light=skin[2], kind=person.Woman)
    hero.skin(k, *skin, dead='#4d5a63')  # zweite Hautfarbe = Schuppen
    surface.studio(k, key=4.8, sky='#8fa2bd')
    surface.cloth(k, 'kleid', '#2b3038', '#0a0c0f', '#59626d', soil=0)
    surface.cloth(k, 'umhang', '#4a3d33', '#15100c', '#7f6e5e', dirt='#191512', soil=0.7, worn=0.5)
    surface.leather(k, 'leder', '#3c2a1e', '#120b07', '#6d4f39')
    surface.locks(k, 'fell', '#5c4f42', '#1a140f', '#a59786')
    surface.locks(k, 'haar', '#12131a', '#040407', '#4a5266')
    surface.steel(k, 'eisen', '#7b7f86', '#33302f', '#e2e6ea', dents=0.4, scale=10)
    k.soft('wasser', '#0a1016', '#030507', light='#22323f', rough=0.06, spec=1.0, bump=(5, 0.25))
    k.soft('gischt', '#40566a', '#1a2733', light='#7d95a8', rough=0.25, spec=0.7)
    k.glow('iris', '#a4c8ff', 0.95)
    k.glow('glut', '#ff6a1c', 1.8)
    k.glow('glutkern', '#ffc65a', 1.5)
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'schale', 'schale')
    b.tone[:, 2] = scales(b)
    person.face(k, h, keep=b.of['hand_l'] + b.of['hand_r'] > 0.45)
    person.gaze(k, h, 'iris', 0.85)
    gear.mane(k, h, 'haar', sides=0.50, back=0.62, cap=0.12, swept=0.75, loose=40)
    person.coat(k, h, 'kleid', 'kleid', None)
    ash.drape(k, 'rock', 'kleid', ash.around(k, 'hips', 0.165, 0.185, 0.10, 0.0, arc=(-179, 179)), 1.10, st, rows=60, cols=100, rag=0.14, sway=0.06, tone=ash.folds(21, 0.99), seed=5, out=0.10)
    # Glut in der Kehle: Risse, die nach unten laufen
    c = b.head_of('neck')
    for i, path in enumerate(([(-4, 42), (-10, 18), (2, -4), (-6, -26), (4, -44)], [(-10, 18), (-34, 26), (-44, 8)], [(2, -4), (28, 6), (40, 22)], [(-6, -26), (-30, -36)], [(4, -10), (26, -28)])):
        void.crack(k, 'neck', (0.004, 0, 0.045), (0.074, 0.074, 0.110), path, r=0.0105 - 0.0012 * i, mat='glut')
    k.ball('neck', 'glutkern', (0.066, -0.004, 0.030), 0.016, scale=(0.5, 1, 1.5), line='glutkern')
    gear.glow_lamp(k, 'neck', (0.16, -0.04, 0.05), '#ff7a2c', 0.7)
    # Pelzumhang: ueber beide Schultern, vorn offen, schleift im Wasser
    ash.drape(k, 'umhang', 'umhang', ash.around(k, 'chest', 0.185, 0.262, 0.215, -0.01, arc=(48, 312)), 1.32, st, rows=60, cols=110, rag=0.16, sway=0.07, tone=ash.folds(15, 0.80), out=-0.10, seed=8)
    # Schulterpelz: liegt ueber den Oberarmen, die Haende kommen darunter hervor
    ash.drape(k, 'ueberwurf', 'umhang', ash.around(k, 'chest', 0.150, 0.225, 0.262, 0.0, arc=(-178, 178), n=25), 0.40, st, rows=26, cols=110, rag=0.18, sway=0.03, tone=ash.folds(17, 0.9), out=0.04, seed=11)
    gear.tint(clan.pelt(k, 'kragen', b, 0.20, 0.17, gap=0.0120, r=0.0075), 8)
    clan.fur(k, 'fell_u', 'chest', st, [(0.190, 0.205, 0.300), (0.110, 0.225, 0.325), (0.030, 0.235, 0.335), (-0.045, 0.240, 0.340)], (-180, 180), 120, 0.150, radius=0.0085, seed=6)
    for y, a in ((-1, 312), (1, 48)):  # Fellbesatz an den Vorderkanten
        for i in range(9):
            clan.fur(k, 'fell_v%d' % y, 'chest', st, [(0.10 - 0.125 * i, 0.215 - 0.010 * i, 0.280 - 0.004 * i)], (a - 9, a + 9), 9, 0.150, radius=0.0085, seed=30 + i)
    k.ring('chest', 'eisen', (0.262, 0.0, 0.150), 0.038, 0.0085, rot=(0, 90, 0), line='ring')
    for y in (-1, 1):
        k.box('chest', 'leder', (0.252, y * 0.085, 0.160), (0.016, 0.115, 0.032), rot=(y * 10, 0, y * -14), bevel=0.004, line='riemen%d' % y)
        k.ball('chest', 'eisen', (0.264, y * 0.070, 0.158), 0.009, line='niete')
    for q in 'lr':
        ash.sleeve(k, q, 'kleid', st, long=0.26, r=0.070, at=-0.10, seed=20 + ord(q), rag=0.35, tone=ash.folds(9, 0.98))
    h.pose(P(person.STAND, twist=0, fr=(-0.10, 0, 0), fl=(0.12, 0, 0), z=-0.02, neck=0.0, head=-2.0, turn=-6.0))
    grasp.turn(h, 'r', (0.26, -0.36, 0.98), (0.80, -0.35, -0.10), (0.25, 0.30, 0.90), elbow=(-0.6, -0.7, -0.1))
    grasp.turn(h, 'l', (0.30, 0.34, 1.02), (0.80, 0.30, -0.05), (0.25, -0.30, 0.90), elbow=(-0.6, 0.7, -0.1))
    # Schwarzes Wasser zu ihren Fuessen
    k.joint('boden', 'root', (0, 0, 0))
    f, rng = Flesh(k, 'wasser', 'wasser', voxel=0.012, smooth=6), np.random.default_rng(4)
    f.blob('boden', (0.02, 0, 0.0), (0.40, 0.40, 0.030))
    for i in range(13):
        a = 2 * math.pi * i / 13 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.28, 0.46)
        f.blob('boden', (r * math.cos(a), r * math.sin(a), 0.0), (rng.uniform(0.10, 0.18), rng.uniform(0.10, 0.18), 0.028))
    for r in (0.27, 0.38):
        a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
        ash.wulst(k, 'boden', 'gischt', np.stack([(r + 0.012 * np.sin(5 * a)) * np.cos(a), (r + 0.012 * np.sin(5 * a)) * np.sin(a), 0 * a + 0.030], 1), 0.0045, closed=True, line='welle')
