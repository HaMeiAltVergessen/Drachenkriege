"""Welt 3: ausgezehrte Leichen der Leere. Koerper models/hohl_body.blend, Knochen eingekerbt, Glieder streckbar, laengs aufspaltbar;
in der Spalte steht das Sternenfenster (Teil 'leere', pixel.stars). Toene der Haut: R = Furche, G = Knochen, B = schwarzes Blut."""
import math

import numpy as np

from body import Strands, apply
from skin import Body, Skin, unit

PALE = dict(color='#69645f', shade='#131117', light='#aaa39a', second='#08070b')
FINISH = dict(detail=0.75, soft_outline=0.35, form=0.95, step=0.9, outline=np.array([0.035, 0.032, 0.050]))
EYES = np.array([[250, 252, 255], [168, 178, 196], [66, 70, 88], [10, 10, 16]], np.float32) / 255.0  # Kern, Licht, Rand, Pupille
STARS = np.array([[196, 208, 236], [98, 106, 142], [44, 46, 74], [26, 22, 46], [11, 10, 20], [4, 4, 8]], np.float32) / 255.0
KEEP = np.concatenate([EYES, STARS])
CHAINS = {'arm': ('upperarm', 'lowerarm', ('fore', 'hand')), 'fore': ('lowerarm', 'hand', ('hand',)), 'thigh': ('thigh', 'calf', ('shin', 'foot', 'toe')),
          'shin': ('calf', 'foot', ('foot', 'toe'))}
FINGERS = ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky', 'grip')
BONES = {'arm': ('lowerarm',) + FINGERS, 'fore': FINGERS, 'thigh': ('calf', 'foot', 'ball'), 'shin': ('foot', 'ball')}


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def bell(x, at, wide):
    return np.exp(-0.5 * ((x - at) / wide) ** 2)


def light(k, key=4.6, rim=4.2, fill=0.35, world=0.16, exposure=-0.25):
    """Haertes, kaltes Licht: wenig Aufhellung, schmales Kantenlicht von hinten."""
    import bpy
    o = bpy.data.objects
    for n, power, color in (('key', key, (0.96, 0.97, 1.0)), ('rim', rim, (0.66, 0.74, 1.0)), ('fill', fill, (0.42, 0.40, 0.58))):
        o[n].data.energy, o[n].data.color = power, color
    o['key'].rotation_euler = [math.radians(a) for a in (42, 0, -30)]
    k.scene.world.node_tree.nodes['Background'].inputs[1].default_value = world
    k.scene.view_settings.exposure = exposure


class Corpse(Body):
    """stretch: Glied (auch einseitig 'fore_r', dazu 'hand') -> Laengenfaktor; split = f(z) -> halbe Breite der Spalte, seam = f(z) -> y der Naht;
    `gape` je Pose oeffnet sie (1 = wie gebaut)."""

    def __init__(self, kit, stretch=None, split=None, seam=lambda z: 0 * z, black=0.55, ribs=0.017, size=1.0, swell=None):
        self.stretch, self.half, self.seam, self.black, self.deep = stretch or {}, split, seam, black, ribs
        self.size, self.swell = size, swell or {}
        self.gape = 1.0
        super().__init__(kit, 'hohl_body')

    def shape(self):
        w = {n: self.w[:, i] for i, n in enumerate(self.names)}
        self.of = w
        self.tone = np.zeros((len(self.v), 3))
        self._bones(w)
        self._black(w)
        for joint, factor in self.swell.items():  # Glied dicker (>1) oder duenner, um seine Achse
            self._swell(w, joint, factor)
        self.gap = np.zeros_like(self.v)
        self.whole = self.v.copy(), self.n.copy(), self.f.copy()
        if self.half:
            self._split(w)
        self.z0 = self.v[:, 2].copy()
        for key, factor in self.stretch.items():
            joint, _, side = key.partition('_')
            for s in side or 'lr':
                self._stretch(w, joint, s, factor)
        low = self.v[:, 2].min()  # Boden bleibt z 0
        self.v = self.v - [0, 0, low]
        self.bone = {n: p - [0, 0, low] for n, p in self.bone.items()}
        self.v, self.gap = self.v * self.size, self.gap * self.size
        self.bone = {n: p * self.size for n, p in self.bone.items()}
        self.shift = self.v - self.whole[0]

    # --- Knochen unter der Haut ---

    def _bones(self, w):
        v, n = self.v, self.n
        x, y, z = v.T
        side = np.abs(y)
        torso = ramp(w['chest'] + w['waist'] + 0.6 * w['neck'], 0.3, 0.8) * (1 - ramp(w['arm_l'] + w['arm_r'], 0.2, 0.7))
        phi = np.arctan2(side, x - 0.02) / math.pi  # 0 = vorn, 1 = Wirbel
        front, rear = ramp(n[:, 0], 0.0, 0.5), ramp(-n[:, 0], 0.0, 0.5)
        push, dark, bone = np.zeros(len(v)), np.zeros(len(v)), np.zeros(len(v))
        # Rippen: sieben Bogen, vom Wirbel nach vorn fallend; unten der Rippenbogen
        u = (z - 0.13 * phi - 1.335) / 0.052
        env = torso * ramp(z, 1.40 - 0.16 * phi, 1.44 - 0.16 * phi) * (1 - ramp(z, 1.60 + 0.03 * phi, 1.66 + 0.03 * phi)) * (1 - 0.6 * ramp(phi, 0.86, 0.96))
        wave = np.cos(2 * math.pi * u)
        push += env * self.deep * (np.sign(wave) * np.abs(wave) ** 0.7 - 0.25)
        dark = np.maximum(dark, env * ramp(-wave, 0.05, 0.75))
        bone = np.maximum(bone, env * ramp(wave, 0.35, 0.95) * 0.75)
        # Bauch faellt unter den Rippen ein, Beckenkamm steht vor
        push -= torso * front * 0.052 * bell(z, 1.31, 0.055)
        dark = np.maximum(dark, torso * front * 0.45 * bell(z, 1.345 - 0.05 * phi, 0.018))
        crest = bell(side, 0.125, 0.030) * bell(z, 1.215, 0.022) * ramp(n[:, 0], -0.4, 0.2)
        push += 0.026 * crest - 0.018 * front * bell(side, 0.055, 0.04) * bell(z, 1.17, 0.05)
        bone = np.maximum(bone, 0.8 * crest)
        # Schluesselbeine mit tiefen Gruben, Brustbein-Rand
        line = 1.655 + 0.10 * (side - 0.10) ** 2
        key = ramp(side, 0.015, 0.05) * (1 - ramp(side, 0.20, 0.25)) * ramp(n[:, 0], -0.5, 0.1)
        push += key * (0.020 * bell(z, line, 0.011) - 0.024 * bell(z, line + 0.034, 0.015) - 0.012 * bell(z, line - 0.030, 0.012))
        dark = np.maximum(dark, key * 0.9 * bell(z, line + 0.034, 0.013))
        bone = np.maximum(bone, key * bell(z, line, 0.010))
        # Wirbel
        knob = torso * rear * (1 - ramp(side, 0.012, 0.030))
        push += knob * 0.014 * np.cos(2 * math.pi * z / 0.050)
        bone = np.maximum(bone, knob * ramp(np.cos(2 * math.pi * z / 0.050), 0.2, 0.9) * 0.8)
        dark = np.maximum(dark, torso * rear * 0.7 * bell(side, 0.040, 0.010))
        # Hals: Sehnen; Kopf: Augenhoehlen, Schlaefen, Wangen, blanke Zahnreihe
        neck = ramp(w['neck'], 0.3, 0.8)
        cord = np.cos(5 * math.pi * np.arctan2(side, x - 0.02) / math.pi)
        push += neck * 0.008 * cord
        dark = np.maximum(dark, neck * 0.8 * ramp(-cord, 0.2, 0.9))
        head = ramp(w['head'], 0.4, 0.8)
        for s, sign in (('l', 1), ('r', -1)):
            eye = self.bone['eye_' + s][0]
            r = np.linalg.norm((v - eye) * [0.6, 1.0, 1.15], axis=1)
            push -= head * 0.030 * bell(r, 0.0, 0.019)
            dark = np.maximum(dark, head * ramp(-r, -0.034, -0.020))
        push -= head * (0.012 * bell(side, 0.075, 0.03) * bell(z, 1.845, 0.022) + 0.008 * bell(side, 0.085, 0.03) * bell(z, 1.965, 0.03)) * ramp(n[:, 0], -0.5, 0.2)
        dark = np.maximum(dark, head * 0.6 * bell(side, 0.058, 0.012) * bell(z, 1.845, 0.022) * front)
        mouth = head * front * bell(z, 1.838, 0.0075) * (1 - ramp(side, 0.032, 0.042))
        push -= 0.010 * mouth
        dark = np.maximum(dark, mouth)
        # Glieder: Straenge laengs, Knie und Ellbogen als blanker Knochen
        for s in 'lr':
            for joint, a, b in (('arm_', 'upperarm_', 'lowerarm_'), ('fore_', 'lowerarm_', 'hand_'), ('thigh_', 'thigh_', 'calf_'), ('shin_', 'calf_', 'foot_')):
                p, q = self.bone[a + s][0], self.bone[b + s][0]
                axis = unit(q - p)
                t = (v - p) @ axis / np.linalg.norm(q - p)
                ref = unit(np.cross(axis, [0, 1, 0]))
                d = v - p
                ang = np.arctan2(d @ np.cross(axis, ref), d @ ref)
                on = ramp(w[joint + s], 0.45, 0.9)
                strand = np.cos(3 * ang + 1.2 * np.sin(5 * t))
                push += on * 0.007 * strand * bell(t, 0.5, 0.35)
                dark = np.maximum(dark, on * 0.62 * ramp(-strand, 0.3, 0.95) * bell(t, 0.45, 0.30))
                bone = np.maximum(bone, (w[joint + s] > 0.02) * 0.8 * bell(np.linalg.norm(v - q, axis=1), 0.0, 0.040))
        self.v = v + n * push[:, None]
        spot = np.sin(x * 37 + 3 * np.sin(z * 11)) * np.sin(y * 31 + 2 * np.sin(z * 17 + 1)) * np.sin(z * 23 + 2 * np.sin(y * 19))
        dark = np.maximum(dark, 0.55 * ramp(spot, 0.15, 0.55))  # Leichenflecken
        self.tone[:, 0], self.tone[:, 1] = dark, 0.8 * bone * (1 - dark)

    def _black(self, w):
        """Haende, Unterarme und Fuesse laufen schwarz an, als haetten sie in der Leere gesteckt."""
        for s in 'lr':
            for joint, a, b, far in (('fore_', 'lowerarm_', 'hand_', 'hand_'), ('shin_', 'calf_', 'foot_', 'foot_')):
                p, q = self.bone[a + s][0], self.bone[b + s][0]
                t = (self.v - p) @ unit(q - p) / np.linalg.norm(q - p)
                rag = 0.10 * np.sin(self.v[:, 0] * 90) + 0.08 * np.sin(self.v[:, 1] * 130)
                on = w[joint + s] * ramp(t + rag, 1 - self.black, 1.15 - self.black * 0.7) + w[far + s] + (w['toe_' + s] if far == 'foot_' else 0)
                self.tone[:, 2] = np.maximum(self.tone[:, 2], np.clip(on, 0, 1))

    def _swell(self, w, joint, factor):
        for s in ('', '_l', '_r'):
            if joint + s in w:
                on = w[joint + s] > 0.5
                z, mid = self.v[:, 2], self.v[on].mean(0)
                if s:
                    p = self.v[on]
                    axis = np.linalg.svd(p - mid, full_matrices=False)[2][0]
                    out = self.v - mid - ((self.v - mid) @ axis)[:, None] * axis
                else:
                    out = (self.v - mid) * [1, 1, 0]
                self.v = self.v + out * ((factor - 1) * w[joint + s])[:, None]

    # --- Spalte ---

    def _split(self, w):
        x, y, z = self.v.T
        core = w['chest'] + w['waist'] + w['hips'] + w['neck'] + w['head']
        mid = np.interp(z, [1.1, 1.3, 1.5, 1.6, 1.7, 1.78, 1.85, 2.05], [0.03, 0.03, 0.02, 0.01, 0.0, 0.05, 0.05, 0.05])
        front = ramp(x - mid, 0.0, 0.05) * ramp(core, 0.5, 0.9)
        half = self.half(z)
        off = y - self.seam(z)
        rag = 1 + 0.30 * np.sin(z * 140) + 0.22 * np.sin(z * 61 + 1)
        side = np.where(off > 0, 1.0, -1.0)
        near = np.exp(-(np.abs(off) / 0.10) ** 1.4)
        self.gap[:, 1] = side * half * rag * front * near
        self.gap[:, 0] = 0.45 * half * front * np.exp(-(np.abs(off) / 0.035) ** 2)
        open_ = half > 0.004
        f = self.f
        cross = (side[f].min(1) < side[f].max(1)) & (front[f].min(1) > 0.02) & open_[f].any(1)
        self.front, self.off = front, off
        self.f = f[~cross]
        rim = front * (half > 0.004) * np.exp(-(np.abs(off) / 0.022) ** 2)
        self.tone[:, 2] = np.maximum(self.tone[:, 2], np.clip(rim * 1.6, 0, 1))
        self.tone[:, 1] *= 1 - np.clip(rim * 1.6, 0, 1)

    def _stretch(self, w, joint, s, factor):
        if joint == 'hand':
            p = self.bone['hand_' + s][0]
            axis = unit(self.bone['middle_03_' + s][1] - p)
            on = np.clip(w['hand_' + s], 0, 1)
            self.v = self.v + axis * ((factor - 1) * np.maximum((self.v - p) @ axis, 0) * on)[:, None]
            return
        a, b, after = CHAINS[joint]
        p, q = self.bone[a + '_' + s][0], self.bone[b + '_' + s][0]
        axis, long = unit(q - p), np.linalg.norm(q - p)
        on = np.clip(w[joint + '_' + s] + sum(w[j + '_' + s] for j in after), 0, 1)
        self.v = self.v + axis * ((factor - 1) * long * np.clip((self.v - p) @ axis / long, 0, 1) * on)[:, None]
        for name in self.bone:
            if name.endswith('_' + s) and name.split('_')[0] in BONES[joint]:
                self.bone[name] = self.bone[name] + axis * (factor - 1) * long

    # --- Teile ---

    def without(self, *joints):
        """Maske: alles ausser diesen Gelenken."""
        return sum(self.of[j] for j in joints) < 0.5

    def half_of(self, side, jag=0.012):
        """Maske einer Koerperhaelfte (side 1 = links, von der Kamera weg), Schnitt ausgefranst und schwarz."""
        y, z = self.whole[0][:, 1], self.z0
        cut = jag * (np.sin(z * 90) + 0.6 * np.sin(z * 210 + 1))
        self.tone[:, 2] = np.maximum(self.tone[:, 2], np.exp(-((y - cut) / 0.022) ** 2))
        core = self.of['chest'] + self.of['waist'] + self.of['hips'] + self.of['neck'] + self.of['head']
        self.core = core > 0.5
        gone = 'r' if side > 0 else 'l'
        return ((y - cut) * side > 0) & self.without(*[j + '_' + gone for j in ('arm', 'fore', 'hand', 'thigh', 'shin', 'foot', 'toe')])

    def cut_face(self, k, mat, keep, side, inset=0.014):
        """Schnittflaeche der Haelfte als Loch in der Welt."""
        real = self.v
        self.v = real.copy()
        self.v[:, 1] = side * inset * self.size
        part = Skin(k, 'leere', mat, self, keep & self.core)
        self.v = real
        return part

    def cloth(self, k, name, mat, keep, push=0.02, tone=None):
        """Stoff, der auf der Haut liegt (Ruhehaltung nach aussen versetzt)."""
        return Skin(k, name, mat, self, keep, tone if tone is not None else np.zeros((len(self.v), 3)), push=push * self.size)

    def spikes(self, k, name, mat, roots, r=0.012, bow=0.0, links=5, tip=0.12):
        """Knochenspitzen in Ruhehaltung: roots = (Ort, Richtung, Laenge) in Koerpermassen vor `size` und Streckung (nur Rumpf und Kopf)."""
        at = np.array([q[0] for q in roots], float) * self.size + [0, 0, np.median(self.shift[self.of['chest'] > 0.8] + (1 - self.size) * self.whole[0][self.of['chest'] > 0.8], 0)[2]]
        way, long = unit(np.array([q[1] for q in roots], float)), np.array([q[2] for q in roots], float) * self.size
        t = np.linspace(0, 1, links)[:, None]
        p = at[:, None] + way[:, None] * t * long[:, None, None] + np.array([0, 0, bow]) * t ** 2 * long[:, None, None]
        w = np.repeat(self.weights(at), links, 0)
        return Strands(k, name, mat, lambda: self.deform(p, w), r * self.size, tip=tip, taper=1.6)

    def hide(self, k, name, mat, keep=None, **kw):
        return Hide(k, name, mat, self, np.ones(len(self.v), bool) if keep is None else keep, self.tone, **kw)

    def window(self, k, mat, deep=0.030, wide=0.13):
        """Das Loch in der Welt: Innenflaeche hinter der Spalte."""
        v, n, f = self.whole
        keep = (self.front > 0.02) & (np.abs(self.off) < wide) & (self.half(self.z0) > 0.002)
        real = self.v, self.n, self.f
        self.v, self.f = v + self.shift - n * (deep(self.z0)[:, None] if callable(deep) else deep) * self.size, f
        part = Skin(k, 'leere', mat, self, keep)
        self.v, self.n, self.f = real
        return part

    def rib_teeth(self, k, mat, zs, length=0.075, r=0.011):
        """Abgebrochene Rippen, die aus beiden Raendern in die Spalte und nach vorn stehen."""
        roots, ways, gaps, sides = [], [], [], []
        for z in zs:
            for s in (-1, 1):
                near = np.where((np.sign(self.off) == s) & (self.front > 0.5), np.abs(self.off) + 2.5 * np.abs(self.z0 - z), 9)
                i = int(near.argmin())
                roots.append(self.v[i] - self.n[i] * 0.012)
                gaps.append(self.gap[i])
                ways.append([0.80, -s * 0.55, -0.25])
                sides.append(s)
        roots, ways, gaps = np.array(roots), unit(np.array(ways)), np.array(gaps)
        w = self.weights(roots)
        t = np.linspace(0, 1, 5)[:, None]
        length, r = length * self.size, r * self.size
        long = length * (0.7 + 0.6 * np.random.default_rng(4).random(len(roots)))

        def points():
            base = roots + gaps * self.gape
            curl = np.array([0, 1, 0]) * -np.array(sides)[:, None, None] * 0.35
            p = base[:, None] + (ways[:, None] * t + curl * t ** 2 + np.array([-0.3, 0, 0]) * t ** 2) * long[:, None, None]
            return self.deform(p, np.repeat(w, 5, 0))
        return Strands(k, 'rippen', mat, points, r, tip=0.12, taper=1.6)

    def spot(self, z, off, deep=0.030):
        """Fester Punkt auf dem Sternenfenster -> f() Weltpunkt."""
        v, n, _ = self.whole
        i = int(np.where(self.front > 0.3, np.abs(v[:, 2] - z) + np.abs(self.off - off), 9).argmin())
        p, w = (v[i] + self.shift[i] - n[i] * deep * self.size)[None], self.w[i][None]
        return lambda: self.deform(p, w)[0]


class Hide(Skin):
    """Haut, deren Spalte je Pose weiter aufgeht (Corpse.gape)."""

    def __init__(self, kit, name, mat, body, keep, tone, **kw):
        super().__init__(kit, name, mat, body, keep, tone, **kw)
        self.still = self.rest
        self.gap = body.gap[np.unique(body.f[keep[body.f].all(1)])]

    def update(self):
        self.rest = self.still + self.gap * self.body.gape
        super().update()


def drips(k, name, mat, roots, state, radius=0.009, links=7):
    """Schwarzes Blut: Faeden haengen senkrecht, werden laenger und reissen ab; state['up'] = sie steigen (umgekehrte Schwerkraft). roots = (Weltpunkt-Funktion, Laenge, Versatz)."""
    t = np.linspace(0, 1, links)

    def points():
        out = []
        for at, long, shift in roots:
            q = (state['phase'] + shift) % 1.0
            p = at()
            size = long * (0.45 + 0.55 * math.sin(math.pi * q)) * state.get('drip', 1.0)
            line = np.stack([p[0] - state.get('wind', 0.0) * t ** 2 * size + 0.10 * size * np.sin(4 * t + 6 * shift) * t, np.full(links, p[1]), p[2] + (t if state.get('up') else -t) * size], 1)
            line[:, 2] = np.maximum(line[:, 2], 0.004)
            out.append(line)
        return np.array(out)
    return Strands(k, name, mat, points, [radius * (0.8 + 0.5 * ((i * 5) % 4) / 3) for i in range(len(roots))], tip=0.25, taper=1.2)


def on(k, joint, loc=(0, 0, 0)):
    """Punkt an einem Gelenk -> f() Weltpunkt."""
    return lambda: apply(np.array(k.joints[joint].matrix_world), np.array([loc], float))[0]


def shard(k, joint, mat, loc, way, long, thick, seed=0, line=None):
    """Obsidian-Splitter: kantiger, ungleicher Kristall, der aus dem Koerper bricht. way = Richtung im Gelenk."""
    import bpy
    from mathutils import Vector
    rng = np.random.default_rng(seed)
    n = 4
    a = np.sort(rng.random(n)) * 0.6 + np.arange(n) * 2 * math.pi / n
    rad = thick * rng.uniform(0.6, 1.25, n)
    low = np.stack([rad * 0.55 * np.cos(a), rad * 0.55 * np.sin(a), np.full(n, -0.25 * long)], 1)
    mid = np.stack([rad * np.cos(a), rad * np.sin(a), long * rng.uniform(0.18, 0.5, n)], 1)
    tip = np.array([[rng.uniform(-0.4, 0.4) * thick, rng.uniform(-0.4, 0.4) * thick, long]])
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)] + [tuple(range(n))[::-1]]
    me = bpy.data.meshes.new('splitter')
    me.from_pydata(np.concatenate([low, mid, tip]).tolist(), [], faces)
    o = bpy.data.objects.new('splitter', me)
    k.scene.collection.objects.link(o)
    turn = [math.degrees(v) for v in Vector(way).to_track_quat('Z', 'Y').to_euler()]
    return k._finish(o, joint, mat, loc, turn, 0.004, line)


def shreds(k, name, mat, roots, state, radius=0.030, links=9, flat=0.22):
    """Haut- und Stofffetzen, die haengen und nachschwingen. roots = (Weltpunkt-Funktion, Laenge, Versatz)."""
    t = np.linspace(0, 1, links)

    def points():
        out = []
        for at, long, shift in roots:
            p = at()
            sway = 0.10 * np.sin(2 * math.pi * (state['phase'] - 0.6 * t + shift)) - 0.9 * state.get('wind', 0.0) * t
            line = np.stack([p[0] + sway * t * long, np.full(links, p[1]), p[2] + (t if state.get('up') else -t) * long * (1 - 0.25 * abs(state.get('wind', 0.0)))], 1)
            line[:, 2] = np.maximum(line[:, 2], 0.006)
            out.append(line)
        return np.array(out)
    return Strands(k, name, mat, points, [radius * (0.7 + 0.6 * ((i * 3) % 5) / 4) for i in range(len(roots))], flat=flat, tip=0.10, taper=2.5, outward=lambda: np.array([0.2, -1.0, 0.0]))


def lump(k, body, joint, mat, keep, loc, rot=(0, 0, 0), size=1.0, center=None, turn=None, line='auswuchs'):
    """Starres Stueck Leiche (z. B. Kopf mit Armen), das an einem Gelenk aus dem Koerper waechst. keep = Maske, center = Punkt in Ruhehaltung,
    der auf `loc` liegt; turn = [(Maske, Drehpunkt, Achse, Grad)] knickt Teile vorher ab."""
    import bpy
    from mathutils import Matrix, Vector
    from body import set_mesh, set_tone
    v = body.whole[0].copy()
    for part, at, axis, angle in turn or ():
        m = np.array(Matrix.Rotation(math.radians(angle), 3, Vector(axis)))
        part = part[:, None] if part.dtype != bool else part.astype(float)[:, None]
        v = v * (1 - part) + ((v - at) @ m.T + at) * part
    f = body.whole[2][keep[body.whole[2]].all(1)]
    ids = np.unique(f)
    new = np.zeros(len(v), int)
    new[ids] = np.arange(len(ids))
    p = (v[ids] - (v[ids].mean(0) if center is None else np.array(center))) * size
    me = bpy.data.meshes.new(line)
    set_mesh(me, p, new[f])
    set_tone(me, body.tone[ids])
    o = bpy.data.objects.new(line, me)
    k.scene.collection.objects.link(o)
    return k._finish(o, joint, mat, loc, rot, 0, line)


def head_and_arms(body, up=(150, 120), out=20):
    """Oberkoerper mit hochgereckten Armen fuer `lump`: (keep, turn, center). up = Hebung rechts/links."""
    w = body.of
    keep = body.without(*[j + s for j in ('hips', 'waist', 'thigh', 'shin', 'foot', 'toe') for s in ('', '_l', '_r') if j + s in w])
    turn = []
    for s, a, y in (('r', up[0], -1), ('l', up[1], 1)):
        arm = w['arm_' + s] + w['fore_' + s] + w['hand_' + s]
        at = np.array([0.0, y * 0.20, 1.63])
        turn += [(arm, at, (0, 1, 0), -a), (arm, at, (1, 0, 0), y * out)]
    return keep, turn, (0.0, 0.0, 1.42)


def recolor(k, build, colors, materials=None):
    """Fremde Maschine (Welt 2) mit anderen Farben bauen: colors = Material -> dict(color, dirt, edge) oder (Art, Farbe, Staerke)."""
    real = k.metal, k.glow, k.lit, k.soft

    def wrap(fn):
        def make(name, *a, **kw):
            c = colors.get(name)
            if c is None:
                return fn(name, *a, **kw)
            return real[0](name, **c) if isinstance(c, dict) else getattr(k, '_' + c[0])(name, *c[1:])
        return make
    k._metal, k._glow, k._lit, k._soft = real
    k.metal, k.glow, k.lit, k.soft = (wrap(f) for f in real)
    build(k)
    k.metal, k.glow, k.lit, k.soft = real


def chain(k, name, mat, points, link=0.085, thick=0.016):
    """Kette aus Gliedern entlang points() (Weltpunkte n x 3, je Bild neu); die Glieder stehen abwechselnd quer."""
    from body import Part, set_mesh
    n, m = 14, 6
    u, v = np.meshgrid(np.arange(n) * 2 * math.pi / n, np.arange(m) * 2 * math.pi / m, indexing='ij')
    ring = np.stack([np.cos(u) * (link * 0.62 + thick * np.cos(v)), np.sin(u) * (link * 0.36 + thick * np.cos(v)), thick * np.sin(v)], -1).reshape(-1, 3)
    i, j = [a.ravel() for a in np.meshgrid(np.arange(n), np.arange(m), indexing='ij')]
    quad = np.stack([i * m + j, (i + 1) % n * m + j, (i + 1) % n * m + (j + 1) % m, i * m + (j + 1) % m], 1)

    class Chain(Part):
        def update(self):
            p = np.asarray(points(), float)
            along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
            count = max(2, int(along[-1] / (link * 0.92)))
            verts, faces = [], []
            for c in range(count):
                at = [np.array([np.interp(s, along, p[:, a]) for a in range(3)]) for s in ((c + 0.5) * link * 0.92 + d * 0.01 for d in (-1, 0, 1))]
                x = at[2] - at[0]
                x = x / max(np.linalg.norm(x), 1e-6)
                y = np.cross((0.1, 1.0, 0.2) if c % 2 else (0.2, 0.1, 1.0), x)
                y = y / max(np.linalg.norm(y), 1e-6)
                verts.append(ring @ np.stack([x, y, np.cross(x, y)]) + at[1])
                faces.append(quad + c * len(ring))
            set_mesh(self.me, np.concatenate(verts), np.concatenate(faces))
    return Chain(k, name, mat)
