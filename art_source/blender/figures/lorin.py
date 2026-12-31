"""Lorin Rin nach dem gemalten Portraet: riesig, zerlumpter Umhang mit Schultertuch, Siegelrunen auf Brust und Armen, gruene Augen, Narbe, Zweihaender.
Varianten: held = die Siegel halten, er schleift die Klinge; drache = Runen brechen in Glut auf; beraubt = erloschen, nur ein Rest Glut;
entfesselt = Siegel fort, gruenes Feuer. Portraets sind gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import gear
import grasp
import hero
import person
import surface
import void
from person import P

FILES = {'units/heroes/zir_myth': 'held', 'units/enemies/drc_boss_lorin': 'drache', 'units/enemies/drc_boss_lorin_robbed': 'beraubt',
         'units/enemies/zir_boss_lorin': 'entfesselt'}
#            Haut, Schatten, Licht, Augen, Leuchten der Augen, Runen (Farbe, Staerke), Flammen (aussen, mitte, innen)
LOOK = dict(held=('#c08a68', '#5e3627', '#e6b997', '#4dff7a', 1.7, '#3f62c8', 0.9, None),
            drache=('#b97a58', '#5a2c1e', '#e0a882', '#ffb03a', 2.6, '#ff7a22', 2.4, ('#b8200f', '#ff7a18', '#ffd884')),
            beraubt=('#9c8b80', '#4a3e3c', '#c4b5a8', '#c77a3a', 0.9, '#b0441a', 1.0, None),
            entfesselt=('#c08a68', '#5e3627', '#e6b997', '#4dff7a', 2.8, '#5cff96', 2.2, ('#0c7a44', '#35e07c', '#d4ffe2')))


def PAINT(variant):
    hot = LOOK[variant][-1] is not None
    return surface.brush(glow=('rune', 'flamme', 'blitz') if hot else (), halo=0.75 if hot else 0.0)


def build(k, variant):
    skin, shade, light, eye, bright, mark, glow, fire = LOOK[variant]
    h = person.make(k, size=1.07, skin=skin, shade=shade, light=light)
    hero.skin(k, skin, shade, light, dead='#8e2c22')  # zweite Hautfarbe = Narbe
    surface.studio(k, exposure=0.05)
    surface.cloth(k, 'stoff', '#4b3f33', '#18120d', '#7d6c58', soil=0.5, worn=0.7)
    surface.cloth(k, 'hose', '#3a322b', '#120e0b', '#63574a', soil=0.6)
    surface.cloth(k, 'mantel', '#6d5e4b', '#241c15', '#a9977c', soil=0.9, worn=0.8, crease=0.8)
    surface.leather(k, 'leder', '#50321f', '#1b0f08', '#8a6440')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.steel(k, 'kante', '#8c8b8a', '#3a302a', '#e4e2da')
    surface.steel(k, 'rost', '#8b8580', '#5e3018', '#e8e2d6', amount=0.95, scale=7, dents=0.35)
    surface.locks(k, 'haar', '#402819', '#120a06', '#8a6244')
    k.glow('iris', eye, bright)
    k.glow('siegel', mark, glow)
    b, st = h.body, h.state
    x, y, z = b.v.T
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    boss = fire is not None
    grasp.fingers(b, 'griff', 'griff' if boss else 'locker')
    # Narbe ueber dem linken Auge
    e = b.bone['eye_l'][0]
    dz = z - e[2]
    b.tone[:, 2] = np.where((np.abs(y - e[1] - 0.12 * dz) < 0.0055) & (np.abs(dz) < 0.062) & (x > b.head_of('head')[0]), 0.85, 0.0)
    # tiefer Ausschnitt bis zum Nabel, Aermel bis zum Ellbogen
    def cut(m):
        return (b.of['chest'] + b.of['waist'] + b.of['neck'] > 0.5) & (x > -m) & (np.abs(y) < 0.035 + m + 0.36 * np.clip(z - hips - 0.20, 0, 0.42)) & (z > hips + 0.20 - m)
    chest = cut(0.0)
    arms = sum(b.of[j + s] for j in ('fore_', 'hand_') for s in 'lr') > 0.4
    person.face(k, h, keep=cut(0.045) | arms)
    person.gaze(k, h, 'iris', 0.52)
    gear.mane(k, h, 'haar', sides=0.34, back=0.36, cap=0.14, brow=0.12, loose=34, swept=0.55)
    gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0085), 0.030, r=0.0065, back=-0.25, down=1.0, wave=0.008), 6)
    person.coat(k, h, 'stoff', 'hose', None, sleeves='kurz', cut=chest)
    gear.boots(k, h, 'leder', 'sohle', top=0.86, cuff='leder', straps='sohle', buckle='kante')
    front = gear.Front(h, 0.006)
    front.runes(k, 'siegel', [(-0.060, neck - 0.15), (0.060, neck - 0.15), (-0.050, neck - 0.28), (0.050, neck - 0.28)], size=0.085, r=0.0062)
    for s in 'lr':
        person.limb_runes(k, h, 'fore_' + s, 'siegel', (-0.07, -0.155))
    # Schultertuch, langer zerfetzter Umhang, Lumpen am Guertel
    ash.hood(k, 'chest', 'mantel', [(0.400, 0.130, 0.125), (0.350, 0.185, 0.215), (0.290, 0.225, 0.320)], arc=(60, 300), line='kragen', folds=9, lumpy=0.12, seed=3)
    ash.drape(k, 'tuch', 'mantel', ash.around(k, 'chest', 0.215, 0.365, 0.300, 0.02, arc=(56, 304), n=25), 0.34, st, rows=26, cols=90, rag=0.45, sway=0.04, tone=ash.folds(15, 0.98), out=0.05, seed=4, holes=0.006)
    ash.drape(k, 'umhang', 'mantel', ash.around(k, 'chest', 0.200, 0.300, 0.24, -0.02, arc=(80, 280)), 1.26, st, rows=48, cols=70, rag=0.42, sway=0.07, tone=ash.folds(11, 0.98), out=-0.20, seed=8, holes=0.012)
    strap = gear.Front(h, 0.040)
    strap.line(k, 'gurt', 'leder', [(-0.215, neck - 0.045), (0.0, neck - 0.085), (0.215, neck - 0.045)], 0.019, flat=0.30, tip=1.0, steps=30)
    strap.buckle(k, 'schnalle', 'kante', (0.055, neck - 0.080), 90, wide=0.024, high=0.030)
    ash.drape(k, 'schurz', 'stoff', ash.around(k, 'hips', 0.185, 0.208, 0.07, 0.0, arc=(-178, 178)), 0.56, st, rows=30, cols=80, rag=0.55, sway=0.04, tone=ash.folds(15, 0.98), out=0.03, seed=5, holes=0.012)
    k.ring('hips', 'leder', (0.005, 0, 0.095), 0.198, 0.030, line='guertel')
    k.box('hips', 'kante', (0.232, 0, 0.095), (0.016, 0.080, 0.076), bevel=0.006, line='schnalle_g')
    k.box('hips', 'leder', (0.238, 0, 0.095), (0.016, 0.046, 0.042), bevel=0.003, line='schnalle_i')
    ash.drape(k, 'riemenende', 'leder', ash.around(k, 'hips', 0.232, 0.232, 0.085, 0.0, arc=(-24, -13)), 0.30, st, rows=8, cols=3, rag=0.0, sway=0.01, seed=2)
    for i in range(3):  # drei Messer am Guertel
        a = math.radians(-62 - 17 * i)
        at = np.array([0.215 * math.cos(a), 0.225 * math.sin(a), 0.10])
        void.rod(k, 'hips', 'leder', tuple(at + [0, 0, 0.09]), tuple(at), 0.013, line='messergriff%d' % i)
        void.rod(k, 'hips', 'kante', tuple(at), tuple(at - [0, 0, 0.13]), 0.016, 0.004, line='messer%d' % i)
    # Zweihaender mit verdrehter Parierstange
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'rost', 'kante', 'leder', long=1.32, wide=0.062, hilt=0.42, guard=0.17, notch=0.25, thick=0.020)
    for i in range(12):
        k.ring('schwert', 'leder', (0, 0, -0.005 - 0.031 * i), 0.0195, 0.0055, rot=(0, 16, 0), line='heft')
    for s in (-1, 1):
        for i, (dx, dz) in enumerate(((0.060, -0.045), (0.070, 0.005), (0.045, 0.040))):
            void.rod(k, 'schwert', 'kante', (s * 0.165, 0, 0.028), (s * (0.165 + dx), 0, 0.028 + dz), 0.013, 0.004, line='kralle%d%d' % (s, i))
    if boss:
        rng = np.random.default_rng(5)
        for i in range(6):
            person.bolt(k, 'schwert', [((-1) ** j * rng.uniform(0.006, 0.034), -0.024, 0.16 + 0.18 * i + 0.045 * j) for j in range(4)], r=0.0095, mat='siegel')
        for i in range(6):
            gear.flame(k, 'schwert', (0, 0, 0.24 + 0.185 * i), high=0.20 + 0.05 * (i % 2), wide=0.038, colors=fire, light=3.0 if i == 2 else 0, seed=20 + i, sparks=0)
        for i in range(4):
            gear.flame(k, 'chest', (-0.20, -0.24 + 0.16 * i, 0.24 + 0.03 * (i % 2)), high=0.24 + 0.06 * (i % 2), wide=0.050, colors=fire, light=0, seed=40 + i, sparks=0)
        person.hold(k, 'schwert', (0.37, -0.07, 1.04), 42.0)
        h.pose(P(person.STAND, twist=-14, fr=(-0.28, 0, 0), fl=(0.30, 0, 0), z=-0.11, neck=-3.0, head=-6.0))
        grasp.both(h, 'schwert', -0.060, -0.260)
    else:  # die Spitze schleift hinter ihm her
        low = variant == 'beraubt'
        person.hold(k, 'schwert', (0.04, -0.46, 0.90), -128.0)
        h.pose(P(person.STAND, twist=-4, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.08 if low else -0.05,
                 waist=5.0 if low else 2.0, chest=6.0 if low else 2.0, neck=-2.0 if low else -3.0, head=-6.0 if low else -8.0))
        grasp.hold(h, 'r', 'schwert', -0.065, elbow=(-0.8, -0.5, 0.0))
        if low:  # haelt sich die Brust, wo ihm die Kraft genommen wurde
            grasp.turn(h, 'l', (0.30, 0.17, 1.27), (0.10, -0.95, 0.25), (-1.0, -0.1, 0.0), elbow=(-0.1, 1.0, -0.4))
        else:
            grasp.turn(h, 'l', (0.13, 0.38, 0.96), (0.35, 0.0, -1.0), (0.1, -1.0, 0.1), elbow=(-0.7, 0.7, 0.0))
