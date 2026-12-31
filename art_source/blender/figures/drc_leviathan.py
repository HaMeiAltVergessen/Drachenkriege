"""Der Leviathan, die Gestalt der Frau vom Isnef: Drachenschlange aus der Tiefsee. Der Leib bricht in Boegen aus schwarzem Wasser, sein Ende sieht niemand. Kiefer in vier Teile gespalten,
zu viele Zaehne, zu viele Augen (dasselbe Eisblau, keine Pupillen), Fuehler mit Lichtern, zerfetzte Flossen. In Kehle und Brust glueht derselbe Splitter."""
import math

import bpy
import numpy as np

import ash
import corpse
import gear
import surface
import void
from body import Flesh, Strands
from demon import horn
from mathutils import Vector

from kit import srgb
from skin import unit

FILES = {'units/enemies/drc_leviathan': 0, 'units/enemies/drc_dragon_woman_form': 0}
NO_FACE = ('units/enemies/drc_dragon_woman_form',)
SETUP = dict(ppm=106.0)
PORTRAIT = (0.45, 0.0, 2.38, 1.75)
PAINT = surface.brush(glow=('auge', 'leucht', 'glut'), halo=0.60, fine=('zahn', 'flosse', 'fuehler', 'welle'), quiet=('zahn', 'welle'), deep=(0.035, 0.055, 0.085), ink=np.array([0.070, 0.105, 0.150], np.float32))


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


def fin(k, name, way, up, high, seed, step=3):
    """Zerfetzte Rueckenflosse: Strahlen, dazwischen Haut mit Buchten."""
    rng = np.random.default_rng(seed)
    n = len(way)
    tan = unit(np.gradient(way, axis=0))
    rays = np.arange(0, n)
    tip = np.where(rays % step == 0, 1.0, rng.uniform(0.35, 0.75, n)) * high
    lean = unit(up - tan * 0.55)
    top = way + lean * tip[:, None]
    mid = way + lean * (tip * 0.5)[:, None]
    v = np.concatenate([way, mid, top])
    f = [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(2) for i in range(n - 1) if r == 0 or rng.random() > 0.16]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f)
    o = bpy.data.objects.new(name, me)
    k.scene.collection.objects.link(o)
    k._finish(o, 'leib', 'flosse', (0, 0, 0), (0, 0, 0), 0, name)
    d = o.modifiers.new('dick', 'SOLIDIFY')
    d.thickness, d.offset = 0.012, 0
    for i in rays[::step]:
        void.rod(k, 'leib', 'horn', tuple(way[i]), tuple(way[i] + lean[i] * high[i] * 1.12), 0.022, 0.003, line=name + '_s')


def coil(k, f, pts, radii, seed, hint=(0, 0, 1), lights=True, n=60):
    """Ein Stueck Leib: Schlauch, Bauchschilde, Flosse und Leuchtpunkte. -> (Weg, Richtung zum Ruecken, Dicke)"""
    way = curve(pts, n)
    r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    tan = unit(np.gradient(way, axis=0))
    up = np.array(hint, float) if np.ndim(hint) == 2 else np.repeat(np.array([hint], float), n, 0)
    up = unit(up - tan * np.sum(up * tan, 1, keepdims=True))
    side = np.cross(tan, up)
    for i in range(0, n - 2, 2):
        f.limb('leib', tuple(way[i]), 'leib', tuple(way[i + 2]), r[i], r[i + 2], 4)
    shown = way[:, 2] > 0.02
    for i in range(1, n, 2):  # Bauchschilde
        if shown[i]:
            a = np.radians(np.linspace(-46, 46, 7))[:, None]
            ash.wulst(k, 'leib', 'bauch', way[i] + r[i] * 0.985 * (-np.cos(a) * up[i] + np.sin(a) * side[i]), 0.026, line='bauch%d%d' % (seed, i % 2))
    fin(k, 'flosse%d' % seed, (way + up * r[:, None] * 0.93)[shown], up[shown], (0.62 * r + 0.08)[shown], seed)
    if lights:
        for i in range(3, n, 5):  # Leuchtpunkte in einer Reihe wie bei Tiefseefischen
            for s in (-1, 1):
                for a, size in ((-12, 0.021), (-30, 0.013)):
                    a = math.radians(a)
                    if way[i][2] > 0.12:
                        k.ball('leib', 'leucht', tuple(way[i] + r[i] * 0.99 * (math.sin(a) * up[i] + s * math.cos(a) * side[i])), size, line='leucht')
    return way, up, r


def build(k, variant):
    corpse.light(k, key=5.2, rim=7.0, fill=1.0, world=0.34, exposure=0.05)
    scaly(k, 'haut', '#1b2d38', '#04080c', '#5b7c8b', 17.0)
    k.soft('bauch', '#6f7d7c', '#1c2729', light='#aebdb8', rough=0.3, spec=0.6)
    k.soft('flosse', '#3b4d63', '#10182a', light='#7f9ab5', rough=0.4, spec=0.5, bump=(20, 0.4))
    k.soft('lid', '#0c1319', '#030507', light='#2a3b47', rough=0.15, spec=1.0)
    k.soft('horn', '#35363a', '#0b0c0e', light='#85888a', rough=0.4, spec=0.5, bump=(20, 0.35))
    k.soft('zahn', '#c6c2ac', '#4c4a3e', light='#f2efdc', rough=0.3, spec=0.6)
    k.soft('schlund', '#3a0f12', '#0c0304', light='#7a2a26', rough=0.2, spec=0.8)
    k.soft('wasser', '#0a1118', '#030507', light='#24384a', rough=0.05, spec=1.0, bump=(3, 0.3))
    k.soft('gischt', '#46607a', '#1b2a38', light='#8ba6ba', rough=0.25, spec=0.7)
    k.metal('obsidian', '#17131a', dirt='#070508', edge='#a08c94', dirt_amount=0.2, metallic=0.4, rough=0.15)
    k.glow('auge', '#a4c8ff', 0.95)
    k.glow('leucht', '#4f86ff', 1.05)
    k.glow('glut', '#ff6a1c', 2.0)
    k.glow('glutkern', '#ffc65a', 2.2)
    k.joint('leib', 'root', (0, 0, 0))
    f = Flesh(k, 'haut', 'haut', voxel=0.018, smooth=5)
    f.sole = ('leib', 0.0)  # unter Wasser ist nichts zu sehen
    # Hals: S-Bogen aus dem Wasser, der Bauch zeigt nach vorn
    neck = [(-0.42, 0.0, -0.30), (-0.62, 0.0, 0.35), (-0.66, 0.0, 0.95), (-0.40, 0.0, 1.50), (-0.22, 0.0, 1.98), (0.02, 0.0, 2.32), (0.36, 0.0, 2.42)]
    way, up, r = coil(k, f, neck, (0.36, 0.37, 0.34, 0.29, 0.24, 0.21, 0.20), 1, hint=(-1.0, 0, 0.55), n=64)
    coil(k, f, [(0.05, 0.75, -0.30), (0.12, 0.90, 0.35), (0.22, 1.28, 0.72), (0.34, 1.68, 0.35), (0.40, 1.85, -0.30)], (0.27, 0.29, 0.30, 0.27, 0.24), 2)
    coil(k, f, [(-0.62, -0.62, -0.30), (-0.72, -0.76, 0.22), (-0.84, -1.08, 0.52), (-0.96, -1.40, 0.22), (-1.02, -1.55, -0.30)], (0.22, 0.24, 0.24, 0.21, 0.18), 3)
    # Schaedel: lang, flach, Brauenwuelste
    f.blob('leib', (0.40, 0, 2.47), (0.30, 0.235, 0.205)).blob('leib', (0.30, 0, 2.42), (0.26, 0.25, 0.22))
    f.limb('leib', (0.52, 0, 2.47), 'leib', (1.02, 0, 2.37), 0.175, 0.105, 14).blob('leib', (1.05, 0, 2.375), (0.115, 0.110, 0.085))
    for y in (-1, 1):
        f.limb('leib', (0.30, y * 0.155, 2.60), 'leib', (0.78, y * 0.105, 2.50), 0.062, 0.040, 12)
        f.blob('leib', (1.08, y * 0.055, 2.435), (0.050, 0.034, 0.030))
        # Unterkiefer in vier Teilen: zwei lange vorn, zwei kurze aussen
        for a, b, c, r0 in (((0.34, y * 0.110, 2.27), (0.64, y * 0.255, 1.97), (0.94, y * 0.300, 1.80), 0.088), ((0.26, y * 0.170, 2.28), (0.38, y * 0.430, 2.06), (0.60, y * 0.580, 1.95), 0.066)):
            f.limb('leib', a, 'leib', b, r0, r0 * 0.72, 12).limb('leib', b, 'leib', c, r0 * 0.72, r0 * 0.36, 12)
            jaw = curve([a, b, c], 13)
            for i in range(2, 13):
                p = jaw[i] + np.array([0, -y * 0.010, r0 * (0.80 - 0.036 * i)])
                for row, long in ((0, 0.125 if i % 3 == 0 else 0.080), (1, 0.060)):
                    q = p + np.array([0, (-y * 0.040) * row, 0])
                    void.rod(k, 'leib', 'zahn', tuple(q), tuple(q + np.array([0.022, -y * 0.030, long * r0 / 0.080])), 0.0150 * r0 / 0.080, 0.001, line='zahn')
            void.rod(k, 'leib', 'zahn', tuple(jaw[-1] - [0.03, 0, 0]), tuple(jaw[-1] + [0.05, 0, 0.15 * r0 / 0.08]), 0.024 * r0 / 0.08, 0.001, line='zahn_h')
        for i in range(13):  # Oberkiefer: aussen lang, innen eine zweite Reihe
            t = i / 12
            x = 0.46 + 0.66 * t
            w = 0.150 - 0.075 * t
            long = (0.20 if i in (9, 11) else 0.135 if i % 2 else 0.085)
            void.rod(k, 'leib', 'zahn', (x, y * w, 2.365 - 0.055 * t), (x + 0.035, y * (w + 0.012), 2.365 - 0.055 * t - long), 0.0175, 0.001, line='zahn')
            void.rod(k, 'leib', 'zahn', (x, y * (w - 0.050), 2.360 - 0.050 * t), (x + 0.010, y * (w - 0.055), 2.290 - 0.050 * t), 0.0110, 0.001, line='zahn')
        # Augen: viele, verschieden gross, eine unregelmaessige Reihe ueber dem Kiefer
        for x, w, z, size in ((0.70, 0.150, 2.505, 0.044), (0.575, 0.186, 2.520, 0.034), (0.475, 0.214, 2.490, 0.027), (0.630, 0.176, 2.435, 0.022), (0.800, 0.133, 2.460, 0.020), (0.395, 0.236, 2.530, 0.021), (0.530, 0.206, 2.415, 0.016), (0.870, 0.118, 2.430, 0.013), (0.330, 0.250, 2.460, 0.016)):
            k.ball('leib', 'lid', (x, y * (w - 0.010), z), size * 1.45, scale=(1.15, 0.55, 0.95), line='lid')
            k.ball('leib', 'auge', (x + 0.004, y * (w + size * 0.32), z), size, scale=(1.15, 0.62, 0.85), line='auge')
        # Hoerner und Dornen nach hinten
        horn(k, 'leib', [(0.26, y * 0.130, 2.62), (0.04, y * 0.260, 2.80), (-0.26, y * 0.330, 2.86), (-0.56, y * 0.300, 2.98)], 0.062)
        horn(k, 'leib', [(0.22, y * 0.205, 2.50), (0.02, y * 0.360, 2.54), (-0.22, y * 0.440, 2.50), (-0.40, y * 0.440, 2.56)], 0.044)
        # Kiemenflosse
        g = [(0.12, y * 0.200, 2.40), (0.06, y * 0.210, 2.28), (0.00, y * 0.200, 2.16)]
        for i, p in enumerate(g):
            void.rod(k, 'leib', 'horn', p, (p[0] - 0.24 + 0.05 * i, y * (0.50 - 0.05 * i), p[2] - 0.02 - 0.05 * i), 0.018, 0.002, line='flosse_k')
        pts = [np.array(p) for p in g] + [np.array((p[0] - 0.20 + 0.04 * i, y * (0.45 - 0.05 * i), p[2] - 0.02 - 0.05 * i)) for i, p in enumerate(g)]
        me = bpy.data.meshes.new('kieme')
        me.from_pydata([tuple(p) for p in pts], [], [(0, 1, 4, 3), (1, 2, 5, 4)])
        o = bpy.data.objects.new('kieme', me)
        k.scene.collection.objects.link(o)
        k._finish(o, 'leib', 'flosse', (0, 0, 0), (0, 0, 0), 0, 'flosse_h%d' % y)
    # Schlund: nass, dahinter Glut
    f2 = Flesh(k, 'schlund', 'schlund', voxel=0.016, smooth=5)
    f2.blob('leib', (0.40, 0, 2.24), (0.21, 0.165, 0.125)).limb('leib', (0.40, 0, 2.16), 'leib', (0.86, 0, 2.03), 0.055, 0.022, 12)
    k.ball('leib', 'glut', (0.52, 0, 2.235), 0.082, scale=(1.0, 1.25, 0.75), line='glut_s')
    k.ball('leib', 'glutkern', (0.565, -0.02, 2.235), 0.050, scale=(1.0, 1.25, 0.7), line='glut_k')
    gear.glow_lamp(k, 'leib', (0.80, 0, 2.16), '#ff7a2c', 14.0)
    # Splitter in der Brust, Risse laufen von ihm weg
    i = 22
    heart, out = way[i] - up[i] * r[i] * 0.90, -up[i]
    for j, (dy, dz, long, thick) in enumerate(((0, 0, 0.34, 0.062), (0.09, 0.05, 0.20, 0.038), (-0.08, -0.06, 0.22, 0.040), (0.03, -0.12, 0.15, 0.030), (-0.06, 0.10, 0.17, 0.032))):
        corpse.shard(k, 'leib', 'obsidian', tuple(heart + [0, dy, dz]), tuple(out + [0, dy * 4, 0.25 + dz * 3]), long, thick, seed=j, line='splitter%d' % j)
    rng = np.random.default_rng(5)
    for j in range(9):
        a = 2 * math.pi * j / 9 + rng.uniform(-0.2, 0.2)
        last, at, ang = None, i, 0.0
        for step in range(5):
            d = 0.07 + 0.085 * step
            aa = a + rng.uniform(-0.28, 0.28)
            idx = int(np.clip(i + round(d * math.sin(aa) / np.linalg.norm(way[1] - way[0])), 0, len(way) - 1))
            phi = d * math.cos(aa) / r[idx]
            side = np.cross(unit(way[min(idx + 1, 63)] - way[idx - 1]), up[idx])
            p = way[idx] + r[idx] * 1.02 * (-math.cos(phi) * up[idx] + math.sin(phi) * side)
            if last is not None:
                void.rod(k, 'leib', 'glut', tuple(last), tuple(p), 0.017 - 0.003 * step, 0.014 - 0.003 * step, line='glut_r')
            last = p
    k.ball('leib', 'glutkern', tuple(heart + out * 0.02), 0.070, scale=(0.6, 1.0, 1.1), line='glut_b')
    gear.glow_lamp(k, 'leib', tuple(heart + out * 0.30), '#ff7a2c', 10.0)
    # Fuehler: zwei lange von der Stirn mit Lichtern, Barteln am Kinn
    strands, ends = [], []
    for y in (-1, 1):
        strands.append(curve([(0.62, y * 0.06, 2.60), (0.86, y * 0.16, 2.96), (1.22, y * 0.30, 3.00), (1.42, y * 0.36, 2.72)], 14))
        strands.append(curve([(1.10, y * 0.07, 2.36), (1.30, y * 0.20, 2.26), (1.36, y * 0.30, 2.00), (1.24, y * 0.36, 1.78)], 14))
        strands.append(curve([(0.95, y * 0.19, 1.88), (0.98, y * 0.24, 1.70), (0.88, y * 0.28, 1.52), (0.94, y * 0.30, 1.36)], 14))
    for p, size in zip(strands, (0.052, 0.024, 0.020) * 2):
        ends.append((p[-1], size))
        k.ball('leib', 'leucht', tuple(p[-1]), size, scale=(1, 1, 1.25), line='leucht_f')
    m = lambda: np.array([(p @ np.array(k.joints['leib'].matrix_world)[:3, :3].T) for p in strands])
    Strands(k, 'fuehler', 'flosse', m, [0.030, 0.021, 0.017] * 2, sides=8, tip=0.35, taper=1.2)
    # Augen am Hals: sie hoeren am Schaedel nicht auf
    rng = np.random.default_rng(21)
    for j in range(30):
        q, s = int(rng.integers(20, 60)), 1 if j % 2 else -1
        a, size = math.radians(rng.uniform(-8, 52)), rng.uniform(0.014, 0.036)
        side = np.cross(unit(way[q + 1] - way[q - 1]), up[q])
        n = math.sin(a) * up[q] + s * math.cos(a) * side
        turn = [math.degrees(v) for v in Vector(n).to_track_quat('X', 'Z').to_euler()]
        k.ball('leib', 'lid', tuple(way[q] + r[q] * 0.985 * n), size * 1.5, scale=(0.5, 1.1, 0.9), rot=turn, line='lid')
        k.ball('leib', 'auge', tuple(way[q] + (r[q] + size * 0.45) * n), size, scale=(0.6, 1.1, 0.8), rot=turn, line='auge')
    # Tentakel tasten rundum aus dem Wasser
    arms = [curve(p, 18) for p in (
        [(0.75, -0.35, -0.05), (0.82, -0.42, 0.30), (0.70, -0.62, 0.55), (0.86, -0.74, 0.74), (1.02, -0.66, 0.66)],
        [(0.95, 0.42, -0.05), (1.02, 0.46, 0.34), (1.18, 0.36, 0.60), (1.10, 0.22, 0.82), (0.96, 0.26, 0.92)],
        [(-1.15, -0.30, -0.05), (-1.24, -0.34, 0.50), (-1.12, -0.52, 0.90), (-1.26, -0.66, 1.20), (-1.40, -0.56, 1.28)],
        [(-0.60, 0.80, -0.05), (-0.66, 0.84, 0.60), (-0.50, 1.00, 1.05), (-0.62, 1.18, 1.34), (-0.80, 1.14, 1.40)])]
    m2 = lambda: np.array([p @ np.array(k.joints['leib'].matrix_world)[:3, :3].T for p in arms])
    Strands(k, 'tentakel', 'haut', m2, [0.080, 0.072, 0.070, 0.066], sides=10, tip=0.12, taper=1.1)
    for p in arms:  # Saugnaepfe
        for i in range(3, 17):
            k.ball('leib', 'bauch', tuple(p[i] + np.array([0.03, -0.045, 0.0]) * (1.25 - i / 17)), 0.024 * (1.15 - i / 17), scale=(0.7, 0.7, 1), line='napf')
    # Schwarzes Wasser: Flecken um jeden Bogen, Wellenringe, Gischt
    pool = Flesh(k, 'wasser', 'wasser', voxel=0.022, smooth=8)
    pool.sole = ('leib', 0.0)
    rng = np.random.default_rng(8)
    spots = ((-0.55, 0.0, 0.62), (0.08, 0.80, 0.46), (0.38, 1.80, 0.38), (-0.66, -0.68, 0.40), (-0.98, -1.48, 0.32), (0.72, -0.34, 0.36), (0.95, 0.44, 0.34))
    for x, y, size in spots:
        pool.blob('leib', (x, y, 0.0), (size, size, 0.045))
        for i in range(9):
            a = 2 * math.pi * i / 9 + rng.uniform(-0.2, 0.2)
            pool.blob('leib', (x + size * 0.85 * math.cos(a), y + size * 0.85 * math.sin(a), 0.0), (size * rng.uniform(0.28, 0.5), size * rng.uniform(0.28, 0.5), 0.042))
    for a, b in zip(spots, spots[1:2] + spots[2:3] + ((-0.55, 0.0, 0.62),) + spots[3:4] + (spots[0], spots[5])):  # Flecken verbinden
        for t in np.linspace(0, 1, 6):
            pool.blob('leib', (a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t, 0.0), (0.30, 0.30, 0.040))
    for x, y, size in spots:
        for q in (0.80, 1.02):
            a = np.linspace(0, 2 * math.pi, 44, endpoint=False)
            w = size * q * (1 + 0.035 * np.sin(6 * a + x * 9))
            ash.wulst(k, 'leib', 'gischt', np.stack([x + w * np.cos(a), y + w * np.sin(a), 0 * a + 0.040], 1), 0.0075, closed=True, line='welle')
        for i in range(12):  # Spritzer
            a = 2 * math.pi * i / 12 + rng.uniform(-0.2, 0.2)
            d = size * 0.72
            void.rod(k, 'leib', 'gischt', (x + d * math.cos(a), y + d * math.sin(a), 0.02), (x + d * 1.16 * math.cos(a), y + d * 1.16 * math.sin(a), rng.uniform(0.09, 0.20)), 0.017, 0.003, line='welle_g')
