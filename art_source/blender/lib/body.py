"""Organische Figuren: Fleisch/Stoff aus verschmolzenen Koerpern, Stoffbahnen und Straehnen.
Alles haengt an den Gelenken des Kit und wird je Bild in Weltkoordinaten neu gebaut (keine Gewichte noetig)."""
import math

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector


def _ico(sub):
    me = bpy.data.meshes.new('ico')
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    bm.to_mesh(me)
    bm.free()
    v = np.array([x.co[:] for x in me.vertices])
    f = np.array([p.vertices[:] for p in me.polygons])
    bpy.data.meshes.remove(me)
    return v, f


def mat4(m):
    return np.array(m, dtype=np.float64)


def apply(m, pts):
    return pts @ m[:3, :3].T + m[:3, 3]


def set_tone(me, tone):
    """tone (n x 3): R = Schattenlinie, G = Licht, B = zweite Farbe (kit.soft(..., second=))."""
    a = me.attributes.get('tone') or me.attributes.new('tone', 'FLOAT_VECTOR', 'POINT')
    a.data.foreach_set('vector', np.clip(tone, 0, 1).astype(np.float32).ravel())


def set_mesh(me, verts, faces, smooth=True):
    """faces: Feld (n, k) mit gleicher Eckenzahl."""
    me.clear_geometry()
    n, k = faces.shape
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', np.asarray(verts, np.float32).ravel())
    me.loops.add(n * k)
    me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(0, n * k, k, dtype=np.int32))
    if smooth:
        me.polygons.foreach_set('use_smooth', np.ones(n, bool))
    me.update(calc_edges=True)


class Part:
    """Objekt mit eigenem Netz und Liniennummer, vom Kit je Bild ueber update() neu gebaut."""

    def __init__(self, kit, name, mat):
        self.kit = kit
        self.me = bpy.data.meshes.new(name)
        self.ob = bpy.data.objects.new(name, self.me)
        self.me.materials.append(kit.mats[mat])
        kit.scene.collection.objects.link(self.ob)
        self.ob.pass_index = kit.lines.setdefault(name, len(kit.lines) + 1)
        kit.parts.append(self)

    def world(self, joint):
        return mat4(self.kit.joints[joint].matrix_world)


class Flesh(Part):
    """Kugeln/Kapseln an Gelenken, zu einer Haut verschmolzen (Voxel-Remesh)."""
    ICO = None

    def __init__(self, kit, name, mat, voxel=0.011, smooth=4):
        super().__init__(kit, name, mat)
        if Flesh.ICO is None:
            Flesh.ICO = _ico(3)
        self.blobs = []
        self.limbs = []
        self.sole = None  # (Gelenk, z): nichts ragt unter diese Ebene (flache Sohle)
        r = self.ob.modifiers.new('haut', 'REMESH')
        r.mode = 'VOXEL'
        r.voxel_size = voxel
        r.use_smooth_shade = True
        s = self.ob.modifiers.new('glatt', 'SMOOTH')
        s.iterations = smooth
        s.factor = 0.5

    def blob(self, joint, loc, radii, rot=(0, 0, 0)):
        r = np.array(Euler([math.radians(a) for a in rot]).to_matrix())
        self.blobs.append((joint, (Flesh.ICO[0] * np.array(radii)) @ r.T + np.array(loc)))
        return self

    def pair(self, joint, loc, radii, rot=(0, 0, 0)):
        """links und rechts gespiegelt (y)."""
        self.blob(joint, loc, radii, rot)
        return self.blob(joint, (loc[0], -loc[1], loc[2]), radii, (-rot[0], rot[1], -rot[2]))

    def limb(self, a, pa, b, pb, ra, rb, count=9):
        self.limbs.append((a, np.array(pa), b, np.array(pb), ra, rb, count))
        return self

    def update(self):
        v0, f0 = Flesh.ICO
        out = [apply(self.world(j), v) for j, v in self.blobs]
        for a, pa, b, pb, ra, rb, n in self.limbs:
            p = apply(self.world(a), pa[None])[0]
            q = apply(self.world(b), pb[None])[0]
            for t in np.linspace(0, 1, n):
                out.append(v0 * (ra + (rb - ra) * t) + p + (q - p) * t)
        faces = np.concatenate([f0 + i * len(v0) for i in range(len(out))])
        v = np.concatenate(out)
        if self.sole:
            m = self.world(self.sole[0])
            q = apply(np.linalg.inv(m), v)
            q[:, 2] = np.maximum(q[:, 2], self.sole[1])
            v = apply(m, q)
        set_mesh(self.me, v, faces)


class Sheet(Part):
    """Stoffbahn: Gitter (Reihen x Spalten x 3) aus einer Funktion; mask = welche Felder es gibt."""

    def __init__(self, kit, name, mat, points, mask, thick=0.008, closed=True, subdiv=1, tone=None):
        super().__init__(kit, name, mat)
        self.tone = tone
        self.points = points
        rows, cols = mask.shape
        r, c = np.nonzero(mask)
        n = cols if closed else cols + 1
        d = (c + 1) % n
        self.faces = np.stack([r * n + c, r * n + d, (r + 1) * n + d, (r + 1) * n + c], 1)
        if thick:
            s = self.ob.modifiers.new('dick', 'SOLIDIFY')
            s.thickness = thick
            s.offset = 0
        if subdiv:
            m = self.ob.modifiers.new('fein', 'SUBSURF')
            m.levels = m.render_levels = subdiv

    def update(self):
        set_mesh(self.me, self.points().reshape(-1, 3), self.faces)
        if self.tone is not None:
            set_tone(self.me, self.tone.reshape(-1, 3))


class Strands(Part):
    """Straehnen aus Ketten (n x glieder x 3), zur Spitze verjuengt."""

    def __init__(self, kit, name, mat, points, radius, sides=6, flat=1.0, tip=0.15, outward=None, tone=None, taper=2.2):
        """taper = Verjuengung (klein = gleich ab der Wurzel). flat < 1: flache Straehne, die breite Seite zeigt nach `outward()` (n x glieder x 3); tone(n, glieder, seiten) -> Farbtoene."""
        super().__init__(kit, name, mat)
        self.flat, self.outward, self.tone, self.taper = flat, outward, tone, taper
        self.points, self.radius, self.sides, self.tip = points, np.asarray(radius), sides, tip
        self.ob.modifiers.new('fein', 'SUBSURF').render_levels = 1

    def update(self):
        p = self.points()
        n, k, _ = p.shape
        tan = np.gradient(p, axis=1)
        tan /= np.linalg.norm(tan, axis=2, keepdims=True) + 1e-9
        side = np.cross(tan, self.outward() if self.outward else np.array([0.3, 1.0, 0.2]))
        side /= np.linalg.norm(side, axis=2, keepdims=True) + 1e-9
        up = np.cross(side, tan)
        t = np.linspace(0, 1, k)
        prof = (self.tip + (1 - self.tip) * (1 - t ** self.taper)) * np.minimum(1, 0.7 + 3 * t)
        r = (np.broadcast_to(self.radius, (n,))[:, None] * prof[None])[..., None]
        ring = [p + r * (math.cos(a) * side + math.sin(a) * self.flat * up) for a in np.arange(self.sides) * 2 * math.pi / self.sides]
        v = np.stack(ring, 2).reshape(-1, 3)
        s = self.sides
        i, j, m = np.meshgrid(np.arange(n), np.arange(k - 1), np.arange(s), indexing='ij')
        base = (i * k + j) * s
        f = np.stack([base + m, base + (m + 1) % s, base + s + (m + 1) % s, base + s + m], -1).reshape(-1, 4)
        set_mesh(self.me, v, f)
        if self.tone is not None:
            set_tone(self.me, self.tone)
