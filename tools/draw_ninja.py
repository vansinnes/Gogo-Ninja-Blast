#!/usr/bin/env python3
"""Draws art/Ninja.png and native/HeroFrames.h: every frame of the ninja, posed from a small skeleton.

Run it from anywhere with Python 3, numpy and Pillow. Art pixels are half a game unit. In this file x
points the way he faces, y points down, and (0, 0) is the ground between his feet.
"""
from math import asin, atan2, cos, pi, sin, hypot, radians
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
CW, CH, OX, OY = 128, 116, 62, 106  # Size of a frame, and where (0, 0) is in it.
COLUMNS = 12


def ramp(*colors):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in colors], float)


CLOTH = ramp("12112c", "211f46", "343266", "545093")
FAR = ramp("0a0a1d", "121230", "1c1b40", "2a2856")
STEEL = ramp("24244a", "3d3f70", "646aa6", "a9b4e6")
FARSTEEL = ramp("181836", "262850", "3a3e70", "565c96")
RED = ramp("5e0a2a", "a31234", "e3233f", "ff6a58")
FARRED = ramp("42081f", "6e0d2a", "9c1733", "b8283e")
GOLD = ramp("7a4312", "c07a22", "ffc94a", "fff0a8")
BLADE = ramp("5a7fc0", "9cc8f0", "e8f8ff", "ffffff")
LACQUER = ramp("16122e", "2c2450", "4a3f7c", "8d86c8")
INK = np.array([5, 6, 24.])
RIM = np.array([110, 226, 255.])
LIGHT = np.array([-.38, -.74, .55])


def pt(x, y):
    return np.array([x, y], float)


def mix(a, b, t):
    return a + (b - a) * t


class Canvas:
    def __init__(self, w=CW, h=CH, ox=OX, oy=OY):
        ys, xs = np.mgrid[0:h, 0:w]
        self.x, self.y = xs + .5 - ox, ys + .5 - oy
        self.rgb, self.a = np.zeros((h, w, 3)), np.zeros((h, w), bool)
        self.cloth = np.zeros((h, w), bool)

    def fill(self, mask, shade, colors, ink=True, rim=True):
        if ink:
            self.rgb[grow(mask) & self.a & ~mask] = INK
        band = np.clip((shade * 4).astype(int), 0, 3)
        self.rgb[mask] = colors[band[mask]]
        self.cloth[mask] = rim
        self.a |= mask

    def limb(self, a, b, ra, rb, colors, folds=0., bands=0, **kw):
        """A tapered round limb. folds creases it like cloth, bands splits it into armour plates."""
        d = b - a
        n = max(hypot(*d), .01)
        ux, uy = d / n
        px, py = self.x - a[0], self.y - a[1]
        t = np.clip((px * ux + py * uy) / n, 0, 1)
        r = ra + (rb - ra) * t
        ex, ey = px - t * d[0], py - t * d[1]
        dist = np.hypot(ex, ey)
        nx, ny = ex / r, ey / r
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        s = .46 + .5 * (nx * LIGHT[0] + ny * LIGHT[1] + (nz - .5) * LIGHT[2])
        along = px * ux + py * uy
        across = -px * uy + py * ux
        if folds:
            s += folds * (np.sin(along * .75 + across * .55 + a[0] * .0) > .72) * -1.
        if bands:
            k = (along / n * bands) % 1
            s += np.where(k < .3, .2, 0) - np.where(k > 1 - bands / n * 1.05, .5, 0)
        self.fill(dist <= r, s, colors, **kw)

    def poly(self, points, colors, shade=.5, slope=(0., 0.), **kw):
        points = np.array(points, float)
        inside = np.zeros(self.x.shape, bool)
        for (x1, y1), (x2, y2) in zip(points, np.roll(points, -1, 0)):
            if y1 != y2:
                hit = ((y1 > self.y) != (y2 > self.y)) & (self.x < (x2 - x1) * (self.y - y1) / (y2 - y1) + x1)
                inside ^= hit
        c = points.mean(0)
        self.fill(inside, shade + slope[0] * (self.x - c[0]) + slope[1] * (self.y - c[1]), colors, **kw)

    def line(self, a, b, color, width=.75, over=None):
        d = b - a
        n2 = max(float(d @ d), .01)
        t = np.clip(((self.x - a[0]) * d[0] + (self.y - a[1]) * d[1]) / n2, 0, 1)
        m = np.hypot(self.x - a[0] - t * d[0], self.y - a[1] - t * d[1]) <= width
        self.rgb[m & self.a] = color

    def finish(self, rim=True):
        if rim:
            # Moonlight catches the edges of dark cloth and armour that face up and back.
            up = np.roll(self.a, 1, 0)
            back = np.roll(self.a, 1, 1)
            upback = np.roll(back, 1, 0)
            edge = self.a & self.cloth & (~up | (~back & ~upback))
            soft = edge & ~(~up & ~upback)
            self.rgb[edge] = self.rgb[edge] * .25 + RIM * .75
            self.rgb[soft] = self.rgb[soft] * .45 + INK * .1 + RIM * .36
        edge = grow(self.a) & ~self.a
        self.rgb[edge] = INK
        return np.dstack([self.rgb, (self.a | edge) * 255.]).clip(0, 255).astype(np.uint8)


def grow(m):
    out = m.copy()
    out[1:] |= m[:-1]
    out[:-1] |= m[1:]
    out[:, 1:] |= m[:, :-1]
    out[:, :-1] |= m[:, 1:]
    return out


def joint(a, c, l1, l2, bend):
    """Where the knee or elbow is. bend is 1 or -1, the side it points to. Also returns the reached end."""
    d = c - a
    n = hypot(*d)
    far = min(max(n, abs(l1 - l2) + .1), l1 + l2 - .1)
    c = a + d * (far / max(n, .01))
    t = atan2(d[1], d[0]) + bend * np.arccos(np.clip((l1 * l1 + far * far - l2 * l2) / (2 * l1 * far), -1, 1))
    return a + pt(cos(t), sin(t)) * l1, c


SCABBARD_LONG = 63
THIGH, SHIN, UPPER, FORE = 21, 22, 14, 14


class Pose:
    """Ankles and hands are targets. lean tilts the torso and nod the head, in degrees."""

    def __init__(self, hip, near, far, hand, other, lean=8, nod=0, toes=(0, 0), sway=0., spin=0., crunch=0., tail=0.):
        self.__dict__.update(hip=pt(*hip), near=pt(*near), far=pt(*far), hand=pt(*hand), other=pt(*other), lean=lean,
                             nod=nod, toes=toes, sway=sway, spin=spin, crunch=crunch, tail=tail)


def turn(p, angle, about):
    d = p - about
    return about + pt(d[0] * cos(angle) - d[1] * sin(angle), d[0] * sin(angle) + d[1] * cos(angle))


def leg(c, hip, knee, ankle, toe, far, R):
    cloth, steel, red = (FAR, FARSTEEL, FARRED) if far else (CLOTH, STEEL, RED)
    along = (ankle - knee) / max(hypot(*(ankle - knee)), .01)
    # Tabi boot, with a split toe and a pale sole.
    f = pt(cos(toe), sin(toe))
    up = pt(f[1], -f[0])
    heel, ball = ankle - f * 2.6 - up * 2.2, ankle + f * 7.5 - up * 3.
    c.limb(heel, ball, 3., 2.3, cloth)
    c.limb(knee, ankle, 6.1, 3.7, cloth, folds=.18)
    c.limb(hip, knee, 8.1, 6.6, cloth, folds=.2)
    # Shin guard with red cords.
    front = pt(along[1], -along[0]) * 1.1
    a, b = knee + along * 6.5 + front, ankle - along * 2.5 + front * .6
    c.limb(a, b, 4.4, 3.4, steel, bands=2)
    for p, r in ((a, 4.3), (b, 3.2)):
        side = pt(along[1], -along[0])
        c.line(p - side * r, p + side * r, red[2], .95)


def arm(c, shoulder, elbow, hand, far=False, plate=True):
    cloth, steel, red = (FAR, FARSTEEL, FARRED) if far else (CLOTH, STEEL, RED)
    c.limb(shoulder, elbow, 5.2, 4.3, cloth, folds=.15)
    along = (hand - elbow) / max(hypot(*(hand - elbow)), .01)
    c.limb(elbow, hand - along * 1., 4.1, 3.3, steel, bands=2)
    c.limb(hand, hand + along * 2.2, 3.5, 3.1, cloth)
    side = pt(along[1], -along[0])
    c.line(hand - along * 2.6 - side * 3.1, hand - along * 2.6 + side * 3.1, red[2], .8)
    if plate:
        d = (elbow - shoulder) / max(hypot(*(elbow - shoulder)), .01)
        c.limb(shoulder - d * 1.5, shoulder + d * 7.5, 6.6, 6.1, steel, bands=1.6)


def torso_points(p):
    t = radians(p.lean)
    axis = pt(sin(t), -cos(t))
    size = 27 - p.crunch
    neck = p.hip + axis * size
    return axis, neck


def draw(p, sword_arm=True):
    """Returns the picture, and what the engine needs: shoulder, top of the back, scarf knot and scabbard angle."""
    c = Canvas()
    centre = pt(0, -46)
    R = (lambda q: turn(q, p.spin, centre)) if p.spin else (lambda q: q)
    axis, neck = torso_points(p)
    side = pt(-axis[1], axis[0])  # Towards his front.
    shoulder, back_shoulder = neck - axis * 6 - side * 2.5, neck - axis * 6 + side * 3.5
    nk, na = joint(p.hip - side * .5, p.near, THIGH, SHIN, -1)
    fk, fa = joint(p.hip + side * 2, p.far, THIGH, SHIN, -1)
    ne, nh = joint(shoulder, p.hand, UPPER, FORE, 1)
    fe, fh = joint(back_shoulder, p.other, UPPER, FORE, 1)
    near_toe, far_toe = radians(p.toes[0]) + p.spin, radians(p.toes[1]) + p.spin

    arm(c, R(back_shoulder), R(fe), R(fh), far=True)
    leg(c, R(p.hip + side * 2), R(fk), R(fa), far_toe, True, R)
    leg(c, R(p.hip - side * .5), R(nk), R(na), near_toe, False, R)

    # Body: a wrapped jacket with a crossed collar and the strap that holds the scabbard.
    c.limb(R(p.hip + axis * 1), R(neck - axis * 7), 8.4, 10.3, CLOTH, folds=.16)
    c.line(R(neck - axis * 1 + side * 8), R(p.hip + axis * 7 - side * 3), CLOTH[3], .7)
    c.line(R(neck - axis * 2 + side * 6.6), R(p.hip + axis * 7 - side * 5), INK, .7)
    c.line(R(neck - axis * 3 - side * 7), R(p.hip + axis * 6 + side * 8), RED[1], 1.25)
    c.line(R(neck - axis * 3.6 - side * 7.6), R(p.hip + axis * 5.2 + side * 7.6), RED[0], .6)
    # Jacket skirt, sash, knot and its swinging ends.
    c.poly([R(p.hip + axis * 2 - side * 8.5), R(p.hip + axis * 2 + side * 8.5), R(p.hip - axis * 7 + side * 9),
            R(p.hip - axis * 3.5 + side * 1), R(p.hip - axis * 7 - side * 9.5)], CLOTH, .6, (-.02, -.05))
    for k, (dx, long) in enumerate(((-.5, 13), (-3.5, 10))):
        a = p.hip + axis * 1.5 + side * (5 + dx)
        b = a - axis * long - side * (p.tail * (1 + k * .4) + k * 2)
        m = mix(a, b, .5) - side * (p.tail * .25)
        c.poly([R(a - side * 1.6), R(a + side * 1.6), R(m + side * 2.1), R(b + side * 2.3), R(b - side * 1.5),
                R(m - side * 1.7)], RED, .62 - k * .2, (0, -.03), rim=False)
    c.limb(R(p.hip + axis * 3.6 - side * 6.2), R(p.hip + axis * 2.6 + side * 6.2), 2.9, 2.9, RED, rim=False)
    c.line(R(p.hip + axis * 3.2 - side * 8), R(p.hip + axis * 2.4 + side * 4), RED[1], .5)
    c.limb(R(p.hip + axis * 2.4 + side * 4.4), R(p.hip + axis * 2.5 + side * 4.8), 2.5, 2.5, GOLD, rim=False)

    # Head, in a hood with a peak at the back.
    tilt = radians(p.nod + p.lean * .35)
    hx, hy = pt(cos(tilt), sin(tilt)), pt(-sin(tilt), cos(tilt))
    head = neck + axis * 8.5 + side * 2.2
    H = lambda x, y: R(head + hx * x + hy * y)
    c.poly([H(-3, -11.4), H(-9, -10.5), H(-15.5, -6.2), H(-12.5, -4), H(-10.5, 2), H(-8, 8), H(0, 8)], CLOTH, .42, (.0, -.05))
    c.limb(H(-.8, -.6), H(.6, .8), 11.2, 10.4, CLOTH, folds=0)
    c.line(H(-9, 5), H(-4, -9), CLOTH[3], .6)
    c.line(H(-6.5, 7), H(-2.5, -4), CLOTH[0], .8)
    # Face: shadow, headband and a narrowed eye.
    c.poly([H(-.5, -6.2), H(10.2, -5), H(11.3, .5), H(9.6, 8), H(1, 9), H(-2.3, 2)], FAR, .2, rim=False, ink=False)
    c.poly([H(1.5, 2.5), H(11.3, 1.9), H(9.8, 8), H(2, 9)], CLOTH, .45, (.0, -.05), rim=False, ink=False)
    c.poly([H(-1.8, -6.6), H(10.1, -5.8), H(11.2, -2.2), H(-2.2, -2.4)], RED, .66, (.02, -.08), rim=False, ink=False)
    c.line(H(-1.6, -3.2), H(10.5, -2.8), RED[0], .5)
    c.poly([H(4.4, -1.6), H(10.4, .2), H(9.9, 1.7), H(6, 1.5)], BLADE, .9, rim=False, ink=False)
    # Scarf, wrapped round the neck and folded over the chest.
    c.poly([R(neck - side * 7 - axis * 3), R(neck + side * 9.5 - axis * 2), R(neck + side * 9 - axis * 8),
            R(neck + side * 5.5 - axis * 14), R(neck + side * 1 - axis * 9)], RED, .5, (-.015, -.035), rim=False)
    c.limb(R(neck - side * 6 + axis * .2), R(neck + side * 7 + axis * .6), 5.1, 4.4, RED, rim=False)
    c.line(R(neck - side * 8 + axis * 1), R(neck + side * 9 - axis * 1), RED[1], .6)
    c.line(R(neck - side * 4 - axis * 3), R(neck + side * 9 - axis * 3.4), RED[0], .6)
    if sword_arm:
        arm(c, R(shoulder), R(ne), R(nh))
    # He carries the scabbard flatter the further he leans, so its tip stays off the ground.
    back = neck - axis * 3 - side * 10
    sling = min(radians(78 - .8 * p.lean), asin(min(1, (-4 - back[1]) / SCABBARD_LONG)))
    along = pt(cos(sling), sin(sling)) * SCABBARD_LONG
    if p.spin:
        back = centre + pt(-2, 6) - along / 2
    else:
        back = back - pt(max(0, (back + along)[0] - 30), 0)
    sling += p.spin
    return c.finish(), (R(shoulder), R(back), R(neck - side * 8 - axis * 1), (sling,))


def spline(keys, t):
    """A closed smooth curve through keys, which are (time, values...) in order of time."""
    n = len(keys)
    t %= 1
    i = max([k for k in range(n) if keys[k][0] <= t], default=-1)
    def key(j):
        k = keys[j % n]
        return k[0] + j // n, np.array(k[1:], float)
    (t0, a), (t1, b), (t2, d), (t3, e) = key(i - 1), key(i), key(i + 1), key(i + 2)
    u = (t - t1) / (t2 - t1)
    m1, m2 = (d - a) / (t2 - t0) * (t2 - t1), (e - b) / (t3 - t1) * (t2 - t1)
    return (2 * u**3 - 3 * u**2 + 1) * b + (u**3 - 2 * u**2 + u) * m1 + (-2 * u**3 + 3 * u**2) * d + (u**3 - u**2) * m2


# One stride of a foot: time, ankle x, ankle y and the slant of the foot.
STRIDE = [(0, 23, -5, -12), (.1, 13, -5, 0), (.22, -6, -5, 2), (.34, -25, -9, 38), (.46, -35, -23, 75),
          (.6, -19, -33, 62), (.74, 8, -29, 22), (.88, 27, -17, -12)]
SNEAK = [(0, 20, -5, -8), (.25, 7, -5, 0), (.5, -8, -5, 0), (.65, -14, -9, 28), (.8, 2, -14, 12), (.92, 17, -10, -10)]


def run(i, n=12):
    t = i / n
    near, far = spline(STRIDE, t), spline(STRIDE, t + .5)
    bob = cos(4 * pi * (t - .12)) * 2.2
    swing = cos(2 * pi * t)
    return Pose((0, -43 + bob), near[:2], far[:2], (5 - 17 * swing, -52 - 5 * abs(swing) - 3 * swing),
                (13 + 15 * swing, -52 - 6 * abs(swing) + 2 * swing), lean=20, nod=-9, toes=(near[2], far[2]),
                tail=9 + 2 * sin(4 * pi * t))


def idle(i, n=8):
    b = sin(2 * pi * i / n)
    return Pose((-1, -40 + .9 * b), (-15, -5), (14, -5), (-5 + .4 * b, -41 + 1.3 * b), (17, -47 + 1.3 * b), lean=9 + b * .7,
                nod=-3, toes=(0, 0), tail=1.5 + 1.5 * sin(2 * pi * i / n - 1))


def crouched(i, n=4):
    b = sin(2 * pi * i / n)
    return Pose((-5, -21 + .5 * b), (-16, -5), (16, -5), (1, -17 + b), (19, -20 + b), lean=36, nod=-22, toes=(8, 0),
                crunch=3, tail=5 + b)


def sneak(i, n=8):
    t = i / n
    near, far = spline(SNEAK, t), spline(SNEAK, t + .5)
    b = cos(4 * pi * t)
    return Pose((-4, -22 + .7 * b), near[:2], far[:2], (3 - 6 * cos(2 * pi * t), -18), (19 + 4 * cos(2 * pi * t), -21), lean=38,
                nod=-24, toes=(near[2], far[2]), crunch=3, tail=6 + b)


def air():
    return [Pose((0, -44), (-15, -14), (12, -29), (-10, -50), (20, -62), lean=14, nod=-10, toes=(62, 22), tail=-1),
            Pose((0, -44), (-13, -20), (14, -30), (-12, -54), (21, -60), lean=12, nod=-6, toes=(50, 16), tail=2),
            Pose((0, -44), (-14, -24), (14, -28), (-15, -60), (22, -60), lean=10, nod=0, toes=(38, 10), tail=6),
            Pose((0, -45), (-15, -20), (12, -20), (-18, -66), (23, -66), lean=11, nod=4, toes=(28, 12), tail=11),
            Pose((0, -46), (-13, -13), (10, -11), (-19, -70), (23, -72), lean=13, nod=7, toes=(24, 14), tail=15)]


def land():
    return [Pose((-3, -27), (-17, -5), (17, -5), (-9, -22), (21, -30), lean=32, nod=-14, crunch=2, tail=-4),
            Pose((-2, -32), (-16, -5), (16, -5), (-8, -30), (20, -37), lean=23, nod=-9, crunch=1, tail=0),
            Pose((-1, -37), (-15, -5), (15, -5), (-6, -37), (18, -44), lean=14, nod=-5, tail=2)]


def strike():
    """Body of a standing slash: reach over the shoulder, step in, and settle."""
    return [Pose((-4, -41), (-16, -5), (12, -5), (-14, -76), (19, -52), lean=-2, nod=3, tail=1),
            Pose((3, -36), (-20, -6), (21, -5), (20, -52), (-6, -50), lean=18, nod=-6, toes=(14, 0), tail=8),
            Pose((5, -34), (-21, -7), (22, -5), (16, -38), (-10, -46), lean=25, nod=-10, toes=(20, 0), tail=6)]


def dashing():
    return [Pose((-2, -33), (-34, -13), (20, -12), (-20, -38), (-16, -50), lean=52, nod=-32, toes=(55, -6), tail=14),
            Pose((-2, -33), (-36, -15), (21, -13), (-21, -40), (-17, -52), lean=54, nod=-34, toes=(60, -8), tail=12)]


# One stride up a wall, like STRIDE. The wall is WALL ahead of him, and a flat foot on it stands at SOLE.
WALL, SOLE = 20, 13
CLIMB = [(0, SOLE, -41, -78), (.16, SOLE, -32, -84), (.34, SOLE, -18, -84), (.5, SOLE - 1, -5, -62), (.62, -1, -3, -20),
         (.76, -5, -19, -25), (.9, 5, -37, -58)]


def climbing(i, n=8):
    t = i / n
    near, far = spline(CLIMB, t), spline(CLIMB, t + .5)
    swing = cos(2 * pi * (t - .05))
    bob = cos(4 * pi * (t - .1)) * 1.5
    return Pose((-9, -33 + bob), near[:2], far[:2], (7 - 11 * swing, -60 + 11 * swing), (10 + 7 * swing, -63 - 12 * swing),
                lean=13, nod=-22, toes=(near[2], far[2]), tail=3 + 2 * sin(4 * pi * t))


def sliding(i, n=4):
    """Both feet brake on the wall. The sword hand holds the blade that is stuck in it, above his head."""
    b = sin(2 * pi * i / n)
    return Pose((-13, -27 + .7 * b), (SOLE, -8), (SOLE, -31 + .4 * b), (4, -73 + .5 * b), (17, -50 + .5 * b), lean=-3, nod=4,
                toes=(-72, -84), tail=-3 - 1.5 * b)


def kicking():
    """He faces away from the wall, which is now behind him."""
    return [Pose((-1, -40), (-15, -19), (9, -33), (-14, -52), (19, -62), lean=32, nod=-18, toes=(74, 14), tail=8),
            Pose((1, -43), (-22, -17), (14, -28), (-17, -54), (21, -66), lean=25, nod=-13, toes=(68, 18), tail=12)]


def tucked(angle, open_up=0.):
    q = lambda a, b: mix(np.array(a, float), np.array(b, float), open_up)
    return Pose(q((-7, -37), (-2, -42)), q((0, -25), (-9, -17)), q((6, -26), (9, -24)), q((11, -36), (0, -42)),
                q((15, -38), (18, -50)), lean=mix(52, 22, open_up), nod=mix(22, 0, open_up), toes=(mix(35, 45, open_up), 30),
                crunch=mix(6, 0, open_up), spin=angle, tail=4)


SPINS = 16
POSES = {
    "Idle": [idle(i) for i in range(8)], "Run": [run(i) for i in range(12)], "Air": air(), "Land": land(),
    "Crouch": [crouched(i) for i in range(4)], "Sneak": [sneak(i) for i in range(8)], "Strike": strike(),
    "Dash": dashing(), "Flip": [tucked(2 * pi * i / SPINS) for i in range(SPINS)],
    "Unfold": [tucked(a, o) for a, o in ((.3, .6), (-.75, .35), (-.3, .7))],
    "Climb": [climbing(i) for i in range(8)], "Slide": [sliding(i) for i in range(4)], "Kick": kicking(),
}
# These are drawn a second time without the sword arm, which the engine moves itself during a slash.
SLASHING = ["Idle", "Run", "Air", "Crouch", "Sneak", "Strike", "Land", "Climb", "Slide", "Kick"]


DOTS = 8


def dot(r):
    """A white round brush. The engine tints it and paints the scarf's tails with it."""
    c = Canvas(18, 18, 9, 9)
    return np.dstack([np.full((18, 18, 3), 255), (np.hypot(c.x, c.y) <= r + .2) * 255]).astype(np.uint8)


def blank(w, h, ox, oy):
    return Canvas(w, h, ox, oy)


BLADE_LONG, GRIP = 66, 22  # Art pixels from the guard to the tip, and to the end of the handle.


def katana(blade):
    """Points right. The guard is at GRIP + 4. The scabbard takes the same curve."""
    c = blank(112, 24, GRIP + 4, 12)
    curve = lambda x: -np.clip(x, 0, 99)**2 * .0011 * 1.
    if blade:
        v = c.y - curve(c.x)
        t = c.x / BLADE_LONG
        tip = np.clip((1 - t) * BLADE_LONG / 9, 0, 1)
        m = (c.x > 0) & (t <= 1) & (v < 2.6) & (v > 2.6 - 5.2 * tip**.6)
        # Edge below, temper line, and a dark spine.
        c.fill(m, np.where(v > .9, .99, np.where(v > -.4, .6, np.where(v > -1.5, .3, .05))), BLADE, rim=False)
    c.limb(pt(-GRIP, .4), pt(-3, 0), 2.6, 2.6, CLOTH, rim=False)
    for x in range(-GRIP + 2, -3, 5):
        c.line(pt(x, 0), pt(x + 1.2, 0), RED[2], 1.3)
    c.limb(pt(-GRIP, .4), pt(-GRIP + .6, .4), 2.7, 2.7, GOLD, rim=False)
    c.poly([pt(-2.6, -5.5), pt(.9, -5.5), pt(.9, 5.5), pt(-2.6, 5.5)], GOLD, .6, (-.1, -.05), rim=False)
    return c.finish(rim=False)


def scabbard():
    c = blank(100, 24, 4, 12)
    curve = -np.clip(c.x, 0, 99)**2 * .0011
    v = c.y - curve
    end = SCABBARD_LONG
    m = (c.x > 0) & (c.x < end) & (np.abs(v) < np.where(c.x > end - 3, 2.4, 3.3))
    c.fill(m, .52 - v * .14, LACQUER)
    for a, b, colors in ((0, 3.5, GOLD), (end - 6, end, GOLD), (13, 18, RED), (20, 22, RED)):
        c.fill(m & (c.x >= a) & (c.x < b), .6 - v * .13, colors, ink=False, rim=False)
    return c.finish(rim=False)


def arm_parts():
    """Upper arm with its shoulder plate, then the forearm and fist. Both point right from their joint."""
    a = blank(40, 24, 10, 12)
    a.limb(pt(0, 0), pt(UPPER, 0), 5.2, 4.3, CLOTH, folds=.15)
    plate = blank(40, 24, 10, 12)
    plate.a, plate.rgb = a.a, a.rgb
    plate.limb(pt(-1.5, 0), pt(7.5, 0), 6.6, 6.1, STEEL, bands=1.6)
    b = blank(40, 24, 10, 12)
    b.limb(pt(0, 0), pt(FORE - 1, 0), 4.1, 3.3, STEEL, bands=2)
    b.line(pt(FORE - 2.6, -3.1), pt(FORE - 2.6, 3.1), RED[2], .8)
    # The fist, closed round the handle.
    b.limb(pt(FORE + .5, -1.4), pt(FORE + 1.5, 1.8), 3.7, 3.7, CLOTH)
    for y in (-2.2, 0, 2.2):
        b.line(pt(FORE + 2.4, y), pt(FORE + 4.4, y), CLOTH[3], .5)
    return plate.finish(rim=False), b.finish(rim=False)


TRAIL = 300
HEADS = [-28, 20, 46, 55, 58, 60]  # Degrees from the aim to the blade in each frame.


def trail(i, n=6):
    """The cut's path. It sweeps down through the aim, which points right, then thins out and breaks up."""
    c = Canvas(TRAIL, TRAIL, TRAIL / 2, TRAIL / 2)
    r, t = np.hypot(c.x, c.y), np.degrees(np.arctan2(c.y, c.x))
    head = HEADS[i]
    start = [-96, -96, -86, -62, -32, -2][i]
    along = np.clip((t - start) / (head - start), 0, 1)  # 1 is where the blade is.
    thick = 84 * along**1.15 * np.clip((head - t) / 5 + .25, 0, 1)**.5 * [1, 1, .9, .62, .38, .2][i]
    outer = 143 - 9 * (1 - along)**2
    depth = (outer - r) / np.maximum(thick, .01)
    inside = (t > start) & (t < head) & (depth >= 0) & (depth <= 1) & (thick > .9)
    if i > 2:
        # Streaks open along the path as it fades.
        inside &= (np.sin(r * 1.05 + np.sin(t * .05) * 2) > [-.55, -.1, .25][i - 3] * 1.) | (depth < .22)
    out = np.zeros((TRAIL, TRAIL, 4))
    for limit, color, alpha in ((1.01, (66, 120, 235), 120), (.74, (88, 214, 255), 200), (.48, (196, 250, 255), 245), (.27, (255, 255, 255), 255)):
        out[inside & (depth < limit)] = (*color, alpha)
    out[inside & (depth * thick < 1.6)] = (120, 240, 255, 255)
    return out.astype(np.uint8)


def main():
    cells, points, first = [], [], {}
    for name, poses in POSES.items():
        first[name] = len(cells)
        for p in poses:
            image, at = draw(p)
            cells.append(image)
            points.append(at)
    for name in SLASHING:
        first[name + "Cut"] = len(cells)
        for p in POSES[name]:
            image, at = draw(p, sword_arm=False)
            cells.append(image)
            points.append(at)
    rows = -(-len(cells) // COLUMNS)
    parts = {"Dot": [dot(r + 1) for r in range(DOTS)], "Trail": [trail(i) for i in range(6)], "Katana": [katana(True)],
             "Hilt": [katana(False)[:, :GRIP + 6]], "Scabbard": [scabbard()]}
    parts["UpperArm"], parts["Forearm"] = [[q] for q in arm_parts()]
    width = max(COLUMNS * CW, TRAIL * 6)
    sheet = np.zeros((rows * CH + 18 + 24 + TRAIL, width, 4), np.uint8)
    for i, image in enumerate(cells):
        y, x = i // COLUMNS * CH, i % COLUMNS * CW
        sheet[y:y + CH, x:x + CW] = image
    tiles, y = {}, rows * CH
    for line in (["Dot"], ["Katana", "Hilt", "Scabbard", "UpperArm", "Forearm"], ["Trail"]):
        x = 0
        for name in line:
            h, w = parts[name][0].shape[:2]
            tiles[name] = (x, y, w, h)
            for image in parts[name]:
                sheet[y:y + h, x:x + w] = image
                x += w
        y += parts[line[0]][0].shape[0]
    Image.fromarray(sheet).save(ROOT / "art/Ninja.png", optimize=True)

    out = ["#pragma once", '#include "Sprites.h"', "// Made by tools/draw_ninja.py together with art/Ninja.png. Change the poses there.",
           "// Sizes here are in art pixels, which are half a game unit.", "namespace blast::hero", "{",
           "// The texture's index in the ART list in main.gd.", "inline constexpr int sheet = 6;",
           f"inline constexpr int cellW = {CW}, cellH = {CH}, originX = {OX}, originY = {OY}, columns = {COLUMNS};",
           f"inline constexpr int upperArm = {UPPER}, foreArm = {FORE}, grip = {GRIP}, bladeLong = {BLADE_LONG}, spins = {SPINS}, dotSizes = {DOTS};",
           "// First frame of each move. Those that end in Cut leave out the sword arm.", "enum Move", "{"]
    out += [f"    {k} = {v}," for k, v in first.items()] + ["};"]
    out.append("// Degrees from the aim to the blade in each frame of Trail.")
    out.append(f"inline constexpr float heads[] = {{{', '.join(map(str, HEADS))}}};")
    for name, q in tiles.items():
        out.append("inline constexpr Tile %s = {%d, %d, %d, %d};" % (name, *q))
    out += ["// Where each frame has the sword shoulder, the top of the back and the scarf's knot, from between his feet, and",
            "// the angle that his scabbard hangs at.",
            "struct Joints", "{", "    float shoulderX, shoulderY, backX, backY, knotX, knotY, sling;", "};",
            "inline constexpr Joints joints[] = {"]
    out += ["    {" + ", ".join("%.2ff" % v for q in at for v in q) + "}," for at in points] + ["};", "} // namespace blast::hero", ""]
    (ROOT / "native/HeroFrames.h").write_text("\n".join(out))
    print(len(cells), "frames", sheet.shape)


if __name__ == "__main__":
    main()
