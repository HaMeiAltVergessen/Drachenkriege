"""Daemonen: viele Formen. Die meisten eint Horn und verbrannte Haut, alle das Feuer, das in ihren Rissen brennt."""
import math

import bpy
import numpy as np

import ash
import gear
import grasp
import person
import surface
import void
from body import Strands
from kit import srgb
from skin import unit


def spike(k, joint, a, b, r, mat='kante'):
    void.rod(k, joint, mat, tuple(a), tuple(b), r, 0.003, line='dorn')


def claws(k, b, side, rest, size=1.0):
    """Krallen an den Fingerspitzen; rest = Fingerversatz der offenen Ruhehand (b.open / b.size vor grasp.fingers)."""
    back = np.linalg.inv(b.bind['hand_' + side])
    flat, now = b.v + rest * b.size, b.v + b.open
    for n in ('thumb',) + grasp.FINGERS:
        base, tip = b.bone['%s_03_%s' % (n, side)]
        i, j = (np.argmin(np.linalg.norm(flat - p, axis=1)) for p in (base, tip))
        way = unit(now[j] - now[i])
        a, c = now[j] - way * 0.015 * size, now[j] + way * 0.085 * size
        void.rod(k, 'hand_' + side, 'zahn', tuple((back @ [*a, 1])[:3]), tuple((back @ [*c, 1])[:3]), 0.021 * size, 0.002, line='kralle')


def horn(k, joint, pts, r, mat='horn', rings=None):
    """Geriffeltes Horn entlang Punkten, laeuft spitz zu; rings = Material fuer Schmuckringe."""
    pts = np.array(pts, float)
    u = np.linspace(0, len(pts) - 1, 15)
    i = np.minimum(u.astype(int), len(pts) - 2)
    t = (u - i)[:, None]
    get = lambda j: pts[np.clip(j, 0, len(pts) - 1)]
    a, b, c, d = get(i - 1), get(i), get(i + 1), get(i + 2)
    p = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    for j in range(14):
        w0, w1 = r * (1 - (j / 14) ** 1.4), r * (1 - ((j + 1) / 14) ** 1.4)
        void.rod(k, joint, mat, tuple(p[j]), tuple(p[j + 1]), w0 * 1.06, max(w1 * 0.94, 0.002), line='horn%s%d' % (joint, pts[-1][1] > 0), verts=9)
        if rings and j in (3, 5):
            void.rod(k, joint, rings, tuple(p[j]), tuple(p[j] + (p[j + 1] - p[j]) * 0.45), w0 * 1.22, w0 * 1.22, line='hornring%d%d' % (j, pts[-1][1] > 0), verts=12)


def mats(k, tones=('#4e2018', '#150705', '#8c4a36'), hot=2.2):
    ash.cinder(k, 'haut', *tones[:2], light=tones[2], hot=hot, rough=0.55, spec=0.35, bump=(14, 0.45))
    k.soft('horn', '#3a302b', '#0f0a08', light='#857668', rough=0.45, spec=0.4, bump=(24, 0.35))
    k.soft('zahn', '#a89c88', '#3a2f28', light='#e6dcc8', rough=0.4, spec=0.4)
    k.soft('schlund', '#2a0a05', '#0a0302')
    surface.steel(k, 'obsidian', '#454040', '#6e3315', '#b9aca2', dents=0.8, scale=5, amount=0.90)
    surface.steel(k, 'kante', '#7a6c64', '#6e3315', '#dccfc2', dents=0.3, scale=9, amount=0.7)
    surface.steel(k, 'gold', '#cf9a3a', '#5a3410', '#ffe7a0', dents=0.3, scale=10)
    surface.leather(k, 'leder', '#33211a', '#0f0805', '#6b4a38')
    surface.cloth(k, 'lumpen', '#3a231c', '#120906', '#6b4435', soil=0.8, worn=0.9)
    k.glow('glut', '#ff6a1c', 2.2)
    k.glow('glutkern', '#ffa62e', 1.5)


def ember_hide(k, name, scale=6.0, hot=2.2, tones=('#4e2018', '#150705', '#8c4a36'), spread=0.0):
    """Dieselbe Haut fuer verschmolzene Leiber (body.Flesh): Risse als Knoten im Material, weil diese Netze keine gemalten Toene haben. spread > 0 = mehr Risse."""
    mat = k.soft(name, *tones[:2], light=tones[2], rough=0.55, spec=0.35, bump=(16, 0.6))
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    at, cell, spots, thin, gate, mul, ramp = (n.new('ShaderNode' + t) for t in ('TexCoord', 'TexVoronoi', 'TexNoise', 'MapRange', 'MapRange', 'Math', 'ValToRGB'))
    cell.feature, mul.operation = 'DISTANCE_TO_EDGE', 'MULTIPLY'
    cell.inputs['Scale'].default_value, spots.inputs['Scale'].default_value = scale, 2.6
    for t in (cell, spots):
        l.new(at.outputs['Object'], t.inputs['Vector'])
    for r, src, a, z in ((thin, cell.outputs['Distance'], 0.055, 0.0), (gate, spots.outputs[0], 0.46 - spread, 0.58 - spread)):
        r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = a, z
        l.new(src, r.inputs['Value'])
    l.new(thin.outputs[0], mul.inputs[0])
    l.new(gate.outputs[0], mul.inputs[1])
    l.new(mul.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.10, (0, 0, 0, 1)
    e[1].position, e[1].color = 1.0, srgb('#ffbe5a')
    for p, c in ((0.35, '#4a160c'), (0.60, '#b8420f'), (0.85, '#f08428')):
        e.new(p).color = srgb(c)
    b = n.get('Principled BSDF')
    l.new(ramp.outputs[0], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = hot
    return mat


def burnt(b, cell=0.10, width=0.013, amount=0.5, seed=3):
    """Glut in den Rissen der Haut: fleckig, am staerksten an Brust, Schultern und Ruecken."""
    heat = ash.cracks(b.v, cell * b.size, width * b.size, seed)
    spots = np.sin(9 * b.v[:, 1] + 2 * np.sin(7 * b.v[:, 2])) + np.sin(8 * b.v[:, 2] + 5 * b.v[:, 0])
    b.tone[:, 2] = heat * np.clip((spots + 2 * amount) * 1.2, 0, 1) * (b.of['head'] < 0.6)
    b.tone[:, 0] = np.maximum(b.tone[:, 0], np.clip(ash.cracks(b.v, cell * b.size, width * 3.5 * b.size, seed) * 0.8, 0, 1))


def body(k, h, hand_r='schale', hand_l='schale', nails=0.75):
    """Nackte verbrannte Haut, Krallen an Haenden und Fuessen, Glutaugen, Zaehne."""
    b = h.body
    s = b.size
    burnt(b)
    rest = b.open.copy() / s
    grasp.fingers(b, hand_r, hand_l)
    person.face(k, h, iris='glut', keep=np.ones(len(b.v), bool))
    person.gaze(k, h, 'glutkern', 0.75)
    for side, name in (('r', hand_r), ('l', hand_l)):
        if name != 'griff':
            claws(k, b, side, rest, nails)
        for i in (-1, 0, 1):
            k.cyl('toe_' + side, 'zahn', (0.085 * s, 0.030 * i * s, -0.008), 0.017 * s, 0.09 * s, r2=0.002, rot=(0, 104, 9 * i), verts=7, line='kralle_f')
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')
    return e


def ears(k, e, s, long=0.17):
    for y in (-1, 1):
        void.rod(k, 'head', 'haut', (e[0] - 0.085 * s, y * 0.080 * s, e[2] - 0.02 * s), (e[0] - 0.17 * s, y * (0.080 + long) * s, e[2] + 0.06 * s), 0.030 * s, 0.003, line='ohr%d' % y, verts=8)


def fangs(k, e, s, count=5, out=0.0):
    """Offene Zahnreihe vor dem Mund, dahinter Glut."""
    e = e + np.array([out * s, 0, 0])
    k.ball('head', 'glut', (e[0] + 0.004 * s, 0, e[2] - 0.073 * s), 0.036 * s, scale=(0.5, 1.15, 0.42), line='glut_m')
    for i in range(count):
        u = 2 * i / (count - 1) - 1
        for v in (-1, 1):
            big = 1.5 if abs(u) == 1 else 1.0
            x, z = e[0] + (0.026 - 0.020 * u * u) * s, e[2] + (-0.073 + v * 0.021) * s
            void.rod(k, 'head', 'zahn', (x, u * 0.036 * s, z), (x + 0.006 * s, u * 0.038 * s, z - v * 0.024 * big * s), 0.0070 * s, 0.001, line='zahn')


def tail(k, s, long=0.8, up=0.25, y=0.0):
    t = np.linspace(0, 1, 9)
    pts = np.stack([-0.10 * s - long * s * np.sin(1.5 * t), y * t, 0.02 * s - 0.42 * s * np.sin(math.pi * np.minimum(t * 1.15, 1)) + up * s * t ** 3], 1)
    for i in range(8):
        void.rod(k, 'hips', 'haut', tuple(pts[i]), tuple(pts[i + 1]), (0.042 - 0.0042 * i) * s, (0.038 - 0.0042 * i) * s, line='schwanz', verts=9)
    way = unit(pts[-1] - pts[-2])
    for v in (-1, 0, 1):
        void.rod(k, 'hips', 'horn', tuple(pts[-1] - way * 0.02), tuple(pts[-1] + (way * (0.14 if v == 0 else 0.05) + np.array([0, v * 0.07, 0.02 * abs(v)])) * s), 0.022 * s, 0.002, line='schwanzspitze')


def membrane(k, joint, mat, wrist, tips, bay=0.25, rag=0.12, seed=1, line='haut_w'):
    """Fledermaushaut zwischen den Fluegelfingern (vom Handgelenk zu den Spitzen), Saum eingebuchtet und zerrissen."""
    rng = np.random.default_rng(seed)
    w = np.array(wrist, float)
    v, f = [], []
    n, m = 9, 9
    for p, q in zip(tips, tips[1:]):
        base = len(v)
        for s in np.linspace(0, 1, n):
            end = w + (np.array(p) * (1 - s) + np.array(q) * s - w) * (1 - bay * math.sin(math.pi * s) - rag * rng.random() * math.sin(math.pi * s))
            for t in np.linspace(0.02, 1, m):
                v.append(tuple(w + (end - w) * t + np.array([-0.05 * math.sin(math.pi * s) * t, 0, 0])))
        f += [(base + i * m + j, base + i * m + j + 1, base + (i + 1) * m + j + 1, base + (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]
    me = bpy.data.meshes.new('haut')
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new('haut', me)
    k.scene.collection.objects.link(o)
    k._finish(o, joint, mat, (0, 0, 0), (0, 0, 0), 0, line)
    sol = o.modifiers.new('dick', 'SOLIDIFY')
    sol.thickness = 0.008
    for p in me.polygons:
        p.use_smooth = True


def curve(pts, n=60):
    """Weicher Weg durch die Punkte (Catmull-Rom)."""
    p = np.array(pts, float)
    u = np.linspace(0, len(p) - 1, n)
    i = np.minimum(u.astype(int), len(p) - 2)
    t = (u - i)[:, None]
    get = lambda j: np.where((j < 0)[:, None], 2 * p[0] - p[1], np.where((j >= len(p))[:, None], 2 * p[-1] - p[-2], p[np.clip(j, 0, len(p) - 1)]))
    a, b, c, d = get(i - 1), get(i), get(i + 1), get(i + 2)
    return 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def scaly(k, name, color, shade, light, scale):
    """Nasse Schuppenhaut: dunkle Fugen zwischen den Zellen."""
    mat = k.soft(name, color, shade, light=light, rough=0.22, spec=0.9, bump=(9, 0.35))
    nt = mat.node_tree
    n, l = nt.nodes, nt.links
    b = n.get('Principled BSDF')
    at, cell, edge, mix = (n.new('ShaderNode' + t) for t in ('TexCoord', 'TexVoronoi', 'MapRange', 'MixRGB'))
    cell.feature = 'DISTANCE_TO_EDGE'
    cell.inputs['Scale'].default_value = scale
    edge.inputs['From Min'].default_value, edge.inputs['From Max'].default_value = 0.02, 0.12
    l.new(at.outputs['Object'], cell.inputs['Vector'])
    l.new(cell.outputs['Distance'], edge.inputs['Value'])
    old = b.inputs['Base Color'].links[0].from_socket
    mix.inputs[1].default_value = srgb(shade)
    l.new(edge.outputs[0], mix.inputs[0])
    l.new(old, mix.inputs[2])
    l.new(mix.outputs[0], b.inputs['Base Color'])


def tongues(k, name, mat, joint, roots, ways, long, r, seed=3, rise=0.55):
    """Feuerzungen von Punkten eines Gelenks: erst entlang `ways`, dann nach oben."""
    rng = np.random.default_rng(seed)
    n, t = len(roots), np.linspace(0, 1, 9)
    size, shift = long * rng.uniform(0.6, 1.25, n), rng.random(n) * 6.28

    def points():
        m = np.array(k.joints[joint].matrix_world)
        p, w = roots @ m[:3, :3].T + m[:3, 3], unit(ways @ m[:3, :3].T)
        q = p[:, None] + w[:, None] * (size[:, None] * t * (1 - 0.35 * t))[..., None]
        q[..., 2] += rise * size[:, None] * t ** 1.8
        q[..., 1] += 0.10 * size[:, None] * np.sin(5 * t + shift[:, None]) * t
        q[..., 0] += 0.10 * size[:, None] * np.cos(4 * t + shift[:, None]) * t
        return q
    return Strands(k, name, mat, points, r * rng.uniform(0.7, 1.2, n), sides=8, tip=0.02, taper=1.2)


def breath(k, joint, at, way, long, wide, light=4.0, seed=3):
    """Feuerstoss aus dem Maul: drei Lagen Zungen in Richtung `way`."""
    rng = np.random.default_rng(seed)
    way = unit(np.array(way, float))
    for lage, (color, watt, count, size) in enumerate((('#d63a16', 1.4, 16, 1.0), ('#ff9a2c', 1.7, 13, 0.80), ('#ffe49a', 2.0, 8, 0.52))):
        k.glow('atem%d' % lage, color, watt)
        off = rng.normal(0, 1, (count, 3)) * wide * 0.28 * size
        tongues(k, 'flamme_a%d' % lage, 'atem%d' % lage, joint, np.array(at, float) + off, way + off / wide * 0.55, long * size, wide * 0.42 * size, seed=seed + lage, rise=0.22)
    gear.glow_lamp(k, joint, tuple(np.array(at, float) + way * long * 0.5), '#ffa04a', light)
