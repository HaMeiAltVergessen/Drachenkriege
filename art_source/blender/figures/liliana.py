"""Liliana nach dem gemalten Portraet: nachtblaue Gelehrtenrobe mit goldenen Borten, brauner Zopf, blauer Anhaenger, eisblaue Runen auf den Handruecken; gruene
Blitze zwischen ihren Haenden, die sie selbst erschrecken. Portraet ist gemalt, daher kein PORTRAIT."""
import numpy as np

import ash
import corpse
import gear
import grasp
import hero
import person
import surface
from person import P

FILES = {'units/heroes/zir_liliana': 'held'}
PAINT = surface.brush(glow=('blitz', 'kern', 'glut'), halo=0.75, deep=(0.055, 0.065, 0.120))
SKIN = ('#cf9f84', '#7a4a3c', '#f3d3bf')


def hem(at, teeth):
    """Goldborte: zwei Streifen, dazwischen eine Wellenranke."""
    def stain(u, t):
        return (np.abs(t - at) < 0.006) | (np.abs(t - at + 0.055) < 0.006) | (np.abs(t - at + 0.0275 - 0.014 * np.sin(u * teeth)) < 0.006)
    return stain


def build(k, variant):
    h = person.make(k, size=0.94, skin=SKIN[0], shade=SKIN[1], light=SKIN[2], kind=person.Woman)
    hero.skin(k, *SKIN, dead='#8fd8ff')  # zweite Hautfarbe = Runen auf den Haenden
    surface.studio(k, key=5.0)
    surface.cloth(k, 'robe', '#27426f', '#0a1326', '#5a82bd', second='#c39a45', dirt='#2c2a2e', soil=0.35)
    surface.cloth(k, 'mantel', '#1c2f54', '#070d1b', '#40629a', second='#c39a45', dirt='#2c2a2e', soil=0.4)
    surface.leather(k, 'leder', '#4a3221', '#170f09', '#7c5936')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.steel(k, 'borte', '#c99f4c', '#5a3f18', '#ffe7a4', dents=0.1, scale=14)
    surface.locks(k, 'haar', '#50331f', '#1a0f08', '#9a6c48')
    k.lit('stein', '#3d5cff', 0.8)
    k.glow('iris', '#6dff9a', 1.8)
    k.glow('blitz', '#5cf08c', 2.0)
    k.glow('kern', '#d2ffdd', 1.5)
    b, st = h.body, h.state
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'schale', 'schale')
    for s in 'rl':  # Rune auf dem Handruecken: Stab mit Zweigen und Raute
        wrist, along, palm, axis, _ = grasp.frame(b, s)
        d = b.v - wrist
        u, w = d @ along, d @ axis
        w = w - (w[(b.of['hand_' + s] > 0.9) & (u < 0.08)]).mean()
        line = lambda f: np.abs(f) < 0.0030
        sign = line(w) | line(np.abs(w) - (u - 0.045) * 0.9) & (u > 0.045) & (u < 0.075) | line(np.abs(w) + np.abs(u - 0.030) - 0.016)
        b.tone[:, 2] = np.where(sign & (u > 0.004) & (u < 0.085) & (b.n @ palm < 0.2) & (b.of['hand_' + s] > 0.6), 1.0, b.tone[:, 2] * (b.of['hand_' + s] < 0.3))
    person.face(k, h, keep=b.of['hand_l'] + b.of['hand_r'] > 0.45)
    person.gaze(k, h, 'iris', 0.50)
    gear.mane(k, h, 'haar', sides=0.20, back=0.30, cap=0.12, swept=0.8)
    gear.braid(k, 'haar', corpse.on(k, 'head', (0.100, -0.122, -0.045)), st, 0.40, r=0.038, ring=None, seed=4)
    person.coat(k, h, 'robe', 'mantel', None)
    gear.boots(k, h, 'leder', 'sohle', top=0.6)
    # Rock bis zum Boden, darueber vorn offene Ueberrobe, beide mit Goldborte
    ash.drape(k, 'rock', 'robe', ash.around(k, 'hips', 0.165, 0.185, 0.10, 0.0, arc=(-179, 179)), 1.06, st, rows=90, cols=120, rag=0.03, sway=0.05, tone=ash.folds(21, 0.99, hem(0.94, 200)), seed=5, out=0.10)
    ash.drape(k, 'ueber', 'mantel', ash.around(k, 'waist', 0.180, 0.195, 0.04, 0.0, arc=(38, 322)), 1.02, st, rows=90, cols=110, rag=0.04, sway=0.06,
              tone=ash.folds(15, 0.99, lambda u, t: hem(0.95, 180)(u, t) | (np.minimum(u, 1 - u) < 0.022)), seed=9, out=-0.18)
    ash.plate(k, 'neck', 'mantel', [(0.085, 0.100, 0.098), (0.020, 0.088, 0.090), (-0.030, 0.110, 0.125)], loc=(0.010, 0, 0), arc=(28, 332), line='stehkragen', trim='borte', trim_rows=(0,), trim_r=0.008)
    front, t = gear.Front(h, 0.034), np.linspace(0, 1, 12)
    for y in (-1, 1):
        front.line(k, 'borte', 'borte', np.stack([y * (0.075 - 0.045 * t), neck - 0.04 + (hips + 0.13 - neck + 0.04) * t], 1), 0.0095, tip=1.0)
        for i in range(4):
            front.line(k, 'borte', 'borte', [(y * (0.066 - 0.010 * i), neck - 0.115 - 0.075 * i), (y * 0.006, neck - 0.125 - 0.075 * i)], 0.0045, tip=1.0)
        front.vine(k, 'borte', (y * 0.115, neck - 0.10), 0.042, y, r=0.0040)
    front.off = 0.042
    front.line(k, 'borte', 'borte', np.stack([0.078 * np.cos(np.pi * t), neck - 0.04 - 0.125 * np.sin(np.pi * t)], 1), 0.0045, tip=1.0)
    k.ring('hips', 'leder', (0.0, 0, 0.115), 0.176, 0.022, line='guertel')
    k.box('hips', 'borte', (0.198, 0, 0.115), (0.014, 0.058, 0.054), bevel=0.005, line='schnalle')
    k.box('hips', 'leder', (0.100, -0.165, 0.055), (0.095, 0.050, 0.120), rot=(0, 0, -60), bevel=0.012, line='buch')
    k.box('hips', 'borte', (0.112, -0.185, 0.055), (0.030, 0.010, 0.034), rot=(0, 0, -60), bevel=0.003, line='schnalle_b')
    k.ball('chest', 'borte', (0.216, 0, 0.170), 0.034, scale=(0.4, 1, 1), line='fibel')
    k.ball('chest', 'stein', (0.230, 0, 0.170), 0.022, scale=(0.5, 1, 1), line='anhaenger')
    for s, y in (('l', 1), ('r', -1)):
        ash.plate(k, 'arm_' + s, 'mantel', [(-0.060, 0.092, 0.090), (0.010, 0.094, 0.092), (0.060, 0.062, 0.062)], loc=(0, y * 0.008, 0), rot=(y * -10, 0, 0), line='schulter' + s, trim='borte', trim_rows=(0,), trim_r=0.007)
        ash.sleeve(k, s, 'robe', st, long=0.28, r=0.080, at=-0.10, seed=20 + ord(s), rag=0.04, tone=ash.folds(9, 0.98))
        k.ring('fore_' + s, 'borte', (0, 0, -0.10), 0.080, 0.009, line='borte_a' + s)
        k.ring('fore_' + s, 'borte', (0, 0, -0.225), 0.046, 0.007, line='borte_b' + s)
    # Kraft zwischen den Haenden: Kern, Blitze zu beiden Handflaechen und nach aussen
    k.joint('kraft', 'root', (0, 0, 0))
    h.pose(P(person.STAND, twist=0, fr=(-0.10, 0, 0), fl=(0.12, 0, 0), z=-0.02, chest=-3.0, neck=-2.0, head=-4.0, turn=-8.0))
    grasp.turn(h, 'r', (0.34, -0.20, 1.09), (0.90, 0.12, 0.30), (0.0, 0.85, 0.45), elbow=(-0.4, -0.8, -0.3))
    grasp.turn(h, 'l', (0.36, 0.17, 1.13), (0.90, -0.12, 0.35), (0.0, -0.85, 0.45), elbow=(-0.4, 0.8, -0.3))
    ends = [grasp.palm_at(h, s, 0.012, 0.09) for s in 'rl']
    grasp.set_at(k, 'kraft', (ends[0] + ends[1]) / 2 + [0, 0, 0.055])
    back = np.linalg.inv(np.array(k.joints['kraft'].matrix_world))
    k.ball('kraft', 'kern', (0, 0, 0), 0.046, line='kern')
    rng = np.random.default_rng(11)
    for e in ends:
        for _ in range(3):
            goal = (back @ [*(e + rng.normal(0, 0.022, 3)), 1])[:3]
            person.arc(k, 'kraft', (0, 0, 0), goal, rng, r=0.0085, wild=0.018, steps=5)
    for i in range(9):
        a, e = 2 * np.pi * i / 9 + rng.uniform(-0.2, 0.2), rng.uniform(0.0, 1.1)
        way = np.array([0.6 * np.cos(a) + 0.2, 0.8 * np.sin(a), e])
        person.arc(k, 'kraft', (0, 0, 0), way / np.linalg.norm(way) * rng.uniform(0.20, 0.40), rng, r=0.0085, wild=0.028)
    gear.glow_lamp(k, 'kraft', (0.0, 0.0, 0.08), '#7dffae', 5.0)
