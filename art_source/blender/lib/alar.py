"""Die Alar, Blutpaladine aus Kazuun, nach raw/alar.jpeg: weinrote Kapuze und Mantel ueber dunkler verzierter Ruestung, Gebetsbaender mit roten Zeichen, Perlen, Schnitte im Gesicht. Keine Kreuze."""
import math

import numpy as np

import ash
import clan
import gear
import person
import south
import surface

FINE = ('ranke',)


def stuff(k):
    surface.steel(k, 'nacht', '#3c3a40', '#2a1210', '#a8a4a8', dents=0.5, amount=0.6)
    surface.steel(k, 'nachtrand', '#5f5552', '#3a1512', '#cfc4ba', dents=0.2, scale=12)


def pauldrons(k, h, r=0.146, count=3, mark='blut', trim='nachtrand'):
    """Schwere dunkle Schultern mit eingelegten roten Ranken."""
    s = h.body.size
    clan.pauldrons(k, h, 'nacht', r=r, count=count, trim=trim)
    t = np.linspace(0, 1, 22)
    for q, y in (('l', 1), ('r', -1)):
        for a0, turn in ((-62, 1), (-14, -1), (38, 1)):
            a = np.radians(a0) + turn * 0.34 * np.sin(4.2 * t) * (1 - 0.5 * t)
            e = np.radians(8 + 52 * t)
            w = (r + 0.004) * s
            pts = np.stack([w * np.cos(e) * np.cos(a), y * 0.020 + w * np.cos(e) * np.sin(a), 0.045 + 0.74 * w * np.sin(e)], 1)
            ash.wulst(k, 'arm_' + q, mark, pts, 0.0050 * s, line='ranke')


def build(k, size=1.0, armor=True, face='schnitte', beard=0.030, skin=south.BROWN, skirt=0.86, hooded=True, plates=3, r=0.146, coat=True, **kw):
    """face: 'schnitte' (offen) oder None; armor=False = nur Kutte (Moench)."""
    opt = dict(hair=south.BLACK, mark='#9a1d1c', tone=(lambda h: south.face_cuts(h, south.CUTS)) if face else None, beard=beard, mane=None, shave=0.6, top='rot' if not armor else 'kette', hose=('#35292a', '#100a0a', '#5f4a48'),
               leder=('#4a2f22', '#170b07', '#7d573c'), stuff=stuff)
    opt.update(kw)
    h = south.build(k, size=size, skin=skin, **opt)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    if armor:
        person.cuirass(k, h, 'brust', 'rot', hips + 0.06, neck - 0.01, push=0.036)
        south.robe(k, h, 'rot', long=skirt, rx=0.178, ry=0.198, rag=0.14, border=(0.93,), count=19, flare=0.75)
        south.lames(k, 'hips', 'nacht', 0.045 * s, 2, 0.196 * s, 0.214 * s, arc=(30, 330), high=0.12 * s, flare=0.016, trim='nachtrand', line='schurz')
        clan.straps(k, h, off=0.050)
        pauldrons(k, h, r, plates)
        south.bracers(k, h, 'nacht', 'nachtrand')
        for q in 'lr':
            ash.plate(k, 'shin_' + q, 'nacht', [(0.05 * s, 0.085 * s, 0.082 * s), (-0.10 * s, 0.088 * s, 0.083 * s), (-0.30 * s, 0.068 * s, 0.066 * s)], arc=(-110, 110), line='beinschiene' + q, trim='nachtrand', trim_r=0.007, beak=0.12)
        k.ring('hips', 'leder', (0.005, 0, 0.090 * s), 0.194 * s, 0.026, line='guertel')
        k.box('hips', 'nachtrand', (0.224 * s, 0, 0.090 * s), (0.016, 0.066, 0.060), bevel=0.006, line='schnalle')
    south.stola(k, h, off=0.060 if armor else 0.045)
    south.beads(k, h, 'bronze', south.loop(h, 0.070, 0.33), r=0.0125 * s, count=30, off=0.072 if armor else 0.055)
    if coat:
        south.cape(k, h, 'rot', long=1.16, arc=(74, 286), rag=0.24, out=-0.16, ry=0.250, border=(0.94,))
    south.scarf(k, h, 'rot', long=0.11 if armor else 0.20, rolls=3, rag=0.35, wide=1.05)
    if hooded:
        south.hood(k, h, 'rot')
    return h


def mask(k, h, metal='kante', trim='gold'):
    """Eisenmaske: glatt, schmale Sehschlitze, eingelegte Linien wie Traenen."""
    s, e = h.body.size, clan.eye_at(h)
    k.joint('maske', 'head', (e[0] - 0.088 * s, 0, e[2]))
    r = 0.116 * s
    ash.plate(k, 'maske', metal, [(-0.145 * s, r * 0.62, r * 0.40, 0.030 * s), (-0.105 * s, r * 0.92, r * 0.72, 0.018 * s), (-0.04 * s, r * 1.08, r * 0.96, 0.012 * s), (0.03 * s, r * 1.04, r * 0.97, 0.010 * s), (0.062 * s, r * 0.94, r * 0.88, 0.008 * s)], arc=(-95, 95), line='maske', trim=trim, trim_r=0.0055 * s, trim_rows=(0,), beak=0.16)
    at = lambda a, z, off=0.008: ((0.012 * s + (r * 1.08 * (1 + 0.16 * math.exp(-(a / 0.35) ** 2)) + off) * math.cos(a)), (r * 0.97 + off) * math.sin(a), z * s)
    for y in (-1, 1):
        ash.wulst(k, 'maske', 'schlitz', [at(y * a, 0.004 + 0.006 * math.sin(a * 5)) for a in np.linspace(0.16, 0.58, 8)], 0.0105 * s, line='schlitz')
        ash.wulst(k, 'maske', trim, [at(y * (0.30 + 0.05 * math.sin(t * 6)), -0.018 - 0.085 * t, 0.002) for t in np.linspace(0, 1, 10)], 0.0042 * s, line='muster')
        ash.wulst(k, 'maske', trim, [at(y * a, 0.024 + 0.010 * math.sin(a * 4)) for a in np.linspace(0.06, 0.55, 9)], 0.0042 * s, line='muster')
    void_at = at(0.0, 0.042, 0.002)
    k.ball('maske', trim, void_at, 0.012 * s, scale=(0.5, 1, 1.4), line='muster')
