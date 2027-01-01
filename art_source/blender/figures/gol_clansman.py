"""Wellenbrecher aus Groms altem Clan: Schwarz und Meerblau, geschwaerzter Spangenhelm, hoher Setzschild mit Wellen, Bartaxt."""
import numpy as np

import ash
import clan
import grasp
import person
import surface
from person import P

FILES = {'units/enemies/gol_clansman': 0}
PORTRAIT = (0.05, 0.0, 1.60, 0.66)
PAINT = surface.brush(fine=clan.FINE + ('welle',), quiet=clan.QUIET + ('welle',))


def stuff(k):
    surface.steel(k, 'stahl', '#3c4048', '#1b1715', '#a9b1bc', amount=0.6)
    surface.leather(k, 'leder', '#2e2a2b', '#0e0b0b', '#5f585a')
    surface.wood(k, 'brett', '#1c465b', '#061219', '#3f7f9c', grain=(0.07, 1, 1))


def build(k, variant):
    h = clan.build(k, size=1.0, head='helm', arms='kette', beard=0.115, hair=('#2c221e', '#0c0807', '#66544a'), pelt_=('#34343a', '#0d0d10', '#74757f'), cloth=('#1f5068', '#071922', '#4a8dac'), stuff=stuff)
    k.soft('welle', '#b9cdd6', '#5d7684', light='#eef6fa', rough=0.7)
    clan.straps(k, h)
    clan.pauldrons(k, h, r=0.120, count=2)
    clan.tower_shield(k, high=0.98, wide=0.58)
    t = np.linspace(-1, 1, 25)
    for z in (0.255, -0.215, -0.275):  # Wellen des Clans
        ash.wulst(k, 'schild', 'welle', np.stack([0 * t + 0.034, 0.225 * t, z + 0.022 * np.abs(np.sin(t * 7.8)) ** 0.7 * 1.6], 1), 0.0095, line='welle')
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=0.58, grip=0.14, reach=0.18, high=0.14)
    k.joints['axt'].location = (0.18, -0.48, 1.00)
    k.rot('axt', 22, roll=12)
    k.joints['schild'].location = (0.41, 0.26, 0.80)
    k.rot('schild', -5, twist=-6)
    h.pose(P(person.STAND, twist=-10, fr=(-0.20, 0, 0), fl=(0.24, 0, 0), z=-0.075))
    grasp.hold(h, 'r', 'axt', -0.04, elbow=(-0.8, -0.5, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
