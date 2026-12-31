"""Lorin Rin nach dem gemalten Portraet: riesig, zerlumpter Umhang mit Schultertuch, Siegelrunen auf Brust und Armen, gruene Augen, Zweihaender.
Varianten: held = die Siegel halten, er schleift die Klinge; drache = Runen brechen in Glut auf; beraubt = erloschen, nur ein Rest Glut;
entfesselt = Siegel fort, gruenes Feuer. Portraets sind gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import person
import void
from person import P

FILES = {'units/heroes/zir_myth': 'held', 'units/enemies/drc_boss_lorin': 'drache', 'units/enemies/drc_boss_lorin_robbed': 'beraubt',
         'units/enemies/zir_boss_lorin': 'entfesselt'}
#            Haut, Schatten, Augen, Leuchten der Augen, Runen (Farbe, Staerke)
LOOK = dict(held=('#c08a68', '#5e3627', '#4dff7a', 1.7, '#4058a8', 0.9), drache=('#b97a58', '#5a2c1e', '#ffb03a', 2.6, '#ff6a1e', 2.6),
            beraubt=('#9c8b80', '#4a3e3c', '#c77a3a', 0.9, '#a8431a', 1.1), entfesselt=('#c08a68', '#5e3627', '#4dff7a', 2.8, '#58f08a', 2.4))
PAINT = dict(lines=0.30)


def build(k, variant):
    skin, shade, eye, bright, mark, glow = LOOK[variant]
    h = person.make(k, size=1.07, skin=skin, shade=shade, light='#e6b997')
    ash.light(k, key=5.2, rim=4.2, fill=0.6, world=0.26, exposure=-0.05)
    k.soft('stoff', '#4a3d32', '#1a1410', light='#75654f', tone=True)
    k.soft('mantel', '#6a5c49', '#29211a', light='#9c8b70', tone=True)
    k.soft('leder', '#4b2f1e', '#190f09', light='#73502f', rough=0.6, tone=True)
    k.soft('haar', '#3b261a', '#140c08', light='#6b4a34', rough=0.5)
    k.metal('kante', '#7c7a78', dirt='#2c2725', edge='#cfccc4', dirt_amount=0.35, scale=10, metallic=0.5, rough=0.4)
    k.metal('rost', '#6a5a50', dirt='#5a2f1a', edge='#b9aea2', dirt_amount=0.55, scale=5, metallic=0.4, rough=0.55)
    k.glow('iris', eye, bright)
    k.glow('siegel', mark, glow)
    b, st = h.body, h.state
    x, y, z = b.v.T
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    # tiefer Ausschnitt bis zum Nabel, Aermel bis zum Ellbogen
    chest = (b.of['chest'] + b.of['waist'] + b.of['neck'] > 0.5) & (x > 0.0) & (np.abs(y) < 0.035 + 0.36 * np.clip(z - hips - 0.20, 0, 0.42)) & (z > hips + 0.20)
    arms = sum(b.of[j + s] for j in ('fore_', 'hand_') for s in 'lr') > 0.4
    person.face(k, h, keep=chest | arms)
    person.gaze(k, h, 'iris', 0.55)
    person.hair(k, h, 'haar', long=0.13, r=0.015, gap=0.013, back=0.6, down=0.7, beard=0.016)
    person.locks(k, h, 'haar', 0.30, brow=0.10)
    person.mane(k, h, 'haar', 0.30)
    person.coat(k, h, 'stoff', 'stoff', 'leder', sleeves='kurz', cut=chest)
    person.shoes(k, 'leder', 1.07)
    top = neck - 0.13
    person.runes(k, h, 'siegel', [(-0.060, top), (0.060, top), (-0.050, top - 0.13), (0.050, top - 0.13)], size=0.085, r=0.0065)
    for s in 'lr':
        person.limb_runes(k, h, 'fore_' + s, 'siegel', (-0.07, -0.155))
    # Schultertuch mit Riemen, langer zerfetzter Umhang, Lumpen am Guertel
    ash.hood(k, 'chest', 'mantel', [(0.400, 0.130, 0.125), (0.350, 0.185, 0.215), (0.290, 0.225, 0.320)], arc=(60, 300), line='kragen', folds=9, lumpy=0.10, seed=3)
    ash.drape(k, 'tuch', 'mantel', ash.around(k, 'chest', 0.215, 0.365, 0.300, 0.02, arc=(56, 304), n=25), 0.30, st, rows=14, cols=44, rag=0.45, sway=0.03, tone=ash.folds(15, 0.0), out=0.05, seed=4)
    ash.drape(k, 'umhang', 'mantel', ash.around(k, 'chest', 0.200, 0.300, 0.24, -0.02, arc=(80, 280)), 1.26, st, rows=24, cols=40, rag=0.40, sway=0.06, tone=ash.folds(13, 0.0), out=-0.20, seed=8, holes=0.03)
    void.rod(k, 'chest', 'leder', (0.205, -0.200, 0.335), (0.205, 0.200, 0.335), 0.015, line='riemen')
    k.ball('chest', 'kante', (0.222, 0.045, 0.335), 0.026, scale=(0.5, 1, 1), line='schnalle')
    ash.drape(k, 'schurz', 'stoff', ash.around(k, 'hips', 0.185, 0.208, 0.07, 0.0, arc=(-178, 178)), 0.56, st, rows=16, cols=44, rag=0.55, sway=0.03, tone=ash.folds(15, 0.0), out=0.03, seed=5, holes=0.03)
    k.ring('hips', 'leder', (0.005, 0, 0.095), 0.196, 0.030, line='guertel')
    k.ball('hips', 'kante', (0.220, 0, 0.095), 0.040, scale=(0.45, 1, 1), line='schnalle2')
    for i in range(3):  # drei Messer am Guertel
        a = math.radians(-62 - 17 * i)
        at = np.array([0.215 * math.cos(a), 0.225 * math.sin(a), 0.10])
        void.rod(k, 'hips', 'leder', tuple(at + [0, 0, 0.09]), tuple(at), 0.013, line='messergriff%d' % i)
        void.rod(k, 'hips', 'kante', tuple(at), tuple(at - [0, 0, 0.13]), 0.016, 0.004, line='messer%d' % i)
    # Zweihaender mit verdrehter Parierstange
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'rost', 'kante', 'leder', long=1.32, wide=0.062, hilt=0.40, guard=0.17, notch=0.25, thick=0.020)
    for s in (-1, 1):
        for i, (dx, dz) in enumerate(((0.060, -0.045), (0.070, 0.005), (0.045, 0.040))):
            void.rod(k, 'schwert', 'kante', (s * 0.165, 0, 0.028), (s * (0.165 + dx), 0, 0.028 + dz), 0.013, 0.004, line='kralle%d%d' % (s, i))
    if variant in ('drache', 'entfesselt'):
        rng = np.random.default_rng(5)
        for i in range(6):
            person.bolt(k, 'schwert', [((-1) ** j * rng.uniform(0.006, 0.034), -0.024, 0.16 + 0.18 * i + 0.045 * j) for j in range(4)], r=0.0095, mat='siegel')
        k.glow('flamme', mark, 1.7)
        roots = [('schwert', (0.03 * (-1) ** i, 0, 0.30 + 0.12 * i), (-0.3, 0.08 * (-1) ** i, 0.9), 0.20 + 0.04 * (i % 3)) for i in range(8)]
        roots += [('chest', (-0.16, 0.20 * math.sin(2.4 * i), 0.18), (-0.5, 0.4 * math.sin(1.7 * i), 0.8), 0.20 + 0.04 * (i % 4)) for i in range(7)]
        void.wisps(k, 'flamme', 'flamme', roots, st, radius=0.020)
        r, l = person.hold(k, 'schwert', (0.46, -0.20, 1.06), 42.0, left=0.27)
        h.pose(P(person.STAND, hr=r, hl=l, twist=-14, fr=(-0.28, 0, 0), fl=(0.30, 0, 0), z=-0.11, neck=-3.0, head=-6.0))
    else:  # die Spitze schleift hinter ihm her
        r, _ = person.hold(k, 'schwert', (0.04, -0.44, 0.93), -128.0, right=0.06)
        low = variant == 'beraubt'
        h.pose(P(person.STAND, hr=r, hl=(0.22, 0.10, 1.08) if low else (0.20, 0.40, 0.90), twist=-4, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.08 if low else -0.05,
                 waist=5.0 if low else 2.0, chest=6.0 if low else 2.0, neck=-2.0 if low else -3.0, head=-6.0 if low else -8.0))
