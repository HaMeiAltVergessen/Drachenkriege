"""Azar: Leinen, Seide und rote Kapuzen, Lamellenpanzer, Turbanhelme mit Kettenschleier, krumme Klingen; persisch, die Glutklingen mit einem Hauch Samurai.
Keine Kreuze. Aufbau der Figuren wie clan.py, Haende ueber grasp."""
import math

import numpy as np

import ash
import clan
import corpse
import gear
import grasp
import hero
import person
import surface
import void
from body import Strands
from skin import unit

FINE = ('schuppe', 'lamelle', 'perle', 'zeichen', 'muster', 'stola', 'niete', 'maske', 'helm', 'rand')
QUIET = ('schuppe', 'lamelle', 'perle', 'zeichen', 'muster', 'niete')
BROWN = ('#a5714f', '#4a2a1c', '#d6a57e')
DARK = ('#7a4e36', '#301a11', '#ab7a59')
BLACK = ('#1d1917', '#070505', '#544a44')


def paint(glow=(), halo=0.5, fine=(), quiet=(), **kw):
    return surface.brush(glow=glow, halo=halo, fine=FINE + tuple(fine), quiet=QUIET + tuple(quiet), **kw)


def mats(k, hair=BLACK, **over):
    """Alle Stoffe; over = name: (Farbe, Schatten, Licht) ueberschreibt Tuch, Leder und Metall."""
    get = lambda n, *d: over.get(n, d)
    surface.studio(k, key=4.9, sky='#a3a0a8', ground='#5c3220')
    cloth = dict(hemd=('#a8957a', '#4b3c2c', '#dccdb0'), hose=('#4a3a2e', '#1b130e', '#77614c'), tuch=('#8d7350', '#3a2a1a', '#c4a87e'), rot=('#73181f', '#25060a', '#a5343b'), stola=('#cdbb94', '#6a5838', '#f2e6c6'), dunkel=('#2c2628', '#0c090a', '#57494c'))
    for n, d in cloth.items():
        surface.cloth(k, n, *get(n, *d), second='#8a1a1c' if n == 'stola' else '#c79a3e' if n in ('rot', 'dunkel') else None, dirt='#6a3a26', soil=0.0 if n == 'hemd' else 0.35)
    for n, d in dict(leder=('#57331f', '#1d0f07', '#8f6038'), sohle=('#2b1d15', '#0e0906', '#4d3a2c')).items():
        surface.leather(k, n, *get(n, *d))
    for n, d, kw in (('stahl', ('#5f6065', '#2c201b', '#c8c6c2'), dict(amount=0.6)), ('kante', ('#8d8579', '#3a2c22', '#efe4d0'), dict(dents=0.2, scale=12)), ('klinge', ('#a9abb0', '#4a403c', '#ffffff'), dict(dents=0.12, amount=0.35)),
                     ('gold', ('#c8963e', '#5b3814', '#ffe3a0'), dict(dents=0.2, scale=12)), ('bronze', ('#8c6334', '#35200e', '#d3a466'), dict(dents=0.3, scale=12))):
        surface.steel(k, n, *get(n, *d), **kw)
    surface.locks(k, 'haar', *hair)
    surface.mail(k, 'kette', ring='#8f8b86')
    surface.wood(k, 'holz', '#63402a', '#21110a', '#9a6e48')
    k.soft('auge', '#3c2a1c', '#150d08')
    k.soft('sehne', '#c9b78e', '#5c4f36')
    k.soft('feder', '#b9a98e', '#54462f', light='#efe6d0', rough=0.8)
    k.soft('knochen', '#c8b896', '#5d4b36', light='#f0e6cd', rough=0.5, spec=0.3)
    k.soft('blut', '#7d1214', '#2b0506', light='#b93a34', rough=0.25, spec=0.6)
    k.soft('schlitz', '#070506', '#020202')


def cuts(b, parts, count, seed=8, long=(0.025, 0.055), wide=0.0042, down=1.0):
    """Schnitte oder Narben auf den Gelenken `parts` (0..1 je Hautpunkt), nur wo die Haut nach vorn oder zur Kamera zeigt."""
    rng, out = np.random.default_rng(seed), np.zeros(len(b.v))
    w = sum(b.of[p] for p in parts)
    own = np.where((w > 0.6) & (b.n[:, 0] * 0.7 - b.n[:, 1] * 0.5 > 0.1))[0]
    for i in rng.choice(own, count):
        p, d = b.v[i], rng.normal(0, 1, 3) * [0.5, 0.8, down]
        d = d / np.linalg.norm(d) * rng.uniform(*long)
        u = np.clip((b.v - p) @ d / (d @ d), 0, 1)
        out = np.maximum(out, np.clip(1.6 - np.linalg.norm(b.v - p - u[:, None] * d, axis=1) / wide, 0, 1))
    return out


def face_cuts(h, lines, wide=0.0036):
    """Gesetzte Schnitte im Gesicht: lines = ((y0, z0), (y1, z1)) neben der Augenmitte."""
    b = h.body
    e, at = clan.eye_at(h), b.head_of('head')
    out = np.zeros(len(b.v))
    own = (b.of['head'] > 0.5) & (b.v[:, 0] > at[0])
    p = b.v[:, 1:] - [0, at[2] + e[2]]
    for a, c in lines:
        a, c = np.array(a) * b.size, np.array(c) * b.size
        u = np.clip((p - a) @ (c - a) / ((c - a) @ (c - a)), 0, 1)
        out = np.maximum(out, np.clip(1.5 - np.linalg.norm(p - a - u[:, None] * (c - a), axis=1) / wide, 0, 1))
    return out * own


CUTS = (((-0.055, 0.075), (-0.045, 0.040)), ((-0.015, 0.060), (0.020, 0.085)), ((0.045, 0.070), (0.015, 0.035)), ((-0.022, -0.020), (0.020, -0.018)), ((-0.062, -0.022), (-0.045, -0.060)), ((0.060, -0.022), (0.044, -0.055)), ((-0.030, -0.030), (-0.036, -0.062)))


def build(k, size=1.0, skin=BROWN, hair=BLACK, kind=person.Person, mark='#8c1c1c', tone=None, top='hemd', legs='hose', sleeves=True, cut=None, right='griff', left='griff', bare=('hand_',), gaze=('auge', 0.42),
          beard=0.0, shave=0.0, mane=None, boots='leder', boot_top=0.82, stuff=None, **over):
    """Mensch aus Azar mit Haut, Haar, Hemd, Hose, Stiefeln. tone(h) -> Male in der Farbe `mark`; bare = sichtbare Armteile; mane = Werte fuer gear.mane (None = kahl); stuff(k) ueberschreibt Stoffe."""
    h = person.make(k, size=size, skin=skin[0], shade=skin[1], light=skin[2], kind=kind)
    hero.skin(k, *skin, dead=mark)
    mats(k, hair, **over)
    if stuff:
        stuff(k)
    b, st = h.body, h.state
    grasp.fingers(b, right, left)
    b.tone[:, 2] = tone(h) if tone else 0.0
    shade = np.maximum(shave * b.beard, (0.0 if mane else 0.42) * np.clip(b.hairy, 0, 1) * (b.beard < 0.5))  # Bartschatten, geschorener Kopf
    b.tone[:, 0], b.tone[:, 1] = np.maximum(b.tone[:, 0], shade), b.tone[:, 1] * (1 - 0.8 * np.clip(shade, 0, 1))
    show = sum(b.of[j + q] for j in bare for q in 'lr') > 0.45
    if cut is not None:
        show |= cut(b)
    person.face(k, h, keep=show)
    if gaze:
        person.gaze(k, h, *gaze)
    if 0 < beard <= 0.05:  # kurzer Bart liegt an
        gear.tint(person.crop(k, 'haar', b, b.roots(b.beard > 0.5, 0.0048), beard, 0.0042, -0.10, 1.0, seed=4), 6)
        beard = 0.0
    for long, r, seed in ((beard, 0.0060 if beard > 0.08 else 0.0046, 6),):
        if long:
            gear.tint(hero.hair(k, 'bart', 'haar', b, st, b.roots(b.beard > 0.5, 0.0078 if long > 0.08 else 0.0060 if long > 0.02 else 0.0046), long, r=r, back=-0.20 if long > 0.08 else -0.10, down=1.0, wave=0.007), seed)
    if mane:
        gear.mane(k, h, 'haar', **mane)
    if top:
        person.coat(k, h, top, legs, None, sleeves=sleeves, cut=cut(b) if cut is not None else None)
    if boots:
        gear.boots(k, h, boots, 'sohle', top=boot_top, straps='sohle')
    return h


def robe(k, h, mat, long=0.95, rx=0.170, ry=0.190, z=0.08, arc=(-179, 179), rag=0.08, out=0.02, seed=5, count=21, border=None, name='rock', holes=0.0, sway=0.05, flare=0.55):
    """Rock aus Tuch ab der Huefte, wird nach unten weiter (flare); border = Stellen (0..1) mit Zierstreifen in der zweiten Farbe."""
    s = h.body.size
    stain = (lambda u, t: sum((np.abs(t - q) < 0.010).astype(float) for q in border)) if border else None
    part = ash.drape(k, name, mat, ash.around(k, 'hips', rx * s, ry * s, z, 0.0, arc=arc), long * s, h.state, rows=60, cols=110, rag=rag, sway=sway, tone=ash.folds(count, 0.99, stain), out=out, seed=seed, holes=holes)
    old = part.points

    def points():
        p = old()
        c = np.array(k.joints['hips'].matrix_world.translation)
        q = np.clip((c[2] + z - p[..., 2]) / (0.95 * s), 0, 1)[..., None]
        p[..., :2] = c[:2] + (p[..., :2] - c[:2]) * (1 + flare * q ** 0.8)
        return p
    part.points = points
    return part


def cape(k, h, mat, long=1.15, arc=(66, 294), rag=0.25, out=-0.14, seed=8, rx=0.170, ry=0.235, z=0.245, border=None, holes=0.0, name='umhang'):
    s = h.body.size
    stain = (lambda u, t: sum((np.abs(t - q) < 0.010).astype(float) for q in border)) if border else None
    return ash.drape(k, name, mat, ash.around(k, 'chest', rx * s, ry * s, z * s, -0.02, arc=arc), long * s, h.state, rows=56, cols=90, rag=rag, sway=0.08, tone=ash.folds(13, 0.99, stain), out=out, seed=seed, holes=holes)


def mantle(k, h, mat, deep=0.20, push=0.064, rag=0.05, name='schultertuch', wide=0.34, seed=4, tone=None):
    """Tuch, das auf Schultern und Oberarmen aufliegt (am Koerper abgeformt), Saum unregelmaessig."""
    b = h.body
    x, y, z = b.v.T
    neck = b.head_of('neck')[2]
    hem = neck - deep * b.size * (1 - 0.35 * np.cos(np.arctan2(y, x) * 2) * 0.6) + rag * ash.cloud(b.v, 0.07, seed)
    keep = (b.of['head'] < 0.15) & (z > hem) & (z < neck + 0.035) & (np.abs(y) < wide)
    fold = np.sin(np.arctan2(y, x) * 15 + z * 24 + 1.5 * np.sin(z * 31))
    part = ash.garment(k, name, mat, b, keep, np.stack([0.75 * corpse.ramp(-fold, 0.2, 0.9), 0.5 * corpse.ramp(fold, 0.4, 1.0), 0 * z], 1), rounds=34, push=push)
    return part


def scarf(k, h, mat, long=0.20, rolls=3, rag=0.4, seed=7, wide=1.0, high=0.075, **kw):
    """Gewickeltes Tuch um den Hals: weiter faltiger Kragen, darauf duenne Wickel; long > 0 = Ueberwurf auf den Schultern."""
    s, rng = h.body.size, np.random.default_rng(seed)
    if long:
        mantle(k, h, mat, deep=long, rag=0.10 * rag + 0.015)
    rows = [(high, 0.090, 0.092, 0.016), (high - 0.030, 0.112, 0.112, 0.020), (0.005, 0.122, 0.135, 0.020), (-0.045, 0.118, 0.158, 0.016), (-0.085, 0.100, 0.172, 0.006)]
    ash.hood(k, 'neck', mat, [(z * s, x * s * wide, y * s * wide, o) for z, x, y, o in rows], thick=0.020, line='schal_k', folds=9, lumpy=0.10, seed=seed, n=44)
    a = np.linspace(0, 2 * math.pi, 60, endpoint=False)
    for i in range(rolls):
        q, lean, lift = rng.uniform(0, 6.28), rng.uniform(0.012, 0.045) * (-1) ** i, 0.045 - 0.034 * i
        r = 0.112 + 0.010 * i + 0.006 * np.sin(4 * a + q)
        for j in range(3):  # drei duenne Falten nebeneinander statt eines Schlauchs
            pts = np.stack([0.020 + (r + 0.004 * j) * np.cos(a), r * (1.05 + 0.05 * i) * np.sin(a), lift - 0.016 * j + lean * np.cos(a + q) + 0.006 * np.sin(3 * a + q + 1.7 * j)], 1) * s * [wide, wide, 1]
            ash.wulst(k, 'neck', mat, pts, 0.0125 * s, closed=True, line='schal%d' % i)


def hood(k, h, mat='rot', deep=1.0, seed=5):
    """Kapuze mit spitzbogiger Oeffnung: Zipfel hinten oben, Saum laeuft vor Stirn und Wangen und faellt auf die Schultern."""
    import bpy
    from body import set_tone
    s, e = h.body.size, clan.eye_at(h)
    rows = np.array([(0.190, 0.004, 0.004, -0.085, 0), (0.182, 0.045, 0.034, -0.070, 0), (0.158, 0.096, 0.072, -0.042, 0), (0.125, 0.130, 0.100, -0.018, 0), (0.104, 0.143, 0.114, -0.010, 2), (0.088, 0.147, 0.121, -0.008, 22), (0.050, 0.148, 0.127, -0.008, 38), (0.0, 0.144, 0.131, -0.010, 47),
                     (-0.05, 0.140, 0.134, -0.010, 49), (-0.10, 0.140, 0.140, -0.012, 48), (-0.15, 0.152, 0.158, -0.014, 45), (-0.20, 0.172, 0.184, -0.016, 45)]) * [s, s, s, 1, 1 / deep]
    u, n = np.linspace(0, 1, 57), 57
    z0 = np.linspace(rows[0, 0], rows[-1, 0], 46)
    col = lambda i: np.interp(-z0, -rows[:, 0], rows[:, i])
    z, rx, ry, ox, gap = (q[:, None] for q in (z0, col(1), col(2), col(3), col(4)))
    a = np.radians(gap + (360 - 2 * gap) * u[None])
    fold = np.sin(a * 6 + z * 26 + 1.2 * np.sin(z * 19)) * np.clip((rows[0, 0] - z) / 0.10, 0, 1)
    r = 1 + 0.022 * fold
    lip = 0.022 * np.exp(-(np.minimum(u, 1 - u)[None] / 0.05) ** 2) * (gap > 1)
    p = np.stack([ox + (rx * r) * np.cos(a) + lip, ry * r * np.sin(a) * (1 - 0.6 * lip), np.broadcast_to(z, a.shape) + e[2] - 0.010 * np.cos(a) * (gap < 20)], -1)
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(45) for j in range(n - 1)]
    me = bpy.data.meshes.new('kapuze')
    me.from_pydata(p.reshape(-1, 3).tolist(), [], f)
    o = bpy.data.objects.new('kapuze', me)
    k.scene.collection.objects.link(o)
    o = k._finish(o, 'head', mat, (0, 0, 0), (0, 0, 0), 0, 'kapuze')
    for q in me.polygons:
        q.use_smooth = True
    d = o.modifiers.new('dick', 'SOLIDIFY')
    d.thickness, d.offset = 0.018 * s, 0
    set_tone(me, np.stack([0.75 * corpse.ramp(-fold, 0.2, 0.9), 0.5 * corpse.ramp(fold, 0.4, 1.0), 0 * fold], -1).reshape(-1, 3))
    edge = [tuple(p[i, 0]) for i in range(45, 12, -1)] + [tuple(p[i, -1]) for i in range(13, 46)]
    ash.wulst(k, 'head', mat, edge, 0.0115 * s, line='kapuze')


def glyph(k, place, at, size, mat='zeichen', r=0.0045, i=0):
    """Ein Schriftzeichen aus Strichen; place(y, z) -> Punkt des Gelenks."""
    for line in person.RUNES[i % len(person.RUNES)]:
        yield [place(at[0] + p[0] * size, at[1] + p[1] * size * 1.2) for p in line]


def stola(k, h, off=0.058, y=0.105, low=-0.34, wide=0.030, mat='stola', ink='blut'):
    """Zwei Gebetsbaender mit roten Zeichen, ueber der Brust und frei ueber den Guertel haengend."""
    b = h.body
    neck, hips, s = b.head_of('neck')[2], b.head_of('hips')[2], b.size
    front = gear.Front(h, off)
    for q in (-1, 1):
        t = np.linspace(0, 1, 12)
        top, end = neck - 0.015 * s, hips + 0.10 * s
        front.line(k, 'stola%d' % q, mat, np.stack([q * y * s * (1 - 0.15 * t), top + (end - top) * t], 1), wide * s, flat=0.22, tip=1.0, steps=40)
        front.off += 0.020
        for i in range(5):
            z = top - 0.055 * s + (end - top + 0.06 * s) * i / 4.3
            for line in person.RUNES[(i * 2 + (q > 0)) % 6]:
                front.line(k, 'zeichen', ink, np.array(line) * [0.030 * s, 0.040 * s] + [q * y * s * (1 - 0.15 * i / 4.3), z], 0.0038 * s, tip=0.8)
        front.off -= 0.020
        a = math.degrees(math.asin(min(0.95, y * 0.85 / 0.205)))
        glyphs = lambda u, v: (np.abs(np.sin(v * 21)) > 0.80) * (np.abs(u - 0.5) < 0.30) * 1.0
        ash.drape(k, 'stolazipfel%d' % q, mat, ash.around(k, 'hips', 0.215 * s, 0.215 * s, 0.11, 0.0, arc=(q * a - 8, q * a + 8)), -low * s, h.state, rows=44, cols=14, rag=0.22, sway=0.02, tone=lambda u, v: (0 * u, 0 * u, glyphs(u, v)), out=0.06, seed=12 + q)


def beads(k, h, mat, pts, r=0.011, off=0.066, count=26, pendant=None):
    """Perlenkette entlang (y, z) auf der Brust; folgt dem Koerper."""
    front = gear.Front(h, off)
    u = np.linspace(0, len(pts) - 1, count)
    y, z = (np.interp(u, range(len(pts)), np.array(pts)[:, i]) for i in (0, 1))
    p, n = front.at(y, z)
    for a in p:  # starr an der Brust, in Ruhehaltung gesetzt
        j = 'chest' if a[2] > h.body.head_of('chest')[2] - 0.04 else 'waist'
        k.ball(j, mat, tuple(np.linalg.inv(h.body.bind[j]) @ [*a, 1])[:3], r, line='perle')
    if pendant:
        front.line(k, 'anhaenger', pendant, [(y[count // 2], z.min() - 0.010), (y[count // 2], z.min() - 0.060)], 0.018, flat=0.4, tip=0.7)


def loop(h, wide=0.10, low=0.30, n=9):
    """Halsketten-Bogen als (y, z)-Punkte: haengt `low` unter dem Halsansatz."""
    neck, s, t = h.body.head_of('neck')[2], h.body.size, np.linspace(0, math.pi, n)
    return np.stack([wide * s * np.cos(t), neck - 0.02 * s - low * s * np.sin(t) ** 0.8], 1)


def lamellae(k, h, mat, low, high, wide=0.18, off=0.046, name='lamelle', size=1.0, lace=None):
    """Lamellenpanzer auf der Vorderseite: schmale aufrechte Plaettchen in Reihen; lace = Material der Schnuere."""
    front, b = gear.Front(h, off), h.body
    dy, dz, links = 0.030 * size, 0.052 * size, 5
    y, z = [], []
    for i, z0 in enumerate(np.arange(low, high, dz)):
        for y0 in np.arange(-wide, wide + 0.001, dy):
            y.append(np.full(links, y0))
            z.append(z0 + np.linspace(0.62, -0.62, links) * dz)
    y, z = np.array(y), np.array(z)
    p, n = front.at(y.ravel(), z.ravel())
    p = p + n * np.tile(np.linspace(-0.005, 0.010, links), len(y))[:, None]
    w = b.weights(p)
    move = lambda q: b.deform(q, w).reshape(len(y), links, 3)
    part = Strands(k, name, mat, lambda: move(p), 0.0158 * size, flat=0.30, tip=0.85, outward=lambda: move(p + n * 0.05) - move(p), sides=8, taper=9.0)
    if lace:
        front.off = off + 0.012
        for z0 in np.arange(low, high, dz):
            front.line(k, 'muster', lace, [(-wide, z0 + dz * 0.25), (0, z0 + dz * 0.25), (wide, z0 + dz * 0.25)], 0.0042 * size, tip=1.0, steps=30)
    return part


def lames(k, joint, mat, z0, rows, rx, ry, arc=(-180, 180), high=0.060, flare=0.010, lace=None, trim=None, loc=(0, 0, 0), rot=(0, 0, 0), line='lamelle', count=9, x=0.0):
    """Ueberlappende Plattenreihen um ein Gelenk (Schurz, Schulterschild) mit Schnueren wie beim Samuraipanzer. z0 = Oberkante, Reihen nach unten."""
    for i in range(rows):
        top, r = z0 - high * 0.84 * i, flare * i
        ash.plate(k, joint, mat, [(top - high, rx + r + 0.010, ry + r + 0.010, x), (top, rx + r, ry + r, x)], arc=arc, loc=loc, rot=rot, line='%s%d%s' % (line, i, joint), thick=0.012, trim=trim if i == rows - 1 else None, trim_rows=(0,), trim_r=0.007)
        if lace:
            for a in np.radians(np.linspace(arc[0] + 6, arc[1] - 6, count)):
                c, s = math.cos(a), math.sin(a)
                pts = [(x + (rx + r + 0.012) * c, (ry + r + 0.012) * s, top - 0.012), (x + (rx + r + 0.018) * c, (ry + r + 0.018) * s, top - high * 0.72)]
                ash.wulst(k, joint, lace, pts, 0.0052, loc=loc, rot=rot, line='muster')


def turban_helm(k, h, mat='stahl', wrap='rot', trim='gold', veil='kette', plume=None, high=1.0):
    """Spitzer Helm, darum ein Tuchwickel, Kettenschleier vor Hals und Mund: nur die Augen bleiben frei."""
    s, e = h.body.size, clan.eye_at(h)
    k.joint('helm', 'head', (e[0] - 0.088 * s, 0, e[2] + 0.040 * s))
    r = 0.136 * s
    q = np.linspace(0, 1, 11)
    ash.plate(k, 'helm', mat, [(r * 1.62 * high * t, r * 1.08 * max(1 - t ** 2.2, 0.03), r * max(1 - t ** 2.2, 0.03)) for t in q], line='helm')
    for a in range(0, 360, 45):  # Rippen
        c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
        ash.wulst(k, 'helm', trim, [(r * 1.10 * max(1 - t ** 2.2, 0.03) * c, r * 1.02 * max(1 - t ** 2.2, 0.03) * d, r * 1.62 * high * t + 0.004) for t in q], 0.0055 * s, line='helmrand%d' % (a % 90))
    void.rod(k, 'helm', trim, (0, 0, r * 1.56 * high), (0, 0, r * 1.56 * high + 0.090 * s), 0.014 * s, 0.002, line='spitze')
    ash.plate(k, 'helm', trim, [(-0.006 * s, r * 1.12, r * 1.05), (0.020 * s, r * 1.11, r * 1.04)], line='helmreif')
    k.box('helm', trim, (r * 1.13, 0, -0.042 * s), (0.014, 0.020 * s, 0.085 * s), bottom=(1, 1.5), rot=(0, 4, 0), bevel=0.004, line='nase')
    if wrap:
        a = np.linspace(0, 2 * math.pi, 40, endpoint=False)
        for i, (z, g, t) in enumerate(((0.040, 1.10, 0.020), (0.068, 1.07, -0.022), (0.094, 1.00, 0.018))):
            ash.wulst(k, 'helm', wrap, np.stack([r * g * 1.08 * np.cos(a), r * g * np.sin(a), (z + t * np.sin(a + 0.6)) * s], 1), 0.021 * s, closed=True, line='turban%d' % i)
        ash.drape(k, 'turbantuch', wrap, ash.around(k, 'helm', r * 1.1, r * 1.1, 0.05 * s, 0.0, arc=(120, 210)), 0.38 * s, h.state, rows=24, cols=26, rag=0.25, sway=0.05, tone=ash.folds(7, 0.99), out=-0.15, seed=4)
    if veil:
        ash.plate(k, 'helm', veil, [(-0.260 * s, r * 1.34, r * 1.45), (-0.16 * s, r * 1.12, r * 1.12), (0.0, r * 1.04, r * 1.02)], arc=(46, 314), line='haube')
        ash.plate(k, 'helm', veil, [(-0.250 * s, r * 1.38, r * 1.40), (-0.15 * s, r * 1.18, r * 1.08), (-0.066 * s, r * 1.12, r * 1.03)], arc=(-58, 58), line='schleier', trim=trim, trim_rows=(1,), trim_r=0.0045 * s)
    if plume:
        rng = np.random.default_rng(3)
        for i in range(16):
            a = rng.uniform(-0.5, 0.5)
            t = np.linspace(0, 1, 7)[:, None]
            p = np.array([0, 0, r * 1.60 * high]) + t * [0.05 * s, a * 0.05 * s, 0.24 * s] + t ** 2 * np.array([-0.30, a * 0.16, -0.17]) * s
            ash.wulst(k, 'helm', plume, p, 0.0095 * s, line='federbusch%d' % (i % 4))


def sash(k, h, mat, buckle='gold', z=0.095, r=0.182, tails=True, rolls=3):
    """Schaerpe mit Knoten und haengenden Enden."""
    s = h.body.size
    for i in range(rolls):
        k.ring('hips', mat, (0.003, 0, z + 0.030 * (i - 1)), (r + 0.004 * (i == 1)) * s, 0.021 * s, rot=(0, 3 - 3 * i, 0), line='schaerpe%d' % i)
    if buckle:
        k.ball('hips', buckle, ((r + 0.024) * s, 0, z), 0.036 * s, scale=(0.4, 1, 1), line='schnalle')
    if tails:
        for i, a in enumerate((-30, -18)):
            ash.drape(k, 'zipfel%d' % i, mat, ash.around(k, 'hips', (r + 0.030) * s, (r + 0.030) * s, z - 0.01, 0.0, arc=(a - 5, a + 5)), (0.46 - 0.08 * i) * s, h.state, rows=26, cols=8, rag=0.12, sway=0.03, tone=ash.folds(3, 0.90), out=0.04, seed=3 + i)


def bracers(k, h, mat='leder', trim='sohle', long=0.23):
    s = h.body.size
    for q in 'lr':
        ash.plate(k, 'fore_' + q, mat, [(-0.055 * s, 0.072 * s, 0.070 * s), (-long * s, 0.055 * s, 0.053 * s)], line='schiene' + q, trim=trim, trim_r=0.007)
        for z in (-0.10, -0.17):
            k.ring('fore_' + q, trim, (0, 0, z * s), (0.068 + 0.09 * (z + 0.08)) * s, 0.0065, line='armriemen' + q)


# --- Waffen: Griff bei z = 0, Klinge nach +z, Schneide nach +x ------------------------------------

def curved(k, joint, mat, low, long, wide, bend, tip=0.18, belly=0.0, thick=0.014, line='klinge', back=0.45, notch=0.0):
    """Gebogene Klinge: bend = wie weit die Spitze nach hinten (-x) zieht, belly = Verbreiterung im vorderen Drittel. -> Mittellinie."""
    u = np.linspace(0, 1, 30)
    path = np.stack([-bend * u ** 2, low + (long - low) * u], 1)
    half = wide * (1 + belly * np.exp(-((u - 0.68) / 0.20) ** 2)) * np.clip((1 - u) / tip, 0.01, 1) ** 0.6
    ash.blade(k, joint, mat, path, np.stack([half * back * 2 * 0.8, half], 1), thick=thick, line=line, notch=notch)
    return path


def heft(k, joint, grip, metal, hilt=0.17, rings=5, knob=0.030):
    k.cyl(joint, grip, (0, 0, 0.03 - hilt / 2), 0.0185, hilt, line='heft')
    for i in range(rings):
        k.ring(joint, grip, (0, 0, 0.010 - hilt * (i + 0.5) / (rings + 0.5)), 0.0185, 0.0055, rot=(0, 16, 0), line='heft')
    k.ball(joint, metal, (0, 0, 0.025 - hilt), knob, scale=(1, 1, 1.15), line='knauf')


def scimitar(k, joint, long=0.84, wide=0.032, bend=0.20, mat='klinge', metal='gold', grip='leder', belly=0.55, hilt=0.17):
    curved(k, joint, mat, 0.045, long, wide, bend, belly=belly)
    heft(k, joint, grip, metal, hilt)
    for s in (-1, 1):  # Parierstange, zur Klinge gebogen
        void.rod(k, joint, metal, (0, 0, 0.040), (s * 0.075, 0, 0.045), 0.017, 0.012, line='parier')
        void.rod(k, joint, metal, (s * 0.075, 0, 0.045), (s * 0.110, 0, 0.085), 0.012, 0.007, line='parier')
        k.ball(joint, metal, (s * 0.110, 0, 0.087), 0.013, line='parier')


def katana(k, joint, mat='klinge', long=0.88, grip='dunkel', metal='bronze', hilt=0.24):
    curved(k, joint, mat, 0.045, long, 0.0185, 0.085, tip=0.06, thick=0.012)
    heft(k, joint, grip, metal, hilt, rings=8, knob=0.022)
    k.cyl(joint, metal, (0, 0, 0.040), 0.052, 0.014, verts=8, line='parier')


def dagger(k, joint, long=0.30, mat='klinge', metal='gold', grip='leder', bend=0.07, wide=0.022):
    curved(k, joint, mat, 0.035, long, wide, bend, tip=0.5, thick=0.011)
    heft(k, joint, grip, metal, 0.13, rings=3, knob=0.020)
    void.rod(k, joint, metal, (-0.045, 0, 0.034), (0.045, 0, 0.034), 0.011, line='parier')


def glaive(k, joint, low=-0.95, high=0.55, blade=0.52, wide=0.066, mat='klinge', metal='kante', wrap='rot', marks=True, st=None):
    """Gleve nach alar.jpeg: breite geschwungene Klinge mit Haken am Ruecken, rot umwickelter Schaft."""
    void.rod(k, joint, 'holz', (0, 0, low), (0, 0, high), 0.0195, line='schaft', verts=10)
    k.cyl(joint, metal, (0, 0, low - 0.02), 0.022, 0.08, line='schuh_s')
    k.cyl(joint, metal, (0, 0, high + 0.01), 0.030, 0.11, line='tuelle')
    curved(k, joint, mat, high + 0.05, high + blade, wide, -0.03, tip=0.45, belly=0.50, thick=0.020, back=0.50)
    for a, b, r, q in (((-0.02, 0, high + 0.10), (-0.105, 0, high + 0.125), 0.024, 0.015), ((-0.105, 0, high + 0.125), (-0.165, 0, high + 0.085), 0.015, 0.002), ((0.02, 0, high + 0.08), (0.105, 0, high + 0.075), 0.020, 0.003)):
        void.rod(k, joint, metal, a, b, r, q, line='haken')
    if marks:  # Gravur
        t = np.linspace(0, 1, 30)
        for y in (-1, 1):
            ash.wulst(k, joint, 'leder', np.stack([0.018 * np.sin(t * 13), 0 * t + y * 0.0205, high + 0.14 + 0.24 * t], 1), 0.0048, line='muster')
    for i in range(12):
        k.ring(joint, wrap, (0, 0, high - 0.06 - 0.024 * i), 0.0215, 0.0085, rot=(0, 18 if i % 2 else -14, 0), line='wicklung')
    if st is not None:
        for i, long in enumerate((0.30, 0.22)):
            corpse.shreds(k, 'band%d' % i, wrap, [(corpse.on(k, joint, (-0.02, 0.01 * i, high - 0.06)), long, 0.2 * i)], st, radius=0.016, links=8, flat=0.3)


def halberd(k, joint, low=-0.95, high=0.62, metal='gold'):
    """Hellebarde der Palastwache: Speerspitze, Halbmondblatt, Dorn."""
    void.rod(k, joint, 'holz', (0, 0, low), (0, 0, high), 0.0195, line='schaft', verts=10)
    k.cyl(joint, metal, (0, 0, high - 0.08), 0.028, 0.22, line='tuelle')
    clan.axe_head(k, joint, high - 0.06, reach=0.19, high=0.17)
    curved(k, joint, 'klinge', high + 0.02, high + 0.36, 0.034, 0.0, tip=0.6, thick=0.018, line='klinge_s')
    void.rod(k, joint, 'klinge', (-0.02, 0, high - 0.06), (-0.13, 0, high - 0.09), 0.024, 0.003, line='dorn')
    for i in range(6):
        k.ring(joint, 'leder', (0, 0, 0.06 - 0.025 * i), 0.0200, 0.0060, rot=(0, 16, 0), line='heft')
    for z in (-0.35, 0.28):
        k.ring(joint, metal, (0, 0, z), 0.021, 0.010, line='zwinge')


def lance(k, joint, low=-0.90, high=0.72, blade=0.28, wrap='rot', metal='kante'):
    void.rod(k, joint, 'holz', (0, 0, low), (0, 0, high), 0.0175, line='schaft', verts=10)
    q = np.array([0.0, 0.10, 0.30, 0.60, 1.0])
    half = np.array([0.35, 0.95, 1.0, 0.62, 0.02]) * 0.042
    ash.blade(k, joint, 'klinge', np.stack([0 * q, high + 0.03 + q * blade], 1), np.stack([half, half], 1), thick=0.017, line='klinge')
    k.cyl(joint, metal, (0, 0, high), 0.025, 0.10, line='tuelle')
    for i in range(6):
        k.ring(joint, wrap, (0, 0, high - 0.06 - 0.022 * i), 0.0195, 0.0080, rot=(0, 16, 0), line='wicklung')


def bow(k, joint, size=1.0, draw=0.0, mat='holz', wrap='leder', horn='knochen'):
    """Kompositbogen: doppelt geschwungen, Bauch nach +x, Sehne bei -x; draw = Auszug. -> Punkt, an dem die Sehne gehalten wird."""
    t = np.linspace(-1, 1, 31)
    a = np.abs(t)
    x = 0.13 * np.cos(a * 2.0) - 0.20 * draw * a ** 2 + 0.16 * np.clip(a - 0.74, 0, 1) * (1.6 - draw)
    p = np.stack([x, 0 * t, 0.58 * t * (1 - 0.10 * draw)], 1) * size
    for i in range(30):
        r0, r1 = (0.022 - 0.011 * a[j] for j in (i, i + 1))
        void.rod(k, joint, horn if a[i] > 0.84 else mat, tuple(p[i]), tuple(p[i + 1]), r0, r1, line='bogen', verts=8)
    for i in range(5):
        k.ring(joint, wrap, (p[15][0], 0, (i - 2) * 0.026), 0.0225, 0.0075, line='bogenband')
    nock = np.array([(-0.05 - 0.50 * draw) * size, 0, 0.0])
    for e in (p[1], p[-2]):
        void.rod(k, joint, 'sehne', tuple(e), tuple(nock), 0.0042, line='sehne')
    return nock


def arrow(k, joint, a, b, r=0.0070, tip='stahl', feathers='feder'):
    """Pfeil von a (Nocke) nach b (Spitze)."""
    a, b = np.array(a, float), np.array(b, float)
    d = unit(b - a)
    void.rod(k, joint, 'holz', tuple(a), tuple(b), r, line='pfeil')
    if tip:
        void.rod(k, joint, tip, tuple(b), tuple(b + d * 0.075), 0.018, 0.001, line='pfeilspitze', verts=4)
    side = unit(np.cross(d, [0.3, 0.9, 0.2]))
    up = np.cross(side, d)
    for i in range(3):
        w = side * math.cos(2.1 * i) + up * math.sin(2.1 * i)
        void.rod(k, joint, feathers, tuple(a + d * 0.030 + w * 0.012), tuple(a + d * 0.110 + w * 0.016), 0.016, 0.004, line='feder', verts=4)


def quiver(k, loc=(-0.215, -0.110, 0.02), roll=20, mat='leder', trim='bronze', count=7):
    k.joint('koecher', 'chest', loc)
    k.rot('koecher', -8, roll=roll)
    k.cyl('koecher', mat, (0, 0, 0.02), 0.058, 0.50, r2=0.070, verts=16, line='koecher')
    for z in (-0.20, 0.05, 0.255):
        k.ring('koecher', trim, (0, 0, z), 0.064 + 0.014 * z, 0.0095, line='koecherband')
    for i in range(count):
        a = 2 * math.pi * i / count
        x, y = 0.035 * math.cos(a), 0.035 * math.sin(a)
        arrow(k, 'koecher', (x * 1.55, y * 1.55, 0.50), (x, y, 0.20), tip=None)


def hand_joint(k, h, name, side, off=0.06, out=0.085):
    """Gelenk ueber der offenen Hand (Flamme, Schale, Kelch); Achsen wie die Welt. Nach der Pose aufrufen."""
    k.joint(name, 'root', (0, 0, 0))
    grasp.set_at(k, name, grasp.palm_at(h, side, off, out))
