"""Sonnenturm, drei Ausbaustufen: Pfeiler, Turm mit Goldringen, hoher Turm mit Strahlenkranz. Oben schwebt Ascharams Licht (kaltes Weissgold)."""
import math

import person
import void
import zirael

FILES = {'buildings/zir_sun_spire': 1, 'buildings/zir_sun_spire_2': 2, 'buildings/zir_sun_spire_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('licht', 'rune'), halo=0.9)


def runes(k, r, z0, z1, count, size):
    """Leuchtende Runen auf den vier sichtbaren Seiten des achteckigen Turms."""
    for side, a in enumerate((-112.5, -67.5, -22.5, 22.5)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for i in range(count):
            z, d = z0 + (z1 - z0) * (i + 0.5) / count, r(z0 + (z1 - z0) * (i + 0.5) / count) * math.cos(math.radians(22.5)) + 0.004
            for line in person.RUNES[(i * 3 + side) % len(person.RUNES)]:
                pts = [(d * c - y * size * s, d * s + y * size * c, z + q * size) for y, q in line]
                for p, q in zip(pts, pts[1:]):
                    void.rod(k, 'bau', 'licht', p, q, 0.0085, line='rune')


def build(k, level):
    zirael.mats(k)
    k.glow('licht', '#ffe9b0', 2.2)
    k.glow('kern', '#fffbe8', 3.0)
    k.joint('bau', 'root', (0, 0, 0))
    top = zirael.plinth(k, level)
    if level > 1:
        q = 0.50 - 0.035 * level
        for x in (-1, 1):
            for y in (-1, 1):
                zirael.merlon(k, x * q, y * q, top, gold=level == 3)
    high, low, up = {1: (0.80, 0.34, 0.25), 2: (1.10, 0.36, 0.24), 3: (1.17, 0.38, 0.23)}[level]
    shaft = lambda z: low + (up - low) * (z - top) / high
    k.cyl('bau', 'sandstein2', (0, 0, top + 0.05), low * 1.18, 0.10, verts=8, rot=(0, 0, 22.5), bevel=0.015, line='fuss')
    n = 3 + level
    for i in range(n):  # Trommeln mit Fugen
        a, b = top + 0.08 + (high - 0.08) * i / n, top + 0.08 + (high - 0.08) * (i + 1) / n
        k.cyl('bau', 'sandstein', (0, 0, (a + b) / 2), shaft(a), b - a - 0.008, r2=shaft(b), verts=8, rot=(0, 0, 22.5), bevel=0.010, line='trommel%d' % i)
        if level > 1 and i in ((2, 4) if level == 2 else (1, 3, 5)):
            k.cyl('bau', 'gold', (0, 0, a), shaft(a) * 1.07, 0.050, verts=8, rot=(0, 0, 22.5), bevel=0.010, line='goldring%d' % i)
    runes(k, shaft, top + 0.14, top + high - 0.04, 1 + level, 0.17)
    head = top + high
    k.cyl('bau', 'sandstein2', (0, 0, head + 0.045), up * 0.98, 0.09, r2=up * 1.42, verts=8, rot=(0, 0, 22.5), bevel=0.012, line='kapitell')
    k.cyl('bau', 'gold', (0, 0, head + 0.105), up * 1.46, 0.045, verts=8, rot=(0, 0, 22.5), bevel=0.012, line='teller')
    size = 1.0 + 0.14 * (level - 1)
    core = head + 0.13 + 0.24 * size
    for i in range(4):  # Klauen halten das Licht, ohne es zu beruehren
        a = math.radians(45 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        pts = [(0.25, 0.10), (0.30, 0.24), (0.23, 0.40), (0.13, 0.50)]
        for j, ((r0, z0), (r1, z1)) in enumerate(zip(pts, pts[1:])):
            r0, r1 = r0 * size, r1 * size
            void.rod(k, 'bau', 'gold', (r0 * c, r0 * s, head + z0 * size), (r1 * c, r1 * s, head + z1 * size), 0.030 - 0.008 * j, 0.022 - 0.008 * j, line='klaue%d' % i)
    k.ball('bau', 'licht', (0, 0, core), 0.135 * size, line='licht_a')
    k.ball('bau', 'kern', (0.05, -0.05, core + 0.035), 0.085 * size, line='licht_k')
    if level == 3:  # Strahlenkranz quer zur Kamera
        k.joint('kranz', 'bau', (0, 0, core))
        k.rot('kranz', 0, twist=-45)
        k.ring('kranz', 'gold', (0, 0, 0), 0.31, 0.022, rot=(0, 90, 0), line='kranz')
        for i in range(12):
            a = 2 * math.pi * i / 12
            r = 0.52 if i % 2 == 0 else 0.42
            void.rod(k, 'kranz', 'gold', (0, 0.31 * math.cos(a), 0.31 * math.sin(a)), (0, r * math.cos(a), r * math.sin(a)), 0.026, 0.003, line='strahl')
        k.joint('sonne', 'bau', (0.0, 0, 0.26))
        zirael.sun(k, 'sonne', 'gold', 0.635, 0.11)
