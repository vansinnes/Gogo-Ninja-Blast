"""The fuse brute's rocket, the explosion it ends in, and puffs of smoke. (0, 0) is the middle of each."""
from math import cos, pi, sin
import numpy as np
from foe_kit import ramp, pt, mix, crop, RED
from foes.brute import At, Brush, ARMOUR, AMBER, FIRE

CREAM = ramp("8a6a7c", "c8a8a0", "f4dfc4", "fffaf0")
SMOKE = ramp("1b1a3c", "302f5e", "4d4f88", "8088c4")
GLOWING = ramp("2a1734", "6a1f34", "c23a24", "ff8a1a")  # Smoke with the fire still in it.
FLAME = ramp("d8281e", "ff7a18", "ffb62c", "ffe27a")
HOT = ramp("ff9a20", "ffd84a", "fff3b0", "ffffff")
PALE = ramp("6f70a2", "9a9cca", "c3c5e8", "eef0ff")


def rocket(i, n=4):
    c = Brush(110, 60, 55, 30)
    t = At(pt(0, 0))
    rng = np.random.default_rng(i + 3)
    # Exhaust: tongues of flame, white next to the nozzle.
    tongues = [(-11, 9), (-20, 11), (-32, 8.5), (-25, 5), (-42, .5), (-26, -4.5), (-34, -8), (-20, -10.5), (-11, -9)]
    for k, size in enumerate((1, .78, .56, .36)):
        c.poly([(-11 + (x + 11) * size * f, y * (.3 + .7 * size) + g * size)
                for (x, y), f, g in zip(tongues, FLICKER[i], rng.uniform(-1, 1, 9))], FIRE[[k] * 4], ink=False, rim=False)
    for x, y in rng.uniform((-41, -9), (-30, 9), (3, 2)):
        c.a |= np.hypot(c.x - x, c.y - y) < 1.2
        c.dots(pt(x, y), 1.2, FIRE[1])
    # Fins behind and below, nozzle, body with its bands, nose and the fin that faces us.
    c.plate([(5, -7), (-3, -17), (-15, -18), (-12, -7)], RED, .5, (.01, -.02))
    c.plate([(5, 7), (-3, 17), (-15, 18), (-12, 7)], RED, .36, (.01, -.02))
    c.turned(t, [-15, -9], [8, 5.5], ARMOUR, curve=.2)
    c.turned(t, [-10, -6, 12], [8.5, 10, 11], ARMOUR, curve=.2)
    m, u, v = c.turned(t, [8, 20], [11.4, 11.4], CREAM, curve=.2)
    c.paint(m & (u > 11) & (u < 14), AMBER)
    c.turned(t, [18, 20, 27, 33, 38, 41, 42], [12, 12, 10.6, 8.2, 5.2, 2.6, .8], RED, curve=.2)
    c.line(pt(23, -7.5), pt(31, -5.2), RED[3] * .4 + 153, .8)
    c.line(pt(1, -9), pt(1, 9), ARMOUR[0], .6)
    for y in (-6, 0, 6):
        c.bolt(pt(4, y), ARMOUR, 1.4)
    c.bolt(pt(17, 5), ARMOUR, 1.4)
    c.scratch(pt(25, 3), pt(29, 5), RED)
    c.plate([(2, -1.8), (-6, -3), (-17, -3), (-17, 3), (-6, 3), (2, 1.8)], RED, .6, (0, -.06), bevel=1)
    return c.finish()


# How far each tongue of flame reaches in each frame.
FLICKER = [(1, 1, 1, 1, .98, 1, .8, 1, 1), (1, .9, .75, 1.1, .84, .9, 1.1, 1, 1), (1, 1, 1.15, .95, .92, 1.1, .7, .9, 1),
           (1, 1.1, .7, 1, 1, .85, 1, 1.1, 1)]


def cloud(seed=8, count=26):
    """The fireball's lumps: place at full size, radius, and how long each one burns, its tilt
    and how long its smoke lasts. Low and wide."""
    rng = np.random.default_rng(seed)
    lumps = []
    for k in range(count):
        a, far = k * 2.4, ((k + .5) / count)**.5
        x, y = cos(a) * far * 72, sin(a) * far * 30
        lumps.append((x, y, rng.uniform(14, 20) * (1.12 - .35 * far), min(1.14, 1.3 - .75 * far + rng.uniform(-.25, .25)), rng.uniform(0, 7),
                      .5 + .5 * sin(x * .085 + 1) * cos(y * .05 - .3) + rng.uniform(-.12, .12)))
    # The outer ones first, so the hot middle lies on top.
    return sorted(lumps, key=lambda q: q[3])


def lump(c, x, y, r, turn, colors, ink):
    for k in range(4):
        a = turn + k * 1.7
        c.limb(pt(x, y) + pt(cos(a), sin(a)) * r * .5, pt(x, y) + pt(cos(a), sin(a)) * r * .55, r * .58, r * .55, colors, ink=ink and not k)
    c.limb(pt(x - .5, y), pt(x + .5, y), r * .85, r * .85, colors, ink=False)


#        spread, lump size, age, star size (0 is none), chips' distance
FRAMES = [(.72, .8, 0, 1.0, .55), (.9, .98, .22, .98, .78), (1, 1.06, .48, .66, .95), (1.06, 1.02, .72, 0, 1.08),
          (1.1, .95, .95, 0, 1.17), (1.14, .84, 1.2, 0, 0), (1.18, .74, 1.45, 0, 0)]


def burst(i):
    spread, size, age, star, flung = FRAMES[i]
    c = Brush(260, 170, 130, 85)
    for x, y, r, burns, turn, lasts in cloud():
        heat = burns - age
        colors = HOT if heat > .62 else FLAME if heat > .36 else GLOWING if heat > .1 else SMOKE
        # The smoke climbs and tears into a few banks, which thin out at their ends.
        left = size * (1 if i < 5 else min(1, .45 + .7 * lasts))
        if i > 4 and lasts < .25 * i - 1:
            continue
        lump(c, x * spread, y * spread - 9 * max(0, age - .5), r * left, turn + age * .5, colors, heat < .36)
    if star:
        c.blast(pt(0, -1), 101 * star, 60 * star, 15, 5, layers=[(1, .86, .7, .54), (1, .8, .58, .36), (1, .76, .5, .26)][i], deep=.58)
    # Chips of armour and burning splinters fly out flat.
    rng = np.random.default_rng(21)
    for k in range(13):
        a, far = k * 2 * pi / 13 + rng.uniform(-.2, .2), rng.uniform(.82, 1)
        d = pt(cos(a), sin(a) * .62)
        p, long = d * 104 * far * flung, rng.uniform(5, 11) * (1.3 - flung * .6)
        if not flung:
            continue
        d = d / (d @ d)**.5
        n = pt(-d[1], d[0])
        if k % 3:
            c.poly([p - d * long, p + n * 2, p + d * 4, p - n * 2], FIRE[[k % 2] * 4], ink=True, rim=False)
        else:
            n, d = mix(n, d, sin(i + k)), mix(d, -n, sin(i + k))
            c.plate([p - d * 5 - n * 2, p + n * 4, p + d * 5, p - n * 3], ARMOUR, .6, bevel=1, rim=False)
    # Embers in the dying smoke.
    if i > 2:
        for x, y in rng.uniform((-80, -34), (80, 20), (26 - 3 * i, 2)):
            p = pt(x, y - 4 * i)
            c.a |= np.hypot(c.x - p[0], c.y - p[1]) < 1.3
            c.dots(p, 1.3, FIRE[1])
            c.dots(p, .6, FIRE[2])
    return c.finish(rim=False)


PUFFS = [[(-5, 3, 6.5), (5, 4, 6), (1, -4, 7.5), (-6, -3, 5), (7, -3, 4.5)], [(5, 2, 7), (-4, -2, 8), (-6, 5, 5), (3, -7, 4.5), (1, 6, 5)],
         [(-7, 1, 5), (0, -6, 5.5), (6, -1, 6), (1, 4, 7.5), (-5, 6, 4)], [(3, -4, 7), (-6, -4, 5), (-3, 4, 7.5), (7, 4, 5), (-8, 1, 4)]]


def puff(i):
    """Without ink, so that it takes the engine's tint cleanly."""
    c = Brush(40, 40, 20, 20)
    for x, y, r in PUFFS[i]:
        c.limb(pt(x, y), pt(x + .5, y), r - .2, r - .2, PALE, ink=False)
    image = c.finish(rim=False)
    edge = (image[:, :, 3] > 0) & ~c.a
    image[edge, :3] = PALE[0] * .8
    return image


def strips():
    return [crop("Rocket", [rocket(i) for i in range(4)], 55, 30), crop("Burst", [burst(i) for i in range(7)], 130, 85),
            crop("Puff", [puff(i) for i in range(4)], 20, 20)]
