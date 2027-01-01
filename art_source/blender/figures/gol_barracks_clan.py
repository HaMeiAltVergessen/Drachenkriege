"""Langhaus der Clans, drei Ausbaustufen: Blockhaus mit Fell- und Lederdach, Drachenkoepfe am First, Schilde in Schwarz und Meerblau."""
import north

FILES = {'buildings/gol_barracks_clan': 1, 'buildings/gol_barracks_clan_2': 2, 'buildings/gol_barracks_clan_3': 3}
SETUP = dict(size=(512, 768), foot=136, yaw=45.0)
PAINT = dict(glow=('flamme', 'glut'), halo=0.7)


def build(k, level):
    north.mats(k)
    k.glow('glut', '#ff8a2a', 1.8)
    k.joint('bau', 'root', (0, 0, 0))
    z = north.ground(k, level)
    long, wide = (0.78, 0.98, 1.02)[level - 1], (0.70, 0.76, 0.80)[level - 1]
    wall, high = (0.32, 0.42, 0.56)[level - 1], (0.36, 0.42, 0.46)[level - 1]
    x, y = 0.45 - long / 2 - 0.05, 0.08
    front = x + long / 2
    if level == 3:  # Steinsockel
        k.box('bau', 'fels', (x, y, z + 0.05), (long + 0.14, wide + 0.14, 0.11), top=(0.97, 0.97), bevel=0.02, line='fundament')
        z += 0.10
    north.walls(k, x, y, z, long, wide, wall, high)
    north.roof(k, x, y, z + wall, long, wide, high, level, seed=level)
    ridge = z + wall + high
    north.door(k, front + 0.02, y, z, wide=0.22 + 0.02 * level, high=0.28 + 0.05 * level)
    for s in (-1, 1):  # gekreuzte Giebelbalken
        half = wide / 2 + 0.13
        north.log(k, (front + 0.105, y + s * half, z + wall - 0.13 * high / (wide / 2)), (front + 0.105, y - s * 0.10, ridge + 0.10 * high / (wide / 2)), 0.030, line='giebelbalken%d' % s)
    north.dragon(k, (front + 0.09, y, ridge + 0.05), 0.80 + 0.14 * level)
    north.skull(k, (front + 0.075, y, z + wall + high * 0.42), 0.058 + 0.006 * level, horns=0.15)
    count = 2 + level
    for i in range(count):  # Schilde an der Laengswand
        north.shield(k, (x - long / 2 + 0.12 + (long - 0.24) * i / (count - 1), y - wide / 2 - 0.075, z + wall * 0.42), r=0.100, turn=-90, lean=8, mat='blau' if i % 2 else 'schwarz')
    if level == 1:
        north.rack(k, -0.40, -0.55, z, count=3, along='x', long=0.60)
    if level > 1:
        for s in (-1, 1):
            north.shield(k, (front + 0.085, y + s * 0.27, z + 0.19), r=0.095, turn=0, mat='schwarz' if s > 0 else 'blau')
        north.banner(k, -0.56, -0.52, z if level == 2 else z - 0.10, 0.92 + 0.12 * (level - 2))
        north.dragon(k, (x - long / 2 - 0.09, y, ridge + 0.05), 0.80 + 0.10 * level, way=-1)
    if level == 3:
        z -= 0.10
        for q in (-0.22, 0.52):
            north.brazier(k, (0.61, q, z), r=0.070, high=0.26, light=5, seed=int(20 + 10 * q))
        for i in range(3):  # Beschlaege und Rauchloch
            k.box('bau', 'eisen', (x - 0.32 + 0.32 * i, y - wide / 2 - 0.045, z + 0.10 + wall * 0.90), (0.05, 0.05, 0.12), bevel=0.005, line='beschlag')
        north.fire(k, (x - 0.12, y, ridge + 0.05), 0.20, 0.06, light=5, sparks=6)
        k.box('bau', 'eisen', (x - 0.12, y, ridge + 0.05), (0.17, 0.17, 0.09), bevel=0.01, line='rauchloch')
