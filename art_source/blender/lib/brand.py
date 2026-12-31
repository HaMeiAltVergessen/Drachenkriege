"""Myrkurs Zeichen (Welt 3): riesiges silbernes Auge im Leib. Hier entstehen Augapfel, verbrannter Rand und Lider; Iris und Pupille malt das
Spiel (vfx/brand_eye.gdshader), weil sie Spieler 1 folgen. render_figure.py schreibt dafuer <paket>_eye.png (sichtbarer Augapfel) und <id>_eyes.json."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

SILVER = np.array([[226, 232, 240], [178, 187, 200], [126, 135, 152], [76, 82, 100]], np.float32) / 255.0


def _cap(k, joint, mat, r, line):
    """Halbkugel (oben), dreht sich um die Lidachse y."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=r)
    o = bpy.context.object
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.001 * r], context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    o = k._finish(o, joint, mat, (0, 0, 0), (0, 0, 0), 0, line)
    s = o.modifiers.new('dick', 'SOLIDIFY')
    s.thickness, s.offset = r * 0.10, 1
    return o


class Brand:
    """Auge an einem Gelenk: loc = Mitte, way = Blickrichtung (Gelenkachsen), r = Radius in m, open_ = Oeffnung in Grad je Lid."""

    def __init__(self, k, joint, loc, way, r, open_=48.0, burns=9, seed=2, tilt=0.0, rim=True):
        if 'silber' not in k.mats:
            k.soft('silber', '#b4bcc8', '#4c5264', light='#e8eef6', ao=0.05, rough=0.22, spec=0.8, bump=(26, 0.25))
            glim = k.mats['silber'].node_tree.nodes['Principled BSDF'].inputs  # auch im Schatten als Silber lesbar
            glim['Emission Color'].default_value, glim['Emission Strength'].default_value = (0.42, 0.47, 0.56, 1), 0.14
            k.soft('brand', '#1d181b', '#050405', light='#4a4245', ao=0.05, rough=0.75, spec=0.2, bump=(30, 0.8))
        self.k, self.r, self.wide = k, r, open_
        name = 'zeichen%d' % len(getattr(k, 'brands', []))
        self.joint = name
        e = k.joint(name, joint, loc)
        e.rotation_mode = 'QUATERNION'
        x = Vector(way).normalized()
        y = Vector((0, 0, 1)).cross(x)
        y = (y if y.length > 1e-3 else Vector((0, 1, 0))).normalized()
        e.rotation_quaternion = (Matrix((x, y, x.cross(y))).transposed() @ Matrix.Rotation(math.radians(tilt), 3, 'X')).to_quaternion()
        self.ball = k.ball(name, 'silber', (0, 0, 0), r, line='myrkur')
        self.lids = [_cap(k, name, 'brand', r * 1.05, 'lid'), _cap(k, name, 'brand', r * 1.05, 'lid')]
        if rim:  # verbrannter Wulst mit Zacken, wie eingebrannt
            rng = np.random.default_rng(seed)
            k.ring(name, 'brand', (0.0, 0, 0), r * 1.10, r * 0.17, rot=(0, 90, 0), line='lid')
            for i in range(burns):
                a = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / burns
                long = r * rng.uniform(0.35, 0.85)
                at = Vector((-0.10 * r, math.cos(a) * (r * 1.12 + long * 0.4), math.sin(a) * (r * 1.12 + long * 0.4)))
                turn = [math.degrees(v) for v in Vector((-0.35, math.cos(a), math.sin(a))).to_track_quat('Z', 'Y').to_euler()]
                k.cyl(name, 'brand', at, r * 0.16, long, rot=turn, r2=r * 0.02, verts=5, bevel=0, line='lid')
        self.lid = 1.0
        self.set(1.0)
        k.brands = getattr(k, 'brands', []) + [self]

    def set(self, lid):
        """1 = offen, 0 = zu."""
        self.lid = lid
        a = math.radians(self.wide * lid)
        self.lids[0].rotation_euler = (0, -a, 0)
        self.lids[1].rotation_euler = (math.pi, a, 0)

    def seen(self):
        """(Weltmitte, Blickrichtung, Radius)"""
        m = self.k.joints[self.joint].matrix_world
        way = m.to_3x3() @ Vector((1, 0, 0))
        return np.array(m.translation), np.array(way.normalized()), self.r * way.length


# --- Zeichen als eigene Schicht auf fertigen Figuren (render_figure.py --mark) ---------------------
PALETTE = np.concatenate([SILVER, np.array([[74, 66, 69], [45, 38, 42], [29, 24, 27], [8, 6, 8]], np.float32) / 255.0])
RIM_ALPHA = 0.94  # Lider und Rand: BrandEyeData.rim, der Shader malt die Iris nur auf volle Deckung
MARK = {  # Figur -> Gelenk, Ort, Blickrichtung, Radius
    'murum_3d': ('chest', (0.162, -0.085, 0.130), (0.78, -0.62, 0.06), 0.108),
    'mirror_3d': ('chest', (0.162, -0.085, 0.130), (0.78, -0.62, 0.06), 0.108),
    'geist': ('chest', (0.150, -0.080, 0.110), (0.78, -0.62, 0.06), 0.100),  # nur als Gast in Welt 3 (EnemyData.guest_eye)
    'mirror_3d_final': ('chest', (0.162, -0.085, 0.130), (0.78, -0.62, 0.06), 0.120),
}


def on_figure(k, figure):
    if figure in MARK:
        joint, loc, way, r = MARK[figure]
        Brand(k, joint, loc, way, r, seed=91, burns=11)
