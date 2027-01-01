"""Rendert Spielbilder nach talathons-fall/assets (Aufruf: ../render.sh). Eine Figur = figures/<id>.py:
FILES   {Dateipfad unter assets ohne Endung: Variante}, build(k, Variante) baut und stellt sie
SETUP   optional: ppm (Bildpunkte je Meter, Standard 230), size, foot, yaw (foot nur fuer Kacheln und Gebaeude aendern); PORTRAIT = (x, y, z, Hoehe des Ausschnitts in m) in Metern vor der Drehung, NO_FACE = Pfade ohne eigenes Gesicht
PAINT   optional: Werte fuer paint.finish. SHEET = Kachelblatt statt Einzelbild (tiles.py)
Boden = z 0, Fusspunkt im Bild 96 von 512 Punkten ueber dem unteren Rand, bei Gebaeuden 136 (UnitVisual.FOOT, BuildingVisual.FOOT)."""
import importlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, 'lib'), os.path.join(HERE, 'figures')]
sys.dont_write_bytecode = True

import bpy
import numpy as np

import paint
from kit import Kit

ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'art_source', '.out')
ASSETS = os.path.join(ROOT, 'talathons-fall', 'assets')
KEY = np.array([0.85, 0.15, 0.80])  # Grund der Uebermal-Vorlagen: kommt in keiner Figur vor


def use_gpu(scene):
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
        except TypeError:
            continue
        found = [d for d in prefs.devices if d.type == kind]
        if found:
            for d in prefs.devices:
                d.use = d.type == kind
            scene.cycles.device = 'GPU'
            return


def part_material():
    m = bpy.data.materials.new('teile')
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    obj, em, out = n.new('ShaderNodeObjectInfo'), n.new('ShaderNodeEmission'), n.new('ShaderNodeOutputMaterial')
    l.new(obj.outputs['Object Index'], em.inputs[0])
    l.new(em.outputs[0], out.inputs[0])
    return m


def shoot(k, name, parts):
    """Farbbild und Teilnummern der aktuellen Kamera."""
    s, layer = k.scene, bpy.context.view_layer
    fmt, base = s.render.image_settings, os.path.join(OUT, name)
    layer.material_override = None
    fmt.file_format, fmt.color_mode, fmt.color_depth = 'PNG', 'RGBA', '8'
    s.render.filepath = base + '_roh.png'
    bpy.ops.render.render(write_still=True)
    old = s.cycles.samples, s.cycles.use_denoising, s.cycles.pixel_filter_type
    s.cycles.samples, s.cycles.use_denoising, s.cycles.pixel_filter_type = 1, False, 'BOX'
    layer.material_override = parts
    fmt.file_format, fmt.color_mode, fmt.color_depth = 'OPEN_EXR', 'RGBA', '32'
    s.render.filepath = base + '_teile.exr'
    bpy.ops.render.render(write_still=True)
    s.cycles.samples, s.cycles.use_denoising, s.cycles.pixel_filter_type = old
    layer.material_override = None
    color, ids = paint.load(base + '_roh.png'), paint.load(base + '_teile.exr')
    os.remove(base + '_teile.exr')
    return color, ids[..., 0] * (ids[..., 3] > 0.5)


def brushes(k, mod, variant=None):
    """PAINT der Figur (auch als Funktion der Variante); `fine`, `quiet` und `glow` nennen Teile beim Namen (Anfang genuegt), die Malstufe braucht ihre Nummern."""
    out = getattr(mod, 'PAINT', {})
    out = dict(out(variant) if callable(out) else out)
    for key in ('fine', 'quiet', 'glow'):
        if key in out:
            out[key] = [i for n, i in k.lines.items() if n.startswith(tuple(out[key]))]
    return out

def check(name, cell):
    a = cell[..., 3]
    if max(a[0].max(), a[-1].max(), a[:, 0].max(), a[:, -1].max()) > 0.05:
        print('WARNUNG %s beruehrt den Bildrand' % name)
    if a.max() < 0.9:
        print('WARNUNG %s ist leer' % name)


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    flags = {a for a in args if a.startswith('--')}
    target = os.path.join(OUT, 'probe') if '--probe' in flags else ASSETS
    os.makedirs(OUT, exist_ok=True)
    for figure in [a for a in args if not a.startswith('--')]:
        mod = importlib.import_module(figure)
        only = [f[7:] for f in flags if f.startswith('--only=')]
        for path, variant in mod.FILES.items():
            if only and not path.endswith(tuple(only)):
                continue
            k = Kit(samples=16 if '--fast' in flags else 64, **getattr(mod, 'SETUP', {}))
            use_gpu(k.scene)
            mod.build(k, variant)
            k.update_cables()
            parts = part_material()
            name = os.path.basename(path)
            if '--hands' in flags:
                hands(k, name)
                continue
            if '--big' in flags:
                big(k, name)
                continue
            if '--blend' in flags:
                bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, name + '.blend'), copy=True)
            if hasattr(mod, 'sheet'):  # Kachelblatt: die Figur setzt ihre Bilder selbst zusammen
                cell = mod.sheet(k, lambda n: shoot(k, name + n, parts))
            else:
                cell = paint.finish(*shoot(k, name, parts), **brushes(k, mod, variant))
                check(name, cell)
            paint.save(os.path.join(target, *path.split('/')) + '.png', cell)
            print('FERTIG', path, flush=True)
            if getattr(mod, 'PORTRAIT', None) and path not in getattr(mod, 'NO_FACE', ()):
                face(k, mod, path, name, parts, target)


def hands(k, name):
    """Pruefbild je Hand, stark vergroessert, aus der Spielkamera."""
    s = k.scene
    s.render.resolution_x = s.render.resolution_y = 480
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
    for side in 'rl':
        if 'hand_' + side not in k.joints:
            continue
        k.look(k.joints['hand_' + side].matrix_world.translation, 30.0, 0.55)
        s.render.filepath = os.path.join(OUT, 'hand_%s_%s.png' % (name, side))
        bpy.ops.render.render(write_still=True)
    print('FERTIG Haende', name, flush=True)


def big(k, name):
    """Vorlage zum Uebermalen: 2048 Punkte, einfarbiger Grund, ohne Malstufe. Freistellen: talathons-fall/tools/import_figure.gd."""
    s = k.scene
    s.render.resolution_percentage = 200
    s.render.filepath = os.path.join(ROOT, 'art_source', 'vorlagen', name + '.png')
    s.render.image_settings.file_format, s.render.image_settings.color_mode = 'PNG', 'RGBA'
    bpy.ops.render.render(write_still=True)
    a = paint.load(s.render.filepath)
    a[..., :3] = a[..., :3] * a[..., 3:] + KEY * (1 - a[..., 3:])
    a[..., 3] = 1
    paint.save(s.render.filepath, a)
    print('FERTIG', s.render.filepath, flush=True)


def face(k, mod, path, name, parts, target):
    """Brustbild vom selben Modell; ein gemaltes Portraet (ohne Eintrag in blender_faces.txt) bleibt liegen."""
    png = os.path.join(target, *path.split('/')) + '_portrait.png'
    book = os.path.join(HERE, 'blender_faces.txt')
    mine = open(book, encoding='utf-8').read().split() if os.path.exists(book) else []
    if target == ASSETS and os.path.exists(png) and path not in mine:
        print('WARNUNG gemaltes Portraet bleibt:', path)
        return
    k.portrait_camera(*mod.PORTRAIT)
    cell = paint.finish(*shoot(k, name + '_portrait', parts), **{**brushes(k, mod), 'outline': 0, 'bristle': 0.05, 'brush': 7.0})
    paint.save(png, paint.backdrop(cell))
    if target == ASSETS and path not in mine:
        with open(book, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(sorted(mine + [path])) + '\n')
    print('FERTIG', path + '_portrait', flush=True)


try:
    main()
except Exception:
    import traceback
    traceback.print_exc(file=sys.stdout)
    sys.exit(1)
