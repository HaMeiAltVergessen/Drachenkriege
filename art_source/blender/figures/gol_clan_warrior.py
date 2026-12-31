"""Clankrieger: Axt, bemalter Rundschild, Spangenhelm mit Fellrand, brauner Bart."""
import clan
import grasp
import person
import surface
from person import P

FILES = {'units/enemies/gol_clan_warrior': 0}
PORTRAIT = (0.05, 0.0, 1.60, 0.66)
PAINT = surface.brush(fine=clan.FINE, quiet=clan.QUIET)


def build(k, variant):
    h = clan.build(k, size=1.0, head='helm', arms='nackt', beard=0.13)
    clan.straps(k, h)
    clan.round_shield(k)
    k.joint('axt', 'root', (0, 0, 1))
    clan.axe(k, 'axt', long=0.56, grip=0.14)
    k.joints['axt'].location = (0.18, -0.48, 1.02)
    k.rot('axt', 24, roll=12)
    k.joints['schild'].location = (0.38, 0.27, 0.98)
    k.rot('schild', -4, twist=-6)
    h.pose(P(person.STAND, twist=-12, fr=(-0.22, 0, 0), fl=(0.24, 0, 0), z=-0.075))
    grasp.hold(h, 'r', 'axt', -0.04, elbow=(-0.8, -0.5, 0.0))
    grasp.hold(h, 'l', 'griff', 0.0, elbow=(-0.7, 0.7, 0.0))
