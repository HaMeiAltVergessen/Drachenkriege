"""Rammtrupp: vier Krieger mit einem eisenbeschlagenen Baumstamm. Jeder Mann hat eigene Gelenke (Crew), alles andere teilen sie sich."""
import copy
import math

import numpy as np

import ash
import clan
import grasp
import person
import surface
import void
from person import P

FILES = {'units/enemies/gol_ram_crew': 0}
SETUP = dict(ppm=152.0)
PORTRAIT = (0.75, -0.30, 1.45, 1.10)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


class Names(dict):
    """Linien eines Mannes: gleiche Namen, eigene Nummern."""

    def __init__(self, all_, tag):
        super().__init__()
        self.all, self.tag = all_, tag

    def setdefault(self, name, _=None):
        return self.all.setdefault(name + self.tag, len(self.all) + 1)

    def __len__(self):
        return len(self.all)

    def __getitem__(self, name):
        return self.all[name + self.tag]


def man(k, i, x, y, **kw):
    """Eigene Gelenke unter einem versetzten Wurzelgelenk."""
    m = copy.copy(k)
    m.lines, m.mats = Names(k.lines, '#%d' % i), dict(k.mats)
    k.joint('mann%d' % i, 'root', (x, y, 0))
    m.joints = {'root': k.joints['mann%d' % i]}
    return m, clan.build(m, **kw)


def build(k, variant):
    crew = ((0.62, -0.50, dict(size=1.0, head='helm', arms='nackt', beard=0.12)),
            (-0.62, -0.50, dict(size=0.98, head='haar', arms='wams', beard=0.10, hair=('#a98a52', '#4b3719', '#e6cc8e'))),
            (0.42, 0.50, dict(size=1.02, head='haar', arms='nackt', beard=0.09, hair=('#33261f', '#0f0a08', '#6b5548'))),
            (-0.80, 0.50, dict(size=1.0, head='helm', arms='wams', beard=0.10)))
    clan.mats(k)
    k.joint('stamm', 'root', (0.05, 0, 0.90))
    k.rot('stamm', 90)  # +z des Stamms zeigt nach vorn
    k.metal('rinde', '#5f4531', dirt='#22150d', edge='#94714f', dirt_amount=0.6, scale=9, metallic=0.0, rough=0.95)
    k.cyl('stamm', 'rinde', (0, 0, -0.02), 0.190, 2.36, verts=18, bevel=0.01, line='stamm')
    k.cyl('stamm', 'brett', (0, 0, -1.205), 0.176, 0.02, verts=18, line='schnitt')
    rng = np.random.default_rng(3)
    for i in range(26):  # Borke
        a, z, long = rng.uniform(0, 2 * math.pi), rng.uniform(-1.0, 0.75), rng.uniform(0.15, 0.40)
        c, s = 0.186 * math.cos(a), 0.186 * math.sin(a)
        void.rod(k, 'stamm', 'rinde', (c, s, z), (c * 1.02, s * 1.02, z + long), 0.020, 0.012, line='borke%d' % (i % 5))
    for a, z in ((2.6, -0.35), (4.3, 0.30), (3.4, 0.55)):  # Aststummel
        void.rod(k, 'stamm', 'rinde', (0.15 * math.cos(a), 0.15 * math.sin(a), z), (0.29 * math.cos(a), 0.29 * math.sin(a), z + 0.06), 0.045, 0.034, line='ast', verts=9)
    k.cyl('stamm', 'stahl', (0, 0, 1.16), 0.225, 0.30, verts=8, bevel=0.012, line='kappe')
    k.cyl('stamm', 'stahl', (0, 0, 1.42), 0.215, 0.24, r2=0.070, verts=8, bevel=0.012, line='spitze')
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        k.ball('stamm', 'kante', (0.222 * math.cos(a), 0.222 * math.sin(a), 1.06), 0.020, line='niete')
        k.ball('stamm', 'kante', (0.222 * math.cos(a), 0.222 * math.sin(a), 1.25), 0.020, line='niete')
    for z in (-1.0, -0.38, 0.28, 0.86):
        k.ring('stamm', 'stahl', (0, 0, z), 0.196, 0.024, line='band')
    for y in (-1, 1):  # Griffstangen an beiden Seiten; das Gelenk zeigt mit +z nach vorn
        k.joint('holm%d' % y, 'stamm', (-0.03, y * 0.285, 0))
        void.rod(k, 'holm%d' % y, 'holz', (0, 0, -1.02), (0, 0, 0.92), 0.0185, line='holm%d' % y, verts=10)
        for z in (-1.0, -0.38, 0.28, 0.86):
            void.rod(k, 'holm%d' % y, 'stahl', (0.03, -y * 0.10, z), (0, 0, z), 0.018, line='halter')
    for i, (x, y, kw) in enumerate(crew):
        m, h = man(k, i, x, y, collar=0.12, belt=0.022, **kw)
        side = 1 if y < 0 else -1
        step = 0.24 if i in (0, 3) else -0.24
        h.pose(P(person.STAND, x=0.0, tilt=9, waist=2, chest=4, twist=side * 14, neck=-6, head=-8, turn=-side * 8, z=-0.12, fr=(-step, 0, 0), fl=(step, 0, 0)))
        near, far = ('l', 'r') if y < 0 else ('r', 'l')
        m.joints['holm'] = k.joints['holm%d' % (-1 if y < 0 else 1)]
        at = x - 0.05
        grasp.hold(h, near, 'holm', at + 0.06, elbow=(-0.8, -side * 0.1, 0.0))
        grasp.hold(h, far, 'holm', at + 0.40, elbow=(-0.4, -side * 0.9, -0.1))
