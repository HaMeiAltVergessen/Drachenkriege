"""Myrkurs Schleim nach raw/MyrkTest.jpeg: gemeinsame Stoffe, Licht und das blinde Eisauge."""
import math

import numpy as np

import ash
import corpse
import surface
import void

INK = np.array([0.16, 0.15, 0.20], np.float32)


def paint(**kw):
    """Helle, kalte Kontur: sonst verschwindet Schwarz auf dunklem Boden."""
    return surface.brush(**{**dict(glow=('auge',), halo=0.35, fine=('auge', 'riss'), quiet=('auge', 'riss'), lines=0.30, form=0.60, deep=(0.045, 0.048, 0.080), ink=INK), **kw})


def mats(k):
    corpse.light(k, key=5.0, rim=7.0, fill=0.8, world=0.30, exposure=0.1)
    k.soft('schleim', '#0b0b10', '#030305', light='#1d1d28', rough=0.13, spec=1.0, bump=(9, 0.40))
    k.soft('eis', '#cfdde2', '#6f8794', light='#f2f8fa', rough=0.18, spec=0.8)
    k.soft('riss', '#48606e', '#1c2a33', rough=0.4)


def eye(k, parent, at, r, pitch=6, twist=-14, seed=12, cracks=9):
    """Blindes Auge, gesprungen wie Eis, mit Lidern aus Schleim."""
    k.joint('auge', parent, at)
    k.rot('auge', pitch, twist=twist)
    k.ball('auge', 'eis', (0, 0, 0), r, scale=(0.75, 1, 1), line='auge')
    q = np.linspace(0, math.pi, 9)
    for s in (-1, 1):
        ash.wulst(k, 'auge', 'schleim', [((0.09 + 0.13 * math.sin(v)) * r, -1.03 * r * math.cos(v), s * 0.98 * r * math.sin(v)) for v in q], 0.16 * r, line='lid%d' % s)
    rng = np.random.default_rng(seed)
    for i in range(cracks):
        a = 2 * math.pi * i / cracks + rng.uniform(-0.2, 0.2)
        last = None
        for t in (0.0, 0.29, 0.56, 0.84):
            a += rng.uniform(-0.42, 0.42)
            p = (0.765 * r * math.sqrt(max(0.0, 1 - (t / 1.013) ** 2)), (0.22 * (1 - t / 0.84) + t * math.cos(a)) * r, (0.20 * (1 - t / 0.84) + t * math.sin(a)) * r)
            if last:
                void.rod(k, 'auge', 'riss', last, p, 0.022 * r, 0.013 * r, line='riss')
            last = p


def puddle(f, joint, count, low, high, rng, size=(0.09, 0.17)):
    for i in range(count):
        a = 2 * math.pi * i / count + rng.uniform(-0.2, 0.2)
        r = rng.uniform(low, high)
        f.blob(joint, (r * math.cos(a), r * math.sin(a), 0.045), (rng.uniform(*size), rng.uniform(*size), 0.065))


def hand(f, joint, at, turn, long, r, spread=36, drop=0.0, curl=0.0):
    """Vier Finger ab `at`, Mitte nach `turn` Grad; drop = Neigung nach unten, curl = Kruemmung."""
    x, y, z = at
    for i in range(4):
        a = math.radians(turn - 1.5 * spread + spread * i)
        c, s, l = math.cos(a), math.sin(a), long * (1.0 if i in (1, 2) else 0.84)
        mid = (x + 0.6 * l * c, y + 0.6 * l * s, z - 0.6 * drop * l)
        f.limb(joint, at, joint, mid, r, r * 0.62, 12)
        f.limb(joint, mid, joint, (x + l * c * (1 - curl), y + l * s * (1 - curl), z - (drop + curl) * l), r * 0.62, r * 0.32, 10)
