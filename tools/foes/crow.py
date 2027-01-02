"""The dusk crow: a red-eyed omen in a red ribbon. (0, 0) is the middle of its body."""
from math import cos, pi, radians, sin
import numpy as np
from foe_kit import GOLD, INK, RED, FARRED, Canvas, crop, grow, mix, pt, ramp, spline
from foes.runner import sweep

PLUME = ramp("1b1140", "35226e", "5a3fa6", "a98af2")
FARPLUME = ramp("110b2b", "21164a", "35256c", "55409a")
BELLY = ramp("150e33", "281a56", "45307f", "7c62c4")
BEAK = ramp("7c3212", "d06a1c", "ffad35", "fff0a0")
ROOT = pt(5, -7)  # The shoulder.

# One wingbeat: time, wrist x and y from the shoulder, angles of the outermost and innermost long feathers
# (90 down, 180 back, 270 up), and how long they look from the side.
BEAT = [(0, -5, -14, 266, 198, 32), (.14, 4, -12, 258, 196, 32), (.27, 9, 0, 205, 176, 27), (.4, 7, 9, 92, 158, 33),
        (.54, 3, 9, 88, 160, 32), (.75, -3, -1, 126, 171, 28), (.87, -7, -10, 226, 187, 28)]


def feather(c, root, angle, long, wide, colors, shade=.5, light=True, rim=False):
    """A vane with a rounded tip, split by its quill. Its upper edge catches the light."""
    d = pt(cos(angle), sin(angle))
    px, py = c.x - root[0], c.y - root[1]
    u = (px * d[0] + py * d[1]) / long
    v = -px * d[1] + py * d[0] + 2.2 * u * u  # Curves a little.
    w = wide * np.clip(u * 2 + .4, 0, 1) * np.sqrt(np.clip(1 - np.clip((u - .55) / .45, 0, 1)**2.4, 0, 1))
    m = (u > 0) & (u < 1) & (np.abs(v) <= w)
    up = v if d[0] < 0 else -v  # Above 0 on the side that faces the sky.
    c.rgb[grow(m) & c.a & ~m] = colors[0] * .55
    c.fill(m, shade + .13 * np.sign(up) - .2 * (u < .3), colors, ink=False, rim=rim)
    c.rgb[m & (np.abs(v) < .5) & (u < .88)] = colors[0]
    if light:
        c.rgb[m & (up > w - 1.05) & (u > .35)] = colors[3]


def wing(c, t, far=False):
    x, y, first, last, long = spline(BEAT, t)
    colors = FARPLUME if far else PLUME
    wrist = ROOT + pt(x, y)
    tone = .34 if far else .5
    # Long feathers first, from the body outwards, so that the leading one lies on top.
    n = 8
    for k in range(n):
        s = k / (n - 1)
        a = radians(mix(last, first, s))
        feather(c, mix(ROOT + pt(-9, 2), wrist, min(1, s * 1.7)), a, long * (.74 + .26 * sin(pi * (.12 + .7 * s))) + 4, 4.5, colors, tone, rim=k > 3)
    for row, (reach, wide, count) in enumerate(((.58, 4.3, 7), (.36, 4., 6))):
        for k in range(count):
            s = k / (count - 1)
            a = radians(mix(last, first, s * .94))
            feather(c, mix(ROOT + pt(-7, 1), wrist, min(1, s * 1.5)), a, long * reach + 3, wide, colors, tone + .1 * (row + 1), row == 0)
    # The arm itself.
    c.limb(ROOT + pt(-5, 1), wrist, 5.4, 3.9, colors, folds=.2)


def draw(t):
    c = Canvas(190, 190, 95, 95)
    lift = 2.6 * cos(2 * pi * (t - .52))  # The body rises while the wings push down.
    sway = sin(2 * pi * (t - .1))
    # The far wing shows a little ahead of the near one and lags behind it.
    c.x, c.y = c.x - 8, c.y + lift + 1
    wing(c, t - .03, True)
    c.x, c.y = c.x + 8, c.y - 1
    # Tail fan.
    for k in (-2, 2, -1, 1, 0):
        feather(c, pt(-17, 2), radians(180 - k * (6 + sway) - 3 * sway), 43 - 2.5 * abs(k), 3.6, FARPLUME if k < 0 else PLUME, .42 - .04 * k)
    # Feet, tucked back with curled claws.
    for dx, colors in ((3, BEAK * .6), (-3, BEAK)):
        a, b = pt(dx, 9), pt(dx - 7, 16 + sway * .6)
        c.limb(a, b, 2.4, 1.3, colors, rim=False)
        for g in (-6.5, -3, 1):
            c.limb(b, b + pt(g, 4 - abs(g + 2) * .3), 1.1, .6, colors, rim=False)
    # Body, with small feathers on the breast.
    c.limb(pt(-17, 2), pt(-4, 1), 5.5, 11.5, PLUME)
    c.limb(pt(-5, 1), pt(11, -2), 11.6, 10.5, PLUME, ink=False)
    for row, y in enumerate((1, 5, 9)):
        for x in range(-12 + row * 2, 18 - row * 2, 5):
            q = pt(x + row % 2 * 2.5, y - x * .12)
            c.line(q, q + pt(-2, 1.2), PLUME[0], .6)
            c.line(q + pt(-2, 0), q + pt(-3.4, .2), PLUME[3] if row < 2 else PLUME[2], .5)
    # Ribbon ends stream from the collar.
    for k, colors in ((1, FARRED), (0, RED)):
        path = [pt(13 - 3.4 * i, -13 - (1.1 + .5 * k) * i + sin(i * .8 - 2 * pi * t + k) * .42 * i) for i in range(10)]
        sweep(c, path, [1.6, 2.2, 2.6, 2.9, .8], colors, .5, .25, .2, 2 * pi * t, rim=False)
    # Head, held level against the body's bob.
    nod = pt(0, lift * .45)
    h = pt(25, -11) + nod
    H = lambda x, y: h + pt(x, y)
    c.limb(pt(11, -4), h, 9.6, 8.8, PLUME)
    for k, (dx, dy) in enumerate(((-17, -2), (-16, -8), (-11, -12))):
        feather(c, H(-1 + k, -4 - k), np.arctan2(dy + sway, dx), 17 - k, 2.5, PLUME, .55)
    c.limb(H(-.5, -.4), H(1.5, .2), 9.2, 8.8, PLUME)
    c.poly([H(8, 1), H(19, 4.2), H(13, 6.5), H(6, 6)], BEAK, .3, rim=False)
    c.poly([H(6.5, -5.5), H(12, -6), H(18.5, -2.5), H(23.5, 4.5), H(18, 2.6), H(7, 2.2)], BEAK, .62, (-.01, -.07), rim=False)
    c.line(H(7, 2.2), H(19, 3), INK, .6)
    c.line(H(10, -2.5), H(12, -2.2), BEAK[0], .6)
    c.poly([H(-2.5, -5), H(7.4, -2.4), H(6, 2.4), H(.2, 1.4)], INK * np.ones((4, 1)), .5, rim=False, ink=False)
    c.poly([H(-.6, -3.4), H(6.2, -1.6), H(5, 1.4), H(1.4, .6)], RED, .9, rim=False, ink=False)
    c.line(H(3, -1.2), H(4, -1), GOLD[3], .8)
    c.line(H(-3, -5.6), H(6.8, -3.2), PLUME[3], .5)
    c.line(H(-5, 4), H(-2, 6), PLUME[3], .5)
    # Collar and its bell.
    n = nod * .5
    sweep(c, [pt(13, -14) + n, pt(18, -8) + n, pt(20, -2) + n, pt(18.5, 5) + n], [2.4, 2.8, 2.9, 2.6], RED, .5, .3, rim=False)
    c.line(pt(13, -12) + n, pt(18, -4) + n, RED[1], .5)
    c.line(pt(18, -4) + n, pt(17.4, 4) + n, RED[1], .5)
    c.limb(pt(19, 7) + n, pt(19.3, 7.3) + n, 2.9, 2.9, GOLD, rim=False)
    c.line(pt(18, 8.5) + n, pt(20.5, 8.5) + n, INK, .5)
    wing(c, t)
    return c.finish()


def strips():
    return [crop("CrowFly", [draw(i / 8) for i in range(8)], 95, 95)]
