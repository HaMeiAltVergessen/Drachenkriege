"""Kevthar nach dem gemalten Portraet: geschoren, hager, Augenringe, grobes offenes Hemd, Narbe auf der Brust, einfaches Schwert.
Boss: derselbe im zu grossen roten Mantel der Alar. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import clan
import gear
import grasp
import person
import south
import void
from person import P

FILES = {'units/heroes/aza_kevthar': 'held', 'units/enemies/hrk_boss_kevthar': 'boss'}
PAINT = south.paint()


class Gaunt(person.Person):
    """Ausgehungert: schmale Glieder, eingefallener Leib."""
    LIMBS = dict(arm=0.62, fore=0.72, thigh=0.86, shin=0.86)

    def shape(self):
        super().shape()
        w, b = self.of, self.bone
        for s in 'lr':
            for j, thick in self.LIMBS.items():
                a, e = b[person.BONE[j] + '_' + s][0], b[person.BONE[dict(arm='fore', fore='hand', thigh='shin', shin='foot')[j]] + '_' + s][0]
                d = (e - a) / np.linalg.norm(e - a)
                axis = a + ((self.v - a) @ d)[:, None] * d
                self.v = self.v + (axis - self.v) * (1 - thick) * w[j + '_' + s][:, None]
        self.v[:, 1] *= 1 - 0.07 * w['chest'] - 0.13 * w['waist'] - 0.06 * w['hips'] - 0.10 * w['neck']
        self.v[:, 0] *= 1 - 0.08 * w['chest'] - 0.16 * w['waist']


def build(k, variant):
    boss = variant == 'boss'

    def opening(b):  # Hemd vorn bis zum Brustbein offen
        neck = b.head_of('neck')[2]
        return (b.n[:, 0] > 0.1) & (b.of['chest'] + b.of['neck'] > 0.4) & (np.abs(b.v[:, 1]) < 0.075 - 0.30 * (neck - b.v[:, 2])) & (b.v[:, 2] > neck - 0.24)

    def scar(h):
        b = h.body
        neck = b.head_of('neck')[2]
        p = b.v[:, 1:]
        out = np.zeros(len(b.v))
        for a, c in (((-0.030, neck - 0.07), (0.020, neck - 0.19)), ((0.020, neck - 0.08), (-0.012, neck - 0.13))):
            a, c = np.array(a), np.array(c)
            u = np.clip((p - a) @ (c - a) / ((c - a) @ (c - a)), 0, 1)
            out = np.maximum(out, np.clip(1.6 - np.linalg.norm(p - a - u[:, None] * (c - a), axis=1) / 0.0055, 0, 1))
        e = clan.eye_at(h)
        for y in (-1, 1):  # Augenringe
            d = np.hypot(b.v[:, 1] - y * 0.034, (b.v[:, 2] - b.head_of('head')[2] - e[2] + 0.016) * 1.6)
            b.tone[:, 0] = np.maximum(b.tone[:, 0], 0.55 * np.clip(1.4 - d / 0.020, 0, 1) * (b.of['head'] > 0.5) * (b.v[:, 0] > b.head_of('head')[0]))
        return out * (b.n[:, 0] > 0)
    h = south.build(k, size=0.97, kind=Gaunt, skin=('#b58365', '#553427', '#e0b294'), mark='#d98a80', tone=scar, cut=opening, mane=None, hemd=('#8a7a63', '#3a2f23', '#bfae92'), bare=('hand_',), right='griff', left='griff' if boss else 'locker',
                    hose=('#4f463c', '#1d1813', '#7e7263'), tuch=('#5d4c3b', '#231a12', '#8c7861'), rot=('#86191f', '#2b060a', '#c04a48'))
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    b.tone[:, 0] *= 1 - 0.3 * (b.of['head'] > 0.5)
    south.robe(k, h, 'hemd', long=0.36, rx=0.158, ry=0.176, z=0.10, rag=0.45, out=0.06, holes=0.01)
    for q in 'lr':
        ash.sleeve(k, q, 'hemd', st, long=0.13, r=0.062, at=-0.12, seed=20 + ord(q), rag=0.5, tone=ash.folds(7, 0.99))
    k.ring('hips', 'sehne', (0, 0, 0.10), 0.152, 0.015, line='strick')
    k.joint('schwert', 'root', (0, 0, 1))
    person.sword(k, 'schwert', 'klinge', 'stahl', 'leder', long=0.84, wide=0.032, hilt=0.18, guard=0.10, notch=0.35, thick=0.014)
    for i in range(5):
        k.ring('schwert', 'leder', (0, 0, 0.015 - 0.030 * i), 0.0195, 0.0050, rot=(0, 16, 0), line='heft')
    if boss:  # Mantel eines Groesseren: schleift am Boden, Aermel ueber die Haende geschoben
        south.cape(k, h, 'rot', long=1.50, arc=(40, 320), rag=0.14, out=-0.12, rx=0.190, ry=0.275, border=(0.93,))
        south.scarf(k, h, 'rot', long=0.24, rolls=3, rag=0.20, wide=1.25)
        ash.garment(k, 'mantel_a', 'rot', b, (sum(b.of[j + q] for j in ('arm_', 'fore_') for q in 'lr') > 0.5) & (np.abs(b.v[:, 1]) < 0.62), None, rounds=40, push=0.050)
        for q in 'lr':
            ash.sleeve(k, q, 'rot', st, long=0.28, r=0.100, at=-0.04, seed=40 + ord(q), rag=0.10, tone=ash.folds(9, 0.99, lambda u, t: np.abs(t - 0.88) < 0.03))
        front = gear.Front(h, 0.075)
        south.stola(k, h, off=0.050, y=0.125, low=-0.40)
        k.ring('chest', 'gold', (0.215, 0.0, 0.130), 0.034, 0.010, rot=(0, 78, 0), line='spange')
        k.joints['schwert'].location = (0.28, -0.22, 0.98)
        k.rot('schwert', 50, roll=-4)
        h.pose(P(person.STAND, twist=-6, tilt=4, waist=4, chest=4, fr=(-0.18, 0, 0), fl=(0.22, 0, 0), z=-0.06, neck=4, head=4, turn=4))
        grasp.both(h, 'schwert', -0.030, -0.110, elbow_r=(-0.7, -0.8, -0.1), elbow_l=(-0.3, 0.9, -0.2))
        return
    front = gear.Front(h, 0.030)
    for y in (-1, 1):  # Saum des offenen Hemds
        front.line(k, 'borte', 'hemd', [(y * 0.082, neck - 0.005), (y * 0.050, neck - 0.110), (y * 0.004, neck - 0.245)], 0.0125, tip=0.9, steps=30)
    for q in 'lr':  # alte Fesselspuren: Stoffbinden
        for i in range(4):
            k.ring('fore_' + q, 'tuch', (0, 0, -0.165 - 0.018 * i), 0.043 - 0.0015 * i, 0.011, rot=(0, 10 if i % 2 else -10, 0), line='binde' + q)
    k.joints['schwert'].location = (0.22, -0.42, 0.98)
    k.rot('schwert', 62, roll=6)
    h.pose(P(person.STAND, twist=-14, tilt=5, waist=5, chest=4, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.09, neck=0, head=-2, turn=8))
    grasp.hold(h, 'r', 'schwert', -0.045, elbow=(-0.8, -0.6, 0.0))
    grasp.turn(h, 'l', (0.28, 0.40, 1.06), (0.85, -0.10, 0.25), (-0.10, -0.95, -0.15), elbow=(-0.5, 0.8, -0.1))
