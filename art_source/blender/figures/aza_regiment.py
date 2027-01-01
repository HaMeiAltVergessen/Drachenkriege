"""Mann des Regiments in Ungnade: abgewetzter Lamellenpanzer, Turbanhelm, abgerissene Abzeichen, grosser Schild, Speer."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import person
import south
import void
from person import P

FILES = {'units/enemies/aza_regiment': 0}
SETUP = dict(ppm=186.0)
PORTRAIT = (0.06, 0.0, 1.60, 0.74)
PAINT = south.paint(fine=('lamelle', 'nase', 'brett'))


def shield(k):
    """Hoher, unten spitzer Schild: Lederbezug, Eisenrand, ausgekratztes Wappen."""
    k.joint('schild', 'root', (0, 0, 1))
    w, t = 0.27, 0.50
    a = np.linspace(0, math.pi, 13)
    rim = [(-0.03, -t), (0.03, -t), (w * 0.72, -t * 0.55), (w, 0.0)] + [(w * math.cos(q), t * 0.55 + 0.22 * math.sin(q)) for q in a] + [(-w, 0.0), (-w * 0.72, -t * 0.55)]
    ash.slab(k, 'schild', 'schildl', rim, 0.0, 0.040, line='brett')
    for (y0, z0), (y1, z1) in zip(rim, rim[1:] + rim[:1]):
        void.rod(k, 'schild', 'stahl', (-0.012, y0, z0), (-0.012, y1, z1), 0.028, line='rand', verts=8)
        k.ball('schild', 'bronze', (0.016, y0 * 0.97, z0 * 0.97), 0.012, line='niete')
    void.rod(k, 'schild', 'stahl', (0.004, 0, -t), (0.004, 0, t * 0.95), 0.016, line='mittelband')
    k.ball('schild', 'stahl', (0.006, 0, 0.10), 0.085, scale=(0.75, 1, 1), line='buckel')
    k.ring('schild', 'bronze', (0.008, 0, 0.10), 0.100, 0.013, rot=(0, 90, 0), line='buckelring')
    for i in range(8):  # Sonne des Kalifen, halb abgerissen
        q = 2 * math.pi * i / 8 + 0.2
        if i in (2, 3, 6):
            continue
        void.rod(k, 'schild', 'goldalt', (0.006, 0.125 * math.cos(q), 0.10 + 0.125 * math.sin(q)), (0.006, 0.20 * math.cos(q), 0.10 + 0.20 * math.sin(q)), 0.016, 0.003, line='strahl')
    rng = np.random.default_rng(5)
    for i in range(12):
        y, z, d = rng.uniform(-0.18, 0.18), rng.uniform(-0.28, 0.52), rng.uniform(-0.08, 0.08)
        void.rod(k, 'schild', 'schlitz', (0.005, y, z), (0.005, y + d, z - 0.10), 0.0080, 0.002, line='hieb')
    clan.back_grip(k, 'schild')


def build(k, variant):
    def stuff(k):
        import surface
        surface.leather(k, 'schildl', '#5f1d1a', '#1c0706', '#9a4438')
        surface.steel(k, 'goldalt', '#8a6a34', '#352410', '#cfae6c', dents=0.5, amount=0.8)
    h = south.build(k, size=0.99, top='kette', skin=('#9a6b4c', '#452818', '#c99872'), beard=0.035, shave=0.5, stahl=('#66615a', '#3a241a', '#bdb6a8'), hemd=('#6a4a35', '#241710', '#9c7659'), rot=('#5b2420', '#1c0a08', '#8b4a40'), stuff=stuff)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    south.turban_helm(k, h, mat='stahl', wrap='tuch', trim='goldalt', veil=None)
    south.scarf(k, h, 'tuch', long=0.0, rolls=2, high=0.06)
    person.cuirass(k, h, 'brust', 'leder', hips + 0.06, neck - 0.02, push=0.030)
    south.lamellae(k, h, 'stahl', hips + 0.13, neck - 0.07, wide=0.150, off=0.046, lace='rot')
    front = gear.Front(h, 0.066)
    for y in (-0.10, 0.10):  # lose Faeden, wo das Abzeichen sass
        for i in range(4):
            front.line(k, 'faden', 'rot', [(y + 0.010 * (i - 1.5), neck - 0.10), (y + 0.014 * (i - 1.5), neck - 0.13 - 0.010 * (i % 2))], 0.0040, tip=0.4)
    front.line(k, 'riemen', 'leder', [(0.150, neck - 0.07), (0, neck - 0.24), (-0.150, hips + 0.13)], 0.020, flat=0.35, tip=1.0, steps=40)
    south.robe(k, h, 'hemd', long=0.66, rx=0.170, ry=0.190, rag=0.30, count=17, flare=0.5)
    south.lames(k, 'hips', 'stahl', 0.045, 3, 0.184, 0.202, arc=(22, 338), high=0.090, flare=0.014, lace='rot', line='schurz')
    south.sash(k, h, 'tuch', z=0.100, r=0.180, buckle=None)
    for q, y in (('l', 1), ('r', -1)):
        south.lames(k, 'arm_' + q, 'stahl', 0.030, 3, 0.106, 0.102, high=0.064, flare=0.008, lace='rot', loc=(0, y * 0.012, 0), rot=(y * -10, 0, 0), line='schulter' + q)
        k.ball('arm_' + q, 'stahl', (0, y * 0.006, 0.020), 0.100, scale=(1, 1, 0.72), line='schulterk' + q)
        ash.plate(k, 'shin_' + q, 'leder', [(0.04, 0.084, 0.080), (-0.10, 0.086, 0.081), (-0.28, 0.066, 0.064)], arc=(-110, 110), line='beinschiene' + q, trim='stahl', trim_r=0.006)
    south.bracers(k, h)
    shield(k)
    k.joint('speer', 'root', (0, 0, 1))
    south.lance(k, 'speer', low=-0.92, high=0.78, blade=0.30)
    k.joints['schild'].location = (0.44, 0.22, 0.94)
    k.rot('schild', -4, twist=-8)
    k.joints['speer'].location = (0.16, -0.48, 1.12)
    k.rot('speer', 22, roll=10)
    h.pose(P(person.STAND, twist=-14, tilt=4, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.08, neck=0, head=-3, turn=6))
    grasp.hold(h, 'r', 'speer', 0.0, elbow=(-0.8, -0.6, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
