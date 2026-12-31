"""Welt 3: gemeinsames Aussehen der Leere. Leuchtende Risse auf dem Koerper, aufsteigende Fetzen, dunkler Rauch, violette Kante."""
import math

import numpy as np
from mathutils import Vector

from body import Strands, apply

RIFT = '#b05cff'  # Leitfarbe aller Risse
DEAD = '#2c1c46'  # erloschene Risse
FINISH = dict(detail=0.5, soft_outline=0.45, form=0.6, step=0.8, outline=np.array([0.34, 0.24, 0.56]))  # helle Kante: hebt dunkle Figuren vom Grund ab
SMOKE = ((0.070, 0.045, 0.115), (0.225, 0.140, 0.345))


def rod(k, joint, mat, a, b, r, r2=None, line='riss', verts=6):
    """Stab zwischen zwei Punkten eines Gelenks."""
    a, b = Vector(a), Vector(b)
    d = b - a
    turn = [math.degrees(v) for v in d.to_track_quat('Z', 'Y').to_euler()]
    return k.cyl(joint, mat, (a + b) / 2, r, d.length * 1.12, rot=turn, r2=r if r2 is None else r2, verts=verts, bevel=0, line=line)


def crack(k, joint, center, radii, path, r=0.013, mat='rift'):
    """Riss auf einem Ellipsoid (Mitte, Radien): path = [(Richtung, Hoehe)] in Grad; 0 = vorn (+X), -90 = zur Kamera. Laeuft an den Enden spitz zu."""
    pts = []
    for (a0, e0), (a1, e1) in zip(path, path[1:]):
        for t in (0.0, 0.5):
            pts.append((a0 + (a1 - a0) * t, e0 + (e1 - e0) * t))
    pts.append(path[-1])
    out = []
    for a, e in pts:
        a, e = math.radians(a), math.radians(e)
        out.append([c + q * v for c, q, v in zip(center, radii, (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))])
    n = len(out) - 1
    wide = [r * (0.35 + 0.65 * math.sin(math.pi * min(max(i / n, 0.0), 1.0))) for i in range(n + 1)]
    for i in range(n):
        rod(k, joint, mat, out[i], out[i + 1], wide[i], wide[i + 1])


def wisps(k, name, mat, roots, state, radius=0.030, links=8, flat=0.6):
    """Fetzen, die von der Figur aufsteigen. roots = (Gelenk, Ort, Richtung (Bildachsen), Laenge); state: phase (1 = Schleife zu), wind (x)."""
    t = np.linspace(0, 1, links)

    def points():
        out = []
        for i, (joint, loc, way, length) in enumerate(roots):
            p = apply(np.array(k.joints[joint].matrix_world), np.array([loc], float))[0]
            way = np.array(way, float)
            way = way / np.linalg.norm(way)
            sway = np.sin(2 * math.pi * (state['phase'] - 0.8 * t) + i * 2.1) * t ** 1.3 * length * 0.22
            lift = np.outer(t, way) * length * state.get('long', 1.0)
            lift[:, 0] += sway - state['wind'] * t ** 1.6 * length
            lift[:, 2] += 0.35 * length * t ** 2
            out.append(p + lift)
        return np.array(out)
    size = [radius * (0.75 + 0.5 * ((i * 7) % 5) / 4) for i in range(len(roots))]
    return Strands(k, name, mat, points, size, flat=flat, tip=0.05, taper=0.8)


def smoke(k, spots, state):
    """Rauch hinter der Figur: spots() -> [(x, y, z, Radius, Stauchung, Dichte)] in Weltkoordinaten."""
    k.haze = lambda: dict(puffs=spots(), phase=state['phase'], color=SMOKE)


def at(k, joint, loc=(0, 0, 0)):
    return np.array(k.joints[joint].matrix_world @ Vector(loc))
