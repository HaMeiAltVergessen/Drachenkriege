"""Welt 1: gemeinsames Aussehen der verbrannten Heimat. Steppe = Asche mit Glut in den Ritzen, Doerfer = verbrannte Haut, Leinen, krankes Gruen,
Tempel von Xy = Basalt, Gruenspan, Gold. Keine Sterne, kein schwarzes Blut, kein Violett (Welt 3), keine Kabel (Welt 2).
Toene der Netze: R = Furche, G = Licht, B = Glut (cinder) bzw. verkohlt (Haut, Leinen ueber `second`)."""
import math

import numpy as np

import corpse
from body import Part, Sheet, Strands, set_mesh
from kit import srgb

EMBER = np.array([[255, 232, 160], [246, 138, 44], [128, 44, 16], [24, 10, 8]], np.float32) / 255.0  # Kern, Licht, Rand, Pupille
SICK = np.array([[226, 240, 196], [142, 176, 92], [54, 74, 42], [12, 16, 10]], np.float32) / 255.0
GOLD = np.array([[255, 246, 196], [240, 190, 78], [122, 82, 28], [26, 18, 10]], np.float32) / 255.0
COAL = np.array([[255, 176, 72], [214, 88, 26], [132, 42, 18], [66, 24, 16]], np.float32) / 255.0  # Glut in den Ritzen
DUST = ((0.075, 0.070, 0.066), (0.215, 0.200, 0.186))
MIST = ((0.060, 0.066, 0.060), (0.190, 0.205, 0.180))


def finish(eyes=EMBER, **kw):
    return {**dict(detail=0.7, soft_outline=0.35, form=0.9, step=0.9, outline=np.array([0.045, 0.036, 0.034]), spot_tones=eyes), **kw}


def light(k, key=4.4, rim=3.2, fill=0.45, world=0.20, exposure=-0.20, warm=False):
    """Truebes Tageslicht durch Asche; warm = Fackelschein im Tempel."""
    corpse.light(k, key, rim, fill, world, exposure)
    import bpy
    o = bpy.data.objects
    o['key'].data.color = (1.0, 0.93, 0.84)
    o['rim'].data.color = (1.0, 0.72, 0.46) if warm else (0.80, 0.84, 0.90)
    o['fill'].data.color = (0.50, 0.46, 0.44)
    k.scene.world.node_tree.nodes['Background'].inputs[0].default_value = srgb('#6b665f')


def cinder(k, name, color, shade, light=None, hot=1.0, **kw):
    """Wie kit.soft mit gemalten Toenen, aber der dritte Kanal glueht (dunkelrot -> orange -> gelb)."""
    mat = k.soft(name, color, shade, light=light, tone=True, **kw)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    at, ch, ramp = n.new('ShaderNodeAttribute'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeValToRGB')
    at.attribute_name = 'tone'
    l.new(at.outputs['Vector'], ch.inputs[0])
    l.new(ch.outputs[2], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.10, (0, 0, 0, 1)
    e[1].position, e[1].color = 1.0, srgb('#ffbe5a')
    for at_, c in ((0.35, '#4a160c'), (0.62, '#b8420f'), (0.85, '#f08428')):
        e.new(at_).color = srgb(c)
    b = n.get('Principled BSDF')
    l.new(ramp.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = hot
    return mat


def set_hot(k, name, hot):
    k.mats[name].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = hot


def cracks(p, cell, width, seed=1):
    """Risse zwischen Schollen: 1 auf der Fuge, 0 im Inneren. p = Punkte in Ruhehaltung."""
    from mathutils.kdtree import KDTree
    rng = np.random.default_rng(seed)
    low, high = p.min(0) - cell, p.max(0) + cell
    count = np.maximum(((high - low) / cell).astype(int), 1)
    grid = np.stack(np.meshgrid(*[np.arange(c) for c in count], indexing='ij'), -1).reshape(-1, 3)
    seeds = low + (grid + rng.random(grid.shape)) * cell
    kd = KDTree(len(seeds))
    for i, s in enumerate(seeds):
        kd.insert(s, i)
    kd.balance()
    d = np.array([[h[2] for h in kd.find_n(q, 2)] for q in p])
    return np.clip(1 - (d[:, 1] - d[:, 0]) / width, 0, 1)


def cloud(p, size, seed=0):
    """Weiches Rauschen -1..1 aus ueberlagerten Wellen (Flecken, ausgefranste Raender)."""
    rng = np.random.default_rng(seed)
    out = 0
    for i in range(7):
        w = rng.normal(size=3)
        w = w / np.linalg.norm(w) * 2 * math.pi / size * rng.uniform(0.6, 1.9)
        out = out + np.sin(p @ w + rng.uniform(0, 6.3))
    return out / 3.2


class Mesh(Part):
    """Netz, das eine Funktion je Bild liefert: make() -> (Punkte, Flaechen[, Toene])."""

    def __init__(self, k, name, mat, make, smooth=True):
        super().__init__(k, name, mat)
        self.make, self.smooth = make, smooth

    def update(self):
        from body import set_tone
        out = self.make()
        set_mesh(self.me, out[0], out[1], self.smooth)
        if len(out) > 2:
            set_tone(self.me, out[2])


def flakes(k, name, mat, spots, state, count=26, size=0.022, rise=0.9, seed=3):
    """Ascheflocken loesen sich und steigen auf. spots() -> Weltpunkte (n x 3), an denen sie beginnen; state: phase, wind, ash (Menge)."""
    rng = np.random.default_rng(seed)
    pick, shift, tilt, big = rng.random(count), rng.random(count), rng.normal(size=(count, 3)), rng.uniform(0.5, 1.4, count)
    drift = rng.uniform(-0.25, 0.25, count)
    quad = np.array([[-1, -0.7, 0], [1, -0.5, 0], [0.8, 0.9, 0], [-0.7, 0.6, 0]])

    def make():
        at = np.asarray(spots(), float)
        q = (state['phase'] + shift) % 1.0
        p = at[(pick * len(at)).astype(int) % len(at)].copy()
        p[:, 2] += rise * q ** 1.3
        p[:, 0] += drift * q - (0.35 + state.get('wind', 0.0)) * q ** 1.5
        r = size * big * np.sin(math.pi * np.clip(q * 1.05, 0, 1)) * state.get('ash', 1.0)
        a = tilt / np.linalg.norm(tilt, axis=1, keepdims=True)
        u = np.cross(a, [0.3, 1.0, 0.1])
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        w = np.cross(a, u)
        v = p[:, None] + r[:, None, None] * (quad[None, :, :1] * u[:, None] + quad[None, :, 1:2] * w[:, None])
        return v.reshape(-1, 3), np.arange(count * 4).reshape(-1, 4)
    return Mesh(k, name, mat, make, smooth=False)


def plate(k, joint, mat, rows, arc=(-180, 180), n=26, thick=0.014, loc=(0, 0, 0), rot=(0, 0, 0), square=2.0, line=None, trim=None, trim_r=0.010, trim_rows=(0, -1), beak=0.0):
    """Getriebene Platte: Flaeche um die Hochachse des Gelenks. rows = (z, Radius x, Radius y[, Versatz x]); arc in Grad (0 = vorn, -90 = Kamera);
    square > 2 = kastiger, beak = Grat nach vorn; trim = Material des Wulstes an den Reihen trim_rows."""
    import bpy
    full = abs(arc[1] - arc[0]) >= 359.9
    a = np.radians(np.linspace(arc[0], arc[1], n + (0 if not full else 1)))[: n]
    c, s = np.cos(a), np.sin(a)
    f = (np.abs(c) ** square + np.abs(s) ** square) ** (-1 / square)
    nose = 1 + beak * np.exp(-(a / 0.35) ** 2)
    grid = np.array([[(row[3] if len(row) > 3 else 0.0) + row[1] * f * c * nose, row[2] * f * s, np.full(n, row[0])] for row in rows]).transpose(0, 2, 1)
    m = n if full else n - 1
    faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(len(rows) - 1) for i in range(m)]
    me = bpy.data.meshes.new('platte')
    me.from_pydata(grid.reshape(-1, 3).tolist(), [], faces)
    o = bpy.data.objects.new('platte', me)
    k.scene.collection.objects.link(o)
    line = line or 'platte%d' % len(k.lines)
    o = k._finish(o, joint, mat, loc, rot, 0, line)
    for p in me.polygons:
        p.use_smooth = True
    d = o.modifiers.new('dick', 'SOLIDIFY')
    d.thickness, d.offset = thick, 0
    for r in trim_rows if trim else ():
        wulst(k, joint, trim, grid[r], trim_r, full, loc, rot, line + '_w%d' % (r % len(rows)))
    return o


def wulst(k, joint, mat, pts, r, closed=False, loc=(0, 0, 0), rot=(0, 0, 0), line=None):
    """Runder Draht entlang Punkten eines Gelenks (Zierleiste, Naht, Seil)."""
    import bpy
    cu = bpy.data.curves.new('wulst', 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', r, 2
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (*[float(v) for v in p], 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new('wulst', cu)
    k.scene.collection.objects.link(o)
    return k._finish(o, joint, mat, loc, rot, 0, line)


def blade(k, joint, mat, path, wide, thick=0.012, loc=(0, 0, 0), rot=(0, 0, 0), line='klinge', notch=0.0, seed=5):
    """Klinge in der x-z-Ebene des Gelenks: path = Punkte (x, z), wide = (Abstand Ruecken, Abstand Schneide) je Punkt; notch = Scharten."""
    import bpy
    p = np.array(path, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nrm = np.stack([t[:, 1], -t[:, 0]], 1)
    w = np.array(wide, float)
    w[:, 1] *= 1 - notch * np.random.default_rng(seed).random(len(p)) ** 3
    back, edge, mid = p - nrm * w[:, :1], p + nrm * w[:, 1:], p + nrm * (w[:, 1:] - w[:, :1]) * 0.3
    n = len(p)
    v = [(x, 0, z) for x, z in back] + [(x, -thick, z) for x, z in mid] + [(x, thick, z) for x, z in mid] + [(x, 0, z) for x, z in edge]
    f = []
    for i in range(n - 1):
        for a, b in ((0, 1), (1, 3), (3, 2), (2, 0)):
            f.append((a * n + i, a * n + i + 1, b * n + i + 1, b * n + i))
    me = bpy.data.meshes.new('klinge')
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new('klinge', me)
    k.scene.collection.objects.link(o)
    return k._finish(o, joint, mat, loc, rot, 0, line)


def drape(k, name, mat, top, long, state, rows=16, cols=22, rag=0.35, sway=0.06, tone=None, seed=2, thick=0.010, out=0.0, floor=0.015, holes=0.0):
    """Tuchbahn: haengt von der Oberkante top(u) (u = Feld 0..1 -> Weltpunkte) herab, unten zerfetzt. out = wie weit sie unten absteht (x),
    tone(u, t) -> Farbtoene; holes = Anteil Brandloecher. state: phase, wind."""
    rng = np.random.default_rng(seed)
    u, t = np.linspace(0, 1, cols + 1), np.linspace(0, 1, rows + 1)
    ends = 1 - rag * np.interp(u, np.linspace(0, 1, 9), rng.random(9)) - 0.10 * rag * rng.random(cols + 1)
    mask = np.ones((rows, cols), bool)
    if holes:
        mask &= ~((rng.random((rows, cols)) < holes) & (t[:-1, None] > 0.35))
    for c in range(cols):
        if rng.random() < 0.35 * min(rag * 3, 1):
            mask[int(rows * rng.uniform(0.55, 0.9)):, c] = False

    def points():
        p = np.asarray(top(u), float)
        q = t[:, None] * ends[None]
        wave = np.sin(2 * math.pi * (state['phase'] - 0.55 * q + 0.5 * u[None])) * sway * q
        fold = 0.35 * sway * np.cos(9 * math.pi * u)[None] * q
        x = p[None, :, 0] + wave + (out + state.get(name, 0.0) - state.get('wind', 0.0) * 0.9) * q ** 1.4 * long
        y = p[None, :, 1] + fold * 2
        z = p[None, :, 2] - q * long * (1 - 0.30 * min(1.0, abs(state.get('wind', 0.0))))
        if name + '_push' in state:  # haelt Abstand vom Leib (hang)
            near = np.clip(q * long / 0.16, 0, 1)
            x, y = x + state[name + '_push'][0] * near, y + state[name + '_push'][1] * near
        return np.stack([x, y, np.maximum(z, floor)], -1)
    grid = None
    if tone:
        grid = np.stack(np.broadcast_arrays(*tone(np.broadcast_to(u, (rows + 1, cols + 1)), t[:, None] * ends[None])), -1).astype(float)
    return Sheet(k, name, mat, points, mask, thick, closed=False, subdiv=1, tone=grid)


def eye_of_xy(u, t, at=(0.5, 0.4), size=(0.30, 0.16)):
    """Gemaltes Auge von Xy auf einer Flaeche: 1 auf Lid, Iris und Strahlen."""
    x, y = (u - at[0]) / size[0], (t - at[1]) / size[1]
    lid = np.abs(np.abs(y) - np.clip(1 - x * x, 0, 1)) * (np.abs(x) < 1.05)
    lid = np.where(np.abs(x) < 1.05, np.clip(1 - lid / 0.30, 0, 1), 0)
    r = np.hypot(x * size[0] / size[1] * 0.8, y)
    iris = np.clip(1 - np.abs(r - 0.42) / 0.22, 0, 1)
    ray = np.clip(1 - np.abs(x) / 0.10, 0, 1) * (np.abs(y) > 1.2) * (np.abs(y) < 2.0)
    return np.clip(np.maximum(np.maximum(lid, iris), ray) * 1.6, 0, 1)


def hair(k, name, mat, body, state, count=40, long=0.22, seed=6, keep=None, r=0.007, links=7, drop=1.0):
    """Duenne, versengte Haarstraehnen vom Schaedel."""
    rng = np.random.default_rng(seed)
    v = body.whole[0]
    ok = (body.of['head'] > 0.9) & (v[:, 2] > 1.95) | (body.of['head'] > 0.9) & (v[:, 2] > 1.87) & (v[:, 0] < 0.03)
    if keep is not None:
        ok &= keep
    ids = rng.choice(np.where(ok)[0], count, replace=False)
    rest, w = body.v[ids], body.w[ids]
    size, shift = long * rng.uniform(0.5, 1.2, count), rng.random(count)
    t = np.linspace(0, 1, links)[None, :]

    def points():
        p = body.deform(rest, w)
        mid = body.deform(np.array([[0.03, 0, 1.95]]) * body.size + [0, 0, 0], body.weights(np.array([[0.03, 0, 1.95]]) * body.size))[0]
        d = p - mid
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        away = np.sin(t * 1.6) * 0.32 * size[:, None]
        q = p[:, None] + d[:, None] * away[..., None]
        q[..., 2] -= drop * (t ** 1.7) * size[:, None]
        q[..., 0] += 0.04 * np.sin(2 * math.pi * (state['phase'] - 0.5 * t + shift[:, None])) * t - state.get('wind', 0.0) * t ** 1.5 * size[:, None]
        return q
    return Strands(k, name, mat, points, r, flat=0.5, tip=0.3, taper=2.0)


def loose(b, keep, rounds=30, push=0.02):
    """Kleidung, die nicht jede Rippe nachzeichnet: geglaettete Haut -> Verschiebung je Punkt (fuer garment)."""
    f = b.f[keep[b.f].any(1)]
    v = b.v.copy()
    e = np.concatenate([f, np.roll(f, 1, 1)]).reshape(2, -1)
    count = np.maximum(np.bincount(e[0], minlength=len(v)) + np.bincount(e[1], minlength=len(v)), 1)[:, None]
    for _ in range(rounds):
        s = np.stack([np.bincount(e[0], v[e[1], a], len(v)) + np.bincount(e[1], v[e[0], a], len(v)) for a in range(3)], 1)
        v = np.where(count > 1, 0.4 * v + 0.6 * s / count, v)
    return v + b.n * push * b.size


def garment(k, name, mat, b, keep, tone=None, rounds=30, push=0.02):
    from skin import Skin
    real = b.v
    b.v = loose(b, keep, rounds, push)
    part = Skin(k, name, mat, b, keep, tone if tone is not None else np.zeros((len(real), 3)))
    b.v = real
    return part


def pointing(b, side='l', stretch=1.0, fist=False):
    """Zeigende Hand als Verschiebung in Ruhehaltung (Body.open): Zeigefinger gestreckt, die anderen eingerollt. An mit body.palm = (0, 1).
    fist = alle Finger eingerollt (haelt etwas; palm = (1, 0) fuer rechts). Vor `hide` aufrufen."""
    from mathutils import Matrix, Vector
    from skin import unit
    s = '_' + side
    wrist, elbow = b.bone['hand' + s][0], b.bone['lowerarm' + s][0]
    axis = unit(wrist - elbow)
    along = unit(b.bone['middle_03' + s][1] - wrist)
    fix = lambda p: p + along * (stretch - 1) * max((p - wrist) @ along, 0)
    fingers = ('thumb', 'index', 'middle', 'ring', 'pinky')
    joints = {n: [fix(b.bone['%s_0%d%s' % (n, i, s)][0]) for i in (1, 2, 3)] + [fix(b.bone[n + '_03' + s][1])] for n in fingers}
    ids = np.where(b.of['hand' + s] > 0.35)[0]
    v = b.v[ids]
    dist, seg, t = np.full(len(ids), 9.0), np.zeros((len(ids), 2), int), np.zeros(len(ids))
    for fi, n in enumerate(fingers):
        for j in range(3):
            p, q = joints[n][j], joints[n][j + 1]
            u = np.clip((v - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
            d = np.linalg.norm(v - p - u[:, None] * (q - p), axis=1)
            m = d < dist
            dist[m], seg[m], t[m] = d[m], (fi, j), u[m]
    across = unit(joints['pinky'][0] - joints['index'][0])
    palm = unit(np.cross(across, along)) * (1 if side == 'l' else -1)
    if palm @ (joints['middle'][3] - joints['middle'][0] - along * ((joints['middle'][3] - joints['middle'][0]) @ along)) < 0:
        palm = -palm
    hinge = unit(np.cross(along, palm))
    out = v.copy()
    for fi, n in enumerate(fingers):
        way = [unit(joints[n][j + 1] - joints[n][j]) for j in range(3)]
        if n == 'index' and not fist:
            goal = [unit(axis + 0.10 * along)] * 3
        elif n == 'thumb':
            goal = [unit(way[0] + 0.5 * palm), unit(way[1] + 0.8 * palm + 0.5 * across), unit(palm + across)]
        else:
            goal = [np.array(Matrix.Rotation(math.radians(a), 3, Vector(hinge))) @ along for a in (70, 165, 235)]
        base = joints[n][0]
        for j in range(3):
            turn = np.array(Vector(way[j]).rotation_difference(Vector(goal[j])).to_matrix())
            m = (seg[:, 0] == fi) & (seg[:, 1] == j) & (t > (0.02 if j == 0 else -1))
            out[m] = (v[m] - joints[n][j]) @ turn.T + base
            base = base + turn @ (joints[n][j + 1] - joints[n][j])
    b.open = b.open.copy()
    b.open[ids] = (out - v).astype(np.float32)


def coal(k, name, dark='#1c1210', scale=9.0, hot=1.0, amount=0.5):
    """Glimmende Kohle fuer starre Teile: schwarz, nur in den Ritzen Glut (Rauschen im Objektraum)."""
    mat = k.metal(name, dark, dirt='#0a0707', edge=dark, metallic=0.0, rough=0.9)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    tc, noise, ramp = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeValToRGB')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = scale, 4
    l.new(tc.outputs['Object'], noise.inputs['Vector'])
    l.new(noise.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    base = 0.62 - 0.25 * amount
    e[0].position, e[0].color = base, (0, 0, 0, 1)
    e[1].position, e[1].color = base + 0.24, srgb('#ffae4a')
    e.new(base + 0.07).color = srgb('#5a1a0c')
    e.new(base + 0.15).color = srgb('#c8501a')
    b = n.get('Principled BSDF')
    l.new(ramp.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = hot
    return mat


def dent(k, name, scale=6.0, strength=0.5):
    """Beulen und Narben im Metall."""
    nt = k.mats[name].node_tree
    n, l = nt.nodes, nt.links
    tc, noise, bump = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeBump')
    noise.inputs['Scale'].default_value, noise.inputs['Detail'].default_value = scale, 3
    bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = strength, 0.05
    l.new(tc.outputs['Object'], noise.inputs['Vector'])
    l.new(noise.outputs[0], bump.inputs['Height'])
    l.new(bump.outputs[0], n.get('Principled BSDF').inputs['Normal'])


def scream(b, angle=24):
    """Aufgerissener Mund: Unterkiefer klappt in Ruhehaltung auf. Vor `hide` aufrufen."""
    v0 = b.whole[0]
    x, y, z = v0.T
    size, down = b.size, 1 - corpse.ramp(z, 1.834, 1.842)
    on = corpse.ramp(b.of['head'], 0.35, 0.7) * down * corpse.ramp(x, 0.030, 0.062) * corpse.ramp(z, 1.76, 1.79)
    a = np.radians(angle) * on
    px, pz = x - 0.035, z - 1.868
    move = np.stack([px * np.cos(a) + pz * np.sin(a) - px, 0 * y, -px * np.sin(a) + pz * np.cos(a) - pz], 1)
    b.v = b.v + move * size
    lips = corpse.ramp(b.of['head'], 0.4, 0.8) * corpse.ramp(x, 0.07, 0.10) * np.exp(-((z - 1.838) / 0.008) ** 2) * (np.abs(y) < 0.042)
    b.tone[:, 0] = np.maximum(b.tone[:, 0], np.clip(1.5 * lips, 0, 1))
    b.tone[:, 1] *= 1 - np.clip(lips, 0, 1)


def grow(poses, f):
    """Posen (Meterangaben) fuer eine groessere Gestalt umrechnen."""
    if isinstance(poses, dict) and ('x' in poses or 'fr' in poses):
        out = dict(poses)
        for n in ('x', 'y', 'z'):
            if n in out:
                out[n] = out[n] * f
        for n in ('fr', 'fl'):
            if out.get(n) is not None:
                out[n] = (out[n][0] * f, out[n][1] * f, out[n][2])
        for n in ('hr', 'hl', 'gr', 'gl'):
            if out.get(n) is not None:
                out[n] = tuple(v * f for v in out[n])
        return out
    return {k: grow(v, f) for k, v in poses.items()} if isinstance(poses, dict) else [grow(p, f) for p in poses]


def around(k, joint, rx, ry, z=0.0, x=0.0, arc=(-170, 170), n=17):
    """Oberkante fuer drape: Bogen um ein Gelenk (Grad, 0 = vorn, -90 = Kamera)."""
    rim = [corpse.on(k, joint, (x + rx * math.cos(q), ry * math.sin(q), z)) for q in np.radians(np.linspace(*arc, n))]

    def top(u):
        p = np.array([f() for f in rim])
        return np.stack([np.interp(u, np.linspace(0, 1, n), p[:, i]) for i in range(3)], 1)
    return top


def folds(count=11, char=0.55, stain=None):
    """Toene fuer eine Tuchbahn: Falten, unten verkohlt."""
    def tone(u, t):
        w = np.cos(count * math.pi * u + 2.0 * np.sin(5 * u))
        return 0.65 * corpse.ramp(-w, 0.1, 0.9), 0.45 * corpse.ramp(w, 0.4, 1.0), np.maximum(corpse.ramp(t, char, 1.0), stain(u, t) if stain else 0)
    return tone


def hood(k, joint, mat, rows, arc=(-180, 180), thick=0.012, line='haube', folds=7, dirty=None, lumpy=0.0, seed=1, n=30):
    """Stoff ueber dem Kopf: Platte mit gemalten Falten; dirty = (z oben, z unten) faerbt dazwischen in `second`, lumpy = Beulen."""
    from body import set_tone
    o = plate(k, joint, mat, rows, arc=arc, n=n, thick=thick, line=line)
    p = np.array([q.co[:] for q in o.data.vertices])
    a = np.arctan2(p[:, 1], p[:, 0])
    if lumpy:
        bulge = 1 + lumpy * cloud(p, 0.11, seed)[:, None] * [1, 1, 0.4]
        p = p * bulge
        o.data.vertices.foreach_set('co', p.astype(np.float32).ravel())
        o.data.update()
    fold = np.sin(a * folds + p[:, 2] * 16 + 1.5 * cloud(p, 0.2, seed + 1))
    stain = corpse.ramp(-p[:, 2], -dirty[0], -dirty[1]) if dirty else 0 * a
    set_tone(o.data, np.stack([0.75 * corpse.ramp(-fold, 0.2, 0.9), 0.5 * corpse.ramp(fold, 0.4, 1.0), stain], 1))
    return o


def stone(k, name, color, shade, light, moss='#5c6a3a', cell=5.0, green=0.5, crack=0.05, **kw):
    """Behauener Stein: Fugen und Risse (Voronoi im Objektraum), fleckig verwittert, Moos auf allem, was nach oben zeigt. Toene wie kit.soft."""
    kw = {**dict(rough=0.95, spec=0.08, ao=0.10, bump=(16, 0.5)), **kw}
    mat = k.soft(name, color, shade, light=light, tone=True, **kw)
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    b = n.get('Principled BSDF')
    base = b.inputs['Base Color'].links[0].from_socket

    def ramp(src, a, z):
        r = n.new('ShaderNodeMapRange')
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, z
        l.new(src, r.inputs['Value'])
        return r.outputs[0]
    tc, blot, vor, wob = n.new('ShaderNodeTexCoord'), n.new('ShaderNodeTexNoise'), n.new('ShaderNodeTexVoronoi'), n.new('ShaderNodeTexNoise')
    blot.inputs['Scale'].default_value, blot.inputs['Detail'].default_value = 5.0, 6
    wob.inputs['Scale'].default_value = 9.0
    vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = cell
    l.new(tc.outputs['Object'], blot.inputs['Vector'])
    l.new(tc.outputs['Object'], wob.inputs['Vector'])
    mix = n.new('ShaderNodeVectorMath')  # Risse laufen nicht gerade
    mix.operation = 'MULTIPLY_ADD'
    mix.inputs[1].default_value = (0.16, 0.16, 0.16)
    l.new(wob.outputs['Color'], mix.inputs[0])
    l.new(tc.outputs['Object'], mix.inputs[2])
    l.new(mix.outputs[0], vor.inputs['Vector'])
    base = k._mix(nt, base, srgb(shade), ramp(blot.outputs[0], 0.56, 0.74))
    geo, sep, both = n.new('ShaderNodeNewGeometry'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeMath')
    l.new(geo.outputs['Normal'], sep.inputs[0])
    both.operation = 'MULTIPLY'
    l.new(ramp(sep.outputs[2], -0.1, 0.7), both.inputs[0])
    l.new(ramp(blot.outputs[0], 0.60 - 0.25 * green, 0.68 - 0.25 * green), both.inputs[1])
    base = k._mix(nt, base, srgb(moss), both.outputs[0])
    base = k._mix(nt, base, srgb(shade), ramp(vor.outputs['Distance'], crack, crack * 0.3))
    l.new(base, b.inputs['Base Color'])
    return mat


def sleeve(k, side, mat, state, long=0.34, r=0.075, at=-0.06, seed=3, tone=None, rag=0.35):
    """Weiter Aermel: haengt vom Unterarm herab."""
    return drape(k, 'aermel_' + side, mat, around(k, 'fore_' + side, r, r, at, arc=(-179, 179)), long, state, rows=10, cols=22, rag=rag, sway=0.04, tone=tone or folds(9, 0.6), seed=seed, out=0.0)


def hang(k, state, front, back, rx, body=0.175):
    """Ueberwurf aus Vorder- und Rueckenbahn (drape, haengt mit Radius rx von der Brust): vorn und hinten nie im Bauch. Nach der Pose aufrufen."""
    m = np.array(k.joints['chest'].matrix_world)
    way = np.array([m[0, 0], m[1, 0]])
    way = way / max(np.linalg.norm(way), 1e-6)
    slip = (np.array(k.joints['hips'].matrix_world.translation)[:2] - m[:2, 3]) @ way
    state[front + '_push'] = way * max(0.0, slip + body - rx)
    state[back + '_push'] = way * min(0.0, slip - body + rx)


def slab(k, joint, mat, outline, x, thick, bevel=0.008, line=None):
    """Brett quer zum Gelenk: Umriss (y, z) gegen den Uhrzeiger, Vorderseite bei x, nach hinten thick stark (Schilde, Tafeln)."""
    import bpy
    n = len(outline)
    v = [(x, y, z) for y, z in outline] + [(x - thick, y, z) for y, z in outline]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new('brett')
    me.from_pydata(v, [], f)
    me.update()
    o = bpy.data.objects.new('brett', me)
    k.scene.collection.objects.link(o)
    return k._finish(o, joint, mat, (0, 0, 0), (0, 0, 0), bevel, line)
