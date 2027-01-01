"""Grabschuetze: blankes Gerippe in Resten einer suedlichen Ruestung, Kapuze aus Grabtuch, Kompositbogen."""
import numpy as np

import corpse
import grasp
import person
import risen
import south
from person import P
from skin import mat4

FILES = {'units/enemies/hrk_grave_archer': 0}
SETUP = dict(ppm=192.0)
PORTRAIT = (0.08, 0.0, 1.56, 0.70)
PAINT = south.paint(glow=('glut_auge',), halo=0.5, fine=('rippe', 'zahn', 'wirbel'), quiet=('zahn',))


def build(k, variant):
    h = person.make(k, size=0.99, kind=risen.Dead)
    person.hero.skin(k, *risen.BONE, dead='#4a3a28')
    south.mats(k, stola=('#8f8468', '#332b1f', '#c6ba98'), tuch=('#5b4a48', '#1d1514', '#8d7773'))
    k.soft('hoehle', '#120c09', '#050302')
    k.glow('toten', '#9a5cff', 2.0)
    b, st, s = h.body, h.state, h.body.size
    neck, hips = b.head_of('neck')[2], b.head_of('hips')[2]
    grasp.fingers(b, 'griff', 'griff')
    b.tone[:, 0], b.tone[:, 1] = b.rot[:, 0] * 0.8, b.rot[:, 1]
    risen.skeleton(k, h)
    south.hood(k, h, 'stola')
    south.scarf(k, h, 'stola', long=0.0, rolls=2)
    south.cape(k, h, 'stola', long=0.90, arc=(80, 280), rag=0.8, holes=0.03, ry=0.20, rx=0.14)
    south.robe(k, h, 'tuch', long=0.55, rx=0.125, ry=0.145, rag=0.9, holes=0.03, flare=0.5)
    k.ring('hips', 'leder', (0, 0, 0.055), 0.140, 0.022, line='guertel')
    k.box('hips', 'bronze', (0.160, 0, 0.055), (0.016, 0.060, 0.052), bevel=0.006, line='schnalle')
    south.lames(k, 'hips', 'stahl', 0.02, 2, 0.150, 0.165, arc=(-120, -20), high=0.10, flare=0.014, trim='bronze', line='schurz')
    for q, y in (('l', 1), ('r', -1)):
        south.lames(k, 'arm_' + q, 'stahl', 0.02, 2, 0.072, 0.070, high=0.066, flare=0.008, trim='bronze', line='schulter' + q)
        k.ball('arm_' + q, 'stahl', (0, 0, 0.010), 0.070, scale=(1, 1, 0.75), line='schulterk' + q)
        risen.wraps(k, h, 'fore_' + q, 'stola', z=(-0.06, -0.20), count=5, r=0.036, loose=0.20, seed=ord(q))
    risen.wraps(k, h, 'shin_r', 'stola', z=(-0.10, -0.30), count=7, r=0.042, loose=0.16, seed=6)
    south.quiver(k, loc=(-0.190, 0.120, 0.02), roll=-22)
    k.joint('bogen', 'root', (0, 0, 1))
    nock = south.bow(k, 'bogen', 1.05, draw=0.85, horn='knochen')
    south.arrow(k, 'bogen', tuple(nock), (0.34, 0, 0), tip='stahl')
    k.joints['bogen'].location = (0.52, 0.10, 1.42)
    k.rot('bogen', -4, roll=-14, twist=-4)
    h.pose(P(person.STAND, twist=-52, tilt=2, waist=3, fr=(-0.24, 0, 0), fl=(0.26, 0, 0), z=-0.09, neck=2, head=-2, turn=48))
    grasp.hold(h, 'l', 'bogen', 0.0, x=0.135, elbow=(0.0, 0.9, -0.3))
    p = (mat4(k.joints['bogen'].matrix_world) @ [*nock, 1])[:3]
    back = np.linalg.inv(np.array(__import__('mathutils').Matrix.Rotation(k.yaw, 3, 'Z')))
    grasp.turn(h, 'r', tuple(back @ p + [-0.095, -0.015, 0.0]), (1.0, 0.10, 0.02), (0.0, 1.0, 0.0), elbow=(-0.9, -0.6, 0.15))
