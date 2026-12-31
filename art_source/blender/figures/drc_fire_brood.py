"""Feuerbrut: lebender, brennender Stein magischer Natur. Eine berstende Schale aus Fels, darin Glut, aus deren Spalten schon die Glutlinge blicken."""
import math

import bpy
import numpy as np

import demon
import gear
import surface
from mathutils import Vector

FILES = {'units/enemies/drc_fire_brood': 0}
SETUP = dict(ppm=196.0)
PORTRAIT = (0.0, 0.0, 0.86, 1.62)
PAINT = surface.brush(glow=('glut', 'flamme', 'kern'), halo=0.90, fine=('zeichen', 'auge'), quiet=('zeichen',), deep=(0.110, 0.045, 0.035), ink=np.array([0.075, 0.034, 0.028], np.float32))


def rock(k, joint, mat, at, way, wide, thick, seed, line):
    """Kantiger Brocken: flache Schale, Aussenseite nach `way`."""
    import bmesh
    rng = np.random.default_rng(seed)
    p = rng.normal(0, 1, (22, 3))
    p /= np.linalg.norm(p, axis=1, keepdims=True)
    p *= rng.uniform(0.86, 1.08, (22, 1)) * [wide, wide * rng.uniform(0.75, 1.15), thick]
    bm = bmesh.new()
    for q in p:
        bm.verts.new(q)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    me = bpy.data.meshes.new('brocken')
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new('brocken', me)
    k.scene.collection.objects.link(o)
    turn = [math.degrees(v) for v in Vector(way).to_track_quat('Z', 'Y').to_euler()]
    return k._finish(o, joint, mat, tuple(at), turn, 0.014, line)


def build(k, variant):
    demon.mats(k)
    surface.studio(k, key=5.0, rim=5.0, ground='#6a3216')
    demon.ember_hide(k, 'fels', 5.5, hot=2.4, tones=('#4a3b36', '#150d0b', '#94817a'), spread=-0.02)
    demon.ember_hide(k, 'kern', 5.0, hot=3.4, tones=('#d2430c', '#6e1604', '#ff8c34'), spread=0.30)
    k.soft('dunkel', '#1a0603', '#0a0201')
    k.joint('leib', 'root', (0, 0, 0.74))
    k.rot('leib', 4, roll=-5)
    k.ball('leib', 'kern', (0, 0, 0), 0.440, scale=(1, 1, 1.10), line='kern')
    # Schale: Brocken gleichmaessig verteilt, vorn und oben klaffen Spalten
    n = 44
    i = np.arange(n) + 0.5
    phi, z = i * math.pi * (3 - math.sqrt(5)), 1 - 2 * i / n
    ways = np.stack([np.sqrt(1 - z ** 2) * np.cos(phi), np.sqrt(1 - z ** 2) * np.sin(phi), z], 1)
    gaps = np.array([(0.62, -0.62, 0.42), (0.95, -0.05, -0.05), (0.05, -0.96, 0.02), (0.10, 0.0, 1.0)])
    gaps /= np.linalg.norm(gaps, axis=1, keepdims=True)
    for j, w in enumerate(ways):
        near = (gaps @ w).max()
        if near > 0.945:
            continue
        lift = 0.050 * max(0.0, w[2]) + 0.03 * (j % 3 == 0)
        rock(k, 'leib', 'fels', w * [1, 1, 1.10] * (0.445 + lift), w, 0.185 if near < 0.80 else 0.135, 0.095, j, 'fels%d' % j)
    for j, (a, up, r) in enumerate(((20, 0.72, 0.085), (150, 0.80, 0.070), (265, 0.74, 0.075), (320, 0.92, 0.050), (85, 0.98, 0.045))):  # oben loesen sich Brocken und schweben
        q = math.radians(a)
        rock(k, 'leib', 'fels', (0.30 * math.cos(q), 0.30 * math.sin(q), up), (math.cos(q), math.sin(q), 0.7), r, r * 0.6, 50 + j, 'brocken%d' % j)
    # Blicke aus den Spalten: je zwei Glutaugen
    for g, size in zip(gaps[:3], (1.6, 1.35, 1.35)):
        k.joint('spalt%.2f' % g[0], 'leib', tuple(g * [1, 1, 1.10] * 0.440))
        j = 'spalt%.2f' % g[0]
        k.joints[j].rotation_euler = (0, math.radians(-18) * g[2], math.atan2(g[1], g[0]))
        for y in (-1, 1):
            k.ball(j, 'dunkel', (0.005, y * 0.048 * size, 0.030 * size), 0.040 * size, scale=(0.5, 1.15, 0.72), rot=(y * 34, 0, 0), line='auge')
            k.ball(j, 'glutkern', (0.026, y * 0.043 * size, 0.026 * size), 0.017 * size, scale=(0.5, 1, 1), line='kern_a')
    # Vier Stummelbeine aus Fels
    for j, a in enumerate((-48, 42, 138, -142)):
        q = math.radians(a)
        c, s = math.cos(q), math.sin(q)
        rock(k, 'root', 'fels', (0.33 * c, 0.33 * s, 0.30), (c, s, 0.3), 0.145, 0.115, 70 + j, 'bein%d' % j)
        rock(k, 'root', 'fels', (0.44 * c, 0.44 * s, 0.125), (0.2 * c, 0.2 * s, 1), 0.150, 0.115, 80 + j, 'fuss%d' % j)
        k.ball('root', 'glut', (0.39 * c, 0.39 * s, 0.215), 0.085, line='glut_b%d' % j)
    gear.flame(k, 'leib', (0.02, 0, 0.36), high=0.62, wide=0.170, light=12.0, sparks=16)
    gear.glow_lamp(k, 'root', (0.55, -0.55, 0.50), '#ff8a3a', 5.0)
