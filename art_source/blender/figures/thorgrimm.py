"""Thorgrimm nach dem gemalten Portraet: blond, Zoepfe, Stahl ueber Fell, blosse Arme, Rundschild. Portraets sind gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import corpse
import hero
import person
import void
import zirael
from body import Strands
from person import P
from skin import unit

FILES = {'units/heroes/zir_warden': 'held', 'units/enemies/zir_boss_thorgrimm': 'gegner'}


def fur(k, name, joint, st, rows, arc, count, long, radius=0.015, seed=4):
    """Fellbesatz: Buescheln, die von Ringen um ein Gelenk haengen; rows = (z, Radius x, Radius y)."""
    rng = np.random.default_rng(seed)
    roots = []
    for z, rx, ry in rows:
        for a in np.radians(np.linspace(arc[0], arc[1], count) + rng.normal(0, 3, count)):
            roots.append((corpse.on(k, joint, (rx * math.cos(a), ry * math.sin(a), z + rng.normal(0, 0.008))), long * rng.uniform(0.7, 1.2), rng.random()))
    return corpse.shreds(k, name, 'fell', roots, st, radius=radius, links=6, flat=0.75)


def pelt(k, name, b, deep, long, gap=0.021, r=0.013, seed=6):
    """Fellkragen auf der Haut der Schultern, bis `deep` unter den Halsansatz; liegt ueber dem Wams."""
    rng = np.random.default_rng(seed)
    x, y, z = b.v.T
    neck = b.head_of('neck')[2]
    root = b.roots((b.of['head'] < 0.2) & (z > neck - deep - 0.05 * np.cos(9 * y)) & (np.abs(y) < 0.25) & (z < neck + 0.05), gap)
    n = b.n[b.near(root, 1)[0][:, 0]]
    way = unit(n * 0.45 + [0, 0, -0.9] + np.stack([0 * n[:, 0], 0.7 * np.sign(root[:, 1]) * np.abs(n[:, 1]), 0 * n[:, 0]], 1) + rng.normal(0, 0.16, n.shape))
    size = long * rng.uniform(0.7, 1.25, len(root))
    t = np.linspace(0, 1, 6)[None, :, None]
    p = root[:, None] + n[:, None] * (0.034 + 0.030 * np.sin(math.pi * t)) + way[:, None] * t * size[:, None, None]
    w = np.repeat(b.weights(root), 6, 0)
    return Strands(k, name, 'fell', lambda: b.deform(p.reshape(-1, 3), w).reshape(p.shape), r, flat=0.7, tip=0.2, taper=1.6)


def build(k, variant):
    foe = variant == 'gegner'  # auf der Gegenseite: Ascharams kaltes Weissgold an Kanten und Schild
    h = person.make(k, size=1.04, skin='#cf9a78', shade='#6b3e2e', light='#f2c9a4')
    k.soft('wams', '#3b332c', '#15100c', light='#5c5044', tone=True)
    k.soft('hose', '#42352a', '#18110c', light='#63513f', tone=True)
    k.soft('leder', '#4d311d', '#1a0e07', light='#74502f', rough=0.6, tone=True)
    k.soft('fell', '#93806a', '#3d2f24', light='#c9b79c', rough=0.95)
    k.soft('haar', '#b08a50', '#553a1d', light='#dcbd80', rough=0.6)
    k.metal('stahl', '#7f8386', dirt='#2f2b29', edge='#dedcd4', dirt_amount=0.4, scale=5, metallic=0.4, rough=0.42)
    k.metal('kante', '#d8c991' if foe else '#94989a', dirt='#6b5a30' if foe else '#3a3633', edge='#fff6d6' if foe else '#e6e3da', dirt_amount=0.15, scale=10, metallic=0.5, rough=0.34)
    k.metal('klinge', '#a5a8aa', dirt='#4b4643', edge='#f4f1e8', dirt_amount=0.25, scale=4, metallic=0.55, rough=0.3)
    k.metal('brett', '#7d5630', dirt='#2c1a0d', edge='#ab7c4b', dirt_amount=0.35, scale=9, metallic=0.0, rough=0.8)
    k.soft('fuge', '#24150b', '#0d0703')
    b, st = h.body, h.state
    bare = sum(b.of[j + s] for j in ('arm_', 'fore_', 'hand_') for s in 'lr') > 0.4
    person.face(k, h, keep=bare)
    person.hair(k, h, 'haar', long=0.10, r=0.015, gap=0.013, back=0.9, down=0.35, beard=0.020)
    for y in (-1, 1):
        hero.braid(k, 'haar', corpse.on(k, 'head', (0.085, y * 0.120, 0.02)), st, 0.36, r=0.034)
        k.ball('head', 'haar', (0.065, y * 0.108, 0.035), 0.034, line='ansatz')
    person.coat(k, h, 'wams', 'hose', 'leder', sleeves=False)
    # Brustpanzer, Bauchriemen, Guertel mit Schurz aus Leder und Fell
    ash.plate(k, 'chest', 'stahl', [(0.15, 0.200, 0.200), (0.06, 0.245, 0.235), (-0.06, 0.240, 0.230), (-0.17, 0.205, 0.205)], line='brust', thick=0.02, trim='kante', trim_r=0.010, beak=0.05)
    for y in (-1, 1):
        void.rod(k, 'chest', 'leder', (0.255, y * 0.13, 0.10), (0.228, -y * 0.06, -0.16), 0.020, line='riemen')
    ash.drape(k, 'schurz', 'leder', ash.around(k, 'hips', 0.180, 0.205, 0.06, 0.0, arc=(-178, 178)), 0.34, st, rows=12, cols=40, rag=0.12, sway=0.02, tone=ash.folds(13, 0.0), out=0.02, seed=3)
    fur(k, 'fellschurz', 'hips', st, [(0.065, 0.200, 0.225), (0.015, 0.205, 0.230)], (-180, 180), 58, 0.15)
    k.ring('hips', 'leder', (0.005, 0, 0.095), 0.190, 0.028, line='guertel')
    k.ball('hips', 'kante', (0.215, 0, 0.095), 0.042, scale=(0.45, 1, 1), line='schnalle')
    # Fellkragen unter geschobenen Schulterplatten
    pelt(k, 'kragen', b, 0.13, 0.10)
    for s, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + s, 'stahl', (0, y * 0.02, 0.045), 0.118, scale=(1, 1, 0.72), rot=(y * -14, 0, 0), line='schulter' + s)
        for i in range(2):
            ash.plate(k, 'arm_' + s, 'stahl', [(-0.03 - 0.055 * i, 0.124 - 0.008 * i, 0.122 - 0.008 * i), (0.035 - 0.055 * i, 0.106, 0.104)], loc=(0, y * 0.018, 0), rot=(y * -12, 0, 0),
                      line='geschiebe%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.009)
        ash.plate(k, 'fore_' + s, 'stahl', [(-0.07, 0.072, 0.070), (-0.25, 0.058, 0.056)], line='schiene' + s, trim='kante', trim_r=0.009)
    # Rundschild: Bretter, Eisenrand, Buckel
    k.joint('schild', 'root', (0, 0, 1))
    r = 0.43
    k.cyl('schild', 'brett', (0, 0, 0), r, 0.045, rot=(0, 90, 0), verts=40, line='schild')
    for y in np.linspace(-0.30, 0.30, 5):
        z = math.sqrt(r * r - y * y) * 0.97
        void.rod(k, 'schild', 'fuge', (0.026, y, -z), (0.026, y, z), 0.006, line='fuge')
    k.ring('schild', 'stahl', (0.008, 0, 0), r, 0.030, rot=(0, 90, 0), line='rand')
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.ball('schild', 'kante', (0.036, r * math.cos(a), r * math.sin(a)), 0.017, line='niete')
    if foe:
        zirael.sun(k, 'schild', 'kante', 0.040, 0.24)
    else:
        k.ring('schild', 'stahl', (0.028, 0, 0), 0.135, 0.018, rot=(0, 90, 0), line='buckelring')
        k.ball('schild', 'stahl', (0.030, 0, 0), 0.105, scale=(0.75, 1, 1), line='buckel')
    # Schlichtes Schwert
    k.joint('schwert', 'root', (0, 0, 1))
    q = np.linspace(0.07, 0.84, 16)
    half = np.interp(q, [0.07, 0.66, 0.84], [0.044, 0.040, 0.002])
    ash.blade(k, 'schwert', 'klinge', np.stack([0 * q, q], 1), np.stack([half, half], 1), thick=0.016)
    k.box('schwert', 'stahl', (0, 0, 0.055), (0.24, 0.045, 0.040), bevel=0.012, line='parier')
    k.cyl('schwert', 'leder', (0, 0, -0.035), 0.021, 0.16, line='heft')
    k.ball('schwert', 'stahl', (0, 0, -0.13), 0.036, line='knauf')
    x, y, z, a = 0.20, -0.42, 0.93, 62.0
    k.joints['schwert'].location = (x, y, z)
    k.rot('schwert', a)
    k.joints['schild'].location = (0.40, 0.27, 0.92)
    k.rot('schild', -4, twist=-6)
    h.pose(P(person.STAND, hr=(x - 0.03, y, z + 0.02), hl=(0.33, 0.26, 0.96), twist=-12, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.075))
