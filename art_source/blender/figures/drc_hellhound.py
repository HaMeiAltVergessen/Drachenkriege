"""Hoellenhund: gross wie ein Pferd, zu Kohle verbrannt, Maehne aus Asche. Zwischen den Rippen brennt es, Glut tropft aus dem Maul."""

import numpy as np

import demon
import gear
import surface
import void
from body import Flesh, Strands
from demon import curve, spike
from skin import unit

FILES = {'units/enemies/drc_hellhound': 0}
SETUP = dict(ppm=172.0)
PORTRAIT = (0.95, 0.0, 1.06, 0.95)
PAINT = surface.brush(glow=('glut', 'flamme', 'tropfen'), halo=0.75, fine=('zahn', 'kralle', 'dorn', 'maehne'), quiet=('zahn', 'kralle'), deep=(0.070, 0.045, 0.045), ink=np.array([0.050, 0.035, 0.035], np.float32))


def build(k, variant):
    demon.mats(k)
    surface.studio(k, key=5.2, rim=6.0, ground='#6a3216')
    demon.ember_hide(k, 'kohle', 4.6, hot=2.8, tones=('#2c2625', '#0b0808', '#6d615d'), spread=0.06)
    k.soft('asche', '#8a8480', '#2f2a29', light='#d2cbc4', rough=1.0, spec=0.0, tone=True)
    k.joint('leib', 'root', (-0.06, 0, 0))
    f = Flesh(k, 'kohle', 'kohle', voxel=0.012, smooth=5)
    b = lambda p, r, rot=(0, 0, 0): f.blob('leib', p, r, rot)
    l = lambda p, q, r0, r1, n=12: f.limb('leib', tuple(p), 'leib', tuple(q), r0, r1, n)
    b((0.34, 0, 0.92), (0.30, 0.245, 0.31)); b((0.02, 0, 0.93), (0.27, 0.175, 0.21)); b((-0.34, 0, 0.90), (0.25, 0.185, 0.21))
    b((0.40, 0, 1.08), (0.26, 0.22, 0.20))  # Widerrist
    l((0.46, 0, 1.06), (0.76, 0, 1.10), 0.215, 0.150)
    # Schaedel: breit, kurze maechtige Schnauze, Kopf gesenkt
    b((0.84, 0, 1.10), (0.185, 0.165, 0.145)); l((0.92, 0, 1.075), (1.13, 0, 1.000), 0.128, 0.092); b((1.15, 0, 1.010), (0.080, 0.088, 0.066))
    l((0.84, 0, 0.965), (1.08, 0, 0.800), 0.085, 0.052)
    k.ball('leib', 'glut', (1.00, 0, 0.925), 0.075, scale=(1.9, 0.95, 0.62), rot=(0, 24, 0), line='glut_m')
    for y in (-1, 1):
        b((0.96, y * 0.090, 1.180), (0.085, 0.045, 0.040), (0, 22, 0)); b((0.88, y * 0.130, 1.02), (0.10, 0.055, 0.090))
        k.ball('leib', 'glutkern', (0.985, y * 0.112, 1.132), 0.028, scale=(1.3, 0.7, 0.75), line='glut_a%d' % y)
        void.rod(k, 'leib', 'kohle', (0.80, y * 0.115, 1.19), (0.74, y * 0.215, 1.44), 0.072, 0.004, line='ohr%d' % y, verts=8)
        for i in range(8):
            t = i / 7
            big = 0.105 if i == 6 else 0.055
            p = np.array([0.95 + 0.24 * t, y * (0.092 - 0.030 * t), 1.005 - 0.065 * t])
            void.rod(k, 'leib', 'zahn', tuple(p), tuple(p + [0.006, 0, -big]), 0.0155, 0.001, line='zahn')
            p = np.array([0.90 + 0.17 * t, y * (0.066 - 0.022 * t), 0.955 - 0.112 * t])
            void.rod(k, 'leib', 'zahn', tuple(p), tuple(p + [0.012, 0, big * 0.8]), 0.0140, 0.001, line='zahn')
        # Laeufe: schleichend
        front, back = (0.20, -0.16)[y > 0], (-0.10, 0.20)[y > 0]
        for (hx, hz), (kx, kz), (ax, az), (tx, tz), r in (((0.40, 0.86), (0.34 + front, 0.52), (0.36 + front * 1.5, 0.17), (0.47 + front * 1.5, 0.045), 0.125), ((-0.40, 0.84), (-0.26 + back, 0.54), (-0.52 + back, 0.27), (-0.40 + back, 0.045), 0.145)):
            q = y * 0.185
            l((hx, q * 0.85, hz), (kx, q * 1.1, kz), r, r * 0.60); l((kx, q * 1.1, kz), (ax, q * 1.12, az), r * 0.58, 0.048); l((ax, q * 1.12, az), (tx, q * 1.15, tz), 0.050, 0.058, 8)
            for i in (-1.5, -0.5, 0.5, 1.5):
                l((tx, q * 1.15, tz), (tx + 0.075, q * 1.15 + 0.032 * i, 0.032), 0.034, 0.026, 5)
                void.rod(k, 'leib', 'zahn', (tx + 0.080, q * 1.15 + 0.034 * i, 0.034), (tx + 0.170, q * 1.15 + 0.044 * i, 0.010), 0.0195, 0.002, line='kralle')
        b((0.40, y * 0.190, 0.98), (0.17, 0.10, 0.23), (0, 12, 0)); b((-0.38, y * 0.150, 0.88), (0.19, 0.11, 0.20))
        for i in range(5):  # Rippen, dazwischen Feuer
            x = 0.20 - 0.095 * i
            rib = curve([(x + 0.05, y * 0.13, 1.10), (x, y * (0.232 - 0.012 * i), 0.92), (x + 0.06, y * 0.13, 0.72)], 10)
            for a, c in zip(rib, rib[1:]):
                l(a, c, 0.030, 0.029, 3)
            if i < 4:
                gap = curve([(x + 0.01, y * 0.135, 1.05), (x - 0.045, y * (0.196 - 0.010 * i), 0.92), (x + 0.01, y * 0.135, 0.78)], 8)
                for a, c in zip(gap, gap[1:]):
                    void.rod(k, 'leib', 'glut', tuple(a), tuple(c), 0.021, 0.021, line='glut_r%d%d' % (y, i))
    # Maehne aus Asche: vom Schaedel ueber den Ruecken, weht nach hinten und zerfaellt
    rng = np.random.default_rng(5)
    n = 520
    u, a = 0.10 + 0.90 * rng.random(n), rng.uniform(-1.15, 1.15, n)
    spine = curve([(0.88, 0, 1.12), (0.66, 0, 1.12), (0.42, 0, 1.10), (0.10, 0, 0.99), (-0.22, 0, 0.95)], 50)
    at = np.array([[np.interp(v, np.linspace(0, 1, 50), spine[:, i]) for i in range(3)] for v in u])
    wide = np.interp(u, [0, 0.2, 0.45, 0.75, 1], [0.150, 0.180, 0.215, 0.170, 0.150])
    out = np.stack([0 * a, np.sin(a), np.cos(a)], 1)
    root = at + out * wide[:, None] * 0.92
    long = np.interp(u, [0, 0.25, 0.6, 1], [0.20, 0.30, 0.24, 0.10]) * rng.uniform(0.7, 1.25, n)
    t = np.linspace(0, 1, 8)
    shift = rng.random(n) * 6.28
    way = unit(out * [1, 0.8, 0.95] + np.array([-0.75, 0, 0.10]))

    def points():
        q = root[:, None] + way[:, None] * (long[:, None] * t)[..., None]
        q[..., 0] -= 0.55 * long[:, None] * t ** 2
        q[..., 2] += 0.045 * np.sin(5 * t + shift[:, None]) * t - 0.45 * long[:, None] * t ** 2
        q[..., 1] += 0.045 * np.sin(4 * t + 2 * shift[:, None]) * t
        m = np.array(k.joints['leib'].matrix_world)
        return q @ m[:3, :3].T + m[:3, 3]
    gear.tint(Strands(k, 'maehne', 'asche', points, 0.0120 * rng.uniform(0.6, 1.3, n), sides=6, tip=0.05, taper=1.5), 4)
    for i in range(26):  # Ascheflocken und Funken
        p = (rng.uniform(-0.65, 0.35), rng.uniform(-0.30, 0.30), rng.uniform(1.18, 1.55))
        k.ball('leib', 'glut' if i % 3 == 0 else 'horn', p, rng.uniform(0.005, 0.012), line='glut_f' if i % 3 == 0 else 'flocke')
    for i, (x, z, long_) in enumerate(((1.06, 0.79, 0.16), (1.00, 0.83, 0.09), (1.10, 0.80, 0.07))):  # Glut tropft
        y = (-0.03, 0.03, 0.0)[i]
        void.rod(k, 'leib', 'glut', (x, y, z), (x, y, z - long_), 0.012, 0.006, line='tropfen')
        k.ball('leib', 'glut', (x, y, z - long_), 0.015, scale=(1, 1, 1.4), line='tropfen')
    pts = curve([(-0.52, 0, 0.98), (-0.74, 0.03, 1.02), (-0.95, 0.08, 0.90), (-1.10, 0.12, 0.98)], 12)
    for i in range(11):
        void.rod(k, 'leib', 'kohle', tuple(pts[i]), tuple(pts[i + 1]), 0.060 - 0.004 * i, 0.056 - 0.004 * i, line='schwanz', verts=9)
        if i % 2:
            spike(k, 'leib', pts[i], pts[i] + [-0.07, 0, 0.09], 0.020, 'horn')
    gear.glow_lamp(k, 'leib', (1.05, -0.15, 0.85), '#ff8a3a', 5.0)
