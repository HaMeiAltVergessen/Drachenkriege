"""Welt 3: gemeinsamer Aufbau und Haltung der Leichen (corpse.Corpse) mit Myrkurs Zeichen (brand.Brand).
Pose: x, y, z (Huefte), tilt/roll/spin (ganzer Koerper), waist, chest, twist, neck, head, nod, turn (Kopf seitlich);
Arme ar/al = (Schulter vor, Ellbogen, Abspreizen) oder Handziel hr/hl = (x, y, z); Fuesse fr/fl = (x, Hoehe, Neigung) oder Ziel gr/gl = (x, y, z);
hand (Neigung), gape, lid, look, phase, wind, drip, fade, tear, cut. Ziele in Metern: x vorn, y links (Kamera bei -y), z ueber dem Boden."""
import math

import bpy
import numpy as np

import brand
import corpse
import void
from kit import blend, sample  # noqa: F401
from skin import bend

SMOKE = ((0.022, 0.020, 0.034), (0.085, 0.082, 0.112))
KEEP = np.concatenate([corpse.KEEP, brand.SILVER])
BASE = dict(x=0.0, y=0.0, z=0.0, tilt=0.0, roll=0.0, spin=0.0, waist=0.0, chest=0.0, twist=0.0, neck=0.0, head=0.0, nod=0.0, turn=0.0,
            ar=(20.0, 10.0, 8.0), al=(20.0, 10.0, 8.0), hr=None, hl=None, er=(-0.6, 0.0, 0.4), el=(-0.6, 0.0, 0.4),
            fr=(-0.15, 0.0, 0.0), fl=(0.15, 0.0, 0.0), gr=None, gl=None, kr=(1.0, 0.0, 0.2), kl=(1.0, 0.0, 0.2), hand=6.0,
            gape=1.0, lid=1.0, look=0.0, phase=0.0, wind=0.0, drip=1.0, fade=0.0, tear=0.0, cut=0.0)


def finish(**kw):
    return dict(corpse.FINISH, spot_tones=corpse.EYES, **kw)


def P(base, **kw):
    return {**base, **kw}


def flow(frames, turns=1.0, start=0.0):
    """Blut, Rauch und Augen laufen ueber die Bilder weiter."""
    return [P(f, phase=start + turns * i / len(frames)) for i, f in enumerate(frames)]


def loop(keys, seconds, n=8):
    return flow([sample(keys, seconds * i / n, seconds) for i in range(n)])


def mats(k, **light):
    corpse.light(k, **light)
    k.soft('haut', **corpse.PALE, ao=0.06, rough=0.55, spec=0.35, tone=True)
    k.soft('knochen', '#6b655c', '#141116', light='#857d72', rough=0.8, spec=0.1)
    k.soft('blut', '#0a090e', '#030306', light='#24232e', rough=0.12, spec=0.9)
    k.metal('obsidian', '#0f0e15', dirt='#060509', edge='#8a93ad', dirt_amount=0.2, metallic=0.4, rough=0.16)
    k.soft('fetzen', '#1b181e', '#070609', light='#38343c', rough=0.7)
    k.glow('leere', '#000000', 0.0)


class Husk:
    def __init__(self, k, make=corpse.Corpse, **kw):
        self.k = k
        b = self.body = make(k, **kw)
        self.state = dict(phase=0.0, wind=0.0, drip=1.0)
        self.hips, self.ankle = b.head_of('hips')[2], b.head_of('foot_l')[2]
        self.eyes, self.lids, self.mark, self.extra = [], [], None, None
        self.near = [0.0]
        self.home = {j: k.joints[j].location.copy() for j in k.joints}
        k.haze = lambda: dict(puffs=self.puffs(), phase=self.state['phase'], color=SMOKE)
        self.puffs = self.feet

    def feet(self, r=0.16, power=1.5):
        out = []
        for side in 'rl':
            x, y, z = void.at(self.k, 'foot_' + side)
            out += [(x, y, z - 0.02, r, 0.35, power), (x - 0.06, y, z + 0.06, r * 0.7, 0.8, power * 0.5)]
        return out

    def window(self, *names):
        """Diese Teile zeigen den Sternenhimmel."""
        ids = tuple(self.k.lines[n] for n in names or ('leere',))
        self.k.finish['skin'], self.k.finish['window'] = ids, (ids, corpse.STARS)

    def eye(self, joint, loc, way, r, **kw):
        self.mark = brand.Brand(self.k, joint, loc, way, r, **kw)
        return self.mark

    def small_eyes(self, spots):
        """Kleine weisse Augen im schwarzen Blut oder in der Leere: (Weltpunkt-Funktion, gross, Versatz)."""
        self.eyes, self.lids = spots, [0.0] * len(spots)
        self.k.marks = lambda: [(at(), np.array([0, -1.0, 0]), lid, big) for (at, big, _), lid in zip(self.eyes, self.lids)]

    def shred_ring(self, joint, loc, rx, ry, count, long, vary=0.5, radius=0.030, name='fetzen', mat='fetzen', arc=2.95, skip=None):
        roots = []
        for i, a in enumerate(np.linspace(-arc, arc, count)):
            if skip and skip(a):
                continue
            at = (loc[0] + rx * math.cos(a), loc[1] + ry * math.sin(a), loc[2] - 0.02 * (i % 3))
            roots.append((corpse.on(self.k, joint, at), long * (1 - vary / 2 + vary * ((i * 5) % 4) / 3), i * 0.23))
        return corpse.shreds(self.k, name, mat, roots, self.state, radius=radius)

    def world(self, p):
        c, s = math.cos(self.k.yaw), math.sin(self.k.yaw)
        return np.array([c * p[0] - s * p[1], s * p[0] + c * p[1], p[2]])

    def _reach(self, upper, lower, goal, hint):
        k = self.k
        start = np.array(k.joints[upper].matrix_world.translation)
        a = self.home[lower].length
        b = self.home[('hand_' if lower.startswith('fore') else 'foot_') + lower[-1]].length
        bend(k, upper, lower, None, start, self.world(goal), self.world(hint), a, b)

    def pose(self, p):
        k = self.k
        p = {**BASE, **p}
        self.state.update(phase=p['phase'], wind=p['wind'], drip=p['drip'])
        for j, at in self.home.items():
            if j != 'root':
                k.joints[j].location = at
        hips = k.joints['hips']
        hips.location = (self.home['hips'].x + p['x'], p['y'], self.hips + p['z'])
        k.rot('hips', p['tilt'], roll=p['roll'], twist=p['spin'])
        k.rot('waist', p['waist'], twist=p['twist'] * 0.4)
        k.rot('chest', p['chest'], twist=p['twist'] * 0.6)
        k.rot('neck', p['neck'])
        k.rot('head', p['head'], roll=p['nod'], twist=p['turn'])
        a = math.radians(p['tilt'])
        for side, y in (('r', -1), ('l', 1)):
            up, bent, out = p['a' + side]
            k.rot('arm_' + side, -up, roll=y * out)
            k.rot('fore_' + side, -bent)
            if p['g' + side] is None:
                fx, fz, pitch = p['f' + side]
                dx, dz = fx - p['x'], self.ankle + fz - hips.location.z
                off = self.home['thigh_' + side]
                lx, lz = dx * math.cos(a) - dz * math.sin(a) - off.x, dx * math.sin(a) + dz * math.cos(a) - off.z
                up_a, low_a = k.two_bone(lx, lz, self.home['shin_' + side].length, self.home['foot_' + side].length)
                k.rot('thigh_' + side, up_a)
                k.rot('shin_' + side, low_a)
                k.rot('foot_' + side, pitch - up_a - low_a - p['tilt'])
        bpy.context.view_layer.update()
        k.placed = {}
        for side in 'rl':
            if p['h' + side] is not None:
                self._reach('arm_' + side, 'fore_' + side, p['h' + side], p['e' + side])
            if p['g' + side] is not None:
                self._reach('thigh_' + side, 'shin_' + side, p['g' + side], p['k' + side])
            k.rot('hand_' + side, -p['hand'])
        bpy.context.view_layer.update()
        self.body.gape = p['gape']
        self.lids = [max(p['look'], 1.0 if (p['phase'] - at) % 1.0 < 0.42 else 0.0) for _, _, at in self.eyes]
        if self.mark:
            self.mark.set(p['lid'])
        k.fade = p['fade']
        k.slices = (p['cut'], 3)
        mid = k.size[0] / 2 + void.at(k, 'chest')[0] * k.ppm
        k.tear = (p['tear'] * k.ppm / 83.5, 5, (0.02, 0.02, 0.03), mid + 2) if p['tear'] > 0.4 else None
        if self.extra:
            self.extra(p)
            bpy.context.view_layer.update()


def eyes_anywhere(k):
    """Kleine Augen duerfen auf jedem Teil aufgehen (sonst nur im Sternenfenster), nur nicht auf Myrkurs Zeichen."""
    k.finish['skin'] = tuple(v for n, v in k.lines.items() if n not in ('myrkur', 'lid'))
