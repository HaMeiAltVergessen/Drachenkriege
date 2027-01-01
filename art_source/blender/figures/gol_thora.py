"""Thora vom Plateau der Geister nach dem gemalten Portraet: aschblond mit Knochen und Federn, verblasste blaue Bemalung, Wolfspelz und genaehtes Leder, Vogelschaedel auf der Schulter,
knorriger Stab mit Anhaengern; ein Geisterlicht in der Hand. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import demon
import gear
import grasp
import person
import surface
import void
from person import P

FILES = {'units/heroes/gol_thora': 'held'}
PAINT = surface.brush(glow=('flamme', 'geist'), halo=0.85, fine=clan.FINE + ('knochen', 'feder', 'perle', 'naht'), quiet=clan.QUIET + ('naht', 'perle'))


def paint(b):
    """Verwischte Streifen auf Stirn, Wange und Nase."""
    e, x, y, z = b.head_of('head') * 0 + (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2, *b.v.T
    dy, dz = y - e[1], z - e[2]
    on = np.zeros(len(y))
    for y0 in (-0.050, -0.022, 0.030):
        on = np.maximum(on, (np.abs(dy - y0) < 0.0085) & (dz > 0.030) & (dz < 0.095))
    on = np.maximum(on, (np.abs(dz + 0.020 + 0.3 * np.abs(np.abs(dy) - 0.05)) < 0.0070) & (np.abs(dy) > 0.025) & (np.abs(dy) < 0.085))
    on = np.maximum(on, (np.abs(dz + 0.040) < 0.0050) & (np.abs(dy) > 0.035) & (np.abs(dy) < 0.080))
    return 0.80 * on * np.clip(ash.cloud(b.v, 0.03, 3) + 1.1, 0.35, 1) * (b.of['head'] > 0.5) * (x > b.head_of('head')[0])


def feather(k, joint, at, way, long, mat='feder', wide=0.024):
    """Feder: Kiel und schmale Fahne, dunkle Spitze."""
    a, d = np.array(at, float), np.array(way, float)
    d = d / np.linalg.norm(d)
    void.rod(k, joint, 'knochen', tuple(a), tuple(a + d * long), 0.0035, 0.001, line='kiel', verts=5)
    for t0, t1, w0, w1, m in ((0.18, 0.50, 0.5, 1.0, mat), (0.48, 0.80, 1.0, 0.8, mat), (0.78, 1.04, 0.8, 0.05, 'feder_d')):
        o = void.rod(k, joint, m, tuple(a + d * long * t0), tuple(a + d * long * t1), wide * w0, wide * w1, line='feder' + m[-2:], verts=8)
        o.scale = (0.28, 1, 1)


def charm(k, joint, at, long, kind, seed=1):
    """Anhaenger: Schnur, Perle, dann Feder, Knochen oder Zahn."""
    x, y, z = at
    void.rod(k, joint, 'schnur', at, (x, y, z - long), 0.0040, line='schnur')
    k.ball(joint, 'perle%d' % (seed % 2), (x, y, z - long * 0.55), 0.012, line='perle')
    low = (x, y, z - long)
    if kind == 'feder':
        feather(k, joint, low, (0.10, 0.05, -1), 0.17)
    elif kind == 'knochen':
        void.rod(k, joint, 'knochen', low, (x, y, z - long - 0.085), 0.0085, line='knochen')
        for q in (low, (x, y, z - long - 0.085)):
            for s in (-1, 1):
                k.ball(joint, 'knochen', (q[0], q[1] + s * 0.009, q[2]), 0.0115, line='knochen')
    else:
        void.rod(k, joint, 'knochen', low, (x + 0.01, y, z - long - 0.070), 0.0115, 0.001, line='knochen')


def staff(k):
    """Knorriger Ast, oben gegabelt, mit Riemen und Anhaengern."""
    k.joint('stab', 'root', (0, 0, 1))
    p = demon.curve([(0, 0, -1.10), (0.012, 0.01, -0.70), (-0.010, 0, -0.30), (0.0, 0, 0.0), (0.010, 0, 0.25), (-0.020, 0.012, 0.48), (0.025, 0, 0.70), (-0.015, 0, 0.88)], 40)
    for i in range(39):
        void.rod(k, 'stab', 'holz', tuple(p[i]), tuple(p[i + 1]), 0.021 + 0.006 * (i / 39) + 0.0025 * math.sin(i * 1.7), 0.021 + 0.006 * ((i + 1) / 39) + 0.0025 * math.sin(i * 1.7 + 1.7), line='stab', verts=9)
    for pts, r in (([(-0.015, 0, 0.86), (-0.085, 0, 0.98), (-0.090, 0, 1.12), (-0.010, 0, 1.24), (0.070, 0, 1.25)], 0.026), ([(0.015, 0, 0.72), (0.110, 0, 0.82), (0.150, 0, 0.95), (0.125, 0, 1.08)], 0.022), ([(0.150, 0, 0.95), (0.210, 0, 1.02)], 0.014), ([(-0.088, 0, 1.05), (-0.150, 0, 1.10)], 0.013)):
        q = demon.curve(pts, 12)
        for i in range(11):
            void.rod(k, 'stab', 'holz', tuple(q[i]), tuple(q[i + 1]), r * (1 - 0.055 * i), r * (1 - 0.055 * (i + 1)), line='ast', verts=8)
    for z in (0.62, 0.66, 0.70, 0.86, 0.90, 0.16, 0.19, -0.15):
        k.ring('stab', 'leder', (0.004, 0, z), 0.028, 0.0075, rot=(0, 14, 0), line='riemen_s')
    for i, (x, z, long, kind) in enumerate(((0.065, 1.24, 0.09, 'feder'), (-0.085, 1.00, 0.10, 'knochen'), (0.150, 0.94, 0.11, 'feder'), (0.110, 0.82, 0.08, 'zahn'), (0.205, 1.01, 0.07, 'zahn'))):
        charm(k, 'stab', (x, -0.020, z - 0.01), long, kind, i)


def bird_skull(k, joint, at, r=0.062):
    k.joint('vogel', joint, at)
    k.rot('vogel', 18, twist=-20)
    k.ball('vogel', 'knochen', (0, 0, 0), r, scale=(1.05, 0.86, 0.86), line='schaedel')
    q = demon.curve([(0.6 * r, 0, -0.05 * r), (1.7 * r, 0, -0.12 * r), (2.6 * r, 0, -0.75 * r)], 9)
    for i in range(8):
        void.rod(k, 'vogel', 'knochen', tuple(q[i]), tuple(q[i + 1]), r * (0.52 - 0.062 * i), r * (0.52 - 0.062 * (i + 1)), line='schnabel', verts=8)
    for y in (-1, 1):
        k.ball('vogel', 'fuge', (0.38 * r, y * 0.62 * r, 0.06 * r), 0.34 * r, line='augenhoehle')


def build(k, variant):
    h = clan.build(k, size=0.95, skin=('#cf9f84', '#74493a', '#f3cfb6'), hair=('#a58f68', '#4d3d26', '#e2cf9f'), pelt_=('#8f8a83', '#35302c', '#ddd8cf'), cloth=('#6a5a45', '#231b12', '#a18d6d'),
                   arms='wams', left='schale', beard=0, head='', collar=0, kind=person.Woman, belt=0.022, paint=paint, mark='#4f8fb4')
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    surface.cloth(k, 'rock', '#5c4733', '#1e140c', '#8d7253', soil=0.6, worn=0.8)
    k.soft('feder', '#cfc8ba', '#6f675b', light='#fbf8f0', rough=0.8)
    k.soft('feder_d', '#2d2926', '#0d0b0a', light='#5d554e', rough=0.8)
    k.soft('schnur', '#5a4330', '#22170f')
    k.soft('perle0', '#8e3324', '#3a100b', rough=0.3, spec=0.6)
    k.soft('perle1', '#3f7f95', '#15343f', rough=0.3, spec=0.6)
    k.soft('kraut', '#5f6a37', '#252b13', light='#93a05c')
    k.soft('iris', '#6d97a5', '#22383f')
    b.tone[:, 0] *= 1 - 0.85 * np.clip(b.hairy, 0, 1)
    gear.mane(k, h, 'haar', sides=0.32, back=0.36, cap=0.12, loose=0, swept=0.9)
    gear.tint(clan.pelt(k, 'kragen', b, 0.16, 0.115, gap=0.0092, r=0.0054), 8)
    ash.drape(k, 'rock', 'rock', ash.around(k, 'hips', 0.170, 0.188, 0.05, 0.0, arc=(-179, 179)), 0.84, st, rows=40, cols=110, rag=0.18, sway=0.05, tone=ash.folds(17, 0.98), seed=6, out=0.08)
    ash.drape(k, 'ueberrock', 'leder', ash.around(k, 'hips', 0.186, 0.204, 0.07, 0.0, arc=(24, 336)), 0.58, st, rows=26, cols=80, rag=0.30, sway=0.03, tone=ash.folds(11, 0.0), seed=9, out=-0.04)
    e = clan.eye_at(h)
    for i, (x, y, z, long, r) in enumerate(((0.045, -0.112, -0.060, 0.46, 0.035), (-0.015, -0.124, -0.030, 0.40, 0.027), (0.045, 0.112, -0.060, 0.46, 0.035))):
        gear.braid(k, 'haar', corpse.on(k, 'head', (e[0] - 0.045 + x, y, e[2] + z)), st, long, r=r, ring='perle%d' % (i % 2), seed=3 + i, lean=(0.125 if i != 1 else 0.05, 0.03 * np.sign(y)))
    for y in (-1, 1):  # Knochen und Federn im Haar
        void.rod(k, 'head', 'knochen', (e[0] - 0.13, y * 0.075, e[2] + 0.075), (e[0] - 0.24, y * 0.165, e[2] + 0.150), 0.0125, 0.002, line='knochen_h')
        void.rod(k, 'head', 'knochen', (e[0] - 0.10, y * 0.070, e[2] + 0.110), (e[0] - 0.13, y * 0.115, e[2] + 0.215), 0.0105, line='knochen_h')
        k.ball('head', 'knochen', (e[0] - 0.131, y * 0.118, e[2] + 0.222), 0.0165, line='knochen_h')
        for i, (dy, dz) in enumerate(((0.55, 0.28), (0.62, -0.10), (0.42, -0.55))):
            feather(k, 'head', (e[0] - 0.120, y * 0.098, e[2] + 0.040 - 0.03 * i), (-0.62, y * dy, dz), 0.21 - 0.02 * i)
    # Zahnkette, Riemen, Naehte, Kraeuterbuendel
    front, t = gear.Front(h, 0.050), np.linspace(0, 1, 15)
    chain = np.stack([0.095 * np.cos(math.pi * t), neck - 0.105 - 0.085 * np.sin(math.pi * t)], 1)
    front.line(k, 'schnur', 'schnur', chain, 0.0050, tip=1.0)
    for i in (3, 5, 7, 9, 11):
        front.line(k, 'knochen_k', 'knochen', [chain[i], chain[i] + [0.004 * (i - 7) / 4, -0.055 - 0.02 * (i == 7)]], 0.0110, tip=0.1)
    front.line(k, 'gurt', 'leder', [(0.150, neck - 0.09), (0.0, neck - 0.27), (-0.135, hips + 0.14)], 0.019, flat=0.35, tip=1.0, steps=40)
    front.buckle(k, 'schnalle_r', 'kante', (0.052, neck - 0.215), 42, wide=0.022, high=0.028)
    for i in range(5):
        z = neck - 0.30 - 0.030 * i
        front.line(k, 'naht', 'schnur', [(-0.020, z), (0.020, z - 0.022)], 0.0042)
        front.line(k, 'naht', 'schnur', [(0.020, z), (-0.020, z - 0.022)], 0.0042)
    bird_skull(k, 'arm_r', (0.050, -0.045, 0.125))
    for y in (-0.112, 0.120):
        for i in range(7):
            void.rod(k, 'chest', 'kraut', (0.235, y, 0.14), (0.250 + 0.006 * (i % 3), y + 0.010 * (i - 3), 0.02 - 0.01 * (i % 2)), 0.0065, 0.003, line='kraut')
    for q, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'arm_' + q, 'leder', [(-0.170, 0.088, 0.086), (-0.080, 0.092, 0.090), (0.0, 0.086, 0.084)], loc=(0, y * 0.010, 0), rot=(y * -10, 0, 0), line='schulter' + q, trim='sohle', trim_rows=(0,), trim_r=0.006)
        for a in range(-130, 150, 28):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            void.rod(k, 'arm_' + q, 'schnur', (0.095 * c, y * 0.010 + 0.093 * d, -0.145), (0.095 * c, y * 0.010 + 0.093 * d, -0.095), 0.0040, line='naht_a')
    k.box('hips', 'leder', (0.105, -0.170, 0.035), (0.085, 0.052, 0.105), rot=(0, 0, -58), bevel=0.016, line='tasche')
    void.rod(k, 'hips', 'knochen', (0.150, 0.130, 0.10), (0.185, 0.150, -0.06), 0.0125, 0.002, line='knochen_g')
    staff(k)
    k.joints['stab'].location = (0.20, -0.60, 1.10)
    k.rot('stab', 2, roll=7)
    k.joint('geist', 'root', (0, 0, 0))
    gear.flame(k, 'geist', (0, 0, 0), high=0.30, wide=0.070, colors=('#2b6f96', '#7cc9ea', '#ecfaff'), power=(1.2, 1.4, 1.7), light=4.5, sparks=9)
    h.pose(P(person.STAND, twist=2, fr=(-0.12, 0, 0), fl=(0.14, 0, 0), z=-0.03, neck=-2, head=-4, turn=-4))
    grasp.hold(h, 'r', 'stab', 0.03, elbow=(-0.6, -0.8, -0.1))
    grasp.turn(h, 'l', (0.37, 0.24, 1.14), (0.86, -0.30, 0.12), (0.0, 0.10, 1.0), elbow=(-0.3, 0.7, -0.3))
    grasp.set_at(k, 'geist', grasp.palm_at(h, 'l', 0.045, 0.085))
