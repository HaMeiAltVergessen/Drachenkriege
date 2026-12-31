"""Kachelblaetter: sechs Arten Boden aus den Stoffen einer Fraktion. Ausgabe je Kachel 256 x 128 (im Spiel halb so gross)."""
import math

import bpy
import numpy as np

import paint
from body import Part, set_mesh, set_tone

W = 256                       # Kachelbreite im Blatt
SIDE = 1.6                    # Kante einer Kachel in m
SETUP = dict(ppm=W / (SIDE * math.sqrt(2)), size=(W * 3, W * 3 // 2), foot=W * 3 // 4, yaw=45.0)
VARIED = ('boden', 'pfad', 'sperre')  # nur diese haben mehrere Spielarten, die anderen sind Zeichen
KINDS = ('boden', 'pfad', 'pfadfeld', 'randfeld', 'bauplatz', 'sperre')
FULL = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1)]


def wave(x, y, seed, octaves=(1, 2, 3, 5, 8)):
    """Rauschen, das sich mit jeder Kachel wiederholt (-1..1)."""
    rng, out = np.random.default_rng(seed), 0
    for o in octaves:
        for _ in range(4):
            a, b = rng.integers(-o, o + 1, 2)
            out = out + np.sin(2 * math.pi * (a * x + b * y) / SIDE + rng.uniform(0, 6.28)) / o ** 0.7
    return out / 4.0


def field(k, mat, seed=5, high=0.018):
    n = 160
    g = np.linspace(-1.5 * SIDE, 1.5 * SIDE, n)
    x, y = np.meshgrid(g, g, indexing='ij')
    z = high * wave(x, y, seed)
    part = Part(k, 'grund', mat)
    i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
    m = np.array(k.root.matrix_world)
    v = np.stack([x, y, z], -1).reshape(-1, 3) @ m[:3, :3].T
    set_mesh(part.me, v, np.stack([i, i + n, i + n + 1, i + 1], 1))
    a, b = wave(x, y, seed + 1).ravel(), wave(x, y, seed + 2, (1, 2, 3)).ravel()
    set_tone(part.me, np.stack([0.5 * np.clip(-a, 0, 1), 0.5 * np.clip(a, 0, 1), 0.7 * np.clip(b - 0.1, 0, 1)], -1))
    part.update = lambda: None


def repeat(k, make):
    """Ein Teil fuer die mittlere Kachel bauen und mit demselben Netz auf die acht Nachbarn legen."""
    o = make()
    at = o.location.copy()
    for tx, ty in FULL:
        if (tx, ty) != (0, 0):
            c = o.copy()
            c.location = (at.x + tx * SIDE, at.y + ty * SIDE, at.z)
            k.scene.collection.objects.link(c)


def rim(k, mat, at=0.86, r=0.020, z=0.05):
    """Leiste rund um das Feld: am Rand sieht man, was man hier darf."""
    q = SIDE / 2 * at
    for a, b, w, d in ((0, 1, 2 * q, r * 2), (0, -1, 2 * q, r * 2), (1, 0, r * 2, 2 * q), (-1, 0, r * 2, 2 * q)):
        repeat(k, lambda: k.box('platte', mat, (a * q, b * q, z), (w + r * 2 * (a == 0), d, 0.03), bevel=0.006, line='leiste'))


def paving(k, mat, mat2, seed, count=3, gap=0.022, high=0.05, inset=0.0):
    """Platten mit Fugen auf dem Kachelrand; alle neun Kacheln gleich."""
    rng = np.random.default_rng(seed)
    side = SIDE - 2 * inset
    cuts = [0.0] + sorted((np.arange(1, count) / count + rng.uniform(-0.05, 0.05, count - 1)).tolist()) + [1.0]
    for r in range(count):
        x0, x1 = cuts[r] * side, cuts[r + 1] * side
        shift = [0.0] + sorted((np.arange(1, count) / count + rng.uniform(-0.09, 0.09, count - 1)).tolist()) + [1.0]
        for c in range(count):
            y0, y1 = shift[c] * side, shift[c + 1] * side
            z, tilt = high + rng.uniform(-0.012, 0.012), rng.uniform(-1.2, 1.2, 2)
            m = mat if rng.random() < 0.72 else mat2
            repeat(k, lambda: k.box('platte', m, ((x0 + x1 - side) / 2, (y0 + y1 - side) / 2, z - 0.05), (x1 - x0 - gap, y1 - y0 - gap, 0.10), rot=(tilt[0], tilt[1], 0), bevel=0.014, line='stein%d%d' % (r, c)))


def scatter(k, mat, seed, count, size, reach=0.72, squash=0.55):
    """Steine nur im Inneren der mittleren Kachel, damit jede Spielart an jede passt."""
    rng = np.random.default_rng(seed)
    for i in range(count):
        x, y = rng.uniform(-reach, reach, 2) * SIDE / 2
        s = size * rng.uniform(0.5, 1.3)
        k.box('platte', mat, (x, y, s * 0.2), (s, s * rng.uniform(0.6, 1), s * squash), rot=(rng.uniform(-25, 25), rng.uniform(-25, 25), rng.uniform(0, 180)), top=(0.6, 0.7), bevel=s * 0.12, line='brocken%d' % i)


def tufts(k, mat, seed, count, reach=0.7):
    rng = np.random.default_rng(seed)
    for i in range(count):
        x, y = rng.uniform(-reach, reach, 2) * SIDE / 2
        for _ in range(9):
            a, lean = rng.uniform(0, 360), rng.uniform(10, 45)
            k.cyl('platte', mat, (x + rng.normal(0, 0.03), y + rng.normal(0, 0.03), 0.05), 0.012, rng.uniform(0.09, 0.17), rot=(lean, 0, a), r2=0.001, verts=5, bevel=0, line='halm%d' % i)


def layout(k, kind, row, m):
    if kind in ('boden', 'randfeld'):
        field(k, m['ground'])
        if kind == 'boden':
            scatter(k, m['slab2'], 20 + row, (3, 7, 1)[row], 0.09)
            if m.get('tuft'):
                tufts(k, m['tuft'], 30 + row, (1, 0, 4)[row])
        else:
            paving(k, m['slab2'], m['slab2'], 41, count=2, inset=0.17, high=0.055, gap=0.03)
            rim(k, m['blue'], at=0.86)
    elif kind in ('pfad', 'pfadfeld'):
        field(k, m['ground'], high=0.008)
        paving(k, m['slab'], m['slab2'], 50 + row)
        if kind == 'pfadfeld':
            rim(k, m['gold'], at=0.84, z=0.062)
    elif kind == 'bauplatz':
        field(k, m['ground'])
        paving(k, m['slab2'], m['slab2'], 60, count=4, inset=0.10, high=0.075)
        rim(k, m['white'], at=0.80, z=0.09)
    else:
        field(k, m['rock'], high=0.05)
        if not m.get('boulders', True):
            return
        rng = np.random.default_rng(70 + row)
        for i in range(9):  # Felsbrocken, die den Weg versperren; innerhalb der Raute, nichts ragt ueber
            x, y = rng.uniform(-0.62, 0.62, 2) * SIDE / 2
            s = rng.uniform(0.16, 0.40)
            k.box('platte', m['rock'], (x, y, s * 0.12), (s, s * 0.8, s * 0.6), rot=(rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(0, 180)), top=(0.55, 0.65), bevel=0.03, line='fels%d' % i)


def sheet(k, shoot, rows, extra=None, **mats):
    """extra(kind, row) baut die Zutaten einer Welt dazu. Blatt aus sechs Spalten und `rows` Zeilen."""
    h = W // 2
    y, x = np.mgrid[0:h, 0:W] + 0.5
    inside = np.abs(x - W / 2) / (W / 2) + np.abs(y - h / 2) / (h / 2)
    mask = np.clip((1.025 - inside) * 40, 0, 1)
    out = np.zeros((h * rows, W * len(KINDS), 4), np.float32)
    bpy.context.view_layer.update()
    for r in range(rows):
        for c, kind in enumerate(KINDS):
            if r and kind not in VARIED:
                out[r * h:(r + 1) * h, c * W:(c + 1) * W] = out[:h, c * W:(c + 1) * W]
                continue
            before = set(k.scene.objects)
            k.lines.clear()
            k.joint('platte', 'root', (0, 0, 0))
            layout(k, kind, r, mats)
            if extra:
                extra(kind, r)
            cell = paint.finish(*shoot('_%s%d' % (kind, r)), outline=0, brush=8.0, lines=0.30, bristle=0.045, mute=0.30, contrast=1.0)
            cut = cell[h:2 * h, W:2 * W].copy()
            cut[..., 3] = mask
            out[r * h:(r + 1) * h, c * W:(c + 1) * W] = cut
            for o in set(k.scene.objects) - before:
                bpy.data.objects.remove(o)
            k.parts.clear()
    return out
