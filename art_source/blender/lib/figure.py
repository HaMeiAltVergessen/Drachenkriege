"""Gemeinsames der Spielfiguren (murum_3d, lythrun_3d): Kleidung abformen, Posen, Greifen und Stehen, Bildfolgen.
Posen: Winkel in Grad, Orte in Metern; `staff` = Waffe in Bildkoordinaten (x, z, Winkel, Tiefe, Griff rechts, Griff links)."""
import math

import numpy as np
from mathutils import Matrix, Vector

import staff
from body import Sheet, mat4, set_tone
from follow import Chains
from kit import sample
from skin import Skin, bend, matrix, place, unit

R = {}  # Koerper und Ketten der Figur
UP = np.array([0, 0, 1.0])
HIDE = set()  # Teile, die eine Pose ausblenden darf (Pose: hide)
FLOORED = {'skirt', 'tail'}  # Ketten, die sich auf den Boden legen
AFTER = []  # Zusaetzliches je Pose: f(k, p), nach Koerper und Waffe, vor den Ketten


def rnd(n, seed):
    return np.random.default_rng(seed).random(n)


def tones(dark, lite=0.0, second=0.0):
    dark, lite, second = np.broadcast_arrays(np.asarray(dark, float), lite, second)
    return np.stack([dark, lite, second], -1)


def folds(phase, deep=0.35, high=0.45):
    """Falten: Auslenkung -1..1 mit schmalem Tal, dazu gemalte Tal- und Gratlinie."""
    f = 1 - 2 * np.abs(np.sin(phase * 0.5)) ** 0.7
    f = -f
    return f, tones(np.clip((-f - deep) / (1 - deep), 0, 1), np.clip((f - high) / (1 - high), 0, 1))


# --- Kleidung ---


def shell(b, start, direction, dist, off):
    """Hautpunkte nach aussen versetzt: laengs der Hautnormale, damit Stoff auch auf den Schultern aufliegt."""
    p = start + direction * dist[..., None]
    i, w = b.near(p, 5)
    n = unit((b.n[i] * w[..., None]).sum(1)).reshape(p.shape)
    n = unit(n * 0.6 + direction * 0.4)
    return p + n * np.asarray(off)[..., None]


def boot(k, b, s, w, mat='boot'):
    top = b.bind['shin_' + s][:3, 3] - b.bind['shin_' + s][:3, 2] * 0.10
    keep = (w['shin_' + s] + w['foot_' + s] + w['toe_' + s] > 0.6) & (b.v[:, 2] < top[2])
    shoe = Skin(k, 'stiefel_' + s, mat, b, keep, tones(np.zeros(len(b.v))), push=0.011)
    # Zehen zu einer Kappe glaetten, Sohle flach und etwas breiter
    p = shoe.rest
    toe = np.clip((p[:, 0] - (b.head_of('toe_' + s)[0] - 0.045)) / 0.05, 0, 1)[:, None] * (p[:, 2:3] < 0.12)
    ball = p[(toe[:, 0] > 0) & (toe[:, 0] < 0.9)]
    mid = np.array([ball[:, 0].mean(), (ball[:, 1].min() + ball[:, 1].max()) / 2, 0.0])
    size = np.array([p[:, 0].max() - mid[0] - 0.006, np.ptp(ball[:, 1]) / 2 + 0.002, np.percentile(ball[:, 2], 97) * 1.05])
    d = (p - mid) / size
    cap = mid + (p - mid) / np.maximum((np.abs(d) ** 2.5).sum(1, keepdims=True) ** 0.4, 0.05)
    p = p + (cap - p) * toe
    low = np.clip((0.035 - p[:, 2]) / 0.02, 0, 1)
    p[:, 2] = np.where(low > 0.5, np.minimum(p[:, 2], 0.004), p[:, 2])
    p[:, 2] = np.maximum(p[:, 2], 0.0)
    shoe.rest, shoe.floor = p, 0.0
    t = np.zeros((len(p), 3))
    t[:, 0] = 0.8 * np.clip((0.022 - p[:, 2]) / 0.010, 0, 1)
    t[:, 1] = 0.35 * np.clip(np.sin(p[:, 0] * 130 + p[:, 2] * 60), 0, 1)
    set_tone(shoe.me, t)


def ribbon(k, b, name, mat, joint, tree, z0, z1, turns, width, off, phase, count=60, warp=0.0):
    """Band, das sich um ein Glied wickelt; dunkle Raender, heller Ruecken."""
    t = np.linspace(0, 1, count)
    phi = phase + t * turns * 2 * math.pi
    z = z0 + (z1 - z0) * t + warp * np.sin(phi * 2)
    rows = []
    for o in (-0.5, -0.2, 0.2, 0.5):
        a, d, r = b.around(joint, z + o * width, phi, tree, miss=0.05, longest=0.12)
        rows.append(shell(b, a, d, r, np.full(count, off - 0.004 * abs(o) * 2)))
    tone = np.zeros((4, count, 3))
    tone[[0, 3], :, 0] = 0.75
    tone[[1, 2], :, 1] = 0.5
    s = Sheet(k, name, mat, b.fit(np.array(rows)), np.ones((3, count - 1), bool), thick=0.006, closed=False, tone=tone)
    s.ob.pass_index = k.lines.setdefault('band_' + joint, len(k.lines) + 1)


def torso_rings(b, zs, phi, limit):
    start = np.stack([np.full((len(zs), len(phi)), -0.005), np.zeros((len(zs), len(phi))), np.repeat(zs[:, None], len(phi), 1)], -1)
    d = np.broadcast_to(np.stack([np.cos(phi), np.sin(phi), np.zeros_like(phi)], -1), start.shape)
    return start, d, np.minimum(b.rays(start, d, miss=0.2, longest=0.5), limit)


def facing(k):
    return mat4(k.joints['root'].matrix_world)[:3, :3]


def spot(k, joint):
    return mat4(k.joints[joint].matrix_world)[:3, 3]


def legs(k, extra=0.0):
    out = []
    for s in 'rl':
        a, m, c = spot(k, 'thigh_' + s), spot(k, 'shin_' + s), spot(k, 'foot_' + s)
        out += [(a, m, 0.170 + extra, 0.150 + extra), (m, c, 0.140 + extra, 0.06 + extra)]
    return out


# --- Haar ---


def pick(points, count, gap, seed):
    """Zufaellige Wurzeln mit Mindestabstand."""
    r = np.random.default_rng(seed)
    out = []
    for i in r.permutation(len(points)):
        if all(np.linalg.norm(points[i] - points[j]) > gap for j in out):
            out.append(i)
            if len(out) == count:
                break
    return np.array(out)


def lock_tone(rest, per, sides, seed, dark=0.0, shine=None):
    """Farbe in der Tiefe: Wurzel und Kanten dunkel, je Straehne eigener Ton, gemeinsames Glanzband in der Hoehe `shine` ueber den Kopf."""
    r = np.random.default_rng(seed)
    n, count, _ = rest.shape
    z = np.repeat(rest[..., 2], per, 0)[..., None]
    ang = np.arctan2(rest[..., 1], rest[..., 0])
    ang = np.repeat(ang, per, 0)[..., None]
    t = np.linspace(0, 1, count)[None, :, None]
    a = np.arange(sides) * 2 * math.pi / sides
    edge = np.clip((np.abs(np.cos(a)) - 0.55) / 0.45, 0, 1)[None, None]
    own = 0.6 * np.repeat(r.random((n, 1, 1)), per, 0) + 0.4 * r.random((n * per, 1, 1))
    band = 0.0 if shine is None else np.exp(-0.5 * ((z - shine - 0.010 * np.sin(ang * 7)) / 0.018) ** 2)
    low = 0.0 if shine is None else 0.55 * np.exp(-0.5 * ((z - shine + 0.125 - 0.016 * np.sin(ang * 5)) / 0.020) ** 2)
    d = dark + 0.40 * edge * (own < 0.7) + 0.55 * (own < 0.28) + 0.45 * np.exp(-t / 0.06) + 0.30 * t ** 3
    l = (1 - edge) * (0.10 + 0.35 * (own > 0.80) + band + low) * (0.35 + 0.65 * own) * (1 - 0.6 * dark)
    d, l = np.broadcast_arrays(d * (1 - 0.55 * np.minimum(1, band + low)), l)
    return tones(np.clip(d, 0, 1).ravel(), np.clip(l, 0, 1).ravel())


# --- Posen ---

# f_ = Fuss: (x vor, y seitlich, Hoehe, Ferse hoch in Grad, Spitze nach aussen in Grad)
# a_ = freier Arm: (hoch, gebeugt, abgespreizt, Hand gedreht); e_ = Richtung des Ellbogens am Stab
STAND = dict(x=0.0, z=-0.015, tilt=0.0, spin=0.0, waist=1.0, chest=2.0, twist=0.0, neck=0.0, head=-1.0, look=0.0,
             ar=(-6.0, 24.0, 19.0, 0.0), al=(10.0, 20.0, 19.0, 0.0), er=(-0.4, -0.7, -0.8), el=(-0.2, 0.7, -0.8),
             fr=(-0.09, -0.15, 0.0, 0.0, 24.0), fl=(0.09, 0.15, 0.0, 0.0, 20.0), staff=None, settle=1.2, reset=True,
             flip=0.0, pivot=(0.02, 0.95), loose=0.0, rise=0.0, gust=0.0, lift=0.0, mane=0.0,
             palm=(0.0, 0.0), pr=None, pl=None, edge=0.0, fade=0.0)  # palm = Hand offen (rechts, links); pr/pl = freie Hand gefuehrt: Handgelenk, Fingerrichtung, Handflaeche (Bildachsen)


def P(base=STAND, **kw):
    return {**base, **kw}


def pose(k, p):
    for q in p.get('warm', ()):  # Vorlauf, damit Haar und Stoff schon schwingen
        pose(k, q)
    b = R['body']
    for n, o in k.joints.items():
        if n != 'root' and n in k.rest:  # Myrkurs Zeichen haengt fest am Gelenk
            o.matrix_basis = Matrix.Translation(k.rest[n])
    k.placed = {}
    (cx, cz), centre = p['pivot'], Matrix.Translation((p['pivot'][0], 0, p['pivot'][1]))
    k.joints['root'].matrix_basis = (Matrix.Translation((0, 0, p['rise'])) @ centre @ Matrix.Rotation(math.radians(p['flip']), 4, 'Y') @ centre.inverted()
                                     @ Matrix.Rotation(k.yaw + math.radians(p['spin']), 4, 'Z'))
    hips = k.joints['hips']
    hips.location = k.rest['hips'] + Vector((p['x'], 0, p['z']))
    k.rot('hips', p['tilt'], twist=p['twist'] * 0.15)
    k.rot('waist', p['waist'], twist=p['twist'] * 0.35)
    k.rot('chest', p['chest'], twist=p['twist'] * 0.5)
    k.rot('neck', p['neck'], twist=-p['twist'] * 0.4 + p['look'] * 0.4)
    k.rot('head', p['head'], twist=-p['twist'] * 0.5 + p['look'] * 0.6)
    for s, y in (('r', -1), ('l', 1)):
        up, elbow, out, roll = p['a' + s]
        k.rot('arm_' + s, -up, roll=y * out)
        k.rot('fore_' + s, -elbow)
        k.rot('hand_' + s, 0, twist=y * roll)
    import bpy
    bpy.context.view_layer.update()
    for q in k.scene.objects:
        if q.name in HIDE or q.name in p.get('hide', ()):
            HIDE.add(q.name)
            q.hide_render = q.name in p.get('hide', ())
    turn = facing(k)
    for s, y in (('r', -1), ('l', 1)):
        stand(k, b, s, y, turn, p['f' + s])
    b.palm = p['palm']
    for s, y in (('r', -1), ('l', 1)):
        if p['p' + s]:
            reach(k, b, turn, s, y, p['p' + s], p['e' + s])
    k.weapon = None
    if p['staff']:
        if p['flip'] and p['loose'] < 0.5:  # Stab dreht mit dem Koerper
            (x, z, angle, *rest), f = p['staff'], math.radians(p['flip'])
            dx, dz = x - cx, z - cz
            p = {**p, 'staff': (cx + dx * math.cos(f) + dz * math.sin(f), cz - dx * math.sin(f) + dz * math.cos(f), angle + p['flip'], *rest)}
        hold_weapon(k, b, turn, p)
    bpy.context.view_layer.update()
    for f in AFTER:
        f(k, p)
    for n, c in R.items():
        if isinstance(c, Chains):
            c.floor = 0.015 if n in FLOORED else None
            if p['reset']:
                c.reset()
            c.gust = np.array([-p['gust'], 0, 0.15 * p['gust'] + p['lift'] + (p['mane'] if n.startswith('hair') else 0.0)])
            c.advance(p['settle'])


def stand(k, b, s, y, turn, f):
    fx, fy, lift, heel, out = f
    a, o = math.radians(y * out), math.radians(heel)
    yaw = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    pitch = np.array([[math.cos(o), 0, math.sin(o)], [0, 1, 0], [-math.sin(o), 0, math.cos(o)]])
    ankle, ball = b.head_of('foot_' + s), b.head_of('toe_' + s)
    to_ball = ball - ankle
    ground = np.array([fx, fy, ankle[2] + lift]) + yaw @ to_ball  # Ballen bleibt stehen, die Ferse hebt
    rot = turn @ yaw @ pitch
    goal = turn @ ground + mat4(k.joints['root'].matrix_world)[:3, 3] - rot @ to_ball
    knee = turn @ yaw @ np.array([1.0, 0.12 * y, 0.0])
    _, tip = bend(k, 'thigh_' + s, 'shin_' + s, 'foot_' + s, spot(k, 'thigh_' + s), goal, knee, b.len['thigh'], b.len['shin'])
    if np.linalg.norm(tip - goal) > 0.012:
        print('WARNUNG Bein zu kurz', s, round(float(np.linalg.norm(tip - goal)), 3))
    place(k, 'foot_' + s, matrix(rot, tip))
    place(k, 'toe_' + s, matrix(turn @ yaw if lift < 0.02 else rot, tip + rot @ to_ball))


def hold_weapon(k, b, turn, p):
    x, z, angle, depth, right, left = p['staff'][:6]
    a = math.radians(angle)
    axis = np.array([math.cos(a), 0, -math.sin(a)])
    grip = np.array([x, depth, z])
    k.weapon_depth = depth
    k.weapon = [224 + x * 156.25, 430 - z * 156.25, angle + staff.TURN]
    if p.get('edge', 0.0) > 0.5:  # Waffe um den Schaft gewendet (Schnitte nach oben)
        k.weapon += [1, 1]
    for s, y, off in (('r', -1, right), ('l', 1, left)):
        if off is None:
            continue
        inv = np.linalg.inv(b.bind['hand_' + s])
        point, tip = b.bone['grip_' + s]
        point_l = inv[:3, :3] @ point + inv[:3, 3]
        kn = unit(inv[:3, :3] @ (tip - point))
        fw = unit(np.array([0, 0, -1.0]) - kn * -kn[2])
        goal = grip + axis * off
        start = spot(k, 'arm_' + s)
        elbow = goal
        front = -(turn @ np.array(p['e' + s], float))
        toward = unit(goal - start)
        for _ in range(4):
            f = unit(toward - axis * (toward @ axis))
            rot = np.stack([axis, f, np.cross(axis, f)], 1) @ np.stack([kn, fw, np.cross(kn, fw)], 1).T
            wrist = goal - rot @ point_l
            elbow, tip_w = bend(k, 'arm_' + s, 'fore_' + s, 'hand_' + s, start, wrist, front, b.len['upper'], b.len['fore'], -1)
            toward = unit(wrist - elbow)
        if np.linalg.norm(tip_w - wrist) > 0.012:
            print('WARNUNG Arm zu kurz', s, round(float(np.linalg.norm(tip_w - wrist)), 3))
        place(k, 'hand_' + s, matrix(rot, tip_w))


def reach(k, b, turn, s, y, goal, elbow):
    """Freie Hand ohne Stab: Handgelenk an den Ort, Finger und Handflaeche in die Richtungen."""
    goal = np.array(goal, float)
    fingers = unit(goal[3:6])
    palm = unit(goal[6:9] - fingers * (goal[6:9] @ fingers))
    inv = np.linalg.inv(b.bind['hand_' + s])
    point, tip = b.bone['grip_' + s]
    kn = unit(inv[:3, :3] @ (tip - point))
    fw = unit(np.array([0, 0, -1.0]) - kn * -kn[2])
    across = np.cross(fingers, palm * y)
    rot = np.stack([across, fingers, np.cross(across, fingers)], 1) @ np.stack([kn, fw, np.cross(kn, fw)], 1).T
    _, wrist = bend(k, 'arm_' + s, 'fore_' + s, 'hand_' + s, spot(k, 'arm_' + s), goal[:3], -(turn @ np.array(elbow, float)), b.len['upper'], b.len['fore'], -1)
    if np.linalg.norm(wrist - goal[:3]) > 0.012:
        print('WARNUNG Arm zu kurz', s, round(float(np.linalg.norm(wrist - goal[:3])), 3))
    place(k, 'hand_' + s, matrix(rot, wrist))


# --- Bildfolgen ---


def steps(keys, times, loop=0.0):
    """Bilder aus Schluesselposen; settle = Zeit seit dem Bild davor (Nachschwingen laeuft in Spielzeit)."""
    out, last = [], 0.0
    for t in times:
        out.append({**sample(keys, t, loop), 'settle': max(t - last, 0.001), 'reset': False})
        last = t
    return out


def frame_times(count, hit, windup, rest):
    """Bildzeiten wie play_span: Bilder vor dem Treffer fuellen den Anlauf, die uebrigen den Rest."""
    return [windup * i / hit for i in range(hit)] + [windup + rest * i / (count - hit) for i in range(count - hit)]


def strike(keys, count, hit, windup, rest):
    out = steps(keys, frame_times(count, hit, windup, rest))
    out[0]['warm'] = [{**keys[0][1], 'reset': True, 'settle': 0.6}]
    return out


def hold_loop(frames, start, seconds):
    """Bilder ab `start` sind eine Halteschleife: Haar und Stoff schwingen sich vorher einmal ein."""
    ring = frames[start:]
    ring[0]['settle'] = seconds / len(ring)
    ring[0]['warm'] = [dict(q) for q in ring]
    return frames
