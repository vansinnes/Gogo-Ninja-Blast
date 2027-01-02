"""The guard: a patrolling ronin in a wide straw hat, with a bare katana. Also holds what the caster shares with him."""
from math import cos, pi, radians, sin
import numpy as np
from foe_kit import Canvas, GOLD, Strip, crop, joint, pt, ramp, spline

MAROON = ramp("210a1a", "421329", "74243f", "b0475a")
FARMAROON = ramp("14060f", "260b1a", "3f1428", "5c2136")
IRON = ramp("22151f", "4a303a", "82575a", "d6a288")
LACQUER = ramp("2b0c18", "631a2a", "9c2f33", "e88a63")
FARIRON = ramp("170d15", "2c1a23", "4a2f37", "6b464a")
FLAME = ramp("6e0f1c", "b8281f", "f2641f", "ffab45")
FARFLAME = ramp("3f0a16", "6c1518", "973818", "b85c26")
STRAW = ramp("7d3216", "c4601f", "f2943a", "ffd384")
WRAP = ramp("3f2a34", "76545a", "b58c7c", "ecccaa")
FARWRAP = ramp("22141d", "3b2730", "5c4247", "7c5f5c")
EDGE = ramp("7d5a78", "cdb0bd", "fff0dc", "ffffff")
EYE = ramp("ff9a2a", "ffc845", "fff0a0", "fff0a0")
ARM, THIGH, SHIN, BACK = 15, 20, 21, 25  # Upper arm and forearm, upper and lower leg, hip to neck.
BLADE, GRIP = 62, 9


class Body:
    """A pose and its joints. Ankles and hands are targets. lean tilts the torso and nod the head, in degrees."""

    def __init__(self, hip, near, far, hand, other, lean=8, nod=0, toes=(0, 0), sway=0., **more):
        self.hip, self.hand, self.other = pt(*hip), pt(*hand), pt(*other)
        self.lean, self.nod, self.toes, self.sway = lean, nod, toes, sway
        self.__dict__.update(more)
        t = radians(lean)
        self.up = u = pt(sin(t), -cos(t))
        self.front = f = pt(cos(t), sin(t))
        self.neck = self.hip + u * BACK
        self.shoulders = self.neck - u * 5.5 - f * 3, self.neck - u * 5.5 + f * 4
        self.hips = self.hip - f * 1.5, self.hip + f * 2.5
        self.ankles = pt(*near), pt(*far)
        self.knees = [joint(h, a, THIGH, SHIN, -1)[0] for h, a in zip(self.hips, self.ankles)]

    def at(self, forward, up):
        """A spot on the torso, measured from the hip."""
        return self.hip + self.front * forward + self.up * up

    def head(self, forward=2., up=7.):
        """Maps the head's own x and y to the picture."""
        t = radians(self.nod + self.lean * .35)
        centre = self.neck + self.up * up + self.front * forward
        return lambda x, y: centre + pt(cos(t) * x - sin(t) * y, sin(t) * x + cos(t) * y)


def unit(a, b):
    d = b - a
    return d / max(np.hypot(*d), .01)


def ribbon(c, a, via, b, wa, wb, colors, shade=.6, notch=0., **kw):
    """A strip of cloth that bends from a past via to b. notch cuts a swallowtail into its end."""
    t = np.linspace(0, 1, 9)[:, None]
    line = (1 - t)**2 * a + 2 * t * (1 - t) * via + t * t * b
    d = np.gradient(line, axis=0)
    side = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), .01)[:, None]
    wide = side * (wa + (wb - wa) * t)
    c.poly([*(line + wide), b - unit(via, b) * notch, *(line - wide)[::-1]], colors, shade, (.0, -.035), **kw)


def plates(c, top, down, wide, rows, colors, cord, tall=4., flare=.7):
    """Overlapping armour plates, laced together, that hang from top in the direction of down."""
    side = pt(down[1], -down[0])
    for i in reversed(range(rows)):
        a, w = top + down * tall * i, wide + flare * i
        b = a + down * tall * 1.15
        c.poly([a - side * w, a + side * w, b + side * (w + flare), b - side * (w + flare)], colors, .6, (-.022, -.11))
        for k in np.arange(-w + 2, w - .5, 3.6):
            c.line(a + side * k + down * 1.6, a + side * k + down * (tall - 1), cord[2], .55)


def leg(c, hip, knee, ankle, toe, cloth, wrap, cord, wide=8.6):
    """Loose trousers tied below the knee, a bound shin and a straw sandal."""
    down = unit(knee, ankle)
    side = pt(down[1], -down[0])
    f = pt(cos(radians(toe)), sin(radians(toe)))
    up = pt(f[1], -f[0])
    c.limb(ankle - f * 2.6 - up * 1.9, ankle + f * 7.2 - up * 2.6, 2.9, 2.2, wrap, rim=False)
    c.limb(knee, ankle, 4.6, 3.1, wrap, bands=5, rim=False)
    c.line(ankle - f * 5 - up * 4.3, ankle + f * 9 - up * 4.3, cord[1], .8)
    c.line(ankle + f * 1.5 - up * .2, ankle + f * 5.5 - up * 3.8, cord[2], .7)
    hem = knee + down * 9.5
    c.limb(knee, hem, wide - .6, wide - 2.3, cloth, folds=.16)
    c.line(hem + down * 4.5 - side * 4.6, hem + down * 4.5 + side * 4.6, cord[2], .8)
    c.limb(hip, knee, wide, wide - .4, cloth, folds=.1)
    # Pleats.
    for k in (-.45, .05, .5):
        p, q = hip + pt(-k * 9, 4), knee + side * k * wide + down * 2
        c.line(p, q, cloth[0], .6)
        c.line(p + pt(-1, 0), q + pt(-1, 0), cloth[3], .5)


def katana(c, hand, angle):
    """Held at hand, which is just behind its guard. angle is in degrees, 0 is level and positive points down."""
    d = pt(cos(radians(angle)), sin(radians(angle)))
    side = pt(-d[1], d[0])
    x, y = c.x - hand[0], c.y - hand[1]
    along, v = x * d[0] + y * d[1] - 5, -x * d[1] + y * d[0]
    v = v + np.clip(along, 0, 99)**2 * .0012
    tip = np.clip((BLADE - along) / 9, 0, 1)
    shade = np.where(v > .7, .99, np.where(v > -.5, .6, np.where(v > -1.4, .3, .05)))
    c.fill((along > 0) & (along <= BLADE) & (v < 2.5) & (v > 2.5 - 4.8 * tip**.6), shade, EDGE, rim=False)
    # Cord-wrapped handle, pommel and guard.
    c.limb(hand - d * (GRIP + 4), hand + d * 3, 2.5, 2.5, MAROON, rim=False)
    for k in range(-GRIP - 2, 3, 4):
        c.line(hand + d * k - side * 1.2, hand + d * (k + 1.4) + side * 1.2, FLAME[3], .7)
    c.limb(hand - d * (GRIP + 4), hand - d * (GRIP + 3.4), 2.7, 2.7, GOLD, rim=False)
    c.poly([hand + d * i + side * j for i, j in ((3, -5), (5.6, -5), (5.6, 5), (3, 5))], GOLD, .6, (-.1, -.05), rim=False)
    return hand + d * (BLADE + 3) - side * 4


def glint(c, p, size):
    """A spark of light: four thin points round a hot core."""
    u, v = np.abs(c.x - p[0]), np.abs(c.y - p[1])
    for reach, color in ((size, FLAME[3]), (size * .6, EDGE[3])):
        m = (u / reach)**.55 + (v / reach)**.55 < 1
        c.rgb[m] = color
        c.a |= m


def straw_hat(c, H):
    """A cone of straw: strands run from the peak to the brim, with rings of stitching."""
    o, ex, ey = H(0, -22), H(1, 0) - H(0, 0), H(0, 1) - H(0, 0)
    u, v = (c.x - o[0]) * ex[0] + (c.y - o[1]) * ex[1], (c.x - o[0]) * ey[0] + (c.y - o[1]) * ey[1]
    wide, tall = 37, 15.5
    brim = tall + 3.2 * np.sqrt(np.clip(1 - (u / wide)**2, 0, 1))  # The near edge dips towards us.
    half = 2.6 + (wide - 2.6) * np.clip(v / tall, 0, 1)**1.08
    # The dark underside shows below the brim.
    c.fill((v > tall - 1) & (v < brim + 2.2) & (np.abs(u) < wide - 1), np.full(u.shape, .3), FARMAROON, rim=False)
    m = (v > 0) & (v < brim) & (np.abs(u) < half)
    turn = np.arcsin(np.clip(u / half, -1, 1))
    strand = np.floor((turn + pi / 2) * 11)
    down = v / brim
    row = np.floor(down * 6)
    s = .62 - .2 * np.sin(turn - .35) + .07 * (1 - down)
    s += np.where(strand % 2 == 0, .09, -.07) + np.where((strand + row) % 3 == 0, -.12, .03)
    s = np.where((down * 6) % 1 < .17, s - .24, s)
    s = np.where(brim - v < 2.4, .55 + .4 * ((strand % 2 == 0) | (u < 12)), np.where(brim - v < 3.4, .1, s))
    c.fill(m, s, STRAW, rim=False)
    c.limb(H(-1.5, -22), H(1.5, -22), 1.5, 1.5, FLAME, rim=False)
    # A few loose straws.
    for x, y, dx in ((-29, -3.6, -2), (17, -2, 1), (30, -3.6, 3)):
        c.limb(H(x, y), H(x + dx, y + 2.6), .7, .6, STRAW, rim=False)


def arm(c, shoulder, target, cloth, iron, cord):
    """Returns the hand. An iron bracer covers the forearm."""
    elbow, hand = joint(shoulder, target, ARM, ARM, 1)
    d = unit(elbow, hand)
    side = pt(d[1], -d[0])
    c.limb(shoulder, elbow, 5.6, 5.2, cloth, folds=.16)
    c.limb(elbow, hand - d, 4.5, 3.4, iron, bands=3)
    c.line(hand - d * 3 - side * 3.3, hand - d * 3 + side * 3.3, cord[2], .8)
    c.limb(hand, hand + d * 2, 3.6, 3.2, cloth)
    return elbow, hand


def draw(p):
    """The guard. p.blade is the sword's angle, and p.both puts his other hand on it too."""
    c = Canvas(264, 176, 124, 150)
    at, H, sway = p.at, p.head(), p.sway
    # Behind him: scarf tails, torn coat and the empty scabbard.
    knot = p.neck - p.front * 6 - p.up * 1
    for k, (dx, dy) in enumerate(((-21, 15), (-25, 6))):
        end = knot + pt(dx - sway * 1.2, dy - sway * .7 + k)
        ribbon(c, knot, knot + pt(-13, -3 - sway * .5), end, 2.3, 3.4, (FARFLAME, FLAME)[k], .6, notch=4, rim=False)
    c.limb(at(6, 4), at(6, 4) + pt(-44, 15 - sway * .3), 3.1, 2.7, IRON, rim=False)
    c.limb(at(6, 4) + pt(-40, 13.6 - sway * .3), at(6, 4) + pt(-44, 15 - sway * .3), 3.1, 2.8, GOLD, rim=False)
    hem = [(-9, -9), (-13, -17), (-16, -14), (-19, -22), (-21, -17), (-15, 0)]
    c.poly([at(5, 3), at(5, -8), *(at(x, y) - pt(sway * (-y) / 14, 0) for x, y in hem), at(-8, 6)], FARMAROON, .55, (-.015, -.02))

    if not p.both:
        arm(c, p.shoulders[1], p.other, FARMAROON, FARIRON, FARFLAME)
    leg(c, p.hips[1], p.knees[1], p.ankles[1], p.toes[1], FARMAROON, FARWRAP, FARFLAME)
    leg(c, p.hips[0], p.knees[0], p.ankles[0], p.toes[0], MAROON, WRAP, FLAME)

    # Body: cloth, a laced breastplate, and the plates that hang from the belt.
    c.limb(at(0, 2), at(0, BACK - 7), 8.6, 10.4, MAROON, folds=.14)
    plates(c, at(2.4, 20), -p.up, 7.6, 4, IRON, FLAME, tall=4.1, flare=-.15)
    for x, drift, rows in ((6.5, 5, 3), (-3.5, 0, 3)):
        plates(c, at(x, 1), unit(pt(0, 0), pt(drift - sway * .6, 14) - p.front * 2), 4.4, rows, IRON, FLAME, tall=4)
    c.limb(at(-6.6, 3), at(6.8, 2.2), 2.8, 2.8, FLAME, rim=False)
    c.line(at(-8, 2.6), at(7, 1.6), FLAME[1], .5)
    for k in (0, 1):
        ribbon(c, at(-4, 2), at(-6 - k, -4), at(-6 - 4 * k, -11 + 2 * k) - pt(sway, 0), 1.3, 1.7, FLAME, .6 - .2 * k, rim=False)
    c.limb(at(-4, 2.4), at(-3.6, 2.4), 2.3, 2.3, GOLD, rim=False)

    # Head: eyes burn in the shade of the hat, over a scarf pulled up to the nose.
    c.limb(H(-1.5, -1), H(0, 2), 9.4, 8.6, FARMAROON)
    c.poly([H(-1, -5), H(9.6, -5), H(10, 5), H(0, 6)], ramp("14060f", "14060f", "2c0f1c", "2c0f1c"), .3, ink=False, rim=False)
    c.poly([H(3.2, .2), H(9.9, 1.8), H(9.2, 3.8), H(4.8, 3.2)], EYE, .7, ink=False, rim=False)
    c.poly([H(-1.6, .6), H(1, 1.2), H(1, 2.8), H(-.6, 2.4)], EYE, .1, ink=False, rim=False)
    c.poly([H(-9, 4.6), H(0, 5.6), H(10.6, 4.6), H(11, 9), H(5, 14), H(-6, 12)], FLAME, .55, (-.02, -.05), rim=False)
    c.limb(p.neck - p.front * 6.5 - p.up * .6, p.neck + p.front * 7.5 - p.up * .8, 4.4, 4, FLAME, rim=False)
    c.line(H(-7, 8), H(9, 7.8), FLAME[1], .6)
    c.line(p.neck - p.front * 8 - p.up * 1.4, p.neck + p.front * 9 - p.up * 2.6, FLAME[0], .6)
    straw_hat(c, H)
    c.line(H(-6.5, -.2), H(-4, 7), GOLD[2], .6)

    near = joint(p.shoulders[0], p.hand, ARM, ARM, 1)[1]
    d = pt(cos(radians(p.blade)), sin(radians(p.blade)))
    if p.both:
        arm(c, p.shoulders[1], near - d * 8, FARMAROON, FARIRON, FARFLAME)
    tip = katana(c, near, p.blade)
    elbow, _ = arm(c, p.shoulders[0], p.hand, MAROON, IRON, FLAME)
    # Knuckles over the handle, and the big shoulder plate.
    for k in (-2, 0, 2):
        c.line(near + d * k + pt(0, 1), near + d * k + pt(0, 2.4), MAROON[3], .5)
    plates(c, p.shoulders[0] - unit(p.shoulders[0], elbow) * 6, unit(p.shoulders[0], elbow), 6, 4, LACQUER, STRAW, tall=4.2)
    if p.spark:
        glint(c, tip, p.spark)
    return c.finish()


def guard(*args, blade=24., both=False, spark=0., **kw):
    return draw(Body(*args, blade=blade, both=both, spark=spark, **kw))


# One step of a foot: time, ankle x, ankle y and the slant of the foot. It slides back evenly while it is down.
WALK = [(0, 17, -5, -10), (.08, 12.3, -5, 0), (.2, 5.3, -5, 0), (.35, -3.5, -5, 0), (.5, -12.3, -5.5, 6), (.6, -18, -9, 30),
        (.72, -12, -14, 36), (.86, 7, -12, 4), (.94, 15, -8, -12)]


def idle(i, n=6):
    b, late = sin(2 * pi * i / n), sin(2 * pi * i / n - 1)
    return guard((-1, -37 + .8 * b), (-15, -5), (14, -5), (5 + .4 * b, -36 + b), (15, -43 + b), lean=8 + .7 * b, nod=-2,
                 sway=2 * late, blade=23 + 1.5 * late)


def walk(i, n=10):
    t = i / n
    near, far = spline(WALK, t), spline(WALK, t + .5)
    bob, swing = cos(4 * pi * (t - .05)), cos(2 * pi * t)
    return guard((0, -37 + 1.1 * bob), near[:2], far[:2], (5 - 4 * swing, -37 + .8 * bob), (11 + 7 * swing, -40), lean=12,
                 nod=-5, toes=(near[2], far[2]), sway=4 + 2 * sin(4 * pi * t), blade=23 + 2 * swing)


def ready():
    """The sword swings up behind his shoulder as his weight sinks back, then its tip flashes."""
    return [guard((-3, -36), (-17, -5), (15, -5), (4, -50), (0, 0), lean=5, nod=2, sway=0, blade=-38, both=True),
            guard((-5, -35), (-19, -5), (17, -5), (-11, -62), (0, 0), lean=6, nod=1, sway=-3, blade=-95, both=True),
            guard((-5, -33), (-21, -5), (18, -5), (-19, -66), (0, 0), lean=12, nod=-2, sway=-1, blade=-128, both=True, spark=7),
            guard((-4, -32), (-22, -5), (19, -5), (-20, -65), (0, 0), lean=16, nod=-5, sway=1, blade=-134, both=True, spark=11)]


def strike():
    return [guard((5, -33), (-24, -8), (24, -7.4), (19, -76), (0, 0), lean=20, nod=-6, toes=(24, -14), sway=5, blade=-62, both=True),
            guard((8, -30), (-29, -8), (29, -5), (40, -52), (0, 0), lean=28, nod=-10, toes=(32, 0), sway=10, blade=-6, both=True),
            guard((8, -29), (-30, -8), (29, -5), (36, -33), (0, 0), lean=33, nod=-14, toes=(34, 0), sway=9, blade=20, both=True),
            guard((7, -30), (-28, -7.7), (28, -5), (31, -32), (0, 0), lean=30, nod=-12, toes=(30, 0), sway=5, blade=22, both=True)]


def trail(i):
    """The cut's path, from above his hat down to the ground in front of him. It thins out and breaks into embers."""
    c = Canvas(228, 228, 114, 114)
    x, y = c.x, c.y / np.where(c.y > 0, .45, .96)  # Flattened below, so that it skims the ground.
    r, t = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    head, start = [-38, 14, 50, 56, 60][i], [-112, -104, -78, -40, 4][i]
    along = np.clip((t - start) / (head - start), 0, 1)
    thick = 66 * along**1.1 * np.clip((head - t) / 5 + .25, 0, 1)**.5 * [1, 1, .8, .5, .26][i]
    depth = (110 - 8 * (1 - along)**2 - r) / np.maximum(thick, .01)
    inside = (t > start) & (t < head) & (depth >= 0) & (depth <= 1) & (thick > .9)
    if i > 1:
        inside &= (np.sin(r * 1.05 + np.sin(t * .07) * 2) > [-.6, -.1, .2][i - 2]) | (depth < .22)
    out = np.zeros((*r.shape, 4))
    for limit, color, alpha in ((1.01, (150, 18, 40), 130), (.74, (240, 62, 26), 205), (.48, (255, 160, 52), 245),
                                (.25, (255, 244, 206), 255)):
        out[inside & (depth < limit)] = (*color, alpha)
    out[inside & (depth * thick < 1.6)] = (255, 120, 40, 255)
    return out.astype(np.uint8)


def strips():
    moves = {"GuardIdle": [idle(i) for i in range(6)], "GuardWalk": [walk(i) for i in range(10)], "GuardReady": ready(),
             "GuardStrike": strike()}
    return [crop(name, frames, 124, 150) for name, frames in moves.items()] + [
        Strip("GuardTrail", [trail(i) for i in range(5)], 114, 114)]
