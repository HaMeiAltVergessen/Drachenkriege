"""Ziraels Heer: Kettenhemd, sandweisser Waffenrock mit goldener Sonne, Helm mit Nasenschutz. Fusssoldat und Speertraeger teilen den Bau."""
import math

import numpy as np

import ash
import gear
import grasp
import hero
import person
import surface
import void
import zirael


def helmet(k, h, plume):
    b = h.body
    e = (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')
    s = b.size
    k.joint('helm', 'head', (e[0] - 0.088 * s, 0, e[2] + 0.045 * s))
    r = 0.133 * s
    q = np.radians(np.linspace(0, 88, 9))
    ash.plate(k, 'helm', 'stahl', [(r * 1.10 * math.sin(a), r * 1.07 * math.cos(a) ** 0.85, r * 1.00 * math.cos(a) ** 0.85) for a in q], line='helm')
    ash.plate(k, 'helm', 'stahl', [(-0.012 * s, r * 1.12, r * 1.05), (0.030 * s, r * 1.10, r * 1.03)], line='helmreif', trim='gold', trim_r=0.006)
    k.box('helm', 'stahl', (r * 1.13, 0, -0.040 * s), (0.016, 0.026 * s, 0.105 * s), bottom=(1, 1.35), rot=(0, 4, 0), bevel=0.004, line='nase')
    ash.plate(k, 'helm', 'kette', [(-0.215 * s, r * 1.20, r * 1.32), (-0.12 * s, r * 1.02, r * 1.04), (0.0, r * 1.02, r * 1.0)], arc=(58, 302), line='haube')
    void.rod(k, 'helm', 'gold', (r * 1.05, 0, 0.03 * s), (0.0, 0, r * 1.12), 0.008, line='grat')
    k.cyl('helm', 'gold', (0, 0, r * 1.16), 0.020 * s, 0.05 * s, r2=0.006, line='spitze')
    if plume:
        for i in range(7):
            a = 0.35 + 0.28 * i
            ash.wulst(k, 'helm', 'purpur', [(0, 0, r * 1.20), (-0.06 * s, 0.008 * (i - 3), r * 1.42 + 0.02 * math.sin(a)), (-0.17 * s, 0.014 * (i - 3), r * 1.15), (-0.24 * s, 0.016 * (i - 3), r * (0.45 - 0.05 * (i % 3)))], 0.015, line='busch')


def mats(k):
    """Stoffe und Metall aller Soldaten Ziraels."""
    surface.studio(k)
    surface.cloth(k, 'rock', '#cdbfa0', '#6a5b42', '#f3ead2', second='#54203f', soil=0.35, crease=0.22, worn=0.15)
    surface.cloth(k, 'purpur', '#54203f', '#1d0915', '#7f3b60', second='#c79a3e', soil=0.3)
    surface.cloth(k, 'hose', '#4c4034', '#1d1611', '#7a6853', soil=0.6)
    surface.leather(k, 'leder', '#543520', '#1c0f08', '#8d623c')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.locks(k, 'haar', '#4f3522', '#1c110a', '#8a6340')
    surface.mail(k, 'kette')
    surface.steel(k, 'stahl', '#8e9195', '#3f3733', '#ecebe4', amount=0.5)
    surface.steel(k, 'klinge', '#b4b7ba', '#4b4643', '#ffffff', dents=0.1, amount=0.3)
    surface.steel(k, 'gold', '#cfa24a', '#5f421a', '#ffe9a8', dents=0.2, scale=12)
    surface.wood(k, 'holz', '#7a5230', '#2a180b', '#b48656')
    k.soft('auge', '#4c3b2c', '#1c1510')


def build(k, spear=False, stuff=True):
    """stuff=False: Stoffe und Licht gibt es schon (Mannschaften)."""
    h = person.make(k, size=0.98 if spear else 1.0, skin='#bd8a68', shade='#5d3a2b', light='#e2b593')
    b, st = h.body, h.state
    s = b.size
    if stuff:
        mats(k)
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    person.face(k, h, iris='auge')
    helmet(k, h, spear)
    gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0048), 0.012 if spear else 0.022, r=0.0032, back=-0.45, down=1.0, wave=0.004), 6)
    person.coat(k, h, 'kette', 'hose', None)
    gear.boots(k, h, 'leder', 'sohle', top=0.84, cuff='leder', straps='sohle')
    person.hands(k, h, 'leder')
    person.cuirass(k, h, 'waffenrock', 'rock', hips - 0.02, neck - 0.020, push=0.034)
    front = gear.Front(h, 0.044)
    front.sun(k, 'gold', (0.0, neck - 0.215 * s), 0.098 * s, thick=0.0080)
    t = np.linspace(0, 1, 9)
    front.line(k, 'borte', 'purpur', np.stack([(2 * t - 1) * 0.10 * s, neck - 0.055 * s - 0.035 * np.sin(math.pi * t)], 1), 0.012, tip=1.0)
    for y in (-1, 1):  # Besatz am Armloch
        front.line(k, 'borte', 'purpur', [(y * 0.150 * s, neck - 0.015), (y * 0.190 * s, neck - 0.075 * s), (y * 0.200 * s, neck - 0.150 * s), (y * 0.185 * s, neck - 0.240 * s)], 0.016, flat=0.6, tip=1.0)
    stripe = lambda u, q: (np.abs(q - 0.93) < 0.035)
    ash.drape(k, 'schurz', 'rock', ash.around(k, 'hips', 0.196 * s, 0.216 * s, 0.05, 0.0, arc=(-178, 178)), 0.50 if spear else 0.46, st, rows=44, cols=100, rag=0.05, sway=0.022, tone=ash.folds(15, 0.99, stripe), out=0.07, seed=3)
    k.ring('hips', 'leder', (0.005, 0, 0.085), 0.192 * s, 0.026, line='guertel')
    k.box('hips', 'gold', (0.222 * s, 0, 0.085), (0.016, 0.070, 0.066), bevel=0.006, line='schnalle')
    for side, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + side, 'stahl', (0, y * 0.018, 0.040), 0.116 * s, scale=(1, 1, 0.74), rot=(y * -14, 0, 0), line='schulter' + side)
        ash.plate(k, 'arm_' + side, 'stahl', [(-0.040, 0.124 * s, 0.122 * s), (0.025, 0.112 * s, 0.110 * s)], loc=(0, y * 0.018, 0), rot=(y * -12, 0, 0), line='rand' + side, trim='gold', trim_rows=(0,), trim_r=0.008)
        ash.plate(k, 'fore_' + side, 'stahl', [(-0.04, 0.078 * s, 0.076 * s), (-0.23 * s, 0.058 * s, 0.056 * s)], line='schiene' + side, trim='leder', trim_r=0.008)
        k.ball('shin_' + side, 'stahl', (0.052, 0, 0.025), 0.062 * s, scale=(0.7, 1, 1.05), line='knie' + side)
    return h


def armband(k, side, z=-0.10, r=0.082):
    """Purpurband am Oberarm: daran erkennt man auch die Landwehr."""
    y = 1 if side == "l" else -1
    ash.hood(k, "arm_" + side, "purpur", [(z - 0.040, r, r * 0.98), (z, r * 1.07, r * 1.05), (z + 0.040, r * 1.02, r)], line="armbinde" + side, folds=5, lumpy=0.05, seed=3)
    ash.drape(k, "bindezipfel" + side, "purpur", ash.around(k, "arm_" + side, r * 1.05, r * 1.05, z, arc=(-150, -110) if side == "r" else (20, 60)), 0.15, dict(phase=0.0), rows=8, cols=8, rag=0.3, sway=0.03, seed=5)


def grip(k, joint, at):
    """Griff hinter dem Schild (Gelenk 'griff')."""
    k.joint('griff', joint, at)
    k.rot('griff', 0, roll=90)
    void.rod(k, 'griff', 'leder', (0, 0, -0.10), (0, 0, 0.10), 0.018, line='heft_s')
