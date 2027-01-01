"""Baustoffe und Zeichen Gol'dagaths: gefrorener Fels mit Schnee, dunkle Balken, Felle, Leder, Knochen, Eiszapfen. Gebaeude stehen auf dem Gelenk 'bau'."""
import math

import bpy
import numpy as np

import ash
import void


def mats(k):
    ash.light(k, key=4.6, rim=3.4, fill=0.9, world=0.45, exposure=-0.20, warm=False)
    ash.stone(k, 'fels', '#5b636c', '#20262d', '#98a4ae', moss='#c9d6de', cell=3.0, green=0.35, crack=0.030)
    k.metal('balken', '#4a3524', dirt='#170e08', edge='#8a6a48', dirt_amount=0.45, scale=9, metallic=0.0, rough=0.9)
    k.metal('balken2', '#5d452f', dirt='#1f130b', edge='#9c7c56', dirt_amount=0.40, scale=11, metallic=0.0, rough=0.9)
    k.metal('schnitt', '#a07c50', dirt='#4b331d', edge='#cfae7e', dirt_amount=0.3, scale=14, metallic=0.0, rough=0.9)
    k.metal('eisen', '#4c4e54', dirt='#251c18', edge='#aab0b8', dirt_amount=0.4, scale=8, metallic=0.4, rough=0.45)
    k.soft('schnee', '#a3bacb', '#5d7a92', light='#d3e2ec', rough=0.7, spec=0.25, bump=(12, 0.25))
    k.soft('eis', '#a9cfe0', '#4d7d96', light='#eefaff', rough=0.12, spec=0.9)
    k.soft('knochen', '#c3b497', '#5a4a36', light='#efe6cf', rough=0.5, spec=0.3)
    k.soft('hoehle', '#120c09', '#050302')
    k.soft('fell', '#4f4337', '#19120d', light='#8d7d68', rough=0.95, spec=0.05, bump=(38, 0.9))
    k.soft('fell_h', '#989389', '#4a453f', light='#cfcbc2', rough=0.95, spec=0.05, bump=(38, 0.9))
    k.soft('leder', '#5a3a26', '#1f120a', light='#946a48', rough=0.6, spec=0.25, bump=(16, 0.5))
    k.soft('leder_h', '#8d7355', '#3c2c1c', light='#c5aa84', rough=0.7, spec=0.2, bump=(16, 0.5))
    k.soft('seil', '#8f7c5c', '#3b2f1f', rough=0.9)
    k.soft('blau', '#1f5068', '#081a24', light='#4d8ca8', rough=0.85, spec=0.1, bump=(18, 0.4))
    k.soft('schwarz', '#23242a', '#08080a', light='#4d5058', rough=0.85, spec=0.1, bump=(18, 0.4))
    k.soft('hell', '#a9c6d4', '#4f7084', light='#e6f4fa', rough=0.85, spec=0.1, bump=(18, 0.4))


def blob(k, mat, at, size, seed=0, joint='bau', line=None, rough=0.10):
    """Unregelmaessiger flacher Klumpen (Schneewehe, Felsbrocken)."""
    o = k.ball(joint, mat, at, 1.0, scale=size, line=line or 'klumpen%d' % seed)
    p = np.array([v.co[:] for v in o.data.vertices])
    far = np.abs(p).max()
    p = p * (1 + rough * ash.cloud(p / far, 0.9, seed)[:, None])
    o.data.vertices.foreach_set('co', p.astype(np.float32).ravel())
    o.data.update()
    return o


def ground(k, level):
    """Sockel aus gefrorenem Fels mit Schneerand, je Stufe etwas hoeher; gibt die Hoehe des Hofs zurueck."""
    rng = np.random.default_rng(3)
    high = 0.10 + 0.035 * level
    k.box('bau', 'fels', (0, 0, high / 2), (1.42, 1.42, high), top=(0.94, 0.94), bevel=0.045, line='sockel')
    for i in range(18):  # Brocken am Rand
        a = 2 * math.pi * i / 18 + rng.uniform(-0.1, 0.1)
        c, s = math.cos(a), math.sin(a)
        far = 0.66 / max(abs(c), abs(s))
        r = rng.uniform(0.07, 0.13)
        blob(k, 'fels', (far * c, far * s, high * 0.45), (r, r, r * 0.95), seed=i, rough=0.22)
    k.box('bau', 'schnee', (0, 0, high + 0.004), (1.30, 1.30, 0.030), top=(0.97, 0.97), bevel=0.014, line='schneedecke')
    for i, (x, y, w) in enumerate(((0.50, -0.56, 0.17), (0.58, 0.40, 0.15), (-0.52, -0.58, 0.19), (0.60, -0.10, 0.10), (-0.05, -0.61, 0.13), (-0.55, 0.52, 0.2))):
        blob(k, 'schnee', (x, y, high + 0.012), (w, w * 0.62, 0.052), seed=40 + i, line='wehe%d' % i)
    for i in range(9):  # Zapfen an den sichtbaren Kanten
        q = -0.60 + 1.2 * (i + rng.uniform(0.2, 0.8)) / 9
        icicle(k, (0.665, q, high * 0.92), rng.uniform(0.05, 0.10), 0.016)
        icicle(k, (q, -0.665, high * 0.92), rng.uniform(0.05, 0.10), 0.016)
    return high + 0.018


def icicle(k, at, long, r=0.014, joint='bau'):
    void.rod(k, joint, 'eis', tuple(at), (at[0], at[1], at[2] - long), r, 0.001, line='zapfen', verts=7)


def icicles(k, a, b, count, long, r=0.014, seed=2, joint='bau'):
    """Reihe von Zapfen unter einer Kante von a nach b."""
    rng, a, b = np.random.default_rng(seed), np.array(a, float), np.array(b, float)
    for i in range(count):
        icicle(k, a + (b - a) * (i + rng.uniform(0.15, 0.85)) / count, long * rng.uniform(0.45, 1.2), r * rng.uniform(0.8, 1.2), joint)


def log(k, a, b, r=0.045, mat='balken', line='stamm', r2=None, joint='bau'):
    """Rundholz mit hellen Schnittflaechen."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    void.rod(k, joint, mat, tuple(a), tuple(b), r, r2, line=line, verts=11)
    over = 0.06 * np.linalg.norm(b - a) + 0.002
    for p, w, q in ((a, -d, r), (b, d, r if r2 is None else r2)):
        if q > 0.02:
            void.rod(k, joint, 'schnitt', tuple(p + w * over), tuple(p + w * (over + 0.004)), q * 0.80, line='schnitt', verts=11)


def stake(k, a, b, r=0.05, mat='balken', line='pfahl', joint='bau'):
    """Angespitzter Pfahl."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    void.rod(k, joint, mat, tuple(a), tuple(b - d * 0.15), r, r * 0.95, line=line, verts=9)
    void.rod(k, joint, 'schnitt', tuple(b - d * 0.16), tuple(b), r * 0.95, 0.004, line='spitze', verts=9)


def rope(k, at, r, count=3, joint='bau', rot=(0, 0, 0), line='seil'):
    """Wicklung um einen Balken."""
    for i in range(count):
        k.ring(joint, 'seil', (at[0], at[1], at[2] + 0.018 * (i - (count - 1) / 2)), r, 0.010, rot=rot, line=line)


def skull(k, at, size=0.07, turn=0.0, nod=0.0, joint='bau', horns=0.0):
    """Menschenschaedel, Blick entlang +x (turn um die Hochachse); horns > 0 = Tierschaedel mit Hoernern dieser Laenge."""
    key = 'schaedel%d' % len(k.joints)
    k.joint(key, joint, at)
    k.rot(key, nod, twist=turn)
    s = size
    beast = horns > 0
    k.ball(key, 'knochen', (0, 0, 0.10 * s), s, scale=(1.05, 0.90, 0.92), line='hirn')
    k.box(key, 'knochen', ((0.95 if beast else 0.62) * s, 0, -0.52 * s), ((1.7 if beast else 0.85) * s, 0.95 * s, 0.85 * s), top=(1, 1), bottom=(0.75, 0.62), rot=(0, 24 if beast else 0, 0), bevel=0.18 * s, line='kiefer')
    for y in (-1, 1):
        k.ball(key, 'hoehle', (0.82 * s, y * 0.40 * s, 0.02 * s), 0.27 * s, line='augenhoehle')
        k.ball(key, 'hoehle', ((1.72 if beast else 1.02) * s, y * 0.13 * s, (-0.62 if beast else -0.36) * s), 0.12 * s, line='nasenloch')
        if beast:
            p = [np.array(q) * [1, y, 1] for q in ((0, 0.75 * s, 0.35 * s), (0.05 * s, 0.75 * s + horns * 0.55, 0.45 * s), (0.10 * s, 0.75 * s + horns * 0.85, 0.5 * s + horns * 0.55))]
            for i in range(2):
                void.rod(k, key, 'hoehle' if i > 5 else 'knochen', tuple(p[i]), tuple(p[i + 1]), (0.30 - 0.12 * i) * s, (0.18 - 0.17 * i) * s, line='geweih%d' % y, verts=8)
    for i in range(4 if not beast else 0):
        k.box(key, 'hoehle', (1.05 * s, (i - 1.5) * 0.16 * s, -0.80 * s), (0.05 * s, 0.03 * s, 0.22 * s), bevel=0, line='zahnluecke')
    return key


def hide(k, grid, mat='fell', name='haut', rag=0.10, seed=1, sag=0.0, thick=0.022, joint='bau'):
    """Fell oder Lederbahn ueber vier Ecken (oben links, oben rechts, unten rechts, unten links), Rand ausgefranst, Mitte haengt um sag durch."""
    rng = np.random.default_rng(seed)
    a, b, c, d = (np.array(p, float) for p in grid)
    n, m = 15, 13
    u, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m))
    edge = 1 - rag * rng.random((1, n)) * 1.0
    t = t * edge
    side = 1 + rag * 0.5 * (rng.random((m, 1)) - 0.5)
    u = 0.5 + (u - 0.5) * side
    u, t = u[..., None], t[..., None]
    p = (a * (1 - u) + b * u) * (1 - t) + (d * (1 - u) + c * u) * t
    p[..., 2] -= sag * (np.sin(math.pi * np.clip(u[..., 0], 0, 1)) * np.sin(math.pi * t[..., 0]))
    q = p.reshape(-1, 3)
    q = q + 0.007 * ash.cloud(q, 0.16, seed)[:, None] * [1, 1, 1]
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(q.tolist(), [], f)
    o = bpy.data.objects.new(name, me)
    k.scene.collection.objects.link(o)
    o = k._finish(o, joint, mat, (0, 0, 0), (0, 0, 0), 0, name)
    for poly in me.polygons:
        poly.use_smooth = True
    s = o.modifiers.new('dick', 'SOLIDIFY')
    s.thickness, s.offset = thick, 0
    return o


def fringe(k, a, b, long, count=16, mat='fell', r=0.013, seed=1, joint='bau', line='fransen'):
    """Fellzotteln an einer Kante von a nach b."""
    rng, a, b = np.random.default_rng(seed), np.array(a, float), np.array(b, float)
    for i in range(count):
        p = a + (b - a) * (i + rng.uniform(0.1, 0.9)) / count
        e = p + [rng.uniform(-0.015, 0.015), rng.uniform(-0.015, 0.015), -long * rng.uniform(0.6, 1.2)]
        void.rod(k, joint, mat, tuple(p), tuple(e), r, 0.002, line='%s%d' % (line, i % 3), verts=5)


def tufts(k, a, b, way, long, count, mat, r=0.0095, seed=1, joint='bau', line='zottel'):
    """Fellzotteln von der Linie a-b entlang `way`, liegen auf der Flaeche."""
    rng, a, b, way = np.random.default_rng(seed), np.array(a, float), np.array(b, float), np.array(way, float)
    side = (b - a) / np.linalg.norm(b - a)
    for i in range(count):
        p = a + (b - a) * np.clip((i + rng.uniform(0, 1)) / count, 0.02, 0.98)
        e = p + way * long * rng.uniform(0.7, 1.25) + side * rng.uniform(-0.018, 0.018)
        void.rod(k, joint, mat, tuple(p), tuple(e), r, 0.002, line='%s%d' % (line, i % 2), verts=5)


def shield(k, at, r=0.11, turn=0.0, lean=8, mat='blau', joint='bau'):
    """Rundschild mit Buckel, zeigt nach +x (turn dreht)."""
    key = 'schild%d' % len(k.joints)
    k.joint(key, joint, at)
    k.rot(key, -lean, twist=turn)
    k.cyl(key, mat, (0, 0, 0), r, 0.030, rot=(0, 90, 0), verts=24, line=key)
    for y in (-0.45, 0.0, 0.45):
        z = r * math.sqrt(1 - y * y) * 0.92
        void.rod(k, key, 'hoehle', (0.016, y * r, -z), (0.016, y * r, z), 0.0035, line='schildfuge')
    k.ring(key, 'eisen', (0.006, 0, 0), r, 0.014, rot=(0, 90, 0), line=key + 'r')
    k.ball(key, 'eisen', (0.018, 0, 0), r * 0.27, scale=(0.8, 1, 1), line=key + 'b')
    return key


def spear(k, a, b, r=0.013, blade=0.15, mat='hell', joint='bau'):
    """Speer von a (unten) nach b, blattfoermige Spitze, Tuchstreifen."""
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    void.rod(k, joint, 'balken2', tuple(a), tuple(b), r, line='speer')
    void.rod(k, joint, 'eisen', tuple(b), tuple(b + d * blade * 0.35), 0.010, 0.030, line='speerspitze', verts=4)
    void.rod(k, joint, 'eisen', tuple(b + d * blade * 0.33), tuple(b + d * blade), 0.030, 0.001, line='speerspitze', verts=4)
    if mat:
        void.rod(k, joint, mat, tuple(b - d * 0.05), tuple(b - d * 0.01), 0.022, line='quaste', verts=8)


def fire(k, at, high, wide, seed=2, light=10.0, sparks=8, joint='bau'):
    import gear
    gear.flame(k, joint, tuple(at), high=high, wide=wide, light=light, seed=seed, sparks=sparks)


def bone(k, a, b, r=0.018, joint='bau'):
    """Langer Knochen mit verdickten Enden."""
    a, b = np.array(a, float), np.array(b, float)
    void.rod(k, joint, 'knochen', tuple(a), tuple(b), r, r * 0.9, line='knochen', verts=8)
    side = np.cross((b - a) / np.linalg.norm(b - a), [0.3, 0.5, 0.8])
    side /= np.linalg.norm(side)
    for p in (a, b):
        for s in (-1, 1):
            k.ball(joint, 'knochen', tuple(p + side * s * r * 0.8), r * 1.25, line='gelenkkopf')


def rib(k, pts, r=0.024, joint='bau', line='rippe'):
    """Gebogene Rippe entlang Punkten, laeuft spitz zu."""
    import demon
    p = demon.curve(pts, 14)
    for i in range(13):
        void.rod(k, joint, 'knochen', tuple(p[i]), tuple(p[i + 1]), r * (1 - 0.055 * i), r * (1 - 0.055 * (i + 1)), line=line, verts=8)


def roof(k, x, y, z, long, wide, high, level, mats=('fell', 'fell_h', 'leder'), over=0.09, seed=1):
    """Satteldach mit First entlang x: Bohlen, darueber versetzte Fellbahnen, Firstbalken, Schnee und Zapfen an der Traufe."""
    rng = np.random.default_rng(seed)
    a, b = x - long / 2 - over, x + long / 2 + over
    half, low = wide / 2 + over, z - over * high / (wide / 2)
    for s in (-1, 1):
        hide(k, [(a, y, z + high), (b, y, z + high), (b, y + s * half, low), (a, y + s * half, low)], 'balken2', 'dach%d' % s, rag=0.0, seed=seed, thick=0.040)
    at = lambda u, t: (a + (b - a) * u, y - half * t, z + high + (low - z - high) * t + 0.030)
    bands = 3 if long < 0.9 else 4
    for row in (1, 0):  # untere Lage zuerst
        for i in range(bands):
            u0, u1 = i / bands - 0.015, (i + 1) / bands + 0.015
            t0, t1 = (0.0, 0.60) if row == 0 else (0.42, 1.06)
            lift = np.array([0, -0.012, 0.022]) * (1 - row) + [0, 0, 0.006 * (i % 2)]
            m = mats[(i * 2 + row + seed) % len(mats)]
            quad = [np.array(at(u, t)) + lift for u, t in ((u0, t0), (u1, t0), (u1, t1), (u0, t1))]
            hide(k, quad, m, 'bahn%d%d' % (row, i), rag=0.16, seed=seed + 7 * i + row, thick=0.026)
            if m == 'leder':  # Naht
                for q in (0.25, 0.5, 0.75):
                    c = (quad[0] * (1 - q) + quad[3] * q) + [0.012, 0, 0.018]
                    void.rod(k, 'bau', 'seil', tuple(c + [-0.03, 0, 0]), tuple(c + [0.03, 0, 0]), 0.006, line='naht')
                continue
            for j in range(5):  # Zotteln in Reihen ueber das ganze Fell
                q = (0.12 + 0.88 * (j + 1) / 5) * 0.94
                l, r_ = quad[0] * (1 - q) + quad[3] * q, quad[1] * (1 - q) + quad[2] * q
                slope = (quad[3] - quad[0]) / np.linalg.norm(quad[3] - quad[0])
                tufts(k, l + [0, 0, 0.012], r_ + [0, 0, 0.012], slope, 0.075, 15, m, seed=11 * i + 5 * row + j, line='zottel%d%d' % (row, i))
    log(k, (a - 0.05, y, z + high + 0.035), (b + 0.05, y, z + high + 0.035), 0.036, line='first')
    for i in range(bands):  # Steine und Schnee halten die Felle
        u = (i + 0.5) / bands + rng.uniform(-0.05, 0.05)
        blob(k, 'schnee', np.array(at(u, 0.06)) + [0, 0, 0.022], (0.12, 0.085, 0.030), seed=60 + i, line='dachschnee%d' % i)
    icicles(k, (a, y - half, low - 0.005), (b, y - half, low - 0.005), 11, 0.11, seed=seed)


def walls(k, x, y, z, long, wide, high, gable=0.0):
    """Blockhaus: liegende Staemme, Kern dunkel; gable = Hoehe des Giebeldreiecks an der Stirn (+x)."""
    k.box('bau', 'balken', (x, y, z + high / 2), (long - 0.04, wide - 0.04, high), bevel=0.004, line='kern')
    n = max(3, round(high / 0.095))
    r = high / n / 2
    for i in range(n):
        q = z + r + 2 * r * i
        log(k, (x - long / 2 - 0.02, y - wide / 2, q), (x + long / 2 + 0.045, y - wide / 2, q), r * 1.04, 'balken' if i % 2 else 'balken2', line='wand_s%d' % (i % 2))
        log(k, (x + long / 2, y - wide / 2 - 0.045, q + r * 0.5), (x + long / 2, y + wide / 2 + 0.03, q + r * 0.5), r * 1.04, 'balken2' if i % 2 else 'balken', line='wand_f%d' % (i % 2))
    if gable:
        for i in range(5):
            w = wide / 2 * (1 - (i + 0.5) / 5)
            log(k, (x + long / 2, y - w, z + high + gable * (i + 0.5) / 5), (x + long / 2, y + w, z + high + gable * (i + 0.5) / 5), gable / 9.2, 'balken' if i % 2 else 'balken2', line='giebel%d' % (i % 2))


def door(k, x, y, z, wide=0.22, high=0.38, mat='leder', bones=True):
    """Tuer in der Stirnwand (+x): dunkle Oeffnung, halb zurueckgeschlagene Bahn, Pfosten, Sturz."""
    k.box('bau', 'hoehle', (x + 0.030, y, z + high / 2), (0.05, wide, high), bevel=0.003, line='oeffnung')
    hide(k, [(x + 0.075, y - 0.02, z + high), (x + 0.075, y + wide / 2, z + high), (x + 0.085, y + wide / 2, z + 0.03), (x + 0.085, y + wide * 0.22, z + 0.05)], mat, 'tuerbahn', rag=0.08, thick=0.014)
    for s in (-1, 1):
        log(k, (x + 0.065, y + s * (wide / 2 + 0.03), z), (x + 0.065, y + s * (wide / 2 + 0.03), z + high + 0.03), 0.032, line='pfosten%d' % s)
    log(k, (x + 0.070, y - wide / 2 - 0.09, z + high + 0.045), (x + 0.070, y + wide / 2 + 0.09, z + high + 0.045), 0.034, line='sturz')


def dragon(k, at, size=1.0, mat='balken2', way=1):
    """Geschnitzter Drachenkopf am First: geschwungener Hals nach +x, Schnauze, Hoerner, Kamm."""
    import demon
    key = 'drache%d' % len(k.joints)
    k.joint(key, 'bau', at)
    k.joints[key].scale = (size * way, size, size)
    p = demon.curve([(-0.10, 0, -0.06), (0.03, 0, 0.02), (0.075, 0, 0.13), (0.05, 0, 0.235), (0.11, 0, 0.300)], 12)
    for i in range(11):
        void.rod(k, key, mat, tuple(p[i]), tuple(p[i + 1]), 0.048 - 0.0014 * i, 0.047 - 0.0014 * i, line=key + 'hals', verts=9)
        if 2 < i < 11:
            k.box(key, 'eisen', (p[i][0] - 0.050, 0, p[i][2] + 0.012), (0.045, 0.012, 0.030), rot=(0, 30, 0), top=(0.2, 1), bevel=0.002, line=key + 'kamm')
    k.box(key, mat, (0.155, 0, 0.315), (0.17, 0.075, 0.060), rot=(0, 12, 0), top=(0.8, 0.7), bevel=0.012, line=key + 'kopf')
    k.box(key, mat, (0.150, 0, 0.255), (0.14, 0.058, 0.026), rot=(0, 26, 0), bevel=0.006, line=key + 'kiefer')
    for y in (-1, 1):
        void.rod(k, key, 'knochen', (0.09, y * 0.030, 0.345), (-0.02, y * 0.065, 0.42), 0.015, 0.002, line=key + 'horn', verts=7)
        k.ball(key, 'glut', (0.155, y * 0.036, 0.330), 0.0115, line='glut_auge')
        for x in (0.17, 0.21):
            void.rod(k, key, 'knochen', (x, y * 0.026, 0.285), (x, y * 0.026, 0.255), 0.007, 0.001, line='zahn', verts=5)


def brazier(k, at, r=0.085, high=0.20, light=6.0, seed=3):
    """Eiserner Feuerkorb auf drei Beinen."""
    x, y, z = at
    for a in (20, 140, 260):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        void.rod(k, 'bau', 'eisen', (x + r * 1.2 * c, y + r * 1.2 * s, z), (x + r * 0.7 * c, y + r * 0.7 * s, z + high), 0.012, line='bein')
    k.cyl('bau', 'eisen', (x, y, z + high), r * 0.70, 0.07, r2=r, verts=14, line='korb')
    k.ball('bau', 'glut', (x, y, z + high + 0.025), r * 0.80, scale=(1, 1, 0.4), line='glut_k')
    fire(k, (x, y, z + high + 0.03), r * 3.0, r * 1.05, seed=seed, light=light, sparks=5)


def banner(k, x, y, z, high=1.0, mat='blau', mark='schnee'):
    """Bahn an einem Querholz, zeigt nach -y; Zeichen aus zwei Wellen."""
    log(k, (x, y, z), (x, y, z + high), 0.022, line='mast')
    void.rod(k, 'bau', 'balken2', (x - 0.13, y - 0.02, z + high * 0.93), (x + 0.13, y - 0.02, z + high * 0.93), 0.014, line='rah')
    hide(k, [(x - 0.11, y - 0.035, z + high * 0.92), (x + 0.11, y - 0.035, z + high * 0.92), (x + 0.10, y - 0.035, z + high * 0.45), (x - 0.10, y - 0.035, z + high * 0.45)], mat, 'fahne', rag=0.22, thick=0.012)
    t = np.linspace(-1, 1, 15)
    for i in range(2):
        ash.wulst(k, 'bau', mark, np.stack([x + 0.078 * t, 0 * t + y - 0.047, z + high * (0.76 - 0.09 * i) + 0.020 * np.abs(np.sin(t * 5.5))], 1), 0.0085, line='fahnenwelle')
    skull(k, (x, y - 0.01, z + high + 0.05), 0.045, turn=-60)


def rack(k, x, y, z, count=4, long=0.82, mat='hell', along='y'):
    """Speere an einem Querholz."""
    w = 0.10 * count / 2 + 0.04
    d = np.array([0, 1, 0]) if along == 'y' else np.array([1, 0, 0])
    o = np.array([1, 0, 0]) if along == 'y' else np.array([0, -1, 0])
    c = np.array([x, y, z])
    for s in (-1, 1):
        log(k, c + d * s * w, c + d * s * w + [0, 0, 0.46], 0.022, line='staender')
    log(k, c - d * (w + 0.04) + [0, 0, 0.43], c + d * (w + 0.04) + [0, 0, 0.43], 0.020, line='querholz')
    for i in range(count):
        p = c + d * 0.10 * (i - (count - 1) / 2)
        spear(k, p + o * 0.13, p + o * 0.0 + [0, 0, long], mat=mat if i % 2 == 0 else None)


def tent(k, x, y, z, r=0.36, high=0.80, seed=1, mats=('fell_h', 'leder_h'), poles='knochen', turn=0.0):
    """Zelt aus Bahnen ueber Stangen (Holz oder Rippen); Eingang nach vorn (zwischen +x und -y)."""
    n = 8
    ang = [math.radians(-45 + turn + 360 * (i + 0.5) / n) for i in range(n)]
    foot = [np.array([x + r * math.cos(a), y + r * math.sin(a), z]) for a in ang]
    top = np.array([x, y, z + high])
    k.cyl('bau', 'hoehle', (x, y, z + high * 0.40), r * 0.80, high * 0.80, r2=r * 0.16, verts=16, line='innen')
    for i in range(n):
        p, q = foot[i], foot[(i + 1) % n]
        if i < n - 1:
            out = lambda v, t: v * (1 - t) + top * t
            hide(k, [out(p, 0.90), out(q, 0.90), q + [0, 0, 0.01], p + [0, 0, 0.01]], mats[i % len(mats)], 'zelt%d' % (i % 2), rag=0.04, seed=seed + i, thick=0.020)
            if mats[i % len(mats)].startswith('fell'):
                n_ = (p + q) / 2 - [x, y, z]
                n_ = n_ / np.linalg.norm(n_) * 0.012
                for j, t in enumerate((0.62, 0.48, 0.34, 0.20, 0.07)):  # Fell in Reihen
                    l, r_ = out(p, t) + n_, out(q, t) + n_
                    tufts(k, l, r_, (p - top) / np.linalg.norm(p - top), 0.105, 5 + 2 * j, mats[i % len(mats)], seed=7 * i + j, line='zeltfell%d' % (i % 2))
            else:
                c = [out(p, 0.42), out(q, 0.42), out(q, 0.20), out(p, 0.20)]
                n_ = (p + q) / 2 - [x, y, z]
                hide(k, [v + n_ / np.linalg.norm(n_) * 0.020 + (sum(c) / 4 - v) * 0.30 for v in c], 'leder', 'flicken', rag=0.12, seed=i, thick=0.014)
        d = (top - p) / np.linalg.norm(top - p)
        void.rod(k, 'bau', poles, tuple(p * 1.0 + (p - [x, y, z]) * 0.05), tuple(top + d * 0.17), 0.018, 0.010, line='zeltstange', verts=8)
    p, q = foot[n - 1], foot[0]  # Eingang: Bahnen zurueckgeschlagen
    for a, b, s in ((p, q, 0), (q, p, 1)):
        hide(k, [p * 0.1 + top * 0.9, q * 0.1 + top * 0.9, a * 0.72 + b * 0.28 + [0, 0, 0.02], a + [0, 0, 0.02]] if s == 0 else
             [p * 0.1 + top * 0.9, q * 0.1 + top * 0.9, a + [0, 0, 0.02], a * 0.72 + b * 0.28 + [0, 0, 0.02]], mats[1], 'zelttuer%d' % s, rag=0.03, seed=seed + 20 + s, thick=0.018)
    for i in range(3):
        k.ring('bau', 'seil', (x, y, z + high * 0.93 + 0.018 * i), r * 0.115, 0.011, line='zeltseil')
