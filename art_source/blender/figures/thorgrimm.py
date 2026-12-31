"""Thorgrimm nach dem gemalten Portraet: blond, Zoepfe, Stahl ueber Fell, blosse Arme, Rundschild. Portraets sind gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import corpse
import gear
import grasp
import hero
import person
import surface
import void
import zirael
from body import Strands
from person import P
from skin import unit

FILES = {'units/heroes/zir_warden': 'held', 'units/enemies/zir_boss_thorgrimm': 'gegner'}
PAINT = surface.brush(fine=('fell', 'kragen', 'brett', 'rand', 'niete'), quiet=('fell', 'kragen', 'fuge', 'niete'))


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
    surface.studio(k)
    hero.skin(k, '#cf9a78', '#6b3e2e', '#f2c9a4', dead='#9c4a38')  # zweite Hautfarbe = Narben
    surface.cloth(k, 'wams', '#3b332c', '#15100c', '#5c5044', soil=0)
    surface.cloth(k, 'hose', '#42352a', '#18110c', '#63513f', soil=0.5)
    surface.leather(k, 'leder', '#4d311d', '#1a0e07', '#845c38')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.locks(k, 'fell', '#7f6f5c', '#2c211a', '#cbbca4')
    surface.locks(k, 'haar', '#a87f42', '#4a3216', '#ecca88')
    surface.steel(k, 'stahl', '#83868a', '#3a3230', '#e4e2da', amount=0.6)
    surface.steel(k, 'kante', '#d8b866' if foe else '#9a9da0', '#6b5a30' if foe else '#3a3633', '#fff0c0' if foe else '#efece4', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#b4b7ba', '#4b4643', '#ffffff', dents=0.1, amount=0.3)
    surface.wood(k, 'brett', '#80572f', '#2a180b', '#b98a56', grain=(0.07, 1, 1))
    k.soft('auge', '#5f8fc0', '#1d3550')
    k.soft('fuge', '#24150b', '#0d0703')
    b, st = h.body, h.state
    grasp.fingers(b, 'griff', 'griff')
    v, e = b.v, b.bone['eye_r'][0]
    scar = np.zeros(len(v), bool)
    for y0, z0, y1, z1 in ((0.012, 0.075, 0.020, 0.030), (-0.030, -0.028, 0.012, -0.050), (-0.010, -0.018, -0.024, -0.060), (0.045, -0.020, 0.075, -0.030)):  # Narben auf Stirn, Wange, Nase
        p, q, w = np.array([y0, z0]), np.array([y1, z1]), v[:, 1:] - e[1:]
        u = np.clip((w - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
        scar |= np.linalg.norm(w - p - u[:, None] * (q - p), axis=1) < 0.0042
    b.tone[:, 2] = np.where(scar & (v[:, 0] > b.head_of('head')[0]), 0.8, 0.0)
    bare = sum(b.of[j + s] for j in ('arm_', 'fore_', 'hand_') for s in 'lr') > 0.4
    person.face(k, h, keep=bare)
    person.gaze(k, h, 'auge', 0.42)
    gear.mane(k, h, 'haar', sides=0.0, back=0.20, cap=0.12, loose=16, swept=1.0)
    gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0085), 0.024, r=0.0062, back=-0.25, down=1.0, wave=0.005), 6)
    for y in (-1, 1):
        gear.braid(k, 'haar', corpse.on(k, 'head', (0.075, y * 0.118, 0.0)), st, 0.36, r=0.030, ring='kante', seed=5 + y)
    person.coat(k, h, 'wams', 'hose', None, sleeves=False)
    gear.boots(k, h, 'leder', 'sohle', top=0.86, cuff='leder', straps='sohle', buckle='kante')
    # Brustpanzer, Bauchriemen, Guertel mit Schurz aus Leder und Fell
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    person.cuirass(k, h, 'brust', 'stahl', hips + 0.15, neck - 0.02)
    front = gear.Front(h, 0.052)
    t = np.linspace(0, 1, 14)
    for y in (-1, 1):
        front.line(k, 'riemen', 'leder', np.stack([y * (0.17 - 0.33 * t), neck - 0.09 - 0.34 * t], 1), 0.020, flat=0.35, tip=1.0, steps=30)
        front.line(k, 'borte', 'kante', np.stack([y * 0.16 * t, hips + 0.185 + 0.03 * t], 1), 0.008, tip=1.0)
    front.buckle(k, 'schnalle_r', 'kante', (-0.055, neck - 0.195), 45, wide=0.026, high=0.034)
    ash.drape(k, 'schurz', 'leder', ash.around(k, 'hips', 0.180, 0.205, 0.06, 0.0, arc=(-178, 178)), 0.34, st, rows=12, cols=40, rag=0.12, sway=0.02, tone=ash.folds(13, 0.0), out=0.02, seed=3)
    fur(k, 'fellschurz', 'hips', st, [(0.065, 0.200, 0.225), (0.015, 0.205, 0.230)], (-180, 180), 120, 0.15, radius=0.009)
    k.ring('hips', 'leder', (0.005, 0, 0.095), 0.190, 0.028, line='guertel')
    k.box('hips', 'kante', (0.226, 0, 0.095), (0.016, 0.082, 0.078), bevel=0.006, line='schnalle')
    k.box('hips', 'leder', (0.232, 0, 0.095), (0.016, 0.048, 0.044), bevel=0.003, line='schnalle_i')
    # Fellkragen unter geschobenen Schulterplatten
    gear.tint(pelt(k, 'kragen', b, 0.13, 0.10, gap=0.0125, r=0.0075), 8)
    for y in (-1, 1):  # Scheibenfibeln halten den Kragen
        k.ball('chest', 'stahl', (0.205, y * 0.150, 0.245), 0.050, scale=(0.35, 1, 1), line='fibel')
    for s, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + s, 'stahl', (0, y * 0.02, 0.045), 0.118, scale=(1, 1, 0.72), rot=(y * -14, 0, 0), line='schulter' + s)
        for i in range(2):
            ash.plate(k, 'arm_' + s, 'stahl', [(-0.03 - 0.055 * i, 0.124 - 0.008 * i, 0.122 - 0.008 * i), (0.035 - 0.055 * i, 0.106, 0.104)], loc=(0, y * 0.018, 0), rot=(y * -12, 0, 0),
                      line='geschiebe%d%s' % (i, s), trim='kante', trim_rows=(0,), trim_r=0.009)
        gear.rivets(k, 'arm_' + s, 'kante', -0.012, 0.124, 0.122, range(-150, 180, 40), 0.0085, (0, y * 0.018, 0), (y * -12, 0, 0))
        ash.plate(k, 'fore_' + s, 'stahl', [(-0.05, 0.076, 0.074), (-0.23, 0.057, 0.055)], line='schiene' + s, trim='kante', trim_r=0.008)
        fur(k, 'fell_a' + s, 'fore_' + s, st, [(-0.012, 0.082, 0.080)], (-180, 180), 44, 0.055, radius=0.007, seed=ord(s))
    # Rundschild: Bretter, Eisenrand, Buckel
    k.joint('schild', 'root', (0, 0, 1))
    r = 0.43
    k.cyl('schild', 'brett', (0, 0, 0), r, 0.045, rot=(0, 90, 0), verts=40, line='schild')
    for y in np.linspace(-0.30, 0.30, 5):
        z = math.sqrt(r * r - y * y) * 0.92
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
    k.cyl('schwert', 'leder', (0, 0, -0.045), 0.0195, 0.18, line='heft')
    for i in range(5):
        k.ring('schwert', 'leder', (0, 0, 0.015 - 0.030 * i), 0.0195, 0.0050, rot=(0, 16, 0), line='heft')
    k.ball('schwert', 'stahl', (0, 0, -0.150), 0.036, line='knauf')
    k.joint('griff', 'schild', (-0.085, 0, 0))
    k.rot('griff', 0, roll=90)
    void.rod(k, 'griff', 'leder', (0, 0, -0.12), (0, 0, 0.12), 0.018, line='heft_s')  # Griff hinter dem Schild
    x, y, z, a = 0.20, -0.42, 0.93, 62.0
    k.joints['schwert'].location = (x, y, z)
    k.rot('schwert', a)
    k.joints['schild'].location = (0.38, 0.27, 0.98)
    k.rot('schild', -4, twist=-6)
    h.pose(P(person.STAND, twist=-12, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.075))
    grasp.hold(h, 'r', 'schwert', -0.045, elbow=(-0.8, -0.5, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
