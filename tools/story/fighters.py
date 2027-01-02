#!/usr/bin/env python3
"""Draws the fighters of the opening story: art/StoryHero.png, art/StorySoldier.png and story/fighters_art.gd.

Run from the project root with Python 3, numpy, scipy and Pillow: python3 tools/story/fighters.py .
The skeletons are those of tools/draw_ninja.py and tools/foes/guard.py, drawn from their formulas at K times
the size, so curves stay smooth. Coordinates are in the game's art pixels: x points the way he faces, y down,
and (0, 0) is the ground between his feet. tools/story/faces.py makes the close-ups.
"""
import copy
import sys
from math import atan2, cos, hypot, pi, radians, sin
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parent.parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "foes")]
from draw_ninja import Canvas, STRIDE, Pose, joint, mix, pt, ramp, spline, turn  # noqa: E402
import guard  # noqa: E402

K, SS = 4, 2  # Pixels for each art pixel, and how much finer it is drawn before it is smoothed.
Z = K * SS
INK_WIDE, RIM_WIDE = .62, .8

CLOTH = ramp("0a0a1e", "14132f", "1e1c43", "2b2858", "3d3a78", "55519c")
FAR = ramp("06061a", "0c0c22", "131230", "1b1a40", "25234f", "302e62")
STEEL = ramp("1c1b3e", "2e2e5e", "484985", "666ab0", "939adb", "cdd8ff")
FARSTEEL = ramp("121230", "1e1e44", "2e3060", "40437a", "535894", "6a70ac")
RED = ramp("4a0724", "7c0c2c", "b3152f", "e2203b", "f8404a", "ff7c66")
FARRED = ramp("300618", "500922", "760f29", "981831", "b0243c", "c03a46")
GOLD = ramp("6a3510", "a0601a", "d0902a", "ffc94a", "ffe28a", "fff6c8")
BLADE = ramp("3f5f9e", "6a93d0", "9cc8f0", "cdeaff", "f2fbff", "ffffff")
LACQUER = ramp("0e0b20", "1a1536", "2a234e", "40376e", "665c9c", "9a94d0")
INK = np.array([3, 4, 16.])
RIM = np.array([92, 232, 255.])


class HD(Canvas):
    """The ninja's brush at Z times the size. Every stroke works on the part of the picture that it touches."""

    def __init__(self, w=250, h=200, ox=125, oy=170):
        ys, xs = np.mgrid[0:h * Z, 0:w * Z].astype(np.float32)
        self.x, self.y = (xs + .5) / Z - ox, (ys + .5) / Z - oy
        self.size, self.o = (w, h), (ox, oy)
        self.rgb, self.a = np.zeros((h * Z, w * Z, 3), np.float32), np.zeros((h * Z, w * Z), bool)
        self.cloth = np.zeros(self.a.shape, bool)
        self.last = np.zeros(self.a.shape, bool)
        self.rim_color, self.ink_color = RIM, INK

    def near(self, points, reach):
        p = np.array(points, float).reshape(-1, 2)
        w, h = self.size
        x0, y0 = np.floor((p.min(0) - reach + self.o) * Z).astype(int).clip(0)
        x1, y1 = np.ceil((p.max(0) + reach + self.o) * Z).astype(int)
        box = np.s_[y0:max(min(y1, h * Z), y0 + 1), x0:max(min(x1, w * Z), x0 + 1)]
        sub = copy.copy(self)
        for name in ("x", "y", "rgb", "a", "cloth", "last"):
            setattr(sub, name, getattr(self, name)[box])
        return sub

    def fill(self, mask, shade, colors, ink=True, rim=True, clip=False):
        if clip:
            mask = mask & self.last
        if not mask.any():
            return
        if ink:
            out = nd.distance_transform_edt(~mask) if mask.size < 4e6 else 9 - 9 * nd.binary_dilation(mask, iterations=5)
            self.rgb[(out <= INK_WIDE * Z * 1.25) & self.a & ~mask] = self.ink_color
        n = len(colors)
        band = np.clip((np.broadcast_to(shade, mask.shape) * n).astype(int), 0, n - 1)
        self.rgb[mask] = colors[band[mask]]
        self.cloth[mask] = rim
        self.a |= mask
        if not clip:
            self.last[:] = mask

    def begin(self):
        self.last = np.zeros(self.a.shape, bool)

    def limb(self, a, b, ra, rb, colors, folds=0., bands=0, bulge=0., **kw):
        sub = self.near([a, b], max(ra, rb) + bulge + 2)
        self.last[:] = False
        d = b - a
        n = max(hypot(*d), .01)
        ux, uy = d / n
        px, py = sub.x - a[0], sub.y - a[1]
        t = np.clip((px * ux + py * uy) / n, 0, 1)
        r = ra + (rb - ra) * t + bulge * np.sin(pi * t)
        ex, ey = px - t * d[0], py - t * d[1]
        nx, ny = ex / r, ey / r
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        s = .44 + .46 * (nx * -.38 + ny * -.74 + (nz - .5) * .55)
        along, across = px * ux + py * uy, -px * uy + py * ux
        if folds:
            # Creases are slanted and taper off towards the lit side.
            wave = np.sin(along * .62 + across * .5 + np.sin(across * .4) * .8)
            s = s - folds * np.clip((wave - .55) * 5, 0, 1) * (.6 + .4 * np.clip(ny + .4, 0, 1))
        if bands:
            k = (along / n * bands) % 1
            s = s + np.where(k < .22, .16, 0) - np.where(k > .86, .4, 0)
        sub.fill(np.hypot(ex, ey) <= r, s, colors, **kw)

    def poly(self, points, colors, shade=.5, slope=(0., 0.), **kw):
        points = np.array(points, float)
        if not kw.get("clip"):
            self.last[:] = False
        sub = self.near(points, 2)
        inside = np.zeros(sub.x.shape, bool)
        for (x1, y1), (x2, y2) in zip(points, np.roll(points, -1, 0)):
            if y1 != y2:
                inside ^= ((y1 > sub.y) != (y2 > sub.y)) & (sub.x < (x2 - x1) * (sub.y - y1) / (y2 - y1) + x1)
        c = points.mean(0)
        sub.fill(inside, shade + slope[0] * (sub.x - c[0]) + slope[1] * (sub.y - c[1]), colors, **kw)

    def blob(self, points, colors, shade=.5, slope=(0., 0.), **kw):
        """A polygon with its corners rounded into curves."""
        self.poly(curve(points, True), colors, shade, slope, **kw)

    def line(self, a, b, color, width=.75, over=None):
        sub = self.near([a, b], width + 1)
        d = b - a
        t = np.clip(((sub.x - a[0]) * d[0] + (sub.y - a[1]) * d[1]) / max(float(d @ d), .01), 0, 1)
        m = np.hypot(sub.x - a[0] - t * d[0], sub.y - a[1] - t * d[1]) <= width
        sub.rgb[m & sub.a] = color

    def brush(self, points, w0, w1, color, clip=True):
        """A tapered stroke along a curve, thickest in between. It stays on the shape that was drawn last."""
        line = curve(points, False)
        sub = self.near(line, max(w0, w1, .5) + 1.5)
        n = len(line) - 1
        m = np.zeros(sub.x.shape, bool)
        for i, (a, b) in enumerate(zip(line, line[1:])):
            d = b - a
            t = np.clip(((sub.x - a[0]) * d[0] + (sub.y - a[1]) * d[1]) / max(float(d @ d), 1e-4), 0, 1)
            u = (i + t) / n
            m |= np.hypot(sub.x - a[0] - t * d[0], sub.y - a[1] - t * d[1]) <= (w0 + (w1 - w0) * u) * np.minimum(1, u * 6 + .2)
        sub.rgb[m & (sub.last if clip else sub.a)] = color

    def finish(self, rim=True):
        a = self.a
        rgb = self.rgb
        if rim:
            def shifted(dx, dy):
                return nd.shift(a.astype(np.uint8), (round(dy * Z), round(dx * Z)), order=0).astype(bool)
            r = RIM_WIDE
            edge = a & self.cloth & (~shifted(.25 * r, 1.3 * r) | ~shifted(1.05 * r, .55 * r))
            soft = a & self.cloth & ~edge & (~shifted(.5 * r, 2.5 * r) | ~shifted(2 * r, 1.1 * r))
            rgb[edge] = self.rim_color
            rgb[soft] = rgb[soft] * .55 + self.rim_color * .24
        outline = (nd.distance_transform_edt(~a) <= INK_WIDE * Z * 1.25) & ~a
        rgb[outline] = self.ink_color
        alpha = (a | outline).astype(np.float32)
        h, w = alpha.shape
        cells = alpha.reshape(h // SS, SS, w // SS, SS)
        cover = cells.mean((1, 3))
        mean = (rgb * alpha[..., None]).reshape(h // SS, SS, w // SS, SS, 3).sum((1, 3)) / np.maximum(cells.sum((1, 3)), 1)[..., None]
        return np.dstack([mean, cover * 255]).clip(0, 255).round().astype(np.uint8)


def curve(points, closed, steps=7):
    p = np.array(points, float)
    n = len(p)
    if n < 3:
        return np.array([mix(p[0], p[-1], t) for t in np.linspace(0, 1, 8)])
    out = []
    for i in range(n if closed else n - 1):
        a, b, c, d = (p[j % n] if closed else p[min(max(j, 0), n - 1)] for j in (i - 1, i, i + 1, i + 2))
        for t in np.arange(steps) / steps:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.array(out if closed else out + [p[-1]])


def unit(a, b):
    d = b - a
    return d / max(hypot(*d), .01)


# --- The ninja ---
THIGH, SHIN, UPPER, FORE, HEAD = 21, 22, 15, 15.5, .88
SWORD = 62


class Act(Pose):
    """A pose with a blade angle in degrees (0 points ahead, 90 down), and what each hand does."""

    def __init__(self, hip, near, far, hand, other, blade=None, grip="fist", free="fist", both=False, eye=1., bend=(-1, -1),
                 elbows=(1, 1), plant=0, **kw):
        super().__init__(hip, near, far, hand, other, **kw)
        self.blade, self.grip, self.free, self.both, self.eye, self.bend, self.elbows, self.plant = blade, grip, free, both, eye, bend, elbows, plant


def hero_leg(c, hip, knee, ankle, toe, far):
    cloth, steel, red = (FAR, FARSTEEL, FARRED) if far else (CLOTH, STEEL, RED)
    down, thigh = unit(knee, ankle), unit(hip, knee)
    f = pt(cos(toe), sin(toe))
    up = pt(f[1], -f[0])
    front = pt(down[1], -down[0])
    # A tabi: heel, arch, and a toe that is split from the others.
    q = lambda a, b: ankle + f * a + up * b
    c.blob([q(-5.2, -4.6), q(-5.6, -1), q(-3.4, 2.6), q(2.6, 2.8), q(6.2, -.4), q(10.8, -2), q(11.6, -4.4), q(8, -5), q(2, -4.9)], cloth, .42, (0, -.05))
    c.brush([q(-5.2, -4.5), q(2, -4.3), q(11, -4.4)], .5, .5, steel[2])
    c.brush([q(7.2, -1), q(8.6, -2.6), q(9, -4.4)], .3, .45, INK)
    c.limb(knee, ankle, 5.4, 3.6, cloth, bulge=.6)
    # Shin guard: three plates, laced at the knee and the ankle.
    a, b = knee + down * 6.2 + front * .9, ankle - down * 2.6 + front * .5
    c.limb(a, b, 4.7, 3.6, steel, bulge=.5)
    for k in (.36, .68):
        m = mix(a, b, k)
        c.brush([m - front * 5.6 + down * 1., m + down * 1.7, m + front * 5.6 + down * .6], .45, .45, INK)
        c.brush([m - front * 1 + down * 2.7, m + front * 5 + down * 1.6], .35, .3, steel[5])
    c.brush([a + front * 2.2 + down * 1, b + front * 1.6 - down], .4, .3, steel[4])
    for m, r in ((a - down * .6, 5), (b + down * .4, 4)):
        c.limb(m - front * r, m + front * r, 1.15, 1.15, red, rim=False)
        c.brush([m - front * r, m + front * r], .2, .25, red[1])
    # Loose trousers, gathered under the knee.
    c.limb(hip, knee + thigh * .5, 8.2, 7.2, cloth, bulge=1.1)
    for s, w in ((.25, .9), (.52, 1.1), (.8, .8)):
        p = mix(hip, knee, s)
        side = pt(thigh[1], -thigh[0])
        c.brush([p - side * 9 + thigh * 1, p - side * 4 + thigh * 3.4, p + side * (1 + 3 * s) + thigh * 7.5], w, .12, cloth[0])
        c.brush([p - side * 8 + thigh * 2.6, p - side * 3.6 + thigh * 4.9], .45, .1, cloth[3])
    k = knee + down * 3.4
    c.limb(knee, k, 7, 5.2, cloth, ink=False)
    c.brush([knee + thigh * 3 - front * 3, knee + front * 2 + down * 2, k + front * 4], .7, .15, cloth[0])
    c.brush([knee - front * 6, knee + down * 2 - front * 1], .7, .15, cloth[0])


def hand(c, at, along, cloth, state, sense=1):
    side = pt(-along[1], along[0]) * sense  # Towards the thumb's far side.
    if state == "open":
        palm = at + along * 2.6
        for k, (spread, long) in enumerate(((-.62, 5.4), (-.25, 7.2), (.06, 7.6), (.36, 6.6))):
            base = palm + side * (k - 1.5) * 1.5 + along * 1
            d = along * cos(spread) + side * sin(spread)
            mid = base + d * long * .55
            tip = mid + (d + side * .12 * (k - 1.5)) / 1. * long * .5
            c.limb(base, mid, 1.25, 1.15, cloth)
            c.limb(mid, tip, 1.15, .8, cloth, ink=False)
        t = at + along * 1 - side * 2
        c.limb(t, t + along * 2.6 - side * 4.2, 1.35, .9, cloth)
        c.limb(at, palm + along * .6, 3.1, 3.3, cloth, rim=False)
    elif state == "limp":
        for k in range(3):
            base = at + along * 3 + side * (k - 1) * 1.7
            c.limb(base, base + along * 3.6 + side * 2.4, 1.2, .9, cloth)
        c.limb(at, at + along * 3, 3, 2.8, cloth)
    else:
        c.blob([at - along * 1 - side * 3.1, at + along * 3.4 - side * 3.6, at + along * 6 - side * 1.6, at + along * 6 + side * 2.4,
                at + along * 3 + side * 3.7, at - along * 1 + side * 3], cloth, .5, (-.02, -.05))
        for k in (-1.6, .2, 2):
            c.brush([at + along * 2.6 + side * k, at + along * 6 + side * (k * .85)], .32, .3, INK)
        c.brush([at + along * 1 - side * 2.4, at + along * 3.6 - side * .6, at + along * 4.2 + side * 1.4], .55, .3, cloth[4])


def hero_arm(c, shoulder, elbow, wrist, far=False, state="fist", sense=1):
    cloth, steel, red = (FAR, FARSTEEL, FARRED) if far else (CLOTH, STEEL, RED)
    up, along = unit(shoulder, elbow), unit(elbow, wrist)
    side, over = pt(along[1], -along[0]), pt(up[1], -up[0])
    hand(c, wrist, along, cloth, state, sense)
    c.limb(shoulder, elbow, 5, 4.4, cloth, bulge=.4)
    c.brush([elbow - up * 3 - over * 5, elbow - up * 2, elbow - up * .5 + over * 3], .6, .1, cloth[0])
    # Bracer.
    a, b = elbow + along * 2.4, wrist - along * .4
    c.limb(a, b, 4.5, 3.3, steel, bulge=.4)
    for k in (.33, .66):
        m = mix(a, b, k)
        c.brush([m - side * 5 - along * .6, m + along * .5, m + side * 5 - along * .6], .42, .42, INK)
        c.brush([m + side * .5 + along * 1.4, m + side * 4.4 + along * .4], .3, .3, steel[5])
    c.brush([a + side * 2 + along, b + side * 1.4 - along], .4, .25, steel[4])
    c.limb(b - side * 3.2, b + side * 3.2, 1., 1., red, rim=False)
    # Three shoulder plates that overlap downwards.
    for k in (2, 1, 0):
        m = shoulder + up * (k * 3.6 - 2.2)
        r = 6.6 - .35 * k
        c.blob([m - over * r * .9 - up * 1.6, m - up * 3, m + over * r * .9 - up * 1.6, m + over * (r + .4) + up * 2.2, m + up * 3.4,
                m - over * (r + .4) + up * 2.2], steel, .56, tuple(over * .035 - up * .05))
        c.brush([m - over * r + up * 1.7, m + up * 2.8, m + over * r + up * 1.7], .4, .4, steel[1])
        c.brush([m + over * (r - 2.6) - up * 1, m + over * (r - 1.2) + up * 1.4], .55, .35, steel[5])
        for u in (-3, .2, 3.2):
            c.brush([m + over * u + up * .6, m + over * u + up * 2.6], .42, .42, red[3])


def sword(c, at, angle, long=SWORD):
    """Held at at, which is the middle of the fist."""
    d = pt(cos(radians(angle)), sin(radians(angle)))
    side = pt(-d[1], d[0])
    if abs((angle + 180) % 360 - 180) > 90:
        side = -side  # The edge stays below.
    o = at + d * 6.4
    tip = o + d * SWORD
    sub = c.near([o, tip], 9)
    c.last[:] = False
    x, y = sub.x - o[0], sub.y - o[1]
    along, v = x * d[0] + y * d[1], x * side[0] + y * side[1]
    v = v + np.clip(along, 0, 99)**2 * .0013
    end = np.clip((SWORD - along) / 9, 0, 1)
    temper = .35 + .35 * np.sin(along * .9)
    shade = np.where(v > temper, .99, np.where(v > -.5, .62, np.where(v > -1.3, .3, .05)))
    # A streak of light runs over the steel.
    shade = np.where(np.abs(along - 34 - v * 1.5) < 3.4, .99, shade)
    sub.fill((along > -1) & (along <= long) & (v < 2.2) & (v > 2.2 - 4.4 * end**.6), shade, BLADE, rim=False)
    c.limb(at - d * 11, at + d * 5, 1.9, 1.9, CLOTH, rim=False)
    for k in np.arange(-10, 4, 3.):
        m = at + d * k
        c.poly([m - d * 1.2, m + side * 1.5, m + d * 1.2, m - side * 1.5], RED, .6, ink=False, rim=False)
    c.limb(at - d * 11.6, at - d * 11, 2.1, 2.1, GOLD, rim=False)
    g = at + d * 5.4
    c.blob([g - side * 4.6 - d * .9, g - side * 4.6 + d * .9, g + side * 4.6 + d * .9, g + side * 4.6 - d * .9], GOLD, .6, (-.1, -.06), rim=False)


def scabbard(c, top, d, full):
    side = pt(-d[1], d[0])
    end = top + d * 56
    c.limb(top, end, 2.9, 2.5, LACQUER, rim=True)
    c.brush([top + side * -1.2, end + side * -1.2], .45, .4, LACQUER[4])
    c.limb(top, top + d * 2.2, 3.1, 3.1, GOLD, rim=False)
    c.limb(end - d * 3, end, 2.9, 2.6, GOLD, rim=False)
    for k in (12, 15, 18):
        m = top + d * k
        c.limb(m - side * 2.7, m + side * 2.7, .9, .9, RED, rim=False)
    if full:
        c.limb(top - d * 17, top - d * 2, 2., 2., CLOTH)
        for k in np.arange(-15, -2, 3.2):
            m = top + d * k
            c.poly([m - d * 1.3, m + side * 1.6, m + d * 1.3, m - side * 1.6], RED, .6, ink=False, rim=False)
        c.limb(top - d * 17.6, top - d * 17, 2.2, 2.2, GOLD, rim=False)
        g = top - d * .6
        c.blob([g - side * 4.8 - d * .9, g - side * 4.8 + d * .9, g + side * 4.8 + d * .9, g + side * 4.8 - d * .9], GOLD, .6, (-.1, -.06), rim=False)


def hero(p):
    """Returns the picture and where the scarf is tied."""
    c = HD()
    t = radians(p.lean)
    axis = pt(sin(t), -cos(t))
    side = pt(-axis[1], axis[0])
    R = lambda q: turn(q, p.spin, pt(0, -46)) if p.spin else q
    neck = p.hip + axis * (27 - p.crunch)
    shoulder, back = neck - axis * 5.4 - side * 2.5, neck - axis * 5.6 + side * 3.6
    hips = p.hip - side * .8, p.hip + side * 2.2
    nk, na = joint(hips[0], p.near, THIGH, SHIN, p.bend[0])
    fk, fa = joint(hips[1], p.far, THIGH, SHIN, p.bend[1])
    ne, nh = joint(shoulder, p.hand, UPPER, FORE, p.elbows[0])
    blade = pt(cos(radians(p.blade)), sin(radians(p.blade))) if p.blade is not None else None
    goal = nh + unit(ne, nh) * 3 - blade * 6 if p.both else p.other
    fe, fh = joint(back, goal, UPPER, FORE, p.elbows[1])
    toes = [radians(a) + p.spin for a in p.toes]

    hang = turn(-axis, radians(20), pt(0, 0))
    scabbard(c, R(neck - axis * 1.5 - side * 7.5), turn(hang, p.spin, pt(0, 0)), p.blade is None)
    if not p.both:
        hero_arm(c, R(back), R(fe), R(fh), True, p.free, -1)
    hero_leg(c, R(hips[1]), R(fk), R(fa), toes[1], True)
    hero_leg(c, R(hips[0]), R(nk), R(na), toes[0], False)

    # Jacket: chest, waist and a split skirt.
    at = lambda f, u: R(p.hip + side * f + axis * u)
    top = 27 - p.crunch
    c.blob([at(-8.2, 3), at(-9.3, -3), at(-10.4, -8.5), at(-3, -7), at(1, -4.5), at(4, -8), at(9.6, -7.5), at(8.8, -2), at(8, 3)], CLOTH, .5, (-.02, -.03))
    for f, e in ((-6, -9), (-2, -5), (5, 6.5)):
        c.brush([at(f, 2), at((f + e) / 2, -3), at(e, -8)], .7, .2, CLOTH[0])
    c.brush([at(1.2, 2), at(1, -5)], .5, .6, INK)
    c.blob([at(-7.6, 1), at(-8.6, 8), at(-10.2, top - 9), at(-8.4, top - 2.5), at(-2, top), at(5, top - 1), at(9.8, top - 5), at(10.8, top - 10),
            at(8.4, 9), at(7.6, 1)], CLOTH, .5, (-.022, -.014))
    # Folds pull towards the sash.
    for a, m, b, w in (((-9, top - 11), (-6, 10), (-3, 4), 1.1), ((-5, top - 12), (-3, 9), (0, 5), .8), ((10, top - 10), (7.5, 10), (4, 4.5), 1.2),
                       ((5, top - 9), (4.6, 10), (2.4, 5.5), .7)):
        c.brush([at(*a), at(*m), at(*b)], w, .15, CLOTH[0])
    c.brush([at(7.6, top - 4), at(5, top - 12), at(-3, 4.5)], .75, .6, CLOTH[4])
    c.brush([at(6, top - 4), at(3.4, top - 12), at(-4.5, 4.5)], .55, .5, INK)
    c.brush([at(-7.5, top - 3), at(1, 12), at(8, 5)], 1.35, 1.35, RED[1])
    c.brush([at(-7.5, top - 2.5), at(1, 12.5), at(8, 5.5)], .4, .4, RED[3])
    # Sash: two turns, a knot and its ends.
    for k, (dx, long) in enumerate(((-1, 15), (-3.4, 11))):
        a = p.hip + axis * 1.5 + side * (3.5 + dx)
        b = a - axis * long - side * (p.tail * (1 + k * .4) + k * 2)
        m = mix(a, b, .5) - side * (p.tail * .3)
        c.blob([R(a - side * 1.5), R(a + side * 1.5), R(m + side * 2.1), R(b + side * 2.4), R(b - axis * 1.4), R(b - side * 1.7), R(m - side * 1.7)],
               RED, .5 - k * .16, (-.03, -.02), rim=False)
        c.brush([R(a), R(m), R(b - side)], .5, .2, RED[1])
    c.limb(at(-6, 2.8), at(6, 2), 3., 3., RED, rim=False)
    c.brush([at(-9, 3.4), at(0, 3.2), at(9, 1.6)], .45, .4, RED[0])
    c.brush([at(-8.6, 1), at(0, .9), at(6, .2)], .35, .2, RED[1])
    c.blob([at(3, 4.6), at(6.2, 4.4), at(6.8, 1.4), at(5, -.2), at(2.6, 1)], RED, .62, (-.05, -.05), rim=False)
    c.brush([at(4, 3.6), at(5.2, .6)], .4, .3, RED[0])

    # Head. The hood's peak hangs back, and its edge frames the face.
    tilt = radians(p.nod + p.lean * .35)
    hx, hy = pt(cos(tilt), sin(tilt)) * HEAD, pt(-sin(tilt), cos(tilt)) * HEAD
    head = neck + axis * 8 + side * 2.2
    H = lambda x, y: R(head + hx * x + hy * y)
    c.blob([H(9.4, -8.4), H(3, -12.6), H(-5, -12.4), H(-12, -11), H(-20.5, -9.6), H(-17, -6), H(-12.8, -2.6), H(-11.4, 2), H(-10, 9), H(0, 11), H(9, 10), H(11.2, 4),
            H(11.8, -2)], CLOTH, .44, (-.012, -.035))
    for a, m, b, w in (((-17, -8.4), (-9, -6.6), (-3, -8), .9), ((-11.4, 1), (-7, -2), (-4, -2.4), 1.), ((-9, 9), (-6, 4), (-4.4, 1.5), 1.1), ((-2, -12), (-5, -8), (-4.6, -5), .7)):
        c.brush([H(*a), H(*m), H(*b)], w, .1, CLOTH[0])
    c.brush([H(-8, -9), H(-3, -10), H(3, -10.4)], .5, .2, CLOTH[4])
    # Opening of the hood, in shadow; then the headband, the eye and the mask.
    c.blob([H(2.6, -8.6), H(-1, -5), H(-1.8, 1), H(0, 7), H(4, 10), H(10.4, 9), H(12.2, 3), H(12, -3), H(9.4, -7.8)], FAR, .22, ink=True, rim=False)
    c.poly([H(-1.5, -5.8), H(4, -7), H(11.3, -5.9), H(12.2, -2.2), H(5, -2.6), H(-1.9, -2.2)], RED, .62, (.02, -.07), clip=True, ink=False, rim=False)
    c.brush([H(-2, -4.1), H(5, -4.9), H(12, -4)], .32, .3, RED[1])
    c.brush([H(-2, -2), H(5, -2.3), H(12.2, -2)], .45, .5, INK)
    c.blob([H(.6, 3.4), H(6, 2.6), H(12.2, 2.4), H(13, 5), H(11, 9.6), H(4, 10.6), H(0, 8)], CLOTH, .36, (.012, -.045), ink=False, rim=False, clip=True)
    c.brush([H(1, 5.4), H(5, 5), H(9, 3.2)], .5, .1, CLOTH[0])
    c.brush([H(2, 8.4), H(6, 7.2), H(10, 5)], .5, .1, CLOTH[0])
    if p.eye > 0:
        o = p.eye
        c.poly([H(4.2, -1.3 * o), H(10.8, .5), H(10.2, .5 + 1.5 * o), H(6.2, .4 + 1.1 * o)], BLADE, .95, ink=False, rim=False)
        c.brush([H(3.2, -1.9), H(7, -1.3 * o), H(11.6, .2)], .5, .5, INK)
    else:
        c.brush([H(4.6, .8), H(7.6, 1.7), H(10.6, 1.4)], .4, .3, CLOTH[4])
    # Scarf: three rolls round the neck, and a fold over the chest.
    N = lambda f, u: R(neck + side * f + axis * u)
    c.blob([N(-6, -2), N(3, -1), N(10.4, -2), N(10.6, -8), N(7, -15.5), N(2.6, -11), N(-3, -8)], RED, .46, (-.012, .012), rim=False)
    c.brush([N(8.6, -4), N(8, -9), N(7, -14)], .8, .2, RED[1])
    c.brush([N(4.6, -4), N(5, -8.4), N(6, -12)], .6, .2, RED[0])
    c.blob([N(-9.6, -1.4), N(-8.4, 3), N(-2, 4), N(5, 3.2), N(11.4, 3.4), N(12, -.8), N(9, -4.8), N(0, -6), N(-7.4, -5)], RED, .58, (-.012, .035), rim=False)
    c.brush([N(-9, 1), N(0, 1.8), N(11.6, .9)], .6, .35, RED[1])
    c.brush([N(-8, -3), N(0, -2), N(10.6, -2)], .75, .3, RED[0])
    c.brush([N(-6, 2.8), N(0, 3), N(6, 2.3)], .4, .2, RED[5])
    if p.blade is not None:
        along = unit(R(ne), R(nh))
        sword(c, R(nh) + along * 3, p.blade + np.degrees(p.spin), p.plant or SWORD)
        if p.both:
            hero_arm(c, R(back), R(fe), R(fh), True)
    hero_arm(c, R(shoulder), R(ne), R(nh), False, p.grip)
    return c.finish(), N(-8.4, -.6)


def doorway():
    """Seen from the front, against the light: feet wide, blade out to the side. Mirrored parts on both sides."""
    c = HD()
    P = lambda s, x, y: pt(s * x, y)
    for s in (-1, 1):
        q = lambda x, y: P(s, x + (y + 43) * .21, y)
        # Foot, guarded shin and wide trousers.
        c.blob([q(17.5, -8), q(16, -2), q(18, .4), q(26.5, .2), q(28.5, -2.4), q(24.5, -7.6)], CLOTH, .36, (0, -.05))
        c.limb(q(16.4, -25), q(21, -7), 5, 3.9, STEEL, bulge=.5)
        for y in (-19, -13.5):
            c.brush([q(12, y + .8), q(18.4, y + 2), q(25, y)], .45, .45, INK)
        for y, x, r in ((-22.6, 17, 5), (-7.6, 20.8, 4.1)):
            c.limb(q(x - r, y + .6), q(x + r, y - .6), 1.15, 1.15, RED, rim=False)
        c.blob([q(1, -43), q(.6, -36), q(7, -29), q(10.4, -23), q(16, -21), q(23, -23.4), q(23.6, -30), q(17, -38), q(10.4, -46)], CLOTH, .42, (0, .012))
        for a, m, b, w in (((3, -40), (9, -34), (14, -26), 1.1), ((9, -43), (15, -36), (19, -28), 1.), ((8, -29), (12, -27), (17, -26), .7)):
            c.brush([q(*a), q(*m), q(*b)], w, .15, CLOTH[0])
    # Scabbard behind his shoulder.
    scabbard(c, pt(9, -75), unit(pt(9, -75), pt(-16, -36)), False)
    c.blob([pt(-9.6, -41), pt(-10, -50), pt(-13.6, -60), pt(-13, -69), pt(-5, -72), pt(5, -72), pt(13, -69), pt(13.6, -60), pt(10, -50), pt(9.6, -41)], CLOTH, .44, (0, -.012))
    for s in (-1, 1):
        for a, m, b, w in (((13, -62), (8, -55), (4, -46), 1.2), ((8, -60), (5, -54), (2, -47), .8)):
            c.brush([P(s, *a), P(s, *m), P(s, *b)], w, .15, CLOTH[0])
    c.brush([pt(7, -70), pt(1, -58), pt(-6, -46)], .8, .6, CLOTH[4])
    c.brush([pt(-7, -70), pt(-1.5, -60)], .8, .6, CLOTH[4])
    c.brush([pt(11, -68), pt(0, -56), pt(-9, -47)], 1.4, 1.4, RED[1])
    for k, (x, y, x2) in enumerate(((-4, -25, -7), (3, -22, 1))):
        c.blob([pt(x - 1.6, -42), pt(x + 1.6, -42), pt(x2 + 2.6, y - 6), pt(x2 + 2.6, y), pt(x2, y + 2), pt(x2 - 2.4, y - 1)], RED, .5 - .1 * k, (0, -.02), rim=False)
        c.brush([pt(x, -41), pt(x2 + .5, y - 3)], .5, .2, RED[1])
    c.limb(pt(-8, -43.4), pt(8, -43.4), 3.1, 3.1, RED, rim=False)
    c.brush([pt(-11, -43), pt(0, -42.4), pt(11, -43)], .45, .4, RED[0])
    c.blob([pt(-3, -46.4), pt(3, -46.4), pt(3.6, -41), pt(-3.6, -41)], RED, .64, rim=False)
    # Arms hang away from the body; the blade points out and down.
    sword(c, pt(28.5, -43), 32)
    hero_arm(c, pt(12.5, -65), pt(21, -56), pt(26, -45.5), False)
    hero_arm(c, pt(-12.5, -65), pt(-21.5, -55), pt(-23.5, -42), False, sense=-1)
    # Hood from the front, with both eyes lit.
    c.blob([pt(-10.4, -68), pt(-11.4, -78), pt(-9.6, -87), pt(-3, -93.4), pt(1.4, -96), pt(4, -92.6), pt(9.6, -87), pt(11.4, -78), pt(10.4, -68)], CLOTH, .42, (0, -.012))
    for s in (-1, 1):
        c.brush([P(s, 10.8, -74), P(s, 9.2, -84), P(s, 3, -91)], .9, .2, CLOTH[0])
    c.blob([pt(-7.4, -72), pt(-8.2, -80), pt(-5, -87), pt(0, -89), pt(5, -87), pt(8.2, -80), pt(7.4, -72)], FAR, .15, rim=False)
    c.poly([pt(-9, -85), pt(0, -84), pt(9, -85), pt(9, -81.4), pt(0, -80.6), pt(-9, -81.4)], RED, .5, clip=True, ink=False, rim=False)
    c.poly([pt(-8, -76.4), pt(0, -77.6), pt(8, -76.4), pt(8, -68), pt(-8, -68)], CLOTH, .34, clip=True, ink=False, rim=False)
    for s in (-1, 1):
        c.poly([P(s, 1.4, -78), P(s, 6.4, -80.2), P(s, 5.8, -77.8), P(s, 3, -77.2)], BLADE, .99, ink=False, rim=False)
    c.blob([pt(-9, -67), pt(0, -65), pt(9, -67), pt(6, -59), pt(1, -53), pt(-5, -59)], RED, .44, (0, -.02), rim=False)
    c.brush([pt(4, -65), pt(3, -60), pt(1, -55)], .9, .2, RED[1])
    c.blob([pt(-12, -70), pt(-8, -74), pt(0, -72.4), pt(8, -74), pt(12, -70), pt(9, -65.6), pt(0, -63.6), pt(-9, -65.6)], RED, .56, (0, -.05), rim=False)
    c.brush([pt(-11.4, -70), pt(0, -67.6), pt(11.4, -70)], .75, .4, RED[0])
    return c.finish(), pt(9, -69)


def run(i, blade=None, n=12):
    t = i / n
    near, far = spline(STRIDE, t), spline(STRIDE, t + .5)
    bob, swing = cos(4 * pi * (t - .12)) * 2.2, cos(2 * pi * t)
    kw = dict(toes=(near[2], far[2]), tail=9 + 2 * sin(4 * pi * t))
    other = (16 + 16 * swing, -53 - 7 * abs(swing) + 3 * swing)
    if blade is None:
        return Act((0, -43 + bob), near[:2], far[:2], (4 - 20 * swing, -51 - 6 * abs(swing) - 4 * swing), other, lean=22, nod=-10, **kw)
    # The blade trails behind him, level with the ground.
    return Act((1, -41 + bob), near[:2], far[:2], (-19 - 2 * swing, -44 + bob), other, lean=33, nod=-17, blade=blade + 4 * swing, free="open", **kw)


P = Act
HERO_POSES = {
    "Run": [run(i) for i in range(12)],
    "Leap": [P((0, -47), (-22, -19), (15, -37), (-17, -64), (21, -68), lean=18, nod=-8, toes=(66, 24), tail=6),
             P((0, -50), (-7, -31), (18, -44), (-18, -62), (19, -70), lean=4, nod=-2, toes=(48, 6), tail=12)],
    "Kick": [P((0, -50), (27, -52), (-8, -33), (-18, -54), (17, -70), lean=-16, nod=8, toes=(-62, 46), tail=10, bend=(-1, -1)),
             P((0, -50), (44, -55), (-9, -35), (-25, -56), (10, -77), lean=-32, nod=18, toes=(-84, 50), tail=17)],
    "Stand": [P((-2, -39), (-20, -5), (17, -5), (-17, -42), (17, -45), lean=10, nod=-4, blade=148, tail=6)],
    "StandBack": [doorway],
    "Charge": [run(i * 2, 168) for i in range(6)],
    "Slash1": [P((-4, -41), (-18, -5), (13, -5), (-7, -88), (17, -58), lean=-4, nod=4, blade=-125, both=True, tail=1),
               P((5, -36), (-22, -7), (23, -5), (28, -60), (0, 0), lean=20, nod=-8, blade=-4, both=True, toes=(18, 0), tail=10),
               P((7, -32), (-25, -8), (24, -5), (22, -31), (0, 0), lean=33, nod=-16, blade=38, both=True, toes=(28, 0), tail=7)],
    "Slash2": [P((-3, -32), (-21, -5), (17, -5), (-12, -31), (21, -46), lean=32, nod=-18, blade=150, tail=4, toes=(8, 0)),
               P((3, -38), (-21, -7), (19, -5), (26, -47), (-13, -52), lean=14, nod=-6, blade=14, free="open", toes=(18, 0), tail=8),
               P((3, -44), (-17, -8), (15, -5), (17, -88), (-20, -50), lean=-4, nod=-4, blade=-66, free="open", toes=(28, 0), tail=13)],
    "Slash3": [P((-2, -35), (-22, -5), (17, -5), (-16, -54), (14, -50), lean=10, nod=-2, blade=176, toes=(4, 0), tail=-4),
               P((7, -31), (-29, -8), (28, -5), (36, -55), (-20, -58), lean=24, nod=-12, blade=0, free="open", toes=(32, 0), tail=14),
               P((6, -30), (-30, -8), (27, -5), (25, -36), (-22, -62), lean=32, nod=-18, blade=26, free="open", toes=(32, 0), tail=10)],
    "Flip": [P((-7, -37), (0, -25), (6, -26), (11, -36), (15, -38), lean=52, nod=22, toes=(35, 30), crunch=6, tail=4)],
    "Lock": [P((-3, -35), (-28, -7), (18, -5), (20, -62), (0, 0), lean=24, nod=-12, blade=-68, both=True, toes=(24, 0), tail=5),
             P((-5, -33), (-29, -7), (17, -5), (17, -60), (0, 0), lean=20, nod=-10, blade=-76, both=True, toes=(28, 0), tail=2)],
    "Reach": [P((3, -38), (-31, -13), (25, -6), (-22, -44), (45, -69), lean=36, nod=-22, blade=168, free="open", toes=(52, -6), tail=13),
              P((6, -36), (-32, -15), (29, -5), (-21, -46), (48, -72), lean=42, nod=-28, blade=162, free="open", toes=(58, 0), tail=16)],
    "Pierced": [P((2, -40), (-16, -5), (13, -5), (-20, -50), (24, -58), lean=-8, nod=-8, blade=118, free="open", tail=-8, eye=1.3),
                P((6, -38), (-16, -6), (12, -5), (-22, -58), (23, -71), lean=-20, nod=-16, free="open", grip="open", tail=-12, eye=1.3, toes=(12, 0)),
                P((8, -35), (-17, -7), (11, -5), (-24, -66), (20, -77), lean=-27, nod=-24, free="open", grip="open", tail=-14, eye=.6, toes=(22, 0))],
    "Knees": [P((-4, -24), (-21, -4), (-16, -4), (-9, -22), (16, -25), lean=10, nod=14, free="limp", grip="limp", toes=(74, 78), tail=0, eye=.6),
              P((-5, -23), (-22, -4), (-17, -4), (-3, -14), (19, -14), lean=34, nod=22, free="limp", grip="limp", toes=(76, 80), crunch=3, tail=2, eye=.4)],
    "Fall": [P((-6, -21), (-30, -5), (-25, -4), (14, -14), (27, -12), lean=62, nod=14, free="open", grip="open", toes=(84, 88), tail=8, eye=.4),
             P((-7, -13), (-44, -4), (-38, -4), (29, -7), (41, -6), lean=82, nod=14, free="open", grip="limp", toes=(100, 96), tail=6, eye=0)],
    "Lie": [P((-7, -9), (-48, -4), (-44, -4), (26, -4), (50, -5), lean=92, nod=24, free="limp", grip="limp", toes=(140, 110), tail=3, eye=0)],
    "LieTwitch": [P((-7, -9), (-48, -4), (-44, -4), (26, -4), (51, -6), lean=92, nod=23, free="open", grip="limp", toes=(140, 110), tail=3, eye=.35)],
    "PushUp": [P((-10, -14), (-50, -5), (-42, -4), (15, -4), (27, -4), lean=72, nod=10, free="open", grip="fist", toes=(96, 92), tail=4, eye=.5),
               P((-13, -21), (-39, -5), (-31, -4), (11, -6), (20, -5), lean=54, nod=10, grip="fist", toes=(86, 84), crunch=2, tail=4, eye=.7),
               P((-9, -23), (-30, -5), (15, -5), (-2, -20), (20, -25), lean=40, nod=12, grip="fist", toes=(78, 0), crunch=2, tail=3, eye=.8)],
    "Kneel": [P((-7, -23), (-28, -5), (14, -5), (23, -50), (0, 0), lean=22, nod=26, blade=90, both=True, plant=45, toes=(76, 0), tail=2, eye=0)],
    "Rise": [P((-6, -28), (-26, -6), (14, -5), (3, -24), (18, -34), lean=32, nod=-2, toes=(48, 0), tail=4),
             P((-3, -36), (-19, -5), (14, -5), (-8, -36), (16, -42), lean=18, nod=-4, toes=(8, 0), tail=5)],
    "Vow": [P((-1, -42), (-14, -5), (13, -5), (-13, -46), (20, -66), lean=2, nod=-10, tail=8, blade=142)],
}


# --- The foot soldier: the guard, drawn with the finer brush ---
S_IRON = ramp("1b1018", "35212c", "573843", "82575a", "b58678", "ecc0a2")
guard.Canvas = lambda w, h, ox, oy: HD(250, 200, 125, 170)
for name, colors in dict(MAROON="160712 260b1c 3c1228 581a34 7c2b45 b04a5c", FARMAROON="0d040b 180812 260b1a 36112a 481a30 5c2136",
                         IRON="1b1018 35212c 573843 82575a b58678 ecc0a2", FARIRON="100a0f 1f131a 33212a 4a2f37 5f4046 785255",
                         FLAME="540a1a 8e1620 c82f20 f2641f ff8f34 ffc168", FARFLAME="33070f 540f18 7d1f18 a13d1a b85c26 c97838",
                         STRAW="6a2a14 9c4719 cf6c22 f2943a ffbd60 ffe2a0", WRAP="33212c 5a404a 8a655f b58c7c d8b098 f4dcbc",
                         FARWRAP="1b1018 2f1f28 48333a 5c4247 7c5f5c 907268", LACQUER="260a16 4c1424 7c2230 a8362f d2603f f6a070",
                         GOLD="6a3510 a0601a d0902a ffc94a ffe28a fff6c8").items():
    setattr(guard, name, ramp(*colors.split()))


def soldier(*args, **kw):
    spin, about = kw.pop("spin", 0), kw.pop("about", (0, -30))
    c = guard.guard(*args, **kw)
    return c, None


def soldier_poses():
    g = lambda *a, **k: (a, k)
    hip = (-1, -37)
    idle = []
    for i in range(4):
        b, late = sin(2 * pi * i / 4), sin(2 * pi * i / 4 - 1)
        idle.append(g((-1, -37 + .8 * b), (-17, -5), (16, -5), (5, -37 + b), (15, -43 + b), lean=9 + .7 * b, nod=-2, sway=2 * late, blade=14 + 1.5 * late))
    rush, leave = [], []
    for i in range(8):
        t = i / 8
        near, far = spline(STRIDE, t), spline(STRIDE, t + .5)
        bob, swing = cos(4 * pi * (t - .12)) * 1.8, cos(2 * pi * t)
        rush.append(g((0, -39 + bob), (near[0] * .9, near[1]), (far[0] * .9, far[1]), (-9 - 4 * swing, -64 + bob), (0, 0), lean=22, nod=-10,
                      toes=(near[2], far[2]), sway=8 + 2 * sin(4 * pi * t), blade=-118 + 4 * swing, both=True))
        near, far = spline(guard.WALK, t), spline(guard.WALK, t + .5)
        bob = cos(4 * pi * (t - .05))
        leave.append(g((0, -39 + 1.1 * bob), near[:2], far[:2], (-2 - 7 * swing, -36 + .8 * bob), (6 + 9 * swing, -38), lean=3, nod=2, toes=(near[2], far[2]),
                       sway=3 + 2 * sin(4 * pi * t), blade=23 + 3 * swing))
    return {
        "Idle": idle, "Run": rush,
        "Ready": [g((-4, -35), (-19, -5), (17, -5), (-9, -62), (0, 0), lean=6, nod=1, sway=-2, blade=-95, both=True),
                  g((-5, -33), (-22, -5), (18, -5), (-18, -65), (0, 0), lean=13, nod=-3, sway=0, blade=-130, both=True)],
        "Strike": [g((5, -33), (-24, -8), (24, -6), (19, -76), (0, 0), lean=20, nod=-6, toes=(24, -14), sway=5, blade=-62, both=True),
                   g((8, -30), (-29, -8), (29, -5), (38, -52), (0, 0), lean=28, nod=-10, toes=(32, 0), sway=10, blade=-4, both=True),
                   g((8, -29), (-30, -8), (29, -5), (35, -33), (0, 0), lean=33, nod=-14, toes=(34, 0), sway=8, blade=22, both=True)],
        "Lunge": [g((-4, -33), (-24, -6), (18, -5), (-8, -48), (0, 0), lean=14, nod=-4, toes=(10, 0), sway=0, blade=-4, both=True),
                  g((10, -30), (-28, -9), (31, -5), (38, -50), (0, 0), lean=34, nod=-16, toes=(40, 0), sway=12, blade=-4, both=True)],
        "Hit": [g((-3, -38), (-7, -6), (15, -9), (12, -70), (17, -60), lean=-18, nod=-6, toes=(0, -24), sway=-8, blade=-50),
                g((-8, -36), (6, -14), (20, -22), (-2, -82), (12, -66), lean=-42, nod=-8, toes=(-30, -44), sway=-14, blade=-96)],
        "Walk": leave,
    }


def fallen():
    """Flat on his back, his hat beside him over his face, and the sword out of his hand."""
    body = guard.Body((-4, -8), (35, -5), (28, -22), (-10, -4), (-30, -4), lean=-90, nod=24, toes=(-60, 4), blade=0, both=False, spark=0, sway=0)
    plain = guard.katana
    guard.katana = lambda c, hand, angle: hand
    try:
        picture = guard.draw(body)
    finally:
        guard.katana = plain
    return picture


def arc(i):
    """A wide crescent that follows the blade, from above his head round to the ground ahead."""
    n, mid = 760, 380
    ys, xs = np.mgrid[0:n * 2, 0:n * 2].astype(np.float32)
    x, y = (xs + .5) / 2 - mid, (ys + .5) / 2 - mid
    r, t = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    head, start = [34, 56, 62][i], [-112, -96, -58][i]
    along = np.clip((t - start) / (head - start), 0, 1)
    thick = 205 * along**1.1 * np.clip((head - t) / 7, 0, 1)**.55 * [1, .8, .36][i]
    depth = (372 - 26 * (1 - along)**2 - r) / np.maximum(thick, .01)
    inside = (t > start) & (t < head) & (depth >= 0) & (depth <= 1) & (thick > 1)
    streak = np.sin(r * .21 + np.sin(t * .05) * 2) + .5 * np.sin(r * .53 + 1)
    if i:
        inside &= (streak > [0, -.75, -.1][i]) | (depth < .2)
    out = np.zeros((*r.shape, 4), np.float32)
    for limit, color, alpha in ((1.01, (44, 84, 214), 120), (.78, (54, 150, 255), 180), (.56, (92, 226, 255), 225), (.36, (200, 250, 255), 250), (.2, (255, 255, 255), 255)):
        out[inside & (depth < limit)] = (*color, alpha)
    a = out[..., 3].reshape(n, 2, n, 2)
    c = (out[..., :3] * out[..., 3:]).reshape(n, 2, n, 2, 3).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1)[..., None]
    return np.dstack([c, a.mean((1, 3))]).round().astype(np.uint8)


# --- Packing ---
def work(job):
    who, name, i = job
    if who == "hero":
        p = HERO_POSES[name][i]
        image, knot = p() if callable(p) else hero(p)
        return job, image, tuple(knot)
    if name == "Down":
        return job, fallen(), None
    a, k = soldier_poses()[name][i]
    return job, guard.guard(*a, **k), None


def bleed(image):
    """Gives clear pixels the colour of the nearest solid one, so filtering leaves no dark fringe."""
    near = nd.distance_transform_edt(image[..., 3] == 0, return_distances=False, return_indices=True)
    image = image.copy()
    image[..., :3] = image[..., :3][tuple(near)]
    return image


def trim(name, frames, ox, oy, pad=4):
    used = np.any([f[..., 3] > 0 for f in frames], 0)
    ys, xs = np.where(used.any(1))[0], np.where(used.any(0))[0]
    h, w = used.shape
    if not (ys[0] and xs[0] and ys[-1] < h - 1 and xs[-1] < w - 1):
        print("A frame runs off its canvas:", name, ys[0], xs[0], h - ys[-1], w - xs[-1])
    box = np.s_[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    return [bleed(np.pad(f[box], ((pad, pad), (pad, pad), (0, 0)))) for f in frames], ox - xs[0] + pad, oy - ys[0] + pad


def pack(reels, path):
    """Shelves of reels, the tallest first. Returns the lines of the table."""
    order = sorted(reels, key=lambda k: -reels[k][0][0].shape[0])
    shelves, spots = [], {}
    for name in order:
        h, w = reels[name][0][0].shape[:2]
        w *= len(reels[name][0])
        assert w <= 4096, (name, w)
        shelf = next((s for s in shelves if s[1] + w <= 4096), None)
        if shelf is None:
            shelf = [sum(s[2] for s in shelves), 0, h]
            shelves.append(shelf)
        spots[name] = shelf[1], shelf[0]
        shelf[1] += w
    high, wide = sum(s[2] for s in shelves), max(s[1] for s in shelves)
    assert high <= 4096, high
    sheet = np.zeros((high, wide, 4), np.uint8)
    out = []
    for name, (frames, ox, oy) in reels.items():
        x, y = spots[name]
        h, w = frames[0].shape[:2]
        for i, f in enumerate(frames):
            sheet[y:y + h, x + i * w:x + i * w + w] = f
        out.append(f'\t"{name}": [Rect2({x}, {y}, {w}, {h}), {len(frames)}, Vector2({ox:g}, {oy:g})],')
    Image.fromarray(sheet).save(path, optimize=True)
    print(path, sheet.shape)
    return out


def contact(reels, path, scale=.5):
    rows, line, x = [], [], 0
    for name, (frames, *_) in reels.items():
        for f in frames:
            if x + f.shape[1] > 3400:
                rows.append(line)
                line, x = [], 0
            line.append((x, f))
            x += f.shape[1]
    rows.append(line)
    highs = [max(f.shape[0] for _, f in r) for r in rows]
    sheet = Image.new("RGBA", (3400, sum(highs)), (52, 58, 104, 255))
    y = 0
    for r, h in zip(rows, highs):
        for x, f in r:
            sheet.alpha_composite(Image.fromarray(f), (x, y + h - f.shape[0]))
        y += h
    sheet.resize((int(3400 * scale), int(sheet.height * scale)), Image.LANCZOS).convert("RGB").save(path)


def main():
    only = sys.argv[2].split(",") if len(sys.argv) > 2 else None  # Names of reels to look at, without saving the art.
    jobs = [("hero", k, i) for k, v in HERO_POSES.items() for i in range(len(v))]
    jobs += [("soldier", k, i) for k, v in [*soldier_poses().items(), ("Down", [0])] for i in range(len(v))]
    if only:
        jobs = [j for j in jobs if f"{j[0]}:{j[1]}" in only or j[0] in only]
    sheets = {"hero": {}, "soldier": {}}
    with Pool() as pool:
        for (who, name, i), image, knot in pool.map(work, jobs, 1):
            sheets[who].setdefault(name, []).append((image, knot))
    tables, knots = {}, []
    for who, moves in sheets.items():
        if not moves:
            continue
        ox, oy = 125 * K, 170 * K
        reels = {}
        for name, frames in moves.items():
            reels[name] = trim(name, [f for f, _ in frames], ox, oy)
            if who == "hero":
                px, py = 0, 0
                if name == "Flip":  # Its pivot is the middle of the ball.
                    f, a, b = reels[name]
                    a2, b2 = f[0].shape[1] // 2, f[0].shape[0] // 2
                    px, py = a2 - a, b2 - b
                    reels[name] = (f, a2, b2)
                knots.append(f'\t"{name}": [' + ", ".join(f"Vector2({k[0] * K - px:.1f}, {k[1] * K - py:.1f})" for _, k in frames) + "],")
        if only:
            contact(reels, f"/tmp/w/f/{who}.png")
            continue
        if who == "hero":
            arcs = [bleed(np.pad(arc(i)[:, 180:], ((2, 2), (2, 2), (0, 0)))) for i in range(3)]
            reels["Arc"] = (arcs, 380 - 180 + 2, 382)
        tables[who] = pack(reels, ROOT / f"art/Story{who.title()}.png")
    if only:
        return
    out = ["class_name StoryFighterArt", "",
           "# Made by tools/story/fighters.py with art/StoryHero.png and art/StorySoldier.png. Change the poses there.",
           "# Reel: first frame, number of frames side by side, and the ground between the feet, in pixels of the frame.",
           "# The middle is meant instead for Flip and Arc. Everybody faces right, about 300 pixels tall.",
           'const HERO_SHEET := "res://art/StoryHero.png"', 'const SOLDIER_SHEET := "res://art/StorySoldier.png"',
           "const HERO := {", *tables["hero"], "}", "# Where his scarf is tied in each frame, from the pivot.", "const HERO_KNOT := {", *knots, "}",
           "const SOLDIER := {", *tables["soldier"], "}",
           "# Close-ups that fill the screen, 1280 by 720, in pairs. Made by tools/story/faces.py.",
           'const FACE_SHEET := "res://art/StoryFace.png"', "const FACE := {",
           *(f'\t"{n}": [Rect2({i % 2 * 1284}, {i // 2 * 724}, 1280, 720), 1, Vector2(640, 360)],' for i, n in enumerate(FACES)), "}", ""]
    (ROOT / "story").mkdir(exist_ok=True)
    (ROOT / "story/fighters_art.gd").write_text("\n".join(out))


FACES = ["FaceCalm", "FaceScream", "EyeClosed", "EyeHalf", "EyeOpen", "EyeBurn"]

if __name__ == "__main__":
    main()
