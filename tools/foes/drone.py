"""The lantern drone: a haunted iron temple lantern on steel wings, and the sparks where its beam lands.

It is seen from the front. (0, 0) is the centre of its eye, and the eye never leaves that spot: the body
rattles round it, so the laser always starts in the right place.
"""
from math import cos, pi, radians, sin
import numpy as np
from foe_kit import Canvas, Strip, crop, mix, pt, ramp, spline, GOLD, INK, RED, STEEL

ROOF = ramp("1b1636", "352b60", "5a4f94", "9c96dc")
IRON = ramp("15122c", "2a2350", "463c78", "7f78be")
PLATE = ramp("191a3a", "30315f", "4d5190", "8a92d4")
PLATELOW = ramp("121230", "232450", "393c74", "5f66a8")
GLASS = ramp("3d0d4c", "7c1c7c", "c934ae", "ff86e0")
HOT = ramp("8a1f8c", "e23cc0", "ff9aea", "ffffff")
EYE = ramp("6b0630", "b80d3c", "f7284a", "ff8f74")
WHITE = np.array([255, 255, 255.])


def zigzag(a, b, seed, bends=5, size=4.):
    """A crooked bolt from a to b. The seed picks its bends."""
    jumps = np.random.default_rng(seed).uniform(-size, size, bends - 1)
    side = pt(-(b - a)[1], (b - a)[0]) / max(np.hypot(*(b - a)), .01)
    return [a, *(mix(a, b, k / bends) + side * j for k, j in enumerate(jumps, 1)), b]


def bolt(c, points, width=.8, core=WHITE):
    for a, b in zip(points, points[1:]):
        c.limb(a, b, width, width, HOT[[2, 2, 2, 2]], ink=False, rim=False)
    for a, b in zip(points, points[1:]):
        c.line(a, b, core, .45)


def wing(c, s, angle, fan, heat):
    """Four steel feathers on one hinge. s is the side, angle how far they hang, fan the gap between them."""
    hub = pt(23 * s, -3)
    for k in (3, 2, 1, 0):
        t = radians(angle + k * fan)
        long = (45, 41, 34, 25)[k]
        d, n = pt(s * cos(t), sin(t)), pt(-s * sin(t), cos(t))
        P = lambda x, y: hub + d * x + n * y
        colors = PLATE if k < 2 else PLATELOW
        c.poly([P(2, -3), P(long * .3, -4.6), P(long * .82, -4), P(long, .5), P(long * .8, 4.2), P(6, 3.6)],
               colors, .5 - .06 * k, (-.006, -.045))
        # A ridge, a seam between two plates, and the slot the light leaks from.
        c.line(P(8, -2.6), P(long * .8, -2.4), colors[3], .5)
        c.line(P(long * .5, -4.4), P(long * .46, 4), INK, .5)
        c.line(P(long * .54, 1.1), P(long * .84, 1.1), HOT[2 if heat else 1] if k < 3 else GLASS[2], .95)
        c.line(P(long * .22, 1.1), P(long * .4, 1.1), HOT[3 if heat > 1 else 2 if heat else 1] if k < 3 else GLASS[2], .8)
        c.line(P(long * .9, -1), P(long * .9, -.6), colors[3], .5)
    # The jointed arm along the top, and its gold hinge.
    t = radians(angle - 3)
    d = pt(s * cos(t), sin(t))
    c.limb(hub - pt(6 * s, 0), hub + d * 3, 3.4, 3.4, IRON)
    c.limb(hub + d * 4 - pt(0, 1.5), hub + d * 21 - pt(0, 2), 3.1, 1.9, STEEL, bands=3)
    c.limb(hub, hub + pt(.3, 0), 3.9, 3.9, GOLD, rim=False)
    c.line(hub, hub, INK, 1.1)


def tassel(c, top, sway):
    """A gold cap on a cord under the eave, with a red tassel."""
    a, b = top + pt(sway * .3, 7), top + pt(sway, 17)
    c.limb(top, a, .8, .8, GOLD[[1, 1, 2, 2]], rim=False)
    c.limb(a + pt(0, 3), b, 1.7, 2.7, RED, rim=False)
    c.line(a + pt(0, 4), b + pt(-.6, 2), RED[1], .5)
    c.limb(a, a + pt(0, 1.4), 2.1, 2.1, GOLD, rim=False)


def ribbon(c, t, lift):
    """The red ribbon tied to the ring, with a wave running down it."""
    xs = np.linspace(0, 42, 15)
    mid = [pt(4 + x, -46 - lift * x / 42 + (x / 42)**.7 * 4.2 * sin(x * .17 - 2 * pi * t)) for x in xs]
    half = [1.3 + 3.1 * min(1, x / 16) for x in xs]
    for k in range(14):
        rise = mid[k + 1][1] - mid[k][1]
        quad = [mid[k] - pt(0, half[k]), mid[k + 1] - pt(-.3, half[k + 1]), mid[k + 1] + pt(.3, half[k + 1]),
                mid[k] + pt(0, half[k])]
        if k == 13:  # Cut to a swallow tail.
            quad = [quad[0], quad[1] + pt(3, 0), mid[k + 1] - pt(1, 0), quad[2] + pt(3, 0), quad[3]]
        c.poly(quad, RED, .56 - rise * .17, (0, -.04), ink=False, rim=False)
    for k in range(3, 12):
        c.line(mid[k] + pt(0, 1.5), mid[k + 1] + pt(0, 1.5), RED[1], .45)
    c.limb(pt(4, -46), pt(6.5, -46), 1.9, 2.3, RED, rim=False)  # The knot.


def roof(c):
    x = np.abs(c.x)
    wide = 32.
    u = np.clip(x / wide, 0, 1)
    top = -42 + 19.5 * u**.62 - 4.5 * u**6
    low = -17.5 - 6 * u**3
    m = (x < wide) & (c.y > top) & (c.y < low)
    # Rounded tile ribs fan out from the peak, with rows across them.
    fan = c.x / (4 + wide * np.clip((c.y + 42) / 21, .02, 1.2)**1.5) * 4.6 + .5
    rib = (fan % 1) - .5
    row = (c.y + 2.5 * u * u * 3 + 42) % 5
    s = .66 - c.x * .01 - np.abs(rib + .12) * .75 - (c.y + 30) * .006
    c.fill(m, np.where(row < 1, s - .28, s), ROOF)
    c.rgb[m & (np.abs(rib) > .44) & (c.y > -36)] = ROOF[0]
    # The eave: a lit lip, and the round ends of the tiles.
    lip = (x < wide - 1) & (c.y >= low - 1) & (c.y < low + 3)
    c.fill(lip, .55 - c.x * .01 - (c.y - low) * .12, IRON, rim=False)
    for k in range(-4, 5):
        px = k * 7
        p = pt(px, round(-16.6 - 6 * (abs(px) / wide)**3))
        c.line(p, p, GOLD[2 if k < 2 else 1], 1)
    for s in (-1, 1):  # Curled corners.
        c.limb(pt(s * 31, -24.5), pt(s * 34, -28), 2, 1.1, GOLD, rim=False)
    c.limb(pt(-4.5, -39), pt(4.5, -39), 2.3, 2.3, GOLD, rim=False)


def body(c, heat):
    x, y = c.x, c.y
    half = 20 - .006 * y * y
    c.fill((np.abs(x) < half) & (np.abs(y) < 20), .5 - x * .018 - y * .008, IRON)
    # Lit panes behind an iron lattice.
    near = np.clip(1 - np.hypot(x, y) / 30, 0, 1)
    pane = (np.abs(x) < half - 2.5) & (np.abs(y) < 13.5)
    c.fill(pane, .42 + near * .75 + .12 * heat - (y < -11) * .4, GLASS, ink=False, rim=False)
    bars = pane & ((np.abs(np.abs(x) - 7.5) < .6) | (np.abs(np.abs(x) - 13.5) < .6) | (np.abs(np.abs(y) - 8) < .6))
    c.rgb[bars] = IRON[0]
    # Riveted bands above and below, then the base and its gold spike.
    for y0, y1 in ((-17, -12.5), (12.5, 17.5)):
        band = (np.abs(x) < half + 1) & (y > y0) & (y < y1)
        c.fill(band, .6 - x * .018 - (y - y0) * .07, PLATE)
        for k in (-16, -10, 10, 16, -4, 4):
            p = pt(k, (y0 + y1) / 2)
            c.line(p + pt(.6, .7), p + pt(.6, .7), INK, .8)
            c.line(p, p, STEEL[3], .6)
    c.poly([pt(-18, 18), pt(18, 18), pt(10, 24.5), pt(-10, 24.5)], ROOF, .5, (-.018, -.07), rim=False)
    for k in (-6, 0, 6):
        c.line(pt(k * 1.5, 18.5), pt(k, 24), ROOF[0], .5)
    c.limb(pt(-7.5, 25), pt(7.5, 25), 1.6, 1.6, GOLD, rim=False)
    c.limb(pt(0, 27), pt(0, 32), 3.2, .7, GOLD, rim=False)


def eye(c, look, lids, heat, pulse):
    """heat 0 is the red eye, 1 charging, 2 firing. lids is how far the shutters stand from the middle."""
    r = np.hypot(c.x, c.y)
    c.fill(r < 14.6, .5 + (-c.x - c.y * 1.3) * .024, PLATE, rim=False)
    for k in range(8):
        p = pt(cos(k * pi / 4 + pi / 8), sin(k * pi / 4 + pi / 8)) * 13.1
        c.line(p, p, STEEL[3] if p[0] + p[1] < 4 else PLATE[1], .7)
    ball = r < 11.3
    if not heat:
        s = .62 - np.hypot(c.x + 2.5, c.y + 3.5) * .035
        c.fill(ball, s, GLASS, rim=False)
        q = np.hypot(c.x - look[0], c.y - look[1])
        c.fill(ball & (q < 7.6), .95 - q * .09 + (c.y - look[1]) * .03, EYE, rim=False)
        ray = np.sin(np.arctan2(c.y - look[1], c.x - look[0]) * 11) > .55
        c.rgb[ball & (q < 6.8) & (q > 3.6) & ray] = EYE[1]
        c.rgb[ball & (np.abs(c.x - look[0]) < 2.3 * (1 - ((c.y - look[1]) / 6.2)**2))] = INK
        c.line(look + pt(-3.2, -3.4), look + pt(-2.4, -3.4), WHITE, 1.2)
        c.line(look + pt(3, 3), look + pt(3, 3), EYE[3], .8)
    else:
        size = 11.3 + (pulse - .5) * (1.6 if heat == 1 else 2.4)
        c.fill(r < size + 1.6, np.full(r.shape, .3), HOT, ink=False, rim=False)
        c.fill(r < size, 1.25 - r / size * (.95 if heat == 1 else .6) + .14 * pulse, HOT, ink=False, rim=False)
        if heat == 1:  # Rings run inwards as it gathers light.
            c.rgb[np.abs(r - (11 - 6 * pulse)) < .6] = WHITE
    # Steel shutters. The upper one dips in the middle, which makes it scowl.
    scowl = np.abs(c.x) * .28
    shut = (r < 12) & ((c.y < -lids - scowl + 2.2) | (c.y > lids + scowl * .3))
    c.fill(shut, np.where(c.y < 0, .66 + (c.y + lids) * .06, .3), PLATE, rim=False)
    c.rgb[shut & (np.abs(c.y + lids + scowl + 1.4) < .55)] = PLATE[0]


def drone(t, angle, fan, look=(0, 0), lids=7.5, heat=0, pulse=0., rattle=(0, 0), sway=0., lift=4., bolts=0, seed=0):
    c = Canvas(200, 140, 100, 76)
    x, y = c.x, c.y
    c.x, c.y = x - rattle[0], y - rattle[1]  # Everything but the eye shakes.
    ribbon(c, t, lift)
    for s in (-1, 1):
        wing(c, s, angle + (1.5 * rattle[0] * s), fan, heat)
    body(c, heat)
    for s in (-1, 1):
        tassel(c, pt(s * 28, -20), sway + s * .4)
    roof(c)
    for a in range(24):  # The ring it used to hang from.
        p, q = (pt(cos(k * pi / 12), sin(k * pi / 12)) * 4.6 + pt(0, -46.5) for k in (a, a + 1))
        c.limb(p, q, 1.6, 1.6, GOLD, ink=a == 0, rim=False)
    c.x, c.y = x, y
    eye(c, pt(*look), lids, heat, pulse)
    rng = np.random.default_rng(seed)
    for k in range(bolts):
        s = (-1)**k
        end = pt(s * rng.uniform(25, 48), rng.uniform(-14, 24))
        bolt(c, zigzag(end * 12 / np.hypot(*end), end, seed * 9 + k))
    return c.finish()


# Time, how far the wings hang and the gap between the feathers: a quick stroke down, a slower lift.
BEAT = [(0, -14, 13), (.2, 12, 17), (.42, 46, 13), (.6, 34, 9), (.8, 2, 9)]


def hover(i, n=8):
    t = i / n
    angle, fan = spline(BEAT, t)
    look = [(0, 0), (0, 0), (2, .5), (2, .5), (2, .5), (0, 0), (-2, 0), (-2, 0)][i * 8 // n]
    return drone(t, angle, fan, look, 7.5 + .6 * cos(2 * pi * t), sway=2 * sin(2 * pi * t), lift=5)


def charge(i, n=6):
    t = i / n
    wave = .5 - .5 * cos(2 * pi * t)
    return drone(t, -8 + 3 * wave, 17 + wave, lids=14, heat=1, pulse=t, rattle=(0, i % 2), sway=1.5 * (-1)**i,
                 lift=9, bolts=3, seed=20 + i)


def fire(i, n=3):
    return drone(i / n, 20 + 5 * (i == 1), 15, lids=15, heat=2, pulse=(.3, 1, .6)[i],
                 rattle=((-1, -2), (1, -3), (0, -2))[i], sway=(-3, 3, 0)[i], lift=12, bolts=2, seed=50 + i)


def impact(i, n=4):
    """Sparks fly back from the wall, to the left. Each keeps its course through the loop."""
    c = Canvas(92, 60, 46, 30)
    t = i / n
    rng = np.random.default_rng(7)
    near = np.array([HOT[1]] * 4)
    for k in range(26):
        aim = pi + rng.uniform(-1.3, 1.3)
        d = pt(cos(aim), sin(aim))
        reach, age = min(rng.uniform(32, 44), 22 / abs(d[1])), (t + k * .25 + .06) % 1
        drop = pt(0, 5 * age * age)
        tail, tip = (d * reach * max(.1, age - .28) + drop * .6), d * reach * age**.8 + drop
        w = 2.2 * (1 - age) + .5
        c.limb(tail, tip, w * .4, w, near if age > .5 else HOT[[2, 2, 2, 2]], ink=False, rim=False)
        if age < .75:
            c.line(mix(tail, tip, .5), tip, WHITE, w * .5)
    for k, aim in enumerate((1.68, 2.6, 3.7, 4.6)):  # Crackling arcs along the wall and back.
        bolt(c, zigzag(pt(0, 0), pt(cos(aim), sin(aim)) * rng.uniform(20, 26), 100 + k + 10 * i, 4, 3.5))
    # A ragged flash, flat against the wall.
    a = np.arctan2(c.y, c.x)
    r = np.hypot(c.x * (1 + (c.x > 0) * 1.4), c.y * .85)
    edge = 11.5 + 2.6 * np.sin(a * 7 + i * 1.9) + 1.8 * np.sin(a * 4 - i * 2.6) + (i % 2)
    c.fill(r < edge, 1.32 - r / edge, HOT, ink=False, rim=False)
    return soft_edge(c)


def soft_edge(c):
    """Light gets a dark violet outline in place of ink."""
    art = c.finish(rim=False)
    art[(art[:, :, 3] > 0) & ~c.a, :3] = GLASS[0]
    return art


def strips():
    moves = {"DroneHover": [hover(i) for i in range(8)], "DroneCharge": [charge(i) for i in range(6)],
             "DroneFire": [fire(i) for i in range(3)]}
    return [crop(k, v, 100, 76) for k, v in moves.items()] + [Strip("Impact", [impact(i) for i in range(4)], 46, 30)]
