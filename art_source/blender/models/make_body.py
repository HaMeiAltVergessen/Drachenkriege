"""Erzeugt models/<figur>_body.blend (Koerper mit Anatomie, Fausthaltung, Gewichten) mit MPFB. Nur noetig, wenn sich die Statur aendern soll:
$env:BLENDER_USER_RESOURCES = "<repo>\\art_source\\.tools\\profile"   # dort ist MPFB installiert, siehe docs/art_pipeline.md
blender -b --python make_body.py -- <murum|lythrun|hohl> <ansicht.png>
Danach braucht kein Render mehr das Plugin. Achsen im Ergebnis: Blick +X, links +Y, Boden z 0."""
import importlib
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
SVC = 'bl_ext.user_default.mpfb.services.'
human = importlib.import_module(SVC + 'humanservice').HumanService
target = importlib.import_module(SVC + 'targetservice').TargetService

MACRO = dict(gender=1.0, age=0.6, muscle=1.0, weight=0.58, height=0.6, proportions=1.0,
             race=dict(asian=0.0, caucasian=1.0, african=0.0))
# Glied dicker machen, ohne es zu verlaengern: Anteil der Laenge -> Zuwachs des Radius
THICK = {'upperarm_': ([0.0, 0.2, 0.55, 0.85, 1.0], [0.05, 0.22, 0.30, 0.20, 0.12]), 'lowerarm_': ([0.0, 0.25, 0.6, 1.0], [0.12, 0.18, 0.12, 0.0])}
FORE = 0.297  # Laenge des Unterarms; die Muskel-Regler verkuerzen ihn sonst
NECK = 0.05  # so viel laenger wird der Hals, der Kopf wandert mit
SLOPE = 0.028  # so tief faellt der Nackenmuskel zwischen Hals und Schulter
# Rueckenmuskeln als Woelbung: (|y|, z, Breite y, Breite z, Hoehe in m)
BACK = ((0.170, 1.35, 0.045, 0.080, 0.030), (0.120, 1.465, 0.038, 0.038, 0.024), (0.050, 1.545, 0.035, 0.050, 0.012), (0.040, 1.14, 0.022, 0.110, 0.018),
        (0.0, 1.28, 0.014, 0.200, -0.016), (0.10, 1.17, 0.045, 0.060, -0.010), (0.060, 1.41, 0.018, 0.060, -0.010), (0.130, 1.395, 0.045, 0.012, -0.008))
DETAIL = {'torso-muscle-pectoral-incr': 1.0, 'torso-muscle-dorsi-incr': 1.0, 'torso-vshape-incr': 0.8, 'measure-shoulder-dist-incr': 0.9,
          'torso-scale-horiz-incr': 0.35, 'torso-scale-depth-incr': 0.25,
          'neck-scale-horiz-incr': 0.45, 'neck-scale-depth-incr': 0.4, 'head-square': 0.4, 'chin-width-incr': 0.4,
          'head-scale-horiz-incr': 0.25, 'head-scale-vert-incr': 0.25, 'head-scale-depth-incr': 0.25}
for side in 'lr':
    DETAIL.update({side + '-upperarm-muscle-incr': 1.0, side + '-upperarm-shoulder-muscle-incr': 1.0, side + '-lowerarm-muscle-incr': 1.0,
                   side + '-lowerarm-scale-depth-incr': 0.7})

FIGURE = sys.argv[sys.argv.index('--') + 1]
if FIGURE == 'lythrun':  # athletisch und schlanker, feineres Gesicht; Schultern zwischen altem Lythrun und Murum
    MACRO.update(age=0.5, muscle=0.80, weight=0.48)
    NECK, SLOPE = 0.025, 0.02
    THICK = {'upperarm_': ([0.0, 0.2, 0.55, 0.85, 1.0], [0.0, 0.08, 0.12, 0.08, 0.04])}
    BACK = tuple((y, z, wy, wz, high * 0.6) for y, z, wy, wz, high in BACK)
    DETAIL = {'torso-muscle-pectoral-incr': 0.6, 'torso-muscle-dorsi-incr': 0.5, 'torso-vshape-incr': 0.8, 'measure-shoulder-dist-incr': 0.25,
              'torso-scale-horiz-incr': 0.15, 'neck-scale-horiz-incr': 0.2, 'neck-scale-depth-incr': 0.2, 'head-oval': 0.5, 'chin-width-incr': 0.15,
              'chin-prominent-incr': 0.3, 'head-scale-horiz-incr': 0.15, 'head-scale-vert-incr': 0.2, 'head-scale-depth-incr': 0.2}

CURL = ((2, 60), (1, 92), (0, 62))  # Beugung der Fingerglieder in Ruhe (Faust)
THUMB = ((2, 35), (1, 30), (0, 34))
if FIGURE == 'hohl':  # ausgezehrte Leiche (Welt 3): Haut ueber Knochen, lange Finger halb gekruemmt; Rippen kerbt lib/corpse.py ein
    MACRO.update(age=0.86, muscle=0.12, weight=0.0, height=0.72)
    NECK, SLOPE, FORE = 0.03, 0.0, 0.29
    CURL, THUMB = ((2, 26), (1, 34), (0, 18)), ((2, 10), (1, 8), (0, 6))
    THICK = {'upperarm_': ([0.0, 0.3, 0.6, 1.0], [-0.05, -0.30, -0.28, -0.05]), 'lowerarm_': ([0.0, 0.3, 0.7, 1.0], [-0.05, -0.18, -0.15, 0.0]),
             'thigh_': ([0.0, 0.3, 0.7, 1.0], [-0.10, -0.32, -0.28, -0.05]), 'calf_': ([0.0, 0.3, 0.7, 1.0], [-0.05, -0.30, -0.20, 0.0])}
    BACK = ((0.095, 1.30, 0.050, 0.075, 0.020), (0.060, 1.20, 0.022, 0.16, -0.014), (0.0, 1.25, 0.016, 0.260, 0.014), (0.05, 0.98, 0.05, 0.05, -0.012))
    DETAIL = {'torso-vshape-incr': 0.5, 'torso-scale-depth-decr': 0.2, 'measure-waist-circ-decr': 1.0, 'measure-hips-circ-decr': 0.8, 'measure-neck-circ-decr': 0.8,
              'stomach-tone-incr': 0.6, 'head-fat-decr': 1.0, 'head-age-incr': 0.6, 'head-scale-vert-incr': 0.3, 'breast-volume-vert-down': 0.0}
    for side in 'lr':
        DETAIL.update({side + '-cheek-bones-incr': 1.0, side + '-cheek-volume-decr': 1.0, side + '-cheek-inner-decr': 1.0, side + '-hand-fingers-length-incr': 1.0,
                       side + '-hand-scale-incr': 0.5, side + '-hand-fingers-diameter-decr': 0.6})

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
h = human.create_human(macro_detail_dict=MACRO)
for name, value in DETAIL.items():
    path = target.target_full_path(name)
    if not path:
        raise SystemExit('FEHLER kein Regler ' + name)
    target.load_target(h, path, weight=value, name=name)
rig = human.add_builtin_rig(h, 'game_engine')
bones = {b.name: (np.array(b.head_local), np.array(b.tail_local)) for b in rig.data.bones}

# Form mit allen Reglern auslesen, nur den Koerper (ohne Hilfsflaechen) behalten
mix = h.shape_key_add(name='mix', from_mix=True)
co = np.array([v.co[:] for v in mix.data])
names = [g.name for g in h.vertex_groups]
body = h.vertex_groups['body'].index
keep = np.array([any(g.group == body and g.weight > 0.5 for g in v.groups) for v in h.data.vertices])
new = np.cumsum(keep) - 1
faces = [[int(new[i]) for i in p.vertices] for p in h.data.polygons if all(keep[i] for i in p.vertices)]
idx = {n: i for i, n in enumerate(names) if n in bones}
W = {n: np.zeros(int(keep.sum())) for n in idx}
extra = {n: np.zeros(int(keep.sum()), bool) for n in ('scalp', 'ears', 'lips')}
back = {i: n for n, i in idx.items()}
for v in h.data.vertices:
    if keep[v.index]:
        for g in v.groups:
            n = names[g.group]
            if n in W:
                W[n][new[v.index]] = g.weight
            if n in extra and g.weight > 0.5:
                extra[n][new[v.index]] = True
co = co[keep]

for s in 'lr':
    a, e = bones['lowerarm_' + s]
    e = bones['hand_' + s][0]
    axis, long = (e - a) / np.linalg.norm(e - a), np.linalg.norm(e - a)
    chain = [n for n in W if n.endswith('_' + s) and n.split('_')[0] in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky')]
    w = np.clip(sum(W[n] for n in chain) + W['lowerarm_' + s], 0, 1)
    co = co + axis * ((FORE - long) * np.clip((co - a) @ axis / long, 0, 1) * w)[:, None]
    for n in chain:
        bones[n] = tuple(p + axis * (FORE - long) for p in bones[n])
    bones['lowerarm_' + s] = (a, a + axis * FORE)

for name, (at, grow) in THICK.items():
    for s in 'lr':
        a, e = bones[name + s]
        axis = (e - a) / np.linalg.norm(e - a)
        t = (co - a) @ axis
        out = co - a - t[:, None] * axis
        co = co + out * (np.interp(t / np.linalg.norm(e - a), at, grow) * W[name + s])[:, None]

# Faust: Fingerglieder um die Knoechellinie beugen, Daumen darueber legen
def turn(points, origin, axis, deg):
    m = np.array(Matrix.Rotation(math.radians(deg), 3, Vector(axis)))
    return (points - origin) @ m.T + origin


flat = co.copy()  # offene Hand: Finger leicht gespreizt und kaum gebeugt, als Abstand zur Faust gespeichert
for s, sign in (('l', 1), ('r', -1)):
    knuckle = bones['index_01_' + s][0] - bones['pinky_01_' + s][0]
    knuckle /= np.linalg.norm(knuckle)
    for f, fan in (('index', 9), ('middle', 2), ('ring', -5), ('pinky', -12)):
        chain = ['%s_0%d_%s' % (f, i, s) for i in (1, 2, 3)]
        ahead = bones['middle_01_' + s][0] - bones['hand_' + s][0]
        w = sum(W[c] for c in chain)
        flat = flat * (1 - w[:, None]) + turn(flat, bones[chain[0]][0], np.cross(ahead / np.linalg.norm(ahead), knuckle), fan) * w[:, None]
        for i, deg in CURL:
            w = sum(W[c] for c in chain[i:])
            co = co * (1 - w[:, None]) + turn(co, bones[chain[i]][0], knuckle, -deg * sign) * w[:, None]
    fwd = bones['middle_01_' + s][0] - bones['hand_' + s][0]
    fwd /= np.linalg.norm(fwd)
    palm = np.cross(knuckle, fwd) * sign
    for (i, deg), ax in zip(THUMB, (fwd,) * 3):
        w = sum(W['thumb_0%d_%s' % (j, s)] for j in range(i + 1, 4))
        co = co * (1 - w[:, None]) + turn(co, bones['thumb_0%d_%s' % (i + 1, s)][0], ax, -deg * sign) * w[:, None]
    grip = bones['middle_01_' + s][0] - fwd * 0.012 + palm * 0.030
    eye = h.vertex_groups['helper-%s-eye' % s].index
    at = np.array([mix.data[v.index].co[:] for v in h.data.vertices if any(g.group == eye for g in v.groups)])
    bones['eye_' + s] = (at.mean(0), at.max(0))
    bones['grip_' + s] = (grip, grip + knuckle)

# Gewichte auf die Gelenke des Baukastens zusammenfassen
JOINT = {'pelvis': 'hips', 'spine_01': 'waist', 'spine_02': 'waist', 'spine_03': 'chest', 'neck_01': 'neck', 'head': 'head', 'clavicle': 'chest',
         'upperarm': 'arm', 'lowerarm': 'fore', 'thigh': 'thigh', 'calf': 'shin', 'foot': 'foot', 'ball': 'toe', 'Root': 'hips'}
joints = {}
for n, w in W.items():
    base, side = (n[:-2], n[-2:]) if n[-2:] in ('_l', '_r') else (n, '')
    j = JOINT.get(n) or (JOINT.get(base, 'hand') + ('' if base == 'clavicle' else side))
    joints[j] = joints.get(j, 0) + w

def axes(p):  # Blick -Y -> +X, links +X -> +Y
    p = np.asarray(p)
    return np.stack([-p[..., 1], p[..., 0], p[..., 2]], -1)


spread = axes(flat - co)
co = axes(co)
low = co[:, 2].min()
co[:, 2] -= low
mesh = bpy.data.meshes.new('tmp')
mesh.from_pydata(co.tolist(), [], faces)
normal = np.array([v.normal[:] for v in mesh.vertices])
torso = np.clip(sum(joints[j] for j in ('chest', 'waist', 'hips', 'neck')), 0, 1) ** 2
rear = np.clip((0.25 - normal[:, 0]) / 0.6, 0, 1) * torso
for y, z, wy, wz, high in BACK:
    co = co + normal * (high * rear * np.exp(-0.5 * (((np.abs(co[:, 1]) - y) / wy) ** 2 + ((co[:, 2] - z) / wz) ** 2)))[:, None]
# Hals: Nackenmuskel absenken, dann den Kopf anheben (Hals streckt sich dazwischen)
side = np.abs(co[:, 1])
co[:, 2] -= SLOPE * np.exp(-0.5 * ((side - 0.135) / 0.045) ** 2) * np.clip((co[:, 2] - 1.48) / 0.08, 0, 1) * (1 - joints['head'])
up = np.clip((co[:, 2] - 1.585) / 0.10, 0, 1)
co[:, 2] += NECK * np.clip(joints['head'] + joints['neck'] * up * up * (3 - 2 * up), 0, 1)
me = bpy.data.meshes.new(FIGURE + '_body')
me.from_pydata(co.tolist(), [], faces)
ob = bpy.data.objects.new(FIGURE + '_body', me)
for p in me.polygons:
    p.use_smooth = True
me.attributes.new('offen', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', spread.astype(np.float32).ravel())
for j, w in list(joints.items()) + [(n, m.astype(float)) for n, m in extra.items()]:
    g = ob.vertex_groups.new(name=j)
    for i in np.nonzero(w > 1e-4)[0]:
        g.add([int(i)], float(w[i]), 'REPLACE')
pts = {n: [(axes(p) - [0, 0, low]).round(5).tolist() for p in v] for n, v in bones.items()}
for n in pts:
    for p in pts[n] if n in ('head', 'eye_l', 'eye_r') else pts[n][1:] if n == 'neck_01' else ():
        p[2] = round(p[2] + NECK, 5)
ob['bones'] = json.dumps(pts)
print('KOERPER', len(co), 'Punkte, Hoehe', round(float(co[:, 2].max()), 3))
bpy.context.scene.collection.objects.link(ob)
bpy.data.libraries.write(os.path.join(HERE, FIGURE + '_body.blend'), {ob}, compress=True)

# Ansicht zum Pruefen
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.cycles.samples = 24
s.render.resolution_x, s.render.resolution_y = 1900, 1000
for o in list(s.collection.all_objects):
    if o != ob:
        o.hide_render = True
for i, a in enumerate((-90, -38, 0, 90)):
    c = ob.copy()
    m = c.modifiers.new('s', 'SUBSURF')
    m.render_levels = 1
    c.location, c.rotation_euler.z = (i * 1.15 - 1.75, 0, 0), math.radians(a)
    s.collection.objects.link(c)
ob.hide_render = True
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c'))
cam.data.type, cam.data.ortho_scale = 'ORTHO', 4.7
cam.location, cam.rotation_euler = (0, -10, 0.98), (math.pi / 2, 0, 0)
s.collection.objects.link(cam)
s.camera = cam
sun = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN'))
sun.data.energy, sun.rotation_euler = 4, (0.9, 0, -0.7)
s.collection.objects.link(sun)
s.render.filepath = os.path.abspath(sys.argv[-1])
bpy.ops.render.render(write_still=True)
