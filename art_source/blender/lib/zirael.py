"""Baustoffe und Zeichen Ziraels: Sandstein, Gold, helles Holz, Purpur."""
import math

import ash
import void


def mats(k):
    ash.light(k, key=4.8, rim=2.6, fill=0.8, world=0.42, exposure=-0.35, warm=True)
    ash.stone(k, 'sandstein', '#a68c66', '#4f3c26', '#cbb58c', moss='#a88f5e', cell=3.2, green=0.10, crack=0.022)
    ash.stone(k, 'sandstein2', '#94784f', '#3b2c1b', '#b99d70', moss='#8f7a4c', cell=4.0, green=0.10, crack=0.022)
    k.metal('holz', '#7a5532', dirt='#2f1d10', edge='#a97e50', dirt_amount=0.25, scale=11, metallic=0.0, rough=0.8)
    k.metal('eisen', '#5d5a58', dirt='#2b2422', edge='#a8a49c', dirt_amount=0.4, scale=8, metallic=0.4, rough=0.5)
    k.metal('gold', '#b98d3c', dirt='#4a3317', edge='#f3d68a', dirt_amount=0.12, scale=10, metallic=0.5, rough=0.36)
    k.soft('purpur', '#562a48', '#1c0c17', light='#7e4168', tone=True)
    k.soft('seil', '#b8a27a', '#5b4a30', rough=0.9)


def sun(k, joint, mat, x, r, rays=12):
    """Ziraels Sonne: Scheibe mit Strahlen, Blick entlang +x."""
    k.ball(joint, mat, (x, 0, 0.0), r * 0.42, scale=(0.35, 1, 1), line='sonne')
    k.ring(joint, mat, (x, 0, 0.0), r * 0.58, r * 0.055, rot=(0, 90, 0), line='sonnenring')
    for i in range(rays):
        a = 2 * math.pi * i / rays
        d = r * (1.0 if i % 2 else 1.28)
        void.rod(k, joint, mat, (x, r * 0.66 * math.cos(a), r * 0.66 * math.sin(a)), (x - 0.012, d * math.cos(a), d * math.sin(a)), r * 0.085, r * 0.01, line='strahl')


def plinth(k, level):
    """Unterbau aller Gebaeude: Stufe und `level` Lagen Quader mit Fugen; gibt die Hoehe der Plattform zurueck."""
    k.box('bau', 'sandstein2', (0, 0, 0.06), (1.42, 1.42, 0.12), bevel=0.03, line='stufe')
    top = 0.12
    for i in range(level):
        w, high = 1.24 - 0.08 * i, 0.20 + 0.03 * (level - 1)
        k.box('bau', 'sandstein', (0, 0, top + high / 2), (w, w, high), top=(0.96, 0.96), bevel=0.025, line='block%d' % i)
        for a in (-1, 1):  # sichtbare Fugen
            for j in range(1, 4):
                k.box('bau', 'sandstein2', (w / 2 - 0.004, -w / 2 + w * j / 4, top + high / 2), (0.022, 0.014, high * 0.9), bevel=0, line='fuge')
                k.box('bau', 'sandstein2', (-w / 2 + w * j / 4, -w / 2 + 0.004, top + high / 2), (0.014, 0.022, high * 0.9), bevel=0, line='fuge')
        top += high
        if level > 1:
            k.box('bau', 'gold' if level == 3 else 'sandstein2', (0, 0, top + 0.012), (w * 1.02, w * 1.02, 0.035), bevel=0.012, line='sims%d' % i)
            top += 0.03
    k.box('bau', 'sandstein', (0, 0, top + 0.012), (w * 0.93, w * 0.93, 0.03), bevel=0.012, line='boden')
    return top + 0.025


def merlon(k, x, y, z, gold=False):
    """Zinne, auf Wunsch mit Goldspitze."""
    k.box('bau', 'sandstein', (x, y, z + 0.09), (0.17, 0.17, 0.16), top=(0.9, 0.9), bevel=0.02, line='zinne%d%d' % (x > 0 or -1, y > 0 or -1))
    if gold:
        k.cyl('bau', 'gold', (x, y, z + 0.24), 0.085, 0.13, r2=0.005, verts=8, line='spitze%d%d' % (x > 0 or -1, y > 0 or -1))


def ground(k, level):
    """Niedriger Hof fuer Kasernen: flache Stufe, ab Stufe 2 mit Sims, ab Stufe 3 in Gold."""
    k.soft('dunkel', '#1d140d', '#070403')
    k.soft('plane', '#cdbf9e', '#6b5a3e', light='#efe5cb', rough=0.95, spec=0.05, ao=0.16, bump=(9, 0.5))
    k.box('bau', 'sandstein2', (0, 0, 0.05), (1.44, 1.44, 0.10), bevel=0.03, line='stufe')
    k.box('bau', 'sandstein', (0, 0, 0.115), (1.32, 1.32, 0.05), bevel=0.015, line='boden')
    if level > 1:
        for x, y, w, d in ((0.66, 0, 0.03, 1.33), (0, -0.66, 1.33, 0.03)):
            k.box('bau', 'gold' if level == 3 else 'sandstein2', (x, y, 0.13), (w, d, 0.045), bevel=0.01, line='sims')
    return 0.14


def wall(k, at, size, courses=4, name='mauer'):
    """Gemauerter Block mit versetzten Fugen auf den beiden sichtbaren Seiten (+x, -y); at = Mitte unten."""
    (x, y, z), (w, d, h) = at, size
    k.box('bau', 'sandstein', (x, y, z + h / 2), size, bevel=0.018, line=name)
    for i in range(courses):
        c = z + h * (i + 0.5) / courses
        if i:
            low = z + h * i / courses
            k.box('bau', 'sandstein2', (x + w / 2, y, low), (0.012, d * 0.98, 0.012), bevel=0, line='fuge')
            k.box('bau', 'sandstein2', (x, y - d / 2, low), (w * 0.98, 0.012, 0.012), bevel=0, line='fuge')
        for j in range(1, 4):
            s = (j - 0.25 - 0.5 * (i % 2)) / 3.2 - 0.5
            k.box('bau', 'sandstein2', (x + w / 2, y + s * d, c), (0.012, 0.012, h / courses), bevel=0, line='fuge')
            k.box('bau', 'sandstein2', (x + s * w, y - d / 2, c), (0.012, 0.012, h / courses), bevel=0, line='fuge')


def door(k, x, y, z, wide=0.26, high=0.40, gold=False):
    """Rundbogentuer in der +x-Wand."""
    k.box('bau', 'dunkel', (x, y, z + high * 0.36), (0.03, wide, high * 0.72), bevel=0, line='tuer')
    k.cyl('bau', 'dunkel', (x, y, z + high * 0.72), wide / 2, 0.03, rot=(0, 90, 0), bevel=0, line='tuer')
    for i in range(9):
        a = math.pi * i / 8
        k.box('bau', 'gold' if gold else 'sandstein2', (x + 0.012, y + (wide / 2 + 0.022) * math.cos(a), z + high * 0.72 + (wide / 2 + 0.022) * math.sin(a)), (0.045, 0.045, 0.055), rot=(math.degrees(a) - 90, 0, 0), bevel=0.006, line='bogen%d' % i)
    for s in (-1, 1):
        k.box('bau', 'gold' if gold else 'sandstein2', (x + 0.012, y + s * (wide / 2 + 0.022), z + high * 0.36), (0.045, 0.045, high * 0.72), bevel=0.006, line='pfosten%d' % s)


def banner(k, x, y, z, mast=1.05, long=0.46, wide=0.30, sunny=True):
    """Purpurbanner am Mast, haengt von einer Querstange, zeigt nach +x."""
    void.rod(k, 'bau', 'holz', (x, y, z), (x, y, z + mast), 0.022, line='mast')
    k.ball('bau', 'gold', (x, y, z + mast + 0.03), 0.040, line='knauf')
    top = z + mast - 0.06
    void.rod(k, 'bau', 'holz', (x + 0.03, y - wide * 0.58, top), (x + 0.03, y + wide * 0.58, top), 0.014, line='rahe')
    k.box('bau', 'purpur', (x + 0.045, y, top - long / 2), (0.012, wide, long), rot=(0, 3, 0), bevel=0.003, line='banner')
    k.box('bau', 'gold', (x + 0.050, y, top - long + 0.02), (0.014, wide, 0.030), bevel=0.002, line='saum')
    for s in (-1, 0, 1):
        k.box('bau', 'purpur', (x + 0.050, y + s * wide / 3, top - long - 0.035), (0.012, wide / 3.2, 0.08), bottom=(1, 0.05), bevel=0, line='banner')
    if sunny:
        key = 'zeichen%d' % len(k.joints)
        k.joint(key, 'bau', (x, y, top - long * 0.45))
        sun(k, key, 'gold', 0.062, wide * 0.27, rays=8)


def gable(k, at, size, mat='holz', over=0.07):
    """Satteldach, First laengs x: Giebelwand und zwei Dachflaechen aus Schindelreihen."""
    (x, y, z), (w, d, h) = at, size
    k.box('bau', 'sandstein', (x, y, z + h / 2), (w, d, h), top=(1, 0.02), bevel=0.004, line='giebel')
    slope = math.degrees(math.atan2(h, d / 2))
    long = math.hypot(h, d / 2) + over
    for s in (-1, 1):
        for i in range(5):
            t = (i + 0.5) / 5
            py, pz = s * (d / 2 + over * math.cos(math.radians(slope))) * (1 - t), h * t - over * math.sin(math.radians(slope)) * (1 - t)
            k.box('bau', mat, (x, y + py, z + pz + 0.035), (w + 2 * over, long / 5 * 1.18, 0.030), rot=(-s * slope - s * 4, 0, 0), bevel=0.006, line='schindel%d%d' % (s, i))
    k.box('bau', 'gold' if mat != 'holz' else 'holz', (x, y, z + h + 0.055), (w + 2.2 * over, 0.060, 0.045), bevel=0.012, line='first')


def shield(k, x, y, z, r=0.13, lean=12, mat='plane'):
    """Rundschild mit Sonne, lehnt nach hinten, zeigt nach +x."""
    key = 'schild%d' % len(k.joints)
    k.joint(key, 'bau', (x, y, z + r))
    k.rot(key, -lean)
    k.cyl(key, mat, (0, 0, 0), r, 0.035, rot=(0, 90, 0), verts=24, line=key)
    k.ring(key, 'eisen', (0.012, 0, 0), r, 0.014, rot=(0, 90, 0), line=key + 'r')
    sun(k, key, 'gold', 0.024, r * 0.52, rays=8)


def spears(k, x, y, z, count=4, long=0.95, wide=0.42):
    """Speerstaender laengs y."""
    for s in (-1, 1):
        void.rod(k, 'bau', 'holz', (x, y + s * wide / 2, z), (x, y + s * wide / 2, z + 0.46), 0.022, line='staender%d' % s)
    for h in (0.20, 0.44):
        void.rod(k, 'bau', 'holz', (x, y - wide / 2, z + h), (x, y + wide / 2, z + h), 0.018, line='querholz')
    for i in range(count):
        q = y + wide * ((i + 0.5) / count - 0.5)
        void.rod(k, 'bau', 'holz', (x + 0.09, q, z), (x - 0.02, q, z + long), 0.0135, line='speer%d' % i)
        k.cyl('bau', 'eisen', (x - 0.030, q, z + long + 0.07), 0.034, 0.17, r2=0.002, rot=(0, -6, 0), verts=4, line='spitze_s%d' % i)
        k.box('bau', 'purpur', (x - 0.008, q, z + long - 0.06), (0.035, 0.035, 0.05), bevel=0.006, line='quaste%d' % i)


def swords(k, x, y, z, count=3, wide=0.36):
    """Schwertstaender laengs y."""
    for s in (-1, 1):
        void.rod(k, 'bau', 'holz', (x, y + s * wide / 2, z), (x, y + s * wide / 2, z + 0.36), 0.022, line='bock%d' % s)
    void.rod(k, 'bau', 'holz', (x, y - wide / 2, z + 0.34), (x, y + wide / 2, z + 0.34), 0.020, line='bockholz')
    for i in range(count):
        q = y + wide * ((i + 0.5) / count - 0.5)
        k.box('bau', 'eisen', (x + 0.035, q, z + 0.22), (0.014, 0.045, 0.40), bottom=(1, 0.3), bevel=0.003, line='klinge%d' % i)
        k.box('bau', 'gold', (x + 0.035, q, z + 0.43), (0.024, 0.115, 0.024), bevel=0.004, line='parier%d' % i)
        void.rod(k, 'bau', 'holz', (x + 0.035, q, z + 0.44), (x + 0.035, q, z + 0.54), 0.014, line='heft%d' % i)


def gun(k, level):
    """Balliste am Gelenk lauf: Lauf, Bogenarme, Sehne, Bolzen. Braucht holz, eisen, seil, purpur und ab Stufe 2 gold."""
    k.box('lauf', 'holz', (0.06, 0, 0.0), (1.30, 0.13, 0.11), bevel=0.02, line='schiene')
    k.box('lauf', 'eisen', (0.06, 0, 0.06), (1.26, 0.045, 0.02), bevel=0.004, line='rille')
    k.box('lauf', 'holz', (0.46, 0, 0.03), (0.15, 0.58, 0.24), bevel=0.025, line='rahmen')
    for y in (-1, 1):
        k.cyl('lauf', 'seil', (0.46, y * 0.205, 0.04), 0.062, 0.31, verts=12, line='spanner%d' % y)
        k.cyl('lauf', 'gold' if level > 1 else 'eisen', (0.46, y * 0.205, 0.20), 0.072, 0.04, line='kappe%d' % y)
        for pair in range(2 if level == 3 else 1):
            z = 0.05 + 0.11 * pair
            arm = [(0.47, y * 0.22, z), (0.42, y * 0.46, z), (0.24, y * 0.68, z)]
            ash.wulst(k, 'lauf', 'holz', arm, 0.036, line='arm%d%d' % (y, pair))
            k.ball('lauf', 'eisen', arm[-1], 0.046, line='armkopf%d%d' % (y, pair))
            void.rod(k, 'lauf', 'seil', arm[-1], (-0.32, 0, 0.09 + 0.05 * pair), 0.011, line='sehne%d%d' % (y, pair))
    void.rod(k, 'lauf', 'holz', (-0.32, 0, 0.095), (0.80, 0, 0.095), 0.022, line='bolzen')
    k.cyl('lauf', 'eisen', (0.90, 0, 0.095), 0.055, 0.20, rot=(0, 90, 0), r2=0.002, verts=6, line='bolzenspitze')
    for r in (0, 120, 240):
        a = math.radians(r)
        k.box('lauf', 'purpur', (-0.24, 0.04 * math.sin(a), 0.095 + 0.04 * math.cos(a)), (0.16, 0.012, 0.07), rot=(r, 0, 0), bevel=0, line='feder%d' % r)
    k.ring('lauf', 'eisen', (-0.50, -0.11, 0.0), 0.10, 0.014, rot=(90, 0, 0), line='kurbel')
    k.ring('lauf', 'eisen', (-0.50, 0.11, 0.0), 0.10, 0.014, rot=(90, 0, 0), line='kurbel')
