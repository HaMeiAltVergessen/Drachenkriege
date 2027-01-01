"""Einzelteile, die eine Figur glaubhaft machen: Stiefel, Riemen mit Schnalle, Nieten, Borten, feines Haar, Zoepfe, Flammen, Flammberg."""
import math

import bpy
import numpy as np

import ash
import hero
import person
import void
from body import Strands
from kit import srgb
from skin import unit


# --- Stiefel ------------------------------------------------------------------------------------

def _loft(k, joint, mat, rings, line, turn=0.0, subdiv=1):
    """Huelle aus geschlossenen Querschnitten (n x m x 3)."""
    rings = np.asarray(rings, float)
    n, m = rings.shape[:2]
    faces = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
    faces += [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]
    me = bpy.data.meshes.new(line)
    me.from_pydata(rings.reshape(-1, 3).tolist(), [], faces)
    o = bpy.data.objects.new(line, me)
    k.scene.collection.objects.link(o)
    k._finish(o, joint, mat, (0, 0, 0), (0, 0, turn), 0, line)
    for p in me.polygons:
        p.use_smooth = True
    if subdiv:
        o.modifiers.new('fein', 'SUBSURF').render_levels = subdiv
    return o


def boots(k, h, mat, sole, top=0.80, cuff=None, push=0.030, straps=None, buckle=None):
    """Stiefel mit Sohle und Absatz: Schaft am Bein, Schuh als eigene Form (keine Zehen). top = Anteil der Kniehoehe, cuff = Material des Umschlags."""
    b = h.body
    x, y, z = b.v.T
    w, s0 = b.of, b.size
    knee, ankle = b.head_of('shin_l')[2], b.head_of('foot_l')[2]
    shaft = (sum(w[j + s] for j in ('shin_', 'foot_') for s in 'lr') > 0.5) & (z < knee * top) & (z > ankle * 0.75)
    ash.garment(k, 'schaft', mat, b, shaft, None, rounds=40, push=push)
    for s in 'lr':
        foot = b.of['foot_' + s] + b.of['toe_' + s] > 0.5
        base, toe = b.head_of('foot_' + s), b.head_of('toe_' + s)
        ahead = unit((toe - base) * [1, 1, 0])
        along = (b.v[foot] - base) @ ahead
        heel, tip = along.min() - 0.012 * s0, along.max() + 0.020 * s0
        turn = math.degrees(math.atan2(ahead[1], ahead[0]))
        t = np.array([0.0, 0.05, 0.20, 0.38, 0.55, 0.72, 0.87, 0.96, 1.0])
        half = np.array([0.020, 0.034, 0.041, 0.040, 0.046, 0.054, 0.049, 0.034, 0.014]) * s0
        high = np.array([0.050, 0.090, 0.128, 0.120, 0.096, 0.078, 0.064, 0.050, 0.034]) * s0
        floor = -base[2] + 0.020 * s0
        a = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        cy, cz = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.75, np.maximum(np.sin(a), -0.25)
        xs = heel + (tip - heel) * t
        _loft(k, 'foot_' + s, mat, [np.stack([0 * a + q, r * cy * (1 - 0.35 * np.maximum(cz, 0) ** 2), floor + g * np.maximum(cz, 0)], 1) for q, r, g in zip(xs, half, high)], 'schuh' + s, turn)
        under = lambda lo, hi, grow: [np.stack([0 * a + q, (r + grow) * np.cos(a), np.where(np.sin(a) > 0, hi, lo)], 1) for q, r in zip(xs + np.linspace(-grow, grow, len(xs)), half)]
        _loft(k, 'foot_' + s, sole, under(floor - 0.020 * s0, floor + 0.004 * s0, 0.006 * s0), 'sohle' + s, turn, 0)
        if cuff:
            r = 0.082 * s0
            ash.plate(k, 'shin_' + s, cuff, [(-knee * (1 - top) - 0.055 * s0, r * 1.02, r), (-knee * (1 - top) + 0.015 * s0, r * 1.18, r * 1.14)], line='stulpe' + s, thick=0.012)
        for i, q in enumerate(straps and (0.022, 0.085) or ()):
            r = (0.066 if i == 0 else 0.060) * s0
            hoehe = -(knee - ankle) + q * s0 + 0.03
            k.ring('shin_' + s, straps, (0.006, 0, hoehe), r, 0.010 * s0, rot=(0, 10 if i else -8, 0), line='riemchen%d%s' % (i, s))
            if buckle:
                k.box('shin_' + s, buckle, (0.045 * s0, (-1 if s == 'r' else -1) * 0.052 * s0, hoehe), (0.020, 0.020, 0.030), rot=(0, 0, -50), bevel=0.004, line='schnallchen%d%s' % (i, s))


# --- Auf der Kleidung ---------------------------------------------------------------------------

class Front:
    """Vorderseite des bekleideten Rumpfs als Flaeche (y, z) -> Punkt und Normale; geglaettet, damit nichts in Falten versinkt."""

    def __init__(self, h, off):
        b = self.b = h.body
        self.off = off
        keep = b.of['chest'] + b.of['waist'] + b.of['hips'] + 0.6 * b.of['neck'] > 0.5
        shell = ash.loose(b, keep, 22, 0.0)
        self.own = np.where((b.n[:, 0] > 0.05) & keep)[0]
        self.v = shell[self.own]

    def at(self, y, z):
        d = (self.v[None, :, 1] - y[:, None]) ** 2 + (self.v[None, :, 2] - z[:, None]) ** 2
        near = np.argsort(d, 1)[:, :8]
        w = 1 / (np.take_along_axis(d, near, 1) + 1e-4)
        w /= w.sum(1, keepdims=True)
        x = (self.v[near][..., 0] * w).sum(1)
        n = unit((self.b.n[self.own[near]] * w[..., None]).sum(1))
        return np.stack([x, y, z], 1) + n * self.off, n

    def line(self, k, name, mat, pts, r, flat=1.0, tip=0.9, steps=None, closed=False):
        """Band oder Schnur entlang (y, z)-Punkten; flat < 1 = flaches Band der halben Breite r."""
        pts = np.asarray(pts, float)
        if closed:
            pts = np.concatenate([pts, pts[:1]])
        u = np.linspace(0, len(pts) - 1, steps or max(12, 6 * len(pts)))
        y, z = (np.interp(u, range(len(pts)), pts[:, i]) for i in (0, 1))
        p, n = self.at(y, z)
        w = self.b.weights(p)
        move = lambda q: self.b.deform(q, w)[None]
        return Strands(k, name, mat, lambda: move(p), r, flat=flat, tip=tip, outward=lambda: move(p + n * 0.05) - move(p), sides=8, taper=9.0)

    def buckle(self, k, name, mat, at, angle, wide=0.030, high=0.036, r=0.0055):
        a = math.radians(angle)
        turn = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        box = np.array([(-wide, -high), (wide, -high), (wide, high), (-wide, high)]) @ turn + at
        old, self.off = self.off, self.off + 0.012
        dense = np.concatenate([np.linspace(box[i], box[(i + 1) % 4], 7)[:-1] for i in range(4)])
        self.line(k, name, mat, dense, r, tip=1.0, closed=True, steps=len(dense) * 2)
        self.line(k, name + '_dorn', mat, [np.array([-wide * 1.2, 0]) @ turn + at, np.array([wide, 0]) @ turn + at], r * 0.8, tip=0.6)
        self.off = old

    def runes(self, k, mat, spots, size=0.07, r=0.006):
        """Runen auf Platte oder Haut: spots = (y, z) in Ruhehaltung."""
        for i, at in enumerate(spots):
            for line in person.RUNES[i % len(person.RUNES)]:
                self.line(k, 'rune', mat, np.array(line) * size + at, r, tip=0.5)

    def vine(self, k, mat, at, size, side=1, r=0.0045):
        """Ranke: S-Bogen mit eingerolltem Ende und zwei Blaettern."""
        t = np.linspace(0, 1, 26)
        a, q = 4.6 * t ** 1.4, 1 - 0.80 * t
        pts = np.stack([side * np.sin(a) * q, np.cos(a) * q - 1], 1) * size + at
        self.line(k, 'ranke', mat, pts, r, tip=0.4, steps=50)
        for i in (6, 13):
            self.line(k, 'ranke', mat, [pts[i], pts[i] + np.array([side * 0.30, 0.36]) * size], r * 1.3, tip=0.1)

    def sun(self, k, mat, at, r, rays=12, thick=0.007):
        """Ziraels Sonne: Ring und geflammte Strahlen, auf das Tuch gestickt."""
        a = np.linspace(0, 2 * math.pi, 40)
        c = np.array(at)
        self.line(k, 'sonnenring', mat, c + 0.52 * r * np.stack([np.cos(a), np.sin(a)], 1), thick, tip=1.0, steps=80)
        for i in range(rays):
            q = 2 * math.pi * (i + 0.5) / rays
            out, side = np.array([math.cos(q), math.sin(q)]), np.array([-math.sin(q), math.cos(q)])
            t = np.linspace(0, 1, 12)
            long = 0.55 if i % 2 else 0.38
            pts = c + out * (r * (0.60 + long * t))[:, None] + side * (0.055 * r * np.sin(2 * math.pi * t))[:, None]
            self.line(k, 'strahl', mat, pts, thick * 1.25, tip=0.15, steps=24)


def rivets(k, joint, mat, z, rx, ry, angles, r=0.008, loc=(0, 0, 0), rot=(0, 0, 0), line='nieten'):
    """Nieten auf einer Platte (gleiche loc/rot wie ash.plate)."""
    from mathutils import Euler, Vector
    turn = Euler([math.radians(a) for a in rot]).to_matrix()
    for a in np.radians(angles):
        k.ball(joint, mat, Vector(loc) + turn @ Vector((rx * math.cos(a), ry * math.sin(a), z)), r, line=line)


# --- Haar ---------------------------------------------------------------------------------------

def streaks(seed=1, dark=0.5, light=0.6):
    """Toene je Straehne: manche dunkel, manche hell, zur Wurzel hin dunkler."""
    def tone(n, links, sides):
        rng = np.random.default_rng(seed)
        q, t = rng.random((n, 1, 1)), np.linspace(0, 1, links)[None, :, None]
        one = np.ones((n, links, sides))
        deep = np.clip((0.35 - q) * 3, 0, 1) * dark + 0.45 * np.clip(1 - t * 4, 0, 1)
        return np.stack([np.clip(deep, 0, 1) * one, np.clip((q - 0.6) * 3, 0, 1) * light * one, 0 * one], -1)
    return tone


def tint(part, seed=1, **kw):
    """Gibt fertigen Straehnen (Strands) wechselnde Farben."""
    p = part.points()
    part.tone = streaks(seed, **kw)(p.shape[0], p.shape[1], part.sides).reshape(-1, 3)
    return part


def mane(k, h, mat, sides=0.30, back=0.32, cap=0.12, brow=0.0, loose=26, swept=0.7):
    """Volles Haar aus vielen feinen Straehnen: anliegende Kappe, Seiten, Nacken, einzelne lose Haare."""
    b, st = h.body, h.state
    head = b.head_of('head')
    fine = b.roots(b.scalp, 0.0095)
    tint(person.crop(k, mat, b, fine, cap, 0.0085, swept, 0.55), 1)
    roots = b.roots(b.scalp, 0.0135, seed=5)
    side = roots[(roots[:, 0] > head[0] - 0.03) & (roots[:, 0] < head[0] + 0.05) & (np.abs(roots[:, 1]) > 0.066)]
    rear = roots[roots[:, 0] < head[0]]
    if sides:
        tint(hero.hair(k, 'seiten', mat, b, st, side, sides, r=0.0085, back=0.04, down=1.0, wave=0.016, curl=0.014, seed=7), 2)
    if back:
        tint(hero.hair(k, 'nacken', mat, b, st, rear, back, r=0.0095, back=0.10, down=1.0, wave=0.016, curl=0.014, seed=9), 3)
    if brow:
        front = roots[(roots[:, 0] > head[0] + 0.06) & (np.abs(roots[:, 1]) < 0.075)]
        tint(hero.hair(k, 'stirn', mat, b, st, front[::4], brow, r=0.006, back=-0.10, down=0.9, wave=0.012, curl=0.016, seed=11), 4)
    if loose:
        rng = np.random.default_rng(13)
        pick = roots[rng.choice(len(roots), min(loose, len(roots)), replace=False)]
        tint(hero.hair(k, 'lose', mat, b, st, pick, max(sides, 0.16) * 0.8, r=0.0032, back=0.45, down=0.55, wave=0.030, curl=0.035, seed=15), 5, light=0.9)


def braid(k, mat, start, st, long, r=0.026, ring=None, links=8, seed=1, lean=(0.0, 0.0)):
    """Zopf aus drei Straengen, die sich sichtbar kreuzen, mit Metallringen und Quaste. lean = (x, y) in der Welt: so weit legt er sich ueber einen Kragen nach vorn."""
    t = np.linspace(0, 1, links * 7)
    out = lambda u: np.array([lean[0], lean[1], 0.0]) * np.sin(math.pi / 2 * np.minimum(np.asarray(u, float) * 2.2, 1.0))[..., None]
    name = 'zopf%d' % len(k.lines)

    def strand(side):  # quer zur Kamera geflochten, sonst sieht man die Kreuzungen nicht
        a = t * links * math.pi / 2 + side * 2 * math.pi / 3
        thin = 1 - 0.30 * t
        way = np.stack([0.75 * np.sin(a) * thin, 0.75 * np.sin(a) * thin, 0 * t], -1) + np.stack([1, -1, 0] * np.ones((len(t), 1)), 0) * (0.42 * np.sin(2 * a) * thin)[:, None]
        return (start() + r * way + np.array([0, 0, -long]) * t[:, None] + out(t))[None]
    for s in range(3):  # drei Teile, damit die Malstufe dazwischen Linien zieht
        tint(Strands(k, '%s_%d' % (name, s), mat, lambda s=s: strand(s), r * 0.60, tip=0.72, taper=3.0), seed + s, light=0.9)
    rng = np.random.default_rng(seed)
    n = 16
    spread, q = rng.normal(0, 1, (n, 2)), np.linspace(0, 1, 7)
    size = long * rng.uniform(0.22, 0.34, n)

    def tassel():
        p = start() + [0, 0, -long * 0.97] + out(1.0)
        x = np.sin(q * 2.4)[None] * spread[:, :1] * r * 0.42
        y = np.sin(q * 2.4)[None] * spread[:, 1:] * r * 0.42
        return p + np.stack([x, y, -size[:, None] * q[None]], -1)
    tint(Strands(k, name + '_quaste', mat, tassel, r * 0.22, tip=0.15), seed + 3)
    if ring:
        for i, u in enumerate((0.16, 0.55, 0.96)):
            def band(u=u, wide=(1 - 0.30 * u)):
                a = np.linspace(0, 2 * math.pi, 16)
                c = start() + [0, 0, -long * u] + out(u)
                return (c + np.stack([r * 1.02 * wide * np.cos(a), r * 1.18 * wide * np.sin(a), 0 * a], -1))[None]
            Strands(k, '%s_ring%d' % (name, i), ring, band, r * 0.27, tip=1.0, taper=9.0)


# --- Flamme -------------------------------------------------------------------------------------

def flame(k, joint, at, high=0.30, wide=0.060, colors=('#d63a16', '#ffa82c', '#ffeaa6'), power=(1.4, 1.6, 2.0), light=5.0, seed=2, sparks=6):
    """Flamme aus drei Lagen: aussen `colors[0]`, innen `colors[-1]`; die inneren stehen naeher an der Kamera. light = Schein auf die Umgebung (Watt)."""
    rng = np.random.default_rng(seed)
    front, across = np.array([0.0, -1.0, 0.0]), np.array([1.0, 0.0, 0.0])  # Welt: zur Kamera, quer im Bild
    q = np.linspace(0, 1, 14)
    for lage, (color, watt) in enumerate(zip(colors, power)):
        name = 'flamme%d' % lage
        k.glow(name, color, watt)
        size, count = (1.0, 0.84, 0.52)[min(lage, 2)], (7, 7, 3)[min(lage, 2)]
        tongues = []
        for i in range(count):
            u = (i - (count - 1) / 2) / max(count / 2, 1)
            tongues.append((u, high * size * (1.05 - 0.55 * abs(u) ** 1.3) * rng.uniform(0.85, 1.10), rng.uniform(0, 6.28)))

        def points(tongues=tongues, size=size, lage=lage):
            m = np.array(k.joints[joint].matrix_world)
            base = m[:3, :3] @ np.array(at, float) + m[:3, 3] + front * 0.022 * lage
            out = []
            for u, long, shift in tongues:
                belly = np.sin(math.pi * np.minimum(q * 1.25 + 0.12, 1.0)) * 0.85 + 0.25 * q
                sway = u * wide * size * belly + 0.20 * wide * np.sin(5.2 * q + shift) * q
                out.append(base + across * sway[:, None] + np.array([0, 0, 1.0]) * (long * q)[:, None])
            return np.array(out)
        Strands(k, name, name, points, wide * size * 0.42, sides=10, tip=0.02, taper=1.1)
    for i in range(sparks):  # Funken
        k.ball(joint, 'flamme1', np.array(at, float) + [0, wide * rng.uniform(-1.6, 1.6), high * rng.uniform(0.75, 1.35)], rng.uniform(0.004, 0.0075), scale=(1, 1, 1.6), line='flamme_funke')
    if light:
        lamp = bpy.data.objects.new('schein', bpy.data.lights.new('schein', 'POINT'))
        lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = light, srgb(colors[1])[:3], 0.05
        lamp.parent, lamp.location = k.joints[joint], np.array(at, float) + [0.05, -0.05, high * 0.4]
        k.scene.collection.objects.link(lamp)


# --- Flammberg ----------------------------------------------------------------------------------

def flamberge(k, joint, blade, metal, grip, long=1.10, wide=0.036, wave=0.017, waves=6.5, hilt=0.32, guard=0.17):
    """Zweihaender mit geflammter Klinge nach +z: gewellte Schneiden und Parierstange, Parierhaken, umwickelter Griff, kantiger Knauf."""
    q = np.linspace(0.05, long, 96)
    u = (q - 0.05) / (long - 0.05)
    x = wave * np.sin(2 * math.pi * waves * u) * np.clip((u - 0.10) * 8, 0, 1) * (1 - 0.5 * u)
    half = wide * (1 - 0.35 * u) * np.clip((1 - u) * 9, 0.02, 1)
    ash.blade(k, joint, blade, np.stack([x, q], 1), np.stack([half, half], 1), thick=0.014, line='klinge_' + joint)
    for s in (-1, 1):
        t = np.linspace(0, 1, 10)
        bar = [(s * guard * a, 0, 0.040 - 0.045 * a ** 2 + 0.011 * math.sin(a * 15)) for a in t]
        for i in range(len(bar) - 1):
            void.rod(k, joint, metal, bar[i], bar[i + 1], 0.019 * (1 - 0.72 * t[i]), 0.019 * (1 - 0.72 * t[i + 1]), line='parier_' + joint, verts=8)
        void.rod(k, joint, metal, (s * wide * 0.7, 0, 0.13), (s * (wide + 0.040), 0, 0.105), 0.014, 0.009, line='haken_' + joint)
        void.rod(k, joint, metal, (s * (wide + 0.036), 0, 0.108), (s * (wide + 0.052), 0, 0.165), 0.010, 0.002, line='haken_' + joint)
    k.ring(joint, metal, (0, 0, 0.040), 0.030, 0.012, line='parier_' + joint)
    k.cyl(joint, grip, (0, 0, 0.03 - hilt / 2), 0.0195, hilt, line='heft_' + joint)
    for i in range(9):
        k.ring(joint, grip, (0, 0, 0.005 - hilt * (i + 0.5) / 9.5), 0.0195, 0.0055, rot=(0, 16, 0), line='heft_' + joint)
    for z in (0.012, 0.03 - hilt * 0.52, 0.035 - hilt):
        k.ring(joint, metal, (0, 0, z), 0.021, 0.0075, line='zwinge_' + joint)
    k.cyl(joint, metal, (0, 0, 0.005 - hilt), 0.036, 0.060, r2=0.020, verts=6, bevel=0.004, line='knauf_' + joint)
    k.cyl(joint, metal, (0, 0, -0.035 - hilt), 0.016, 0.026, r2=0.036, verts=6, bevel=0.003, line='knauf_' + joint)


def glow_lamp(k, joint, at, color, watt):
    """Schein einer Lichtquelle auf Haut und Kleidung."""
    lamp = bpy.data.objects.new('schein', bpy.data.lights.new('schein', 'POINT'))
    lamp.data.energy, lamp.data.color, lamp.data.shadow_soft_size = watt, srgb(color)[:3], 0.05
    lamp.parent, lamp.location = k.joints[joint], at
    k.scene.collection.objects.link(lamp)
    return lamp
