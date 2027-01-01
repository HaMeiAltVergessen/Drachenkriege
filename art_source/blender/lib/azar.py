"""Bauten aus Azar: roter Mauerstein mit Zinnen, schwarzer Basalt mit Glut in den Fugen, Kupfer, Stoffdaecher. Holz, Eisen und Kleinteile kommen aus north.py (gleiche Materialnamen)."""
import math

import numpy as np

import ash
import north
import void


def mats(k):
    north.mats(k)
    ash.light(k, key=4.8, rim=3.2, fill=0.8, world=0.42, exposure=-0.22, warm=True)
    ash.stone(k, 'fels', '#4a4143', '#151012', '#8d8180', moss='#a5603c', cell=3.0, green=0.30, crack=0.030)
    ash.stone(k, 'mauer', '#9a4f38', '#3c1a11', '#cf8a66', moss='#c08a5c', cell=2.2, green=0.20, crack=0.018)
    ash.stone(k, 'mauer2', '#84402d', '#31130c', '#ba7252', moss='#b07a50', cell=2.6, green=0.20, crack=0.018)
    k.soft('sand', '#a8663f', '#5e3019', light='#d99c68', rough=0.95, spec=0.05, bump=(26, 0.4))
    k.metal('kupfer', '#a35a30', dirt='#35170b', edge='#eaa873', dirt_amount=0.35, scale=9, metallic=0.5, rough=0.35)
    k.metal('gold', '#c08c34', dirt='#4b2c0e', edge='#ffdf96', dirt_amount=0.25, scale=10, metallic=0.5, rough=0.32)
    k.soft('rot', '#8a2a20', '#2e0a08', light='#a8402f', rough=0.85, spec=0.1, bump=(18, 0.4))
    k.soft('ocker', '#b9823f', '#54341a', light='#e6bd78', rough=0.85, spec=0.1, bump=(18, 0.4))
    k.soft('tuch', '#b7a078', '#57462c', light='#e6d5ae', rough=0.85, spec=0.1, bump=(18, 0.4))
    k.glow('glut', '#ff6a1c', 2.0)
    k.joint('bau', 'root', (0, 0, 0))


def ground(k, level):
    """Sockel aus Basalt, oben roter Sand, ab Stufe 2 Glut in den Fugen der Kante; gibt die Hoehe des Hofs zurueck."""
    rng = np.random.default_rng(3)
    high = 0.10 + 0.035 * level
    k.box('bau', 'fels', (0, 0, high / 2), (1.42, 1.42, high), top=(0.95, 0.95), bevel=0.030, line='sockel')
    for i in range(16):
        a = 2 * math.pi * i / 16 + rng.uniform(-0.1, 0.1)
        c, s = math.cos(a), math.sin(a)
        far = 0.66 / max(abs(c), abs(s))
        r = rng.uniform(0.06, 0.11)
        k.box('bau', 'fels', (far * c, far * s, high * 0.45), (2 * r, 1.7 * r, high * rng.uniform(0.9, 1.15)), rot=(0, 0, math.degrees(a) + rng.uniform(-15, 15)), bevel=0.02, line='brocken%d' % (i % 4))
    k.box('bau', 'sand', (0, 0, high + 0.004), (1.30, 1.30, 0.030), top=(0.97, 0.97), bevel=0.014, line='sand')
    for i, (x, y, w) in enumerate(((0.50, -0.56, 0.15), (0.58, 0.44, 0.14), (-0.50, -0.58, 0.17), (-0.05, -0.61, 0.12))):
        north.blob(k, 'sand', (x, y, high + 0.010), (w, w * 0.6, 0.038), seed=40 + i, line='wehe%d' % i)
    if level > 1:
        for i in range(3 + 2 * level):
            q = -0.55 + 1.1 * i / (2 + 2 * level)
            for p, d in (((0.716, q), (0.0, 0.05)), ((q, -0.716), (0.05, 0.0))):
                void.rod(k, 'bau', 'glut', (p[0] - 0.012, p[1] + 0.012, high * 0.25), (p[0] + d[0] - 0.022, p[1] + d[1] + 0.022, high * 0.72), 0.0085, 0.003, line='glut_f')
    return high + 0.018


def wall(k, a, b, z, high, thick=0.16, merlons=True, joint='bau', course=0.095, trim=None):
    """Gerade Mauer aus Quadern von a nach b (x, y), oben Zinnen; trim = Material eines Bands unter den Zinnen."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    long = np.linalg.norm(d)
    turn = math.degrees(math.atan2(d[1], d[0]))
    u = d / long
    rng = np.random.default_rng(int(abs(a @ [91, 37]) * 10 + long * 100))
    rows = max(1, round(high / course))
    h = high / rows
    for r in range(rows):
        n = max(1, round(long / 0.20))
        cut = np.linspace(0, long, n + 1)
        if r % 2:
            cut = np.concatenate([[0], (cut[:-1] + cut[1:]) / 2, [long]])
        for i in range(len(cut) - 1):
            m, w = (cut[i] + cut[i + 1]) / 2, cut[i + 1] - cut[i]
            p = a + u * m
            k.box(joint, 'mauer' if rng.random() < 0.62 else 'mauer2', (p[0], p[1], z + h * (r + 0.5)), (w - 0.008, thick * rng.uniform(0.96, 1.05), h - 0.007), rot=(0, 0, turn), bevel=0.011, line='quader%d' % ((i + 2 * r) % 5))
    k.box(joint, 'hoehle', (*(a + d / 2), z + high / 2), (long * 0.985, thick * 0.84, high * 0.98), rot=(0, 0, turn), bevel=0, line='fuge')
    top = z + high
    if trim:
        k.box(joint, trim, (*(a + d / 2), top - 0.015), (long + 0.02, thick * 1.14, 0.030), rot=(0, 0, turn), bevel=0.006, line='band')
    if merlons:
        n = max(2, round(long / 0.20))
        for i in range(n):
            p = a + u * long * (i + 0.5) / n
            k.box(joint, 'mauer' if i % 2 else 'mauer2', (p[0], p[1], top + 0.055), (long / n * 0.60, thick * 1.02, 0.11), rot=(0, 0, turn), bevel=0.012, line='zinne%d' % (i % 2))
            k.box(joint, 'mauer', (p[0], p[1], top + 0.122), (long / n * 0.70, thick * 1.12, 0.026), rot=(0, 0, turn), bevel=0.008, line='zinnendeckel')
    return top


def tower(k, x, y, z, r, high, sides=8, trim=None, merlons=True):
    """Runder Wehrturm aus Quadern."""
    rng = np.random.default_rng(int(100 * (x + 2 * y) + 700))
    rows = max(1, round(high / 0.10))
    h = high / rows
    k.cyl('bau', 'hoehle', (x, y, z + high / 2), r * 0.93, high * 0.99, verts=20, line='kern')
    for j in range(rows):
        q = r * (1.05 - 0.07 * j / rows)
        for i in range(sides):
            a = 2 * math.pi * (i + 0.5 * (j % 2)) / sides
            k.box('bau', 'mauer' if rng.random() < 0.6 else 'mauer2', (x + q * 0.90 * math.cos(a), y + q * 0.90 * math.sin(a), z + h * (j + 0.5)), (q * 0.30, 2 * q * math.tan(math.pi / sides) * 0.94, h - 0.007), rot=(0, 0, math.degrees(a)), bevel=0.011, line='quader%d' % ((i + 2 * j) % 5))
    top = z + high
    if trim:
        k.cyl('bau', trim, (x, y, top), r * 1.10, 0.035, verts=24, line='band')
    if merlons:
        k.cyl('bau', 'mauer', (x, y, top + 0.02), r * 1.06, 0.04, verts=24, line='platte')
        for i in range(sides):
            a = 2 * math.pi * i / sides
            k.box('bau', 'mauer' if i % 2 else 'mauer2', (x + r * 0.95 * math.cos(a), y + r * 0.95 * math.sin(a), top + 0.090), (0.085, 2 * r * math.tan(math.pi / sides) * 0.58, 0.12), rot=(0, 0, math.degrees(a)), bevel=0.012, line='zinne%d' % (i % 2))
    return top + (0.04 if merlons else 0)


def cloth(k, pts, mat, name, edge='gold', sag=0.05, rag=0.05, stripes=None, seed=1):
    """Stoffbahn zwischen vier Ecken (oben links, oben rechts, unten rechts, unten links), am Rand eine Borte, quer Streifen."""
    north.hide(k, pts, mat, name, rag=rag, seed=seed, sag=sag, thick=0.014)
    p = np.array(pts, float)
    at = lambda u, v: (1 - v) * ((1 - u) * p[0] + u * p[1]) + v * ((1 - u) * p[3] + u * p[2])
    n = np.cross(p[1] - p[0], p[3] - p[0])
    n = n / np.linalg.norm(n) * (1 if n[2] > 0 or abs(n[2]) < 1e-6 else -1)
    for u in stripes or ():
        t = np.linspace(0.02, 0.97, 14)
        line = np.array([at(u, v) - np.array([0, 0, sag * 4 * v * (1 - v) * 4 * u * (1 - u)]) for v in t]) + n * 0.014
        ash.wulst(k, 'bau', edge, line, 0.012, line='streifen')


def flag(k, x, y, z, high, mat='rot', torn=0.0, sun=True):
    """Lange Bahn am Mast, zeigt nach -y; Sonne Azars; torn > 0 = abgerissen."""
    north.log(k, (x, y, z), (x, y, z + high), 0.020, line='mast')
    k.ball('bau', 'gold', (x, y, z + high + 0.02), 0.030, line='mastknauf')
    void.rod(k, 'bau', 'balken2', (x - 0.12, y - 0.02, z + high * 0.94), (x + 0.12, y - 0.02, z + high * 0.94), 0.013, line='rah')
    low = high * (0.34 + 0.30 * torn)
    north.hide(k, [(x - 0.105, y - 0.035, z + high * 0.93), (x + 0.105, y - 0.035, z + high * 0.93), (x + 0.100, y - 0.035, z + low), (x - 0.100, y - 0.035, z + low + 0.16 * torn)], mat, 'fahne', rag=0.10 + 0.5 * torn, thick=0.012, seed=int(3 + 9 * torn))
    if sun:
        c = np.array([x, y - 0.048, z + high * 0.78])
        k.ring('bau', 'gold', tuple(c), 0.030, 0.008, rot=(90, 0, 0), line='sonne')
        for i in range(8):
            if torn and i in (1, 2, 5):
                continue
            a = 2 * math.pi * i / 8
            d = np.array([math.cos(a), 0, math.sin(a)])
            void.rod(k, 'bau', 'gold', tuple(c + d * 0.044), tuple(c + d * 0.076), 0.008, 0.002, line='sonne')


def lantern(k, at, size=1.0):
    """Kupferlaterne, haengt an ihrem Punkt."""
    x, y, z = at
    void.rod(k, 'bau', 'eisen', (x, y, z), (x, y, z - 0.05 * size), 0.005, line='kette')
    k.cyl('bau', 'kupfer', (x, y, z - 0.065 * size), 0.040 * size, 0.035 * size, r2=0.010 * size, verts=10, line='laterne')
    k.ball('bau', 'glut', (x, y, z - 0.115 * size), 0.030 * size, line='glut_l')
    for i in range(6):
        a = math.pi * i / 3
        void.rod(k, 'bau', 'kupfer', (x + 0.036 * size * math.cos(a), y + 0.036 * size * math.sin(a), z - 0.08 * size), (x + 0.036 * size * math.cos(a), y + 0.036 * size * math.sin(a), z - 0.15 * size), 0.005, line='laterne')
    k.cyl('bau', 'kupfer', (x, y, z - 0.158 * size), 0.040 * size, 0.018 * size, verts=10, line='laterne')
