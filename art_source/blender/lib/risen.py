"""Harkims Erweckte: verweste Leiber (Rippen, Sehnen und Leichenflecken in der Haut, echte Knochen in offenen Wunden) und blanke Skelette aus Staeben."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import north
import person
import south
import void

ASHEN = ('#6a6a58', '#1f1d19', '#a9a488')
GREEN = ('#5f6a54', '#1a1f19', '#9ba686')
BONE = ('#bba983', '#4a3a28', '#ece0c0')


class Dead(person.Person):
    """Ausgezehrt: Knochen druecken durch, Glieder duenn. Die Toene liegen nach dem Formen in `rot`."""
    LIMBS = dict(arm=0.60, fore=0.68, thigh=0.72, shin=0.72)
    DEEP = 0.021

    def shape(self):
        self.of = {n: self.w[:, i] for i, n in enumerate(self.names)}
        self.tone, self.deep = np.zeros((len(self.v), 3)), self.DEEP
        flat, head = self.v.copy(), corpse.ramp(self.of['head'], 0.3, 0.8)[:, None]
        corpse.Corpse._bones(self, self.of)
        self.v = self.v + (flat - self.v) * 0.70 * head  # Lider nicht umstuelpen
        rot = self.tone.copy()
        rot[:, 0] *= 1 - 0.30 * head[:, 0]
        super().shape()
        self.rot = rot
        w, b = self.of, self.bone
        ends = dict(arm='fore', fore='hand', thigh='shin', shin='foot')
        for s in 'lr':
            for j, thick in self.LIMBS.items():
                a, e = b[person.BONE[j] + '_' + s][0], b[person.BONE[ends[j]] + '_' + s][0]
                d = (e - a) / np.linalg.norm(e - a)
                axis = a + ((self.v - a) @ d)[:, None] * d
                self.v = self.v + (axis - self.v) * (1 - thick) * w[j + '_' + s][:, None]
        self.v[:, 1] *= 1 - 0.10 * w['chest'] - 0.16 * w['waist'] - 0.18 * w['neck']
        self.v[:, 0] *= 1 - 0.08 * w['chest'] - 0.18 * w['waist']


def rot(h, flesh=0.55, seed=3):
    """Toene des toten Leibs setzen; gibt offene Stellen (0..1, Farbe `mark`) zurueck."""
    b = h.body
    b.tone[:, 0] = np.maximum(0.9 * b.rot[:, 0], 0.5 * b.tone[:, 0])
    b.tone[:, 1] = np.maximum(b.rot[:, 1], 0.2 * b.tone[:, 1])
    spot = ash.cloud(b.v, 0.085, seed)
    return corpse.ramp(spot, 1.05 - flesh, 1.30 - flesh) * (1 - 0.6 * b.rot[:, 1])


def build(k, skin=ASHEN, mark='#4d1f1a', eyes=('#9a5cff', 1.6), flesh=0.55, kind=Dead, stuff=None, seed=3, **kw):
    """Erweckter: wie south.build, mit totem Leib und violett glimmenden Augen."""
    def more(k):
        k.soft('fleisch', '#4b1713', '#150504', light='#84352a', rough=0.35, spec=0.5, bump=(30, 0.6))
        k.soft('hoehle', '#120c09', '#050302')
        k.glow('toten', *eyes)
        if stuff:
            stuff(k)
    opt = dict(hair=('#4a443c', '#141110', '#8a8172'), gaze=('toten', 0.44), boots=None, right='locker', left='locker', bare=('hand_', 'fore_', 'foot_', 'toe_'), sleeves='kurz')
    opt.update(kw)
    return south.build(k, skin=skin, kind=kind, mark=mark, tone=lambda h: rot(h, flesh, seed), stuff=more, **opt)


def wound(k, h, y, z, wide=0.06, high=0.10, ribs=3, off=0.004, lean=0.25):
    """Offene Stelle vorn am Rumpf: rohes Fleisch, darueber Rippen."""
    front, rng = gear.Front(h, off), np.random.default_rng(int(abs(y * 900)) + 3)
    for i in range(7):
        t = (i / 6 - 0.5) * 2
        w = wide * math.sqrt(max(0.1, 1 - t * t)) * rng.uniform(0.8, 1.15)
        front.line(k, 'wunde', 'hoehle' if i % 2 else 'fleisch', [(y - w, z + t * high / 2), (y, z + t * high / 2 - 0.006), (y + w, z + t * high / 2)], 0.013, flat=0.45, tip=0.5)
    front.off = off + 0.014
    for i in range(ribs):
        q = z + high * ((i + 0.5) / ribs - 0.5)
        front.line(k, 'rippe', 'knochen', [(y - wide * 1.05, q + lean * wide), (y, q + 0.006), (y + wide * 1.05, q - lean * wide)], 0.0095, tip=0.75, steps=16)


def jaw(k, h):
    """Blanke Zaehne: die Lippen sind weg."""
    s, e = h.body.size, clan.eye_at(h)
    e = e + np.array([0.017 * s, 0, 0])
    k.ball('head', 'hoehle', (e[0] + 0.000, 0, e[2] - 0.073 * s), 0.036 * s, scale=(0.5, 1.15, 0.50), line='schlund')
    for i in range(7):
        u = i / 3 - 1
        for v in (-1, 1):
            x, z = e[0] + (0.022 - 0.022 * u * u) * s, e[2] + (-0.073 + 0.016 * v) * s
            void.rod(k, 'head', 'knochen', (x, u * 0.034 * s, z), (x + 0.003, u * 0.033 * s, z - v * 0.016 * s), 0.0052 * s, 0.0035 * s, line='zahn', verts=6)


def wraps(k, h, joint, mat='stola', z=(-0.02, -0.20), count=6, r=0.050, loose=0.20, seed=1):
    """Grabbinden um ein Glied, ein Ende haengt lose."""
    rng, s = np.random.default_rng(seed), h.body.size
    for i in range(count):
        q = z[0] + (z[1] - z[0]) * i / max(1, count - 1)
        k.ring(joint, mat, (0, 0, q * s), r * s * (1 - 0.06 * i), 0.0105 * s, rot=(rng.uniform(-14, 14), rng.uniform(-14, 14), 0), line='binde%s%d' % (joint, i % 2))
    if loose:
        corpse.shreds(k, 'binde_' + joint, mat, [(corpse.on(k, joint, (0.03, 0.02, z[1] * s)), loose, rng.random()), (corpse.on(k, joint, (-0.03, -0.02, z[0] * s)), loose * 0.7, rng.random())], h.state, radius=0.016, links=8, flat=0.3)


def rags(k, h, joint, mat, r=0.07, z=-0.10, long=0.14, count=9, name='fetzen', arc=(0, 360)):
    a = np.radians(np.linspace(arc[0], arc[1], count, endpoint=False))
    corpse.shreds(k, name + joint, mat, [(corpse.on(k, joint, (r * math.cos(q), r * math.sin(q), z)), long * (0.7 + 0.25 * (i % 3)), 0.17 * i) for i, q in enumerate(a)], h.state, radius=0.022, links=7)


def skeleton(k, h, thick=1.0, arms=True, legs=True, head=True, hands=True):
    """Gerippe aus Staeben an den Gelenken des Koerpers; Haende und Fuesse kommen vom ausgezehrten Leib in Knochenfarbe."""
    b, s = h.body, h.body.size
    r = 0.017 * thick * s
    at = lambda j, p: tuple(np.array(p, float) * s - b.head_of(j))
    for i in range(13):  # Wirbel
        z = 1.20 + 0.044 * i
        j = 'hips' if z < 1.25 else 'waist' if z < 1.38 else 'chest' if z < 1.66 else 'neck'
        k.ball(j, 'knochen', at(j, (-0.035 + 0.030 * math.sin((z - 1.2) * 5), 0, z)), 0.030 * thick * s, scale=(1.1, 1.2, 0.72), line='wirbel%d' % (i % 2))
        void.rod(k, j, 'knochen', at(j, (-0.05, 0, z)), at(j, (-0.10, 0, z - 0.015)), r * 0.7, r * 0.3, line='wirbeldorn')
    for i in range(7):  # Rippen
        z, w = 1.625 - 0.044 * i, (0.095, 0.130, 0.150, 0.160, 0.162, 0.155, 0.140)[i]
        for y in (-1, 1):
            end = (0.118, y * 0.022, z - 0.060) if i < 5 else (0.085, y * 0.095, z - 0.085)
            north.rib(k, [at('chest', p) for p in ((-0.03, y * 0.015, z), (-0.075, y * w * 0.65, z + 0.005), (-0.01, y * w, z - 0.020), (0.075, y * w * 0.80, z - 0.050), end)], r=r * 1.0, joint='chest', line='rippe%d%d' % (y, i % 3))
    void.rod(k, 'chest', 'knochen', at('chest', (0.100, 0, 1.60)), at('chest', (0.122, 0, 1.37)), r * 1.5, r * 0.8, line='brustbein')
    for y in (-1, 1):
        void.rod(k, 'chest', 'knochen', at('chest', (0.095, y * 0.02, 1.615)), at('chest', (-0.01, y * 0.195, 1.655)), r * 0.9, r * 0.9, line='schluesselbein%d' % y)
        k.ball('chest', 'knochen', at('chest', (-0.085, y * 0.115, 1.545)), 0.085 * s, scale=(0.22, 0.75, 1.0), rot=(y * 14, 0, 0), line='schulterblatt%d' % y)
        k.ball('hips', 'knochen', at('hips', (-0.01, y * 0.085, 1.150)), 0.085 * thick ** 0.5 * s, scale=(0.75, 0.85, 1.0), rot=(y * -20, 0, 0), line='becken%d' % y)
        k.ball('hips', 'hoehle', at('hips', (0.045, y * 0.080, 1.150)), 0.052 * s, scale=(0.5, 0.9, 1.0), rot=(y * -20, 0, 0), line='beckenloch%d' % y)
        void.rod(k, 'hips', 'knochen', at('hips', (0.055, 0, 1.085)), at('hips', (0.020, y * 0.09, 1.10)), r, r, line='schambein')
    ln = b.len
    for q in 'lr':
        if arms:
            north.bone(k, (0, 0, 0.0), (0, 0, -ln['upper']), r * 1.05, 'arm_' + q)
            for d in (-1, 1):
                void.rod(k, 'fore_' + q, 'knochen', (0, d * 0.014 * s, 0), (0, d * 0.016 * s, -ln['fore']), r * 0.75, r * 0.72, line='elle%d' % d)
            k.ball('fore_' + q, 'knochen', (-0.006, 0, 0.004), r * 1.9, line='ellbogen')
        if legs:
            north.bone(k, (0, 0, -0.01), (0, 0, -ln['thigh']), r * 1.30, 'thigh_' + q)
            k.ball('shin_' + q, 'knochen', (0.022 * s, 0, 0.0), r * 2.0, scale=(0.8, 1, 1.1), line='knie')
            for d, t in ((-1, 1.1), (1, 0.55)):
                void.rod(k, 'shin_' + q, 'knochen', (0, d * 0.014 * s, 0), (0, d * 0.014 * s, -ln['shin']), r * t, r * t * 0.9, line='schienbein%d' % d)
    if head:
        e = clan.eye_at(h)
        for i in range(4):
            k.ball('neck', 'knochen', (0.012 * i, 0, 0.022 * i * s), 0.024 * thick * s, scale=(1.1, 1.1, 0.65), line='halswirbel')
        key = north.skull(k, (e[0] - 0.072 * s, 0, e[2] - 0.004), 0.088 * s, joint='head')
        for y in (-1, 1):
            k.ball(key, 'toten', (0.088 * s * 0.98, y * 0.088 * s * 0.40, 0.088 * s * 0.02), 0.0125 * s, line='glut_auge')
    if hands:
        keep = sum(b.of[j + q] for j in (('hand_', 'foot_', 'toe_') if legs else ('hand_',)) for q in 'lr') > 0.5
        b.tone[:, 2] = 0
        b.hide(k, 'haut', 'haut', keep)
