"""Baustoffe und Zeichen Ziraels: Sandstein, Gold, helles Holz, Purpur."""
import math

import ash
import void


def mats(k):
    ash.light(k, key=4.8, rim=2.6, fill=0.8, world=0.42, exposure=-0.35, warm=True)
    ash.stone(k, 'sandstein', '#a68c66', '#4f3c26', '#cbb58c', moss='#a88f5e', cell=3.2, green=0.10, crack=0.022)
    ash.stone(k, 'sandstein2', '#94784f', '#3b2c1b', '#b99d70', moss='#8f7a4c', cell=4.0, green=0.10, crack=0.022)
    k.metal('holz', '#7a5532', dirt='#2f1d10', edge='#a97e50', dirt_amount=0.25, scale=11, metallic=0.0, rough=0.8)
    k.metal('eisen', '#5d5a58', dirt='#2b2422', edge='#a8a49c', dirt_amount=0.4, scale=8, metallic=0.4, rough=0.5)
    k.metal('gold', '#b98d3c', dirt='#4a3317', edge='#f3d68a', dirt_amount=0.12, scale=10, metallic=0.5, rough=0.36)
    k.soft('purpur', '#562a48', '#1c0c17', light='#7e4168', tone=True)
    k.soft('seil', '#b8a27a', '#5b4a30', rough=0.9)


def sun(k, joint, mat, x, r, rays=12):
    """Ziraels Sonne: Scheibe mit Strahlen, Blick entlang +x."""
    k.ball(joint, mat, (x, 0, 0.0), r * 0.42, scale=(0.35, 1, 1), line='sonne')
    k.ring(joint, mat, (x, 0, 0.0), r * 0.58, r * 0.055, rot=(0, 90, 0), line='sonnenring')
    for i in range(rays):
        a = 2 * math.pi * i / rays
        d = r * (1.0 if i % 2 else 1.28)
        void.rod(k, joint, mat, (x, r * 0.66 * math.cos(a), r * 0.66 * math.sin(a)), (x - 0.012, d * math.cos(a), d * math.sin(a)), r * 0.085, r * 0.01, line='strahl')
