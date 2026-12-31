"""Ascharam, Avatar Myrkurs, nach raw/Ascharam.jpeg: Zackenkrone mit durchbrochenem Reif, gleissender Augenschlitz, gravierte Bronzeruestung mit grosser linker Schulter,
Kettenhemd, dunkler zerrissener Umhang, umschlungener Speer. _form: Krone und Helm zersprungen, Licht erloschen, ein alter Mann mit schwarzen Augen, aus dessen Ruestung
Schwarzes Wasser rinnt. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import gear
import grasp
import hero
import person
import servant
import surface
import void
from person import P
from servant import feather

FILES = {'units/enemies/myr_ascharam': 'krone', 'units/enemies/myr_ascharam_form': 'gebrochen'}
SETUP = dict(ppm=150.0)
PAINT = surface.brush(glow=('licht', 'strahl'), halo=1.0, fine=('ranke', 'gravur', 'krone', 'bart', 'rune', 'tropf'), quiet=('ranke', 'gravur', 'rune', 'tropf'), deep=(0.060, 0.050, 0.040))


def crown(k, r, s):
    """Zackenkrone: zwei Reife, dazwischen Ovale, darauf hohe und kleine Zacken."""
    k.joint('krone', 'helm', (0, 0, 0.060 * s))
    low, high = 0.0, 0.130 * s
    for z, q in ((low, 1.06), (high * 0.5, 0.0), (high, 1.20)):
        if q:
            k.ring('krone', 'kante', (0, 0, z), r * q, 0.012 * s, line='krone_r')
    n = 8
    for i in range(n):
        a = 2 * math.pi * i / n
        c, d = math.cos(a), math.sin(a)
        void.rod(k, 'krone', 'platte', (r * 1.06 * c, r * 1.06 * d, low - 0.035 * s), (r * 1.22 * c, r * 1.22 * d, high + 0.02 * s), 0.018 * s, 0.014 * s, line='krone_s')
        long = (0.38 if i == 0 else 0.29 if i % 2 == 0 else 0.23) * s
        root, tip = np.array([r * 1.20 * c, r * 1.20 * d, high]), np.array([r * 1.52 * c, r * 1.52 * d, high + long])
        void.rod(k, 'krone', 'platte', tuple(root - [0, 0, 0.02 * s]), tuple(tip), 0.022 * s, 0.001, line='krone_z', verts=6)
        mid = root + (tip - root) * 0.36
        t = np.array([-d, c, 0])
        for v in (-1, 1):  # Dornen am Zacken
            void.rod(k, 'krone', 'kante', tuple(mid), tuple(mid + t * v * 0.040 * s + [0, 0, 0.022 * s]), 0.010 * s, 0.001, line='krone_z')
        b = 2 * math.pi * (i + 0.5) / n
        e, g = math.cos(b), math.sin(b)
        void.rod(k, 'krone', 'kante', (r * 1.20 * e, r * 1.20 * g, high), (r * 1.26 * e, r * 1.26 * g, high + 0.090 * s), 0.013 * s, 0.001, line='krone_z')
        oval = [(r * (1.13 + 0.07 * math.sin(q)) * math.cos(b + 0.20 * math.cos(q)), r * (1.13 + 0.07 * math.sin(q)) * math.sin(b + 0.20 * math.cos(q)), high * (0.5 + 0.36 * math.sin(q))) for q in np.linspace(0, 2 * math.pi, 13)]
        ash.wulst(k, 'krone', 'kante', oval, 0.0070 * s, line='krone_o')
    for z in (0.018, 0.100, 0.215):  # Rauten vorn in der Mitte
        k.ball('krone', 'licht', (r * (1.14 + 0.5 * z) + 0.012 * s, 0, z * s), 0.017 * s, scale=(0.5, 0.7, 1.7), line='licht_r')


def helmet(k, h, s, e):
    k.joint('helm', 'head', (e[0] - 0.078 * s, 0, e[2]))
    r = 0.138 * s
    ash.plate(k, 'helm', 'platte', [(-0.150 * s, r * 0.94, r * 0.90), (-0.04 * s, r, r * 0.97), (0.055 * s, r * 1.02, r)], arc=(58, 302), line='helm_b', trim='kante', trim_rows=(0,), trim_r=0.007 * s)
    k.ball('helm', 'platte', (0, 0, 0.052 * s), r * 1.02, scale=(1.02, 0.99, 0.86), line='helm_k')
    ash.plate(k, 'helm', 'platte', [(0.030 * s, r * 1.07, r * 1.05), (0.085 * s, r * 1.06, r * 1.04)], line='stirnreif', beak=0.10, trim='kante', trim_r=0.006 * s)
    for y in (-1, 1):
        feather(k, 'helm', 'platte', (r * 0.60, y * r * 0.92, 0.045 * s), (r * 0.92, y * r * 0.58, -0.235 * s), 0.046 * s, (0.70, y * 0.74, 0), 0.012 * s, line='wange%d' % y)
        void.rod(k, 'helm', 'kante', (r * 0.92, y * r * 0.66, 0.020 * s), (r * 1.04, y * r * 0.44, -0.220 * s), 0.0080 * s, 0.003, line='wangenrand%d' % y)
    feather(k, 'helm', 'kante', (r * 1.10, 0, 0.085 * s), (r * 1.10, 0, -0.012 * s), 0.024 * s, line='nase')
    # Licht statt Augen, bricht in langen Strahlen hervor
    for y in (-1, 1):
        k.ball('helm', 'licht', (r * 0.80, y * 0.036 * s, 0.004 * s), 0.030 * s, scale=(0.9, 1.4, 0.75), line='licht_a')
    k.joint('glanz', 'helm', (r * 1.02, 0, 0.004 * s))
    for a, long in ((0, 0.46), (180, 0.46), (32, 0.27), (148, 0.27), (-28, 0.30), (-152, 0.30), (62, 0.18), (118, 0.18), (-60, 0.20), (-120, 0.20)):
        q = math.radians(a)
        void.rod(k, 'glanz', 'licht', (0, 0.03 * s * math.cos(q), 0.02 * s * math.sin(q)), (0.04 * s, long * s * math.cos(q), long * s * math.sin(q)), 0.0085 * s, 0.0008, line='strahl', verts=6)
    gear.glow_lamp(k, 'helm', (0.24 * s, -0.05, 0.0), '#ffe2a0', 6.0)


def rings(front, k, at, r):
    """Eingravierte Kreise mit Zeichen."""
    q = np.linspace(0, 2 * math.pi, 21)
    front.line(k, 'gravur', 'kante', np.stack([at[0] + r * np.cos(q), at[1] + r * np.sin(q)], 1), 0.0042, tip=1.0, steps=30)
    front.line(k, 'gravur', 'kante', [(at[0] - r * 0.5, at[1] - r * 0.5), (at[0] + r * 0.5, at[1] + r * 0.5)], 0.0038, tip=1.0)
    front.line(k, 'gravur', 'kante', [(at[0], at[1] - r * 0.6), (at[0], at[1] + r * 0.6)], 0.0038, tip=1.0)


def pauldron(k, side, y, s, big):
    """Linke Schulter gross und hochgezogen, rechte schmaler."""
    q = 1.32 if big else 1.0
    at, tilt = (0, y * 0.036 * s * q, 0.006 * s), (y * -16, 0, 0)
    k.ball('arm_' + side, 'platte', (0, y * 0.034 * s * q, 0.052 * s), 0.146 * s * q, scale=(1.05, 1, 0.80), rot=tilt, line='schulter' + side)
    ash.plate(k, 'arm_' + side, 'platte', [(-0.075 * s, 0.186 * s * q, 0.180 * s * q), (0.030 * s, 0.156 * s * q, 0.150 * s * q)], loc=at, rot=tilt, line='rand' + side, trim='kante', trim_rows=(0, 1), trim_r=0.010)
    for i in range(4 if big else 3):
        r = (0.146 - 0.010 * i) * s * (1.12 if big else 0.92)
        ash.plate(k, 'arm_' + side, 'platte', [((-0.150 - 0.058 * i) * s, r, r), ((-0.080 - 0.058 * i) * s, r * 0.88, r * 0.88)], line='oberarm%d%s' % (i, side), trim='kante', trim_rows=(0,), trim_r=0.007)
    if big:  # hoher Kragen am Hals und Spitze nach aussen
        ash.plate(k, 'arm_' + side, 'platte', [(0.05 * s, 0.150 * s, 0.150 * s), (0.160 * s, 0.158 * s, 0.158 * s), (0.235 * s, 0.150 * s, 0.150 * s)], arc=(-150, -20), loc=(0, y * 0.03 * s, 0), line='brechrand', trim='kante', trim_r=0.009)
        feather(k, 'arm_' + side, 'kante', (0, y * 0.17 * s, 0.02 * s), (-0.02, y * 0.36 * s, 0.06 * s), 0.040 * s, (0, 0, 1), line='sporn')
    else:
        feather(k, 'arm_' + side, 'kante', (0, y * 0.13 * s, 0.03 * s), (-0.03, y * 0.25 * s, 0.10 * s), 0.028 * s, (0, 0, 1), line='sporn_r')
    r = 0.148 * s * q
    for a, b in ((-62, 24), (-8, 30), (-34, -4), (34, 4)):  # Kreise auf der Kuppel
        a, b = math.radians(a), math.radians(b)
        c = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)])
        u = np.cross(c, [0, 0, 1.0])
        u /= np.linalg.norm(u)
        v = np.cross(c, u)
        pts = [c + 0.23 * (u * math.cos(t) + v * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 13)]
        k.joint('gravur', 'arm_' + side, (0, y * 0.034 * s * q, 0.052 * s))
        k.rot('gravur', 0, roll=tilt[0])
        ash.wulst(k, 'gravur', 'kante', [tuple(p / np.linalg.norm(p) * [1.07 * r, 1.02 * r, 0.82 * r]) for p in pts], 0.0042 * s, line='gravur')


def spear(k):
    """Langes Blatt mit Hohlkehle, Widerhaken, zwei breite Baender mit Runen."""
    servant.lance(k, long=2.10, blade=0.46, wide=0.078, bands=1.6, low=1.05)
    top = 2.10 - 1.05 - 0.46
    for y in (-1, 1):
        ash.wulst(k, 'speer', 'platte', [(y * 0.012, 0, top + 0.02), (y * 0.020, 0, top + 0.20), (0, 0, top + 0.38)], 0.0080, line='kehle')
        t = np.linspace(0, 1, 26)
        a = 2 * math.pi * 1.6 * t + (0 if y > 0 else math.pi)
        r = 0.058 * np.sin(math.pi * np.clip(t, 0.05, 0.95)) + 0.014
        for d in (-0.012, 0.0, 0.012):
            ash.wulst(k, 'speer', 'klinge', np.stack([r * np.cos(a), r * np.sin(a), top - 0.52 + 0.54 * t + d], 1), 0.0085, line='band_b%d' % y)


def broken(k, h, s, e, st):
    """Ohne Helm: altes Gesicht, schuetteres graues Haar, Scherben der Krone im Kragen und am Boden."""
    b = h.body
    person.gaze(k, h, 'schwarz', 1.0)
    gear.tint(person.crop(k, 'haar', b, b.roots(b.scalp, 0.0105), 0.15, 0.0062, 0.8, 0.5), 2)
    gear.tint(hero.hair(k, 'nacken', 'haar', b, st, clan._nape(b), 0.22, r=0.0070, back=0.10, down=1.0, wave=0.012, curl=0.010, seed=9), 3)
    for y in (-1, 1):  # Schwarzes Wasser aus den Augen
        for dy, long in ((0.026, 0.13), (0.040, 0.08)):
            pts = [(e[0] + (0.018 - 0.06 * t) * s, y * (dy + 0.010 * t) * s, e[2] - (0.010 + long * t) * s) for t in np.linspace(0, 1, 6)]
            ash.wulst(k, 'head', 'schleim', pts, 0.0042 * s, line='tropf_a')
    rng = np.random.default_rng(5)
    for a, long, lean in ((60, 0.18, 0.5), (118, 0.20, 0.30), (170, 0.22, 0.20), (222, 0.18, 0.25), (-62, 0.13, 0.6)):  # Reste des Helms ragen aus der Halsberge
        q = math.radians(a)
        c, d = math.cos(q), math.sin(q)
        feather(k, 'neck', 'platte', (0.128 * s * c, 0.138 * s * d, 0.0), (0.128 * s * c * (1 + lean), 0.138 * s * d * (1 + lean), long * s), 0.050 * s, (c, d, 0), 0.010 * s, line='scherbe%d' % a)
    for i in range(9):  # Scherben und Zacken am Boden
        a = rng.uniform(-1.9, 0.9)
        r = rng.uniform(0.42, 0.78)
        x, y = r * math.cos(a) + 0.05, r * math.sin(a)
        w = rng.uniform(0, 6.28)
        long = rng.uniform(0.10, 0.24)
        feather(k, 'root', 'kante' if i % 3 == 0 else 'platte', (x, y, 0.018), (x + long * math.cos(w), y + long * math.sin(w), 0.030), rng.uniform(0.020, 0.038), (0, 0, 1), 0.008, line='scherbe_b%d' % i)


def black_water(k, h, s):
    """Aus Hals, Schultern, Guertel und Armschienen rinnt es, unten eine Lache."""
    from body import Flesh
    k.joint('lache', 'root', (0, 0, 0))
    f = Flesh(k, 'schleim', 'schleim', voxel=0.012, smooth=6)
    rng = np.random.default_rng(7)
    f.blob('lache', (0.02, 0, 0.012), (0.44, 0.42, 0.028))
    for i in range(13):
        a = 2 * math.pi * i / 13 + rng.uniform(-0.2, 0.2)
        r = rng.uniform(0.34, 0.52)
        f.blob('lache', (0.02 + r * math.cos(a), r * math.sin(a), 0.010), (rng.uniform(0.07, 0.16), rng.uniform(0.07, 0.16), 0.026))
    drip = lambda joint, pts, r: ash.wulst(k, joint, 'schleim', pts, r, line='tropf_%s' % joint)
    for a, long in ((-58, 0.30), (-36, 0.44), (-14, 0.24), (6, 0.38), (24, 0.28), (46, 0.40), (-80, 0.34)):  # ueber den Brustpanzer
        q = math.radians(a)
        c, d = math.cos(q), math.sin(q)
        top = 0.245
        drip('chest', [((0.150 + 0.110 * min(1.0, t * 2.2)) * s * c, (0.160 + 0.080 * min(1.0, t * 2.2)) * s * d, (top - long * t) * s) for t in np.linspace(0, 1, 7)], rng.uniform(0.008, 0.014) * s)
    for side, y in (('l', 1), ('r', -1)):
        for a, z, long in ((-70, -0.06, 0.30), (-30, -0.05, 0.22), (10, -0.06, 0.34), (-110, -0.05, 0.20)):
            q = math.radians(a)
            r = (0.200 if side == 'l' else 0.165) * s
            void.rod(k, 'arm_' + side, 'schleim', (r * math.cos(q), y * 0.03 + r * math.sin(q), z * s), (r * 0.92 * math.cos(q), y * 0.03 + r * 0.92 * math.sin(q), (z - long) * s), 0.0150 * s, 0.0050 * s, line='tropf_arm' + side, verts=8)
    for a, long in ((-75, 0.44), (-48, 0.60), (-20, 0.38), (12, 0.56), (38, 0.42), (66, 0.52)):
        q = math.radians(a)
        void.rod(k, 'hips', 'schleim', (0.232 * s * math.cos(q), 0.250 * s * math.sin(q), 0.0), (0.262 * s * math.cos(q), 0.280 * s * math.sin(q), -long * s), 0.0165 * s, 0.0055 * s, line='tropf_h', verts=8)


def build(k, variant):
    fallen = variant == 'gebrochen'
    h = person.make(k, size=1.12, skin='#b99683' if fallen else '#c79f86', shade='#5b4440', light='#dfc7b8')
    surface.studio(k, key=4.8, sky='#a6abb6')
    dull = fallen
    surface.steel(k, 'platte', '#7d6a48' if not dull else '#5f5442', '#241a10', '#e0cb98' if not dull else '#a99d85', dents=0.35, scale=7, amount=0.75)
    surface.steel(k, 'kante', '#b8995c' if not dull else '#83745a', '#46310f', '#fff0c0' if not dull else '#cabd9f', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#c3c1ba', '#55503f', '#ffffff', dents=0.12, amount=0.3)
    surface.steel(k, 'schaft', '#6b5636', '#2b1e0f', '#c4a76e', dents=0.2, amount=0.5)
    surface.mail(k, 'kette')
    surface.cloth(k, 'umhang', '#2d2627', '#0c090a', '#5a4e4d', second='#6b5a3a', soil=0.3, worn=0.8)
    surface.locks(k, 'haar', '#8f8a84', '#3d3936', '#d8d3cb')
    k.soft('schleim', '#0b0b10', '#030305', light='#2a2a36', rough=0.10, spec=1.0, bump=(9, 0.3))
    k.soft('schwarz', '#030304', '#000000', light='#14141c', rough=0.05, spec=1.0)
    k.soft('auge', '#8c8478', '#2a2520')
    if fallen:  # das Licht ist aus, auch am Speer
        k.soft('licht', '#17151a', '#060507', light='#3a3640', rough=0.2, spec=0.8)
    else:
        k.glow('licht', '#fff0b8', 3.0)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='schwarz' if fallen else 'auge')
    e = clan.eye_at(h)
    gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0062), 0.115 if fallen else 0.075, r=0.0050, back=-0.18, down=1.0, wave=0.007), 6)
    if fallen:
        broken(k, h, s, e, st)
    else:
        helmet(k, h, s, e)
        crown(k, 0.138 * s, s)
    person.coat(k, h, 'kette', 'kette', None)
    gear.boots(k, h, 'platte', 'kante', top=0.40)
    person.hands(k, h, 'platte')
    person.cuirass(k, h, 'brust', 'platte', hips + 0.08 * s, neck - 0.015)
    ash.plate(k, 'neck', 'kette', [(0.085 * s, 0.098 * s, 0.096 * s), (0.010, 0.106 * s, 0.112 * s), (-0.045 * s, 0.150 * s, 0.176 * s)], loc=(0.008, 0, 0), line='halskette')
    ash.plate(k, 'neck', 'platte', [(0.030 * s, 0.132 * s, 0.140 * s), (-0.045 * s, 0.168 * s, 0.196 * s)], loc=(0.012, 0, 0), arc=(-64, 64), line='halsberge', trim='kante', trim_r=0.009, beak=0.10)
    front, t = gear.Front(h, 0.048), np.linspace(0, 1, 9)
    for y in (-1, 1):  # gestufte Spitzen wie im Gemaelde
        for low, up in ((-0.24, 0.13), (-0.37, 0.12), (-0.47, 0.10)):
            front.line(k, 'borte', 'kante', np.stack([y * 0.19 * s * t, neck + (low + up * t ** 1.4) * s], 1), 0.0100, tip=1.0)
        front.vine(k, 'kante', (y * 0.080 * s, neck - 0.285 * s), 0.060 * s, y)
        rings(front, k, (y * 0.115 * s, neck - 0.125 * s), 0.036 * s)
        rings(front, k, (y * 0.135 * s, neck - 0.355 * s), 0.028 * s)
    front.line(k, 'grat', 'kante', [(0, neck - 0.10 * s), (0, hips + 0.12 * s)], 0.011, tip=0.8)
    front.runes(k, 'licht' if not fallen else 'kante', [(-0.060 * s, neck - 0.180 * s), (0.060 * s, neck - 0.180 * s)], size=0.040 * s, r=0.0050)
    for i in range(3):
        ash.plate(k, 'hips', 'platte', [((0.045 - 0.075 * i) * s, (0.204 + 0.016 * i) * s, (0.224 + 0.016 * i) * s), ((0.135 - 0.075 * i) * s, (0.182 + 0.016 * i) * s, (0.202 + 0.016 * i) * s)], loc=(0.005, 0, 0), line='schoss%d' % i, trim='kante', trim_rows=(0,), trim_r=0.008)
    ash.drape(k, 'kettenrock', 'kette', ash.around(k, 'hips', 0.196 * s, 0.216 * s, 0.03, 0.0, arc=(-179, 179)), 0.40 * s, st, rows=16, cols=70, rag=0.10, sway=0.014, out=0.03, seed=2)
    ash.drape(k, 'rock', 'umhang', ash.around(k, 'hips', 0.212 * s, 0.232 * s, 0.05, 0.0, arc=(18, 342)), 0.86 * s, st, rows=50, cols=110, rag=0.55, sway=0.05, tone=ash.folds(15, 0.98), out=0.05, seed=4, holes=0.012)
    ash.drape(k, 'umhang', 'umhang', ash.around(k, 'chest', 0.195 * s, 0.260 * s, 0.26, -0.02, arc=(88, 272)), 1.26 * s, st, rows=54, cols=80, rag=0.50, sway=0.08, tone=ash.folds(11, 0.98), out=-0.22, seed=8, holes=0.012)
    front.off = 0.066  # Stoffbahn schraeg ueber die Brust
    front.line(k, 'tuchbahn', 'umhang', [(0.165 * s, neck - 0.04 * s), (0.120 * s, neck - 0.28 * s), (0.0, hips + 0.16 * s), (-0.13 * s, hips + 0.06 * s)], 0.040, flat=0.30, tip=0.9, steps=50)
    for side, y in (('l', 1), ('r', -1)):
        pauldron(k, side, y, s, side == 'l')
        k.ball('fore_' + side, 'platte', (-0.02, 0, 0.0), 0.080 * s, line='ellbogen' + side)
        ash.plate(k, 'fore_' + side, 'platte', [(-0.030 * s, 0.096 * s, 0.092 * s), (-0.10 * s, 0.080 * s, 0.078 * s), (-0.235 * s, 0.060 * s, 0.058 * s)], line='schiene' + side, trim='kante', trim_r=0.008)
        k.ball('shin_' + side, 'kante', (0.050 * s, 0, 0.02), 0.066 * s, scale=(0.7, 1, 1.1), line='knie' + side)
        ash.plate(k, 'shin_' + side, 'platte', [(0.0, 0.094 * s, 0.090 * s), (-0.12 * s, 0.094 * s, 0.088 * s), (-0.35 * s, 0.066 * s, 0.064 * s)], line='beinschiene' + side, trim='kante', trim_r=0.008, beak=0.12)
    spear(k)
    if fallen:  # stuetzt sich auf den Speer
        black_water(k, h, s)
        k.joints['speer'].location = (0.34, -0.40, 1.08)
        k.rot('speer', -4, roll=6)
        h.pose(P(person.STAND, tilt=6, waist=6, chest=5, twist=-6, neck=-8, head=-16, turn=4, z=-0.09, fr=(-0.16, 0, 0), fl=(0.18, 0, 0)))
        grasp.hold(h, 'r', 'speer', 0.12, elbow=(-0.5, -0.8, -0.2))
        grasp.turn(h, 'l', (0.30, 0.44, 0.92), (0.45, -0.05, -0.85), (0.1, -0.95, 0.0), elbow=(-0.6, 0.8, 0.0))
        return
    k.joints['speer'].location = (0.22, -0.60, 1.14)
    k.rot('speer', 2, roll=5)
    h.pose(P(person.STAND, tilt=0, waist=0, chest=-2, twist=-6, neck=0, head=-4, turn=4, z=-0.04, fr=(-0.14, 0, 0), fl=(0.18, 0, 0)))
    grasp.hold(h, 'r', 'speer', 0.06, elbow=(-0.6, -0.8, -0.1))
    grasp.turn(h, 'l', (0.40, 0.52, 1.12), (0.80, 0.05, -0.30), (0.05, -0.60, -0.75), elbow=(-0.4, 0.9, -0.1))
