"""The fuse brute: a hunched giant in navy plate armour, with a bazooka on his far shoulder.

He is built like the ninja, from a few joints, but his armour is made of flat plates that hang on little
frames of their own. (0, 0) is the ground between his feet and the tube's mouth is at MOUTH when he fires.
"""
from math import cos, hypot, pi, radians, sin
import numpy as np
from foe_kit import (Canvas, ramp, pt, mix, joint, crop, INK, LIGHT, CLOTH, FAR, RED, FARRED)

ARMOUR = ramp("191a40", "30326c", "50559c", "9aa4e4")
FARARMOUR = ramp("10112c", "1f214c", "343870", "5a62a4")
AMBER = ramp("7a3410", "cc6a18", "ffa820", "ffdc78")
FARAMBER = ramp("54240f", "8f4614", "cc7a1c", "f0aa3c")
SKIN = ramp("5c2a3e", "a05c56", "dc967c", "ffc8a4")
FARSKIN = ramp("421f34", "733f46", "a46a60", "c88c78")
FIRE = ramp("d8281e", "ff8a1a", "ffd84a", "fffbe0")
HOLE = np.array([12, 9, 30.])
MOUTH = (60, -112)


class At:
    """A place to draw from: its own origin and tilt. Whole pixels, so plates don't shimmer as he moves."""

    def __init__(self, o, tilt=0.):
        t = radians(tilt)
        self.o, self.tilt = np.round(o), tilt
        self.u, self.v = pt(cos(t), sin(t)), pt(-sin(t), cos(t))

    def __call__(self, x, y):
        return self.o + self.u * x + self.v * y

    def all(self, *points):
        return [self(*p) for p in points]


class Brush(Canvas):
    """The ninja's brush, with bevelled plates, turned metal, paint on top of a part, bolts and blasts."""

    def __init__(self, w=216, h=164, ox=84, oy=154):
        super().__init__(w, h, ox, oy)
        self.shade = np.zeros((h, w))

    def fill(self, mask, shade, colors, **kw):
        self.shade[mask] = np.broadcast_to(shade, mask.shape)[mask]
        self.last = mask
        super().fill(mask, self.shade, colors, **kw)

    def local(self, at):
        dx, dy = self.x - at.o[0], self.y - at.o[1]
        return dx * at.u[0] + dy * at.u[1], dx * at.v[0] + dy * at.v[1]

    def plate(self, points, colors, shade=.5, slope=(0., 0.), bevel=1.7, **kw):
        """A flat plate whose edges catch the light, or lose it."""
        points = np.array(points, float)
        self.poly(points, colors, shade, slope, **kw)
        x, y, c = self.x[self.last], self.y[self.last], points.mean(0)
        near, glint = np.full(x.shape, 99.), np.zeros(x.shape)
        for a, b in zip(points, np.roll(points, -1, 0)):
            d = b - a
            n = pt(d[1], -d[0]) / max(hypot(*d), .01)
            n = n if n @ (a - c) > 0 else -n
            t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / max(d @ d, .01), 0, 1)
            off = np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
            glint = np.where(off < near, n @ LIGHT[:2], glint)
            near = np.minimum(near, off)
        self.shade[self.last] += np.where(near < bevel, glint * .42, 0)
        self.paint(self.last, colors)
        return self.last

    def turned(self, at, xs, rs, colors, curve=.35, **kw):
        """Metal turned on a lathe along at's x axis, with radius rs at each of xs. curve bends its rings."""
        u, v = self.local(at)
        ny = np.clip(v / np.interp(u, xs, rs), -1, 1)
        u = u + curve * np.interp(u, xs, rs) * np.sqrt(1 - ny * ny)
        r = np.interp(u, xs, rs)
        ny = v / r
        nz = np.sqrt(np.clip(1 - ny * ny, 0, 1))
        lean = np.interp(u + 1, xs, rs) - np.interp(u - 1, xs, rs)
        s = .44 + .5 * (ny * (at.v @ LIGHT[:2]) + (nz - .5) * .5) - np.maximum(lean, 0) * .12
        self.fill((u >= xs[0]) & (u <= xs[-1]) & (np.abs(ny) <= 1), s, colors, **kw)
        return self.last, u, v

    def paint(self, mask, colors, more=0.):
        """New colours on what is there, keeping its light and shade."""
        self.rgb[mask] = colors[np.clip(((self.shade[mask] + more) * 4).astype(int), 0, 3)]

    def hazard(self, mask, at, colors, dark, wide=9., slant=.7, shift=0.):
        """Amber with dark slanting stripes, worn off in a few spots."""
        u, v = self.local(at)
        worn = np.sin(u * 1.9 + 1) * np.sin(v * 1.3 + u * .7) > .86
        stripe = (u + v * slant + shift) % wide < wide * .42
        self.paint(mask & ~stripe & ~worn, colors, .08)
        self.paint(mask & stripe, dark, -.15)

    def bolt(self, p, colors, r=1.9):
        p = np.floor(p) + .5
        self.dots(p, r, INK)
        self.dots(p, r - .7, colors[2])
        self.dots(p - .6, .6, colors[3])

    def dots(self, p, r, color):
        self.rgb[(np.hypot(self.x - p[0], self.y - p[1]) <= r) & self.a] = color

    def scratch(self, a, b, colors):
        self.line(a, b, colors[0], .6)
        self.line(a + pt(1, 1), b + pt(1, 1), colors[3], .45)

    def blast(self, p, rx, ry, spikes, seed, colors=FIRE, layers=(1, .74, .5, .3), deep=.55, squeeze=0.):
        """A jagged star in layers, hottest in the middle. squeeze pushes it to the right."""
        rng = np.random.default_rng(seed)
        turns = (np.arange(spikes * 2) + rng.uniform(-.3, .3, spikes * 2)) * pi / spikes
        long = np.where(np.arange(spikes * 2) % 2, deep, 1) * rng.uniform(.78, 1., spikes * 2)
        for k, size in enumerate(layers):
            self.poly([p + pt(cos(t) * rx * (1 + squeeze * cos(t)), sin(t) * ry) * l * size for t, l in zip(turns, long)],
                      colors[[k] * 4], ink=False, rim=False)


class Pose:
    """Where his parts are. feet are (x, lift, pitch); tube is the mouth's place and tilt; lit is the fuse, 0 to 1."""

    def __init__(self, hip, chest, lean, near, far, hand, tube, nod=0., wave=0., lit=0., flash=0, breath=0., fuse=True):
        self.__dict__.update(hip=pt(*hip), chest=pt(*chest), lean=lean, near=near, far=far, hand=pt(*hand), tube=tube,
                             nod=nod, wave=wave, lit=lit, flash=flash, breath=breath, fuse=fuse)


def leg(c, hip, foot, far):
    cloth, steel, amber = (FAR, FARARMOUR, FARAMBER) if far else (CLOTH, ARMOUR, AMBER)
    x, lift, pitch = foot
    # He tips over the toe or the heel, so that one stays put and the other comes up.
    tip = 20 if pitch > 0 else -13
    boot = At(pt(x + tip, -lift) - At(pt(0, 0), pitch).u * tip, pitch)
    knee, ankle = joint(hip, boot(-1, -12), 23, 21, -1)
    shin = (ankle - knee) / max(hypot(*(ankle - knee)), .01)
    front = pt(shin[1], -shin[0])
    c.limb(knee, ankle, 10.5, 8, cloth, folds=.2)
    c.limb(hip, knee, 16, 12, cloth, folds=.2)
    # Thigh guard, in two layers, and its strap.
    down = (knee - hip) / hypot(*(knee - hip))
    out = pt(down[1], -down[0])
    c.line(hip + down * 19 - out * 13, hip + down * 19 + out * 14, FAR[0], 1.6)
    c.line(hip + down * 18.5 - out * 13, hip + down * 18.5 + out * 14, amber[1], .6)
    # Boot: a thick sole, a heel, the foot and a steel toe cap with bolts.
    c.plate(boot.all((-11, -10), (4, -11), (12, -8), (18, -5), (18, -2), (-12, -2)), cloth, .5, (0, -.02))
    c.plate(boot.all((6, -10), (12, -9), (18, -6.5), (20, -3), (20, -1.5), (5, -1.5)), steel, .66, (.0, -.05))
    c.plate(boot.all((-12, -8), (-6, -8), (-5, -1.5), (-13, -1.5)), steel, .5)
    c.plate(boot.all((-13.5, -2.8), (20.5, -2.8), (21, 0), (-13.5, 0)), cloth, .3, bevel=1.1)
    c.bolt(boot(9, -5.5), steel, 1.6)
    # Greave, in three lames, with the amber ankle strap.
    a, b = knee + shin * 8 + front * 1.5, ankle - shin * 1
    c.limb(a, b, 10.4, 9.2, steel, bands=3)
    side = At(b + shin * 1, 0)
    side.u, side.v = -front, shin
    strap = c.plate([b - front * 10 - shin * 2, b + front * 11 - shin * 2, b + front * 11 + shin * 3, b - front * 10 + shin * 3], amber, .55,
                    bevel=1.)
    c.bolt(b + front * 4 + shin * .5, steel, 1.7)
    # Knee plate.
    k = At(knee + front * 3, 0)
    k.u, k.v = front, shin
    c.plate(k.all((-10, -7), (-5, -11), (6, -11), (11, -6), (10, 5), (4, 9.5), (-6, 9), (-11, 4)), steel, .45, (-.012, -.02))
    m = c.plate(k.all((-7.5, -5.5), (-4, -8), (5, -8), (8.5, -4.5), (7.5, 3.5), (3, 6.5), (-5, 6), (-8, 3)), amber, .58, (-.015, -.03),
                bevel=1.2)
    c.hazard(m, k, amber, FAR if far else CLOTH, 8.5, .8, 2)
    c.bolt(k(-4.5, 3), steel, 1.6)
    c.bolt(k(5, -4.5), steel, 1.6)


def fist(c, p, d, colors, size=8.):
    """A closed glove, its knuckles towards d."""
    n = pt(-d[1], d[0])
    c.limb(p, p + d * 3, size, size - .6, colors)
    for k in (-1, 0, 1):
        q = p + d * 5.5 + n * k * 4.1
        c.limb(q - d * 1.5, q + d * 1, 2.5, 2.3, colors, rim=k == -1)


def far_arm(c, shoulder, tube):
    """Holds the grip under the tube up on his shoulder, elbow down."""
    hand = tube(-26, 17)
    elbow, hand = joint(shoulder, hand, 27, 25, 1)
    up = (hand - elbow) / hypot(*(hand - elbow))
    side = pt(-up[1], up[0])
    c.plate(tube.all((-30, 7), (-22, 7), (-21, 24), (-29, 24)), FARARMOUR, .4)
    c.limb(shoulder, elbow, 10.5, 9, FARSKIN)
    c.limb(elbow, hand - up * 4, 8.8, 8, FARSKIN)
    c.limb(elbow + up * 4, hand - up * 6, 10, 8.6, FARARMOUR, bands=3)
    c.line(hand - up * 6 - side * 9, hand - up * 6 + side * 9, FARAMBER[1], 1.5)
    c.line(hand - up * 6.8 - side * 9, hand - up * 6.8 + side * 9, FARAMBER[2], .6)
    e = At(elbow, 0)
    e.u, e.v = -side, -up
    c.plate(e.all((-7, -6), (6, -7), (11, 0), (5, 9), (-5, 8)), FARAMBER, .5)
    c.bolt(e(2, 1), FARARMOUR, 1.7)
    for k in range(4):
        q = tube(-32 + k * 4.2, 15 + .3 * k)
        c.limb(q, q + tube.v * 4.5 + tube.u, 2.5, 2.4, FARARMOUR, rim=False)


def bazooka(c, t, lit):
    """Its frame is at the middle of the mouth, pointing out of it."""
    # Breech cone, barrel and the flared mouth.
    c.turned(t, [-94, -84, -80], [14, 9.5, 9.5], ARMOUR)
    m, u, v = c.turned(t, [-82, -30], [11, 11], ARMOUR)
    c.hazard(m & (u > -56) & (u < -37), t, AMBER, CLOTH, 11, .9, 3)
    for x in (-57, -36.5):
        c.turned(t, [x - 2, x + 2], [12.6, 12.6], ARMOUR)
        for y in (-8, 0, 8):
            c.bolt(t(x - 4.2 + abs(y) * .12, y), ARMOUR, 1.4)
    m, u, v = c.turned(t, [-30, -25, -16, -7, 0], [11, 12, 15, 19, 21], ARMOUR)
    c.paint(m & (u > -23.5) & (u < -22), ARMOUR, -.35)
    c.paint(m & (u > -22) & (u < -21), ARMOUR, .25)
    c.paint(m & (u > -6) & (u < -4.8), ARMOUR, -.35)
    c.scratch(t(-20, 3), t(-15, 8), ARMOUR)
    c.scratch(t(-18, -6), t(-15.5, -9), ARMOUR)
    c.scratch(t(-29, 4), t(-26, 1), ARMOUR)
    # The mouth: a red lip round a dark bore, which the fuse lights from inside.
    u, v = c.local(t)
    ring = lambda rx, ry, x=0.: np.hypot((u - x) / rx, v / ry) <= 1
    c.fill(ring(10, 21.5), .62 - v * .016 - u * .02, RED)
    c.fill(ring(7.4, 17.6), .5, HOLE[None].repeat(4, 0), ink=False, rim=False)
    inner = ring(7.4, 17.6) & ~ring(7.4, 17.6, -2.2)
    c.fill(inner, .25 + v * .016, ARMOUR, ink=False, rim=False)
    if lit:
        for k, size in enumerate((1, .78, .55, .32)):
            if lit * 1.15 > k * .28:
                c.rgb[ring(7.4 * size * (.5 + .5 * lit), 17.6 * size * (.35 + .65 * lit), -.6) & ring(7.4, 17.6)] = FIRE[k]
        c.paint(ring(10, 21.5) & ~ring(8.4, 19.4) & (v > -14), RED, .25 * lit)
    # Sight, carrying handle, and the fuse that burns down towards the barrel.
    c.plate(t.all((-52, -18), (-42, -18), (-40, -11), (-54, -11)), ARMOUR, .5)
    c.plate(t.all((-50, -21), (-44, -21), (-44, -16), (-50, -16)), AMBER, .6, bevel=1)


def fuse(c, t, lit):
    """A cord out of the chamber. Its spark eats it up as lit goes to 1."""
    cord = [t(-33 - .7 * k + 2.6 * sin(k * .8), -10 - 1.5 * k) for k in range(9)]
    left = cord[:max(3, round(9 - 7 * lit))]
    for a, b in zip(left, left[1:]):
        c.limb(a, b, 1.2, 1.2, SKIN, rim=False)
    if lit:
        c.blast(left[-1], 8, 8, 6, int(lit * 100), deep=.4, layers=(1, .8, .6, .4))


def pack(c, b):
    """Spare rockets in a steel magazine on his back. Its frame is its middle."""
    for x in (-5.5, 5.5):
        r = At(b(x, -24), b.tilt - 90)
        m, u, v = c.turned(r, [-8, 0, 5, 10, 12], [5.2, 5.2, 4.2, 2.2, .6], RED, curve=0)
        c.paint(m & (u < 0), SKIN, .1)
        c.paint(m & (u < -3), ARMOUR)
    c.plate(b.all((-9, 14), (9, 14), (8, 30), (-7, 30)), ARMOUR, .36)
    for y in (18.5, 22.5, 26.5):
        c.line(b(-7, y), b(8, y), INK, .7)
        c.line(b(-7, y + 1.1), b(8, y + 1.1), ARMOUR[2], .45)
    c.plate(b.all((-12, -20), (-8, -25), (10, -25), (14, -20), (14, 14), (10, 18), (-9, 18), (-13, 13)), ARMOUR, .5, (-.018, -.008))
    c.plate(b.all((-14, -21), (-11, -23.5), (13, -23.5), (15, -21), (15, -15), (-14, -15)), ARMOUR, .6, (-.01, -.02))
    c.plate(b.all((-14, 7), (15, 7), (15, 12.5), (-14, 12.5)), AMBER, .5, (-.015, 0), bevel=1.1)
    c.hazard(c.last, b, AMBER, CLOTH, 7, .8)
    c.plate(b.all((-3, -11), (-.5, -11), (6.5, 3), (-10, 3)), AMBER, .6, (-.01, -.02), bevel=1.)
    c.line(b(-1.7, -5), b(-1.7, -1.6), INK, .9)
    c.line(b(-1.7, .9), b(-1.7, 1.1), INK, .8)
    for x in (-11, -1, 9):
        c.bolt(b(x, -19), ARMOUR, 1.5)
    c.scratch(b(-10, -12), b(-7, -8), ARMOUR)


def torso(c, hip, h, breath):
    """h is the frame of his chest."""
    belly = At(hip, h.tilt * .5)
    c.limb(hip + pt(0, -3), h(0, 8), 18, 23, CLOTH, folds=.18)
    c.limb(h(-14, 2), h(10, 2), 23, 20, CLOTH, folds=.18)
    # Belly lames, each under the one above.
    for k in (1, 0):
        w, y = 18 - k * .8, -10 - 7.5 * (1 - k)
        c.plate(belly.all((-w + 1, y - 5), (w + 1, y - 7), (w + 3, y), (w, y + 3), (2, y + 5.5), (-w - 1, y + 4)), ARMOUR, .46 - k * .04, (-.012, -.03))
        c.bolt(belly(-w + 5, y), ARMOUR, 1.4)
        c.bolt(belly(w - 3, y - 2), ARMOUR, 1.4)
    # Breastplate in two halves, the amber strap across it and its buckle.
    b = breath
    c.plate(h.all((6, -16), (20, -18), (27, -8), (27 + b, 4), (20 + b, 14), (4, 17)), ARMOUR, .4, (-.012, -.014))
    c.plate(h.all((-22, -18), (4, -18), (8, -8), (6, 17), (-14, 15), (-24, 4)), ARMOUR, .5, (-.008, -.014))
    # A rolled lower edge with rivets, and breathing slots on his far side.
    c.line(h(-20, 3), h(-12, 11), ARMOUR[0], .6)
    c.line(h(-12, 11), h(4, 12.5), ARMOUR[0], .6)
    c.line(h(-20, 4.2), h(-12, 12.2), ARMOUR[3], .45)
    for x, y in ((-18, 1), (-11, 7.5), (-3, 9)):
        c.bolt(h(x, y), ARMOUR, 1.4)
    for k in range(3):
        c.line(h(13 + k * 3.5, -11 + k), h(16 + k * 3.5, -3 + k), INK, .8)
        c.line(h(14.2 + k * 3.5, -11 + k), h(17.2 + k * 3.5, -3 + k), ARMOUR[3], .4)
    c.scratch(h(14, 2), h(19, 7), ARMOUR)
    c.plate(h.all((-22, -16), (-13, -19), (22, 9), (17, 16)), AMBER, .55, (-.006, -.02), bevel=1.2)
    c.hazard(c.last, At(h.o, h.tilt + 38), AMBER, CLOTH, 9, -.5, 2)
    c.bolt(h(-1, -3.5), ARMOUR, 2.2)
    c.bolt(h(16, 10), ARMOUR, 1.7)
    return belly


def belt(c, b, wave):
    """Tassets, pouch, belt and the red sash with torn ends."""
    c.plate(b.all((-19, -6), (-3, -6), (-3, 8), (-9, 13), (-20, 9)), ARMOUR, .42, (-.01, -.02))
    c.plate(b.all((9, -6), (21, -6), (24, 8), (17, 12), (10, 8)), FARARMOUR, .5, (-.01, -.02))
    c.line(b(-18, 6), b(-9, 9.5), AMBER[1], .9)
    c.line(b(-9, 9.5), b(-4.5, 6), AMBER[1], .9)
    c.bolt(b(-15, 1.5), ARMOUR, 1.5)
    c.plate(b.all((-19.5, -10), (21, -10), (21.5, -3), (-20, -3)), ARMOUR, .46, (-.008, -.03), bevel=1.3)
    for x in (-15, -8, 17):
        c.plate(b.all((x - 2, -11), (x + 2, -11), (x + 2, -2), (x - 2, -2)), ARMOUR, .68, bevel=1.1)
    # Sash ends, the longer one behind, with a notch torn out of each.
    for w, x, long, red in ((wave * .6, 9, 25, FARRED), (wave, 4, 20, RED)):
        c.plate(b.all((x - 3, -5), (x + 4, -5), (x + 6.5 + w * .4, 8), (x + 10 + w, long - 3), (x + 6 + w, long - 6), (x + 5 + w, long + 2),
                      (x + 1 + w, long - 3), (x - 1 + w, long), (x - 2 + w * .4, 8)), red, .55, (-.02, -.008), rim=False, bevel=1)
        c.line(b(x + 1.5, -1), b(x + 3 + w * .7, long - 9), red[0], .6)
    c.limb(b(1, -7), b(12, -6.5), 5, 4.6, RED, rim=False)
    c.line(b(4.5, -11), b(5.5, -3), RED[0], .7)
    c.line(b(8, -10), b(9, -2), RED[1], .7)


def head(c, k, wave):
    """k is the frame of his head. Everything but the eyes is under red cloth."""
    wave = 2 * sin(max(-1.5, min(1.5, wave / 2)))
    # Knot, and two torn tails that flap behind him.
    for long, lift, red in ((25, 4, FARRED), (23, -6, RED)):
        w = wave * (1 if red is RED else -.7)
        c.plate(k.all((-12, -8), (-20, -12 + lift * .5 + w * .5), (-14 - long * .7, -11 + lift + w), (-16 - long, -12 + lift * 1.3 - w * .5), (-15 - long, -9.5 + lift * 1.3 - w * .3),
                      (-13 - long * .8, -7.5 + lift + w * .4), (-15 - long * .9, -3.5 + lift * 1.2 - w), (-22, -3 + lift * .7 + w * .5), (-12, -2)), red, .56, (0, -.035), bevel=1.1)
        c.line(k(-14, -6), k(-12 - long * .7, -7.5 + lift + w * .7), red[0], .6)
    c.limb(k(-2.5, 1), k(1.5, 2), 14.5, 13.5, CLOTH)
    # Face in the shadow of the cloth: brow, broken nose, and two eyes.
    c.plate(k.all((-7, -5), (15, -4), (17, 2), (17, 9), (-8, 9)), CLOTH, .12, bevel=0, rim=False)
    c.plate(k.all((-4, 1), (1, 3.4), (9, 5.5), (10, 2), (13, 1.5), (14.5, 5), (17, 4), (17, 9), (-5, 9)), SKIN, .52, (.0, -.06), bevel=0, rim=False, ink=False)
    c.plate(k.all((-3, -3), (9, .5), (10.5, 4.5), (0, 4.5)), CLOTH, .05, bevel=0, rim=False, ink=False)
    c.plate(k.all((11.5, .8), (17, -3), (17, 4), (12.5, 4.5)), CLOTH, .05, bevel=0, rim=False, ink=False)
    white = ramp("ffb830", "ffe9a0", "ffffff", "ffffff")
    c.plate(k.all((.2, -1.4), (8.6, 1.9), (8.2, 3.8), (2.6, 3.6)), white, .6, (0, -.16), bevel=0, rim=False, ink=False)
    c.plate(k.all((12.6, 2), (16.5, -.4), (16.2, 3), (13.4, 3.9)), white, .6, (0, -.16), bevel=0, rim=False, ink=False)
    # Headscarf: the dome, its folds running to the knot, and the band pulled low over the brow.
    c.plate(k.all((-15, 1), (-16, -6), (-12, -12), (-5, -16), (4, -16), (11, -12.5), (15, -7), (16, -3), (4, -5)), RED, .56, (-.008, -.03))
    for a, b in (((-13, -5), (-2, -14)), ((-12, -4), (6, -11))):
        c.line(k(*a), k(*b), RED[1], .75)
        c.line(k(a[0] + .6, a[1] - 1.2), k(b[0] + .6, b[1] - 1.2), RED[3], .5)
    c.plate(k.all((-16, -7), (-3, -7.5), (10, -4), (17, -7), (17.5, -2.5), (11, 1.4), (-3, -2), (-15, 1)), RED, .66, (-.005, -.04), bevel=1.2)
    c.line(k(-13, -3), k(9, -1.3), RED[0], .5)
    c.limb(k(-14.5, -5), k(-14, -2), 3.8, 3.4, RED)
    # Cloth over the mouth, hanging torn over his collar.
    c.plate(k.all((-15, 1), (-4, 5), (9, 7), (17.5, 5.5), (18, 11), (14, 16), (12, 20), (8, 16.5), (4, 21), (0, 16.5), (-6, 18), (-12, 12)),
            RED, .56, (-.006, -.03), bevel=1.3, rim=False)
    for a, b, tone in (((-11, 5), (6, 11), 0), ((6, 11), (16, 9), 0), ((-8, 10), (5, 15), 1), ((6, 15), (14, 12.5), 1), ((-6, 6), (8, 9), 3)):
        c.line(k(*a), k(*b), RED[tone], .6)


def near_arm(c, shoulder, hand, tilt):
    elbow, hand = joint(shoulder, hand, 25, 22, 1)
    down = (elbow - shoulder) / hypot(*(elbow - shoulder))
    out = pt(-down[1], down[0])
    fore = (hand - elbow) / hypot(*(hand - elbow))
    side = pt(-fore[1], fore[0])
    # Bare upper arm: biceps in front, triceps behind, a crease between them and a strap.
    c.limb(shoulder, elbow, 10.5, 8.5, SKIN)
    c.limb(shoulder + down * 12 - out * 3, shoulder + down * 18 - out * 3, 7.4, 6.6, SKIN, ink=False)
    c.limb(shoulder + down * 13 + out * 5, shoulder + down * 17 + out * 5.5, 4, 3.4, SKIN, ink=False)
    c.line(shoulder + down * 12 + out * 1.5, shoulder + down * 21 + out * 2.5, SKIN[1], .7)
    c.line(shoulder + down * 20 - out * 9, shoulder + down * 20 + out * 9, CLOTH[1], 1.4)
    c.line(shoulder + down * 19 - out * 9, shoulder + down * 19 + out * 9, CLOTH[3], .5)
    fist(c, hand, fore, ARMOUR)
    # Gauntlet, flaring towards the elbow, with an amber guard on it.
    c.limb(elbow + fore * 5, hand - fore * 3, 9.6, 8.6, ARMOUR, bands=2)
    g = At(mix(elbow, hand, .55), 0)
    g.u, g.v = side, fore
    c.plate(g.all((-8, -9), (3, -11), (7, -7), (5, 4), (-1, 8), (-7, 4)), ARMOUR, .6, (-.01, -.02))
    m = c.plate(g.all((-5.5, -6.5), (2, -8.5), (4.5, -5.5), (3, 2.5), (-1, 5), (-5, 2)), AMBER, .58, (-.01, -.03), bevel=1)
    c.hazard(m, g, AMBER, CLOTH, 8, .7, 1)
    c.line(hand - fore * 2.5 - side * 9, hand - fore * 2.5 + side * 9, AMBER[1], 1.3)
    c.line(hand - fore * 3.3 - side * 9, hand - fore * 3.3 + side * 9, AMBER[2], .5)
    # Shoulder: three overlapping plates, the top one painted.
    s = At(shoulder, tilt)
    c.plate(s.all((-16, -3), (14, -2), (14, 4), (9, 7), (-3, 8.5), (-15, 5)), ARMOUR, .5, (-.014, -.02))
    m = c.plate(s.all((-17, -3), (-14, -11), (-6, -16), (5, -16), (13, -11), (17, -3), (15, 2), (5, 4.5), (-6, 4.5), (-16, 2)), ARMOUR, .56, (-.01, -.022),
                bevel=2)
    u, v = c.local(s)
    c.hazard(m & (v > -10 + .012 * u * u) & (v < .5), s, AMBER, CLOTH, 10, .9, 1)
    for x, y in ((-13, -1), (0, 1.8), (13, -1)):
        c.bolt(s(x, y), ARMOUR, 1.7)
    for x in (-10, 8):
        c.bolt(s(x, 5.5), ARMOUR, 1.4)
    c.scratch(s(-5, -14), s(-1, -12), ARMOUR)


def draw(p):
    c = Brush()
    h = At(p.chest, p.lean)
    t = At(pt(*p.tube[:2]), p.tube[2])
    pack(c, At(h(-43, -2), p.lean * .5 - 4))
    c.limb(h(-34, -12), h(-14, -12), 8, 9, CLOTH)
    bazooka(c, t, p.lit)
    if p.fuse:
        fuse(c, t, p.lit)
    leg(c, p.hip + pt(10, 2), p.far, True)
    leg(c, p.hip + pt(-9, 2), p.near, False)
    far_arm(c, h(18, -4), t)
    b = torso(c, p.hip, h, p.breath)
    belt(c, b, p.wave)
    head(c, At(h(1, -29), p.nod), p.wave)
    near_arm(c, h(-28, -7 - p.breath * .6), p.hand, p.lean * .6 - 12)
    if p.flash:
        size = {1: 1, 2: .62}[p.flash]
        c.blast(t(6 + 10 * size, 0), 38 * size, 31 * size, 11, p.flash, squeeze=.25)
    return c.finish()


STAND = (-33, 0, 0), (28, 0, 0)


def idle(i, n=6):
    a = 2 * pi * i / n
    b, late = sin(a), sin(a - .9)
    return Pose((0, -50 + .5 * b), (-4, -79 - 1.6 * b), 9 - b, *STAND, (-37, -39 - 1.5 * late), (57, -117 - 1.5 * late, -9 - .7 * late), nod=5 + b,
                wave=1.6 * late, breath=b)


def step(t):
    """A heavy step: the foot is on the ground for 0.6 of the time, moving back evenly."""
    t %= 1
    if t < .6:
        return 24 - 48 * t / .6, 0, max(0, t - .48) * 190
    u = (t - .6) / .4
    return -24 + 48 * u * u * (3 - 2 * u), 9 * sin(pi * u)**.8, mix(23, -10, u)


def walk(i, n=8):
    t = i / n
    near, far = step(t), step(t + .5)
    drop, side = cos(4 * pi * (t - .1)), cos(2 * pi * t)
    return Pose((0, -51 + 2 * drop), (-2 + side, -80 + 2.6 * drop), 12 + 2 * side, (near[0] - 5, *near[1:]), (far[0] + 5, *far[1:]),
                (-35 - 7 * side, -39 + 2 * drop), (58 + side, -117 + 2.4 * cos(4 * pi * (t - .16)), -8 + 1.5 * side), nod=6 - side,
                wave=2.5 * sin(4 * pi * t - 1))


def aimed(k, lit=0., kick=0., flash=0, wave=0., fuse=True):
    """k goes from standing to a low stance with the tube level. kick throws him back."""
    q = lambda a, b: mix(np.array(a, float), np.array(b, float), k)
    back = pt(-kick, 0)
    return Pose(q((0, -50), (-1, -45)) + back * .5, q((-4, -79), (-2, -76)) + back, mix(9, 12, k) - kick * 1.1, *STAND,
                q((-37, -39), (-42, -42)) + back * 1.3, (*(q((57, -117), MOUTH) + back * 1.1 + pt(0, -kick * .35)), mix(-9, 0, k) - kick * .9),
                nod=mix(5, 2, k) - kick * .6, wave=wave, lit=lit, flash=flash, fuse=fuse)


def aim():
    return [aimed(.35, .2, wave=1), aimed(.85, .45, wave=-1), aimed(1.08, .75, wave=1.5), aimed(1, 1, wave=-1.5)]


def fire():
    return [aimed(1, 1, 3, 1, 3, False), aimed(1, .6, 9, 2, 6, False), aimed(.95, .3, 7, 0, 5, False),
            aimed(.7, 0, 3, 0, 2, False), aimed(.35, 0, 0, 0, 0)]


def strips():
    moves = {"BruteIdle": [idle(i) for i in range(6)], "BruteWalk": [walk(i) for i in range(8)], "BruteAim": aim(), "BruteFire": fire()}
    return [crop(name, [draw(p) for p in poses], 84, 154) for name, poses in moves.items()]
