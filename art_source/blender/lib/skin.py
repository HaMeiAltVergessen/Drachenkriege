"""Echter Koerper (models/<name>.blend) an den Gelenken des Kit. Kleidung wird in Ruhehaltung am Koerper abgeformt (rays) und
bekommt die Gewichte der naechsten Hautpunkte (bind); verformt wird mit Dual-Quaternionen (keine eingefallenen Schultern)."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from body import Part, mat4, set_mesh, set_tone

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models')
BONE = dict(hips='pelvis', waist='spine_01', chest='spine_03', neck='neck_01', head='head', arm='upperarm', fore='lowerarm', hand='hand',
            thigh='thigh', shin='calf', foot='foot', toe='ball')
CHAIN = (('waist', 'hips'), ('chest', 'waist'), ('neck', 'chest'), ('head', 'neck'))
SIDE = (('arm', 'chest'), ('fore', 'arm'), ('hand', 'fore'), ('thigh', 'hips'), ('shin', 'thigh'), ('foot', 'shin'), ('toe', 'foot'))


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def frame(down, front):
    """Drehung mit -z laengs `down`, y = Scharnier, x moeglichst nach `front`."""
    z = -unit(np.asarray(down, float))
    y = unit(np.cross(z, front))
    return np.stack([np.cross(y, z), y, z], 1)


def matrix(rot, at):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = rot, at
    return m


class Body:
    def __init__(self, kit, name):
        self.kit = kit
        with bpy.data.libraries.load(os.path.join(MODELS, name + '.blend')) as (src, dst):
            dst.objects = [name]
        ob = dst.objects[0]
        kit.scene.collection.objects.link(ob)
        ob.modifiers.new('fein', 'SUBSURF').levels = 1
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = ev.to_mesh()
        n = len(me.vertices)
        self.v = np.empty(n * 3, np.float32)
        me.vertices.foreach_get('co', self.v)
        self.v = self.v.reshape(-1, 3).astype(float)
        self.f = np.array([p.vertices[:] for p in me.polygons])
        self.n = np.array([x.normal[:] for x in me.vertices])
        self.open = np.zeros((n, 3), np.float32)  # Weg von der Faust zur offenen Hand
        if 'offen' in me.attributes:
            me.attributes['offen'].data.foreach_get('vector', self.open.reshape(-1))
        self.palm = (0.0, 0.0)  # wie weit offen: rechts, links
        groups = [g.name for g in ob.vertex_groups]
        w = np.zeros((n, len(groups)))
        for v in me.vertices:
            for g in v.groups:
                w[v.index, g.group] = g.weight
        self.part = {g: w[:, i] > 0.5 for i, g in enumerate(groups) if g in ('scalp', 'ears', 'lips')}
        self.names = [g for g in groups if g not in self.part]
        self.w = w[:, [groups.index(g) for g in self.names]]
        self.w /= self.w.sum(1, keepdims=True) + 1e-9
        self.bone = {k: np.array(b) for k, b in json.loads(ob['bones']).items()}
        ev.to_mesh_clear()
        bpy.data.objects.remove(ob)
        self.shape()
        self._bind()
        self.kd = KDTree(n)
        for i, p in enumerate(self.v):
            self.kd.insert(p, i)
        self.kd.balance()
        self.trees = {}

    def shape(self):
        """Vor dem Binden die Ruheform aendern (corpse.Corpse)."""

    def head_of(self, joint):
        base, _, s = joint.partition('_')
        return self.bone[BONE[base] + ('_' + s if s else '')][0]

    def _bind(self):
        """Ruhelage je Gelenk; die Gelenke des Kit entstehen mit den Massen des Koerpers (Arme/Beine haengen gerade)."""
        b, k = self.head_of, self.kit
        self.bind = {j: matrix(np.eye(3), b(j)) for j in ('hips', 'waist', 'chest', 'neck', 'head')}
        k.joint('hips', 'root', b('hips'))
        for j, p in CHAIN:
            k.joint(j, p, b(j) - b(p))
        self.len = {}
        for s in 'lr':
            a, e, h = b('arm_' + s), b('fore_' + s), b('hand_' + s)
            up = frame(e - a, h - e)
            lo = matrix(frame(h - e, h - e + (e - a) * -0.5), e)
            lo[:3, :3] = np.stack([np.cross(up[:, 1], -unit(h - e)), up[:, 1], -unit(h - e)], 1)
            self.bind['arm_' + s], self.bind['fore_' + s] = matrix(up, a), lo
            self.bind['hand_' + s] = matrix(lo[:3, :3], h)
            t, n, f = b('thigh_' + s), b('shin_' + s), b('foot_' + s)
            self.bind['thigh_' + s], self.bind['shin_' + s] = matrix(frame(n - t, [1, 0, 0]), t), matrix(frame(f - n, [1, 0, 0]), n)
            self.bind['foot_' + s], self.bind['toe_' + s] = matrix(np.eye(3), f), matrix(np.eye(3), b('toe_' + s))
            self.len.update(upper=np.linalg.norm(e - a), fore=np.linalg.norm(h - e), thigh=np.linalg.norm(n - t), shin=np.linalg.norm(f - n))
            for (j, p), at in zip(SIDE, (a - b('chest'), (0, 0, -self.len['upper']), (0, 0, -self.len['fore']), t - b('hips'),
                                         (0, 0, -self.len['thigh']), (0, 0, -self.len['shin']), b('toe_' + s) - f)):
                k.joint(j + '_' + s, p + ('_' + s if p not in ('chest', 'hips') else ''), at)

    # --- Abformen in Ruhehaltung --------------------------------------------------------------

    def tree(self, *joints):
        """Strahlen-Baum nur aus Flaechen, die ueberwiegend zu diesen Gelenken gehoeren (leer = alles)."""
        if joints not in self.trees:
            f = self.f
            if joints:
                own = self.w[:, [self.names.index(j) for j in joints]].sum(1) > 0.5
                f = f[own[f].all(1)]
            self.trees[joints] = BVHTree.FromPolygons(self.v.tolist(), f.tolist())
        return self.trees[joints]

    def rays(self, start, direction, tree=None, miss=0.1, longest=1.0):
        """Abstand zur Haut je Strahl (von innen nach aussen: letzter Treffer zaehlt nicht, der erste gilt)."""
        tree = tree or self.tree()
        s = np.broadcast_to(start, direction.shape).reshape(-1, 3)
        out = []
        for p, d in zip(s, unit(direction).reshape(-1, 3)):
            hit = tree.ray_cast(Vector(p), Vector(d), longest)
            out.append(hit[3] if hit[0] else miss)
        return np.array(out).reshape(direction.shape[:-1])

    def around(self, joint, z, phi, tree=None, miss=0.1, longest=1.0):
        """Achspunkte und Richtungen rund um ein Gelenk (z laengs der Achse, phi 0 = vorn, 90 = links) + Abstand der Haut."""
        m = self.bind[joint]
        d = np.stack([np.cos(phi), np.sin(phi), np.zeros_like(phi)], -1) @ m[:3, :3].T
        a = np.stack([np.zeros_like(z), np.zeros_like(z), z], -1) @ m[:3, :3].T + m[:3, 3]
        return a, d, self.rays(a, d, tree, miss, longest)

    def near(self, pts, count=6):
        i, w = [], []
        for p in pts.reshape(-1, 3):
            hits = self.kd.find_n(Vector(p), count)
            i.append([h[1] for h in hits])
            w.append([1 / (h[2] + 0.004) for h in hits])
        w = np.array(w)
        return np.array(i), w / w.sum(1, keepdims=True)

    def weights(self, pts, count=6):
        i, w = self.near(pts, count)
        return (self.w[i] * w[..., None]).sum(1)

    # --- Verformen ----------------------------------------------------------------------------

    def motion(self):
        q, d = [], []
        for j in self.names:
            m = mat4(self.kit.joints[j].matrix_world) @ np.linalg.inv(self.bind[j])
            r = np.array(Matrix(m.tolist()).to_quaternion())
            t = np.array([0, *m[:3, 3]])
            q.append(r)
            d.append(0.5 * qmul(t, r))
        return np.array(q), np.array(d)

    def deform(self, pts, w):
        shape = pts.shape
        v = pts.reshape(-1, 3)
        q, d = self.motion()
        s = np.where(q @ q.T < 0, -1.0, 1.0)
        w = w * s[w.argmax(1)]
        b, e = w @ q, w @ d
        n = np.linalg.norm(b, axis=1, keepdims=True)
        b, e = b / n, e / n
        r, c = b[:, 1:], b[:, :1]
        out = v + 2 * np.cross(r, np.cross(r, v) + c * v) + 2 * (c * e[:, 1:] - e[:, :1] * r + np.cross(r, e[:, 1:]))
        return out.reshape(shape)

    def fit(self, pts, count=6):
        """Kleidungspunkte (Ruhehaltung) -> Funktion, die sie je Bild mitbewegt."""
        w = self.weights(pts, count)
        return lambda: self.deform(pts, w)

    def with_joint(self, joint, pts):
        """Starr an einem Gelenk (Punkte in Ruhehaltung)."""
        inv = np.linalg.inv(self.bind[joint])

        def move():
            m = mat4(self.kit.joints[joint].matrix_world) @ inv
            return pts @ m[:3, :3].T + m[:3, 3]
        return move

    # --- Furchen ------------------------------------------------------------------------------

    def grooves(self, lines, depth=0.006, width=0.0085):
        """lines: (Punkte auf der Haut (n x 3), Staerke). Kerbt sie ein und gibt die Linienstaerke je Hautpunkt zurueck."""
        pts, power = [], []
        for p, k in lines:
            p = np.asarray(p, float)
            seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
            at = np.concatenate([[0], np.cumsum(seg)])
            t = np.linspace(0, at[-1], max(4, int(at[-1] / 0.004)))
            pts.append(np.stack([np.interp(t, at, p[:, i]) for i in range(3)], 1))
            u = t / at[-1]
            power.append(k * np.minimum(1, 6 * np.minimum(u, 1 - u) + 0.15))
        pts, power = np.concatenate(pts), np.concatenate(power)
        kd = KDTree(len(pts))
        for i, p in enumerate(pts):
            kd.insert(p, i)
        kd.balance()
        near = [kd.find(Vector(p)) for p in self.v]
        dist, idx = np.array([h[2] for h in near]), np.array([h[1] for h in near])
        cut = np.exp(-0.5 * (dist / width) ** 2) * power[idx]
        swell = np.exp(-0.5 * ((dist - 2.6 * width) / (1.3 * width)) ** 2) * power[idx]
        self.v = self.v + self.n * (0.45 * depth * swell - depth * cut)[:, None]
        return cut, swell

    def on_front(self, pts, tree=None, side=1):
        """(y, z)-Punkte von vorn (side -1: von hinten) auf die Haut geworfen."""
        out = []
        for y, z in pts:
            hit = (tree or self.tree()).ray_cast(Vector((side, y, z)), Vector((-side, 0, 0)))
            if hit[0]:
                out.append(hit[0][:])
        return np.array(out)

    def on_back(self, pts, tree=None):
        return self.on_front(pts, tree, -1)

    def on_limb(self, joint, pts, length, mirror=1, tree=None):
        """(Anteil der Laenge, Winkel) rund um ein Glied; Winkel 0 = vorn, 90 = aussen."""
        t, a = np.array(pts, float).T
        t = np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, len(t)), t)
        a = np.interp(np.linspace(0, 1, 14), np.linspace(0, 1, len(a)), a)
        s, d, r = self.around(joint, -t * length, np.radians(a) * mirror, tree, longest=0.13)
        return s + d * r[:, None]


def qmul(a, b):
    w, v, x, u = a[0], a[1:], b[0], b[1:]
    return np.array([w * x - v @ u, *(w * u + x * v + np.cross(v, u))])


class Skin(Part):
    """Teil der Koerperhaut als eigenes Objekt; push = Abstand nach aussen (Stiefel), tone siehe body.set_tone."""

    def __init__(self, kit, name, mat, body, keep, tone=None, push=0.0, subdiv=0):
        super().__init__(kit, name, mat)
        f = body.f[keep[body.f].all(1)]
        ids = np.unique(f)
        new = np.zeros(len(body.v), int)
        new[ids] = np.arange(len(ids))
        self.body = body
        self.rest = body.v[ids] + body.n[ids] * (push[ids][:, None] if isinstance(push, np.ndarray) else push)
        self.w = body.w[ids]
        self.open = body.open[ids] if np.abs(body.open[ids]).max() > 1e-4 else None
        self.left = body.v[ids][:, 1] > 0
        self.floor = None
        set_mesh(self.me, self.rest, new[f])
        if tone is not None:
            set_tone(self.me, tone[ids])
        if subdiv:
            self.ob.modifiers.new('fein', 'SUBSURF').render_levels = subdiv

    def update(self):
        rest = self.rest
        if self.open is not None and any(self.body.palm):
            rest = rest + self.open * np.where(self.left, self.body.palm[1], self.body.palm[0])[:, None]
        v = self.body.deform(rest, self.w)
        if self.floor is not None:
            v[:, 2] = np.maximum(v[:, 2], self.floor)
        self.me.vertices.foreach_set('co', v.astype(np.float32).ravel())
        self.me.update()


# --- Greifen und Stehen ------------------------------------------------------------------------

def place(kit, joint, world):
    """Setzt ein Gelenk auf eine Weltmatrix (Eltern muessen schon stehen)."""
    o = kit.joints[joint]
    parent = getattr(kit, 'placed', {}).get(o.parent.name)
    if parent is None:
        parent = mat4(o.parent.matrix_world)
    o.matrix_basis = Matrix((np.linalg.inv(parent) @ world).tolist())
    kit.placed[joint] = world


def bend(kit, upper, lower, end, start, goal, front, a, b, side=1):
    """Zwei Glieder vom Gelenk `start` zum Ziel; side 1 = Knick nach `front` (Knie), -1 = davon weg (Ellbogen)."""
    d = goal - start
    far = np.linalg.norm(d)
    dist = min(far, (a + b) * 0.998)
    d = d / far
    f = unit(np.asarray(front, float) - d * (np.asarray(front, float) @ d))
    ca = np.clip((a * a + dist * dist - b * b) / (2 * a * dist), -1, 1)
    u = d * ca + f * side * math.sqrt(1 - ca * ca)
    mid = start + u * a
    tip = start + d * dist
    y = unit(np.cross(-d, f))
    for joint, at, down in ((upper, start, u), (lower, mid, unit(tip - mid))):
        place(kit, joint, matrix(np.stack([np.cross(y, -down), y, -down], 1), at))
    return mid, tip
