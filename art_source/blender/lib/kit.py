"""Baukasten fuer Figuren: Szene, Material, Formteile, Gelenke.
Achsen: +X = Blickrichtung (rechts), +Z = oben, Kamera schaut von -Y. Eine Einheit = 1 m, Boden = z 0."""
import math

import bpy
from mathutils import Euler, Matrix, Vector


def srgb(hex_color):
    """'#rrggbb' -> lineare Farbe fuer Blender."""
    h = hex_color.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return (*out, 1.0)


class Kit:
    def __init__(self, ppm=230.0, size=(512, 512), foot=96, yaw=45.0, samples=96):
        """ppm = Bildpunkte je Meter quer im Bild, foot = Fusspunkt ueber dem unteren Rand; gerendert wird doppelt so gross (paint.half).
        Kamera orthografisch, 30 Grad von oben: ein Quadrat am Boden wird zur 2:1-Raute. yaw = Drehung zur Kamera (45 = laengs der Kacheln)."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scene = bpy.context.scene
        self.size = (size[0] * 2, size[1] * 2)
        self.ppm = ppm * 2
        self.lines = {}
        self.mats = {}
        self.joints = {}
        self.cables = []
        self.parts = []  # organische Teile (body.py), je Bild neu gebaut
        self.finish = {}
        self._scene(foot * 2, samples)
        self.root = self.joint('root', None, (0, 0, 0))
        self.yaw = -math.radians(yaw)
        self.root.rotation_euler.z = self.yaw

    # --- Szene ------------------------------------------------------------------------------

    def _scene(self, foot, samples):
        s = self.scene
        s.render.engine = 'CYCLES'
        s.cycles.samples = samples
        s.cycles.use_denoising = True
        s.cycles.seed = 1
        s.render.film_transparent = True
        s.render.resolution_x, s.render.resolution_y = self.size
        s.render.resolution_percentage = 100
        s.view_settings.view_transform = 'Standard'
        world = bpy.data.worlds.new('w')
        s.world = world
        world.use_nodes = True
        bg = world.node_tree.nodes.get('Background') or world.node_tree.nodes.new('ShaderNodeBackground')
        bg.inputs[0].default_value = srgb('#6e6a66')
        bg.inputs[1].default_value = 0.35
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
        cam.data.type = 'ORTHO'
        cam.data.clip_end = 100
        s.collection.objects.link(cam)
        s.camera = cam
        self.look((0, 0, 0), 30.0, max(self.size) / self.ppm, (self.size[1] / 2 - foot) / self.ppm)

        for name, rot, power, color in (
                ('key', (48, 0, -38), 4.2, '#fff0dc'), ('rim', (-60, 0, -40), 2.2, '#8fb0ff'), ('fill', (75, 0, 50), 0.9, '#8a90c0')):
            light = bpy.data.objects.new(name, bpy.data.lights.new(name, 'SUN'))
            light.data.energy = power
            light.data.angle = math.radians(4)
            light.data.color = srgb(color)[:3]
            light.rotation_euler = [math.radians(a) for a in rot]
            s.collection.objects.link(light)

    def look(self, at, down, width, up=0.0):
        """Kamera von -Y auf den Punkt `at`, um `down` Grad geneigt; width = Breite des laengeren Bildrands in m, up = Bildmitte ueber `at`."""
        cam, a = self.scene.camera, math.radians(down)
        cam.data.ortho_scale = width
        cam.rotation_euler = (math.pi / 2 - a, 0, 0)
        cam.location = Vector(at) + Vector((0, -20 * math.cos(a), 20 * math.sin(a))) + Vector((0, math.sin(a), math.cos(a))) * up

    def portrait_camera(self, x, y, z, high):
        """Brustbild: Punkt vor der Drehung der Figur, Ausschnitt `high` Meter, fast auf Augenhoehe."""
        s = self.scene
        s.render.resolution_x = s.render.resolution_y = 1024
        at = Matrix.Rotation(self.yaw, 3, 'Z') @ Vector((x, y, z))
        self.look(at, 6.0, high)

    # --- Material ---------------------------------------------------------------------------

    def metal(self, name, color, dirt='#2a1d18', edge=None, dirt_amount=0.45, scale=7.0, rough=0.6, metallic=0.25):
        """Bemaltes/rostiges Metall: Rauschflecken, dunkle Fugen (AO), helle abgewetzte Kanten."""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        n, l = nt.nodes, nt.links
        b = n.get('Principled BSDF')
        b.inputs['Roughness'].default_value = rough
        b.inputs['Metallic'].default_value = metallic
        tc = n.new('ShaderNodeTexCoord')
        noise = n.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = scale
        noise.inputs['Detail'].default_value = 5
        l.new(tc.outputs['Object'], noise.inputs['Vector'])
        ramp = n.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.62 - dirt_amount * 0.35
        ramp.color_ramp.elements[1].position = 0.70 - dirt_amount * 0.2
        l.new(noise.outputs[0], ramp.inputs[0])
        base = self._mix(nt, srgb(color), srgb(dirt), ramp.outputs[0])
        # Kantenabrieb: Abweichung der gerundeten von der echten Normale
        bev = n.new('ShaderNodeBevel')
        bev.inputs['Radius'].default_value = 0.022
        geo = n.new('ShaderNodeNewGeometry')
        dot = n.new('ShaderNodeVectorMath')
        dot.operation = 'DOT_PRODUCT'
        l.new(bev.outputs[0], dot.inputs[0])
        l.new(geo.outputs['Normal'], dot.inputs[1])
        wear = n.new('ShaderNodeMapRange')
        wear.inputs['From Min'].default_value = 0.995
        wear.inputs['From Max'].default_value = 0.86
        l.new(dot.outputs['Value'], wear.inputs['Value'])
        base = self._mix(nt, base, srgb(edge or color), wear.outputs[0])
        ao = n.new('ShaderNodeAmbientOcclusion')
        ao.inputs['Distance'].default_value = 0.14
        ao.samples = 8
        aor = n.new('ShaderNodeMapRange')
        aor.inputs['From Min'].default_value = 0.25
        aor.inputs['From Max'].default_value = 0.85
        aor.inputs['To Min'].default_value = 0.75
        aor.inputs['To Max'].default_value = 0.0
        l.new(ao.outputs['AO'], aor.inputs['Value'])
        base = self._mix(nt, base, srgb('#0d0a12'), aor.outputs[0])
        l.new(base, b.inputs['Base Color'])
        self.mats[name] = mat
        return mat

    def soft(self, name, color, shade, light=None, back=None, rough=0.8, ao=0.10, bump=None, spec=0.2, tone=False, second=None):
        """Haut/Stoff/Haar: Fugen in `shade`, Woelbungen in `light`, Rueckseite (Futter) in `back`; bump = (Dichte, Staerke).
        tone = gemalte Toene des Netzes (body.set_tone): Linien in `shade`, Lichter in `light`, dritter Kanal mischt `second` ein."""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        n, l = nt.nodes, nt.links
        b = n.get('Principled BSDF')
        b.inputs['Roughness'].default_value = rough
        b.inputs['Specular IOR Level'].default_value = spec
        base = srgb(color)
        if light:  # nach oben gewandte Flaechen heller (gemaltes Licht)
            geo = n.new('ShaderNodeNewGeometry')
            sep = n.new('ShaderNodeSeparateXYZ')
            l.new(geo.outputs['Normal'], sep.inputs[0])
            up = n.new('ShaderNodeMapRange')
            up.inputs['From Min'].default_value = 0.0
            up.inputs['From Max'].default_value = 0.9
            l.new(sep.outputs[2], up.inputs['Value'])
            base = self._mix(nt, base, srgb(light), up.outputs[0])
        if tone:
            at = n.new('ShaderNodeAttribute')
            at.attribute_name = 'tone'
            ch = n.new('ShaderNodeSeparateXYZ')
            l.new(at.outputs['Vector'], ch.inputs[0])
            if second:
                base = self._mix(nt, base, srgb(second), ch.outputs[2])
            base = self._mix(nt, base, srgb(light or color), ch.outputs[1])
            base = self._mix(nt, base, srgb(shade), ch.outputs[0])
        occ = n.new('ShaderNodeAmbientOcclusion')
        occ.inputs['Distance'].default_value = ao
        occ.samples = 8
        r = n.new('ShaderNodeMapRange')
        r.inputs['From Min'].default_value = 0.35
        r.inputs['From Max'].default_value = 0.92
        r.inputs['To Min'].default_value = 1.0
        r.inputs['To Max'].default_value = 0.0
        l.new(occ.outputs['AO'], r.inputs['Value'])
        base = self._mix(nt, base, srgb(shade), r.outputs[0])
        if back:
            g = n.new('ShaderNodeNewGeometry')
            base = self._mix(nt, base, srgb(back), g.outputs['Backfacing'])
        if bump:
            tc = n.new('ShaderNodeTexCoord')
            wave = n.new('ShaderNodeTexNoise')
            wave.inputs['Scale'].default_value = bump[0]
            l.new(tc.outputs['Object'], wave.inputs['Vector'])
            bu = n.new('ShaderNodeBump')
            bu.inputs['Strength'].default_value = bump[1]
            bu.inputs['Distance'].default_value = 0.02
            l.new(wave.outputs[0], bu.inputs['Height'])
            l.new(bu.outputs[0], b.inputs['Normal'])
        l.new(base, b.inputs['Base Color'])
        self.mats[name] = mat
        return mat

    @staticmethod
    def _mix(nt, a, b, fac):
        m = nt.nodes.new('ShaderNodeMix')
        m.data_type = 'RGBA'
        nt.links.new(fac, m.inputs[0])
        for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
            if isinstance(v, tuple):
                sock.default_value = v
            else:
                nt.links.new(v, sock)
        return m.outputs[2]

    def glow(self, name, color, strength=1.0):
        """Leuchtflaeche; Staerke je Bild ueber set_glow()."""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new('ShaderNodeOutputMaterial')
        em = nt.nodes.new('ShaderNodeEmission')
        em.name = 'em'
        em.inputs[0].default_value = srgb(color)
        em.inputs[1].default_value = strength
        nt.links.new(em.outputs[0], out.inputs[0])
        self.mats[name] = mat
        return mat

    def lit(self, name, color, strength=0.3):
        """Leuchtendes Material mit Schattierung (Kabel, Roehren); Staerke ebenfalls ueber set_glow()."""
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        b = mat.node_tree.nodes.get('Principled BSDF')
        b.name = 'em'
        b.inputs['Base Color'].default_value = srgb(color)
        b.inputs['Roughness'].default_value = 0.35
        b.inputs['Emission Color'].default_value = srgb(color)
        b.inputs['Emission Strength'].default_value = strength
        self.mats[name] = mat
        return mat

    def set_glow(self, name, strength, color=None):
        em = self.mats[name].node_tree.nodes['em']
        lit = em.type == 'BSDF_PRINCIPLED'
        em.inputs['Emission Strength' if lit else 'Strength'].default_value = strength
        if color:
            em.inputs['Emission Color' if lit else 'Color'].default_value = srgb(color)
            if lit:
                em.inputs['Base Color'].default_value = srgb(color)

    # --- Gelenke und Teile ------------------------------------------------------------------

    def joint(self, name, parent, loc):
        e = bpy.data.objects.new(name, None)
        e.location = loc
        if parent:
            e.parent = self.joints[parent]
        self.scene.collection.objects.link(e)
        self.joints[name] = e
        return e

    def _add(self, mesh_op, joint, mat, loc, rot, scale, bevel, line):
        mesh_op()
        o = bpy.context.object
        o.scale = scale
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        return self._finish(o, joint, mat, loc, rot, bevel, line)

    def _finish(self, o, joint, mat, loc, rot, bevel, line):
        o.parent = self.joints[joint]
        o.location = loc
        o.rotation_euler = [math.radians(a) for a in rot]
        o.data.materials.clear()
        o.data.materials.append(self.mats[mat])
        if bevel > 0:
            m = o.modifiers.new('b', 'BEVEL')
            m.width = bevel
            m.segments = 2
            m.limit_method = 'ANGLE'
        key = line or '%s_%s' % (joint, o.name)
        o.pass_index = self.lines.setdefault(key, len(self.lines) + 1)
        return o

    def box(self, joint, mat, loc, size, rot=(0, 0, 0), top=(1, 1), bottom=(1, 1), bevel=0.012, line=None):
        """Quader; top/bottom verjuengen die Ober-/Unterseite (x, y)."""
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.object
        for v in o.data.vertices:
            t = top if v.co.z > 0 else bottom
            v.co = (v.co.x * size[0] * t[0], v.co.y * size[1] * t[1], v.co.z * size[2])
        return self._finish(o, joint, mat, loc, rot, bevel, line)

    def cyl(self, joint, mat, loc, r, depth, rot=(0, 0, 0), r2=None, verts=20, bevel=0.008, line=None):
        op = lambda: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r if r2 is None else r2, depth=depth)
        o = self._add(op, joint, mat, loc, rot, (1, 1, 1), bevel, line)
        self._smooth(o)
        return o

    def ball(self, joint, mat, loc, r, scale=(1, 1, 1), rot=(0, 0, 0), line=None):
        op = lambda: bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=r)
        o = self._add(op, joint, mat, loc, rot, scale, 0, line)
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    def ring(self, joint, mat, loc, r, thick, rot=(0, 0, 0), line=None):
        op = lambda: bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=32, minor_segments=8)
        o = self._add(op, joint, mat, loc, rot, (1, 1, 1), 0, line)
        for p in o.data.polygons:
            p.use_smooth = True
        return o

    @staticmethod
    def _smooth(o):
        for p in o.data.polygons:
            p.use_smooth = len(p.vertices) == 4

    def cable(self, mat, a, b, thick, bulge, line=None):
        """Kabel zwischen zwei Punkten (Gelenk, Ort); bulge = Ausbeulung in Wurzel-Koordinaten.
        Haengt nach jeder Pose neu (update_cables)."""
        cu = bpy.data.curves.new('cable', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = thick
        cu.bevel_resolution = 2
        sp = cu.splines.new('BEZIER')
        sp.bezier_points.add(2)
        o = bpy.data.objects.new('cable', cu)
        cu.materials.append(self.mats[mat])
        self.scene.collection.objects.link(o)
        key = line or 'cable%d' % len(self.cables)
        o.pass_index = self.lines.setdefault(key, len(self.lines) + 1)
        self.cables.append((o, a, b, Vector(bulge)))
        return o

    def update_cables(self):
        bpy.context.view_layer.update()
        turn = Matrix.Rotation(self.yaw, 3, 'Z')
        for o, a, b, bulge in self.cables:
            p = self.joints[a[0]].matrix_world @ Vector(a[1])
            q = self.joints[b[0]].matrix_world @ Vector(b[1])
            for bp, co in zip(o.data.splines[0].bezier_points, (p, (p + q) / 2 + turn @ bulge, q)):
                bp.co = co
                bp.handle_left_type = bp.handle_right_type = 'AUTO'
        for part in self.parts:
            part.update()

    # --- Posen ------------------------------------------------------------------------------

    def rot(self, joint, pitch=0.0, roll=0.0, twist=0.0):
        """pitch > 0 = nach vorn neigen (Rumpf) in Grad; roll = seitlich, twist = um die Hochachse."""
        self.joints[joint].rotation_euler = Euler((math.radians(roll), math.radians(pitch), math.radians(twist)), 'XYZ')

    @staticmethod
    def two_bone(dx, dz, upper, lower, bend=1.0):
        """Winkel (oben, unten) in Grad fuer ein Bein vom Gelenk zum Ziel (dx, dz); bend 1 = Knie nach vorn."""
        d = max(1e-4, min(math.hypot(dx, dz), (upper + lower) * 0.999))
        aim = math.atan2(-dx, -dz)
        c1 = max(-1, min(1, (upper ** 2 + d ** 2 - lower ** 2) / (2 * upper * d)))
        c2 = max(-1, min(1, (upper ** 2 + lower ** 2 - d ** 2) / (2 * upper * lower)))
        return math.degrees(aim - bend * math.acos(c1)), math.degrees(bend * (math.pi - math.acos(c2)))


def blend(a, b, t):
    """Mischt zwei Posen (Zahlen, Tupel, Dictionaries); fehlende Werte kommen aus der anderen Pose."""
    if a is None or b is None:  # nicht mischbar (z. B. Hand greift / laesst los)
        return a if t < 0.5 else b
    if isinstance(a, dict):
        return {k: blend(a.get(k, b.get(k)), b.get(k, a.get(k)), t) for k in {**a, **b}}
    if isinstance(a, (tuple, list)):
        return tuple(blend(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def sample(keys, t, loop=0.0):
    """Pose zur Zeit t aus [(zeit, pose), ...], weich ein- und ausgeblendet; loop = Laenge einer Schleife."""
    if loop:
        t %= loop
        keys = keys + [(loop, keys[0][1])]
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, a), (t1, b) in zip(keys, keys[1:]):
        if t <= t1:
            u = (t - t0) / (t1 - t0)
            return blend(a, b, u * u * (3 - 2 * u))
    return keys[-1][1]
