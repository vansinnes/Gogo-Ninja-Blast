"""The flying eye: a bloodshot demon eyeball on bat wings, trailing nerves and a string of prayer beads.

It looks to the right, turned a little towards us. (0, 0) is the eyeball's centre, apart from a bob of two pixels.
"""
from math import cos, pi, radians, sin
import numpy as np
from foe_kit import Canvas, crop, mix, pt, ramp, spline, GOLD, INK, RED

FLESH = ramp("5c0a2c", "a01536", "e03048", "ff7f70")
WHITEOFEYE = ramp("b0705c", "e8b48c", "ffe6b8", "fffbe8")
IRIS = ramp("7a0f1c", "d83018", "ff8a1e", "ffe070")
SKIN = ramp("241040", "3e1b5e", "642c86", "a04eb8")
BONE = ramp("4a1c62", "8a3c9c", "d468c8", "ffb0ec")
FARSKIN = ramp("1a0b2e", "2c1246", "471e62", "6c3282")
FARBONE = ramp("35134a", "642a78", "a04a9e", "c878c0")
CLAW = ramp("7c6a78", "b8a8a4", "f0e4cc", "ffffff")
WET = np.array([255, 255, 255.])

# One wingbeat: time, the angles of the upper arm, forearm and fingers (up is positive), the fan between
# fingers, and how long they reach. Open on the way down, folded on the way up.
BEAT = [(0, 62, 28, 22, 34, 1.), (.15, 40, 14, 6, 38, 1.06), (.3, 8, -6, -18, 36, 1.05), (.45, -22, -30, -44, 26, .96),
        (.6, -4, -48, -58, 24, .9), (.75, 32, -24, -44, 25, .88), (.88, 60, 10, -8, 28, .92)]


def wing(c, root, s, beat, skin, bone, size):
    """A bat wing to the side s. The membrane hangs in scallops between the finger tips, and shows its creases."""
    upper, fore, hand, fan, reach = beat
    way = lambda deg, long: pt(s * cos(radians(deg)), -sin(radians(deg))) * long * size
    elbow = root + way(upper, 12)
    wrist = elbow + way(fore, 12)
    tips = [wrist + way(hand - k * fan, long * reach) for k, long in enumerate((19, 22, 21))]
    hip = root + pt(-s * 2, 11 * size)
    ends = [*tips, hip]
    for k in (2, 1, 0):
        a, b = ends[k], ends[k + 1]
        # Each panel is pulled in towards the wrist between its two ends.
        sag = [mix(a, b, u) + (wrist - mix(a, b, .5)) * .2 * sin(pi * u) for u in (.2, .4, .6, .8)]
        c.poly([wrist, a, *sag, b] + ([root, elbow] if k == 2 else []), skin, .52 - .1 * (k % 2), (-.004, -.012), ink=False)
        # A crease and a vein down the middle of the panel.
        c.line(mix(wrist, sag[1], .3), mix(wrist, sag[1], .88), skin[0], .5)
        v = mix(wrist, sag[2], .55)
        c.line(mix(wrist, sag[2], .2), v, bone[1], .45)
        c.line(v, mix(v, b, .4), bone[1], .45)
    for k, tip in enumerate(tips):
        knuckle = mix(wrist, tip, .5) + (elbow - wrist) * (-.06)
        c.limb(wrist, knuckle, 1.1, .9, bone, ink=False, rim=False)
        c.limb(knuckle, tip, .8, .5, bone, ink=False, rim=False)
        c.line(knuckle, knuckle, bone[3], .6)
    c.limb(root, elbow, 3.1, 2.1, bone, rim=False)
    c.limb(elbow, wrist, 2.2, 1.7, bone, rim=False)
    c.limb(elbow, elbow + pt(.1, 0), 2.3, 2.3, bone, ink=False, rim=False)
    # The thumb claw.
    up = way((upper + fore) / 2 + 65, 1) / size
    c.limb(wrist, wrist + up * 2, 1.9, 1.5, bone, rim=False)
    c.limb(wrist + up * 2.5, wrist + up * 6 + pt(s * 1.5, 0), 1.3, .5, CLAW, rim=False)


def nerve(c, root, long, t, lag, width):
    """A tail of raw nerve. The wave runs down it once a loop."""
    at = lambda u: root + pt(-7 * u**1.5 + 3.6 * u * sin(2 * pi * (t - lag - u * .6)), long * u)
    spots = [at(k / 9) for k in range(10)]
    for k, (a, b) in enumerate(zip(spots, spots[1:])):
        c.limb(a, b, width * (1 - k / 11), width * (1 - (k + 1) / 11), FLESH, rim=False, ink=False)
    for a, b in zip(spots[1:-2:3], spots[2:-1:3]):
        c.line(a, b, FLESH[0], .5)


def beads(c, root, t):
    at = lambda u: root + pt(-5 * u + 2.8 * u * sin(2 * pi * (t - .15 - u * .4)), 17 * u)
    for k in range(5):
        p = at(k / 4.6)
        c.limb(p, p + pt(.1, 0), 1.9, 1.9, GOLD if k == 3 else BONE, rim=False)
    c.limb(at(1.02), at(1.4), .9, 1.7, RED, rim=False)


def ball(c, look, upper, lower):
    """The eyeball in its lids. look moves the iris; upper and lower are where the lids stop."""
    x, y = c.x, c.y
    r = np.hypot(x, y)
    light = .58 + (-x * .4 - y * .74) / 19 * .5 - np.clip(r - 13, 0, 9) * .02
    c.fill(r < 18.6, light, FLESH)
    # Folds and veins over the raw flesh at the back.
    for deg, far in ((158, 8), (184, 9), (212, 7), (128, 8), (238, 6)):
        a, b = (pt(cos(radians(deg + d)), sin(radians(deg + d))) * q for d, q in ((0, 18), (9, 18 - far * .55)))
        e = pt(cos(radians(deg - 4)), sin(radians(deg - 4))) * (18 - far)
        c.line(a, b, FLESH[0], .55)
        c.line(b, e, FLESH[0], .45)
    # The opening sits forward, since it is turned to the right.
    u, v = (x - 3.6) / 13.8, y / 13.6
    hole = u * u + v * v < 1
    top, bottom = upper + 3.2 * u * u + 1.2 * u, lower - 3.6 * u * u
    seen = hole & (y > top) & (y < bottom)
    c.fill(hole, .5 - y * .03 - x * .008, FLESH, rim=False)  # The lids, closed over it.
    c.rgb[hole & (np.abs(y - top + 3) < .5)] = FLESH[1]
    c.fill(seen, .92 - np.hypot(x + 1, y + 2) * .034 - (y < top + 2.2) * .3, WHITEOFEYE, rim=False)
    eyeball = c.rgb.copy()
    for deg in (150, 176, 203, 228, 128, 20, -28):
        d = pt(cos(radians(deg)), sin(radians(deg)))
        n = pt(-d[1], d[0])
        o = pt(3.6, 0)
        a, b, e = o + d * 13.5, o + d * 10 + n * 1.3, o + d * 7.6 - n * .5
        c.line(a, b, FLESH[2], .5)
        c.line(b, e, FLESH[2], .4)
        c.line(b, o + d * 8 + n * 2.6, FLESH[3], .4)
    # Iris, seen a little from the side, with a slit.
    ix, iy = x - look[0], y - look[1]
    q = np.hypot(ix / .86, iy)
    c.fill(seen & (q < 8.4), 1.02 - q * .085 + iy * .035, IRIS, rim=False)
    c.rgb[seen & (q < 7.2) & (q > 3.8) & (np.sin(np.arctan2(iy, ix) * 12) > .5)] = IRIS[1]
    c.rgb[seen & (np.abs(ix) < 2.3 * (1 - (iy / 7.4)**2))] = INK
    c.line(look + pt(-3.2, -4.2), look + pt(-2.4, -4.2), WET, 1.35)
    c.line(look + pt(3, 3.6), look + pt(3.4, 3), IRIS[3], .6)
    flat = ~seen & hole
    c.rgb[flat] = eyeball[flat]  # Nothing drawn on the eye may spill over the lids.
    c.rgb[flat & grow_down(seen)] = FLESH[3]  # A wet lower lid.
    c.line(pt(-9, -12.6), pt(-5.5, -14.8), WET, .8)
    c.line(pt(-11.6, -9.6), pt(-11.6, -9.6), WET, .6)


def grow_down(m):
    return np.roll(m, 1, 0) | np.roll(m, 2, 0)


def horns(c):
    """Three thorns over the brow."""
    for deg, long in ((-108, 5), (-82, 6.5), (-55, 5.5)):
        d = pt(cos(radians(deg)), sin(radians(deg)))
        c.limb(d * 17, d * (18 + long) + pt(-1.5, 0), 2.3, .5, CLAW, rim=False)


# Time, how far the upper lid is down, and where it looks: a narrow glare as the wings push.
GAZE = [(0, -9.5, 8.2, 0), (.3, -7, 9.2, .6), (.5, -6, 9.2, .6), (.75, -9, 8.2, -.4)]


def fly(i, n=8):
    t = i / n
    beat = spline(BEAT, t)
    lid, lx, ly = spline(GAZE, t)
    c = Canvas(160, 130, 80, 64)
    c.y = c.y - round(-2 * sin(2 * pi * (t - .08)))  # The down stroke pushes it up.
    nerve(c, pt(-7, 15), 17, t, .1, 1.9)
    nerve(c, pt(6, 16), 13, t, .3, 1.6)
    wing(c, pt(11, -9), 1, beat, FARSKIN, FARBONE, .86)
    horns(c)
    nerve(c, pt(0, 16), 20, t, 0, 2.3)
    ball(c, pt(lx, ly), lid, 10.5)
    beads(c, pt(-10, 15), t)
    wing(c, pt(-13, -6), -1, beat, SKIN, BONE, 1.)
    return c.finish()


def strips():
    return [crop("WispFly", [fly(i) for i in range(8)], 80, 64)]
