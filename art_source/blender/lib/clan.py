"""Clans des Nordens: Fell, dunkles Leder, schwarzer Stahl, Baerte und Zoepfe, Schieferblau als einzige Farbe. Klar anders als Ziraels Sandweiss."""
import math

import bpy
import numpy as np

import ash
import corpse
import gear
import grasp
import hero
import person
import surface
import void
from body import Strands
from skin import unit

FINE = ('fell', 'kragen', 'brett', 'rand', 'niete', 'bemalung', 'helm')
QUIET = ('fell', 'kragen', 'fuge', 'niete', 'bemalung')


def fur(k, name, joint, st, rows, arc, count, long, radius=0.015, seed=4):
    """Fellbesatz: Buescheln, die von Ringen um ein Gelenk haengen; rows = (z, Radius x, Radius y)."""
    rng = np.random.default_rng(seed)
    roots = []
    for z, rx, ry in rows:
        for a in np.radians(np.linspace(arc[0], arc[1], count) + rng.normal(0, 3, count)):
            roots.append((corpse.on(k, joint, (rx * math.cos(a), ry * math.sin(a), z + rng.normal(0, 0.008))), long * rng.uniform(0.7, 1.2), rng.random()))
    return corpse.shreds(k, name, 'fell', roots, st, radius=radius, links=6, flat=0.75)


def pelt(k, name, b, deep, long, gap=0.021, r=0.013, seed=6, side=0):
    """Fellkragen auf der Haut der Schultern, bis `deep` unter den Halsansatz; liegt ueber dem Wams. side = 1 / -1: nur ueber der linken / rechten Schulter."""
    rng = np.random.default_rng(seed)
    x, y, z = b.v.T
    neck = b.head_of('neck')[2]
    root = b.roots((b.of['head'] < 0.2) & (z > neck - deep - 0.05 * np.cos(9 * y)) & (np.abs(y) < 0.25) & (z < neck + 0.05) & ((y * side > -0.015) if side else True), gap)
    n = b.n[b.near(root, 1)[0][:, 0]]
    way = unit(n * 0.45 + [0, 0, -0.9] + np.stack([0 * n[:, 0], 0.7 * np.sign(root[:, 1]) * np.abs(n[:, 1]), 0 * n[:, 0]], 1) + rng.normal(0, 0.16, n.shape))
    size = long * rng.uniform(0.7, 1.25, len(root))
    t = np.linspace(0, 1, 6)[None, :, None]
    p = root[:, None] + n[:, None] * (0.034 + 0.030 * np.sin(math.pi * t)) + way[:, None] * t * size[:, None, None]
    w = np.repeat(b.weights(root), 6, 0)
    return Strands(k, name, 'fell', lambda: b.deform(p.reshape(-1, 3), w).reshape(p.shape), r, flat=0.7, tip=0.2, taper=1.6)


def mats(k, hair=('#5b3d25', '#20130b', '#9a7048'), pelt_=('#6f6357', '#251d18', '#b9ad9c'), cloth=('#3f5264', '#141c25', '#7189a0')):
    surface.studio(k, sky='#93a0b4')
    surface.cloth(k, 'wams', '#3a332d', '#14100d', '#5e5348', soil=0)
    surface.cloth(k, 'hose', '#3d342c', '#17110d', '#61543f', soil=0.5)
    surface.cloth(k, 'tuch', *cloth, second='#a9a294', soil=0.4)
    surface.leather(k, 'leder', '#4a3020', '#180d07', '#80593a')
    surface.leather(k, 'sohle', '#241a14', '#0d0906', '#43342a')
    surface.locks(k, 'fell', *pelt_)
    surface.locks(k, 'haar', *hair)
    surface.mail(k, 'kette', ring='#8e939b')
    surface.steel(k, 'stahl', '#5c6067', '#241f1e', '#c9ced4', amount=0.6)
    surface.steel(k, 'kante', '#868a90', '#35302e', '#eceff0', dents=0.2, scale=12)
    surface.steel(k, 'klinge', '#a9adb3', '#403c3c', '#ffffff', dents=0.15, amount=0.4)
    surface.wood(k, 'brett', '#6d4c2d', '#231409', '#a27a4c', grain=(0.07, 1, 1))
    surface.wood(k, 'holz', '#6f4c2e', '#25150a', '#a87e50')
    k.soft('knochen', '#c3b497', '#5a4a36', light='#efe6cf', rough=0.5, spec=0.3)
    k.soft('auge', '#35424c', '#0f1519')
    k.soft('fuge', '#1d120b', '#0a0604')
    k.soft('balg', *pelt_[:2], light=pelt_[2], rough=0.9, bump=(40, 0.5))


def build(k, size=1.0, skin=('#c08d6e', '#5d3a2c', '#e9bd9c'), hair=None, pelt_=None, cloth=None, arms='wams', chest='leder', collar=0.13, long=0.10, beard=0.07,
          head='haar', sides=0.22, back=0.26, skirt=True, right='griff', left='griff', paint=None, kind=person.Person, bracers='leder', belt=0.0, mark='#22384c', stuff=None):
    """arms: 'nackt', 'wams' oder 'kette'; chest: Material des Harnischs oder None (blosse Brust); collar = Tiefe des Fellkragens (0 = keiner);
    head: 'haar', 'helm', 'voll' (geschlossener Helm) oder 'wolf'; paint(b) -> Bemalung 0..1 je Hautpunkt, mark = ihre Farbe; stuff(k) ueberschreibt Stoffe, bevor etwas gebaut wird."""
    h = person.make(k, size=size, skin=skin[0], shade=skin[1], light=skin[2], kind=kind)
    hero.skin(k, *skin, dead=mark)  # zweite Hautfarbe = Bemalung
    mats(k, **{n: v for n, v in (('hair', hair), ('pelt_', pelt_), ('cloth', cloth)) if v})
    if stuff:
        stuff(k)
    b, st = h.body, h.state
    s = b.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, right, left)
    b.tone[:, 2] = paint(b) if paint else 0.0
    bare = sum(b.of[j + q] for j in (('arm_', 'fore_', 'hand_') if arms == 'nackt' else ('hand_',)) for q in 'lr') > 0.4
    if chest is None:
        bare |= (b.of['chest'] + b.of['waist'] + b.of['hips'] > 0.4)
    person.face(k, h, keep=bare)
    if head != 'voll':
        person.gaze(k, h, 'auge', 0.42)
    if beard:
        gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0080 if beard > 0.08 else 0.0062), beard, r=0.0062 if beard > 0.08 else 0.0046, back=-0.22 if beard > 0.08 else -0.08, down=1.0, wave=0.008), 6)
    if head == 'haar':
        gear.mane(k, h, 'haar', sides=sides, back=back, cap=0.12, loose=26, swept=0.9)
    elif head == 'helm':
        helm(k, h)
        gear.tint(hero.hair(k, 'nacken', 'haar', b, st, _nape(b), back, r=0.0095, back=0.10, down=1.0, wave=0.016, curl=0.014, seed=9), 3)
    elif head == 'voll':
        great_helm(k, h)
    elif head == 'wolf':
        wolf(k, h)
    person.coat(k, h, 'kette' if arms == 'kette' else 'wams', 'hose', None, sleeves=arms != 'nackt') if chest else trousers(k, h)
    gear.boots(k, h, 'leder', 'sohle', top=0.82, cuff=None, straps='sohle')
    for q in 'lr':  # Fellstulpe am Stiefel
        fur(k, 'fell_s' + q, 'shin_' + q, st, [(-0.055 * s, 0.092 * s, 0.088 * s)], (-180, 180), 44, 0.085 * s, radius=0.0085, seed=ord(q))
    if chest:
        person.cuirass(k, h, 'brust', chest, hips + 0.12 * s, neck - 0.02)
    if collar:
        gear.tint(pelt(k, 'kragen', b, collar, long, gap=0.0110, r=0.0060), 8)
    if skirt:
        ash.drape(k, 'schurz', 'tuch', ash.around(k, 'hips', 0.180 * s, 0.205 * s, 0.05, 0.0, arc=(-178, 178)), 0.42 * s, st, rows=20, cols=70, rag=0.22, sway=0.03, tone=ash.folds(13, 0.98, lambda u, t: np.abs(t - 0.86) < 0.03), out=0.04, seed=3)
    fur(k, 'fellschurz', 'hips', st, [(0.060, (0.198 if chest else 0.178) * s - belt, (0.222 if chest else 0.200) * s - belt), (0.015, 0.203 * s, 0.228 * s)], (-180, 180), 110, 0.13 * s, radius=0.009)
    waist = (0.190 if chest else 0.168) - belt
    k.ring('hips', 'leder', (0.005, 0, 0.090), waist * s, 0.027 if chest else 0.034, line='guertel')
    k.box('hips', 'kante', ((waist + 0.032) * s, 0, 0.090), (0.016, 0.075, 0.070), bevel=0.006, line='schnalle')
    k.box('hips', 'leder', ((waist + 0.038) * s, 0, 0.090), (0.016, 0.042, 0.038), bevel=0.003, line='schnalle_i')
    for q in 'lr':
        if bracers:
            ash.plate(k, 'fore_' + q, bracers, [(-0.05 * s, 0.075 * s, 0.073 * s), (-0.23 * s, 0.056 * s, 0.054 * s)], line='schiene' + q, trim='kante' if bracers == 'stahl' else 'sohle', trim_r=0.007)
            fur(k, 'fell_a' + q, 'fore_' + q, st, [(-0.020 * s, 0.080 * s, 0.078 * s)], (-180, 180), 40, 0.055 * s, radius=0.007, seed=ord(q))
    return h


def trousers(k, h):
    """Nur die Hose aus person.coat."""
    b, w = h.body, h.body.of
    leg = sum(w[j + s] for j in ('thigh_', 'shin_') for s in 'lr') + w['hips']
    ash.garment(k, 'hose', 'hose', b, (leg > 0.5) & (b.v[:, 2] < b.head_of('hips')[2] + 0.10), None, rounds=14, push=0.016)


def _wolf_hair(k, s):
    """Kurzes Fell auf Schaedel und Schnauze, von der Nase nach hinten gestrichen."""
    rng, spots = np.random.default_rng(7), []
    for x, r, rx, rz, count in ((0.0, 0.112, 1.15, 0.72, 420), (0.130, 0.060, 1.55, 0.62, 150)):
        for _ in range(count):
            u, a = rng.uniform(-0.95, 0.95), rng.uniform(-0.15, math.pi + 0.15)
            q = math.sqrt(1 - u * u)
            spots.append(((x * s + r * rx * u * s, r * q * math.cos(a) * s, r * rz * q * math.sin(a) * s), 0.034 + 0.030 * (0.10 - min(x + r * u, 0.10)) / 0.10))
    t = np.linspace(0, 1, 5)

    def points():
        m = np.array(k.joints['wolf'].matrix_world)
        out = []
        for p, long in spots:
            p = np.array(p)
            n = unit(p * [0.6, 1, 1.2])
            q = p + np.outer(t, [-1.0, 0, 0]) * long + np.outer(np.sin(t * 2.6), n) * 0.008
            out.append(q @ m[:3, :3].T + m[:3, 3])
        return np.array(out)
    gear.tint(Strands(k, 'fell_w', 'fell', points, 0.0062, flat=0.7, tip=0.2, taper=1.6), 5)


def _nape(b):
    r = b.roots(b.scalp, 0.0150, seed=5)
    return r[r[:, 0] < b.head_of('head')[0]]


def eye_at(h):
    b = h.body
    return (b.bone['eye_l'][0] + b.bone['eye_r'][0]) / 2 - b.head_of('head')


def dome(k, h, r, mat='stahl'):
    s, e = h.body.size, eye_at(h)
    k.joint('helm', 'head', (e[0] - 0.088 * s, 0, e[2] + 0.045 * s))
    q = np.radians(np.linspace(0, 88, 9))
    ash.plate(k, 'helm', mat, [(r * 1.05 * math.sin(a), r * 1.07 * math.cos(a) ** 0.85, r * math.cos(a) ** 0.85) for a in q], line='helm')
    for a in (0, 90, 180, 270):  # Spangen
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        ash.wulst(k, 'helm', 'kante', [(r * 1.09 * math.cos(v) ** 0.85 * c, r * 1.02 * math.cos(v) ** 0.85 * d, r * 1.07 * math.sin(v)) for v in q], 0.0085, line='helmspange%d' % a)


def helm(k, h):
    """Spangenhelm mit Fellrand und Brillenschutz."""
    s = h.body.size
    r = 0.133 * s
    dome(k, h, r)
    ash.plate(k, 'helm', 'kante', [(-0.010 * s, r * 1.12, r * 1.05), (0.026 * s, r * 1.10, r * 1.03)], line='helmreif')
    k.box('helm', 'kante', (r * 1.13, 0, -0.045 * s), (0.016, 0.024 * s, 0.095 * s), bottom=(1, 1.3), rot=(0, 4, 0), bevel=0.004, line='nase')
    fur(k, 'fell_h', 'helm', h.state, [(0.022 * s, r * 1.10, r * 1.05)], (62, 298), 46, 0.075 * s, radius=0.0085, seed=2)


def great_helm(k, h):
    """Geschlossener schwarzer Helm mit Sehschlitz und Wangenplatten."""
    s = h.body.size
    r = 0.140 * s
    dome(k, h, r)
    k.soft('schlitz', '#060607', '#020202')
    ash.plate(k, 'helm', 'stahl', [(-0.20 * s, r * 0.98, r * 0.86), (-0.11 * s, r * 1.13, r * 1.00), (-0.060 * s, r * 1.15, r * 1.04)], line='maske', trim='kante', trim_r=0.008, beak=0.16)
    ash.plate(k, 'helm', 'schlitz', [(-0.070 * s, r * 1.06, r * 1.0), (0.0, r * 1.06, r * 1.0)], line='schlitz')
    ash.plate(k, 'helm', 'kante', [(-0.022 * s, r * 1.15, r * 1.06), (0.026 * s, r * 1.12, r * 1.04)], line='helmreif', beak=0.10)
    k.box('helm', 'kante', (r * 1.17, 0, -0.045 * s), (0.018, 0.026 * s, 0.080 * s), bevel=0.004, line='nase')
    gear.rivets(k, 'helm', 'kante', -0.135 * s, r * 1.10, r * 0.97, (-75, -50, -25, 25, 50, 75), 0.008)
    fur(k, 'fell_h', 'helm', h.state, [(-0.170 * s, r * 1.05, r * 1.0)], (70, 290), 50, 0.11 * s, radius=0.009, seed=2)


def wolf(k, h):
    """Wolfskopf als Haube: Schnauze ueber der Stirn, Ohren, Fell in den Nacken."""
    b, st = h.body, h.state
    s, e = b.size, eye_at(h)
    gear.tint(person.crop(k, 'fell', b, b.roots(b.scalp, 0.0100), 0.085, 0.0090, 0.9, 0.5), 1)
    k.joint('wolf', 'head', (e[0] - 0.080 * s, 0, e[2] + 0.120 * s))
    k.ball('wolf', 'balg', (0.0, 0, 0.005), 0.112 * s, scale=(1.15, 0.98, 0.72), line='balg')
    k.ball('wolf', 'balg', (0.130 * s, 0, -0.010 * s), 0.060 * s, scale=(1.55, 0.90, 0.62), rot=(0, 16, 0), line='balg')
    _wolf_hair(k, s)
    k.ball('wolf', 'sohle', (0.220 * s, 0, -0.024 * s), 0.021 * s, scale=(0.9, 1.1, 0.8), line='nase_w')
    for y in (-1, 1):
        void.rod(k, 'wolf', 'balg', (-0.030 * s, y * 0.070 * s, 0.050 * s), (-0.055 * s, y * 0.100 * s, 0.165 * s), 0.040 * s, 0.003, line='fellohr%d' % y, verts=8)
        k.ball('wolf', 'fuge', (0.082 * s, y * 0.046 * s, 0.034 * s), 0.013 * s, line='auge_w')
        for i in range(3):  # Reisszaehne vor der Stirn
            x = (0.200 - 0.035 * i) * s
            void.rod(k, 'wolf', 'knochen', (x, y * 0.036 * s, -0.036 * s), (x + 0.004, y * 0.040 * s, (-0.082 if i == 0 else -0.062) * s), 0.0085 * s, 0.001, line='zahn')
    fur(k, 'fell_n', 'head', st, [(e[2] + 0.02 * s, 0.10 * s, 0.112 * s), (e[2] + 0.07 * s, 0.11 * s, 0.118 * s), (e[2] - 0.04 * s, 0.09 * s, 0.10 * s)], (75, 285), 46, 0.20 * s, radius=0.0100, seed=2)


# --- Waffen -------------------------------------------------------------------------------------

def axe_head(k, joint, z, reach=0.20, high=0.15, mat='klinge', back=False, x=0.0):
    """Axtblatt nach +x (back = nach -x), `high` = halbe Hoehe der Schneide."""
    q = np.linspace(-1, 1, 17)
    far = reach * (1 - 0.22 * q ** 2)
    near = np.clip((np.abs(q) - 0.34) / 0.66, 0, 1) ** 0.6 * reach * 0.62
    o = ash.blade(k, joint, mat, np.stack([0 * q, q * high * (1 - 0.0 * q)], 1), np.stack([-near, far], 1), thick=0.020, loc=(x, 0, z), rot=(0, 0, 180 if back else 0), line='klinge%d' % back, seed=5 + back)
    for p in o.data.polygons:
        p.use_smooth = True


def axe(k, joint, long=0.70, grip=0.10, reach=0.17, high=0.12, double=False, spike=True, r=0.018):
    """Axt mit Stiel laengs z: von -grip bis `long`, Blatt am oberen Ende."""
    z = long - high * 0.72
    void.rod(k, joint, 'holz', (0, 0, -grip), (0, 0, long), r, r * 0.95, line='stiel', verts=10)
    k.box(joint, 'stahl', (0, 0, z), (0.070, 0.050, high * 0.75), bevel=0.010, line='tuelle')
    axe_head(k, joint, z, reach, high)
    if double:
        axe_head(k, joint, z, reach * 0.92, high * 0.92, back=True)
    elif spike:
        void.rod(k, joint, 'stahl', (-0.03, 0, z), (-0.115, 0, z - 0.01), 0.024, 0.004, line='dorn')
    for i in range(4):
        k.ring(joint, 'leder', (0, 0, -0.05 + 0.035 * i), r, 0.0050, rot=(0, 16, 0), line='heft')
    k.ring(joint, 'stahl', (0, 0, -grip + 0.01), r, 0.008, line='zwinge')


def round_shield(k, r=0.40, joint='schild', paint='tuch', parts=4):
    """Rundschild aus Brettern, Felder abwechselnd bemalt."""
    k.joint(joint, 'root', (0, 0, 1))
    k.cyl(joint, 'brett', (0, 0, 0), r, 0.045, rot=(0, 90, 0), verts=40, line='schild')
    if paint:
        for i in range(0, parts, 2):
            a = np.linspace(2 * math.pi * i / parts, 2 * math.pi * (i + 1) / parts, 12)
            pts = [(0.0, 0.0)] + [(0.95 * r * math.cos(v), 0.95 * r * math.sin(v)) for v in a]
            me = bpy.data.meshes.new('bemalung')
            me.from_pydata([(0.0255, y, z) for y, z in pts], [], [tuple(range(len(pts)))])
            o = bpy.data.objects.new('bemalung', me)
            k.scene.collection.objects.link(o)
            k._finish(o, joint, paint, (0, 0, 0), (0, 0, 0), 0, 'bemalung')
    for y in np.linspace(-0.7, 0.7, 5) * r:
        z = math.sqrt(r * r - y * y) * 0.92
        void.rod(k, joint, 'fuge', (0.026, y, -z), (0.026, y, z), 0.005, line='fuge')
    k.ring(joint, 'stahl', (0.008, 0, 0), r, 0.028, rot=(0, 90, 0), line='rand')
    for i in range(12):
        a = 2 * math.pi * i / 12
        k.ball(joint, 'kante', (0.036, r * math.cos(a), r * math.sin(a)), 0.016, line='niete')
    k.ring(joint, 'stahl', (0.028, 0, 0), 0.30 * r, 0.016, rot=(0, 90, 0), line='buckelring')
    k.ball(joint, 'stahl', (0.030, 0, 0), 0.24 * r, scale=(0.8, 1, 1), line='buckel')
    back_grip(k, joint)


def tower_shield(k, high=0.95, wide=0.58, joint='schild'):
    """Hoher Setzschild nach Groms Bild: dunkle Bohlen im genieteten Stahlrahmen, runder Buckel."""
    k.joint(joint, 'root', (0, 0, 1))
    y, z = wide / 2, high / 2
    rim = [(-y, -z * 0.72), (-y * 0.55, -z), (y * 0.55, -z), (y, -z * 0.72), (y, z * 0.86), (y * 0.40, z), (-y * 0.40, z), (-y, z * 0.86)]
    ash.slab(k, joint, 'brett', rim, 0.0, 0.045, line='schild')
    for v in np.linspace(-0.6, 0.6, 4) * y:
        void.rod(k, joint, 'fuge', (0.026, v, -z * 0.9), (0.026, v, z * 0.9), 0.005, line='fuge')
    for (y0, z0), (y1, z1) in zip(rim, rim[1:] + rim[:1]):
        void.rod(k, joint, 'stahl', (0.010, y0, z0), (0.010, y1, z1), 0.034, line='rand', verts=8)
        k.ball(joint, 'kante', (0.040, (y0 + y1) / 2, (z0 + z1) / 2), 0.016, line='niete')
        k.ball(joint, 'kante', (0.042, y0, z0), 0.017, line='niete')
    for z0 in (-0.34, 0.36):
        k.box(joint, 'stahl', (0.028, 0, z0 * high), (0.016, wide * 0.98, 0.062), bevel=0.004, line='band%d' % (z0 > 0))
        for v in (-0.6, -0.2, 0.2, 0.6):
            k.ball(joint, 'kante', (0.040, v * y, z0 * high), 0.013, line='niete')
    k.ring(joint, 'stahl', (0.028, 0, 0), 0.145, 0.020, rot=(0, 90, 0), line='buckelring')
    k.ball(joint, 'stahl', (0.028, 0, 0), 0.115, scale=(0.75, 1, 1), line='buckel')
    back_grip(k, joint)


def back_grip(k, joint):
    k.joint('griff', joint, (-0.085, 0, 0))
    k.rot('griff', 0, roll=90)
    void.rod(k, 'griff', 'leder', (0, 0, -0.12), (0, 0, 0.12), 0.018, line='heft_s')


def pauldrons(k, h, mat='stahl', r=0.116, count=2, trim='kante'):
    s = h.body.size
    for q, y in (('l', 1), ('r', -1)):
        k.ball('arm_' + q, mat, (0, y * 0.020, 0.045), r * s, scale=(1, 1, 0.74), rot=(y * -14, 0, 0), line='schulter' + q)
        for i in range(count):
            ash.plate(k, 'arm_' + q, mat, [(-0.030 - 0.055 * i, (r + 0.007 - 0.008 * i) * s, (r + 0.005 - 0.008 * i) * s), (0.035 - 0.055 * i, (r - 0.012) * s, (r - 0.014) * s)], loc=(0, y * 0.018, 0), rot=(y * -12, 0, 0),
                      line='geschiebe%d%s' % (i, q), trim=trim, trim_rows=(0,), trim_r=0.008)
        gear.rivets(k, 'arm_' + q, 'kante', -0.010, (r + 0.007) * s, (r + 0.005) * s, range(-150, 180, 40), 0.0085, (0, y * 0.018, 0), (y * -12, 0, 0))


def straps(k, h, off=0.050, mat='leder', cross=True):
    """Schraeger Riemen mit Schnalle ueber der Brust."""
    neck = h.body.head_of('neck')[2]
    front, t = gear.Front(h, off), np.linspace(0, 1, 14)
    for y in ((-1, 1) if cross else (-1,)):
        front.line(k, 'riemen%d' % y, mat, np.stack([y * (0.17 - 0.33 * t), neck - 0.09 - 0.34 * t], 1), 0.020, flat=0.35, tip=1.0, steps=30)
    front.buckle(k, 'schnalle_r', 'kante', (-0.010, neck - 0.270), 45, wide=0.026, high=0.034)
    return front


def scales(k, h, mat, low, high, wide=0.17, size=1.0, off=0.044, name='schuppe'):
    """Schuppenpanzer auf der Vorderseite des Rumpfs: versetzte Reihen von low bis high (z in Ruhehaltung), jede Schuppe unten spitz."""
    front, b = gear.Front(h, off), h.body
    dy, dz, links = 0.050 * size, 0.043 * size, 6
    y, z = [], []
    for i, z0 in enumerate(np.arange(low, high, dz)):
        for y0 in np.arange(-wide, wide + 0.001, dy) + (dy / 2 if i % 2 else 0):
            y.append(np.full(links, y0))
            z.append(z0 + np.linspace(0.6, -0.75, links) * dz)
    y, z = np.array(y), np.array(z)
    p, n = front.at(y.ravel(), z.ravel())
    p = p + n * np.tile(np.linspace(-0.006, 0.010, links), len(y))[:, None]  # unten abstehend: die Reihen liegen uebereinander
    w = b.weights(p)
    move = lambda q: b.deform(q, w).reshape(len(y), links, 3)
    return Strands(k, name, mat, lambda: move(p), 0.0285 * size, flat=0.20, tip=0.25, outward=lambda: move(p + n * 0.05) - move(p), sides=8, taper=5.0)


def fur_rim(k, name, joint, roots, ways, long, r=0.0085, seed=3):
    """Pelzrand entlang beliebiger Punkte eines Gelenks (Kapuze, Aermel), Buescheln zeigen nach `ways`."""
    import demon
    return gear.tint(demon.tongues(k, name, 'fell', joint, np.asarray(roots, float), unit(np.asarray(ways, float)), long, r, seed=seed, rise=-0.25), seed)
