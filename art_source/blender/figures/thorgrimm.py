"""Thorgrimm: Akademie-Schildkaempfer im zu engen Adelsrock, Turmschild mit Ziraels Sonne."""
import math

import numpy as np

import ash
import person
import void
import zirael
from person import P

FILES = {'units/heroes/zir_warden': 'held', 'units/enemies/zir_boss_thorgrimm': 'gegner'}
PORTRAIT = (0.05, 0.0, 1.72, 0.74)


def build(k, variant):
    foe = variant == 'gegner'  # auf der Gegenseite: kaltes Weissgold statt Purpur
    h = person.make(k, size=1.02, skin='#d19c79', shade='#6b3e2e', light='#f2c9a4')
    k.soft('rock', '#d8cfb8' if foe else '#562a38', '#6f6552' if foe else '#1c0c13', light='#f4efe0' if foe else '#7e4152', rough=0.75, spec=0.2, tone=True)
    k.soft('hose', '#4a3b2c', '#1b130d', light='#6b563f', tone=True)
    k.soft('leder', '#3d2819', '#140b06', light='#5f412a', rough=0.6, tone=True)
    k.soft('haar', '#4b3220', '#1c110a', light='#7a573a', rough=0.7)
    k.metal('stahl', '#8b8d8f', dirt='#37312d', edge='#e2ded2', dirt_amount=0.35, scale=5, metallic=0.4, rough=0.42)
    k.metal('gold', '#b98d3c', dirt='#4a3317', edge='#f3d68a', dirt_amount=0.3, scale=10, metallic=0.5, rough=0.36)
    k.metal('klinge', '#a5a8aa', dirt='#4b4643', edge='#f4f1e8', dirt_amount=0.25, scale=4, metallic=0.55, rough=0.3)
    k.soft('brett', '#cbb27e', '#5b4527', light='#ead7a8', rough=0.8, spec=0.1, bump=(14, 0.4))
    b, st = h.body, h.state
    person.face(k, h)
    person.hair(k, h, 'haar', long=0.085, r=0.015, gap=0.013, back=0.8, down=0.35)
    person.coat(k, h, 'rock', 'hose', 'leder')
    person.hands(k, h, 'leder')
    # Rock: offene Schoesse, goldene Kante, Knopfreihe, die spannt; hoher Kragen
    tone = ash.folds(9, 0.0)
    ash.drape(k, 'schoss', 'rock', ash.around(k, 'hips', 0.185, 0.215, 0.07, 0.0, arc=(24, 336)), 0.50, st, rows=14, cols=40, rag=0.02, sway=0.02, tone=tone, out=0.0, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.095), 0.185, 0.026, line='guertel')
    k.box('hips', 'gold', (0.205, 0, 0.095), (0.03, 0.075, 0.065), bevel=0.012, line='schnalle')
    for i in range(4):
        k.ball('chest', 'gold', (0.205 - 0.012 * abs(i - 2), 0.0, 0.10 - 0.085 * i), 0.017, line='knopf')
    ash.plate(k, 'neck', 'rock', [(-0.045, 0.110, 0.118), (0.045, 0.092, 0.098)], arc=(18, 342), line='kragen', thick=0.018, trim='gold', trim_rows=(1,), trim_r=0.009)
    # Schulterplatten: Akademie-Stahl ueber dem feinen Stoff
    for s, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + s, 'stahl', (0, y * 0.02, 0.045), 0.112, scale=(1, 1, 0.72), rot=(y * -14, 0, 0), line='schulter' + s)
        for i in range(2):
            ash.plate(k, 'arm_' + s, 'stahl', [(-0.03 - 0.065 * i, 0.118 - 0.008 * i, 0.116 - 0.008 * i), (0.035 - 0.065 * i, 0.100, 0.098)], loc=(0, y * 0.018, 0), rot=(y * -12, 0, 0),
                      line='geschiebe%d%s' % (i, s), trim='gold', trim_rows=(0,), trim_r=0.010)
        ash.plate(k, 'fore_' + s, 'stahl', [(-0.07, 0.072, 0.070), (-0.25, 0.058, 0.056)], line='schiene' + s, trim='gold', trim_r=0.008)
    # Turmschild, gewoelbt
    k.joint('schild', 'root', (0, 0, 1))
    turn = dict(arc=(-41, 41), loc=(-0.52, 0, 0))
    ash.plate(k, 'schild', 'brett', [(-0.62, 0.55, 0.55), (0.0, 0.56, 0.56), (0.60, 0.55, 0.55)], line='brett', thick=0.04, trim='stahl', trim_r=0.026, **turn)
    for y in (-1, 1):
        a = math.radians(41 * y)
        void.rod(k, 'schild', 'stahl', (-0.52 + 0.55 * math.cos(a), 0.55 * math.sin(a), -0.60), (-0.52 + 0.55 * math.cos(a), 0.55 * math.sin(a), 0.58), 0.026, line='rand')
    for q in (-0.36, 0.36):
        ash.plate(k, 'schild', 'stahl', [(q - 0.035, 0.575, 0.575), (q + 0.035, 0.575, 0.575)], line='band', thick=0.02, **turn)
    zirael.sun(k, 'schild', 'gold', 0.062, 0.20)
    # Kurzschwert
    k.joint('schwert', 'root', (0, 0, 1))
    q = np.linspace(0.07, 0.80, 16)
    half = np.interp(q, [0.07, 0.62, 0.80], [0.042, 0.040, 0.002])
    ash.blade(k, 'schwert', 'klinge', np.stack([0 * q, q], 1), np.stack([half, half], 1), thick=0.016)
    k.box('schwert', 'gold', (0, 0, 0.055), (0.22, 0.045, 0.040), bevel=0.012, line='parier')
    k.cyl('schwert', 'leder', (0, 0, -0.035), 0.021, 0.16, line='heft')
    k.ball('schwert', 'gold', (0, 0, -0.13), 0.036, line='knauf')
    x, y, z, a = 0.20, -0.42, 0.93, 62.0
    k.joints['schwert'].location = (x, y, z)
    k.rot('schwert', a)
    k.joints['schild'].location = (0.42, 0.25, 0.80)
    k.rot('schild', -4, twist=-6)
    h.pose(P(person.STAND, hr=(x - 0.03, y, z + 0.02), hl=(0.30, 0.24, 1.02), twist=-12, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.075))
