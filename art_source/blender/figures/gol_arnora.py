"""Arnora nach dem gemalten Portraet: blonder Kranz und langer Zopf, heller Pelz mit frischem Blut ueber dunkler bestickter Robe; Eis tanzt ueber ihrer Hand.
Boss: Aermel zerrissen, blutige Arme mit leuchtenden Wunden, die sich schliessen, Eis um beide Haende, Haar und Mantel im Wind. Portraet ist gemalt, daher kein PORTRAIT."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import hero
import person
import surface
import void
from corpse import shard
from kit import srgb
from person import P

FILES = {'units/heroes/gol_arnora': 'held', 'units/enemies/gol_boss_arnora': 'boss'}
SKIN = ('#d6ab95', '#7c5047', '#f8dccd')


def PAINT(variant):
    return surface.brush(glow=('frost', 'iris', 'wunde'), halo=0.70, fine=('fell', 'kragen', 'borte', 'ranke', 'rune'), quiet=('fell', 'kragen', 'ranke', 'rune'), deep=(0.055, 0.060, 0.095))


def wounds(k, b):
    """Boss: Schnitte an den Armen leuchten, darum Blut (Schattenton der Haut ist hier rot)."""
    mat = ash.cinder(k, 'haut', SKIN[0], '#7a1412', light=SKIN[2], hot=2.2, rough=0.5, spec=0.35, ao=0.03)
    ramp = next(n for n in mat.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements
    for e, c in zip(sorted(ramp, key=lambda e: e.position), ('#000000', '#3a1a10', '#a5794a', '#f2dba0', '#fffbe8')):
        e.color = srgb(c)
    rng = np.random.default_rng(5)
    arm = sum(b.of[j + q] for j in ('fore_', 'hand_') for q in 'lr')
    d = np.full(len(b.v), 9.0)
    for i in rng.choice(np.where(sum(b.of['fore_' + q] for q in 'lr') > 0.6)[0], 24):
        p, w = b.v[i], rng.normal(0, 1, 3)
        w = w / np.linalg.norm(w) * rng.uniform(0.025, 0.050)
        u = np.clip((b.v - p) @ w / (w @ w), 0, 1)
        d = np.minimum(d, np.linalg.norm(b.v - p - u[:, None] * w, axis=1))
    b.tone[:, 2] = np.clip(1.25 - d / 0.0055, 0, 1) * (arm > 0.4)
    smear = np.clip(ash.cloud(b.v, 0.09, 4) * 1.3 + 0.75, 0, 1) * np.clip(1.6 - d / 0.042, 0, 1)
    b.tone[:, 0] = np.where(arm > 0.3, np.maximum(b.tone[:, 0], 0.9 * smear), b.tone[:, 0])


def bloody(part, at, r, seed=1):
    """Straehnen eines Fells nahe `at` (Welt) rot faerben (dritter Ton)."""
    p = part.points()
    d = np.linalg.norm(p.mean(1) - at, axis=1) / r
    rng = np.random.default_rng(seed)
    red = np.clip(1.5 - d * 1.2 + rng.normal(0, 0.25, len(d)), 0, 1)
    tone = part.tone.reshape(p.shape[0], p.shape[1], -1, 3)
    tone[..., 2] = red[:, None, None]
    tone[..., 1] *= 1 - red[:, None, None]
    part.tone = tone.reshape(-1, 3)


def frost(k, h, side, seed, big=1.0):
    """Eissplitter, die um eine Hand kreisen, mit kaltem Kern."""
    key = 'frost_' + side
    k.joint(key, 'root', (0, 0, 0))
    grasp.set_at(k, key, grasp.palm_at(h, side, 0.075, 0.085))
    rng = np.random.default_rng(seed)
    k.ball(key, 'frost', (0, 0, 0), 0.028 * big, line='frost_k')
    for i in range(15):
        a, e = 2 * math.pi * i / 15 * 2.0, rng.uniform(-0.5, 1.1)
        way = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)])
        shard(k, key, 'eis' if i % 3 else 'frost', tuple(way * rng.uniform(0.075, 0.17) * big), tuple(way + [0, 0, 0.5]), rng.uniform(0.05, 0.12) * big, rng.uniform(0.011, 0.020) * big, seed=i, line='eis%d' % (i % 4))
    t = np.linspace(0, 1, 30)
    for q in (0, math.pi):  # zwei Reifbaender in einer Spirale
        a = 7 * t + q
        ash.wulst(k, key, 'frost', np.stack([(0.06 + 0.12 * t) * np.cos(a), (0.06 + 0.12 * t) * np.sin(a), 0.26 * t - 0.04], 1) * big, 0.0040, line='frost_b')
    gear.glow_lamp(k, key, (0.05, -0.08, 0.05), '#a8e2ff', 1.6 * big)


def build(k, variant):
    boss = variant == 'boss'
    h = person.make(k, size=0.95, skin=SKIN[0], shade=SKIN[1], light=SKIN[2], kind=person.Woman)
    hero.skin(k, *SKIN, dead='#9c2a22')
    surface.studio(k, key=4.8, sky='#9db0cc')
    surface.cloth(k, 'robe', '#25262e', '#08080b', '#4f525f', second='#a58a55', dirt='#6b7078', soil=0.12)
    surface.cloth(k, 'mantel', '#1d1f28', '#060609', '#434754', second='#a58a55', dirt='#6b7078', soil=0.35)
    surface.leather(k, 'leder', '#3b2a20', '#130b07', '#6d5039')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.steel(k, 'borte', '#a48a55', '#46371a', '#eadbab', dents=0.1, scale=14)
    surface.locks(k, 'haar', '#b99b63', '#5a4425', '#f3dfae')
    k.soft('fell', '#b3a48e', '#57493a', light='#f0e7d6', second='#8c1410', tone=True, rough=0.6, spec=0.2, ao=0.05)
    k.soft('eis', '#9ad2ea', '#3f7fa0', light='#f8feff', rough=0.10, spec=0.9)
    k.glow('frost', '#7fd2ff', 1.5)
    k.glow('iris', '#8fd0ff', 1.9 if boss else 1.0)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'schale' if boss else 'locker', 'schale')
    b.tone[:, 2] = 0.0
    b.tone[:, 0] *= 1 - 0.85 * np.clip(b.hairy, 0, 1)  # heller Scheitel, sonst sieht er aus wie eine Wunde
    if boss:
        wounds(k, b)
        st['wind'] = 0.30
    arms = sum(b.of[j + q] for j in (('fore_', 'hand_') if boss else ('hand_',)) for q in 'lr') > (0.4 if boss else 0.45)
    person.face(k, h, keep=arms)
    person.gaze(k, h, 'iris', 0.56 if boss else 0.42)
    gear.mane(k, h, 'haar', sides=0.36 if boss else 0.12, back=0.46 if boss else 0.26, cap=0.085, loose=30 if boss else 0, swept=0.85)
    e = clan.eye_at(h)
    q = np.radians(np.linspace(-118, 118, 34))  # geflochtener Kranz
    for i in range(3):
        a = np.arange(34) * 0.95 + i * 2 * math.pi / 3
        pts = np.stack([e[0] - 0.090 - 0.004 + (0.112 + 0.013 * np.sin(a)) * np.cos(q) * -0.35 + 0.06 * np.cos(q), (0.116 + 0.012 * np.cos(a)) * np.sin(q), e[2] + 0.062 + 0.055 * np.cos(q) + 0.013 * np.sin(a)], 1)
        ash.wulst(k, 'head', 'haar', pts, 0.0125, line='kranz%d' % i)
    if not boss:
        gear.braid(k, 'haar', corpse.on(k, 'head', (0.080, -0.120, -0.055)), st, 0.56, r=0.038, ring='borte', seed=4, lean=(0.150, -0.030))
    person.coat(k, h, 'robe', 'mantel', None, sleeves='kurz' if boss else True)
    gear.boots(k, h, 'leder', 'sohle', top=0.6)
    hem = lambda u, t: (np.abs(t - 0.94) < 0.007) | (np.abs(t - 0.885) < 0.007) | (np.abs(t - 0.912 - 0.014 * np.sin(u * 190)) < 0.007) | ((np.abs(np.abs(u - 0.5) - 0.045) < 0.004))
    ash.drape(k, 'rock', 'robe', ash.around(k, 'hips', 0.165, 0.185, 0.10, 0.0, arc=(-179, 179)), 1.08, st, rows=90, cols=130, rag=0.04, sway=0.05, tone=ash.folds(21, 0.99, hem), seed=5, out=0.10)
    ash.plate(k, 'neck', 'robe', [(0.070, 0.092, 0.090), (0.010, 0.086, 0.088), (-0.030, 0.110, 0.125)], loc=(0.010, 0, 0), line='stehkragen', trim='borte', trim_rows=(0,), trim_r=0.006)
    front, t = gear.Front(h, 0.034), np.linspace(0, 1, 12)
    for y in (-1, 1):
        for w in (0.030, 0.078):
            front.line(k, 'borte', 'borte', np.stack([0 * t + y * w, neck - 0.08 + (hips + 0.13 - neck + 0.08) * t], 1), 0.0055, tip=1.0)
        for i in range(5):
            front.vine(k, 'borte', (y * 0.054, neck - 0.115 - 0.072 * i), 0.024, y if i % 2 else -y, r=0.0034)
    front.line(k, 'borte', 'borte', [(0, neck - 0.17), (0, neck - 0.29)], 0.0085, tip=0.8)  # Zeichen des Tempels
    front.line(k, 'borte', 'borte', [(-0.030, neck - 0.205), (0.030, neck - 0.205)], 0.0085, tip=0.8)
    k.ring('hips', 'leder', (0.0, 0, 0.115), 0.176, 0.022, line='guertel')
    k.ball('hips', 'borte', (0.198, 0, 0.115), 0.034, scale=(0.4, 1, 1), line='schnalle')
    # Mantel und heller Pelz bis ueber die Oberarme, Blut an der linken Schulter
    ash.drape(k, 'umhang', 'mantel', ash.around(k, 'chest', 0.180, 0.245, 0.24, -0.02, arc=(70, 290)), 1.20, st, rows=50, cols=80, rag=0.12, sway=0.08, tone=ash.folds(11, 0.98, lambda u, t: np.minimum(u, 1 - u) < 0.012), out=-0.16 if not boss else -0.40, seed=8)
    pelz = [gear.tint(clan.pelt(k, 'kragen', b, 0.19 if not boss else 0.13, 0.095, gap=0.0088, r=0.0052), 8)]
    if not boss:
        for i, (z, x, y) in enumerate(((0.215, 0.180, 0.262), (0.140, 0.205, 0.290), (0.065, 0.218, 0.305))):
            pelz.append(gear.tint(clan.fur(k, 'fell_u%d' % i, 'chest', st, [(z, x, y)], (22, 338), 150, 0.115, radius=0.0056, seed=6 + i), 5 + i))
    for y, a in ((-1, 290), (1, 70)):  # Pelz an den Vorderkanten des Mantels
        for i in range(17):
            pelz.append(gear.tint(clan.fur(k, 'fell_v%d' % y, 'chest', st, [(0.02 - 0.060 * i, 0.225 + 0.002 * i, 0.262 + 0.002 * i)], (a - 9, a + 9), 11, 0.095, radius=0.0056, seed=30 + i), i))
    for q, y in (('l', 1), ('r', -1)):
        if boss:  # Fetzen am Ellbogen
            ash.sleeve(k, q, 'robe', st, long=0.13, r=0.072, at=0.03, seed=20 + ord(q), rag=0.8, tone=ash.folds(9, 0.98))
        else:
            ash.sleeve(k, q, 'robe', st, long=0.24, r=0.076, at=-0.10, seed=20 + ord(q), rag=0.05, tone=ash.folds(9, 0.98))
            clan.fur(k, 'fell_a' + q, 'fore_' + q, st, [(-0.200, 0.062, 0.060)], (-180, 180), 34, 0.060, radius=0.0070, seed=ord(q))
    if boss:
        h.pose(P(person.STAND, twist=0, fr=(-0.12, 0, 0), fl=(0.16, 0, 0), z=-0.03, chest=-5.0, neck=-4.0, head=-10.0, turn=-4.0))
        grasp.turn(h, 'r', (0.30, -0.44, 1.16), (0.75, -0.25, 0.45), (-0.10, 0.40, 0.90), elbow=(-0.5, -0.8, -0.3))
        grasp.turn(h, 'l', (0.36, 0.40, 1.30), (0.70, 0.20, 0.60), (-0.10, -0.40, 0.90), elbow=(-0.4, 0.8, -0.4))
        frost(k, h, 'r', 3, 1.25)
        frost(k, h, 'l', 8, 1.25)
    else:
        h.pose(P(person.STAND, twist=2, fr=(-0.10, 0, 0), fl=(0.12, 0, 0), z=-0.02, neck=-1.0, head=-4.0, turn=-6.0))
        grasp.turn(h, 'r', (0.24, -0.28, 0.96), (0.62, 0.35, -0.60), (0.10, 0.80, 0.30), elbow=(-0.7, -0.6, 0.0))
        grasp.turn(h, 'l', (0.40, 0.22, 1.20), (0.88, -0.15, 0.20), (0.0, -0.10, 1.0), elbow=(-0.3, 0.7, -0.4))
        frost(k, h, 'l', 3, 1.0)
        k.update_cables()
        for part in pelz:
            bloody(part, corpse.on(k, 'chest', (0.20, 0.10, 0.17))(), 0.135)
