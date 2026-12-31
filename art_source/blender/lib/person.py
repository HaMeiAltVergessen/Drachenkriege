"""Menschen fuer das Spielfeld: hero.Living mit etwas groesserem Kopf (bei 90 Punkten Hoehe lesbar), Haltung aus husk.Husk.
Masse der Figur: size 1.0 = 1,92 m. Farben der Fraktionen aus ARTBOOK.md 1.3."""
import math

import numpy as np

import ash
import corpse
import hero
import husk
import void
from body import Strands
from husk import P  # noqa: F401
from skin import BONE, unit

HEAD = 1.16
STAND = dict(x=0.0, z=-0.05, tilt=1.0, waist=2.0, chest=2.0, twist=-6.0, neck=2.0, head=-2.0, turn=6.0, er=(-0.8, -0.5, 0.0), el=(-0.6, 0.8, 0.0),
             fr=(-0.17, 0.0, 0.0), fl=(0.19, 0.0, 0.0), hand=0.0)


class Person(hero.Living):
    def shape(self):
        super().shape()
        at, w = self.bone['head'][0].copy(), corpse.ramp(self.of['head'], 0.25, 0.85)[:, None]
        self.v = self.v + (self.v - at) * (HEAD - 1) * w
        for n in ('eye_l', 'eye_r'):
            self.bone[n] = at + (self.bone[n] - at) * HEAD


class Woman(Person):
    """Schmalere Schultern und Taille, duennere Glieder, kein Bart."""
    LIMBS = dict(arm=0.70, fore=0.74, thigh=0.88, shin=0.84)

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.hairy = np.where(self.beard > 0.5, 0.0, self.hairy)
        self.paint[:, 2] = self.hairy
        self.beard = np.zeros(len(self.v))

    def shape(self):
        super().shape()
        w, b = self.of, self.bone
        for s, y in (('l', 1), ('r', -1)):
            for j, thick in self.LIMBS.items():
                a, e = b[BONE[j] + '_' + s][0], b[BONE[dict(arm='fore', fore='hand', thigh='shin', shin='foot')[j]] + '_' + s][0]
                d = unit(e - a)
                axis = a + ((self.v - a) @ d)[:, None] * d
                self.v = self.v + (axis - self.v) * (1 - thick) * w[j + '_' + s][:, None]
            arm = sum(w[j + s] for j in ('arm_', 'fore_', 'hand_'))
            self.v[:, 1] -= y * 0.045 * arm
            for n in b:
                if n.endswith('_' + s) and n[:-2].split('_')[0] in ('upperarm', 'lowerarm', 'hand', 'grip', 'thumb', 'index', 'middle', 'ring', 'pinky'):
                    b[n] = b[n] - [0, y * 0.045, 0]
        slim = 1 - 0.16 * w['chest'] - 0.20 * w['waist'] - 0.22 * w['neck']
        self.v[:, 1] *= slim
        self.v[:, 0] *= 1 - 0.10 * w['chest'] - 0.14 * w['waist']


class Giant(Person):
    """Baer von einem Menschen: breite Schultern, dicker Leib, schwere Glieder."""
    LIMBS = dict(arm=1.26, fore=1.24, thigh=1.28, shin=1.22)
    WIDE = 0.055

    def shape(self):
        super().shape()
        w, b = self.of, self.bone
        for s, y in (('l', 1), ('r', -1)):
            for j, thick in self.LIMBS.items():
                a, e = b[BONE[j] + '_' + s][0], b[BONE[dict(arm='fore', fore='hand', thigh='shin', shin='foot')[j]] + '_' + s][0]
                d = unit(e - a)
                axis = a + ((self.v - a) @ d)[:, None] * d
                self.v = self.v + (axis - self.v) * (1 - thick) * w[j + '_' + s][:, None]
            self.v[:, 1] += y * self.WIDE * sum(w[j + s] for j in ('arm_', 'fore_', 'hand_'))
            for n in b:
                if n.endswith('_' + s) and n[:-2].split('_')[0] in ('upperarm', 'lowerarm', 'hand', 'grip', 'thumb', 'index', 'middle', 'ring', 'pinky'):
                    b[n] = b[n] + [0, y * self.WIDE, 0]
        self.v[:, 1] *= 1 + 0.18 * w['chest'] + 0.30 * w['waist'] + 0.12 * w['hips'] + 0.22 * w['neck']
        self.v[:, 0] *= 1 + 0.13 * w['chest'] + 0.38 * w['waist'] + 0.12 * w['hips']


def make(k, size=1.0, model='murum_body', skin='#a8745a', shade='#4a2820', light='#d8a886', kind=Person):
    """Licht, Haut und Koerper; -> Husk (h.body, h.state, h.pose)."""
    hero.light(k)
    hero.skin(k, skin, shade, light, dead=skin)
    h = husk.Husk(k, make=kind, size=size, model=model)
    h.body.tone = h.body.skin_tone(0.0)
    return h


def face(k, h, iris='pupille', keep=None):
    """Sichtbare Haut: Kopf und Hals, dazu die Maske `keep` (Haende, Arme)."""
    b = h.body
    show = b.of['head'] + b.of['neck'] > 0.4
    b.hide(k, 'haut', 'haut', show if keep is None else show | keep)
    hero.eyes(k, b, iris=iris, blind=None)


def hair(k, h, mat, long=0.06, r=0.012, gap=0.017, back=0.35, down=0.7, beard=0.0, **kw):
    """Haar vom Ansatz des Koerpers; beard = Laenge des Barts (0 = keiner)."""
    b = h.body
    crop(k, mat, b, b.roots(b.scalp, gap), long, r, back, down)
    if beard:
        hero.hair(k, 'bart', mat, b, h.state, b.roots(b.beard > 0.5, gap * 0.8), beard, r=r * 0.8, back=-0.25, down=1.0, wave=0.006)


def crop(k, mat, b, roots, long, r, back, down, seed=3, links=6):
    """Anliegendes Haar: Straehnen folgen der Kopfform nach hinten und unten."""
    rng = np.random.default_rng(seed)
    n = b.n[b.near(roots, 1)[0][:, 0]]
    way = np.array([-back, 0, -down]) + rng.normal(0, 0.22, roots.shape)
    way = unit(way - n * (way * n).sum(1, keepdims=True))
    long = long * rng.uniform(0.7, 1.2, len(roots))
    t = np.linspace(0, 1, links)[None, :, None]
    pts = roots[:, None] + way[:, None] * t * long[:, None, None] + n[:, None] * (r * 0.9 + 0.35 * r * np.sin(math.pi * t)) - n[:, None] * (t * long[:, None, None]) ** 2 * 4.0
    move = b.with_joint('head', pts.reshape(-1, 3))
    return Strands(k, 'haar', mat, lambda: move().reshape(pts.shape), r, flat=0.55, tip=0.25, taper=1.6, outward=lambda: np.broadcast_to(n[:, None], pts.shape))


def coat(k, h, mat, legs, boots, neck=0.0, sleeves=True, cut=None):
    """Enge Kleidung am Koerper: Oberteil mit Aermeln ('kurz' = bis zum Ellbogen), Hose, Stiefel; cut = Maske, die frei bleibt; boots None = gear.boots."""
    b, w = h.body, h.body.of
    x, y, z = b.v.T
    fold = np.sin(z * 55 + 2.5 * np.sin(x * 21) + 2 * np.sin(y * 17))
    f = np.stack([0.45 * corpse.ramp(-fold, 0.3, 0.95), 0.35 * corpse.ramp(fold, 0.3, 0.95), 0 * z], 1)
    top = w['chest'] + w['waist'] + w['hips']
    if sleeves:
        top = top + sum(w[j + s] for j in (('arm_',) if sleeves == 'kurz' else ('arm_', 'fore_')) for s in 'lr')
    ash.garment(k, 'wams', mat, b, (top > 0.5) & (z < b.head_of('neck')[2] + 0.03 + neck) & (True if cut is None else ~cut), f, rounds=14, push=0.022)
    leg = sum(w[j + s] for j in ('thigh_', 'shin_') for s in 'lr') + w['hips']
    ash.garment(k, 'hose', legs, b, leg > 0.5, f, rounds=14, push=0.014)
    knee = b.head_of('shin_l')[2]
    if boots:
        ash.garment(k, 'stiefel', boots, b, (sum(w[j + s] for j in ('shin_', 'foot_', 'toe_') for s in 'lr') > 0.5) & (z < knee * 0.86), 0 * f, rounds=12, push=0.028)


def hands(k, h, mat):
    b = h.body
    ash.garment(k, 'handschuh', mat, b, b.of['hand_l'] + b.of['hand_r'] > 0.45, None, rounds=4, push=0.010)


def gaze(k, h, mat, size=0.46):
    """Leuchtende Augen; auf dem Feld nur wenige Bildpunkte, darum groesser als eine Iris."""
    b = h.body
    for s in 'lr':
        eye = b.bone['eye_' + s]
        r = np.abs(eye[1] - eye[0]).max()
        k.ball('head', mat, eye[0] - b.head_of('head') + [r, 0, 0], r * size, scale=(0.6, 1.25, 0.8), line='glut' + s)


def locks(k, h, mat, long, brow=0.13, side=0.075, back=-0.05, curl=0.018):
    """Lange Straehnen an den Seiten, dazu wenige in der Stirn (brow = 0: keine)."""
    b = h.body
    roots, head = b.roots(b.scalp, 0.022), b.head_of('head')
    hero.hair(k, 'locken', mat, b, h.state, roots[(roots[:, 0] > head[0] - 0.02) & (np.abs(roots[:, 1]) > side)], long, r=0.013, back=back, down=1.0, wave=0.014, curl=curl)
    if brow:
        front = roots[(roots[:, 0] > head[0] + 0.06) & (np.abs(roots[:, 1]) < side)]
        hero.hair(k, 'stirn', mat, b, h.state, front[::7], brow, r=0.008, back=-0.10, down=0.9, wave=0.010, curl=0.012)


def mane(k, h, mat, long, back=0.10):
    """Offenes Haar vom Hinterkopf in den Nacken."""
    b = h.body
    roots = b.roots(b.scalp, 0.020)
    hero.hair(k, 'maehne', mat, b, h.state, roots[roots[:, 0] < b.head_of('head')[0]], long, r=0.015, back=back, down=1.0, wave=0.012, curl=0.010)


def bolt(k, joint, pts, r=0.008, mat='blitz'):
    """Blitz: Zickzack durch pts, laeuft an beiden Enden spitz zu."""
    n = len(pts) - 1
    wide = [r * (0.3 + 0.7 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    for i in range(n):
        void.rod(k, joint, mat, pts[i], pts[i + 1], wide[i], wide[i + 1], line='blitz')


def arc(k, joint, a, b, rng, r=0.008, mat='blitz', steps=6, wild=0.05):
    """Blitz von a nach b mit zufaelligen Knicken."""
    a, b = np.array(a, float), np.array(b, float)
    pts = [a + (b - a) * i / steps + (rng.normal(0, wild, 3) if 0 < i < steps else 0) for i in range(steps + 1)]
    bolt(k, joint, [tuple(p) for p in pts], r, mat)


# Runen als Striche im Einheitsfeld: (rechts, oben) von -0.5 bis 0.5
RUNES = [[[(0, -.5), (0, .5)], [(-.3, .5), (0, .2), (.3, .5)]],
         [[(-.3, -.5), (.3, .5)], [(-.3, .5), (.3, -.5)]],
         [[(0, .5), (.3, .15), (0, -.2), (-.3, .15), (0, .5)], [(0, -.2), (-.25, -.5)], [(0, -.2), (.25, -.5)]],
         [[(0, -.5), (0, .5), (.3, .25), (0, 0)]],
         [[(-.3, -.5), (-.3, .5), (.3, -.5), (.3, .5)]],
         [[(-.2, .5), (.2, .2), (-.2, -.1), (.2, -.5)]]]


def on_skin(k, h, name, mat, y, z, r, off=0.004):
    """Linie auf der Vorderseite des Rumpfs: y, z in Ruhehaltung, off = Abstand zur Haut (Kleidung etwa 0.03)."""
    b = h.body
    own = np.where((b.n[:, 0] > 0.1) & (b.of['chest'] + b.of['waist'] + b.of['hips'] > 0.5))[0]
    near = own[((b.v[own][None, :, 1] - y[:, None]) ** 2 + (b.v[own][None, :, 2] - z[:, None]) ** 2).argmin(1)]
    p = np.stack([b.v[near][:, 0] + off, y, z], 1)
    w = b.weights(p)
    Strands(k, name, mat, lambda: b.deform(p, w).reshape(1, -1, 3), r, tip=0.6)


def runes(k, h, mat, spots, size=0.07, r=0.0055, off=0.004):
    """Runen auf der Brust: spots = (y, z) in Ruhehaltung."""
    for i, (y0, z0) in enumerate(spots):
        for j, line in enumerate(RUNES[i % len(RUNES)]):
            u = np.linspace(0, len(line) - 1, 10 * (len(line) - 1) + 1)
            q = np.array(line)
            on_skin(k, h, 'rune', mat, np.interp(u, range(len(line)), q[:, 0]) * size + y0, np.interp(u, range(len(line)), q[:, 1]) * size + z0, r, off)


def cuirass(k, h, name, mat, low, high, push=0.036, side=0, wide=9.0):
    """Harnisch oder Waffenrock, der dem Rumpf folgt: von low bis high (z in Ruhehaltung); side = nur linke (1) oder rechte (-1) Haelfte, wide = halbe Breite."""
    b = h.body
    y, z = b.v[:, 1], b.v[:, 2]
    keep = (b.of['chest'] + b.of['waist'] + b.of['hips'] > 0.55) & (z > low) & (z < high) & (np.abs(y) < wide)
    if side:
        keep &= (y * side > -0.004) & (b.v[:, 0] > 0.02)
    ash.garment(k, name, mat, b, keep, None, rounds=22, push=push)


def shoes(k, mat, size=1.0):
    """Geschlossene Schuhe, sonst zeichnen sich die Zehen ab."""
    for s in 'lr':
        k.ball('foot_' + s, mat, (0.080 * size, 0, -0.026 * size), 0.114 * size, scale=(1.45, 0.68, 0.62), line='schuh' + s)


def glyphs(k, joint, mat, center, radii, spots, r=0.006, size=26):
    """Runen auf einem Ellipsoid (Unterarm, Schulterplatte): spots = (Winkel, Hoehe) in Grad."""
    for i, (a, e) in enumerate(spots):
        for line in RUNES[(i * 2 + 1) % len(RUNES)]:
            void.crack(k, joint, center, radii, [(a + x * size, e + z * size * 1.5) for x, z in line], r=r, mat=mat)


def sword(k, joint, blade, metal, grip, long=0.95, wide=0.034, hilt=0.18, guard=0.12, notch=0.0, thick=0.016, waist=0.0):
    """Schwert im Gelenk: Klinge nach +z, Griff nach -z, Parierstange bei 0.05; waist = Einzug am Ansatz (0..1)."""
    q = np.linspace(0.05, long, 22)
    half = np.interp(q, [0.05, 0.12, 0.20, 0.26, long * 0.82, long], [wide * 0.95, wide * (1 + 0.2 * waist), wide * (1 - 0.35 * waist), wide, wide * 0.86, 0.002])
    ash.blade(k, joint, blade, np.stack([0 * q, q], 1), np.stack([half, half], 1), thick=thick, notch=notch)
    for s in (-1, 1):
        void.rod(k, joint, metal, (0, 0, 0.045), (s * guard, 0, 0.045 - 0.10 * guard), 0.021, 0.013, line='parier%d' % s)
    k.cyl(joint, grip, (0, 0, 0.03 - hilt / 2), 0.019, hilt, line='heft')
    k.ball(joint, metal, (0, 0, 0.02 - hilt), 0.033, scale=(1, 1, 1.2), line='knauf')


def hold(k, joint, at, angle, right=0.045, left=None):
    """Stellt das Schwertgelenk; -> Handziele (rechts, links) auf dem Griff."""
    k.joints[joint].location = tuple(at)
    k.rot(joint, angle)
    at, a = np.array(at, float), math.radians(angle)
    u = np.array([math.sin(a), 0, math.cos(a)])
    return tuple(at - right * u), None if left is None else tuple(at - left * u + [0, 0.02, 0])


def limb_runes(k, h, joint, mat, heights, count=4, size=0.05, r=0.0055):
    """Runen rund um ein nacktes Glied, damit aus jeder Haltung welche zu sehen sind; heights = Hoehen laengs der Achse (0 = Gelenk, negativ = zur Hand)."""
    b = h.body
    for i, z0 in enumerate(heights):
        for c in range(count):
            for line in RUNES[(i * 2 + c) % len(RUNES)]:
                u, q = np.linspace(0, len(line) - 1, 8 * (len(line) - 1) + 1), np.array(line)
                turn = 2 * math.pi * (c + 0.5 * (i % 2)) / count
                start, way, dist = b.around(joint, np.interp(u, range(len(line)), q[:, 1]) * size * 1.3 + z0, np.interp(u, range(len(line)), q[:, 0]) * size / 0.055 + turn, b.tree(joint), 0.05, 0.15)
                p = start + way * (dist + 0.003)[..., None]
                w = b.weights(p)
                Strands(k, 'rune', mat, lambda p=p, w=w: b.deform(p, w).reshape(1, -1, 3), r, tip=0.6)
