#!/usr/bin/env python3
"""Paints the sets of the opening story: art/StorySet*.png, and where everything is in story/sets_art.gd.

Run from the project root with Python 3, numpy, scipy and Pillow: python3 tools/story/sets.py . [names of pictures]
All is drawn at 2 pixels per unit, so 1280 by 720 fills the screen. With names, only those pictures are made,
into a temporary folder, and the sheets and the table are left alone. Pieces of art/Temple.png, Worlds.png and the title are redrawn with smooth edges.
"""
import sys
import tempfile
from math import atan2, cos, pi, sin, radians
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from set_kit import (CLOTH, CYAN, DARKRED, GOLD, INK, IRON, LACQUER, STONE, WARM, WOOD, Pic, band, field, image, over,
                     ramp, remap, smooth)

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
NIGHT = ramp("04051c", "070a2c", "0b1240", "101d59", "173078", "2149a0", "3a74cf", "6fb4f2", "c6f2ff")
HELL = ramp("0a0210", "1b0518", "360a22", "5e0f2a", "931a2e", "cf3030", "f86038", "ffa458", "ffe6a6")
RED = ramp("e02a3c")[0]
art = lambda name: Image.open(ROOT / "art" / name)
memory = {}


def piece(sheet, box, scale, k=28, sig=.75):
    key = (sheet, box, scale, k, sig)
    if key not in memory:
        im = art(sheet).convert("RGBA")
        memory[key] = smooth(im.crop(box) if box else im, scale, k, sig)
    return memory[key]


def small(name, scale, box=None):
    """A piece of the title's art, which is smooth already."""
    im = art(name).convert("RGBA")
    im = im.crop(box) if box else im
    im = np.asarray(im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS), np.float32).copy()
    im[..., 3] /= 255
    return im


def tint(im, color, amount):
    im = im.copy()
    im[..., :3] = im[..., :3] * (1 - amount) + np.asarray(color, np.float32) * amount
    return im


def dim(im, color):
    im = im.copy()
    im[..., :3] *= np.asarray(color, np.float32)
    return im


def around(p, im, x, y, **kw):
    """Pasted on a picture whose sides meet."""
    for k in (-1, 0, 1):
        p.paste(im, x + k * p.w, y, **kw)


def sky(w, h, colors, top=0., low=1., seed=1, rough=.1, wrap=False):
    p = Pic(w, h)
    x, y = p.grid()
    n = field(w * 2, h * 2, 500, 50, seed, 4, wrap)
    p.rgb[:] = band(top + (low - top) * y / h + rough * (n - .5), colors)
    p.a[:] = 1
    return p


def stars(p, n, seed, low, color=(200, 230, 255)):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y, s = rng.random() * p.w, rng.random() ** 1.4 * low, rng.choice([.7, .7, 1, 1, 1.6])
        p.rect(x - s, y - s, x + s, y + s, np.array(color) * (.45 + .55 * rng.random()))
        if s > 1.5 and rng.random() < .5:
            p.line([(x - 5, y), (x + 5, y)], color, .8, .7)
            p.line([(x, y - 5), (x, y + 5)], color, .8, .7)


def mist(p, y, tall, color, strength, seed, wrap=False, levels=5):
    """A bank of mist with billowing, flat-toned edges."""
    X, Y = p.grid()
    n = field(p.w * 2, p.h * 2, 420, 110, seed, 5, wrap)
    m = np.clip(1 - np.abs(Y - y) / tall, 0, 1) * 1.1 + (n - .5) * 1.5 - .15
    q = np.ceil(np.clip(m, 0, 1) * levels) / levels * strength
    p.rgb = p.rgb * (1 - q[..., None]) + np.asarray(color) * q[..., None]


# --- Timber, metal and cloth ---

def round_shade(x0, x1, side=.3, low=.1, high=.8):
    """Light across something round: brightest at side, with a little light back at the far edge."""
    def v(x, y):
        t = (x - x0) / (x1 - x0)
        return low + (high - low) * np.clip(1 - np.abs(t - side) / .62, 0, 1) ** 1.4 + .14 * np.clip((t - .9) / .1, 0, 1)
    return v


def pillar(p, x, w, y0, y1, colors=LACQUER, side=.3, high=.8, rims=(CYAN, None), collar=True, base=True, rim_alpha=.75):
    a, b = x - w / 2, x + w / 2
    shade = round_shade(a, b, side, .08, high)
    p.rect(a, y0, b, y1, colors, shade, grain=.34, ink=2.5)
    rng = np.random.default_rng(int(x * 7 + w))
    for _ in range(int(w / 9)):  # Long cracks in the lacquer.
        cx, cy, long = a + w * (.15 + .7 * rng.random()), y0 + (y1 - y0) * rng.random() * .8, 30 + 90 * rng.random()
        p.line([(cx, cy), (cx + rng.normal() * 2, cy + long * .5), (cx + rng.normal() * 3, min(cy + long, y1))], colors[1], 1.2, .8)
    if rims[0] is not None:
        p.line([(a + 2, y0), (a + 2, y1)], rims[0], 2, rim_alpha)
    if rims[1] is not None:
        p.line([(b - 2, y0), (b - 2, y1)], rims[1], 2, rim_alpha)
    if collar:
        for y, tall in ((y0 + (y1 - y0) * .1, w * .32), (y1 - w * .75, w * .42)):
            metal(p, a - w * .03, y, b + w * .03, y + tall, side)
    if base:
        t = w * .34
        p.poly([(a - w * .12, y1 - t * .3), (b + w * .12, y1 - t * .3), (b + w * .2, y1 + t * .7), (a - w * .2, y1 + t * .7)],
               STONE, round_shade(a - w * .2, b + w * .2, side, .12, high * .8), wear=.3, ink=2.5)
        p.line([(a - w * .11, y1 - t * .3 + 1.5), (b + w * .11, y1 - t * .3 + 1.5)], STONE[5], 1.8, .7)


def metal(p, x0, y0, x1, y1, side=.3):
    """A gold band with an engraved wave and studs."""
    h = y1 - y0
    p.rect(x0, y0, x1, y1, GOLD, round_shade(x0, x1, side, .12, .95), wear=.18, ink=2)
    for y in (y0 + h * .16, y1 - h * .16):
        p.line([(x0, y), (x1, y)], GOLD[1], 1.5)
    n = max(2, round((x1 - x0) / (h * .62)))
    for i in range(n):
        cx, r = x0 + (x1 - x0) * (i + .5) / n, h * .2
        t = np.linspace(pi, 2 * pi, 12)
        for k in (1, .5):
            p.line(np.stack([cx + r * 1.5 * k * np.cos(t), y0 + h * .68 + r * 1.5 * k * np.sin(t)], 1), GOLD[1], 1.3)
    p.line([(x0, y0 + 1.5), (x1, y0 + 1.5)], GOLD[5], 1.2, .8)


def beam(p, x0, y0, x1, y1, colors=WOOD, light=.5, edge=CYAN, edge_alpha=.5, ink=2.5):
    """A squared timber lying along x, lighter on top and with a bevel below."""
    h = y1 - y0
    p.rect(x0, y0, x1, y1, colors, lambda x, y: light + .22 - .42 * (y - y0) / h, grain=.34, along="x", ink=ink)
    p.rect(x0, y1 - h * .14, x1, y1, colors, .12)
    p.line([(x0, y0 + 1.5), (x1, y0 + 1.5)], edge, 1.8, edge_alpha)


def hanging_lantern(p, x, y, s=1., power=1.):
    """A bronze temple lantern with lit paper. y is where its chain leaves the beam."""
    top = y + 62 * s
    for k in range(int(62 * s / 7)):
        p.disc(x, y + 4 + k * 7, 1.6 * s, 3.6, IRON[3 if k % 2 else 4])
    p.poly([(x - 9 * s, top), (x + 9 * s, top), (x + 40 * s, top + 24 * s), (x + 34 * s, top + 27 * s), (x - 34 * s, top + 27 * s), (x - 40 * s, top + 24 * s)],
           GOLD, lambda a, b: .75 - .4 * np.abs(a - x + 12 * s) / (40 * s) - .2 * (b - top) / (27 * s), ink=2)
    p.ball(x, top - 3 * s, 6 * s, GOLD)
    y0, y1 = top + 28 * s, top + 84 * s
    glow = lambda a, b: 1.02 - np.hypot((a - x) / (38 * s), (b - (y0 + y1) / 2) / (46 * s)) * .62
    p.poly([(x - 27 * s, y0), (x + 27 * s, y0), (x + 23 * s, y1), (x - 23 * s, y1)], ramp("8a2410", "d2571c", "ff9530", "ffc456", "ffe894", "fffbe0"), glow, ink=2)
    for t in (-1, -.34, .34, 1):
        p.line([(x + 27 * s * t, y0), (x + 23 * s * t, y1)], DARKRED[1], 2.6 * s)
    for t in (.33, .68):
        q = y0 + (y1 - y0) * t
        p.line([(x - 26 * s, q), (x + 26 * s, q)], DARKRED[2], 1.6 * s)
    p.poly([(x - 30 * s, y1), (x + 30 * s, y1), (x + 20 * s, y1 + 11 * s), (x - 20 * s, y1 + 11 * s)], GOLD, lambda a, b: .7 - .5 * np.abs(a - x + 8 * s) / (30 * s), ink=2)
    for k in (-1, 0, 1):  # The tassel.
        p.poly([(x + k * 3 * s - 2.5 * s, y1 + 12 * s), (x + k * 3 * s + 2.5 * s, y1 + 12 * s), (x + k * 5 * s + 2 * s, y1 + 38 * s), (x + k * 5 * s - 2 * s, y1 + 38 * s)], CLOTH[3 + (k == 0)])


def comma(cx, cy, r, turn):
    """One of the three commas of a mitsudomoe: a round head with a tail that thins along the rim."""
    u = np.linspace(0, 1, 40)
    a, thick = turn + u * 1.72, .33 * (1 - u) ** .8
    front = np.linspace(0, pi, 20)
    hx, hy = cx + cos(turn) * .64 * r, cy + sin(turn) * .64 * r
    cap = [(hx + cos(turn - f) * .33 * r, hy + sin(turn - f) * .33 * r) for f in front]
    inner = [(cx + cos(b) * (.97 - 2 * k) * r, cy + sin(b) * (.97 - 2 * k) * r) for b, k in zip(a, thick)]
    outer = [(cx + cos(b) * .97 * r, cy + sin(b) * .97 * r) for b in a]
    return cap + inner + outer[::-1]


def tomoe(p, x, y, r, flip=False):
    p.disc(x, y, r + 5, r + 5, INK)
    p.disc(x, y, r + 2, r + 2, GOLD, lambda a, b: .9 - .6 * ((a - x + r) + (b - y + r)) / (4 * r), wear=.15)
    p.disc(x, y, r * .87, r * .87, DARKRED[1])
    for k in range(3):
        q = comma(x, y, r * .84, k * 2 * pi / 3 - 1.2)
        q = [(2 * x - a, b) for a, b in q] if flip else q
        p.poly(q, GOLD, lambda a, b: .95 - .62 * ((a - x + r) + (b - y + r)) / (4 * r), wear=.15)


def flower(p, x, y, r, colors=GOLD, back=None, wide=1.):
    """The Oni King's crest: a five-petalled flower in a ring. wide squashes it for folds."""
    shade = lambda a, b: .85 - .35 * (b - y + r) / (2 * r)
    p.disc(x, y, r * wide, r, colors, shade)
    p.disc(x, y, r * .86 * wide, r * .86, CLOTH if back is None else back, .5 if back is None else .3)
    for k in range(5):
        a = k * 2 * pi / 5 - pi / 2
        pts = []
        for u in np.linspace(-1, 1, 19):  # A petal with a notch.
            d = .74 - .1 * np.exp(-(u / .16) ** 2) - .32 * abs(u) ** 3.2
            pts.append((x + cos(a + u * .58) * r * d * wide, y + sin(a + u * .58) * r * d))
        pts.append((x + cos(a) * r * .1 * wide, y + sin(a) * r * .1))
        p.poly(pts, colors, shade)
        p.line([(x + cos(a) * r * .18 * wide, y + sin(a) * r * .18), (x + cos(a) * r * .46 * wide, y + sin(a) * r * .46)], CLOTH[2], 1.6)
    p.disc(x, y, r * .15 * wide, r * .15, CLOTH[1])


def banner(p, x, y0, w, y1, seed, lit=1., torn=True):
    """A long cloth that hangs from a gold rod, with folds, a crest and a frayed end."""
    rng = np.random.default_rng(seed)
    n = 22
    end = [y1 + rng.normal() * 8 - (34 * rng.random() if k % 2 else 0) for k in range(n + 1)] if torn else [y1] * (n + 1)
    wave = lambda y: 5 * np.sin(y / 70 + seed)
    pts = [(x - w / 2 + wave(y), y) for y in np.linspace(y0, y1, 20)]
    pts += [(x - w / 2 + w * k / n + wave(y1), end[k]) for k in range(1, n)]
    pts += [(x + w / 2 + wave(y), y) for y in np.linspace(y1, y0, 20)]
    def fold(a, b):
        t = (a - x - wave(b)) / w
        return (.5 + .2 * np.sin(t * 15 + seed + np.sin(b / 90 + seed) * .9) + .1 * np.sin(t * 31 + seed * 2 + b / 120) - .22 * (b - y0) / (y1 - y0)) * lit
    p.poly(pts, CLOTH, fold, wear=.1, ink=2.5)
    for side in (-1, 1):  # Gold hem.
        for k, c in ((.45, GOLD[1]), (.435, GOLD[3])):
            p.line([(x + side * w * k + wave(y), y) for y in np.linspace(y0 + 6, y1 - 46, 20)], c * lit, 2.4 if c is GOLD[1] * 1 else 2)
    flower(p, x + wave(y0 + (y1 - y0) * .36), y0 + (y1 - y0) * .36, w * .33, GOLD * min(1, .45 + .55 * lit), CLOTH * .6 * lit)
    beam(p, x - w / 2 - 14, y0 - 9, x + w / 2 + 14, y0 + 3, GOLD, .5 * lit, GOLD[5], .7 * lit)
    for side in (-1, 1):
        p.ball(x + side * (w / 2 + 16), y0 - 3, 7, GOLD * lit)
        cx = x + side * (w / 2 + 4)
        p.line([(cx, y0), (cx + 2, y0 + 60)], GOLD[2] * lit, 2.5)
        p.poly([(cx - 5, y0 + 58), (cx + 9, y0 + 58), (cx + 12, y0 + 104), (cx - 8, y0 + 104)], CLOTH, lambda a, b: (.75 - .35 * ((a - cx) % 5) / 5) * lit, ink=1.5)


def boards(p, y0, y1, colors, horizon, cx, wide, seed, light=.5, wrap=False, across=False):
    """A plank floor seen in perspective. across lays the planks along x."""
    X, Y = p.grid()
    m = (Y >= y0) & (Y < y1)
    z = 200 / np.maximum(Y - horizon, 4)
    rng = np.random.default_rng(seed)
    depth = (Y - y0) / (y1 - y0)
    if across:
        row = np.floor(z * 1000 / wide)
        part = z * 1000 / wide - row
        shift = rng.random(4096)[(row.astype(int)) % 4096]
        joint = np.floor(X / p.w * 2 + shift * 1 if wrap else X / 900 + shift)
        part_x = (X / p.w * 2 + shift if wrap else X / 900 + shift) - joint
        tone = rng.random(4099)[((row * 37 + (joint % 2 if wrap else joint) * 101).astype(int)) % 4099]
        gap = (part < .1) | (np.minimum(part_x, 1 - part_x) < .0022)
        high = (part > .86)
        n = field(p.w * 2, p.h * 2, 900, 8, seed, 3, wrap)
    else:
        u = (X - cx) * z / wide + 2000.5
        row = np.floor(u)
        part = u - row
        joint = np.floor(z * 1.1 + rng.random(4096)[(row.astype(int)) % 4096] * 3)
        tone = rng.random(4099)[((row * 37 + joint * 101).astype(int)) % 4099]
        edge = .035 + .02 * z
        gap = (part < edge)
        high = (part > 1 - edge * .8)
        # Grain that follows the planks towards the vanishing point.
        g = np.random.default_rng(seed + 1).random((64, 4096)).astype(np.float32)
        g = nd.gaussian_filter(g, (2.2, .7)) * 3.2 - 1.1
        n = nd.map_coordinates(g, [(z * 14) % 63, (u * 14) % 4095], order=1, mode="wrap")
    v = light * (.55 + .45 * depth) + .2 * (tone - .5) + .26 * (n - .5)
    c = band(np.clip(v, 0, .999), colors)
    c = np.where(gap[..., None], INK, np.where(high[..., None], c * .6 + colors[-2] * .4, c))
    p.rgb[m], p.a[m] = c[m], 1


def reflect(p, y0, y1, amount, squash=1., seed=9, wrap=False, keep=None):
    """The picture above y0 shines back from the floor below it, broken up along the planks."""
    S = 2
    a, b = int(y0 * S), int(y1 * S)
    rows = np.arange(b - a)
    src = np.clip(a - 1 - (rows / squash).astype(int), 0, a - 1)
    up = (p.rgb if keep is None else keep)[src]
    n = field(p.w * S, b - a, 700, 12, seed, 3, wrap)
    ripple = ((n - .5) * 40 * (rows[:, None] / (b - a) + .15)).astype(int)
    xs = (np.arange(p.w * S)[None] + ripple) % (p.w * S)
    up = up[rows[:, None], xs]
    fade = np.clip(1 - rows[:, None] / (b - a), .25, 1)
    shine = np.ceil(np.clip(fade * (.55 + .9 * (n - .5)), 0, 1) * 6) / 6 * amount
    p.rgb[a:b] = np.clip(p.rgb[a:b] + up * shine[..., None], 0, 255)


# --- The temple at night ---

def temple(box, scale, k=28):
    return piece("Temple.png", box, scale, k)


# Outlines of the big pagoda and the three small ones in art/Temple.png, in half pixels from (318, 20).
TOWERS = (
    ((343, 35), (350, 90), (378, 108), (417, 135), (408, 150), (395, 152), (400, 180), (440, 190), (432, 205), (416, 207), (420, 230), (455, 242),
     (440, 256), (432, 340), (246, 340), (243, 256), (224, 247), (250, 228), (270, 220), (272, 207), (242, 198), (262, 180), (288, 174), (290, 152),
     (262, 140), (300, 120), (318, 100), (335, 90)),
    ((55, 193), (60, 226), (94, 245), (88, 264), (106, 278), (92, 340), (14, 340), (3, 280), (25, 262), (16, 243), (48, 228)),
    ((173, 196), (178, 226), (206, 240), (196, 258), (214, 275), (206, 340), (142, 340), (132, 275), (150, 258), (143, 240), (168, 226)),
    ((509, 188), (514, 220), (547, 238), (532, 255), (554, 270), (542, 340), (472, 340), (466, 268), (488, 255), (478, 240), (504, 220)))


def tower(i, scale):
    """A pagoda of the temple without the sky around it."""
    key = ("tower", i, scale)
    if key not in memory:
        im = np.asarray(art("Temple.png").convert("RGBA").crop((318, 20, 700, 190))).copy()
        q = np.array(TOWERS[i], float) / 2
        mask = Image.new("L", (im.shape[1], im.shape[0]))
        ImageDraw.Draw(mask).polygon([tuple(v) for v in q], fill=1)
        mask = np.asarray(mask) > 0
        c = im.astype(int)
        blue = (c[..., 2] > 92) & (c[..., 0] < 50) & mask
        outside = nd.binary_propagation(nd.binary_dilation(~mask), mask=blue | ~mask)
        mask &= ~outside
        names, n = nd.label(mask)
        mask = names == np.bincount(names[names > 0]).argmax()
        mask = nd.binary_fill_holes(mask)
        im[..., 3] = mask * 255
        x0, x1, y0 = int(q[:, 0].min()), int(q[:, 0].max()) + 1, int(q[:, 1].min())
        memory[key] = smooth(Image.fromarray(im[y0:, x0:x1]), scale, 20)
    return memory[key]


def woods(scale):
    """The strip of treetops, without the moonlit cloud that shows through it."""
    key = ("woods", scale)
    if key not in memory:
        im = np.asarray(art("Temple.png").convert("RGBA").crop(TREES)).copy()
        holes = nd.binary_fill_holes(im[..., 3] > 0) & (im[..., 3] == 0)
        bright = holes | nd.binary_dilation((im[..., 1] > 75) & (im[..., 3] > 0), iterations=2)
        idx = nd.distance_transform_edt(bright, return_indices=True)[1]
        im[bright] = im[idx[0][bright], idx[1][bright]]
        memory[key] = smooth(Image.fromarray(im), scale)
    return memory[key]


def city(scale, width=1352, tall=480):
    """The town of the title, fading into the sky in flat steps."""
    im = small("TitleCity.png", scale, (0, 60, round(width / scale), 60 + round(tall / scale)))
    n = field(im.shape[1], im.shape[0], 260, 40, 8, 4)
    y = np.arange(im.shape[0])[:, None] / (190 * scale)
    im[..., 3] *= np.clip(np.floor((y + (n - .5) * .7) * 5) / 5, 0, 1)
    return im


TREES, MAPLE = (0, 945, 1020, 1154), (760, 408, 1100, 634)
TORII, BELL, LAMP, FOX, GATE = (234, 714, 516, 938), (0, 714, 232, 941), (148, 1157, 270, 1346), (0, 1157, 146, 1355), (0, 408, 369, 712)


def corridor_far():
    W = 2560
    p = sky(W, 720, NIGHT[:6], .02, 1.15, 4, .16, True)
    stars(p, 150, 8, 330)
    X, Y = p.grid()
    moon = small("TitleMoon.png", .36)
    p.light(np.clip(1 - np.hypot(X - 1500, Y - 200) / 560, 0, 1) ** 1.3, NIGHT[6] * .8, levels=7, size=200, rough=.1)
    p.paste(moon, 1500 - moon.shape[1] / 2, 200 - moon.shape[0] / 2)
    for box, x, y, s in (((0, 0, 730, 116), 1290, 250, .62), ((0, 120, 820, 264), 250, 130, .6), ((0, 380, 572, 472), 2080, 90, .7), ((0, 268, 674, 376), 1660, 150, .5), ((0, 476, 312, 544), 860, 220, .8)):
        around(p, small("TitleClouds.png", s, box), x, y)
    around(p, dim(tower(0, 2.1), (.72, .74, .85)), 640, 150)
    around(p, dim(tower(1, 1.7), (.7, .75, .85)), 480, 330)
    around(p, dim(tower(3, 1.9), (.7, .75, .85)), 950, 320)
    around(p, dim(tower(0, 1.35), (.7, .75, .9)), 2120, 250)
    around(p, dim(tower(2, 1.3), (.7, .75, .9)), 2350, 350)
    mist(p, 470, 120, NIGHT[5], .6, 21, True)
    around(p, tint(woods(W / 1020 / 2), NIGHT[4], .25), 0, 372)
    around(p, tint(woods(W / 1020 / 2), NIGHT[4], .25), 1280, 372)
    mist(p, 540, 90, NIGHT[6], .5, 22, True)
    wide = woods(W / 1020)
    around(p, dim(wide, (.75, .8, 1)), 700, 430)
    around(p, temple(TORII, 1.1), 1180, 330)
    around(p, temple(MAPLE, 1.35), 90, 262)
    around(p, temple(MAPLE, 1.1)[:, ::-1], 1830, 312)
    for x in (30, 1080, 1540, 2380):
        around(p, temple(LAMP, .95), x, 385)
        p.light(np.clip(1 - np.hypot(X - x - 58, Y - 440) / 130, 0, 1), np.array([72, 37, 12]), levels=5, size=40)
    around(p, temple(BELL, 1.25), 740, 290)
    mist(p, 575, 70, NIGHT[6], .55, 23, True)
    return p.done()


def corridor_mid():
    W = 1280
    p = Pic(W, 720)
    X, Y = p.grid()
    # The railing, then the floor, then what stands on it. The sides of the picture meet.
    for y0, y1, c in ((452, 468, LACQUER), (494, 504, LACQUER), (532, 546, LACQUER)):
        beam(p, -4, y0, W + 4, y1, c, .55, CYAN, .7)
    for k in range(33):
        x = k * 40 - 1
        p.rect(x - 4, 468, x + 4, 532, LACQUER, round_shade(x - 4, x + 4, .3, .1, .6), ink=1.5)
        if k % 2 == 0:
            p.poly([(x, 482), (x + 17, 499), (x, 516), (x - 17, 499)], GOLD, lambda a, b, x=x: .7 - .4 * (b - 482) / 34, ink=1.5)
            p.disc(x, 499, 5, 5, LACQUER[2])
    boards(p, 546, 720, ramp("0b0824", "140f36", "20184a", "2f2460", "43357c", "6252a0"), 470, 640, 110, 5, .5, True, True)
    # Moonlight through the openings falls across the boards, slanted.
    for k in range(-1, 5):
        x = k * 320 + 60
        mask = np.zeros_like(X)
        s = p.spot([(x, 552), (x + 205, 552), (x + 330, 720), (x + 70, 720)])
        if s is None:
            continue
        box, m, _, _ = s
        mask[box] = m
        n = field(W * 2, 1440, 700, 10, 77, 3, True)
        p.light(mask * (.62 + .5 * (n - .5)) * np.clip(1.25 - (Y - 546) / 220, .3, 1), NIGHT[6] * .72, levels=5, rough=.05, wrap=True)
    for x in (0, 640, 1280):
        p.light(np.clip(1 - np.hypot((X - x) / 190, (Y - 628) / 56), 0, 1), np.array([120, 58, 10]), levels=5, rough=.25, size=60, seed=71)
    p.rgb *= (1 - .5 * np.round(np.clip((Y - 560) / 190, 0, 1) * 5) / 5 * (Y > 546))[..., None]
    beam(p, -4, 543, W + 4, 556, WOOD, .6, CYAN, .8)
    # Overhead: the ceiling beams, and a lattice over each opening.
    p.rect(0, 0, W, 64, WOOD, lambda x, y: .1 + .22 * y / 64, grain=.3, along="x")
    for k in range(17):
        x = k * 80
        p.poly([(x - 15, 0), (x + 15, 0), (x + 11, 40), (x - 11, 40)], WOOD, round_shade(x - 15, x + 15, .3, .1, .6), grain=.25, ink=2)
    beam(p, -4, 38, W + 4, 82, LACQUER, .46, CYAN, .35)
    for k in range(65):
        x = k * 20
        p.line([(x, 82), (x, 128)], WOOD[1], 4)
        p.line([(x - 1, 82), (x - 1, 128)], WOOD[4], 1.3)
    for y in (97, 113):
        p.line([(0, y), (W, y)], WOOD[1], 4)
        p.line([(0, y - 1), (W, y - 1)], WOOD[4], 1.3)
    beam(p, -4, 126, W + 4, 146, LACQUER, .5, CYAN, .6)
    for k in range(4):
        x = k * 320 + 160
        for side in (-1, 1):  # Carved brackets that spread under the beam.
            p.poly([(x + side * 24, 146), (x + side * 112, 146), (x + side * 104, 160), (x + side * 78, 164), (x + side * 66, 180), (x + side * 46, 184), (x + side * 38, 204), (x + side * 24, 210)],
                   LACQUER, lambda a, b: .62 - .5 * (b - 146) / 64, grain=.15, along="x", ink=2.5)
            t = np.linspace(0, 4.6, 26)
            p.line(np.stack([x + side * (52 + (3 + t * 2.4) * np.cos(t)), 164 + (3 + t * 2.4) * np.sin(t) * .7], 1), GOLD[3], 2)
            p.line([(x + side * 26, 148), (x + side * 110, 148)], CYAN, 1.4, .6)
        pillar(p, x, 58, 82, 562, LACQUER, .28, .74, (CYAN, CYAN), rim_alpha=.85)
        p.rect(x - 40, 64, x + 40, 90, GOLD, lambda a, b: .8 - .5 * (b - 64) / 26, wear=.15, ink=2)
        p.ball(x, 77, 8, GOLD)
    for k, x in enumerate((0, 640)):
        for d in (0, W):
            hanging_lantern(p, x + d, 146, 1.05)
    return p.done()


def corridor_near():
    W = 2560
    p = Pic(W, 720)
    deep = ramp("030310", "05051a", "080824", "0c0c30", "131440")
    for x, w in ((430, 150), (1730, 190)):
        p.rect(x - w / 2, 0, x + w / 2, 720, deep, round_shade(x - w / 2, x + w / 2, .5, .05, .75), grain=.3)
        for side in (-1, 1):
            p.line([(x + side * (w / 2 - 3), 0), (x + side * (w / 2 - 3), 720)], NIGHT[6], 4, .55)
        p.rect(x - w / 2 - 6, 560, x + w / 2 + 6, 600, deep, round_shade(x - w / 2, x + w / 2, .5, .3, 1))
    # A drape that is tied back, and a tassel.
    for x, way in ((520, 1), (1620, -1)):
        pts = [(x, 0)] + [(x + way * (250 * (1 - u) ** 2.2 + 12), 330 * u) for u in np.linspace(0, 1, 24)]
        pts += [(x + way * (12 + 46 * u), 330 + 190 * u) for u in np.linspace(0, 1, 8)] + [(x - way * 4, 520), (x - way * 2, 330)]
        p.poly(pts, ramp("0a0210", "14041a", "230724", "340a2c", "4c0f34"), lambda a, b: .5 + .32 * np.sin((a - x) / 15 + b / 80) - .1, ink=2)
        beam(p, min(x - way * 8, x + way * 34), 322, max(x - way * 8, x + way * 34), 340, GOLD * .45, .6, GOLD[3] * .6, .6)
    return p.done()


# --- The great door ---

def leaf(broken=False, right=False):
    """A leaf of the door, 300 by 490, with half of the crest on its inner edge."""
    w, h = 300, 490
    p = Pic(w, h)
    for k in range(5):  # Planks.
        a, b = k * 60, k * 60 + 60
        p.rect(a, 0, b, h, LACQUER, lambda x, y, a=a: .42 + .2 * np.sin((x - a) / 60 * pi) - .22 * y / h + .05 * (k % 2), grain=.34, wear=.16)
        p.line([(a + 1, 0), (a + 1, h)], LACQUER[0], 3)
        p.line([(a + 3.4, 0), (a + 3.4, h)], LACQUER[5], 1.3, .7)
    for y in (26, 128, 330, 432):  # Iron bands with gold studs.
        p.rect(0, y, w, y + 36, IRON, lambda a, b, y=y: .66 - .5 * (b - y) / 36, wear=.3, ink=2.5)
        p.line([(0, y + 2), (w, y + 2)], IRON[5], 1.5, .8)
        for k in range(5):
            p.ball(30 + k * 60, y + 18, 10.5, GOLD, 2)
    for y0, y1 in ((0, 8), (h - 8, h)):
        p.rect(0, y0, w, y1, IRON, .5, ink=2)
    for cx, sx, cy, sy in ((0, 1, 0, 1), (0, 1, h, -1)):  # Gold corners with a cloud-shaped edge.
        pts = [(cx, cy), (cx + sx * 92, cy), (cx + sx * 84, cy + sy * 14), (cx + sx * 62, cy + sy * 18), (cx + sx * 56, cy + sy * 36), (cx + sx * 36, cy + sy * 40), (cx + sx * 34, cy + sy * 60), (cx + sx * 16, cy + sy * 66), (cx + sx * 12, cy + sy * 92), (cx, cy + sy * 98)]
        p.poly(pts, GOLD, lambda a, b: .84 - .5 * (np.abs(a - cx) + np.abs(b - cy)) / 130, wear=.2, ink=2.5)
        p.ball(cx + sx * 20, cy + sy * 22, 6.5, GOLD)
    p.rect(w - 11, 0, w, h, IRON, lambda a, b: .3 + .05 * (a - w + 11), wear=.2, ink=2)
    tomoe(p, w, 247, 92, right)
    p.disc(w - 38, 382, 10, 10, INK)  # The ring to pull it by.
    t = np.linspace(0, 2 * pi, 40)
    for c, s in ((INK, 11), (IRON[3], 7), (IRON[5], 2)):
        p.line(np.stack([w - 40 + 20 * np.cos(t), 404 + 24 * np.sin(t)], 1), c, s)
    p.ball(w - 40, 382, 9, GOLD)
    if broken:
        X, Y = p.grid()
        rng = np.random.default_rng(12)
        # A hole where the kick landed, with long splinters along the grain, and cracks that run from it.
        d = np.hypot((X - 262) / 78, (Y - 262) / 128)
        teeth = field(w * 2, 2, 9, 2, 31, 2)[0][None, :] * .9 + field(w * 2, 2, 30, 2, 33, 2)[0][None, :] * .5
        hole = d + (teeth - .7) * .8 < .78
        near = (d + (teeth - .7) * .8 < .9) & ~hole
        p.rgb[near] = np.where((field(w * 2, h * 2, 4, 120, 5, 2)[near] > .5)[:, None], WARM[5], WARM[4])
        rim_ = (d + (teeth - .7) * .8 < .81) & ~hole
        p.rgb[rim_] = WARM[6]
        for a0 in (-2.5, -1.9, 2.1, 2.6, 3.1, 1.6, -1.45):
            x, y = 262 + cos(a0) * 62, 262 + sin(a0) * 110
            pts = [(x, y)]
            for _ in range(7):
                x += cos(a0) * 16 + rng.normal() * 9
                y += sin(a0) * 30 + rng.normal() * 9
                pts.append((x, y))
            p.line(pts, INK, 4.5)
            p.line([(x + 1.5, y) for x, y in pts], WARM[5], 1.3, .9, True)
        for x0, y0, x1, y1 in ((60, 0, 75, 118), (118, 380, 130, 490), (0, 250, 22, 400)):
            m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
            m &= np.abs(X - (x0 + x1) / 2) < (x1 - x0) / 2 * (1 - (np.abs(Y - (y0 if y0 == 0 else y1)) / (y1 - y0)))
            hole |= m
        p.a[hole] = 0
    p.rim(CYAN, 1, 0, 2, .5)
    return p.done()[:, ::-1] if right else p.done()


OPEN = (340, 110, 940, 600)  # The opening in DoorFrame.


def door_frame():
    p = Pic(1280, 720, INK)
    x0, y0, x1, y1 = OPEN
    hall = ramp("05030f", "0a0718", "120c26", "1c1338", "2a1d4a")
    for k in range(8):  # Dark panels of the wall.
        a = k * 160
        p.rect(a, 0, a + 160, 600, hall, lambda x, y, a=a: .22 + .3 * y / 600 - .1 * np.abs((x - a) / 80 - 1), grain=.3, wear=.2)
        for m, c in ((16, 0), (20, 3)):
            p.line([(a + m, 150 + m), (a + 160 - m, 150 + m), (a + 160 - m, 575 - m), (a + m, 575 - m), (a + m, 150 + m)], hall[c], 2.5)
    boards(p, 600, 720, hall, 430, 640, 60, 3, .6)
    for x in (70, 232, 1048, 1210):
        pillar(p, x, 78, 0, 604, DARKRED, .5, .52, (None, None))
    side = lambda x: .62 if x < 640 else .3
    for x in (x0 - 34, x1 + 34):
        pillar(p, x, 68, 60, 610, LACQUER, .9 if x < 640 else .1, .62, (None, CYAN) if x < 640 else (CYAN, None), rim_alpha=1)
    beam(p, x0 - 130, y0 - 72, x1 + 130, y0 - 6, LACQUER, .34, GOLD[3], .5)
    beam(p, x0 - 4, y0 - 12, x1 + 4, y0, IRON, .5, IRON[4], .6)
    p.line([(x0, y0 - 1), (x1, y0 - 1)], CYAN, 3)
    for k in range(9):
        p.ball(x0 - 96 + k * 99, y0 - 40, 13, GOLD * .85)
    for side, x in ((-1, x0 - 130), (1, x1 + 130)):
        p.poly([(x, y0 - 78), (x - side * 74, y0 - 78), (x - side * 56, y0 - 39), (x - side * 74, y0 - 2), (x, y0 - 2)], GOLD * .8, lambda a, b: .75 - .4 * (b - 32) / 76, wear=.2, ink=2.5)
    # Ceiling, with brackets that step out to it.
    p.rect(0, 0, 1280, 24, hall, .15, grain=.2, along="x")
    for k in range(9):
        x = 640 + (k - 4) * 99
        for j, (w, y) in enumerate(((26, 30), (42, 20), (62, 9))):
            p.rect(x - w, y - 7, x + w, y + 4, DARKRED, .5 - .08 * j, ink=2)
    # A rope with paper streamers, as over every holy door.
    t = np.linspace(0, 1, 60)
    rope = np.stack([x0 + 20 + (x1 - x0 - 40) * t, y0 + 4 + 46 * 4 * t * (1 - t)], 1)
    for c, w in ((INK, 20), (GOLD[1] * .7, 15), (GOLD[2] * .8, 9)):
        p.line(rope, c, w)
    for i in range(1, 59, 2):
        x, y = rope[i]
        p.line([(x - 5, y + 7), (x + 5, y - 7)], GOLD[0], 2)
    for t0 in (.2, .4, .6, .8):
        x, y = rope[int(t0 * 59)]
        pts = [(0, 0), (12, 4), (4, 20), (16, 24), (6, 44), (20, 48), (4, 76), (-6, 72), (4, 52), (-8, 48), (0, 28), (-10, 24)]
        p.poly([(x + a, y + 4 + b) for a, b in pts], ramp("2c3a78", "5a78bc", "8fb4e4", "c8e4fa"), lambda a, b: .8 - .5 * (b - y) / 76, ink=2)
    # Light from outside on the floor next to the sill.
    X, Y = p.grid()
    inside = (X > x0) & (X < x1) & (Y > y0) & (Y < y1) & (p.rgb.sum(2) >= 0)
    keep = np.zeros_like(inside)
    hit = Pic(1280, 720)
    for c, w in ((INK, 20),):
        hit.line(rope, c, w)
    for t0 in (.2, .4, .6, .8):
        x, y = rope[int(t0 * 59)]
        pts = [(0, 0), (12, 4), (4, 20), (16, 24), (6, 44), (20, 48), (4, 76), (-6, 72), (4, 52), (-8, 48), (0, 28), (-10, 24)]
        hit.poly([(x + a, y + 4 + b) for a, b in pts], INK, ink=2)
    p.a[inside & (hit.a == 0)] = 0
    return p.done()


def door_light():
    """Moonlight on the floor in front of the open door, to lay over DoorFrame from y=600."""
    p = Pic(1280, 120)
    x0, _, x1, _ = OPEN
    s = p.spot([(x0, 0), (x1, 0), (x1 + 210, 120), (x0 - 210, 120)])
    box, m, x, y = s
    n = field(m.shape[1], m.shape[0], 500, 9, 4, 3)
    v = np.ceil(np.clip(1 - y / 190 + .5 * (n - .5), 0, 1) * 6) / 6
    p.rgb[box][m] = (NIGHT[6] * .5 + NIGHT[7] * .5)
    p.a[box] = m * v * .8
    u = (p.grid()[0] - 640) * 200 / (p.grid()[1] + 170) / 60
    p.a[np.abs(u - np.round(u)) < .03] *= .35
    return p.done()


def door_view():
    p = sky(1280, 720, NIGHT[:7], .05, .95, 14, .16)
    stars(p, 110, 3, 300)
    X, Y = p.grid()
    p.light(np.clip(1 - np.hypot(X - 640, Y - 330) / 640, 0, 1) ** 1.2, NIGHT[6] * .9, levels=8, size=220)
    moon = small("TitleMoon.png", .44)
    p.paste(moon, 640 - moon.shape[1] / 2, 345 - moon.shape[0] / 2)
    for box, x, y, s in (((0, 0, 730, 116), 130, 190, .7), ((0, 120, 820, 264), 640, 350, .6), ((0, 380, 572, 472), 820, 150, .7), ((0, 268, 674, 376), 260, 395, .55)):
        p.paste(small("TitleClouds.png", s, box), x, y)
    trees = woods(1.5)
    p.paste(tint(trees, NIGHT[5], .3), -100, 400)
    mist(p, 530, 120, NIGHT[7], .7, 41)
    p.paste(temple(MAPLE, 1.25), 130, 330)
    p.paste(temple(MAPLE, 1.25)[:, ::-1], 745, 330)
    # Stone steps and a path that leads to the gate.
    path = lambda a, b: .75 - .35 * np.abs(a - 640) / 400
    p.rect(0, 585, 1280, 720, NIGHT, lambda a, b: .38 - .1 * np.abs(a - 640) / 640, wear=.25)
    p.poly([(560, 585), (720, 585), (980, 720), (300, 720)], STONE, path, wear=.25, ink=2)
    for y in (592, 602, 617, 640, 676):
        h = (y - 585) * 1.93
        p.line([(560 - h, y), (720 + h, y)], STONE[0], 2.5)
        p.line([(560 - h, y + 2.5), (720 + h, y + 2.5)], STONE[5], 1.3, .8)
    torii = temple(TORII, 1.5)
    p.paste(torii, 640 - torii.shape[1] / 2, 262)
    for x in (388, 776):
        p.paste(temple(LAMP, 1.0), x, 412)
        p.light(np.clip(1 - np.hypot(X - x - 61, Y - 472) / 130, 0, 1), np.array([110, 60, 20]), levels=5, size=40)
    mist(p, 585, 60, NIGHT[7], .75, 43)
    return p.done()


def door_side():
    """The end wall of the corridor, turned to the left and seen slantwise."""
    flat = Pic(900, 600)
    for k in range(6):
        flat.rect(k * 150, 0, k * 150 + 150, 600, WOOD, lambda x, y: .3 + .2 * y / 600, grain=.3, wear=.2, ink=2)
    flat.paste(door_pair(), 150, 110)
    for x in (116, 784):
        pillar(flat, x, 72, 0, 600, LACQUER, .3, .8, (CYAN, None), rim_alpha=.9)
    beam(flat, 0, 46, 900, 112, LACQUER, .5, CYAN, .7)
    for k in range(9):
        flat.ball(50 + k * 100, 80, 14, GOLD)
    beam(flat, 0, 0, 900, 36, WOOD, .4, CYAN, .4)
    src = flat.done()
    src[..., 3] = 1
    # Where its corners go: far edge on the left.
    quad = [(70, 128), (620, -60), (620, 712), (70, 562)]
    w, h, S = 900, 720, 2
    A, B = [], []
    for (X, Y), (u, v) in zip(quad, [(0, 0), (900, 0), (900, 600), (0, 600)]):
        A += [[X, Y, 1, 0, 0, 0, -u * X, -u * Y], [0, 0, 0, X, Y, 1, -v * X, -v * Y]]
        B += [u, v]
    c = np.linalg.solve(np.array(A, float), np.array(B, float))
    p = Pic(w, h)
    x, y = p.grid()
    d = c[6] * x + c[7] * y + 1
    u, v = (c[0] * x + c[1] * y + c[2]) / d, (c[3] * x + c[4] * y + c[5]) / d
    inside = (u >= 0) & (u < 900) & (v >= 0) & (v < 600)
    rgb = np.stack([nd.map_coordinates(src[..., k], [np.clip(v - .5, 0, 599), np.clip(u - .5, 0, 899)], order=1) for k in range(3)], 2)
    p.rect(618, 0, 900, 720, WOOD, lambda a, b: .24 - .2 * (a - 620) / 280, grain=.25)  # The wall towards us.
    p.rgb[inside], p.a[inside] = rgb[inside], 1
    # Light from the moon fades towards us.
    p.rgb *= (1 - .45 * np.round(np.clip((x - 100) / 560, 0, 1) * 6) / 6)[..., None]
    p.line([(620, 0), (620, 720)], INK, 5)
    p.line([(70, 128), (70, 562)], INK, 4)
    p.line([(70, 562), (620, 712)], INK, 5)
    return p.done()


def door_pair():
    return np.concatenate([leaf(), leaf(right=True)], 1)


# --- The throne hall ---

BOWLS, FLAME_Y = (400, 1040, 1480, 2290), 475  # Where the fires burn.
WINDOW = (1830, 236, 158)  # Middle and radius of the round window.


def eclipse(r, colors):
    """The dark sun of Eclipse Shrine in other colours, with its disc r wide. Returns the picture and its middle."""
    s = r / 82
    im = piece("Worlds.png", (839, 474, 1669, 938), s, 22)
    return remap(im, colors, 1.25, -.04), ((1261 - 839) * s, (603 - 474) * s)


def hall(p, night=False):
    W = p.w
    X, Y = p.grid()
    wx, wy, wr = WINDOW
    wall = ramp("07030f", "0e0618", "190a22", "280f2c", "3c1736", "562241")
    p.rect(0, 0, W, 530, wall, .3)
    for k in range(16):  # Coffered panels between the far posts.
        a = k * 160
        p.rect(a, 60, a + 160, 530, wall, lambda x, y, a=a: .32 + .25 * np.sin((x - a) / 160 * pi) + .12 * y / 530, grain=.22, wear=.22)
        for y0, y1 in ((120, 290), (306, 505)):
            p.line([(a + 24, y1), (a + 24, y0), (a + 136, y0)], wall[0], 4)
            p.line([(a + 136, y0), (a + 136, y1), (a + 24, y1)], wall[5], 2, .7)
    # The window.
    t = np.linspace(0, 2 * pi, 90)
    sun, (ex, ey) = eclipse(78, HELL)
    box = Pic(2 * wr, 2 * wr)
    box.a[:] = 1
    box.paste(sun, wr - ex, wr - 14 - ey)
    if night:
        box.paste(sky(2 * wr, 2 * wr, NIGHT[:5], .2, 1, 6, .3).done(), 0, 0)
        stars(box, 30, 9, 260)
    gx, gy = box.grid()
    box.a[np.hypot(gx - wr, gy - wr) > wr] = 0
    p.disc(wx, wy, wr + 34, wr + 34, INK)
    p.disc(wx, wy, wr + 31, wr + 31, LACQUER, lambda a, b: .62 - .5 * (b - wy + wr) / (2 * wr), grain=.2)
    p.disc(wx, wy, wr + 15, wr + 15, GOLD, lambda a, b: .9 - .7 * (b - wy + wr) / (2 * wr), wear=.2)
    p.disc(wx, wy, wr + 7, wr + 7, INK)
    p.paste(box.done(), wx - wr, wy - wr)
    for k in range(12):
        a = k * pi / 6 + pi / 12
        p.ball(wx + cos(a) * (wr + 23), wy + sin(a) * (wr + 23), 5, GOLD)
    for off in (-.62, .62):  # Bars, kept off the sun.
        q = wr * (1 - off * off) ** .5
        for c, w, d in ((INK, 9, 0), (LACQUER[2], 5, 0), (HELL[6], 1.5, 2.5 if off < 0 else -2.5)):
            p.line([(wx + off * wr + d, wy - q), (wx + off * wr + d, wy + q)], c, w)
            p.line([(wx - q, wy + off * wr + d), (wx + q, wy + off * wr + d)], c, w)
    # Dais: steps and a carved altar below the window.
    for k in range(4):
        y0, out = 530 - (3 - k) * 20 - 0, 300 + k * 34
        p.rect(wx - out, y0, wx + out, y0 + 21, LACQUER, lambda a, b: .55 - .35 * np.abs(a - wx) / out, grain=.2, along="x", ink=2.5)
        p.line([(wx - out, y0 + 2), (wx + out, y0 + 2)], GOLD[3 + (k < 2)], 3, .95)
    p.rect(wx - 215, 420, wx + 215, 470, LACQUER, lambda a, b: .5 - .3 * np.abs(a - wx) / 215, grain=.2, along="x", ink=2.5)
    p.rect(wx - 232, 408, wx + 232, 424, GOLD, lambda a, b: .8 - .4 * np.abs(a - wx) / 232, wear=.2, ink=2.5)
    for k in range(-3, 4):
        flower(p, wx + k * 62, 447, 17)
    # Tall gold stands with smoke bowls on the altar.
    for side in (-1, 1):
        x = wx + side * 185
        p.poly([(x - 8, 408), (x + 8, 408), (x + 4, 372), (x + 20, 352), (x - 20, 352), (x - 4, 372)], GOLD, round_shade(x - 20, x + 20, .5, .2, .9), ink=2)
    # Cloths between the posts.
    for i, x in enumerate((240, 560, 880, 1200, 1520, 2140, 2440)):
        banner(p, x, 96, 128, 430 + 18 * (i % 2), i + 3, .62 + .38 * np.clip(1 - abs(x - wx) / 1500, 0, 1))
    # Far posts.
    for x in range(80, W, 320):
        if abs(x - wx) > wr + 40:
            pillar(p, x, 62, 40, 540, DARKRED, .8 if x < wx else .2, .66, (None, None))
            p.line([(x + (29 if x < wx else -29), 40), (x + (29 if x < wx else -29), 520)], HELL[5], 3, .8)
    beam(p, 0, 44, W, 84, DARKRED, .5, HELL[4], .7)
    for x in range(0, W, 80):
        p.poly([(x - 24, 40), (x + 24, 40), (x + 16, 62), (x - 16, 62)], DARKRED, .42, ink=2)
        p.ball(x + 40, 66, 7, GOLD * .7)
    top = ramp("030209", "07040f", "0d0717", "150b20")
    p.rect(0, 0, W, 42, top, lambda x, y: y / 50, grain=.2, along="x")
    for x in range(-40, W, 107):
        cx = 1280 + (x - 1280) * 1.25
        p.poly([(x - 9, 42), (x + 9, 42), (cx + 15, 0), (cx - 15, 0)], DARKRED, .25, ink=2)
    wall_only = p.rgb.copy()
    floor = ramp("07030f", "0f0619", "1b0a24", "2c1030", "44183a", "6a2848")
    boards(p, 530, 720, floor, 380, 1280, 46, 8, .46)
    reflect(p, 530, 720, .62, 1.0, 9, keep=wall_only)
    # Light: red from the window, and pools of fire.
    p.light(np.clip(1 - np.hypot((X - wx) / 760, (Y - wy) / 560), 0, 1) ** 1.5 * .9, HELL[4] * .5, levels=7, size=160)
    s = p.spot([(wx - 150, 540), (wx + 150, 540), (wx + 190, 720), (wx - 290, 720)])
    m = np.zeros_like(X)
    m[s[0]] = s[1]
    n = field(W * 2, 1440, 700, 10, 50, 3)
    p.light(m * np.clip(.8 + .9 * (n - .5), 0, 1), HELL[5] * .5, levels=5, rough=.02)
    for x in BOWLS:
        if not night:
            p.light(np.clip(1 - np.hypot((X - x) / 230, (Y - 470) / 230), 0, 1) ** 1.3, np.array([120, 48, 14]), levels=6, size=70, seed=x)
        brazier(p, x, 560, 1.25, flame=False)
        if not night:
            p.light(np.clip(1 - np.hypot((X - x) / 170, (Y - 590) / 42), 0, 1), np.array([110, 44, 12]), levels=5, size=70, seed=x + 1)
    # Nearer posts, twice as thick.
    for x in (720, 1340, 2490):
        pillar(p, x, 118, 0, 590, DARKRED, .85 if x < wx else .15, .6, (None, None))
        e = x + (56 if x < wx else -56)
        p.line([(e, 0), (e, 575)], HELL[5], 4, .9)
        for y in (150, 168):
            p.line([(x - 59, y), (x + 59, y)], GOLD[1], 3)
    # Cold moonlight comes in from the door at the far left.
    p.light(np.clip(1 - X / 620, 0, 1) ** 1.2 * (.5 + .5 * Y / 720), NIGHT[6] * .34, levels=6, size=150, seed=61)
    p.light(np.clip(1 - np.abs(Y - 250) / 420, 0, 1) * 0 + np.clip((110 - Y) / 110, 0, 1), np.array([.25, .2, .35]), "tint", 5)
    return p


def brazier(p, x, y, s=1., frame=0, flame=True):
    """An iron bowl on three legs, y is the floor. frame is one of four shapes of the flame."""
    for dx in (-26, 26, 0):
        p.line([(x + dx * .55 * s, y - 52 * s), (x + dx * s, y)], INK, 9 * s)
        p.line([(x + dx * .55 * s, y - 52 * s), (x + dx * s, y)], IRON[3], 4.5 * s)
    if flame:
        fire(p, x, y - 68 * s, s, frame)
    p.poly([(x - 44 * s, y - 78 * s), (x + 44 * s, y - 78 * s), (x + 36 * s, y - 58 * s), (x + 18 * s, y - 44 * s), (x - 18 * s, y - 44 * s), (x - 36 * s, y - 58 * s)],
           IRON, round_shade(x - 44 * s, x + 44 * s, .35, .12, .7), ink=2.5)
    p.rect(x - 48 * s, y - 84 * s, x + 48 * s, y - 75 * s, GOLD, round_shade(x - 48 * s, x + 48 * s, .35, .2, .9), ink=2)
    flower(p, x, y - 61 * s, 9 * s, GOLD, IRON)


def fire(p, x, y, s, frame):
    """Tongues of fire in four flat colours."""
    for c, k, tall in (("b3201e", 1, 104), ("f2581c", .8, 84), ("ffab35", .58, 60), ("fff3b4", .32, 34)):
        n, pts = 40, []
        for i in range(n + 1):
            u = i / n * 2 - 1
            tongue = .42 + .58 * abs(cos(u * 4.1 + frame * 1.57 + .5)) ** 1.6
            lean = 9 * sin(frame * 1.57 + u * 2)
            h = tall * (1 - abs(u) ** 1.8) * (tongue if 0 < i < n else 0)
            pts.append((x + (u * 38 * k + lean * h / 104) * s, y - h * s))
        pts += [(x + 20 * k * s, y + 9 * s), (x - 20 * k * s, y + 9 * s)]
        q = np.array(pts)
        q[1:-3] = nd.gaussian_filter1d(q, .7, axis=0)[1:-3]
        p.poly(q, ramp(c)[0])


def hall_back():
    return hall(Pic(2560, 720)).done()


def hall_dark():
    return hall_night(hall(Pic(2560, 720), True).done())


def hall_near():
    p = Pic(2560, 720)
    deep = ramp("020107", "04020c", "080414", "0e061e", "180a2a")
    for x, w in ((180, 190), (2420, 210)):
        p.rect(x - w / 2, 0, x + w / 2, 720, deep, round_shade(x - w / 2, x + w / 2, .7 if x < 1830 else .3, .05, .8), grain=.3)
        e = x + (w / 2 - 4) * (1 if x < 1830 else -1)
        p.line([(e, 0), (e, 720)], HELL[5], 5, .8)
        p.rect(x - w / 2 - 8, 120, x + w / 2 + 8, 176, GOLD * .25, round_shade(x - w / 2, x + w / 2, .7 if x < 1830 else .3, .1, .9), ink=2)
    for x, way in ((290, 1), (2304, -1)):
        pts = [(x, 0)] + [(x + way * (330 * (1 - u) ** 2 + 14), 300 * u) for u in np.linspace(0, 1, 24)]
        pts += [(x + way * (14 + 60 * u), 300 + 200 * u) for u in np.linspace(0, 1, 8)] + [(x - way * 4, 500), (x - way * 2, 300)]
        p.poly(pts, ramp("0a0210", "16041a", "280720", "420b28", "640f2c"), lambda a, b: .45 + .34 * np.sin((a - x) / 17 + b / 80), ink=2)
        beam(p, min(x - way * 8, x + way * 40), 290, max(x - way * 8, x + way * 40), 312, GOLD * .5, .6, GOLD[4] * .6, .6)
    return p.done()


BEAM = (650, 622, 265, 46)  # The moonlit spot on the floor of HallNight, and the radii of it.


def hall_night(back):
    src = back[:, 1180:2460].copy()
    w, h = 1280, 720
    p = Pic(w, h)
    cold = ramp("03030f", "050619", "080b26", "0c1236", "131c4c", "1c2c66", "2b4588", "4a73b4")
    v = nd.gaussian_filter(src[..., :3] @ np.array([.3, .5, .2], np.float32), .0)
    im = src.copy()
    im[..., :3] = src[..., :3]
    im = remap(im, cold, .95, .02)
    # A little of the red cloth is left.
    red = np.clip((src[..., 0] - src[..., 1] * 1.6 - src[..., 2]) / 120, 0, .3)[..., None]
    im[..., :3] = im[..., :3] * (1 - red) + src[..., :3] * .32 * red
    p.paste(im, 0, 0)
    X, Y = p.grid()
    # The window without its sun.
    wx, wy, wr = WINDOW[0] - 1180, WINDOW[1], WINDOW[2]
    # The roof has fallen in: sky, and the torn ends of boards and beams around it.
    n = field(w * 2, h * 2, 34, 60, 91, 4)
    hx, hy = 690, -10
    d = np.hypot((X - hx) / 235, (Y - hy) / 122) + (n - .5) * .55
    names, _ = nd.label(d < .8)
    hole = names == names[2, hx * 2]
    d = np.where(hole, 0, .8 + nd.distance_transform_edt(~hole) / 2 / 60)
    skyp = sky(w, 200, NIGHT[1:7], .1, 1., 6, .06)
    stars(skyp, 40, 5, 110)
    moon = small("TitleMoon.png", .17)
    skyp.paste(moon, 745, -62)
    deep = np.zeros_like(p.rgb)
    deep[:400] = skyp.rgb
    edge = (d < .9) & ~hole
    p.rgb[edge] = cold[6]
    rim_ = (d < .96) & (d >= .9)
    p.rgb[rim_] = cold[0]
    p.rgb[hole] = deep[hole]
    rng = np.random.default_rng(3)
    for x, tall, lean in ((500, 78, 20), (585, 130, 34), (660, 96, -8), (742, 118, -30), (842, 70, -44)):
        q = [(x - 11, -5), (x + 11, -5), (x + 10 + lean * .8, tall - 22), (x + 5 + lean, tall), (x + 2 + lean * .9, tall - 14), (x - 4 + lean, tall - 3), (x - 9 + lean * .8, tall - 20)]
        p.poly(q, cold, lambda a, b: .5 - .3 * b / 130, grain=.3, ink=2.5)
        p.line([(x - 9, 0), (x - 8 + lean * .8, tall - 20)], CYAN, 1.8, .8)
    # The beam itself, in flat steps, and where it lands.
    bx, by, rx, ry = BEAM
    top, low = (600, 780), (bx - rx, bx + rx)
    t = np.clip((Y - 40) / (by - 40), 0, 1)
    left, right = top[0] + (low[0] - top[0]) * t, top[1] + (low[1] - top[1]) * t
    u = (X - left) / (right - left)
    ray = field(w * 2, 2, 150, 2, 17, 4)[0]
    streak = np.interp(np.clip(u, 0, 1) * (w * 2 - 1), np.arange(w * 2), ray)
    inside = ((u > 0) & (u < 1) & (Y < by + ry * np.sqrt(np.clip(1 - ((X - bx) / rx) ** 2, 0, 1))) & (Y > 0)) * np.clip(np.minimum(u, 1 - u) * 6, 0, 1)
    p.light(inside * (.3 + .55 * streak) * (1 - .35 * t), NIGHT[6] * .5, levels=6, rough=.02)
    spot = np.clip(1.25 - np.hypot((X - bx) / rx, (Y - by) / ry) , 0, 1) * (Y > 560)
    p.light(spot, NIGHT[7] * .5, levels=5, rough=.25, size=60)
    p.light(np.clip(1 - np.hypot((X - bx) / 620, (Y - 600) / 210), 0, 1) * .6, NIGHT[6] * .3, levels=5)
    # What came down with it.
    for i in range(22):
        a = rng.random() * 2 * pi
        x, y = bx + cos(a) * (300 + rng.random() * 230), 622 + sin(a) * (36 + rng.random() * 44)
        if y < 566:
            continue
        s, r = 10 + rng.random() * 30, rng.random() * pi
        q = [(x + cos(r + k) * s * f, y + sin(r + k) * s * .42 * f) for k, f in ((0, 1), (.5, .8), (2.9, 1), (3.6, .9), (5, .5))]
        p.poly(q, cold, lambda a, b, y=y, s=s: .72 - .5 * (b - y + s * .4) / (s * .8), grain=.2, along="x", ink=2)
        p.line(q[:3], NIGHT[7], 1.4, .7)
    return p.done()


# --- Lore, and the vow ---

def lore_moon():
    p = sky(1280, 720, NIGHT[:7], .0, .95, 31, .12)
    stars(p, 140, 12, 380)
    X, Y = p.grid()
    mx, my = 760, 285
    p.light(np.clip(1 - np.hypot(X - mx, Y - my) / 620, 0, 1) ** 1.2, NIGHT[6] * .8, levels=8, size=220)
    moon = small("TitleMoon.png", .5)
    p.paste(moon, mx - moon.shape[1] / 2, my - moon.shape[0] / 2)
    for box, x, y, s in (((0, 0, 730, 116), 560, 120, .62), ((0, 120, 820, 264), 760, 340, .7), ((0, 268, 674, 376), 330, 300, .7), ((0, 380, 572, 472), 980, 90, .7)):
        p.paste(small("TitleClouds.png", s, box), x, y)
    p.paste(city(.9), -60, 300)
    mist(p, 560, 130, NIGHT[6], .75, 33)
    p.paste(dim(tower(0, 1.9), (.75, .78, .92)), 985, 300)
    p.paste(dim(tower(1, 1.5), (.75, .78, .92)), 880, 462)
    p.paste(dim(tower(3, 1.6), (.75, .78, .92)), 1180, 450)
    p.paste(tint(woods(1.3), NIGHT[4], .15), 0, 468)
    mist(p, 590, 60, NIGHT[7], .5, 35)
    # The hill, with grass along its edge that catches the moon.
    hill = lambda x: 590 + 26 * ((x - 560) / 560) ** 2 * (1 if x > 560 else .25) + 2.5 * sin(x / 37) - 4 * sin(x / 160)
    xs = np.arange(-10, 1291, 2.)
    rng = np.random.default_rng(4)
    ground = ramp("040418", "070826", "0b0f38", "11194e")
    pts = [(x, hill(x)) for x in xs] + [(1290, 730), (-10, 730)]
    p.poly(pts, ground, lambda a, b: .95 - .8 * (b - 585) / 120, wear=.35)
    for x in np.arange(-6, 1286, 3.1):
        y, long, bend = hill(x), 6 + 15 * rng.random() ** 2, rng.normal() * 4 + 4
        c = NIGHT[7] if rng.random() < .25 else NIGHT[5 if rng.random() < .5 else 4]
        p.poly([(x - 2, y + 5), (x + 2, y + 5), (x + bend, y - long)], ground[2])
        p.line([(x, y), (x + bend, y - long)], c, 1.2, .9)
    tree = temple(MAPLE, 2.7, 34)
    p.paste(dim(tree, (.84, .72, .98)), -150, 625 - tree.shape[0])
    for _ in range(70):  # Fallen leaves.
        x, r = rng.random() ** 1.5 * 1000, rng.random() * 6
        maple(p, x, hill(x) + 6 + rng.random() * 70, 5 + 5 * rng.random(), r, CLOTH[3 + rng.integers(3)], .5)
    return p.done()


def maple(p, x, y, r, turn, color, squash=1., veins=None):
    """A maple leaf of five lobes with toothed edges, and its stem."""
    pts = []
    for a, long in ((-2.35, .62), (-1.2, .9), (0, 1.1), (1.2, .9), (2.35, .62)):
        for da, d in ((-.52, .36), (-.24, .62), (-.27, .7), (-.1, .84), (0, 1), (.1, .84), (.27, .7), (.24, .62), (.52, .36)):
            k = long * d if d > .4 else d * .78
            pts.append((a + da * (1 if d < .9 else 1), k))
    q = [(x + cos(a + turn) * k * r, y + sin(a + turn) * k * r * squash) for a, k in pts]
    p.line([(x, y), (x - cos(turn) * r * .5, y - sin(turn) * r * .5 * squash), (x - cos(turn + .25) * r * .95, y - sin(turn + .25) * r * .95 * squash)], np.asarray(color) * .7, max(1, r * .07))
    p.poly(q, color)
    if veins is not None:
        for a, long in ((-2.35, .62), (-1.2, .9), (0, 1.1), (1.2, .9), (2.35, .62)):
            p.line([(x, y), (x + cos(a + turn) * long * r * .8, y + sin(a + turn) * long * r * .8)], veins, max(1, r * .05))


def lore_sky():
    im, (ex, ey) = eclipse(170, HELL)
    p = Pic(1280, 720, HELL[1])
    p.paste(im, 640 - ex, 262 - ey)
    X, Y = p.grid()
    p.light(np.clip(1 - (np.hypot(X - 640, Y - 262) - 172) / 150, 0, 1) ** 2 * (np.hypot(X - 640, Y - 262) > 172), HELL[6] * .5, levels=6, size=120)
    p.light(np.clip((Y - 500) / 220, 0, 1), HELL[6] * .5, levels=6, size=260)
    return p.done()


def army(seed, size, ground, color, edge, n, banners, drop=0):
    """One row of the king's army against the light: straw hats, spears, and banners with his crest."""
    p = Pic(1280, 720)
    rng = np.random.default_rng(seed)
    line = lambda x: ground + 10 * sin(x / 140 + seed) + 5 * sin(x / 47 + seed * 2)
    xs = (np.arange(n) + .5) / n * 1400 - 60 + rng.normal(size=n) * 400 / n
    s = size
    for i in range(banners):
        x = (i + .5) / banners * 1280 + rng.normal() * 30
        y, tall, lean = line(x), s * (4.6 + rng.random()), rng.normal() * .03
        top = (x + lean * tall, y - tall)
        p.line([(x, y + 20), top], color, s * .09)
        p.line([(x - s * .06, y + 20), (top[0] - s * .06, top[1])], edge, 1.6, .8)
        p.line([(top[0] - s * .1, top[1] + 3), (top[0] + s * .95, top[1] + 3)], color, s * .08)
        k = np.linspace(0, 1, 14)
        wave = lambda u: s * .12 * np.sin(u * 7 + i * 2 + seed)
        right = [(top[0] + s * (.86 + .1 * u) + wave(u), top[1] + 4 + u * s * 2.4) for u in k]
        left = [(top[0] + s * .05 + wave(u) * .4, top[1] + 4 + u * s * 2.4) for u in k]
        end = [(right[-1][0] - s * .25, right[-1][1] - s * .3), (right[-1][0] - s * .45, right[-1][1] + s * .1), (right[-1][0] - s * .7, right[-1][1] - s * .22)]
        flag = np.stack([color, color * .6 + CLOTH[2] * .4, color * .4 + CLOTH[3] * .6, color * .25 + CLOTH[4] * .75])
        p.poly(right + end + left[::-1], flag, lambda a, b: .55 + .35 * np.sin((a - top[0]) / s * 8 + (b - top[1]) / s * 2 + i))
        flower(p, top[0] + s * .5 + wave(.35), top[1] + s * .85, s * .3, np.stack([GOLD[3] * .6 + color * .4] * 2 + [GOLD[4] * .8 + color * .2]), np.stack([flag[1]] * 2), .92)
        p.line(right, edge, 1.5, .6)
    for i, x in enumerate(xs):
        y, t = line(x), s * (.92 + .16 * rng.random())
        lean = rng.normal() * .1 + .12
        sx = x + t * .42
        p.line([(sx - lean * t * .5, y + 10), (sx + lean * t * 1.9, y - t * 2.15)], color, max(2, t * .055))
        tip = (sx + lean * t * 1.9, y - t * 2.15)
        p.poly([(tip[0] - t * .07, tip[1]), (tip[0] + t * .03, tip[1] - t * .42), (tip[0] + t * .08, tip[1])], np.stack([color, edge]), lambda a, b: np.where(a < tip[0], .8, .2))
        w = t * .34
        body = [(x - w * 1.1, y + t * .6), (x - w * 1.25, y - t * .5), (x - w * 1.05, y - t * .82), (x - w * .4, y - t), (x + w * .4, y - t), (x + w * 1.05, y - t * .82), (x + w * 1.25, y - t * .5), (x + w * 1.1, y + t * .6)]
        p.poly(body, color)
        p.line(body[1:4], edge, 2, .9)
        p.disc(x, y - t * 1.1, w * .55, w * .62, color)
        if i % 5 == 2:  # An officer, with horns.
            for side in (-1, 1):
                p.poly([(x + side * w * .2, y - t * 1.3), (x + side * w * .95, y - t * 1.55), (x + side * w * 1.02, y - t * 2), (x + side * w * .7, y - t * 1.65), (x - side * w * .05, y - t * 1.42)], color)
            p.disc(x, y - t * 1.28, w * .78, w * .5, color)
            p.line([(x - w * .2, y - t * 1.33), (x - w * .9, y - t * 1.55), (x - w * 1.0, y - t * 1.97)], edge, 2, .9)
        else:
            hat = [(x - w * 1.5, y - t * 1.12), (x - w * .7, y - t * 1.32), (x, y - t * 1.52), (x + w * .7, y - t * 1.32), (x + w * 1.5, y - t * 1.12), (x, y - t * 1.06)]
            p.poly(hat, color)
            p.line(hat[:3], edge, 2, .9)
        if s > 60:  # Burning eyes, near enough to see.
            for side in (-.22, .22):
                p.rect(x + side * w - 3, y - t * 1.06, x + side * w + 3, y - t * 1.06 + 3, HELL[6])
    pts = [(x, line(x) + s * .45) for x in range(-10, 1300, 10)] + [(1290, 730), (-10, 730)]
    p.poly(pts, color)
    return p.done()


def army_far():
    return army(3, 26, 520, np.array([112, 24, 44.], np.float32), HELL[6], 46, 9)


def army_mid():
    return army(5, 54, 575, np.array([56, 11, 34.], np.float32), HELL[6], 21, 5)


def army_near():
    return army(8, 108, 668, np.array([16, 4, 18.], np.float32), HELL[5], 10, 2)


def vow_back():
    p = sky(1280, 720, NIGHT[:7], .0, 1.0, 51, .1)
    stars(p, 170, 22, 620)
    X, Y = p.grid()
    p.light(np.clip(1 - np.hypot(X - 640, Y - 330) / 760, 0, 1) ** 1.1, NIGHT[6] * .85, levels=9, size=240)
    moon = small("TitleMoon.png", .96)
    p.paste(moon, 640 - moon.shape[1] / 2, 330 - moon.shape[0] / 2)
    for box, x, y, s in (((0, 0, 730, 116), -60, 150, .9), ((0, 120, 820, 264), 720, 400, .9), ((0, 268, 674, 376), -30, 440, .85), ((0, 380, 572, 472), 860, 120, .9), ((0, 476, 312, 544), 330, 90, .8)):
        p.paste(small("TitleClouds.png", s, box), x, y)
    p.paste(city(.76), 0, 372)
    mist(p, 640, 130, NIGHT[6], .8, 53)
    return p.done()


def vow_roof():
    """The ridge he stands on: 1280 by 340, feet at y=180 in the middle."""
    p = Pic(1280, 340)
    tile = ramp("05051c", "0b0c30", "141746", "1f2560", "2e3a80", "4560a8")
    ridge = lambda x: 180 - 34 * (abs(x - 640) / 640) ** 2.2
    down = lambda x, d: ridge(x) + 44 + d
    p.poly([(x, ridge(x) + 30) for x in range(-10, 1291, 10)] + [(1290, 342), (-10, 342)], tile, .2)
    for row in range(5, -1, -1):  # Rows of round tiles that overlap downwards.
        y0, step = 38 + row * 34, 46 + row * 5
        for k in range(-16, 17):
            cx = 640 + k * step
            if not -60 < cx < 1340:
                continue
            yy, r, slant = ridge(cx) + y0, step * .3, k * .9
            p.poly([(cx - step * .5, yy), (cx + step * .5, yy), (cx + step * .5 + slant, yy + 38), (cx - step * .5 + slant, yy + 38)], tile, lambda a, b: .36 - .3 * (b - yy) / 38)
            q = [(cx - r, yy), (cx + r, yy), (cx + r * 1.08 + slant, yy + 36), (cx - r * 1.08 + slant, yy + 36)]
            p.poly(q, tile, lambda a, b: .1 + .75 * np.clip(1 - np.abs(a - cx - slant * (b - yy) / 38 + r * .3) / (r * 1.25), 0, 1) - .08 * row, wear=.15, ink=2)
            p.disc(cx + slant, yy + 37, r * 1.1, r * .62, tile, .5 - .06 * row, ink=2)
            p.line([(cx - r * .5 + slant, yy + 33), (cx + r * .6 + slant, yy + 33)], CYAN, 1.5, .7 - .1 * row)
    for lo, hi, l in ((52, 34, .42), (36, 18, .55), (20, 0, .8)):  # The ridge: three courses.
        xs = list(range(-10, 1291, 10))
        p.poly([(x, ridge(x) + hi) for x in xs] + [(x, ridge(x) + lo) for x in xs[::-1]], tile, lambda a, b, l=l: l - .15, wear=.3, ink=2.5)
        for x in range(-10 + int(lo) % 30, 1290, 58):
            p.line([(x, ridge(x) + hi), (x, ridge(x) + lo)], INK, 2.5)
            p.line([(x + 2, ridge(x) + hi + 2), (x + 2, ridge(x) + lo - 2)], tile[5], 1.2, .6)
        p.line([(x, ridge(x) + hi + 1.5) for x in xs], CYAN, 2.6 if hi == 0 else 1.5, .95 if hi == 0 else .45)
    for side in (-1, 1):  # Ends with a horned tile.
        x = 640 + side * 530
        y = ridge(x)
        u = np.linspace(0, 1, 24)  # A dolphin's tail that sweeps up and outwards.
        outer = np.stack([side * (34 + 44 * np.sin(u * 2.2) * u), 26 - 150 * u], 1)
        inner = np.stack([side * (-34 + 96 * u ** 1.6), 26 - 142 * u - 16 * np.sin(u * pi)], 1)
        fin = [(side * 62, -124), (side * 98, -142), (side * 84, -112), (side * 112, -104), (side * 74, -92)]
        q = [(x + a, y + b) for a, b in list(inner) + fin + list(outer[::-1][5:])]
        p.poly(q, tile, lambda a, b: .8 - .5 * (b - y + 120) / 150 + .12 * np.sin((b - y) / 4.5), wear=.15, ink=3)
        p.line([(x + a, y + b) for a, b in (inner if side > 0 else outer[:19])], CYAN, 2.4, .9)
        tomoe(p, x, y + 2, 17)
    return p.done()


# --- Bits ---

def bits():
    """Small things in one sheet. Returns the picture and the table."""
    p, table = Pic(1024, 784), {}
    def put(name, x, y, w, h, frames=1, pivot=None):
        table[name] = ((x, y, w, h), frames, pivot or (w / 2, h / 2))
    for i, (turn, c, v) in enumerate(((-.9, CLOTH[4], CLOTH[2]), (.5, ramp("ff5a3c")[0], CLOTH[3]), (2.2, CLOTH[3], CLOTH[1]))):
        maple(p, 50 + i * 100, 50, 42, turn, c, 1, v)
    put("Leaf", 0, 0, 100, 100, 3)
    rng = np.random.default_rng(6)
    for i, (l, w) in enumerate(((44, 5), (36, 9), (46, 3.5), (30, 7))):
        cx, cy = 360 + i * 100, 50
        q = [(cx - l, cy + w * .2), (cx - l * .5, cy - w * .7), (cx - l * .1, cy - w * .5), (cx + l * .2, cy - w), (cx + l, cy - w * .1), (cx + l * .4, cy + w * .5), (cx + l * .6, cy + w * .9), (cx - l * .2, cy + w)]
        p.poly(q, WARM, lambda a, b: .8 - .5 * (b - cy + w) / (2 * w), grain=.4, along="x", ink=2)
    put("Splinter", 310, 0, 100, 100, 4)
    for i, (l, w) in enumerate(((62, 22), (70, 17), (48, 27))):
        cx, cy = 100 + i * 180, 170
        q = [(cx - l, cy - w), (cx + l * .8, cy - w), (cx + l, cy - w * .6), (cx + l * .7, cy - w * .3), (cx + l * 1.08, cy), (cx + l * .75, cy + w * .5), (cx + l * .9, cy + w), (cx - l * .7, cy + w), (cx - l * .95, cy + w * .5), (cx - l * .72, cy + w * .1), (cx - l * 1.1, cy - w * .3)]
        p.poly(q, LACQUER, lambda a, b: .85 - .5 * (b - cy + w) / (2 * w), grain=.4, along="x", ink=3)
        p.line(q[1:7], WARM[6], 3)
        p.line(q[7:], WARM[5], 3)
        if i != 1:
            p.ball(cx - l * .3, cy, 9, GOLD, 2)
    put("Plank", 10, 110, 180, 120, 3)
    # Dust: four stages of a puff, as heaps of round lobes in flat tones.
    dust = ramp("27305e", "44538a", "6f84b8", "a9bfe2", "e2effc")
    for i in range(4):
        cx, cy, r = 80 + i * 160, 320, 34 + i * 10
        lobes = []
        for k in range(8 + 3 * i):  # Heaps that drift apart and shrink.
            a, far = k * 2.4 + i, r * (.12 + .62 * rng.random() ** .6) * (1 + .12 * i)
            lobes.append((cos(a) * far, sin(a) * far * .75, r * (.5 - .085 * i) * (.75 + .5 * rng.random())))
        for k, c in enumerate(dust):
            for x, y, s in lobes:
                s2 = s * (1 - k * .19)
                p.disc(cx + x - s * k * .09, cy + y - s * k * .12, s2, s2 * .94, c)
    put("Dust", 0, 240, 160, 160, 4)
    X, Y = p.grid()
    def soft(x0, y0, w, h, rgb, a):
        m = (X >= x0) & (X < x0 + w) & (Y >= y0) & (Y < y0 + h)
        p.rgb[m], p.a[m] = np.broadcast_to(rgb, (*X.shape, 3))[m], np.broadcast_to(a, X.shape)[m]
    white = np.array([255, 255, 255.])
    d = np.hypot(X - 768, Y - 368) / 126
    soft(640, 240, 256, 256, white, np.clip(1 - d, 0, 1) ** 2.2)
    put("Glow", 640, 240, 256, 256)
    # A beam that widens downwards and fades at its sides and its end. Its pivot is the source.
    u, t = np.abs(X - 960) / (14 + (Y - 240) * .13), (Y - 240) / 320
    soft(900, 240, 120, 320, white, np.clip(1 - u, 0, 1) ** .8 * np.clip(1 - t, 0, 1) ** .7 * .9)
    put("Beam", 900, 240, 120, 320, 1, (60, 0))
    t = (X - 520) / 400
    soft(520, 610, 400, 14, white, np.clip(1 - np.abs(Y - 617) / (1 + 5 * np.clip(t, 0, 1)), 0, 1) ** .6 * np.clip(t * 1.4, 0, 1) * np.clip((1 - t) * 12, 0, 1))
    put("Streak", 520, 610, 400, 14)
    d = np.minimum(np.abs(X - 768) * (1 + 14 * np.abs(Y - 170) / 60), np.abs(Y - 170) * (1 + 14 * np.abs(X - 768) / 60)) / 5 + np.hypot(X - 768, Y - 170) / 75
    soft(700, 110, 136, 120, white, np.clip(1.3 - d * 1.3, 0, 1))
    put("Spark", 700, 110, 136, 120)
    d = np.hypot(X - 880, Y - 170)
    soft(850, 140, 60, 60, np.where((d < 5)[..., None], [255, 246, 200], np.where((d < 9)[..., None], [255, 170, 60], [240, 70, 30])), np.where(d < 12, 1, np.clip(1 - (d - 12) / 17, 0, 1) ** 2 * .6))
    put("Ember", 850, 140, 60, 60)
    # Prayer beads, as a loop that lies open, and one bead alone.
    for k in range(22):
        a = k * 2 * pi / 22 + .2
        p.ball(930 + cos(a) * 52, 62 + sin(a) * 36, 7.6 if k else 11, WARM if k else GOLD, 1.5)
    for k in (-1, 1):
        p.poly([(930 + 54 + k * 2, 82), (930 + 58 + k * 2, 82), (930 + 64 + k * 6, 118), (930 + 56 + k * 6, 118)], CLOTH[4 if k > 0 else 3], ink=1.2)
    put("Beads", 860, 8, 150, 114)
    p.ball(812, 50, 9, WARM, 1.5)
    put("Bead", 796, 34, 32, 32)
    for i in range(4):
        brazier(p, 64 + i * 128, 632, 1, i)
    put("Brazier", 0, 420, 128, 216, 4, (64, 212))
    for i in range(4):
        fire(p, 60 + i * 120, 764, 1, i)
    put("Flame", 0, 648, 120, 130, 4, (60, 116))
    return p.done(), table


# --- The sheets ---

# What each sheet holds, as name, x and y. Every set has its own edge repeated round it, so neighbours never bleed in.
SHEETS = {
    "StorySetCorridor": [("CorridorFar", 2, 2), ("CorridorMid", 2, 728), ("DoorSide", 1290, 728)],
    "StorySetNear": [("CorridorNear", 2, 2), ("HallNear", 2, 728)],
    "StorySetDoor": [("DoorFrame", 2, 2), ("DoorView", 2, 728), ("DoorLight", 2, 1454), ("DoorLeaf", 1290, 2), ("DoorLeafRight", 1596, 2),
                     ("DoorBroken", 1290, 500), ("DoorBrokenRight", 1596, 500)],
    "StorySetHall": [("HallBack", 2, 2), ("HallNight", 2, 728)],
    "StorySetLore": [("LoreMoon", 2, 2), ("LoreSky", 1290, 2), ("ArmyFar", 2, 728), ("ArmyMid", 1290, 728), ("VowBack", 2, 1454),
                     ("ArmyNear", 1290, 1454), ("VowRoof", 2, 2180)],
    "StorySetBits": [("Bits", 0, 0)],
}
TILES = {"CorridorFar": 2560, "CorridorMid": 1280, "CorridorNear": 2560}  # Repeat along x after this many pixels.
MAKERS = {"CorridorFar": corridor_far, "CorridorMid": corridor_mid, "CorridorNear": corridor_near, "DoorSide": door_side,
          "DoorLeaf": leaf, "DoorLeafRight": lambda: leaf(right=True), "DoorBroken": lambda: leaf(True),
          "DoorBrokenRight": lambda: leaf(True, True), "DoorFrame": door_frame, "DoorLight": door_light, "DoorView": door_view,
          "HallBack": hall_back, "HallNear": hall_near, "HallNight": hall_dark, "LoreMoon": lore_moon, "LoreSky": lore_sky,
          "ArmyFar": army_far, "ArmyMid": army_mid, "ArmyNear": army_near, "VowBack": vow_back, "VowRoof": vow_roof,
          "Bits": lambda: bits()[0]}

NOTES = """\
# Made by tools/story/sets.py together with art/StorySet*.png. Change the drawings there.
# Everything is drawn at 2 pixels per unit. Coordinates in the notes are pixels from the named picture's top left.
# CorridorFar, CorridorMid and CorridorNear repeat along x. Feet stand at y=600. CorridorNear belongs in front of him.
# DoorSide is the corridor's end, to lay over the corridor. Its left edge has the far corner; the crest is at (270, 390).
# DoorFrame's opening is clear: put DoorView or the leaves behind it, and DoorLight on its floor, at (0, 600).
# HallBack and HallNear are as wide as each other. Feet stand at y=610. The bowls in HallBack need a Flame each.
# ArmyFar, ArmyMid and ArmyNear go over LoreSky in that order. VowRoof goes at the bottom of VowBack.
"""


def make(name):
    return name, image(MAKERS[name]())


if __name__ == "__main__":
    from multiprocessing import Pool
    some = sys.argv[2:]
    with Pool(3) as pool:
        done = dict(pool.imap_unordered(make, some or MAKERS, 1))
    if some:
        folder = Path(tempfile.mkdtemp(prefix="story_sets_"))
        print("Previews are in", folder)
        for name, im in done.items():
            im.save(folder / f"{name}.png")
        sys.exit()
    rows, loads = [], []
    for i, (sheet, parts) in enumerate(SHEETS.items()):
        wide, tall = (max(at[k] + done[at[0]].size[k - 1] for at in parts) + (2 if sheet != "StorySetBits" else 0) for k in (1, 2))
        page = np.zeros((tall, wide, 4), np.uint8)
        for name, x, y in parts:
            im = np.asarray(done[name])
            h, w = im.shape[:2]
            if name == "Bits":
                page[:] = im
                continue
            ring = np.pad(im, ((2, 2), (0, 0), (0, 0)), "edge")
            ring = np.pad(ring, ((0, 0), (2, 2), (0, 0)), "wrap" if name in TILES else "edge")
            page[y - 2:y + h + 2, x - 2:x + w + 2] = ring
            rows.append(f'\t"{name}": [{i}, Rect2({x}, {y}, {w}, {h}), 1, Vector2(0, 0)],')
        Image.fromarray(page).save(ROOT / f"art/{sheet}.png", optimize=True)
        loads.append(f'\t"res://art/{sheet}.png",')
    for name, ((x, y, w, h), frames, (px, py)) in bits()[1].items():
        rows.append(f'\t"{name}": [{len(SHEETS) - 1}, Rect2({x}, {y}, {w}, {h}), {frames}, Vector2({px:g}, {py:g})],')
    x0, y0, x1, y1 = OPEN
    spot, (wx, wy, wr) = BEAM, WINDOW
    (ROOT / "story/sets_art.gd").write_text(f"""class_name StorySetArt
{NOTES}const SHEETS: Array[String] = [
{chr(10).join(loads)}
]
# Name: sheet, first frame, number of frames side by side, and the pivot from a frame's top left.
const REELS := {{
{chr(10).join(rows)}
}}
const CORRIDOR_FEET := 600.0
const HALL_FEET := 610.0
const DOOR_OPENING := Rect2({x0}, {y0}, {x1 - x0}, {y1 - y0}) # In DoorFrame. Each leaf is half as wide.
const WINDOW := Vector2({wx}, {wy}) # The middle of the round window in HallBack.
const WINDOW_RADIUS := {wr}.0
const FLAMES: Array[Vector2] = [{", ".join(f"Vector2({x}, {FLAME_Y})" for x in BOWLS)}] # Pivots of the flames in HallBack.
const FLAME_SCALE := 1.25
const MOON_SPOT := Rect2({spot[0] - spot[2]}, {spot[1] - spot[3]}, {spot[2] * 2}, {spot[3] * 2}) # Moonlight on the floor of HallNight.
const VOW_FEET := 180.0 # In the middle of VowRoof.
""")
