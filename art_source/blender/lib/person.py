"""Menschen fuer das Spielfeld: hero.Living mit etwas groesserem Kopf (bei 90 Punkten Hoehe lesbar), Haltung aus husk.Husk.
Masse der Figur: size 1.0 = 1,92 m. Farben der Fraktionen aus ARTBOOK.md 1.3."""
import math

import numpy as np

import ash
import corpse
import hero
import husk
from body import Strands
from husk import P  # noqa: F401
from skin import unit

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


def make(k, size=1.0, model='murum_body', skin='#a8745a', shade='#4a2820', light='#d8a886'):
    """Licht, Haut und Koerper; -> Husk (h.body, h.state, h.pose)."""
    hero.light(k)
    hero.skin(k, skin, shade, light, dead=skin)
    h = husk.Husk(k, make=Person, size=size, model=model)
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


def coat(k, h, mat, legs, boots, neck=0.0, sleeves=True):
    """Enge Kleidung am Koerper: Oberteil mit Aermeln, Hose, Stiefel."""
    b, w = h.body, h.body.of
    x, y, z = b.v.T
    fold = np.sin(z * 55 + 2.5 * np.sin(x * 21) + 2 * np.sin(y * 17))
    f = np.stack([0.45 * corpse.ramp(-fold, 0.3, 0.95), 0.35 * corpse.ramp(fold, 0.3, 0.95), 0 * z], 1)
    top = w['chest'] + w['waist'] + w['hips']
    if sleeves:
        top = top + sum(w[j + s] for j in ('arm_', 'fore_') for s in 'lr')
    ash.garment(k, 'wams', mat, b, (top > 0.5) & (z < b.head_of('neck')[2] + 0.03 + neck), f, rounds=14, push=0.022)
    leg = sum(w[j + s] for j in ('thigh_', 'shin_') for s in 'lr') + w['hips']
    ash.garment(k, 'hose', legs, b, leg > 0.5, f, rounds=14, push=0.014)
    knee = b.head_of('shin_l')[2]
    ash.garment(k, 'stiefel', boots, b, (sum(w[j + s] for j in ('shin_', 'foot_', 'toe_') for s in 'lr') > 0.5) & (z < knee * 0.86), 0 * f, rounds=12, push=0.028)


def hands(k, h, mat):
    b = h.body
    ash.garment(k, 'handschuh', mat, b, b.of['hand_l'] + b.of['hand_r'] > 0.45, None, rounds=4, push=0.010)
