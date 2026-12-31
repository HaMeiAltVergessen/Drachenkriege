"""Waffe der Figur in ein Zellbild zeichnen, so wie WeaponMount im Spiel. use(...) stellt auf die Waffe der Figur um."""
import math
import os

import numpy as np

import pixel

ART = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'forbidden-dreams', 'assets', 'art', 'characters')
WEAPONS = {'murum': ('murum/sheets/staff.png', (120, 20), 0.0),  # Bild, Griffpunkt, Drehung des Bildes gegen die Winkel der Posen
           'mirror': ('../bosses/mirror/mirror_staff.png', (120, 28), 0.0),
           'scythe': ('lythrun/sheets/scythe.png', (190, 75), 180.0),  # Klinge links im Bild; Posenwinkel = Richtung zur Klinge
           'blade': ('lythrun/sheets/transform_blade.png', (286, 44), 180.0)}
STAFF, GRIP, TURN = WEAPONS['murum']


def use(name):
    global STAFF, GRIP, TURN
    STAFF, GRIP, TURN = WEAPONS[name]


def cover(shape, grip):
    """Wo der Stab die Zelle ueberdeckt (Maske in Zellpixeln)."""
    return hold(np.zeros((*shape, 4), np.float32), grip)[..., 3] > 0.3


def over(path):
    """Haende vor dem Stab: <paket>_hands.png neben dem Blatt, sonst None."""
    p = path[:-4] + '_hands.png'
    return pixel.load(p) if os.path.exists(p) else None


def lay(cell, top):
    out, on = cell.copy(), top[..., 3] > 0.5
    out[on] = top[on]
    return out


def hold(cell, grip):
    """Stab in die Zelle zeichnen (Winkel und Griffpunkt wie WeaponMount), naechster Nachbar."""
    st, cell = pixel.load(os.path.abspath(os.path.join(ART, STAFF))), cell.copy()
    ys, xs = np.mgrid[0:cell.shape[0], 0:cell.shape[1]] + 0.5
    a = math.radians(grip[2])
    dx, dy = xs - grip[0], ys - grip[1]
    u = np.floor(dx * math.cos(a) + dy * math.sin(a) + GRIP[0]).astype(int)
    side = -1 if len(grip) > 4 and grip[4] else 1  # um den Schaft gewendet: Schneide auf der anderen Seite
    v = np.floor(side * (-dx * math.sin(a) + dy * math.cos(a)) + GRIP[1]).astype(int)
    ok = (u >= 0) & (u < st.shape[1]) & (v >= 0) & (v < st.shape[0])
    src = st[np.clip(v, 0, st.shape[0] - 1), np.clip(u, 0, st.shape[1] - 1)]
    ok &= src[..., 3] > 0.3
    cell[ok] = src[ok]
    return cell
