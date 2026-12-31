"""Heldengruppe (Boss Welt 1): lebende Menschen, vom Tod gezeichnet. Warme Haut und echte Muskeln (Koerper von Murum oder Lythrun), aber jede Wiederbelebung
hat Spuren hinterlassen: grobe Naehte, graue tote Stellen, ein blindes Auge. Posen und Felder wie husk.Husk.
Farbtoene der Haut: 0 = Schatten/Furche, 1 = Licht, 2 = `second` (tote Stelle)."""
import math

import numpy as np

import ash
import corpse
import murum_3d
import void
from body import Strands
from corpse import ramp
from figure import R
from skin import Body, unit


class Living(corpse.Corpse):
    def __init__(self, kit, model='murum_body', size=1.0):
        self.size, self.gape, self.half, self.stretch, self.swell = size, 1.0, None, {}, {}
        Body.__init__(self, kit, model)
        self.line = self.lite = np.zeros(len(self.v))
        if size == 1.0 and model == 'murum_body':
            self.line, self.lite = self.grooves(murum_3d._muscles(self))
            self.trees = {}
        self.whole = self.v.copy(), self.n.copy(), self.f.copy()
        self.z0 = self.v[:, 2].copy()
        self.paint = murum_3d._face(self)
        self.hairy = self.paint[:, 2].copy()  # Haaransatz, Bart, Brauen
        self.beard, self.scalp = R['beard'].copy(), self.part['scalp']

    def shape(self):
        self.of = {n: self.w[:, i] for i, n in enumerate(self.names)}
        self.v = self.v * self.size
        self.bone = {n: p * self.size for n, p in self.bone.items()}
        self.gap, self.shift, self.tone = np.zeros_like(self.v), np.zeros_like(self.v), np.zeros((len(self.v), 3))

    def roots(self, mask, gap=0.016, seed=2):
        """Gleichmaessig verteilte Hautpunkte einer Maske (Haaransaetze)."""
        rng, out = np.random.default_rng(seed), []
        for i in rng.permutation(np.where(mask)[0]):
            if all(np.linalg.norm(self.v[i] - q) > gap for q in out):
                out.append(self.v[i])
        return np.array(out)

    def skin_tone(self, dead=0.45, seed=3):
        """Furchen, Licht und tote Flecken."""
        t = np.zeros((len(self.v), 3))
        t[:, 0] = np.maximum(np.maximum(self.paint[:, 0], 0.85 * self.line), 0.55 * self.hairy)
        t[:, 0] *= 1 - 0.55 * ramp(self.of['head'], 0.4, 0.8) * (self.hairy < 0.3)  # Gesicht heller als bei Murum (kein Haarschatten)
        t[:, 1] = np.maximum(self.paint[:, 1], 0.5 * self.lite)
        t[:, 2] = ramp(ash.cloud(self.v, 0.10, seed), 1 - 2 * dead, 1.3 - 2 * dead) * 0.75
        return t


def light(k):
    ash.light(k, key=4.8, rim=3.8, warm=True)


def skin(k, color='#a56a52', shade='#4a2220', light='#d09a7c', dead='#6c6a62'):
    k.soft('haut', color, shade, light=light, second=dead, ao=0.06, rough=0.7, spec=0.18, tone=True)
    k.soft('naht', '#1a1210', '#080505', rough=0.9, spec=0.05)
    k.soft('auge', '#ded6c6', '#857a6b', rough=0.4)
    k.soft('blind', '#b9c0bc', '#6d7472', rough=0.3)
    k.soft('pupille', '#1d1512', '#0c0807', rough=0.4)


def eyes(k, b, iris='pupille', blind='l', hidden=None):
    """Augen mit Lid-Schatten; `blind` = trueb und ohne Pupille."""
    for s, y in (('l', 1), ('r', -1)):
        if s == hidden:
            continue
        eye = b.bone['eye_' + s]
        at, size = eye[0] - b.head_of('head'), np.abs(eye[1] - eye[0]).max()
        k.ball('head', 'blind' if s == blind else 'auge', at + [size * 0.62, 0, 0], size * 0.60, scale=(0.6, 1.15, 0.60), line='augapfel' + s)
        if s != blind:
            k.ball('head', iris, at + [size * 0.95, -0.004, 0], size * 0.30, scale=(0.6, 1, 1.1), line='pupille' + s)


def seam(k, name, b, path, wide=0.026, step=0.028, r=0.0048, mat='naht', jag=0.35):
    """Grobe Naht auf der Haut: Schnittlinie und Querstiche. path = Hautpunkte in Ruhehaltung (n x 3)."""
    p = np.asarray(path, float)
    seg = np.linalg.norm(np.diff(p, axis=0), axis=1)
    at = np.concatenate([[0], np.cumsum(seg)])
    pick = lambda t: np.stack([np.interp(t, at, p[:, i]) for i in range(3)], 1)
    out = lambda q: b.n[b.near(q, 1)[0][:, 0]]
    t = np.linspace(0, at[-1], max(6, int(at[-1] / 0.012)))
    line = pick(t)
    line = line + out(line) * r * 0.4
    t = np.arange(step / 2, at[-1], step)
    mid, up = pick(t), None
    up = out(mid)
    along = unit(pick(t + 0.01) - pick(t - 0.01))
    rng = np.random.default_rng(len(t))
    cross = unit(np.cross(up, along) + along * rng.normal(0, jag, (len(t), 1)))
    half = (wide * rng.uniform(0.7, 1.2, len(t)))[:, None]
    links = np.stack([mid + cross * half * q + up * r * h for q, h in ((-1, -0.3), (-0.5, 1.0), (0, 1.3), (0.5, 1.0), (1, -0.3))], 1)
    a, c = b.fit(line), b.fit(links)
    Strands(k, name + '_schnitt', mat, lambda: a()[None], r * 0.9, tip=0.6)
    return Strands(k, name + '_stich', mat, c, r, tip=0.7)


def veins(b, t, seat, reach=0.16, count=9, seed=4, channel=0):
    """Schwarze Adern, die von `seat` (Hautpunkt) ausgehen: in die Toene malen."""
    d = b.v - seat
    r = np.linalg.norm(d, axis=1)
    a = np.arctan2(d[:, 2], d[:, 1] + 0.7 * d[:, 0])
    w = np.abs(np.sin(count * 0.5 * a + 2.2 * np.sin(r * 38 + seed) + 0.8 * np.sin(r * 90)))
    t[:, channel] = np.maximum(t[:, channel], (1 - ramp(w, 0.05, 0.30)) * (1 - ramp(r, 0.35 * reach, reach)))
    return t


def round_limb(b, joint, t, start=0, turn=360, n=30, mirror=1):
    """Hautpunkte rund um ein Glied bei Anteil t der Laenge."""
    length = b.len['upper' if joint.startswith('arm') else 'fore']
    phi = np.radians(np.linspace(start, start + turn, n)) * mirror
    s, d, r = b.around(joint, np.full(n, -t * length), phi, b.tree(joint), longest=0.16)
    return s + d * r[:, None]


def hair(k, name, mat, b, st, roots, long, r=0.012, back=0.0, down=1.0, wave=0.012, seed=3, links=9, curl=0.0):
    """Haarstraehnen am Kopf: roots = Hautpunkte in Ruhehaltung; fallen vom Ansatz nach hinten (back) und unten."""
    rng = np.random.default_rng(seed)
    n = b.n[b.near(roots, 1)[0][:, 0]]
    move, move2 = b.with_joint('head', roots), b.with_joint('head', roots + n * 0.03)
    long, shift = long * rng.uniform(0.75, 1.15, len(roots)), rng.random(len(roots))
    t = np.linspace(0, 1, links)

    def points():
        p, o = move(), unit(move2() - move())
        fall = (t ** 1.2)[None] * long[:, None]
        q = p[:, None] + o[:, None] * (0.05 * np.sin(math.pi * np.minimum(t * 1.3, 1)))[None, :, None]
        q[..., 2] -= down * fall
        q[..., 0] -= (back + 0.7 * st.get('wind', 0.0)) * long[:, None] * t ** 1.4
        q += wave * np.sin(2 * math.pi * (st['phase'] + shift[:, None] - 0.8 * t))[..., None] * t[None, :, None] * [1.0, 0.5, 0.0]
        q[..., 1] += curl * np.sin(9 * t + 6 * shift[:, None]) * t
        return q
    return Strands(k, name, mat, points, r, flat=0.6, tip=0.2, taper=1.7)


def braid(k, mat, start, st, long, r=0.026, ring=None, links=11):
    """Geflochtener Zopf: Kugelkette, die haengt. start() -> Weltpunkt."""
    t = np.linspace(0, 1, links * 4)

    def points():
        p = start()
        out = []
        for side in (0, 1, 2):
            a = t * links * math.pi + side * 2 * math.pi / 3
            q = np.stack([p[0] + 0.45 * r * np.sin(a) - 0.6 * st.get('wind', 0.0) * long * t ** 1.5, p[1] + r * 0.6 * np.sin(2 * a) + 0 * t, p[2] - long * t], 1)
            out.append(q)
        return np.array(out)
    return Strands(k, 'zopf%d' % len(k.lines), mat, points, r * 0.62, tip=0.45)


# --- Gemeinsames: Trank, Relikt, Gehen, Fallen ------------------------------------------------------

def props(k, joint, at=(0.035, 0.0, -0.10)):
    """Trankflasche und Relikt (Knochenauge in schwarzem Metall) in einer Hand; sichtbar ueber show(k, p)."""
    k.soft('glas', '#7a1f1c', '#2a0a0b', light='#d86a55', rough=0.15, spec=0.8)
    k.soft('kork', '#6b4d31', '#261810', rough=0.9)
    k.soft('relikt', '#17131a', '#060508', light='#3a333c', rough=0.35, spec=0.6)
    k.soft('reliktauge', '#cbbf9f', '#5a4d3d', light='#f0e6c8', rough=0.6)
    x, y, z = at
    flask = [k.ball(joint, 'glas', (x, y, z - 0.03), 0.046, scale=(1, 1, 1.15), line='flasche'), k.cyl(joint, 'glas', (x, y, z + 0.035), 0.017, 0.06, line='hals'),
             k.cyl(joint, 'kork', (x, y, z + 0.072), 0.019, 0.022, line='korken')]
    relic = [k.ball(joint, 'relikt', (x, y, z - 0.03), 0.060, scale=(0.8, 1, 1.25), line='relikt'), k.ball(joint, 'reliktauge', (x + 0.030, y - 0.030, z - 0.03), 0.030, scale=(1, 1, 0.7), line='reliktauge')]
    for i in range(5):
        a = 2 * math.pi * i / 5
        relic.append(void.rod(k, joint, 'relikt', (x, y + 0.045 * math.cos(a), z - 0.03 + 0.055 * math.sin(a)), (x, y + 0.115 * math.cos(a), z - 0.03 + 0.125 * math.sin(a)), 0.014, 0.003, line='zacke%d' % i))
    k.shown = dict(flask=flask, relic=relic)


def show(k, p):
    for name, parts in k.shown.items():
        for o in parts:
            o.hide_render = p.get(name, 0.0) < 0.5


def step(i, n=8, long=0.26, high=0.10):
    """Fuesse eines Gangs: (fr, fl), Winkel des Takts."""
    def foot(s):
        s %= 1.0
        return (long - 2 * long * s / 0.62, 0.0, 0.0) if s < 0.62 else (-long + 2 * long * (s - 0.62) / 0.38, high * math.sin(math.pi * (s - 0.62) / 0.38), 14.0)
    return foot(i / n), foot(i / n + 0.5), 2 * math.pi * i / n


# Faellt vornueber und bleibt liegen (das letzte Bild steht, bis er wiederbelebt wird)
KNEES = dict(x=-0.02, tilt=12.0, waist=20.0, chest=16.0, neck=18.0, head=14.0, twist=0.0, turn=0.0, wind=0.0)
TIP = dict(x=0.06, tilt=46.0, waist=14.0, chest=8.0, neck=4.0, head=-8.0, twist=6.0, turn=-20.0, wind=0.3)
LIE = dict(x=0.10, tilt=86.0, waist=2.0, chest=-2.0, neck=-6.0, head=-8.0, twist=8.0, turn=-56.0, nod=0.0, wind=0.0)


def knees(h, **kw):
    """Sinkt auf beide Knie; die Masse kommen aus dem Koerper."""
    thigh, shin = h.body.len['thigh'], h.body.len['shin']
    return dict(KNEES, z=thigh * 0.97 + 0.085 - h.hips, fr=(-shin * 0.97, 0.03, 66.0), fl=(-shin * 0.80, 0.03, 66.0), **kw)


def tip(h, **kw):
    thigh, shin = h.body.len['thigh'], h.body.len['shin']
    return dict(TIP, z=thigh * 0.80 + 0.085 - h.hips, fr=(-shin * 1.0 - 0.22, 0.03, 72.0), fl=(-shin * 0.85 - 0.22, 0.03, 72.0), **kw)


def lie(h, up=0.15, **kw):
    """Liegt auf dem Bauch: Huefte `up` ueber dem Boden, Beine gestreckt."""
    low = up - h.hips
    leg = h.body.len['thigh'] + h.body.len['shin']
    return dict(LIE, z=low, fr=(0.10 - leg * 0.97, 0.02, 78.0), fl=(0.10 - leg * 0.90, 0.02, 74.0), **kw)


# --- Roben und Staebe (Kleriker, Nekromant) ----------------------------------------------------------

def robe(k, b, st, mat, outer, hips=(0.180, 0.200), chest=(0.205, 0.250), cape=0.30, back=1.05, tone=None, rag=0.18, seed=5, hem=1.02, sleeves=0.34):
    """Lange Robe: Hemd, Rock bis zum Boden, Schulterueberwurf und Rueckenbahn aus `outer`. tone(count, char) -> Farbtoene."""
    w = b.of
    x, y, z = b.whole[0].T
    tone = tone or ash.folds
    torso = w['chest'] + w['waist'] + w['hips'] + w['neck'] + w['arm_l'] + w['arm_r'] + w['fore_l'] + w['fore_r']
    fold = np.sin(y * 40 + x * 26 + 3 * np.sin(z * 9))
    f = np.stack([0.7 * ramp(-fold, 0.3, 0.95), 0.4 * ramp(fold, 0.3, 0.95), 0 * z], 1)
    ash.garment(k, 'hemd', mat, b, (torso > 0.55) & (z > 1.0) & (np.abs(y) < 0.56 + 0.02 * np.sin(z * 70 + x * 40)), f, rounds=120, push=0.040)
    legs = sum(w[j + s] for j in ('thigh_', 'shin_') for s in 'lr') + w['hips'] + w['waist']
    ash.garment(k, 'hose', outer, b, (legs > 0.6) & (z < 1.20) & (z > 0.16), f, rounds=60, push=0.030)
    ash.garment(k, 'schuhe', 'leder', b, (sum(w[j + s] for j in ('shin_', 'foot_', 'toe_') for s in 'lr') > 0.5) & (z < 0.24), 0 * f, rounds=70, push=0.022)
    ash.drape(k, 'rock', mat, ash.around(k, 'hips', *hips, 0.06, 0.005, arc=(-179, 179)), hem, st, rows=24, cols=48, rag=rag, sway=0.05, tone=tone(27, 0.75), seed=seed, out=0.03)
    ash.drape(k, 'umhangv', outer, ash.around(k, 'chest', *chest, 0.20, 0.0, arc=(-96, 96)), cape, st, rows=14, cols=32, rag=0.35, sway=0.03, tone=tone(11, 0.85), seed=seed + 7, out=0.03)
    ash.drape(k, 'umhangh', outer, ash.around(k, 'chest', *chest, 0.20, 0.0, arc=(94, 266)), back, st, rows=24, cols=30, rag=rag + 0.10, sway=0.06, tone=tone(11, 0.80), seed=seed + 10, out=-0.07, holes=0.01)
    for s in 'rl':
        ash.sleeve(k, s, mat, st, long=sleeves, seed=20 + ord(s))
    return chest


def lead(k, h, p, grip2=0.34):
    """Pose mit Stab: p['staff'] = (x, y, z, Winkel) der rechten Hand, `two` = linke Hand darunter, `open` = linke Hand offen."""
    x, y, z, a = p['staff']
    a = math.radians(a)
    way = np.array([math.sin(a), 0.0, math.cos(a)])
    at = np.array([x, y, z])
    k.joints['stab'].location = tuple(at)
    k.rot('stab', math.degrees(a))
    q = dict(p)
    if p.get('hr') is None:
        q['hr'] = tuple(at + (-0.045, -0.02, 0.03))
    if p['two'] > 0.5:
        q['hl'] = tuple(at - way * grip2 + (-0.03, 0.03, 0.02))
    h.state['bound'] = p['fr'][1] > 0.05 and p['fl'][1] > 0.05
    k.ground = not h.state['bound']
    show(k, p)
    h.pose(q)


# --- Blutjaeger, Mensch und Bestie -------------------------------------------------------------------

def hat(k, wide=0.30, torn=False, lift=0.0, joint='head'):
    """Breitkrempiger Lederhut mit Band; torn = vorn und an der Seite ausgerissen."""
    import bpy
    n = 40
    a = np.radians(np.linspace(-180, 180, n + 1)[:-1])
    droop = lambda q, r: 0.128 + lift - 0.30 * max(0.0, r - 0.13) * (0.35 + 0.65 * abs(math.sin(q))) + 0.10 * max(0.0, r - 0.20) * math.cos(q)
    rng = np.random.default_rng(8)
    v, f = [], []
    rows = (0.105, 0.15, 0.20, 0.25, wide)
    for q in a:
        cut = 1.0
        if torn:
            cut = 1 - 0.60 * max(0.0, 1 - abs(q + 0.75) / 0.40) - 0.45 * max(0.0, 1 - abs(q - 0.5) / 0.30) - 0.45 * max(0.0, 1 - abs(q + 2.3) / 0.35) - 0.14 * rng.random()
        for r in rows:
            r = min(r, wide * cut)
            v.append((0.012 + r * math.cos(q) * 1.08, r * math.sin(q), droop(q, r)))
    m = len(rows)
    for i in range(n):
        for j in range(m - 1):
            p, q = i * m + j, ((i + 1) % n) * m + j
            f.append((p, p + 1, q + 1, q))
    me = bpy.data.meshes.new('krempe')
    me.from_pydata(v, [], f)
    o = bpy.data.objects.new('krempe', me)
    k.scene.collection.objects.link(o)
    o = k._finish(o, joint, 'hut', (0, 0, 0), (0, 0, 0), 0, 'krempe')
    for p in me.polygons:
        p.use_smooth = True
    o.modifiers.new('dick', 'SOLIDIFY').thickness = 0.014
    o.visible_shadow = False  # sonst verschwindet das Gesicht
    ash.plate(k, joint, 'hut', [(0.105 + lift, 0.136, 0.126, 0.010), (0.19 + lift, 0.120, 0.112, 0.004), (0.255 + lift, 0.112, 0.102, -0.004), (0.262 + lift, 0.070, 0.050, -0.004), (0.238 + lift, 0.010, 0.010, 0.0)], line='hutkopf', thick=0.012)
    ash.plate(k, joint, 'band', [(0.125 + lift, 0.140, 0.130, 0.010), (0.165 + lift, 0.134, 0.124, 0.007)], line='hutband', thick=0.012)


def ropes(k, name, mat, starts, st, key, radius=0.022, links=16, seed=4, base=0.0, lit=None):
    """Blutstraenge aus dem Ruecken: starts = (Weltpunkt-f(), Richtung (x, y, z), Laenge); Laenge waechst mit st[key]."""
    rng = np.random.default_rng(seed)
    shift = rng.random(len(starts))
    t = np.linspace(0, 1, links)

    def points():
        out = []
        for (at, way, long), s in zip(starts, shift):
            p, way = np.array(at()), unit(np.array(way, float))
            long = long * (base + st.get(key, 0.0)) + 0.002
            swing = 0.22 * long * t[:, None] * np.stack([np.sin(2 * math.pi * (st['phase'] + s - 0.9 * t)), np.cos(2 * math.pi * (s - 0.7 * t)), 0.6 * np.cos(2 * math.pi * (st['phase'] + s - 1.1 * t))], 1)
            out.append(p + way * long * t[:, None] + swing + np.array([-0.5 * st.get('wind', 0.0), 0, -0.25]) * long * t[:, None] ** 2)
        return np.array(out)
    return Strands(k, name, mat, points, radius, tip=0.10, taper=1.5)
