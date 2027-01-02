"""The kite runner: a wild-haired acrobat who leaps and glides down on the kite from his back, sickle first."""
from math import cos, hypot, pi, radians, sin
import numpy as np
from foe_kit import BLADE, GOLD, INK, RED, FARRED, Canvas, crop, joint, mix, pt, ramp

TEAL = ramp("0a2744", "10506e", "1c8597", "5fd0c8")
FARTEAL = ramp("071a30", "0b3049", "125468", "257f88")
HAIR = ramp("0a3152", "0f6a8c", "18a5b4", "8ff5ea")
NAVY = ramp("10122e", "1f2450", "343c78", "5d69ad")
SKIN = ramp("6d4460", "b0766f", "ecb795", "ffe6c4")
WRAP = ramp("5a5480", "a59bb8", "e6dcd8", "fffdf0")
FARWRAP = ramp("35325c", "62597f", "9488a4", "b9adc0")
WOOD = ramp("5c2416", "a8481c", "ef8a2c", "ffd37a")
OX, OY = 100, 148  # Where (0, 0) is on the canvas.
THIGH, SHIN, UPPER, FORE = 20, 21, 13, 14


def sweep(c, points, widths, colors, shade=.5, across=.25, folds=0., phase=0., **kw):
    """A brush pulled along a bent path: hair, cloth and curved blades. across lights its left side."""
    # Work only on the pixels around the path.
    reach = max(widths) + 1
    (x0, y0), (x1, y1) = np.min(points, 0) - reach, np.max(points, 0) + reach
    box = np.ix_((c.y[:, 0] > y0) & (c.y[:, 0] < y1), (c.x[0] > x0) & (c.x[0] < x1))
    cx, cy = c.x[box], c.y[box]
    best, t, side = np.full(cx.shape, 1e9), np.zeros(cx.shape), np.zeros(cx.shape)
    n = len(points) - 1
    for i, (a, b) in enumerate(zip(points, points[1:])):
        d = b - a
        long = max(hypot(*d), .01)
        px, py = cx - a[0], cy - a[1]
        u = np.clip((px * d[0] + py * d[1]) / long**2, 0, 1)
        dist = np.hypot(px - u * d[0], py - u * d[1])
        near = dist < best
        best[near], t[near] = dist[near], ((i + u) / n)[near]
        side[near] = ((px * d[1] - py * d[0]) / long)[near]
    w = np.interp(t, np.linspace(0, 1, len(widths)), widths)
    s = shade + across * side / np.maximum(w, .5)
    if folds:
        s = s + folds * np.sin(t * 15 + side * .35 - phase)
    mask, tone = np.zeros(c.x.shape, bool), np.zeros(c.x.shape)
    mask[box], tone[box] = best <= w, s
    c.fill(mask, tone, colors, **kw)


def bent(a, b, bow, n=7):
    """Points from a to b, bowed to one side."""
    d = b - a
    return [a + d * t + pt(d[1], -d[0]) * bow * 4 * t * (1 - t) for t in np.linspace(0, 1, n)]


def streamer(c, root, angle, long, phase, colors, wide=4.6, wave=8.):
    """A scarf's tail. Waves run from the knot to the end, which is cut like a swallow's tail."""
    d = pt(cos(angle), sin(angle))
    p = pt(-d[1], d[0])
    at = lambda s: root + d * long * s + p * (sin(7 * s - phase) * wave * s**.8 + 5 * s * s)
    path = [at(s) for s in np.linspace(0, 1, 15)]
    sweep(c, path, [2.6, wide, wide * .8, wide * 1.15], colors, .5, .2, .24, phase, rim=False)
    e = path[-1] - path[-2]
    e /= hypot(*e)
    q = pt(-e[1], e[0]) * wide
    c.poly([path[-1] - e * 2 + q * 1.05, path[-1] + e * 8 + q * 1.3, path[-1] + e * 3, path[-1] + e * 9 - q * 1.2,
            path[-1] - e * 2 - q * 1.05], colors, .62, (0, -.05), rim=False, ink=False)


def kite(c, at, tilt, size, fold, phase, tail=1.):
    """at is where the spars cross. fold squeezes its width, from 1 when it is wide open."""
    down, right = pt(-sin(tilt), cos(tilt)), pt(cos(tilt), sin(tilt))
    half, top, low = size * fold, size * .78, size * 1.2
    px, py = c.x - at[0], c.y - at[1]
    u, v = (px * right[0] + py * right[1]) / half, px * down[0] + py * down[1]
    at_kite = lambda a, b: at + right * half * a + down * b
    # The tail, a cord with bows on it.
    end = at_kite(0, low)
    cord = [end + pt(-3.2 * k + sin(k * .9 - phase) * (.9 + k * .32), k * 2.7) * tail for k in range(11)]
    cord = [pt(q[0], min(q[1], -3)) for q in cord]  # It drags along the ground.
    for a, b in zip(cord, cord[1:]):
        c.limb(a, b, .6, .6, WRAP, rim=False)
    for k, colors in ((3, RED), (6, WRAP), (9, RED)):
        q = pt(4, sin(phase + k) * 2)
        for s in (-1, 1):
            c.poly([cord[k], cord[k] + q * s + pt(0, -2.4), cord[k] + q * s + pt(0, 2.4)], colors, .6, rim=False)
    # Cloth sags between the spars and ripples along its rear edges.
    y = np.where(v < 0, 1 + v / top, 1 - v / low)
    edge = y - .13 * np.sin(np.clip(y, 0, 1) * pi) * (1 + .5 * np.sin(v * .3 - phase))
    m = (np.abs(u) < edge) & (y > 0)
    s = .62 - .2 * (u > 0) + .1 * np.sin(v * .22 + u * 2.5 - phase) - .12 * (v > 0)
    c.fill(m, s, RED)
    rest = edge - np.abs(u)
    paint = lambda where, colors, lift=.16: c.fill(m & where, s + lift, colors, ink=False, rim=False)
    paint(rest < .13, WRAP)
    paint((rest < .19) & (rest >= .13), RED, -.4)
    paint((v > low * .42) & (v < low * .52) | (v > low * .6) & (v < low * .67), WRAP)
    # The crest: three swirling flames on a white disc.
    r, turned = np.hypot(u * size * .95, v) / size, np.arctan2(v, u * size)
    paint(r < .37, RED, -.45)
    paint(r < .33, WRAP)
    paint((r < .28) & (np.sin(3 * turned + r * 17) > .1), RED, 0)
    paint(r < .06, RED, -.4)
    # Spars, lashed where they cross, with gilded tips.
    tips = [at_kite(0, -top - 1), at_kite(0, low + 1), at_kite(-1, 0), at_kite(1, 0)]
    for a, b in (tips[:2], tips[2:]):
        bow = bent(a, b, .0 if a is tips[0] else -.03)
        for p, q in zip(bow, bow[1:]):
            c.line(p + pt(.8, .8), q + pt(.8, .8), WOOD[0], .6)
            c.line(p, q, WOOD[2], .7)
    for p in tips:
        c.limb(p, p + pt(.1, 0), 2., 2., GOLD, rim=False)


def sickle(c, hand, angle):
    """A kama. angle is where the handle points, and the blade curves to its right."""
    d = pt(cos(angle), sin(angle))
    q = pt(-d[1], d[0])
    head = hand + d * 15
    c.limb(hand - d * 7, head, 1.5, 1.5, WOOD, rim=False)
    for k in (-5, -3):
        c.line(hand + d * k - q * 2, hand + d * k + q * 2, RED[2], .6)
    path = [head - q * 2.5, head + q * 4 + d * 2, head + q * 11 + d * 1, head + q * 17 - d * 4, head + q * 20 - d * 10]
    sweep(c, path, [2.6, 3, 2.7, 1.9, .3], BLADE, .5, .55, rim=False)
    c.limb(head - d * 2.2, head + d * .8, 2.1, 2.1, GOLD, rim=False)


class Pose:
    """Feet are where the front of the sole is, with the angle that lifts the heel. Angles are in degrees."""

    def __init__(self, hip, near, far, hand, other, kite, lean=14, nod=0, blade=-60, scarf=200, crunch=0., hair=0., grip=False):
        self.__dict__.update(hip=pt(*hip), near=near, far=far, hand=pt(*hand), other=pt(*other), kite=kite, lean=lean,
                             nod=nod, blade=blade, scarf=scarf, crunch=crunch, hair=hair, grip=grip)


def leg(c, hip, foot, far):
    cloth, wrap, skin = (FARTEAL, FARWRAP, FARWRAP) if far else (TEAL, WRAP, SKIN)
    t = radians(foot[2])
    f = pt(cos(t), sin(t))
    up = pt(f[1], -f[0])
    ball = pt(foot[0], foot[1])
    knee, ankle = joint(hip, ball - f * 11 + up * 10, THIGH, SHIN, -1)
    ball = ankle + f * 11 - up * 10  # Stays true if the leg can't reach.
    d = (ankle - knee) / max(hypot(*(ankle - knee)), .01)
    q = pt(d[1], -d[0])
    # Sandal on two teeth, then the wrapped foot with bare toes and a red thong.
    wood = WOOD if not far else WOOD * .62
    for k in (-10.5, -2):
        c.poly([ball + f * k + up * 4, ball + f * (k + 3.6) + up * 4, ball + f * (k + 3.3), ball + f * (k + .3)], wood, .3, rim=False)
    c.poly([ball - f * 14.5 + up * 5.6, ball + f * 4 + up * 5.6, ball + f * 3.4 + up * 2.8, ball - f * 14 + up * 2.8], wood, .68, rim=False)
    c.limb(ball - f * 11 + up * 7.6, ball - f * 1 + up * 7, 2.9, 2., wrap)
    c.limb(ball - f * .2 + up * 6.8, ball + f * 1.4 + up * 6.6, 1.5, 1.2, skin, rim=False)
    c.line(ball - f * 6.5 + up * 10, ball - f * 2 + up * 6, (FARRED if far else RED)[2], .8)
    c.limb(knee + d * 8, ankle + d, 4.3, 3.1, wrap)
    for k in (.52, .67, .82, .97):  # Turns of the bandage.
        p = knee + (ankle - knee) * k
        c.line(p - q * 3.4 + d * 1.2, p + q * 3.4 - d * 1.2, wrap[1 if k < .9 else 0], .55)
    # Baggy trousers gathered under the knee.
    mid = knee + d * 8
    c.limb(knee, mid, 8., 5.2, cloth, folds=.2)
    c.limb(hip, knee, 7.6, 8.3, cloth, folds=.2)
    c.line(knee - q * 4 - d * 3, knee + q * 5 + d * 1.5, cloth[0], .7)
    c.line(knee - q * 3 + d * 1, knee + q * 6 + d * 4.5, cloth[3], .5)
    c.limb(mid - q * 3.6, mid + q * 3.6, 1.7, 1.7, FARRED if far else RED, rim=False)


def arm(c, shoulder, elbow, hand, far=False, claw=None):
    cloth, wrap, skin = (FARTEAL, FARWRAP, FARWRAP) if far else (TEAL, WRAP, SKIN)
    c.limb(shoulder, elbow, 3.9, 3.4, skin)
    d = (hand - elbow) / max(hypot(*(hand - elbow)), .01)
    q = pt(d[1], -d[0])
    c.limb(elbow + d * 1.5, hand - d, 3.7, 3., NAVY if not far else NAVY * .7)
    for k in (.38, .58, .78):
        p = mix(elbow, hand, k)
        c.line(p - q * 3 + d, p + q * 3 - d, wrap[2 if not far else 1], .7)
    if claw is not None:  # An open hand with hooked fingers.
        for k in (-34, -8, 18, 50):
            g = pt(cos(claw + radians(k)), sin(claw + radians(k)))
            h = pt(-g[1], g[0])
            c.limb(hand + g * 2, hand + g * 6, 1.4, 1.2, skin, rim=False)
            c.limb(hand + g * 6, hand + g * 8.5 + h * 1.6, 1.2, .5, wrap, rim=False)
    c.limb(hand, hand + d * 1.8, 3.2, 3., wrap)
    # A short sleeve, torn at the hem.
    e = (elbow - shoulder) / max(hypot(*(elbow - shoulder)), .01)
    w = pt(e[1], -e[0])
    c.poly([shoulder - e * 2 - w * 5, shoulder - e * 2 + w * 5, shoulder + e * 7 + w * 6, shoulder + e * 5 + w * 2.4, shoulder + e * 8.5,
            shoulder + e * 5.5 - w * 2.6, shoulder + e * 7.5 - w * 6], cloth, .5, (-.04, -.06))
    c.limb(shoulder - e * 1.5, shoulder + e * 2.5, 5.7, 5.8, cloth, folds=.15, ink=False)


def draw(p, t):
    """t runs from 0 to 1 over a loop and drives everything that flutters."""
    c = Canvas(190, 180, OX, OY)
    phase = 2 * pi * t
    a = radians(p.lean)
    axis = pt(sin(a), -cos(a))
    side = pt(-axis[1], axis[0])
    neck = p.hip + axis * (25 - p.crunch)
    shoulder, back_shoulder = neck - axis * 5 - side * 2, neck - axis * 5 + side * 4

    kite(c, neck + pt(*p.kite[:2]), radians(p.kite[2]), *p.kite[3:5], phase, *p.kite[5:])
    knot = neck - side * 6 + axis * 1
    streamer(c, knot, radians(p.scarf - 16), 42, phase + 1.3, FARRED, 3.6, 6)
    streamer(c, knot, radians(p.scarf), 58, phase, RED)

    far_elbow, far_hand = joint(back_shoulder, p.other, UPPER, FORE, -1 if p.grip else 1)
    arm(c, back_shoulder, far_elbow, far_hand, True, None if p.grip else radians(-20))
    leg(c, p.hip + side * 2, p.far, True)
    leg(c, p.hip - side * 1, p.near, False)

    # Lean body: navy wrap under an open teal vest, kite harness and a rope belt.
    c.limb(p.hip + axis * 1, neck - axis * 6, 6.6, 8.4, NAVY, folds=.14)
    c.poly([neck - side * 8 - axis * 2, neck + side * 1 - axis * 1, neck - side * 1 - axis * 11, p.hip + side * 1 + axis * 4,
            p.hip - side * 7.5 + axis * 3], TEAL, .5, (-.04, -.03))
    c.line(neck + side * 1 - axis * 2, neck - side * .5 - axis * 11, TEAL[3], .6)
    for k in (9, 13, 17):  # Bandages round the ribs.
        c.line(neck - axis * k + side * 1.5, neck - axis * (k - 2) + side * 8, WRAP[2], .7)
    c.line(neck - side * 6 - axis * 4, p.hip + side * 6.5 + axis * 7, WOOD[1], 1.)
    c.poly([p.hip + axis * 2 - side * 7.5, p.hip + axis * 2 + side * 7.5, p.hip - axis * 8 + side * 8, p.hip - axis * 4 + side * 2,
            p.hip - axis * 9 - side * 3, p.hip - axis * 4 - side * 8.5], TEAL, .5, (-.02, -.05))
    c.limb(p.hip + axis * 3.6 - side * 5.4, p.hip + axis * 2.8 + side * 5.6, 2.3, 2.3, WRAP, rim=False)
    for k in range(-6, 8, 3):
        c.line(p.hip + axis * 5 + side * k, p.hip + axis * 1 + side * (k + 1.6), WRAP[0], .5)
    for k, long in ((3, 11), (5.5, 8)):
        b = p.hip + axis * 1 + side * k
        sweep(c, bent(b, b - axis * long - side * (3 + 2 * sin(phase + k)), .12), [1.3, 1.1, 1.8], WRAP, .5, rim=False)

    # Head.
    n = radians(p.nod + p.lean * .3)
    hx, hy = pt(cos(n), sin(n)), pt(-sin(n), cos(n))
    head = neck + axis * 8 + side * 3
    H = lambda x, y: head + hx * x + hy * y
    w = lambda k: sin(phase - k * .8)
    lift = p.hair  # Above 0 his hair streams up, as in a fall, and below 0 it is pressed down.
    lock = lambda x, y, dx, dy, wide, bow, k, colors=HAIR, shade=.5: sweep(
        c, bent(H(x, y), H(x + dx + w(k), y + dy - lift + w(k + 1) * 1.2), bow), [wide, wide * .95, wide * .6, .3], colors, shade, .32)
    # Mane behind the skull, then the crest that its cord holds up.
    for k, q in enumerate(((-5, 5, -13, 5, 4, -.1), (-7, 1, -16, 0, 4.4, -.12), (-7, -4, -16, -6, 4.4, -.12))):
        lock(*q, k, TEAL, .42)
    for k, q in enumerate(((-4, -9, -19, -7, 4, .18), (-3, -10, -15, -14, 4.2, .16), (3, -10, 9, -12, 3.6, -.2), (-1, -10, -8, -19, 4.4, .12),
                           (1, -10, 2, -18, 4, -.1))):
        lock(*q, k, shade=.44 + .04 * k)
    c.limb(H(-4.5, -9.5), H(3, -10.5), 2.2, 2.2, WOOD, rim=False)
    c.limb(H(-1.5, -1), H(0, 0), 9.8, 9.6, HAIR, folds=0)
    # Face: a mask over the nose, and a hard bright eye in the shadow of the fringe.
    c.poly([H(-1, -6), H(9, -6), H(11, -1), H(10.4, 6), H(1, 8), H(-3, 3)], SKIN, .62, (-.01, -.03), rim=False)
    c.poly([H(-1, -6), H(9.4, -6), H(10.6, -2.6), H(-2, -2.6)], SKIN, .2, rim=False, ink=False)
    c.poly([H(-3, 3.6), H(5, 2.9), H(11.6, 1.9), H(10, 8), H(1, 9.4)], NAVY, .5, (.0, -.05), rim=False, ink=False)
    c.line(H(0, 3.6), H(10.6, 2.5), NAVY[3], .5)
    c.line(H(3, 7.5), H(6, 4.4), NAVY[0], .5)
    c.poly([H(1.4, -5), H(11.2, -1.6), H(10.6, 2.2), H(3, 2)], INK * np.ones((4, 1)), .5, rim=False, ink=False)
    c.poly([H(2.8, -3.4), H(10.6, -.2), H(9.8, 1.6), H(4.6, 1.3)], BLADE, .9, rim=False, ink=False)
    c.line(H(7.6, -.4), H(7.6, .7), RED[2], .55)
    for k, q in enumerate(((-4, -4, -2, 12, 3.2, .1), (-1, -7, 0, 9, 3.2, .1), (3, -8, 1.5, 6, 3, -.1), (4, -8, 10, 1.5, 2.9, -.25))):
        sweep(c, bent(H(*q[:2]), H(q[0] + q[2] + .5 * w(k), q[1] + q[3]), q[5]), [q[4], q[4], q[4] * .6, .3], HAIR, .52, .3)
    c.line(H(-7, -4), H(-1, -9), HAIR[3], .6)
    c.line(H(-5, -1), H(0, -6.5), HAIR[0], .6)

    # Scarf round the neck.
    c.limb(neck - side * 5.5 + axis * .2, neck + side * 6.5 + axis * .2, 4.6, 4., RED, rim=False)
    c.line(neck - side * 7 + axis * 1.4, neck + side * 8 - axis * .4, RED[1], .6)
    c.line(neck - side * 4 - axis * 2.4, neck + side * 8 - axis * 2.6, RED[0], .6)
    elbow, hand = joint(shoulder, p.hand, UPPER, FORE, 1)
    sickle(c, hand, radians(p.blade))
    arm(c, shoulder, elbow, hand)
    return c.finish()


def strips():
    def idle(i, n=8):
        b, s = sin(2 * pi * i / n), cos(2 * pi * i / n)
        up = 1.8 * b
        return Pose((-2 + .6 * s, -43 - up), (-7, 0, 9 + 7 * b), (22, 0, 4 + 4 * b), (14 + s, -41 - 1.5 * up), (30 + s, -63 - 1.3 * up),
                    (-26, 7 - .8 * b, 20 + 2 * s, 31, .78), lean=17 - b, nod=-9, blade=-22 + 5 * s, scarf=203 + 3 * b, hair=b)

    def low(k):
        q = lambda a, b: mix(np.array(a, float), np.array(b, float), k)
        return Pose(q((-3, -40), (-11, -23)), (-7, 0, 9 + 15 * k), (22, 0, 4 * (1 - k)), q((14, -40), (-4, -12)), q((30, -61), (27, -9)),
                    (*q((-26, 7), (-25, -6)), mix(20, 31, k), 31, mix(.78, .62, k), 1 - .4 * k), lean=mix(18, 54, k), nod=mix(-9, -40, k),
                    blade=mix(-22, 165, k), scarf=mix(203, 216, k), crunch=2 * k, hair=-2 * k)

    spring = [Pose((-3, -46), (-11, 0, 62), (6, -1, 50), (4, -34), (28, -78), (-20, -6, 28, 33, .72, .7), lean=14, nod=-24, blade=120,
                   scarf=152, hair=-3, grip=True),
              Pose((-3, -50), (-15, 4, 78), (-4, 2, 72), (6, -42), (25, -87), (-14, -18, 18, 38, .9, .8), lean=8, nod=-24, blade=80,
                   scarf=128, hair=-4, grip=True),
              Pose((-4, -46), (-17, -1, 66), (4, -11, 46), (22, -56), (27, -79), (-13, -26, 14, 41, 1.05), lean=14, nod=-16, blade=-30,
                   scarf=150, hair=-1, grip=True)]

    def glide(i, n=8):
        b, s = sin(2 * pi * i / n), cos(2 * pi * i / n)
        return Pose((-9 - s, -37 + b), (-14 - s, -7 + 1.5 * b, 34), (7 - s, -12 + 1.5 * b, 24), (26, -47 + b), (24, -77 + b),
                    (-13, -28, 14 + 2 * s, 42, 1.05 + .03 * b), lean=24, nod=-16, blade=-38 + 4 * s, scarf=170 + 3 * b, hair=2 + b, grip=True)

    size = lambda name, poses, loop: crop(name, [draw(p, i / (len(poses) if loop else 8)) for i, p in enumerate(poses)], OX, OY)
    return [size("RunnerIdle", [idle(i) for i in range(8)], True),
            size("RunnerCrouch", [low(k) for k in (.35, .8, 1.06, 1)], False),
            size("RunnerSpring", spring, False),
            size("RunnerGlide", [glide(i) for i in range(8)], True),
            size("RunnerLand", [low(k) for k in (.9, .6, .25)], False)]
