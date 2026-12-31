"""Murum: echter Koerper (models/murum_body.blend) mit gezeichneten Muskelfurchen, rotes langes Haar, Vollbart, gruene Augen, offene
aermellose Robe, Guertel, Unterarmwickel, weite Hose, Wickelstiefel. Vorbild: characters/murum/sheets/idle.png und attack.png.
Posen: Winkel in Grad, Orte in Metern; `staff` = Stab in Bildkoordinaten (x, z, Winkel wie im Spiel, Tiefe, Griff rechts, Griff links)."""
import math

import numpy as np
from mathutils import Vector

from body import Sheet, Strands, mat4
from figure import (HIDE, P, R, UP, boot, facing, folds, hold_loop, legs, lock_tone, pick, pose, ribbon, rnd, shell, spot, steps, strike, tones,
                    torso_rings)
from follow import Chains
from kit import sample
from skin import Body, Skin, unit

SETUP = dict(pixel=2, height=1.92, yaw=38.0, samples=64)
FINISH = dict(detail=0.75, soft_outline=0.75, form=0.9, step=0.9)
COLORS = 60
WILD = dict(long=1.0, back=1.0, tatter=0.0)  # Haarlaenge, Zug nach hinten, zerfetzter Saum (mirror_3d stellt um)
HIDE.update(('weste', 'schulter_l', 'schulter_r', 'hair0', 'hair1', 'hair2', 'hair3'))  # fuer Ansichten ohne Kleidung (Pose: hide)


def build(k):
    import bpy
    k.scene.view_settings.exposure = -0.30
    bpy.data.objects['rim'].data.energy = 1.3
    bpy.data.objects['rim'].data.color = (0.75, 0.62, 0.72)
    bpy.data.objects['fill'].data.energy = 1.8
    bpy.data.objects['fill'].data.color = (0.36, 0.31, 0.36)
    bpy.data.objects['key'].rotation_euler = [math.radians(a) for a in (46, 0, -28)]
    k.soft('skin', '#92574b', '#3d161d', light='#bc8473', ao=0.07, rough=0.7, spec=0.15, tone=True, second='#6a2413')
    k.soft('hair', '#5e180d', '#1c0608', light='#a23c18', ao=0.05, rough=0.6, spec=0.15, tone=True)
    k.soft('robe', '#3f4041', '#101015', light='#5d5e5d', back='#1d2036', ao=0.08, tone=True)
    k.soft('pants', '#2c2a25', '#0d0b0e', light='#443f36', ao=0.10, tone=True)
    k.soft('belt', '#633a25', '#200f0d', light='#8a5a3a', ao=0.05, tone=True)
    k.soft('boot', '#3b2017', '#130909', light='#583527', ao=0.05, tone=True)
    k.soft('wrap', '#30302f', '#0d0c0f', light='#54544f', ao=0.04, tone=True)
    k.glow('eye', '#2ee878', 1.4)

    b = R['body'] = Body(k, 'murum_body')
    line, lite = b.grooves(_muscles(b))
    b.trees = {}  # Kleidung liegt auf der fertigen Form
    R['line'], R['lite'] = line, lite
    paint = _face(b)
    paint[:, 0] = np.maximum(paint[:, 0], 0.85 * line)
    paint[:, 1] = np.maximum(paint[:, 1], 0.55 * lite + _fibres(b))
    w = {n: b.w[:, i] for i, n in enumerate(b.names)}
    leg = sum(w[j + s] for j in ('thigh', 'shin', 'foot', 'toe') for s in ('_l', '_r'))
    Skin(k, 'haut', 'skin', b, leg + 0.7 * w['hips'] < 0.5, paint)
    Skin(k, 'hose', 'pants', b, (leg + w['hips'] > 0.3) & (b.v[:, 2] > 0.93) & (b.v[:, 2] < 1.08), tones(np.zeros(len(b.v))), push=0.012)
    for y, s in ((1, 'l'), (-1, 'r')):
        _pants(k, b, s, y)
        boot(k, b, s, w)
        _wraps(k, b, s, y)
        _cap(k, b, s, y)
        at = b.bone['eye_' + s][0]
        eye = b.bone['eye_' + s]
        size = np.abs(eye[1] - eye[0]).max()
        k.ball('head', 'eye', at - b.head_of('head') + [size * 0.72, 0, 0], size * 0.62, scale=(0.6, 1.15, 0.62), line='haut')
    _vest(k, b)
    _belt(k, b)
    _skirt(k, b)
    _hair(k, b)
    k.finish['calm'] = {k.lines['haar']: 0.35}
    k.finish['through'], k.finish['skin'] = (k.lines['haar'],), k.lines['haut']
    spots = {s: b.with_joint('head', b.bone['eye_' + s][:1] + [0.012, 0, 0]) for s in 'lr'}
    k.eyes = lambda: [(spots[s]()[0], mat4(k.joints['head'].matrix_world)[:3, :3] @ np.array([1, y * 0.35, 0])) for s, y in (('l', 1), ('r', -1))]
    k.rest = {n: o.location.copy() for n, o in k.joints.items()}


# --- Koerper ----------------------------------------------------------------------------------------

def _muscles(b):
    """Furchen in Ruhehaltung: vorn als (y, z), Arme als (Anteil der Laenge, Winkel)."""
    front = [
        ([(0, 1.53), (0, 1.44), (0, 1.35)], 1.0),                                          # Brustbein
        ([(0.006, 1.350), (0.05, 1.325), (0.105, 1.327), (0.16, 1.362), (0.20, 1.42)], 1.0),  # Brustkante
        ([(0.03, 1.505), (0.09, 1.525), (0.17, 1.52)], 0.7),                               # Schluesselbein
        ([(0.155, 1.515), (0.185, 1.47), (0.205, 1.42)], 0.9),                             # Brust/Schulter
        ([(0.02, 1.45), (0.09, 1.455), (0.17, 1.46)], 0.35), ([(0.02, 1.40), (0.09, 1.395), (0.17, 1.42)], 0.35),
        ([(0, 1.33), (0, 1.16), (0, 1.03)], 0.9),                                          # Bauchmitte
        ([(0.006, 1.335), (0.055, 1.30), (0.085, 1.25)], 0.7),                             # Rippenbogen
        ([(0.088, 1.29), (0.082, 1.20), (0.078, 1.10), (0.06, 1.02)], 0.8),                # Bauchrand
        ([(0.004, 1.283), (0.04, 1.278), (0.08, 1.288)], 0.8), ([(0.004, 1.222), (0.04, 1.216), (0.08, 1.225)], 0.8),
        ([(0.004, 1.160), (0.04, 1.154), (0.078, 1.162)], 0.7),
        ([(0.10, 1.275), (0.135, 1.30)], 0.7), ([(0.10, 1.235), (0.137, 1.262)], 0.7), ([(0.10, 1.195), (0.135, 1.222)], 0.6),
        ([(0.014, 1.545), (0.036, 1.61), (0.060, 1.69)], 1.0),                              # Hals
    ]
    back = [
        ([(0, 1.56), (0, 1.42), (0, 1.22), (0, 1.05)], 0.6),                    # Wirbelsaeule
        ([(0.052, 1.475), (0.062, 1.42), (0.085, 1.385)], 0.55),                # innere Kante des Schulterblatts
        ([(0.085, 1.385), (0.135, 1.392), (0.185, 1.43)], 0.65),                # untere Kante, geht in die Achsel ueber
        ([(0.10, 1.505), (0.155, 1.492), (0.205, 1.475)], 0.45),                # Trapez/Schulter
        ([(0.022, 1.18), (0.065, 1.235), (0.110, 1.29)], 0.55),                 # Rand des Rueckenmuskels
        ([(0.068, 1.17), (0.066, 1.11), (0.052, 1.05)], 0.45),                  # Rueckenstraenge
    ]
    out = []
    for p, power, side in [(*q, 1) for q in front] + [(*q, -1) for q in back]:
        for y in ((1, -1) if any(q[0] for q in p) else (1,)):
            p = [(q[0] * (1.12 if side > 0 and q[1] > 1.31 and q[0] > 0.03 else 1), q[1]) for q in p] if y == 1 else p  # breitere Brust
            fine = np.stack([np.interp(np.linspace(0, len(p) - 1, 24), range(len(p)), c) for c in np.array(p, float).T], 1)
            hit = b.on_front(fine * [y, 1], b.tree('chest', 'waist', 'hips', 'neck'), side)
            if len(hit) > 2:
                out.append((hit, power))
    up, lo = b.len['upper'], b.len['fore']
    for y, s in ((1, 'l'), (-1, 'r')):
        for joint, pts, length, power in (
                ('arm_', [(0.02, 5), (0.25, 40), (0.50, 88)], up, 1.0), ('arm_', [(0.50, 92), (0.28, 140), (0.05, 172)], up, 1.0),  # Schulter
                ('arm_', [(0.10, 70), (0.40, 85)], up, 0.4), ('arm_', [(0.08, 110), (0.38, 98)], up, 0.4),
                ('arm_', [(0.50, 90), (0.75, 95), (0.98, 80)], up, 0.9),                         # Bizeps/Trizeps aussen
                ('arm_', [(0.30, -75), (0.65, -85), (0.95, -70)], up, 0.9), ('arm_', [(0.84, -55), (0.91, 0), (0.86, 55)], up, 0.8),
                ('arm_', [(0.52, 125), (0.72, 140), (0.82, 165)], up, 0.7),
                ('fore_', [(-0.02, 50), (0.22, 35), (0.50, 10)], lo, 0.9), ('fore_', [(0.05, 100), (0.30, 85), (0.62, 60)], lo, 0.8),
                ('fore_', [(0.05, 150), (0.35, 140), (0.65, 120)], lo, 0.7), ('fore_', [(0.05, -20), (0.30, -30), (0.6, -40)], lo, 0.7)):
            out.append((b.on_limb(joint + s, pts, length, y), power))
    return out


def _fibres(b):
    """Zarte Muskelfasern/Flecken, fest an der Haut."""
    x, y, z = b.v.T
    f = np.sin(z * 95 + y * 40) * np.sin(y * 85 - z * 30 + x * 50) + 0.6 * np.sin((x + y) * 160 + z * 70)
    return 0.22 * np.clip(f, 0, 1)


def _face(b):
    v = b.v
    paint = np.zeros((len(v), 3))
    head = b.w[:, b.names.index('head')] + b.w[:, b.names.index('neck')] > 0.5
    eye, lips = b.bone['eye_l'][0], v[b.part['lips']].mean(0)
    chin = v[head & (v[:, 0] > lips[0] - 0.05) & (v[:, 2] > lips[2] - 0.075)][:, 2].min()
    ear = v[b.part['ears']].mean(0)
    front = v[head][:, 0].max()
    x, y, z = v.T
    cheek = lips[2] + 0.012 + np.clip((front - 0.035 - x) / (front - 0.035 - ear[0]), 0, 1) ** 1.3 * (ear[2] - lips[2])
    beard = head & (x > ear[0] - 0.004) & (z < cheek) & (z > chin - 0.004) & ~b.part['lips']
    beard |= head & (np.abs(y) < 0.034) & (z > lips[2]) & (z < lips[2] + 0.019) & (x > lips[0] - 0.03)
    paint[head & (z > lips[2] - 0.01) & (x > ear[0] + 0.02), 0] = 0.40  # Schatten der Haare auf dem Gesicht
    R['beard'], R['lips'], R['ear'], R['chin'] = beard, lips, ear, chin
    paint[beard | b.part['scalp'], 2] = 0.9
    brow = np.exp(-0.5 * ((z - eye[2] - 0.021 - 0.10 * (np.abs(y) - 0.03)) / 0.0065) ** 2) * (np.abs(np.abs(y) - 0.034) < 0.026) * (x > eye[0] - 0.01)
    paint[:, 2] = np.maximum(paint[:, 2], brow)
    paint[:, 0] = np.maximum(paint[:, 0], brow * 0.6)
    for s in (1, -1):
        d = np.linalg.norm((v - eye * [1, s, 1]) * [1, 0.7, 1.1], axis=1)
        paint[:, 0] = np.maximum(paint[:, 0], 0.7 * np.exp(-0.5 * (d / 0.017) ** 2))
        # Wangenknochen und Nasenfluegel
        for p, q, power in (((0.05, eye[2] - 0.028), (0.062, lips[2] + 0.025), 0.6), ((0.017, eye[2] - 0.03), (0.026, lips[2] + 0.02), 0.6)):
            t = np.clip(((y * s - p[0]) * (q[0] - p[0]) + (z - p[1]) * (q[1] - p[1])) / ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), 0, 1)
            d = np.hypot(y * s - p[0] - t * (q[0] - p[0]), z - p[1] - t * (q[1] - p[1]))
            paint[:, 0] = np.maximum(paint[:, 0], power * np.exp(-0.5 * (d / 0.005) ** 2) * (x > ear[0] + 0.03) * head)
    # Licht auf dem Halsmuskel, damit er sich vom Haarschatten abhebt
    neck = b.w[:, b.names.index('neck')] * (z < chin + 0.01) * (x > -0.01)
    paint[:, 1] = np.maximum(paint[:, 1], 0.55 * neck * np.exp(-0.5 * ((np.abs(y) - 0.055) / 0.018) ** 2))
    return paint


# --- Kleidung ---------------------------------------------------------------------------------------

def _pants(k, b, s, y):
    rows, cols = 34, 56
    phi = np.linspace(-math.pi, math.pi, cols, endpoint=False)
    tree = b.tree('thigh_' + s, 'shin_' + s)
    L = b.len['thigh']
    u = np.linspace(0.02, 1.40, rows + 1)  # 1 = Knie, danach Unterschenkel
    pts = np.zeros((rows + 1, cols, 3))
    tone = np.zeros((rows + 1, cols, 3))
    loose = np.interp(u, [0, 0.3, 0.75, 1.05, 1.22, 1.33, 1.40], [0.018, 0.026, 0.040, 0.062, 0.060, 0.026, 0.006])
    for i, t in enumerate(u):
        joint, z = ('thigh_' + s, -t * L) if t <= 1 else ('shin_' + s, -(t - 1) * L)
        a, d, r = b.around(joint, np.full(cols, z), phi, tree, miss=0.085, longest=0.16)
        # Falten laufen schraeg von Huefte und Knie zum Bund
        f, c = folds(phi * 3 + y * t * 9 + 1.3 * np.sin(phi * 2 + t * 5) + (1.8 if y > 0 else 0))
        g, e = folds(t * 34 + 2.2 * np.sin(phi + y), 0.5)
        knee = np.clip((t - 0.85) / 0.3, 0, 1)
        pts[i] = shell(b, a, d, r, loose[i] * (1 + 0.30 * f * (1 - 0.5 * knee) + 0.22 * g * knee))
        tone[i] = c * (0.75 - 0.35 * knee) + e * knee * 0.7
    Sheet(k, 'bein_' + s, 'pants', b.fit(pts), np.ones((rows, cols), bool), thick=0.0, tone=tone)


def _wraps(k, b, s, y):
    arm, leg = b.tree('fore_' + s, 'hand_' + s), b.tree('shin_' + s, 'foot_' + s)
    F, L = b.len['fore'], b.len['shin']
    for n, (mat, phase, turns) in enumerate((('wrap', 0.3, 5.0 * y), ('wrap', 2.4, -4.5 * y), ('belt', 1.2, 2.6 * y))):
        ribbon(k, b, 'armband_%s%d' % (s, n), mat, 'fore_' + s, arm, -F * 0.42, -F * 0.97, turns, 0.040 if n < 2 else 0.016, 0.008 + n * 0.004, phase, 90)
    for n, (mat, phase, turns) in enumerate((('boot', 0.2, 4.0 * y), ('boot', 2.8, -4.0 * y), ('belt', 1.0, 3.0 * y))):
        ribbon(k, b, 'beinband_%s%d' % (s, n), mat, 'shin_' + s, leg, -L * 0.27, -L * 0.93, turns, 0.036 if n < 2 else 0.013, 0.017 + n * 0.004, phase, 90)


def _vest(k, b):
    rows, cols = 38, 120
    phi = np.linspace(-math.pi, math.pi, cols, endpoint=False)
    zs = np.linspace(1.04, 1.565, rows + 1)
    u = np.linspace(0, 1, rows + 1)
    start, d, r = torso_rings(b, zs, phi, 0.250)
    # Stoff faellt von der Brust gerade zum Guertel, statt der Taille zu folgen
    chest = int(np.argmin(np.abs(zs - 1.40)))
    for j in range(cols):
        hang = np.interp(np.arange(chest + 1), [0, chest], [r[0, j] + 0.004, r[chest, j]])
        front = np.interp(abs(math.degrees(phi[j])), [55, 100], [1, 0])  # hinten und seitlich liegt er an
        r[:chest + 1, j] += front * np.maximum(hang * 0.985 - r[:chest + 1, j], 0)
    # V-Ausschnitt mit Revers
    half = np.radians(np.interp(u, [0, 0.08, 0.42, 0.72, 0.88, 1.0], [0, 5, 23, 37, 56, 84]))
    jag = 0.035 * (rnd(rows + 1, 4) - 0.5)
    P, U = np.meshgrid(phi, u)
    H = half[:, None]
    f, tone = folds(P * 8 + np.sign(P) * U * 7 + 0.9 * np.sin(P * 3 + U * 6))
    g, more = folds(P * 17 - np.sign(P) * U * 5)
    # Ruecken: Stoff gespannt, Falten von den Schulterblaettern zur Taille, Muskeln druecken durch
    rear = np.clip((np.abs(np.degrees(P)) - 70) / 35, 0, 1)
    b2, tb = folds(np.abs(P) * 5.5 - (zs[:, None] - 1.04) * 16 + 0.5 * np.sin(P * 5))
    i, w = b.near(start + d * r[..., None], 5)
    dark, high = [(R[n][i] * w).sum(1).reshape(r.shape) for n in ('line', 'lite')]
    pts = shell(b, start, d, r, (1 - rear) * (0.014 + 0.0065 * f + 0.003 * g) + rear * (0.010 + 0.0025 * b2 - 0.004 * dark))
    skin = np.zeros(tone.shape)
    skin[..., 0], skin[..., 1] = 0.8 * dark, 0.7 * high * (dark < 0.3)
    tone = (0.8 * tone + 0.35 * more) * (1 - 0.9 * rear[..., None]) + rear[..., None] * (0.40 * tb + skin)
    edge = np.degrees(np.abs(P) - H)
    tone[..., 1] = np.where((edge > 0) & (edge < 10), 0.75, tone[..., 1])
    tone[..., 0] = np.where((edge > 0) & (edge < 10), 0.0, tone[..., 0])
    tone[..., 0] = np.where((edge >= 10) & (edge < 14), 0.9, tone[..., 0])
    pts += (d * (0.010 * ((edge > -3) & (edge < 10)))[..., None])
    mid = np.abs(phi + math.pi / cols)
    mask = np.array([mid > half[min(i + 1, rows)] + jag[i] for i in range(rows)])
    Sheet(k, 'weste', 'robe', b.fit(pts, 10), mask, thick=0.008, tone=np.clip(tone, 0, 1))


def _cap(k, b, s, y):
    """Ausgefranster Stoff ueber der Schulter."""
    rows, cols = 9, 44
    phi = np.radians(np.linspace(-30, 210, cols)) * y
    ragged = 0.0 + 0.026 * np.abs(((np.arange(cols) * 0.27 + rnd(cols, 8 + y) * 0.4) % 1) * 2 - 1)
    pts, tone = np.zeros((rows + 1, cols, 3)), np.zeros((rows + 1, cols, 3))
    for i, t in enumerate(np.linspace(0, 1, rows + 1)):
        a, d, r = b.around('arm_' + s, 0.045 - t * (0.040 + ragged), phi, None, miss=0.085, longest=0.15)
        f, c = folds(phi * 9 + 2 * np.sin(phi * 3))
        pts[i] = shell(b, a, d, np.minimum(r, 0.124), 0.012 + 0.002 * t + 0.003 * f)
        tone[i] = c * 0.8
    tone[-1, :, 1] = 0.6
    c = Sheet(k, 'schulter_' + s, 'robe', b.fit(pts, 10), np.ones((rows, cols - 1), bool), thick=0.006, closed=False, tone=tone)
    c.ob.pass_index = k.lines['weste'] if 'weste' in k.lines else k.lines.setdefault('weste', len(k.lines) + 1)


def _belt(k, b):
    cols = 72
    phi = np.linspace(-math.pi, math.pi, cols, endpoint=False)
    for n, (z0, z1, grow) in enumerate(((1.030, 1.082, 0.030), (1.072, 1.122, 0.026))):
        zs = np.linspace(z0, z1, 6)
        start, d, r = torso_rings(b, zs, phi, 0.25)
        start = start + UP * (0.010 * np.sin(phi + n * 2.2))[None, :, None]
        r = np.repeat(r.max(0)[None], 6, 0)
        tone = np.zeros((6, cols, 3))
        tone[[0, 5], :, 0] = 0.7
        tone[2:4, :, 1] = 0.45 + 0.35 * np.sin(phi * 5 + n)
        tone[1:5, :, 0] += 0.7 * (np.sin(phi * 7 + np.arange(4)[:, None] * 1.1 + n * 2) > 0.82)
        pts = start + d * (r + grow + 0.004 * np.sin(np.linspace(0, math.pi, 6))[:, None])[..., None]
        Sheet(k, 'guertel%d' % n, 'belt', b.fit(pts, 10), np.ones((5, cols), bool), thick=0.010, tone=np.clip(tone, 0, 1))
    front = float(torso_rings(b, np.array([1.075]), np.array([-0.35]), 0.3)[2][0, 0]) + 0.050
    knot = np.array([front * math.cos(-0.35), front * math.sin(-0.35), 1.075])
    k.ball('waist', 'belt', knot - b.head_of('waist'), 0.032, scale=(0.75, 1.1, 0.95), line='knoten')
    root = knot + np.array([[0.004, -0.012, -0.015], [0.004, 0.012, -0.015]])
    rest = root[:, None] + np.array([[0.13, -0.05, -0.30], [0.12, 0.0, -0.20]])[:, None] * np.linspace(0, 1, 7)[None, :, None]
    R['tail'] = Chains(b.with_joint('waist', rest), stiff=(120, 12), colliders=lambda: legs(k, 0.05))
    a = np.abs(np.cos(np.arange(8) * math.pi / 4))
    t = tones(np.tile(np.where(a > 0.9, 0.7, 0), 14), np.tile(np.where(a < 0.4, 0.5, 0), 14))
    Strands(k, 'guertelende', 'belt', lambda: R['tail'].p, 0.021, sides=8, flat=0.35, tip=0.8, tone=t,
            outward=lambda: np.broadcast_to(facing(k) @ [1.0, -0.2, 0], R['tail'].p.shape))


def _skirt(k, b):
    rows, cols = 12, 120
    phi = np.linspace(-math.pi, math.pi, cols, endpoint=False)
    deg = np.abs(np.degrees(phi))
    length = np.interp(deg, [0, 14, 20, 32, 46, 90, 130, 180], [0.72, 0.68, 0.24, 0.22, 0.52, 0.62, 0.58, 0.66])
    # Fetzen: unregelmaessige Spitzen, dazwischen eingerissen
    tooth = np.abs(((np.arange(cols) * 0.21 + rnd(cols, 2) * 0.30) % 1) * 2 - 1)
    length = length * (0.52 + 0.68 * tooth) * (1 - WILD['tatter'] * rnd(cols, 3))
    base = torso_rings(b, np.array([1.05]), phi, 0.25)[2][0] + 0.034
    t = np.linspace(0, 1, rows + 1)
    f, c = folds(phi * 9 + 0.8 * np.sin(phi * 4))
    g, e = folds(phi * 21 + 2)
    out = np.stack([np.cos(phi), np.sin(phi), np.zeros(cols)], 1)
    rest = np.zeros((cols, rows + 1, 3))
    tone = np.zeros((cols, rows + 1, 3))
    for j in range(rows + 1):
        flare = 0.20 * t[j] ** 1.1 * length / 0.55 + (0.030 * f + 0.012 * g) * t[j] ** 0.7
        rest[:, j] = out * (base + flare)[:, None] + UP * (1.055 - length * t[j] * 0.97)[:, None] - [0.005, 0, 0]
        tone[:, j] = 0.85 * c + 0.45 * e
        tone[:, j, 1] = np.maximum(tone[:, j, 1], 0.5 * (j >= rows - 1))
    R['skirt'] = Chains(b.with_joint('hips', rest), stiff=(140, 16), gravity=5.0, damp=9.0, wind=(-1.0, 0, 0), flutter=1.6, colliders=lambda: legs(k), weave=0.35)
    Sheet(k, 'rock', 'robe', lambda: R['skirt'].p[::-1].transpose(1, 0, 2), np.ones((rows, cols), bool), thick=0.0,
          tone=np.clip(tone[::-1].transpose(1, 0, 2), 0, 1))


# --- Haar -------------------------------------------------------------------------------------------

def _comb(b, root, n0, length, lift, seed, count=12, back=0.5, curtain=False):
    """Legt Straehnen in Ruhehaltung: vom Scheitel zur Seite und nach hinten, dann fallend; nie im Kopf oder in der Schulter.
    curtain: stattdessen nach vorn ueber Stirn und Wangen."""
    r = np.random.default_rng(seed)
    m = len(root)
    p = root + n0 * lift
    path = [root - n0 * 0.004]
    top = np.clip(n0[:, 2], 0, 1)
    side = np.sign(root[:, 1] + 1e-6)
    if curtain:
        d = unit(np.stack([np.full(m, 0.55), side * (0.15 + 0.5 * r.random(m)), 0.25 * np.ones(m)], 1))
    else:
        d = unit(np.stack([-0.35 - 0.5 * r.random(m), side * (0.35 + 0.9 * top), 0.1 * np.ones(m)], 1))
    step = (length / (count - 1))[:, None]
    back = back * (0.4 + 1.9 * r.random(m) ** 2)
    wide = 0.10 + 0.45 * r.random(m) ** 2
    drift = 0.28 * (r.random(m) - 0.35)
    for i in range(count - 1):
        t = i / (count - 2)
        if curtain:
            fall = np.stack([np.full(m, -0.12), side * drift, -np.ones(m)], 1)
        else:
            fall = np.stack([-back * (0.35 + 0.9 * t), side * wide * t, -np.ones(m)], 1)
        d = unit(d * (0.80 - 0.25 * t) + unit(fall) * 0.42)
        p = p + d * step
        idx = np.array([b.kd.find(Vector(q))[1] for q in p])
        n = b.n[idx]
        deep = ((p - b.v[idx]) * n).sum(1)
        gap = lift + 0.010
        p = p + n * np.maximum(gap - deep, 0)[:, None] * (deep < gap)[:, None]
        path.append(p)
    p = np.stack(path, 1)
    if not curtain:  # unterhalb des Kiefers faellt das Haar hinter den Hals, der bleibt an der Seite frei
        jaw = R['lips'][2]
        most = np.interp(p[..., 2], [jaw - 0.02, jaw + 0.08], [-0.080, R['ear'][0]]) + 0.03 * (r.random((m, 1)) - 0.5)
        p[..., 0] = np.where(p[..., 2] < jaw + 0.08, np.minimum(p[..., 0], most), p[..., 0])
    # Locken: Wellen quer zur Fallrichtung, zur Spitze staerker
    t = np.linspace(0, 1, count)[None]
    s = np.cumsum(np.repeat(step, count, 1), 1)
    phase = r.random((m, 1)) * 6.28
    size = (0.006 + 0.008 * r.random((m, 1))) if curtain else (0.013 + 0.036 * r.random((m, 1)))
    wave = np.sin(s / (0.018 + 0.014 * r.random((m, 1))) + phase) * t ** 0.7 * size
    across = unit(np.cross(np.gradient(p, axis=1), UP + [0.2, 0.1, 0]))
    return p + across * wave[..., None] + UP * (0.4 * wave * np.cos(phase))[..., None]


class Bundle:
    """Jede Kette traegt mehrere duennere Straehnen: an der Wurzel breit, zur Spitze zusammenlaufend, manche spalten sich am Ende."""

    def __init__(self, chains, away, per, spread, seed, split=0.35):
        r = np.random.default_rng(seed)
        n = len(chains.rest())
        self.chains, self.away, self.per = chains, away, per
        t = np.linspace(0, 1, chains.rest().shape[1])[None, None]
        at = np.linspace(-1, 1, per)[None, :, None] + 0.35 * (r.random((n, per, 1)) - 0.5)
        ends = np.where(r.random((n, 1, 1)) < split, 0.9, 0.12) * (0.6 + 0.8 * r.random((n, per, 1)))
        self.off = spread * at * ((1 - t) ** 0.8 + ends * t ** 2.5)
        self.lift = spread * 0.35 * (r.random((n, per, 1)) - 0.3) * np.sin(t * math.pi)
        self.fan = np.random.default_rng(seed + 9).normal(size=(n, 1, 3)) * [0.3, 0.8, 0.45]
        self.cut = 1 - 0.28 * r.random((n, per, 1)) * (np.abs(at) > 0.2)  # Enden verschieden lang

    def points(self):
        p = self.chains.p
        out = p - self.away()
        tan = np.gradient(p, axis=1)
        across, up = unit(np.cross(tan, out)), unit(out)
        n, m, _ = p.shape
        # verschieden lang: laengs der Kette neu abtasten
        at = np.linspace(0, m - 1.001, m)[None, None] * self.cut
        i = at.astype(int)
        f = (at - i)[..., None]
        row = np.arange(n)[:, None, None]
        # im Schwung faechern die Straehnen auf, in Ruhe nicht
        swing = np.linalg.norm(p - self.chains.prev, axis=2, keepdims=True)
        p = p + self.fan * np.minimum(swing, 0.35) * 0.45
        q = p[row, i] * (1 - f) + p[row, i + 1] * f
        q = q + across[row, i] * self.off[..., None] + up[row, i] * self.lift[..., None]
        return q.reshape(n * self.per, m, 3)

    def outward(self):
        return np.repeat(self.chains.p - self.away(), self.per, 0)


def _layer(k, b, key, rest, wide, per, seed, dark, shine, stiff, slack, colliders, middle, flat=0.34, reach=None):
    r = np.random.default_rng(seed)
    m = len(rest)
    R[key] = Chains(b.with_joint('head', rest), stiff=stiff, gravity=1.2, damp=8.0, wind=(-1.0, 0, 0.1), flutter=2.0, colliders=colliders, vary=0.9,
                    limit=lambda p, goal: _off_face(k, p, goal, slack, reach))
    away = b.with_joint('head', np.broadcast_to(middle, rest.shape))
    g = Bundle(R[key], away, per, wide, seed + 1)
    size = np.repeat(wide * (0.55 + 0.35 * r.random(m)), per) * (0.8 + 0.4 * r.random(m * per))
    s = Strands(k, key, 'hair', g.points, size, sides=8, flat=flat, tip=0.05, outward=g.outward,
                tone=lock_tone(rest, per, 8, seed + 2, dark, shine))
    s.ob.pass_index = k.lines.setdefault('haar', len(k.lines) + 1)


def _hair(k, b):
    scalp = np.nonzero(b.part['scalp'])[0]
    v, n = b.v[scalp], b.n[scalp]
    middle = v.mean(0)
    shine = v[:, 2].max() - 0.030
    head = lambda: _head(k, b)
    # innen dunkel und dicht, aussen heller und loser, zuletzt abstehende Spitzen
    for g, (count, gap, lift, long, wide, per, dark) in enumerate((
            (70, 0.018, 0.005, 0.33, 0.026, 3, 0.45), (64, 0.019, 0.016, 0.39, 0.024, 4, 0.05),
            (34, 0.024, 0.028, 0.43, 0.018, 4, 0.0), (26, 0.026, 0.036, 0.46, 0.008, 2, 0.0))):
        i = pick(v, count, gap, 5 + g)
        r = np.random.default_rng(40 + g)
        rest = _comb(b, v[i], n[i], long * WILD['long'] * (0.50 + 0.85 * r.random(len(i))), lift, 11 + g, back=0.5 * WILD['back'])
        _layer(k, b, 'hair%d' % g, rest, wide, per, 60 + 7 * g, dark, shine, (260, 16), 0.035, head, middle)
        if g < 2:  # das innere Nackenhaar bleibt am Hals, auch wenn der Rest hochfliegt: sonst klafft eine Luecke zur Schulter
            nape = (v[i][:, 2] < R['ear'][2] + 0.07) & (v[i][:, 0] < middle[0] + 0.03)
            slack = np.where(nape, 0.03, 9.0)[:, None] * np.ones(rest.shape[1])
            R['hair%d' % g].limit = lambda p, to, s=slack: np.concatenate([p[..., :2], np.minimum(p[..., 2], to[..., 2] + s)[..., None]], -1)
    # Vorhang: vom vorderen Haaransatz ueber Stirn, Augen und Wangen, mit Luecken
    front = np.nonzero((v[:, 0] > np.percentile(v[:, 0], 80)) & (np.abs(v[:, 1]) < 0.085))[0]
    i = front[pick(v[front], 15, 0.013, 23)]
    r = np.random.default_rng(29)
    rest = _comb(b, v[i], n[i], 0.11 + 0.12 * r.random(len(i)), 0.004, 31, curtain=True)
    _layer(k, b, 'vorhang', rest, 0.011, 3, 90, 0.0, shine, (340, 110), 0.02, head, middle, reach=0.075)
    _beard(k, b, middle)


def _beard(k, b, middle):
    line = k.lines['haar']
    # kurz und dicht am Kiefer
    idx = np.nonzero(R['beard'])[0]
    i = idx[pick(b.v[idx], 150, 0.0095, 3)]
    p, q = b.v[i], b.n[i]
    r = np.random.default_rng(9)
    low = np.clip((R['lips'][2] + 0.01 - p[:, 2]) / 0.05, 0, 1)
    front = np.clip((p[:, 0] - R['ear'][0]) / 0.09, 0, 1)
    ln = 0.020 + 0.050 * low * front + 0.010 * r.random(len(i))
    d = unit(q * 0.45 + np.stack([0.15 * front, -np.sign(p[:, 1]) * 0.12 * low, -np.ones(len(i))], 1))
    t = np.linspace(0, 1, 6)[None, :, None]
    rest = p[:, None] - q[:, None] * 0.003 + d[:, None] * ln[:, None, None] * t + q[:, None] * 0.006 * np.sin(t * math.pi)
    move = b.with_joint('head', rest)
    away = b.with_joint('head', np.broadcast_to(middle, rest.shape))
    s = Strands(k, 'bart', 'hair', move, 0.0085 + 0.003 * r.random(len(i)), sides=8, flat=0.45, tip=0.12, outward=lambda: move() - away(),
                tone=lock_tone(rest, 1, 8, 71, 0.2))
    s.ob.pass_index = line
    # lang vom Kinn bis zum Brustansatz, in vier Buendeln spitz zulaufend
    chin = idx[(b.v[idx, 2] < R['lips'][2] - 0.012) & (b.v[idx, 0] > R['lips'][0] - 0.055)]
    i = chin[pick(b.v[chin], 30, 0.010, 13)]
    p, q = b.v[i], b.n[i]
    r = np.random.default_rng(15)
    tips = np.array([[0.205, -0.022, 1.545], [0.215, -0.006, 1.500], [0.212, 0.012, 1.515], [0.200, 0.026, 1.555]])
    goal = tips[np.abs(p[:, 1:2] - tips[None, :, 1]).argmin(1)] + (r.random((len(i), 3)) - 0.5) * [0.012, 0.010, 0.040]
    t = np.linspace(0, 1, 9)[None, :, None]
    mid = p + q * 0.030 + [0.012, 0, -0.045]
    rest = (1 - t) ** 2 * p[:, None] + 2 * t * (1 - t) * mid[:, None] + t ** 2 * goal[:, None]
    rest[..., 1] += 0.006 * np.sin(t[..., 0] * 9 + r.random((len(i), 1)) * 6) * t[..., 0]
    _layer(k, b, 'langbart', rest, 0.010, 2, 110, 0.12, None, (300, 60), 0.03, lambda: _chest(k, b), middle, flat=0.5)


def _chest(k, b):
    c, u = mat4(k.joints['chest'].matrix_world), b.head_of('chest')
    at = lambda p: c[:3, :3] @ (np.array(p) - u) + c[:3, 3]
    return [(at([0.060, -0.07, 1.43]), at([0.060, 0.07, 1.43]), 0.130, 0.130)]


def _off_face(k, p, goal, slack, reach=None):
    """Haar schwingt frei nach hinten und zur Seite, aber kaum ueber das Gesicht nach vorn; reach = groesster Ausschlag der Spitze."""
    if reach:
        off = p - goal
        size = np.linalg.norm(off, axis=2, keepdims=True) + 1e-9
        p = goal + off * np.minimum(1, reach * np.linspace(0, 1, p.shape[1])[None, :, None] / size)
    front = mat4(k.joints['head'].matrix_world)[:3, 0]
    t = np.linspace(0, 1, p.shape[1])[None, :]
    over = np.maximum((p - goal) @ front - slack * t, 0)
    return p - over[..., None] * front


def _head(k, b):
    h, c = mat4(k.joints['head'].matrix_world), mat4(k.joints['chest'].matrix_world)
    o, u = b.head_of('head'), b.head_of('chest')
    at = lambda m, base, p: m[:3, :3] @ (np.array(p) - base) + m[:3, 3]
    skull = b.v[b.part['scalp']].mean(0)
    return [(at(h, o, skull + [-0.004, 0, 0.0]), at(h, o, skull + [0.004, 0, 0.0]), 0.088, 0.088),
            (at(c, u, [-0.045, 0.16, 1.475]), at(c, u, [-0.045, -0.16, 1.475]), 0.085, 0.085),
            (at(c, u, [-0.05, 0, 1.40]), at(c, u, [-0.04, 0, 1.60]), 0.12, 0.07)]


# --- Posen ------------------------------------------------------------------------------------------
# flip = ganze Figur um pivot (x, z) nach vorn gedreht; loose = Stab dreht nicht mit


IDLE = P(spin=-24, look=18, fr=(-0.05, -0.19, 0, 0, 26), fl=(0.04, 0.18, 0, 0, 24), staff=(0.40, 0.94, -90, 0.02, None, 0.09))
BREATH = {**IDLE, 'z': -0.027, 'waist': 2.5, 'chest': -1.5, 'neck': 1.5, 'ar': (-8.0, 27.0, 21.0, 0.0), 'staff': (0.405, 0.93, -90.5, 0.02, None, 0.09)}
GUARD = P(x=-0.03, z=-0.095, waist=5, chest=5, twist=-28, look=8, head=-6, fr=(-0.32, -0.16, 0, 8, 38), fl=(0.28, 0.13, 0, 0, 8),
          staff=(-0.10, 1.27, -9, -0.30, -0.18, 0.26))
COIL = P(x=-0.09, z=-0.090, waist=1, chest=0, twist=-30, look=6, head=-4, fr=(-0.34, -0.17, 0, 0, 40), fl=(0.29, 0.13, 0, 0, 8),
         staff=(-0.33, 1.47, -3, -0.30, -0.07, 0.06), er=(-0.5, -0.5, -0.8), el=(0.3, -0.2, -0.9))
HIT = P(x=0.21, z=-0.100, tilt=4, waist=2, chest=1, twist=14, look=4, head=-7, fr=(-0.36, -0.16, 0, 34, 28), fl=(0.44, 0.12, 0, 0, 6),
        staff=(0.80, 1.41, 0, -0.24, -0.105, 0.05))
PUSH = {**HIT, 'x': 0.23, 'twist': 17.0, 'staff': (0.82, 1.41, 1, -0.24, -0.105, 0.05)}
# Spielzeit: Anlauf 0,07 s (Bild 0-2), Treffer 0,10 s (3-5), Erholung 0,20 s (6-11)
READY = {**COIL, 'x': -0.05, 'twist': -22.0, 'staff': (-0.27, 1.46, -4, -0.30, -0.07, 0.06)}
ATTACK = [(0.0, READY), (0.023, COIL), (0.047, {**sample([(0, COIL), (1, HIT)], 0.45), 'z': -0.105}), (0.070, HIT), (0.105, PUSH), (0.150, HIT),
          (0.370, GUARD)]
_loop = [i * 1.6 / 12 for i in range(12)]  # 1,6 s = zwei Schwingungen von Haar und Stoff
_idle = steps([(0.0, IDLE), (0.75, BREATH)], _loop, 1.6)
_idle[0]['settle'] = 1.6 / 12
_idle[0]['warm'] = [{**_idle[0], 'reset': True, 'settle': 0.8}] + _idle[1:] + [dict(_idle[0])] + _idle[1:]
_hit = steps(ATTACK, [0.0, 0.023, 0.047, 0.070, 0.103, 0.137, 0.170, 0.203, 0.237, 0.270, 0.303, 0.337])
_hit[0]['warm'] = [{**READY, 'reset': True, 'settle': 0.6}]
_open = ('weste', 'schulter_l', 'schulter_r', 'hair0', 'hair1', 'hair2', 'hair3')
_bare = P(ar=(0, 20, 28, 0), al=(0, 20, 28, 0))


# --- Lauf und Kombo ---------------------------------------------------------------------------------

# Fuss im Lauf je Anteil des Schritts: (Anteil, x, Hoehe, Ferse)
STRIDE = np.array([(0.0, 0.34, 0.0, -14), (0.07, 0.20, 0.0, 0), (0.18, -0.16, 0.0, 12), (0.30, -0.46, 0.02, 48), (0.42, -0.62, 0.26, 92), (0.56, -0.24, 0.42, 88),
                   (0.70, 0.22, 0.34, 40), (0.84, 0.50, 0.17, 2), (0.93, 0.46, 0.06, -14), (1.0, 0.34, 0.0, -14)])


def _run(u):
    foot = lambda v, y: (float(np.interp(v % 1, STRIDE[:, 0], STRIDE[:, 1])), y, float(np.interp(v % 1, STRIDE[:, 0], STRIDE[:, 2])),
                         float(np.interp(v % 1, STRIDE[:, 0], STRIDE[:, 3])), 4.0)
    a, c = 2 * math.pi * u, math.cos(4 * math.pi * (u - 0.13))
    swing = math.cos(a)  # 1 = rechter Fuss vorn
    return P(x=0.06, z=-0.115 - 0.035 * c, tilt=19, waist=9, chest=6, spin=18, twist=-13 * swing, look=4, head=-25, gust=0.26, reset=False,
             fr=foot(u, -0.10), fl=foot(u + 0.5, 0.10), al=(8 + 52 * swing, 84, 12, 0.0),
             staff=(0.44 - 0.05 * swing, 1.10 - 0.035 * c, -15 + 2.5 * math.sin(a), -0.34, 0.0, None), er=(-0.5, -0.4, -0.8))


RUN = [{**_run(i / 16), 'settle': 0.6 / 16} for i in range(16)]
RUN[0]['warm'] = [{**RUN[0], 'reset': True, 'settle': 0.3}] + RUN[1:] + [dict(RUN[0])] + RUN[1:]

# Wenden: gebremst, schaut noch zurueck, dreht sich in den Lauf
_brake = P(x=-0.10, z=-0.17, tilt=-6, waist=6, spin=-62, look=30, fr=(-0.10, -0.24, 0, 18, 30), fl=(0.02, 0.32, 0, 0, 30), gust=-0.10, al=(-10, 60, 34, 0),
           staff=(0.20, 1.05, -58, -0.36, 0.0, None), er=(-0.5, -0.4, -0.8))
TURN = strike([(0.0, _brake), (0.167, {**RUN[15], 'warm': (), 'reset': False})], 4, 1, 0.042, 0.125)
# Aufkommen: tief in die Knie, eine Hand frei, dann in den Stand
_low = P(IDLE, x=-0.02, z=-0.34, tilt=14, waist=20, chest=10, head=-22, fr=(-0.16, -0.26, 0, 26, 32), fl=(0.18, 0.24, 0, 0, 26), ar=(-24, 50, 46, 0),
         staff=(0.44, 0.74, -72, 0.0, None, 0.10))
LAND = strike([(0.0, _low), (0.045, {**_low, 'z': -0.38}), (0.145, IDLE)], 4, 1, 0.042, 0.125)

# Zweiter Schlag: aus dem Stoss ueber die Schulter gezogen und schraeg nach vorn unten gehauen (rechte Hand fuehrt)
CHOP_A = P(x=0.02, z=-0.10, waist=0, chest=-3, twist=-24, look=6, head=-4, fr=(-0.34, -0.16, 0, 0, 36), fl=(0.32, 0.13, 0, 0, 8),
           staff=(-0.06, 1.56, -102, -0.28, 0.08, -0.12), er=(-0.6, -0.5, -0.3), el=(0.4, 0.2, -0.8))
CHOP_B = {**CHOP_A, 'x': -0.03, 'twist': -34.0, 'staff': (-0.13, 1.60, -122, -0.28, 0.08, -0.12)}
CHOP_HIT = P(x=0.17, z=-0.13, tilt=5, waist=6, chest=4, twist=14, look=2, head=-10, fr=(-0.38, -0.16, 0, 30, 28), fl=(0.42, 0.13, 0, 0, 6),
             staff=(0.62, 1.33, -8, -0.26, 0.05, -0.13), er=(-0.3, -0.5, -0.8), el=(-0.1, 0.4, -0.9))
CHOP_END = {**CHOP_HIT, 'x': 0.19, 'waist': 11.0, 'twist': 24.0, 'staff': (0.60, 1.14, 17, -0.27, 0.05, -0.13)}
_chop = strike([(0.0, CHOP_A), (0.03, CHOP_B), (0.07, CHOP_HIT), (0.15, CHOP_END), (0.22, CHOP_END), (0.42, GUARD)], 12, 3, 0.07, 0.32)

# Dritter Schlag: weit ueber den Kopf, auf die Zehen, dann mit dem ganzen Koerper nach unten
SLAM_A = P(x=0.0, z=-0.06, waist=-4, chest=-6, twist=-16, look=6, head=4, fr=(-0.30, -0.17, 0, 6, 36), fl=(0.28, 0.14, 0, 0, 10),
           staff=(-0.02, 1.74, -120, -0.16, 0.10, -0.12), er=(-0.3, -0.8, 0.2), el=(0.6, 0.6, 0.2))
SLAM_TOP = {**SLAM_A, 'x': -0.06, 'z': -0.02, 'waist': -9.0, 'chest': -10.0, 'twist': -20.0, 'fr': (-0.28, -0.17, 0, 16, 36), 'fl': (0.24, 0.14, 0.05, 14, 10),
            'staff': (-0.12, 1.93, -172, -0.12, 0.10, -0.12)}
SLAM_HIT = P(x=0.20, z=-0.24, tilt=14, waist=18, chest=12, twist=12, look=0, head=-24, fr=(-0.40, -0.17, 0, 40, 28), fl=(0.50, 0.14, 0, 0, 6),
             staff=(0.60, 0.94, 27, -0.24, 0.06, -0.14), er=(-0.5, -0.6, -0.4), el=(-0.1, 0.8, -0.5))
SLAM_DOWN = {**SLAM_HIT, 'z': -0.31, 'waist': 24.0, 'x': 0.22, 'staff': (0.56, 0.80, 33, -0.24, 0.06, -0.14)}
_slam = strike([(0.0, SLAM_A), (0.075, SLAM_TOP), (0.12, SLAM_HIT), (0.155, SLAM_DOWN), (0.27, SLAM_DOWN), (0.50, GUARD)], 16, 5, 0.12, 0.34)


def _whirl(turn, **kw):
    """Einmal um sich selbst: der Stab kreist auf einer geneigten Ebene um den Koerper (vorn unten, hinten oben)."""
    h = math.radians(-38 - turn)
    reach = 0.44
    return P(x=0.02, z=-0.14, waist=4, chest=3, spin=-turn, twist=8, fr=(-0.10, -0.20, 0.0, 14, 20), fl=(0.14, 0.18, 0.0, 10, 14), gust=0.0, head=-5,
             staff=(0.02 + reach * math.cos(h), 1.27, 38 + turn, reach * math.sin(h), 0.07, -0.12), **kw)


# holt hinten aus; im Treffer-Bild (3, die Trefferpause haelt es) zeigt der Stab nach vorn, danach eine ganze Drehung
_spin = [{**_whirl(a), 'settle': t, 'reset': False} for a, t in zip((-190, -130, -75, -28, 22, 76, 130, 184, 234, 276), [0.017] * 3 + [0.034] * 7)]
_spin[0]['warm'] = [{**_spin[0], 'reset': True, 'settle': 0.5}]

# Abschluss des Wirbels: setzt dort an, wo der Wirbel steht, dreht sich noch einmal schneller und endet im weiten Hieb
SWEEP_HIT = P(x=0.24, z=-0.17, tilt=6, waist=6, chest=3, twist=20, look=0, head=-10, fr=(-0.40, -0.18, 0, 36, 28), fl=(0.50, 0.14, 0, 0, 4),
              staff=(0.78, 1.33, 0, -0.24, 0.0, -0.15), er=(-0.3, -0.5, -0.8), el=(-0.1, 0.4, -0.9))
SWEEP_END = {**SWEEP_HIT, 'x': 0.27, 'twist': 30.0, 'staff': (0.76, 1.26, 12, -0.20, 0.0, -0.15)}
_sweep = strike([(0.0, SWEEP_HIT), (0.19, SWEEP_END), (0.28, SWEEP_END), (0.56, GUARD)], 12, 4, 0.10, 0.42)
_sweep[:4] = [{**_whirl(a), 'settle': 0.025, 'reset': False} for a in (300, 385, 475, 585)]
_sweep[4] = {**SWEEP_HIT, 'settle': 0.025, 'reset': False}
_sweep[0]['warm'] = [{**_whirl(270), 'reset': True, 'settle': 0.5}]

# Aufwaertsschlag: tief geduckt, Stabkopf am Boden, dann mit dem ganzen Koerper nach oben gerissen
LIFT_A = P(x=0.02, z=-0.33, tilt=12, waist=18, chest=10, twist=8, look=0, head=-22, fr=(-0.32, -0.18, 0, 22, 30), fl=(0.34, 0.15, 0, 0, 10),
           staff=(0.40, 0.86, 38, -0.26, 0.06, -0.14), er=(-0.5, -0.6, -0.4), el=(-0.1, 0.8, -0.5))
LIFT_HIT = P(x=0.08, z=-0.05, waist=-4, chest=-6, twist=6, look=2, head=6, fr=(-0.24, -0.16, 0, 26, 28), fl=(0.24, 0.14, 0, 8, 8),
             staff=(0.44, 1.60, -48, -0.24, 0.06, -0.14), er=(-0.3, -0.7, -0.6), el=(0.2, 0.6, -0.6))
LIFT_TOP = {**LIFT_HIT, 'x': 0.06, 'z': -0.01, 'waist': -8.0, 'chest': -9.0, 'fr': (-0.17, -0.15, 0, 32, 28), 'fl': (0.15, 0.14, 0, 28, 8),
            'staff': (0.18, 1.88, -86, -0.24, 0.06, -0.14)}
_lift = strike([(0.0, LIFT_A), (0.035, {**LIFT_A, 'z': -0.36}), (0.10, LIFT_HIT), (0.16, LIFT_TOP), (0.30, LIFT_TOP), (0.52, GUARD)], 12, 4, 0.10, 0.40)

# --- Luft, Ausweichen, Abwehr -----------------------------------------------------------------------

# Sprung, Scheitel und Fall sind ein Ablauf; der Stab bleibt wie im Stand in der linken Hand
LEAP = P(x=0.02, z=0.0, tilt=4, waist=0, chest=-6, spin=2, look=8, head=8, fr=(-0.24, -0.13, 0.10, 52, 14), fl=(0.16, 0.13, 0.20, 24, 8), ar=(52, 62, 26, 0),
         staff=(0.44, 1.24, -66, 0.02, None, 0.09), lift=-0.16)
RISE = P(LEAP, tilt=2, chest=-3, head=2, fr=(-0.30, -0.13, 0.20, 66, 14), fl=(0.24, 0.13, 0.42, 14, 8), ar=(24, 48, 34, 0), lift=-0.10)
APEX = P(LEAP, tilt=6, waist=8, chest=2, head=-10, fr=(-0.16, -0.14, 0.34, 48, 16), fl=(0.24, 0.14, 0.50, 22, 10), ar=(-14, 40, 52, 0),
         staff=(0.48, 1.22, -60, 0.02, None, 0.09), lift=0.02)
DROP = P(LEAP, tilt=2, waist=4, chest=0, head=-14, fr=(-0.22, -0.15, 0.16, 34, 18), fl=(0.18, 0.15, 0.30, 12, 12), ar=(-22, 34, 74, 0),
         staff=(0.50, 1.28, -58, 0.02, None, 0.09), lift=0.09, gust=0.05)
DROP_B = {**DROP, 'fr': (-0.20, -0.15, 0.18, 30, 18), 'fl': (0.20, 0.15, 0.27, 16, 12), 'ar': (-16.0, 40.0, 68.0, 0.0), 'staff': (0.50, 1.27, -57, 0.02, None, 0.09)}
_air = steps([(0.0, LEAP), (0.22, RISE), (0.58, APEX), (0.70, APEX), (0.82, DROP)], [i * 0.058 for i in range(10)] + [0.58, 0.62, 0.66])
JUMP, TOP = _air[:10], _air[10:]
JUMP[0]['warm'] = [{**_low, 'reset': True, 'settle': 0.3}]
TOP[0]['warm'] = [{**q, 'reset': n == 0} for n, q in enumerate([RISE] + JUMP[4:])]
FALL = steps([(0.0, DROP), (0.25, DROP_B)], [i * 0.5 / 8 for i in range(8)], 0.5)
FALL[0]['settle'] = 0.5 / 8
FALL[0]['warm'] = [{**DROP, 'reset': True, 'settle': 0.6}] + FALL[1:] + [dict(FALL[0])] + FALL[1:]

# Luftkombo: Stoss nach vorn, Hieb von oben, Salto mit Donnerschlag
STAB_A = P(x=-0.05, z=0.0, tilt=-4, waist=0, chest=-4, twist=-32, look=6, head=-2, spin=6, fr=(-0.10, -0.13, 0.26, 40, 20), fl=(0.24, 0.13, 0.48, 14, 8),
           staff=(-0.30, 1.46, -12, -0.30, -0.07, 0.06), er=(-0.5, -0.5, -0.8), el=(0.3, -0.2, -0.9), lift=0.08)
STAB_HIT = P(x=0.10, z=0.0, tilt=24, waist=5, chest=0, twist=14, look=2, head=-24, fr=(-0.66, -0.13, 0.30, 78, 10), fl=(-0.08, 0.13, 0.36, 60, 8),
             staff=(0.80, 1.24, 5, -0.24, -0.105, 0.05), gust=0.2, lift=0.08)
STAB_END = {**STAB_HIT, 'waist': 10.0, 'fl': (0.02, 0.13, 0.34, 40, 8), 'staff': (0.62, 1.12, 22, -0.26, 0.05, -0.13), 'gust': 0.05}
_stab = strike([(0.0, STAB_A), (0.03, STAB_A), (0.06, STAB_HIT), (0.12, STAB_HIT), (0.20, STAB_END), (0.42, {**APEX, 'staff': (0.40, 1.12, 10, -0.26, 0.05, -0.13)})], 10, 3, 0.06, 0.26)

CLEAVE_A = P(SLAM_TOP, x=-0.02, z=0.0, fr=(-0.22, -0.14, 0.20, 50, 18), fl=(0.24, 0.14, 0.46, 20, 10), staff=(-0.10, 1.92, -164, -0.12, 0.10, -0.12), lift=0.08)
CLEAVE_HIT = P(x=0.10, z=0.0, tilt=20, waist=16, chest=10, twist=12, look=0, head=-26, fr=(-0.44, -0.14, 0.32, 74, 14), fl=(0.10, 0.14, 0.50, 34, 8),
               staff=(0.66, 1.12, 30, -0.24, 0.06, -0.14), er=(-0.5, -0.6, -0.4), el=(-0.1, 0.8, -0.5), lift=0.10)
CLEAVE_END = {**CLEAVE_HIT, 'waist': 26.0, 'chest': 14.0, 'staff': (0.44, 0.92, 58, -0.26, 0.06, -0.14)}
_cleave = strike([(0.0, CLEAVE_A), (0.035, CLEAVE_A), (0.07, CLEAVE_HIT), (0.12, CLEAVE_END), (0.22, CLEAVE_END), (0.46, {**APEX, 'staff': (0.40, 1.04, 30, -0.26, 0.05, -0.13)})],
                  10, 3, 0.07, 0.32)

THUNDER_HIT = {**CLEAVE_HIT, 'x': 0.12, 'tilt': 26.0, 'fr': (-0.30, -0.14, 0.40, 70, 14), 'fl': (0.20, 0.14, 0.44, 24, 8), 'staff': (0.64, 1.02, 40, -0.26, 0.06, -0.14)}
_ball = {**CLEAVE_A, 'waist': 14.0, 'chest': 10.0, 'head': -4.0, 'fr': (0.02, -0.14, 0.48, 30, 14), 'fl': (0.20, 0.14, 0.54, 20, 10)}
_thunder = strike([(0.0, _ball), (0.08, THUNDER_HIT), (0.20, {**THUNDER_HIT, 'staff': (0.50, 0.90, 58, -0.28, 0.06, -0.14)}), (0.30, THUNDER_HIT),
                    (0.50, {**APEX, 'staff': (0.40, 1.04, 30, -0.26, 0.05, -0.13)})], 12, 4, 0.08, 0.36)
for _q, _f in zip(_thunder, (-262, -196, -126, -58, 0)):  # Salto vorwaerts in den Schlag hinein
    _q['flip'] = float(_f)

# Sturz: Stab senkrecht nach unten gerammt, Haar und Rock wehen nach oben
PLUNGE_A = P(x=0.0, z=0.0, tilt=-4, waist=-4, chest=-6, spin=8, look=6, head=-8, fr=(-0.14, -0.13, 0.30, 52, 14), fl=(0.18, 0.13, 0.46, 24, 8),
             staff=(0.32, 1.50, 86, -0.26, -0.08, -0.30), er=(-0.3, -0.9, -0.2), el=(0.4, 0.8, -0.2), lift=0.1)
PLUNGE = P(x=-0.04, z=0.0, tilt=12, waist=12, chest=8, spin=12, look=4, head=-22, fr=(-0.34, -0.13, 0.30, 74, 12), fl=(-0.06, 0.13, 0.46, 50, 8),
           staff=(0.34, 1.16, 90, -0.24, -0.08, -0.30), er=(-0.4, -0.8, -0.4), el=(0.0, 0.8, -0.5), lift=0.24, gust=0.14)
_plunge = strike([(0.0, PLUNGE_A), (0.05, PLUNGE_A), (0.08, PLUNGE), (0.68, {**PLUNGE, 'fr': (-0.32, -0.13, 0.32, 70, 12)})], 12, 4, 0.08, 0.6)

# Rolle: Hechtsprung in die Kugel und in den Lauf hinaus; der Stab bleibt waagerecht vor der Figur
BALL = P(x=-0.10, z=-0.56, tilt=40, waist=36, chest=28, neck=20, head=16, spin=30, pivot=(0.08, 0.46), fr=(0.04, -0.11, 0.05, 10, 6), fl=(0.10, 0.11, 0.05, 10, 6),
         al=(48, 120, 4, 0), staff=(0.16, 0.56, -4, -0.44, 0.0, None), er=(-0.6, -0.5, -0.4), loose=1.0, gust=0.1)
DIVE = P(BALL, x=0.04, z=-0.34, tilt=48, waist=16, chest=8, neck=0, head=-16, fr=(-0.50, -0.12, 0.03, 58, 8), fl=(0.20, 0.13, 0.02, 0, 8), al=(96, 20, 10, 0),
         staff=(0.40, 0.72, 2, -0.40, 0.0, None))
OUT = P(x=0.02, z=-0.30, tilt=26, waist=16, chest=8, head=-28, spin=20, fr=(-0.42, -0.13, 0.02, 48, 10), fl=(0.30, 0.13, 0.0, 0, 8), al=(20, 80, 14, 0),
        staff=(0.40, 0.90, -8, -0.36, 0.0, None), er=(-0.5, -0.4, -0.8), pivot=(0.08, 0.46), loose=1.0, gust=0.2)
_turns = (0, 22, 62, 104, 146, 188, 230, 270, 306, 338, 360, 360)
_mix = [DIVE, sample([(0, DIVE), (1, BALL)], 0.6)] + [BALL] * 7 + [sample([(0, BALL), (1, OUT)], 0.35), sample([(0, BALL), (1, OUT)], 0.8), OUT]
ROLL = [{**q, 'flip': float(f), 'rise': r, 'settle': 0.0233, 'reset': False}
        for q, f, r in zip(_mix, _turns, (0.0, 0.10, 0.15, 0.15, 0.13, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0))]
ROLL[0]['warm'] = [{**DIVE, 'reset': True, 'settle': 0.3}]

# Dash: gestreckter Satz nach vorn; aufladen: tief geduckt, Stab hinten
RUSH = P(x=0.10, z=-0.20, tilt=30, waist=8, chest=2, twist=10, spin=14, head=-34, fr=(-0.66, -0.13, 0.12, 74, 10), fl=(0.40, 0.13, 0.05, -8, 6),
         staff=(0.80, 1.10, 0, -0.24, -0.105, 0.05), gust=0.8)
_rush = strike([(0.0, {**RUSH, 'staff': (0.72, 1.14, -4, -0.24, -0.105, 0.05)}), (0.06, RUSH), (0.18, {**RUSH, 'fl': (0.46, 0.13, 0.0, 0, 6), 'fr': (-0.60, -0.13, 0.06, 66, 10)})],
                6, 1, 0.03, 0.15)
_rush[0]['warm'] = [{**RUSH, 'reset': True, 'settle': 0.4}]
LOAD = P(x=-0.12, z=-0.30, tilt=18, waist=14, chest=6, twist=-30, spin=4, look=8, head=-20, fr=(-0.44, -0.16, 0, 16, 34), fl=(0.30, 0.15, 0, 0, 8),
         staff=(-0.26, 1.10, -4, -0.32, -0.07, 0.06), er=(-0.5, -0.5, -0.8), el=(0.3, -0.2, -0.9))
_load = steps([(0.0, GUARD), (0.18, LOAD), (0.36, {**LOAD, 'z': -0.32})], [0.05 * (i + 1) for i in range(6)])
_load[0]['warm'] = [{**GUARD, 'reset': True, 'settle': 0.6}]

# Luft-Ausweicher: flacher Hechtsprung
GLIDE = P(x=0.0, z=0.0, tilt=8, waist=2, chest=-4, head=-30, spin=22, flip=62.0, pivot=(0.02, 0.86), loose=1.0, fr=(-0.10, -0.11, 0.03, 40, 8), fl=(0.02, 0.11, 0.12, 40, 8),
          staff=(0.94, 0.96, 4, -0.26, -0.105, 0.05), gust=0.5)
SPRING = P(GLIDE, flip=14.0, waist=16, chest=8, fr=(-0.10, -0.12, 0.40, 40, 10), fl=(0.16, 0.12, 0.46, 20, 8), staff=(0.50, 1.10, 6, -0.30, -0.105, 0.05))
_glide = strike([(0.0, SPRING), (0.05, GLIDE), (0.13, {**GLIDE, 'flip': 58.0}), (0.22, {**SPRING, 'flip': 8.0, 'gust': 0.1})], 10, 2, 0.044, 0.176)

# Block, Parade, Stein
SHIELD = P(x=-0.04, z=-0.12, tilt=4, waist=7, chest=5, twist=-8, spin=6, look=2, head=-6, fr=(-0.32, -0.17, 0, 8, 34), fl=(0.28, 0.15, 0, 0, 8),
           staff=(0.44, 1.24, -80, -0.20, 0.14, -0.14), er=(-0.4, -0.7, -0.6), el=(0.0, 0.8, -0.7))
_shield = steps([(0.0, {**SHIELD, 'z': -0.06, 'staff': (0.38, 1.18, -62, -0.22, 0.14, -0.14)}), (0.06, {**SHIELD, 'z': -0.14, 'staff': (0.47, 1.25, -84, -0.20, 0.14, -0.14)}),
                  (0.12, SHIELD)], [0.025 * i for i in range(6)])
_shield[0]['warm'] = [{**GUARD, 'reset': True, 'settle': 0.6}]
DEFLECT = P(SHIELD, x=0.08, z=-0.13, tilt=6, twist=16, head=-10, fr=(-0.38, -0.17, 0, 28, 30), fl=(0.38, 0.14, 0, 0, 6), staff=(0.62, 1.42, -48, -0.22, 0.10, -0.12))
_deflect = steps([(0.0, DEFLECT), (0.06, {**DEFLECT, 'x': 0.11, 'twist': 24.0, 'staff': (0.66, 1.46, -22, -0.22, 0.10, -0.12)}), (0.14, {**DEFLECT, 'staff': (0.60, 1.40, -34, -0.22, 0.10, -0.12)}),
                   (0.33, SHIELD)], [0.042 * i for i in range(8)])
_deflect[0]['warm'] = [{**SHIELD, 'reset': True, 'settle': 0.6}, {**DEFLECT, 'reset': False, 'settle': 0.03}]
KNEEL = P(x=-0.02, z=-0.47, waist=8, chest=6, spin=-10, look=6, head=16, fr=(-0.34, -0.17, 0.02, 62, 24), fl=(0.24, 0.17, 0, 0, 14),
          staff=(0.10, 1.52, 0, -0.16, -0.26, 0.24), er=(-0.3, -0.7, -0.5), el=(0.3, 0.7, -0.5))
_kneel = steps([(0.0, SHIELD), (0.18, KNEEL), (0.40, KNEEL)], [0.04, 0.08, 0.12, 0.16, 0.20, 0.26])
_kneel[0]['warm'] = [{**SHIELD, 'reset': True, 'settle': 0.6}]

# Wand: schaut zur Wand (im Blatt nach links), rechter Fuss und rechte Hand bremsen
CLING = P(x=0.0, z=-0.04, tilt=-4, waist=4, chest=0, spin=212, look=-10, head=-4, fr=(0.36, -0.13, 0.50, -58, 10), fl=(0.10, 0.13, 0.06, 26, 14), ar=(78, 24, 6, 0),
          staff=(0.20, 1.06, -72, -0.24, None, 0.0), el=(-0.6, 0.6, -0.5), lift=0.16)
_cling = steps([(0.0, CLING), (0.25, {**CLING, 'z': -0.05, 'fl': (0.08, 0.13, 0.08, 30, 14), 'staff': (0.20, 1.05, -70, -0.24, None, 0.0)})], [i * 0.5 / 6 for i in range(6)], 0.5)
_cling[0]['settle'] = 0.5 / 6
_cling[0]['warm'] = [{**CLING, 'reset': True, 'settle': 0.6}] + _cling[1:] + [dict(_cling[0])] + _cling[1:]

PACKAGES = {'idle': _idle, 'attack': _hit, 'walk': RUN, 'turn': TURN, 'land': LAND, 'attack2': _chop, 'finisher': _slam, 'combo_wirbel': _spin,
            'combo_wirbel_end': _sweep, 'launcher': _lift,
            'jump': JUMP, 'apex': TOP, 'fall': FALL, 'air_attack1': _stab, 'air_attack2': _cleave, 'air_attack3': _thunder, 'air_down': _plunge,
            'roll': ROLL, 'dash': _rush, 'dash_charge': _load, 'air_dodge': _glide, 'block': _shield, 'parry': _deflect, 'stone': _kneel, 'wall_slide': _cling}


# --- Treffer, Boden, Wurf, Faehigkeiten -------------------------------------------------------------

# Getroffen: Oberkoerper reisst nach hinten, dann faengt er sich
HURT = P(x=-0.12, z=-0.10, tilt=-10, waist=-10, chest=-8, twist=-18, spin=-4, look=-6, head=20, fr=(-0.34, -0.17, 0, 0, 34), fl=(0.24, 0.15, 0.03, -10, 12), ar=(34, 52, 46, 0),
         staff=(0.30, 1.16, -104, 0.04, None, 0.09), gust=-0.35)
HURT_B = {**HURT, 'x': -0.16, 'z': -0.16, 'waist': 10.0, 'chest': 8.0, 'head': -4.0, 'ar': (4.0, 70.0, 30.0, 0.0), 'staff': (0.32, 1.06, -98, 0.04, None, 0.09), 'gust': 0.0}
_hurt = steps([(0.0, HURT), (0.05, {**HURT, 'x': -0.15}), (0.16, HURT_B), (0.32, {**GUARD, 'staff': (0.36, 1.02, -92, 0.04, None, 0.09)})], [0.05 * i for i in range(7)])
_hurt[0]['warm'] = [{**IDLE, 'reset': True, 'settle': 0.6}, {**HURT, 'reset': False, 'settle': 0.04}]

# Zusammenbruch: auf die Knie, der Stab kippt weg, dann nach vorn auf den Boden
KNEES = P(x=-0.10, z=-0.46, tilt=6, waist=14, chest=12, spin=4, head=24, fr=(-0.42, -0.15, 0.04, 78, 14), fl=(-0.34, 0.15, 0.04, 78, 14), ar=(-4, 26, 20, 0), al=(0, 30, 20, 0),
          staff=(0.62, 0.62, -52, -0.30, None, None), loose=1.0, pivot=(0.0, 0.50))
LYING = P(x=0.0, rise=0.13, z=-0.015, tilt=0, waist=-2, chest=-3, spin=14, neck=0, head=-14, look=34, flip=88.0, pivot=(-0.40, 0.55), loose=1.0, fr=(-0.02, -0.14, 0.0, 34, 22), fl=(0.06, 0.13, 0.0, 30, 26),
          ar=(-6, 18, 12, 0), al=(128, 40, 30, 0), staff=(0.40, 0.10, -1, -0.46, None, None))
TIP = P(KNEES, x=0.0, rise=0.17, z=-0.34, tilt=20, waist=12, chest=8, flip=36.0, pivot=(-0.30, 0.20), ar=(70, 40, 24, 0), al=(74, 40, 24, 0), staff=(0.56, 0.24, -18, -0.42, None, None))
STAGGER = {**HURT_B, 'staff': (0.44, 0.94, -78, -0.20, None, None)}
_fall_down = steps([(0.0, STAGGER), (0.20, KNEES), (0.32, KNEES), (0.44, TIP), (0.58, LYING), (0.72, LYING)], [0.0, 0.08, 0.16, 0.24, 0.32, 0.39, 0.45, 0.51, 0.58, 0.68, 0.82, 1.0])
_fall_down[0]['warm'] = [{**HURT_B, 'reset': True, 'settle': 0.6}]
# Aufstehen: hochdruecken, Stab greifen, daran hochziehen
PUSHUP = P(TIP, z=-0.38, flip=28.0, waist=10, head=-10, ar=(80, 30, 20, 0), al=(80, 30, 20, 0), staff=(0.52, 0.12, -4, -0.42, None, None))
PULL = P(x=0.0, z=-0.44, tilt=14, waist=14, chest=6, spin=-6, head=-14, fr=(-0.38, -0.16, 0.03, 66, 18), fl=(0.26, 0.16, 0, 0, 14), ar=(28, 60, 20, 0), staff=(0.44, 0.96, -86, 0.0, None, 0.10),
         pivot=(0.0, 0.50), loose=1.0)
_rise_up = steps([(0.0, LYING), (0.16, PUSHUP), (0.30, PULL), (0.40, {**PULL, 'z': -0.36}), (0.58, IDLE)], [0.06 * i for i in range(10)])
_rise_up[0]['warm'] = [{**LYING, 'reset': True, 'settle': 0.8}]
# Partner aufhelfen: kniet, eine Hand am Stab, die andere greift hinunter
HELP = P(PULL, x=0.06, z=-0.46, tilt=20, waist=18, chest=10, spin=6, head=-4, ar=(52, 18, 8, 0), staff=(0.16, 0.95, -92, 0.12, None, 0.10), el=(-0.4, 0.8, -0.4))
_help = steps([(0.0, HELP), (0.6, {**HELP, 'z': -0.43, 'waist': 12.0, 'ar': (58.0, 34.0, 8.0, 0.0)})], [i * 1.2 / 8 for i in range(8)], 1.2)
_help[0]['settle'] = 1.2 / 8
_help[0]['warm'] = [{**HELP, 'reset': True, 'settle': 0.8}] + _help[1:]

# Stabwurf: wie ein Speer ueber der Schulter gespannt, ab Bild 3 ist der Stab fort
WIND = P(x=-0.10, z=-0.10, tilt=-6, waist=-3, chest=-6, twist=-34, look=10, head=0, fr=(-0.34, -0.17, 0, 0, 36), fl=(0.30, 0.13, 0.04, -12, 8), al=(78, 16, 8, 0),
         staff=(-0.26, 1.62, -10, -0.30, 0.0, None), er=(-0.7, -0.6, 0.0))
THROWN = P(x=0.20, z=-0.13, tilt=14, waist=10, chest=6, twist=30, look=-4, head=-20, fr=(-0.42, -0.16, 0, 46, 26), fl=(0.46, 0.13, 0, 0, 6), ar=(116, 8, 6, 0), al=(-34, 46, 26, 0), gust=0.2)
_throw = strike([(0.0, WIND), (0.075, WIND), (0.119, {**WIND, 'x': 0.02, 'twist': -10.0, 'staff': (0.04, 1.62, -4, -0.32, 0.0, None)}), (0.12, THROWN), (0.18, {**THROWN, 'twist': 38.0, 'ar': (92.0, 14.0, -6.0, 0.0)}),
                  (0.32, P(GUARD, staff=None, ar=(26, 50, 14, 0), al=(30, 60, 18, 0)))], 10, 3, 0.12, 0.20)

# Machtbruch: Stab mit beiden Haenden vor sich gestemmt, Kraft staut sich (Schleife), beim Loslassen reisst er ihn nach oben
GATHER = P(x=-0.02, z=-0.30, tilt=8, waist=16, chest=10, spin=-6, look=6, head=-6, fr=(-0.30, -0.22, 0, 6, 36), fl=(0.28, 0.22, 0, 0, 26), staff=(0.34, 1.02, -90, -0.16, -0.10, 0.12),
           er=(-0.3, -0.9, -0.4), el=(0.1, 0.9, -0.4), lift=0.08, mane=0.12)
GATHER_B = {**GATHER, 'z': -0.33, 'waist': 19.0, 'head': -9.0, 'staff': (0.34, 0.99, -90, -0.16, -0.10, 0.12), 'mane': 0.26}
BREAK = P(GATHER, x=0.0, z=-0.055, tilt=-3, waist=-9, chest=-9, head=10, fr=(-0.26, -0.22, 0, 12, 34), fl=(0.26, 0.22, 0, 0, 26), staff=(0.24, 1.72, -88, -0.16, -0.10, 0.12), er=(-0.2, -1, 0), el=(0.2, 1, 0), lift=0.14, mane=0.4)
STAMP = P(GATHER, z=-0.38, tilt=12, waist=20, chest=12, head=-18, staff=(0.38, 0.92, -90, -0.18, -0.10, 0.12), mane=0.2)
_t = [0.083 * i for i in range(6)] + [0.5 + 0.6 * i / 8 for i in range(8)]
_break = steps([(0.0, GUARD), (0.20, GATHER), (0.5, GATHER), (0.8, GATHER_B), (1.1, GATHER)], _t)
_break[0]['warm'] = [{**GUARD, 'reset': True, 'settle': 0.6}]
hold_loop(_break, 6, 0.6)
_after = steps([(0.0, BREAK), (0.10, {**BREAK, 'rise': 0.04}), (0.20, BREAK), (0.35, GUARD)], [0.044 * i for i in range(8)])
_after[0]['warm'] = [{**GATHER_B, 'settle': 0.05}, {**BREAK, 'settle': 0.14}]
_break += _after

# Wolkenbruch: schwebt mit dem Stab ueber dem Kopf (Schleife), kippt kopfueber und stuerzt, rammt den Stab in den Boden
HOVER = P(x=0.0, z=0.0, tilt=0, waist=6, chest=-4, spin=0, look=6, head=-8, fr=(-0.14, -0.15, 0.40, 46, 18), fl=(0.18, 0.15, 0.52, 20, 14), staff=(0.06, 1.98, -8, -0.10, -0.22, 0.22),
          er=(-0.2, -0.9, 0.1), el=(0.2, 0.9, 0.1), lift=0.14)
HOVER_B = {**HOVER, 'rise': 0.03, 'fr': (-0.16, -0.15, 0.36, 50, 18), 'staff': (0.06, 1.97, -4, -0.10, -0.22, 0.22)}
SPEAR = P(x=0.0, z=0.0, tilt=0, waist=2, chest=-2, spin=10, head=-6, flip=168.0, pivot=(0.06, 0.98), fr=(-0.10, -0.11, 0.12, 40, 10), fl=(0.10, 0.12, 0.34, 40, 10), staff=(0.16, 1.45, -90, -0.18, 0.25, 0.46),
          er=(0.3, -0.9, 0.0), el=(0.3, 0.9, 0.0), lift=0.2)
_t = [0.05 * i for i in range(3)] + [0.15 + 0.6 * i / 6 for i in range(6)]
_cloud = steps([(0.0, {**APEX, 'staff': (0.30, 1.50, -30, -0.20, -0.10, 0.16)}), (0.13, HOVER), (0.15, HOVER), (0.45, HOVER_B), (0.75, HOVER)], _t)
_cloud[0]['warm'] = [{**APEX, 'reset': True, 'settle': 0.6}]
hold_loop(_cloud, 3, 0.6)
_cloud += [{**q, 'flip': f, 'settle': 0.03, 'reset': False} for q, f in ((HOVER, 40.0), (sample([(0, HOVER), (1, SPEAR)], 0.5), 100.0), (SPEAR, 150.0), (SPEAR, 168.0))]
CRASH = P(STAMP, x=0.04, z=-0.40, tilt=18, waist=22, staff=(0.44, 0.99, 80, -0.24, 0.08, -0.14), er=(-0.4, -0.8, -0.4), el=(0.0, 0.9, -0.4), mane=0.4)
_down = steps([(0.0, CRASH), (0.18, CRASH), (0.30, {**GUARD, 'z': -0.2, 'staff': (0.36, 1.00, 40, -0.26, -0.08, -0.26)}), (0.42, GUARD)], [0.05 * i for i in range(8)])
_down[0]['warm'] = [{**CRASH, 'z': -0.30, 'lift': 0.3, 'reset': True, 'settle': 0.4}, {**CRASH, 'settle': 0.03}]
_cloud += _down

# Machtstoss: Stab auf dem Ruecken, beide Haende sammeln die Kraft an der hinteren Huefte und stossen sie nach vorn;
# gehalten stemmt er sich gegen den Strahl aus den offenen Handflaechen (Handgelenke beieinander, eine Hand hoch, eine tief)
CUP = P(x=-0.08, z=-0.24, tilt=6, waist=8, chest=6, twist=-30, look=8, head=-10, fr=(-0.38, -0.18, 0, 0, 38), fl=(0.30, 0.15, 0, 0, 8), staff=(0.02, 0.84, -112, 0.34, None, None),
        palm=(0.85, 0.85), pr=(-0.32, -0.30, 0.86, 1, 0, -0.1, 0.1, 0, 1), pl=(-0.10, -0.26, 1.04, -1, -0.2, -0.1, -0.1, 0, -1), er=(-0.8, -0.5, 0.0), el=(0.6, -0.3, -0.5))
BLAST = P(x=0.22, z=-0.30, tilt=14, waist=8, chest=4, twist=24, look=2, head=-18, fr=(-0.46, -0.17, 0, 24, 30), fl=(0.46, 0.14, 0, 0, 6), staff=(0.10, 0.80, -128, 0.34, None, None),
          palm=(1.0, 1.0), pr=(0.71, -0.16, 0.97, 0.35, -0.1, 1, 1, 0, -0.35), pl=(0.71, -0.06, 0.91, 0.45, 0, -1, 1, 0, 0.45), er=(-0.2, -0.8, -0.6), el=(-0.2, 0.8, -0.6), gust=0.3)
_push = steps([(0.0, {**CUP, 'x': -0.03, 'z': -0.15, 'twist': -20.0}), (0.12, CUP), (0.4, {**CUP, 'z': -0.26})], [0.0, 0.06, 0.12, 0.2, 0.3])
_push[0]['warm'] = [{**GUARD, 'reset': True, 'settle': 0.6}]
_push += steps([(0.0, BLAST), (0.07, BLAST), (0.13, {**BLAST, 'x': 0.06, 'z': -0.16, 'twist': 4.0, 'palm': (0.2, 0.2), 'pr': (0.36, -0.26, 1.02, 0.7, 0, 0.5, 0.4, 0.8, -0.2), 'pl': (0.40, 0.04, 0.98, 0.7, 0, -0.1, 0.2, -0.8, 0.1)}), (0.131, GUARD)], [0.03 * i for i in range(5)])
BEAM = {**BLAST, 'gust': 0.75}
_beam = steps([(0.0, BEAM), (0.2, {**BEAM, 'x': 0.205, 'z': -0.31, 'pr': (0.695, -0.16, 0.96, 0.35, -0.1, 1, 1, 0, -0.35), 'pl': (0.695, -0.06, 0.90, 0.45, 0, -1, 1, 0, 0.45)})], [0.4 * i / 8 for i in range(8)], 0.4)
_beam[0]['settle'] = 0.05
_beam[0]['warm'] = [{**BEAM, 'reset': True, 'settle': 0.6}] + _beam[1:]

# Zeitbruch: Stab hoch, Stampfer (Bild 4 = Wirkung); Echo: Stab gereckt, Kopf im Nacken (Bild 5 = Wirkung)
LOFT = P(x=-0.03, z=-0.03, waist=-6, chest=-6, spin=-10, look=8, head=8, fr=(-0.16, -0.18, 0, 10, 28), fl=(0.20, 0.18, 0.14, -8, 20), ar=(20, 60, 40, 0), staff=(0.38, 1.40, -88, 0.0, None, 0.09))
PLANT = P(x=0.02, z=-0.17, tilt=6, waist=8, chest=6, spin=-10, look=6, head=-12, fr=(-0.28, -0.19, 0, 8, 32), fl=(0.30, 0.18, 0, 0, 20), ar=(74, 14, 34, 0), staff=(0.42, 0.95, -90, 0.0, None, 0.09), lift=0.12)
_rift = strike([(0.0, IDLE), (0.09, LOFT), (0.112, LOFT), (0.15, PLANT), (0.28, PLANT), (0.42, IDLE)], 10, 4, 0.15, 0.25)
CALL = P(x=-0.02, z=-0.02, tilt=-3, waist=-8, chest=-10, spin=-8, look=4, head=16, fr=(-0.20, -0.20, 0, 4, 30), fl=(0.20, 0.20, 0, 0, 24), ar=(-30, 26, 58, 0), staff=(0.34, 1.62, -90, 0.0, None, 0.10),
         el=(0.3, 0.8, -0.4), lift=0.2)
BOW = P(IDLE, z=-0.12, waist=14, chest=10, head=14, ar=(40, 100, 10, 0), staff=(0.38, 0.96, -90, 0.0, None, 0.09))
_echo = strike([(0.0, IDLE), (0.09, BOW), (0.20, CALL), (0.30, CALL), (0.42, IDLE)], 10, 5, 0.20, 0.20)

# Leap Ender: tiefe Hocke (0,3 s), flacher Sprung (0,2 s), Hieb bei der Landung (Bild 10)
CROUCH = P(x=-0.10, z=-0.36, tilt=18, waist=18, chest=8, twist=-22, spin=4, head=-26, fr=(-0.36, -0.17, 0, 22, 32), fl=(0.24, 0.15, 0, 0, 8), staff=(-0.20, 1.08, -12, -0.32, -0.07, 0.06),
           er=(-0.5, -0.5, -0.8), el=(0.3, -0.2, -0.9))
BOUND = P(CLEAVE_A, x=0.0, z=0.04, tilt=10, fr=(-0.50, -0.14, 0.24, 76, 12), fl=(0.26, 0.14, 0.42, 20, 8), gust=0.6, lift=0.0)
_bound = steps([(0.0, GUARD), (0.12, CROUCH), (0.27, {**CROUCH, 'z': -0.40}), (0.34, BOUND), (0.45, BOUND), (0.50, SLAM_HIT), (0.56, SLAM_DOWN), (0.64, SLAM_DOWN), (0.78, GUARD)], [0.05 * i for i in range(15)])
_bound[0]['warm'] = [{**GUARD, 'reset': True, 'settle': 0.6}]

# Luftgott: Stoss aus der Schwebe; Bild 0 ist schon der Treffer
GOD = P(STAB_HIT, tilt=10, waist=4, twist=20, head=-14, fr=(-0.40, -0.13, 0.34, 66, 10), fl=(0.12, 0.13, 0.50, 26, 8), staff=(0.72, 1.36, 0, -0.24, -0.105, 0.05), gust=0.2, lift=0.05)
GOD_B = P(STAB_A, staff=(-0.12, 1.42, -8, -0.30, -0.07, 0.06), lift=0.1)
_god = steps([(0.0, GOD), (0.10, {**GOD, 'twist': 24.0}), (0.25, GOD_B), (0.36, GOD_B)], [0.042 * i for i in range(8)])
_god[0]['warm'] = [{**GOD_B, 'reset': True, 'settle': 0.5}, {**GOD, 'reset': False, 'settle': 0.03}]

# Urgathons Wille: hebt vom Boden ab, beide Arme hoch und weit, rechte Hand offen, Stab in der Linken, Haar steht (Schleife ab Bild 8)
TENSE = P(x=0.0, z=-0.22, tilt=6, waist=16, chest=12, spin=-14, neck=-6, head=2, fr=(-0.14, -0.21, 0, 4, 30), fl=(0.16, 0.21, 0, 0, 28), pr=(-0.02, -0.42, 0.98, 0.8, 0.3, 0.2, 0, 0.6, 0.8), er=(-0.7, -0.6, -0.3), staff=(0.38, 0.98, -88, 0.0, None, 0.09), lift=-0.12)
WILL = P(x=0.0, z=0.0, tilt=-3, waist=-8, chest=-10, spin=-16, look=10, head=8, rise=0.16, fr=(-0.10, -0.13, 0.02, 48, 20), fl=(0.05, 0.13, 0.05, 44, 18), palm=(1.0, 0.0), pr=(-0.52, -0.32, 1.92, -0.6, 0, 0.8, 0.2, -1, 0.3), er=(-0.1, -0.3, -1.0), staff=(0.56, 1.74, -80, 0.16, None, 0.09),
         el=(0.1, 0.4, -1.0), lift=0.18, mane=0.55)
_t = [0.12 * i for i in range(8)] + [0.96 + 1.0 * i / 10 for i in range(10)]
_will = steps([(0.0, {**IDLE, 'pr': (-0.24, -0.27, 0.92, 0.1, 0, -1, 0.2, 1, 0)}), (0.36, TENSE), (0.50, TENSE), (0.96, WILL), (1.46, {**WILL, 'rise': 0.21, 'chest': -12.0, 'pr': (-0.53, -0.32, 1.99, -0.6, 0, 0.8, 0.2, -1, 0.3), 'staff': (0.565, 1.80, -80, 0.16, None, 0.09)}), (1.96, WILL)], _t)
_will[0]['warm'] = [{**IDLE, 'reset': True, 'settle': 0.6}]
hold_loop(_will, 8, 1.0)

PACKAGES.update({'hurt': _hurt, 'downed': _fall_down, 'revive': _rise_up, 'help': _help, 'throw': _throw, 'machtbruch': _break, 'wolkenbruch': _cloud, 'machtstoss': _push,
                 'machtstoss_beam': _beam, 'zeitbruch': _rift, 'echo_cast': _echo, 'leap_ender': _bound, 'luftgott': _god, 'urgathon_wille': _will})

STILLS = [IDLE, HIT, P(IDLE, spin=50), RUN[0], P(IDLE, spin=150), CUP, BLAST, WILL]  # nach allen Posen
