"""Oberflaechen mit Struktur: Tuch, Leder, gehaemmerter Stahl, Kettenringe, Haar; dazu Licht mit Himmel und Boden, das sich im Metall spiegelt.
Muster ab etwa 2 cm, kleinere sind auf dem Handy nicht zu sehen. Kettenringe liegen in Kamerakoordinaten (nur Standbilder)."""
import math

import bpy

from kit import srgb


class Nodes:
    """Kurzschrift fuer Shader-Knoten."""

    def __init__(self, mat):
        self.nt = mat.node_tree
        self.b = self.nt.nodes.get('Principled BSDF')

    def add(self, kind, out=0, props=None, **inputs):
        n = self.nt.nodes.new('ShaderNode' + kind)
        for key, v in (props or {}).items():
            setattr(n, key, v)
        for key, v in inputs.items():
            self.put(n.inputs[int(key[1:]) if key[0] == 'i' and key[1:].isdigit() else key.replace('_', ' ')], v)
        return n.outputs[out]

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.nt.links.new(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=0.0):
        return self.add('Math', props=dict(operation=op), i0=a, i1=b, i2=c)

    def span(self, v, a, b, to=(0.0, 1.0)):
        n = self.nt.nodes.new('ShaderNodeMapRange')
        for key, x in (('Value', v), ('From Min', a), ('From Max', b), ('To Min', to[0]), ('To Max', to[1])):
            self.put(n.inputs[key], x)
        return n.outputs[0]

    def noise(self, scale, detail=3.0, stretch=(1, 1, 1), coord='Object', twist=0.0):
        at = self.add('Mapping', i0=self.add('TexCoord', out=coord), i3=stretch)
        return self.add('TexNoise', Vector=at, Scale=scale, Detail=detail, Distortion=twist)

    def mix(self, a, b, f):
        n = self.nt.nodes.new('ShaderNodeMix')
        n.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            self.put(n.inputs[i], v)
        return n.outputs[2]

    def color(self):
        """Was bisher an der Grundfarbe haengt."""
        return self.b.inputs['Base Color'].links[0].from_socket

    def bump(self, height, strength, distance=0.02):
        s = self.b.inputs['Normal']
        old = {'Normal': s.links[0].from_socket} if s.links else {}
        self.put(s, self.add('Bump', Strength=strength, Distance=distance, Height=height, **old))


def mud(n, base, color, top):
    """Schmutz, der vom Boden bis zur Hoehe `top` (m) heraufzieht."""
    z = n.add('SeparateXYZ', out=2, i0=n.add('NewGeometry', out='Position'))
    edge = n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(9.0), 0.5), 0.55))
    return n.mix(base, srgb(color), n.span(edge, top, top * 0.15, (0.0, 0.80)))


def cloth(k, name, color, shade, light, second=None, dirt='#4a3b2c', soil=0.55, crease=0.55, worn=0.5):
    """Grobes Tuch: Knitter, laengs laufende Schattierung, Gewebe, Schmutz am Saum. Toene wie kit.soft."""
    n = Nodes(k.soft(name, color, shade, light=light, tone=True, second=second, rough=0.92, spec=0.08))
    base = n.color()
    streak = n.noise(9.0, 4.0, (1, 1, 0.22), twist=0.6)
    base = n.mix(base, srgb(shade), n.span(streak, 0.54, 0.74, (0.0, worn)))
    base = n.mix(base, srgb(light), n.span(streak, 0.46, 0.28, (0.0, worn)))
    if soil:
        base = mud(n, base, dirt, soil)
    n.put(n.b.inputs['Base Color'], base)
    n.bump(n.noise(11.0, 3.0, (1, 1, 0.45), twist=1.2), crease, 0.05)
    n.bump(n.noise(75.0, 1.0), 0.35, 0.008)
    return n


def leather(k, name, color, shade, light, soil=0.25):
    """Leder: Knicke, abgewetzte helle Kanten, speckiger Glanz."""
    n = Nodes(k.soft(name, color, shade, light=light, tone=True, rough=0.55, spec=0.35))
    cells = n.add('TexVoronoi', props=dict(feature='DISTANCE_TO_EDGE'), Vector=n.add('Mapping', i0=n.add('TexCoord', out='Object'), i3=(1, 1, 1.7)), Scale=26.0)
    patch = n.noise(12.0, 4.0)
    base = n.mix(n.color(), srgb(shade), n.span(cells, 0.05, 0.0, (0.0, 0.30)))
    base = n.mix(base, srgb(light), n.span(patch, 0.55, 0.72, (0.0, 0.65)))
    base = n.mix(base, srgb(light), worn_edge(n, 0.014))
    if soil:
        base = mud(n, base, '#43362a', soil)
    n.put(n.b.inputs['Base Color'], base)
    n.put(n.b.inputs['Roughness'], n.span(patch, 0.3, 0.7, (0.75, 0.42)))
    n.bump(n.span(cells, 0.0, 0.10), 0.18, 0.010)
    n.bump(n.noise(14.0, 3.0, twist=1.5), 0.45, 0.030)
    return n


def worn_edge(n, radius):
    dot = n.add('VectorMath', out='Value', props=dict(operation='DOT_PRODUCT'), i0=n.add('Bevel', Radius=radius), i1=n.add('NewGeometry', out='Normal'))
    return n.span(dot, 0.992, 0.88)


def steel(k, name, color, dirt, edge, dents=0.5, scale=8.0, amount=0.5):
    """Getriebenes Metall: Hammerschlaege, Kratzer, Flecken, blanke Kanten; spiegelt den Himmel aus studio()."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    k.mats[name] = mat
    n = Nodes(mat)
    n.b.inputs['Metallic'].default_value = 0.80
    stain = n.noise(scale, 5.0, twist=0.8)
    scratch = n.noise(16.0, 2.0, (1, 5, 0.5), twist=0.2)
    base = n.mix(srgb(color), srgb(dirt), n.span(stain, 0.50, 0.70, (0.0, amount)))
    base = n.mix(base, srgb(edge), n.span(scratch, 0.66, 0.72, (0.0, 0.7)))
    base = n.mix(base, srgb(edge), worn_edge(n, 0.018))
    ao = n.add('AmbientOcclusion', out='AO', props=dict(samples=8), Distance=0.10)
    base = n.mix(base, srgb('#1c1a22'), n.span(ao, 0.80, 0.25, (0.0, 0.8)))
    n.put(n.b.inputs['Base Color'], base)
    n.put(n.b.inputs['Roughness'], n.span(stain, 0.35, 0.70, (0.30, 0.62)))
    dent = n.add('TexVoronoi', props=dict(feature='SMOOTH_F1'), Vector=n.add('TexCoord', out='Object'), Scale=17.0, Smoothness=0.8)
    n.bump(dent, dents, 0.030)
    return n


def mail(k, name, color='#23232a', ring='#aeb0b8', size=0.026):
    """Kettenhemd: versetzte Ringe in Kamerakoordinaten, an Rundungen gestaucht."""
    n = Nodes(k.soft(name, color, '#0c0b0f', light=color, tone=True, rough=0.45, spec=0.4))
    cam = n.add('TexCoord', out='Camera')
    side = n.add('VectorTransform', props=dict(vector_type='NORMAL', convert_from='WORLD', convert_to='CAMERA'), i0=n.add('NewGeometry', out='Normal'))
    x = n.math('ADD', n.add('SeparateXYZ', out=0, i0=cam), n.math('MULTIPLY', n.add('SeparateXYZ', out=0, i0=side), 0.045))
    y = n.math('ADD', n.add('SeparateXYZ', out=1, i0=cam), n.math('MULTIPLY', n.add('SeparateXYZ', out=1, i0=side), 0.045))
    row = n.math('DIVIDE', y, size * 0.72)
    odd = n.math('MULTIPLY', n.math('MODULO', n.math('ABSOLUTE', n.math('FLOOR', row)), 2.0), 0.5)
    u = n.math('SUBTRACT', n.math('FRACT', n.math('ADD', n.math('DIVIDE', x, size), odd)), 0.5)
    v = n.math('SUBTRACT', n.math('FRACT', row), 0.5)
    r = n.math('SQRT', n.math('ADD', n.math('MULTIPLY', u, u), n.math('MULTIPLY', v, v)))
    band = n.span(n.math('ABSOLUTE', n.math('SUBTRACT', r, 0.36)), 0.17, 0.05)
    lit = n.math('MULTIPLY', band, n.span(v, -0.45, 0.45, (0.35, 1.0)))
    up = n.span(n.add('SeparateXYZ', out=2, i0=n.add('NewGeometry', out='Normal')), -0.4, 0.8, (0.45, 1.0))
    n.put(n.b.inputs['Base Color'], n.mix(n.color(), srgb(ring), n.math('MULTIPLY', lit, up)))
    n.put(n.b.inputs['Metallic'], n.math('MULTIPLY', lit, 0.4))
    return n


def locks(k, name, color, shade, light):
    """Haar mit hellen und dunklen Straehnen (Toene aus gear.streaks)."""
    k.soft(name, color, shade, light=light, tone=True, rough=0.42, spec=0.45, ao=0.05)


def studio(k, key=4.6, rim=4.2, fill=0.7, sky='#9aa3b4', ground='#4a3424', world=0.75, exposure=0.0):
    """Weiches Tageslicht mit kuehlem Himmel und warmem Boden: Schatten bleiben farbig, Metall hat etwas zu spiegeln."""
    o = bpy.data.objects
    for name, power, color, soft in (('key', key, (1.0, 0.93, 0.82), 9), ('rim', rim, (0.74, 0.83, 1.0), 5), ('fill', fill, (0.62, 0.56, 0.60), 30)):
        o[name].data.energy, o[name].data.color, o[name].data.angle = power, color, math.radians(soft)
    o['key'].rotation_euler = [math.radians(a) for a in (44, 0, -34)]
    nt = k.scene.world.node_tree
    n, l = nt.nodes, nt.links
    ramp, sep, at = n.new('ShaderNodeValToRGB'), n.new('ShaderNodeSeparateXYZ'), n.new('ShaderNodeTexCoord')
    half = n.new('ShaderNodeMapRange')
    half.inputs['From Min'].default_value = -1.0
    l.new(at.outputs['Generated'], sep.inputs[0])
    l.new(sep.outputs[2], half.inputs['Value'])
    l.new(half.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.40, srgb(ground)
    e[1].position, e[1].color = 1.0, srgb(sky)
    for p, c in ((0.49, '#17130f'), (0.55, '#8d8478'), (0.66, '#e8e2d4'), (0.76, '#6d7484')):
        e.new(p).color = srgb(c)
    bg = n['Background']
    l.new(ramp.outputs[0], bg.inputs[0])
    bg.inputs[1].default_value = world
    k.scene.view_settings.exposure = exposure


def wood(k, name, color, dark, light, scale=1.0, grain=(1, 1, 0.07)):
    """Holz: Maserung laengs der gestauchten Achse (`grain`), dunkle Risse, helle Fasern."""
    n = Nodes(k.soft(name, color, dark, light=light, rough=0.75, spec=0.15))
    line = n.noise(30.0 * scale, 5.0, grain, twist=0.7)
    base = n.mix(n.color(), srgb(dark), n.span(line, 0.54, 0.66, (0.0, 0.85)))
    base = n.mix(base, srgb(light), n.span(line, 0.44, 0.34, (0.0, 0.6)))
    n.put(n.b.inputs['Base Color'], base)
    n.bump(line, 0.6, 0.015)
    return n


FINE = ('haut', 'augapfel', 'pupille', 'glut', 'flamme', 'sonne', 'strahl', 'schnalle', 'zopf', 'fibel', 'borte', 'nieten', 'rune', 'blitz', 'handschuh', 'heft')
QUIET = ('haar', 'seiten', 'nacken', 'lose', 'stirn', 'bart', 'flamme', 'sonnenring', 'strahl', 'borte', 'nieten', 'augapfel', 'pupille', 'glut', 'schaft', 'schuh', 'heft', 'rune', 'blitz')


def brush(glow=(), halo=0.0, fine=(), quiet=(), **kw):
    """Malstufe der Feldfiguren (PAINT): abgenommen an Yskaria. glow = leuchtende Teile mit Schein `halo`, fine / quiet zusaetzlich zu den ueblichen."""
    return {**dict(brush=5.0, bristle=0.06, lines=0.42, mute=0.04, contrast=1.08, rest=0.30, form=0.50, sharp=0.50, deep=(0.105, 0.070, 0.085), touch=2.2,
                   glow=glow, halo=halo, fine=FINE + tuple(fine), quiet=QUIET + tuple(quiet)), **kw}
