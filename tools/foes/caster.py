"""The caster: a shuriken thrower behind a white fox mask, in wide purple sleeves."""
from math import cos, pi, sin
import numpy as np
from foe_kit import Canvas, GOLD, INK, crop, joint, mix, pt, ramp
from foes.guard import ARM, Body, EYE, glint, leg, plates, ribbon, unit

ROBE = ramp("1c0f33", "3a1f63", "66389c", "a468d8")
FARROBE = ramp("110a22", "22123f", "3b2163", "55348a")
SHADE = ramp("140b26", "281645", "45276f", "70459f")
SASH = ramp("5c0d4a", "a81c78", "ea44b0", "ff9ad8")
FARSASH = ramp("380a33", "661550", "962a76", "bb4a94")
BONE = ramp("9a7488", "e0c6c0", "fff4e0", "ffffff")
VERMILION = ramp("7e0f24", "c41f2c", "f0402f", "ff8a50")
HOT = ramp("7a1420", "d8341e", "ffc27a", "fff6dc")
BRACE = ramp("241538", "49305f", "7d5f96", "c8a6d8")


def star(c, at, size, angle):
    """A four-point throwing star: each point has a bright and a dark bevel, round a pale hub with a hole."""
    x, y = c.x - at[0], c.y - at[1]
    u, v = x * cos(angle) + y * sin(angle), y * cos(angle) - x * sin(angle)
    r = np.hypot(u, v)
    a = (np.arctan2(v, u) + pi / 4) % (pi / 2) - pi / 4  # Angle from the nearest point's spine.
    notch = .3  # How far from the middle the corners between two points are, across and up.
    edge = size * notch / (np.cos(a) * notch + np.abs(np.sin(a)) * (1 - notch))
    facing = np.arctan2(y, x) - a + np.where(a > 0, pi / 2, -pi / 2)  # Which way each bevel looks.
    light = .5 - .24 * np.cos(facing - .9)
    c.fill(r < edge, np.where(edge - r < size * .07, .9, light), HOT, rim=False)
    hub = size * .31
    c.fill(r < hub, .95 - .25 * (x + y) / hub, BONE, ink=size > 12, rim=False)
    if size > 12:
        c.rgb[(r < hub) & (r > hub - 1.1)] = HOT[3]
    c.rgb[r < max(size * .11, .9)] = INK


def sleeve(c, shoulder, target, hang, robe, sash, brace, star_angle=None, twirl=False):
    """An arm in a sleeve that falls open at the wrist. hang is where its hem falls to, from the wrist.
    With twirl the star turns on his raised finger instead of sitting in his fist."""
    elbow, hand = joint(shoulder, target, ARM, ARM, 1)
    d = unit(elbow, hand)
    hang = pt(*hang)
    wrist = hand - d * 5
    if star_angle is not None:
        star(c, hand + (pt(4, -10) if twirl else d * 5), 11, star_angle)
    # The dark inside of the sleeve, then the bound forearm, then the cloth itself.
    c.poly([wrist - pt(0, 3), wrist + d * 3.4, wrist + d * 3 + hang, wrist + hang * .9 - d * 5], FARROBE, .2, rim=False)
    c.limb(elbow, hand - d, 3.7, 3, brace, bands=4, rim=False)
    c.limb(hand, hand + d * 2.4, 3.3, 2.8, brace, rim=False)
    if twirl:
        c.limb(hand + pt(2, -1), hand + pt(4, -8), 1.5, 1.2, brace, rim=False)
    side = pt(d[1], -d[0])
    c.limb(shoulder, elbow, 6, 6.2, robe, folds=.16)
    lower = [wrist + hang, wrist + hang * 1.06 - d * 5, mix(elbow, wrist, .2) + hang * .72]
    c.poly([elbow + side * 5.2, wrist + side * 4.6, wrist + d * 1.5, *lower, elbow - side * 4.6], robe, .56, (-.014, -.022))
    for k in (.25, .6):
        c.line(mix(elbow, wrist, k + .1), mix(lower[2], lower[0], k) - hang * .12, robe[0], .6)
        c.line(mix(elbow, wrist, k + .1) + pt(1, 0), mix(lower[2], lower[0], k) - hang * .3 + pt(1, 0), robe[3], .5)
    for p, q in ((wrist + d * 1.2 + side * 2, lower[0] - hang * .04), (lower[0] - hang * .05, lower[1] - hang * .05),
                 (lower[1] - hang * .05, lower[2])):
        c.line(p, q, sash[2], .95)
    return hand, d


def mask(c, H):
    """A lacquered fox face with its snout to the right."""
    for tip, a, b, inner in (((8.5, -20), (4, -7), (12, -5), False), ((-5, -22), (-7, -6), (3.5, -8.5), True)):
        c.poly([H(*a), H(*tip), H(*b)], BONE, .55 if inner else .3, (-.03, -.01), rim=False)
        m = mix(pt(*a), pt(*b), .55)
        c.poly([H(*mix(m, pt(*a), .5)), H(*mix(m, pt(*tip), .68)), H(*mix(m, pt(*b), .5))], VERMILION, .45, ink=False, rim=False)
    c.poly([H(*q) for q in ((-7, -7), (2, -9.5), (10.5, -7), (12.5, -1), (19, 3.6), (18.6, 6), (11, 9.5), (4, 10.5), (-3, 5.5),
                            (-7.5, 0))], BONE, .62, (-.012, -.045), rim=False)
    c.line(H(-3, 5.5), H(4, 10), BONE[1], 1)
    c.line(H(4, 9.6), H(11, 8.8), BONE[1], 1)
    # Nose, mouth and the shaded bridge of the snout.
    c.line(H(11.6, -.5), H(16, 3), BONE[3], .7)
    c.limb(H(17.8, 3.9), H(18.3, 4.1), 1.3, 1.2, FARROBE, ink=False, rim=False)
    c.line(H(9.5, 7), H(16.5, 6.3), VERMILION[1], .6)
    # Slit eyes lined in red, a gold flame on the brow, and whisker strokes.
    for x, w in ((-.5, 1.), (9, .62)):
        c.poly([H(x - 4.6 * w, -3.4), H(x + 3.6 * w, .2), H(x + 2.4 * w, 2.4), H(x - 2 * w, 1.2)], VERMILION, .6, ink=False, rim=False)
        c.poly([H(x - 2.8 * w, -1.6), H(x + 3 * w, .6), H(x + 1.8 * w, 1.8), H(x - 1 * w, .9)], FARROBE, .1, ink=False, rim=False)
        c.line(H(x + .4, .6), H(x + 1.2, .9), EYE[1], .6)
    c.poly([H(4.2, -8.4), H(6.6, -5), H(5.2, -1.8), H(3.4, -5)], GOLD, .6, (0, -.06), ink=False, rim=False)
    for y in (3.6, 6):
        c.line(H(-2.6 + y * .3, y), H(3.6, y + .5), VERMILION[2], .7)


def draw(p):
    """p.star is the angle of the shuriken in his hand, or None. p.hangs says where his sleeves fall, near one first."""
    c = Canvas(200, 170, 96, 145)
    at, sway, H = p.at, p.sway, p.head(1.5, 9)
    # Behind him: a fox's tail of hair, the mask's cords, and the ends of the sash.
    root = H(-9, -5)
    mid, end = root + pt(-17 - sway, -5 + sway * .4), root + pt(-22 - sway * 2, 24 + sway * -.9)
    ribbon(c, root, mid, end, 3.4, 5.4, SHADE, .5)
    ribbon(c, mix(mid, end, .62) + pt(3.4, -1), end + pt(1, -4), end + pt(3, 11), 5.2, .6, BONE, .62, rim=False)
    c.line(root + pt(-3, 0), mix(mid, end, .45) + pt(4, 0), SHADE[3], .6)
    for k in (0, 1):
        a = at(-6, 2)
        ribbon(c, a, a + pt(-7 - sway * .4, 5), a + pt(-11 - 5 * k - sway * 1.5, 25 - 7 * k - sway * .5), 2.4, 3.6,
               (FARSASH, SASH)[k], .58, notch=3.5, rim=False)

    sleeve(c, p.shoulders[1], p.other, p.hangs[1], FARROBE, FARSASH, SHADE)
    leg(c, p.hips[1], p.knees[1], p.ankles[1], p.toes[1], FARROBE, SHADE, FARSASH, 7.6)
    leg(c, p.hips[0], p.knees[0], p.ankles[0], p.toes[0], ROBE, BRACE, SASH, 7.6)

    # Robe with crossed collars, a short split skirt, and the wide sash with spare stars in it.
    c.limb(at(0, 2), at(0, 18), 7.6, 9.6, ROBE, folds=.16)
    c.poly([at(-3, 24), at(4, 24), at(8.6, 6), at(5, 5)], SHADE, .5, rim=False, ink=False)
    c.line(at(-3, 23), at(7, 7), SASH[2], 1.1)
    c.line(at(-4.6, 22), at(5.2, 6), INK, .6)
    c.line(at(7.4, 20), at(3, 14), SASH[1], .9)
    for a, b, drift in ((-8.4, 1.5, -2), (1, 8.6, 2)):
        foot = -11 - abs(drift)
        c.poly([at(a, 2), at(b, 2), at(b + drift, foot) - pt(sway * .7, 0), at(a + drift, foot + 1) - pt(sway * .7, 0)],
               ROBE, .56, (-.02, -.03))
        c.line(at(b + drift, foot + 1) - pt(sway * .7, 0), at(a + drift, foot + 2) - pt(sway * .7, 0), SASH[2], .9)
    c.limb(at(-5.2, 4), at(5.4, 3.4), 4, 4, SASH, rim=False)
    c.line(at(-9, 5.4), at(9, 4.6), SASH[3], .5)
    c.line(at(-9, 2), at(9, 1.2), SASH[1], .6)
    c.line(at(-9, 3.7), at(9, 2.9), GOLD[2], .7)
    star(c, at(5.4, 1.4), 5.6, .4)

    # Head: a dark hood, the mask tied over it, and a thick collar of magenta cloth.
    c.limb(H(-3, -2), H(0, 1), 10.4, 9.6, SHADE)
    c.limb(p.neck - p.front * 5.5, p.neck + p.front * 7 - p.up * .6, 4.9, 4.2, SASH, rim=False)
    c.poly([p.neck + p.front * q + p.up * r for q, r in ((-7, -2), (8, -3), (4, -12), (-1, -8))], SASH, .5, (-.015, -.04), rim=False)
    c.line(p.neck - p.front * 9 - p.up * 1.2, p.neck + p.front * 9 - p.up * 2, SASH[1], .7)
    c.line(H(-12.5, -3), H(-6, -2.2), VERMILION[2], 1)
    mask(c, H)

    hand, d = sleeve(c, p.shoulders[0], p.hand, p.hangs[0], ROBE, SASH, BRACE, p.star, p.twirl)
    elbow = joint(p.shoulders[0], p.hand, ARM, ARM, 1)[0]
    plates(c, p.shoulders[0] - unit(p.shoulders[0], elbow) * 5, unit(p.shoulders[0], elbow), 5, 2, BRACE, SASH, tall=4.2)
    if p.raised:
        mask(c, H)  # The arm passes behind his snout.
    if p.spark:
        glint(c, hand + d * 4.5, p.spark)
    return c.finish()


def caster(*args, star=None, twirl=False, raised=False, spark=0., hangs=((-2, 15), (-2, 14)), **kw):
    return draw(Body(*args, star=star, twirl=twirl, raised=raised, spark=spark, hangs=hangs, **kw))


def idle(i, n=8):
    t = 2 * pi * i / n
    b, late = sin(t), sin(t - 1)
    return caster((-1, -39 + .8 * b), (-12, -5), (11, -5), (23, -47 + 1.1 * b), (17, -36 + b), lean=5 + .7 * b, nod=-1,
                  sway=2.5 * late, star=i * pi / n, twirl=True, hangs=((-3 - 1.5 * late, 15), (-3 - 1.5 * late, 13)))


def ready():
    """He sinks onto his back leg, points at his target and draws the star back until it flashes."""
    return [caster((-3, -37), (-15, -5), (14, -5), (8, -58), (22, -48), lean=1, nod=2, star=.3, hangs=((1, 15), (1, 13))),
            caster((-6, -35), (-19, -5), (15, -6), (-18, -70), (26, -58), lean=-7, nod=5, toes=(0, -8), star=-.2, sway=-3,
                   hangs=((5, 15), (-3, 14))),
            caster((-7, -33), (-21, -5), (16, -7), (-32, -68), (28, -62), lean=-11, nod=7, toes=(0, -18), star=-.6, sway=-2, spark=8,
                   hangs=((3, 16), (-4, 14))),
            caster((-7, -33), (-21, -5), (16, -7), (-33, -66), (28, -62), lean=-12, nod=7, toes=(0, -18), star=-.7, sway=0, spark=12,
                   hangs=((1, 16), (-3, 15)))]


def throw():
    """The arm is fully out as the star leaves it, swings through, and comes back to the idle pose."""
    return [caster((12, -35), (-20, -9), (24, -5), (42, -66), (-10, -44), lean=19, nod=-3, toes=(36, 0), sway=8, raised=True,
                   hangs=((-13, 9), (-9, 11))),
            caster((9, -33), (-21, -9), (23, -5), (38, -44), (-14, -46), lean=27, nod=-9, toes=(36, 0), sway=9, hangs=((-11, 12), (-10, 9))),
            caster((7, -34), (-19, -7.5), (21, -5), (27, -32), (-8, -42), lean=23, nod=-8, toes=(28, 0), sway=5, hangs=((-3, 15), (-5, 13))),
            caster((4, -36), (-16, -6), (17, -5), (22, -36), (5, -38), lean=15, nod=-5, toes=(12, 0), sway=1, hangs=((2, 15), (1, 14))),
            caster((1, -38), (-13, -5), (13, -5), (20, -42), (14, -36), lean=8, nod=-2, sway=-2, hangs=((0, 15), (0, 13)))]


def shuriken():
    c = Canvas(44, 44, 22, 22)
    star(c, pt(0, 0), 17.5, pi / 2)
    return c.finish(rim=False)


def strips():
    moves = {"CasterIdle": [idle(i) for i in range(8)], "CasterReady": ready(), "CasterThrow": throw()}
    return [crop(name, frames, 96, 145) for name, frames in moves.items()] + [crop("Shuriken", [shuriken()], 22, 22)]
