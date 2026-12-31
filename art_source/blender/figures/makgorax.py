"""Mak'gorax, der alte Skorpion: Obsidian und Rost, Glut in den Fugen, halb menschliches Gesicht (Entwurf, LORE.md 9)."""
import math

import numpy as np

import ash
import person
import void

FILES = {'units/enemies/drc_makgorax': 0}
SETUP = dict(ppm=112.0, yaw=48.0)
PORTRAIT = (1.12, 0.0, 1.10, 1.25)
PAINT = dict(lines=0.30, ink=np.array([0.085, 0.045, 0.035], np.float32))


def segment(k, joint, loc, r, scale, rot=(0, 0, 0), line=None):
    """Panzerglied: Obsidianschale, darunter Glut, Rostkante hinten."""
    x, y, z = loc
    k.ball(joint, 'glut', (x - 0.006, y, z - 0.018), r * 0.985, scale=scale, rot=rot, line=(line or 'glied') + '_glut')
    return k.ball(joint, 'obsidian', loc, r, scale=scale, rot=rot, line=line)


def chain(k, joint, mat, pts, radii, line):
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        void.rod(k, joint, mat, a, b, radii[i], radii[i + 1], line='%s%d' % (line, i), verts=7)
        k.ball(joint, 'rost', b, radii[i + 1] * 1.25, line='%sg%d' % (line, i))


def build(k, variant):
    h = person.make(k, size=1.95, skin='#5d3a2c', shade='#1b0c08', light='#9a6448')
    ash.light(k, key=5.2, rim=4.6, fill=0.7, world=0.30, exposure=0.0, warm=True)
    k.metal('obsidian', '#1d1818', dirt='#4d2716', edge='#8f7a70', dirt_amount=0.42, scale=4, metallic=0.35, rough=0.26)
    k.metal('rost', '#5c3220', dirt='#1d100b', edge='#b06a3c', dirt_amount=0.5, scale=9, metallic=0.2, rough=0.7)
    k.lit('glut', '#d8420f', 1.1)
    k.lit('augenglut', '#ffb24a', 4.0)
    k.soft('horn', '#2b2020', '#0c0808', light='#5c4640', rough=0.4, spec=0.5)
    k.joint('leib', 'root', (0, 0, 0))
    # Hinterleib: fuenf Schilde, nach hinten schmaler
    for i in range(6):
        t = i / 5
        segment(k, 'leib', (0.62 - 0.30 * i, 0, 0.80 + 0.10 * math.sin(math.pi * t)), 0.52 - 0.14 * t, (0.46, 1.02, 0.66), rot=(0, 12, 0), line='schild%d' % i)
        for y in (-1, 1):
            void.rod(k, 'leib', 'rost', (0.55 - 0.30 * i, y * (0.46 - 0.12 * t), 0.86), (0.40 - 0.30 * i, y * (0.70 - 0.16 * t), 1.00), 0.055, 0.008, line='dorn%d' % i)
    # Schwanz: im Bogen ueber den Leib nach vorn
    a = np.radians(np.linspace(250, 38, 11))
    pts = [(-0.58 + 0.80 * math.cos(q), 0.0, 1.58 + 0.80 * math.sin(q)) for q in a]
    for i, p in enumerate(pts):
        r = 0.235 - 0.010 * i
        way = np.degrees(math.atan2(math.cos(a[i]), -math.sin(a[i])))
        segment(k, 'leib', p, r, (1.05, 0.92, 0.80), rot=(0, way, 0), line='schwanz%d' % i)
        void.rod(k, 'leib', 'rost', p, (p[0] + 0.40 * math.cos(a[i]), 0, p[2] + 0.40 * math.sin(a[i])), 0.05, 0.006, line='zacke%d' % i)
    x, _, z = pts[-1]
    segment(k, 'leib', (x + 0.045, 0, z - 0.09), 0.16, (1.0, 0.9, 1.0), line='gelenk')
    segment(k, 'leib', (x + 0.09, 0, z - 0.17), 0.21, (0.9, 0.9, 1.2), line='blase')
    ash.wulst(k, 'leib', 'horn', [(x + 0.18, 0, z - 0.34), (x + 0.30, 0, z - 0.52), (x + 0.48, 0, z - 0.60)], 0.055, line='stachel')
    void.rod(k, 'leib', 'augenglut', (x + 0.44, 0, z - 0.59), (x + 0.68, 0, z - 0.60), 0.05, 0.004, line='spitze')
    # Acht Beine
    for i in range(4):
        bx, spread = 0.52 - 0.33 * i, 0.55 - 0.42 * i
        for y in (-1, 1):
            chain(k, 'leib', 'obsidian', [(bx, y * 0.36, 0.76), (bx + 0.16 * spread, y * 0.78, 1.10 - 0.04 * i), (bx + 0.52 * spread, y * 1.12, 0.52), (bx + 0.72 * spread, y * 1.24, 0.02)], (0.10, 0.085, 0.065, 0.018), 'bein%d%d' % (i, y))
    # Scheren
    for y, up in ((-1, -0.34), (1, 0.30)):
        chain(k, 'leib', 'obsidian', [(0.72, y * 0.34, 0.84), (1.02, y * 0.86, 1.02 + up * 0.5), (1.44, y * 0.92, 0.86 + up)], (0.12, 0.12, 0.13), 'arm%d' % y)
        c = (1.62, y * 0.80, 0.86 + up)
        segment(k, 'leib', c, 0.25, (1.25, 0.72, 0.80), rot=(0, 0, -y * 24), line='schere%d' % y)
        for side, long in ((1, 0.52), (-1, 0.40)):
            ash.wulst(k, 'leib', 'obsidian', [(c[0] + 0.18, c[1] + side * 0.12, c[2]), (c[0] + 0.18 + long * 0.55, c[1] + side * 0.21 - y * 0.10, c[2] + 0.02), (c[0] + 0.18 + long, c[1] + side * 0.05 - y * 0.20, c[2])], 0.075, line='finger%d%d' % (y, side))
            void.rod(k, 'leib', 'rost', (c[0] + 0.10 + long, c[1] + side * 0.07 - y * 0.19, c[2]), (c[0] + 0.34 + long, c[1] - side * 0.02 - y * 0.26, c[2]), 0.072, 0.006, line='klaue%d%d' % (y, side))
    # Gesicht: ein uralter Mensch, in den Panzer eingewachsen; die andere Haelfte ist Schale
    b = h.body
    person.face(k, h)
    for s in 'lr':
        eye = b.bone['eye_' + s]
        k.ball('head', 'augenglut', eye[0] - b.head_of('head') + [0.030, 0, 0], 0.040, scale=(0.7, 1.2, 0.7), line='glutauge')
    ash.plate(k, 'head', 'obsidian', [(-0.10, 0.215, 0.205, 0.03), (0.10, 0.245, 0.235, 0.03), (0.30, 0.235, 0.225, 0.01), (0.46, 0.14, 0.14, -0.02), (0.50, 0.02, 0.02, -0.03)], arc=(28, 322), line='haube', thick=0.05, trim='rost', trim_r=0.022, trim_rows=(0,))
    for y in (-1, 1):
        for i in range(3):
            void.rod(k, 'head', 'horn', (-0.02 - 0.06 * i, y * 0.17, 0.32 - 0.06 * i), (-0.26 - 0.12 * i, y * (0.42 + 0.05 * i), 0.62 - 0.14 * i), 0.055, 0.006, line='horn%d%d' % (y, i))
        void.rod(k, 'head', 'horn', (0.16, y * 0.13, -0.16), (0.36, y * 0.06, -0.30), 0.045, 0.006, line='kiefer%d' % y)
    h.pose(person.P(person.STAND, x=0.86, z=0.92 - b.head_of('head')[2], twist=0, turn=0, waist=0, chest=0, tilt=0, neck=0, head=0, hr=None, hl=None))
