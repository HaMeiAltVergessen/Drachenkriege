"""Haende: Fingerhaltung je Hand und Handgelenk nach Richtung statt nach Augenmass. Reihenfolge: fingers() vor person.face/hands, dann h.pose(), dann hold()/turn().
hold = Faust genau um einen Griff (Gelenk mit Klinge nach +z), turn = Finger und Handflaeche zeigen in gegebene Richtungen (Wurzelkoordinaten: x vorn, y links, z oben)."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

from skin import mat4, matrix, place, unit

FINGERS = ('index', 'middle', 'ring', 'pinky')
# Beugung der drei Fingerglieder (Grad, gegen die Handflaeche), Daumen (vor, quer zum Zeigefinger, zur Handflaeche) je Glied
SHAPE = dict(
    griff=((68, 150, 205), ((0.62, -0.30, 0.72), (0.45, 0.55, 0.62), (0.25, 0.95, 0.15))),
    faust=((82, 175, 250), ((0.62, -0.30, 0.72), (0.40, 0.60, 0.55), (0.15, 0.98, 0.05))),
    locker=((20, 48, 68), ((0.80, -0.52, 0.30), (0.92, -0.25, 0.28), (0.96, -0.05, 0.25))),
    schale=((14, 32, 46), ((0.62, -0.72, 0.30), (0.80, -0.50, 0.32), (0.88, -0.32, 0.34))),
    offen=((2, 10, 18), ((0.60, -0.78, 0.16), (0.78, -0.60, 0.16), (0.85, -0.50, 0.16))))


def fingers(b, r='griff', l='griff'):
    """Fingerhaltung je Hand, Namen aus SHAPE. Vor person.face / person.hands aufrufen."""
    b.open = b.open.copy()
    for side, name in (('r', r), ('l', l)):
        ids, out = _bend(b, side, *SHAPE[name])
        b.open[ids] = out - b.v[ids]
    b.palm = (1.0, 1.0)


def _bend(b, side, curl, thumb):
    """Finger aus der offenen Hand heraus gliedweise beugen, an den Gelenken weich ueberblendet."""
    s = '_' + side
    wrist, along, palm, axis, _ = frame(b, side)
    hinge = unit(np.cross(along, palm))
    ids = np.where((b.of['hand' + s] > 0.25) & ((b.v[:, 1] > 0) == (side == 'l')))[0]
    v = b.v[ids] + b.open[ids] * b.size
    names = ('thumb',) + FINGERS
    joint = {n: [b.bone['%s_0%d%s' % (n, i, s)][0] for i in (1, 2, 3)] + [b.bone[n + '_03' + s][1]] for n in names}
    near = []
    for n in names:
        best = np.full(len(ids), 9.0)
        for p, q in zip([wrist] + joint[n][:3], joint[n]):
            u = np.clip((v - p) @ (q - p) / ((q - p) @ (q - p)), 0, 1)
            best = np.minimum(best, np.linalg.norm(v - p - u[:, None] * (q - p), axis=1))
        near.append(best)
    near = _vote(b, ids, np.array(near))
    own, order = np.argmin(near, 0), np.sort(near, 0)
    clear = order[1] - order[0]  # am Uebergang zum Nachbarn weich auslaufen, sonst reisst die Haut
    out = v.copy()
    soft = 0.011 * b.size
    for i, n in enumerate(names):
        mine = own == i
        j = joint[n]
        way = [unit(j[a + 1] - j[a]) for a in range(3)]
        if n == 'thumb':
            goal = [unit(f * along + a * axis + p * palm) for f, a, p in thumb]
        else:
            fan = (i - 2.4) * 0.05 * (curl[0] < 40)
            goal = [np.array(Matrix.Rotation(math.radians(c * (0.86 + 0.07 * i)), 3, Vector(hinge))) @ unit(along + fan * axis) for c in curl]
        p, base = v[mine], j[0]
        new = p
        for a in range(3):
            r = np.array(Vector(way[a]).rotation_difference(Vector(goal[a])).to_matrix())
            back = way[a] if a == 0 else unit(way[a] + way[a - 1])
            t = np.clip(((p - j[a]) @ back) / (2 * soft) + 0.5, 0, 1)[:, None]
            t = t * t * (3 - 2 * t)
            new = new * (1 - t) + ((p - j[a]) @ r.T + base) * t
            base = base + r @ (j[a + 1] - j[a])
        full = np.clip(clear[mine] / ((0.018 if n == 'thumb' else 0.0025) * b.size), 0, 1)[:, None]
        if n != 'thumb':  # jenseits der Schwimmhaut gehoert die Haut ganz dem Finger
            full = np.maximum(full, np.clip(((p - j[0]) @ way[0])[:, None] / (0.020 * b.size) - 0.5, 0, 1))
        out[mine] = p + (new - p) * full * full * (3 - 2 * full)
    return ids, out


def _vote(b, ids, near, rounds=14):
    """Abstaende ueber die Haut mitteln: benachbarte Finger haengen nur am Ansatz zusammen, so gehoert jeder Punkt dem richtigen."""
    new = np.full(len(b.v), -1)
    new[ids] = np.arange(len(ids))
    f = new[b.f]
    f = f[(f >= 0).all(1)]
    e = np.concatenate([f, np.roll(f, 1, 1)]).reshape(2, -1)
    count = np.bincount(e[0], minlength=len(ids)) + np.bincount(e[1], minlength=len(ids)) + 1
    for _ in range(rounds):
        near = np.stack([(d + np.bincount(e[0], d[e[1]], len(ids)) + np.bincount(e[1], d[e[0]], len(ids))) / count for d in near])
    return near


def frame(b, side):
    """Ruhehaltung der Hand: Handgelenk, Fingerrichtung, Handflaeche, Achse der Faust (Zeigefinger -> kleiner Finger) und ihre Mitte."""
    s = '_' + side
    wrist, knuckle = b.bone['hand' + s][0], b.bone['middle_01' + s][0]
    along = unit(knuckle - wrist)
    axis = unit(b.bone['pinky_01' + s][0] - b.bone['index_01' + s][0])
    palm = unit(np.cross(axis, along)) * (-1 if side == 'r' else 1)
    mid = knuckle + (0.034 * palm - 0.010 * along) * b.size
    return wrist, along, palm, axis, mid



def _basis(a, b):
    """Rechtwinkliges Dreibein: erste Achse a, zweite moeglichst b."""
    a = unit(np.asarray(a, float))
    b = unit(np.asarray(b, float) - a * (np.asarray(b, float) @ a))
    return np.stack([a, b, np.cross(a, b)], 1)


def _set(h, side, solve, elbow, quiet=False):
    """solve(Unterarmrichtung) -> (Drehung der Hand, Ort des Handgelenks) in der Welt. Unterarm dreht mit, damit das Gelenk nicht wringt."""
    k, b = h.k, h.body
    fore, hand = 'fore_' + side, 'hand_' + side
    way = np.array([1.0, 0, 0])
    for _ in range(6):
        turn, wrist = solve(way)
        k.placed = {}
        back = np.linalg.inv(np.array(Matrix.Rotation(k.yaw, 3, 'Z')))
        h._reach('arm_' + side, fore, back @ wrist, elbow)
        bpy.context.view_layer.update()
        f = k.placed[fore]
        way = -f[:3, 2]
    end = f[:3, 3] + way * h.home[hand].length
    rest = f[:3, :3] @ b.bind[fore][:3, :3].T
    q = Matrix((turn @ rest.T).tolist()).to_quaternion()
    twist = 2 * math.atan2(Vector(q[1:]) @ Vector(way), q[0])
    twist = (twist + math.pi) % (2 * math.pi) - math.pi
    roll = np.array(Quaternion(Vector(way), twist * 0.6).to_matrix())
    place(k, fore, matrix(roll @ f[:3, :3], f[:3, 3]))
    place(k, hand, matrix(turn @ b.bind[hand][:3, :3], end))
    bpy.context.view_layer.update()
    _, along, *_ = frame(b, side)
    bend = math.degrees(math.acos(np.clip((turn @ along) @ way, -1, 1)))
    miss = np.linalg.norm(end - wrist)
    if miss > 0.01 and not quiet:
        print('WARNUNG Hand %s liegt %.0f mm neben dem Ziel' % (side, miss * 1000))
    if bend > 70 and not quiet:
        print('WARNUNG Handgelenk %s um %.0f Grad geknickt' % (side, bend))
    return end - wrist


def hold(h, side, joint, z, elbow=(-0.6, 0.0, 0.0), flip=False, x=0.0, quiet=False):
    """Faust um den Griff: Mitte bei (x, 0, z) des Gelenks `joint`, Zeigefinger zur Klinge (flip = umgekehrt)."""
    wrist0, along, _, axis, mid = frame(h.body, side)
    m = mat4(h.k.joints[joint].matrix_world)
    up = unit(m[:3, 2]) * (-1 if flip else 1)
    goal = (m @ [x, 0, z, 1])[:3]

    def solve(way):
        turn = _basis(-up, way) @ _basis(axis, along).T
        return turn, goal - turn @ (mid - wrist0)
    return _set(h, side, solve, elbow, quiet)


def both(h, joint, right, left, elbow_r=(-0.7, -0.7, -0.1), elbow_l=(-0.3, 0.9, -0.2), flip=False):
    """Beide Faeuste an einem Griff (Hoehen `right`, `left`): rueckt das Wurzelgelenk der Waffe heran, bis beide Arme reichen."""
    k = h.k
    for i in range(30):
        off = hold(h, 'r', joint, right, elbow_r, flip, quiet=True) + hold(h, 'l', joint, left, elbow_l, flip, quiet=True)
        if np.linalg.norm(off) < 0.004:
            break
        set_at(k, joint, np.array(k.joints[joint].matrix_world.translation) + off)
    hold(h, 'r', joint, right, elbow_r, flip)
    hold(h, 'l', joint, left, elbow_l, flip)


def turn(h, side, at, way, palm, elbow=(-0.6, 0.0, 0.0)):
    """Leere oder offene Hand: Handgelenk bei `at`, Finger nach `way`, Handflaeche nach `palm`."""
    _, along, flat, *_ = frame(h.body, side)
    r = _basis(h.world(way), h.world(palm)) @ _basis(along, flat).T
    return _set(h, side, lambda _: (r, h.world(at)), elbow)


def palm_at(h, side, off=0.05, out=0.09):
    """Weltpunkt ueber der Handflaeche: `out` vom Handgelenk Richtung Finger, `off` von der Haut weg."""
    wrist, along, palm, *_ = frame(h.body, side)
    m = mat4(h.k.joints['hand_' + side].matrix_world) @ np.linalg.inv(h.body.bind['hand_' + side])
    return (m @ [*(wrist + along * out + palm * off), 1])[:3]


def set_at(k, joint, world):
    """Setzt ein Wurzelgelenk auf einen Weltpunkt."""
    k.joints[joint].location = Matrix.Rotation(-k.yaw, 3, 'Z') @ Vector(world)
    bpy.context.view_layer.update()
