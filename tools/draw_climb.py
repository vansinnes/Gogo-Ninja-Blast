#!/usr/bin/env python3
"""Paints art/Climb.png at twice the game's size, and writes native/ClimbArt.h: the climbing towers of the first four stages.

Run it from anywhere with Python 3, numpy and Pillow. Every piece has one row per stage: a timber pagoda, temple stone,
mossy logs and a red fortress. Wall, Edge and Thorns repeat from top to bottom. Wall is cut out of its middle, and Cap,
Foot and Gate are cut in two halves that keep their outer ends, so a tower can have any width up to 64.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
NAVY = (6, 9, 33)


def ramp(s):
    return [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in s.split()]


# Dark to light: the wall, its frame, and the pale edge that catches the light.
WALL = [ramp("0c1030 131a42 1b2454 263268 34427e"), ramp("1b1b40 2a2a58 383870 484886 5c5ca0"),
        ramp("0c1f26 143034 1c4240 28564c 3a6e5a"), ramp("1e0a16 2e0e1c 441424 5c1a2a 7a2632")]
BEAM = [ramp("10142f 2b2c56 4a4474 6c6298 9c94cc dcecff"), ramp("23234a 42427a 6060a0 8484c4 b0b4e8 eef2ff"),
        ramp("14241f 2f3f30 4c5c3c 70804c a0b464 e8ffb0"), ramp("1a0a14 541420 8a1e28 c0362e ec6a40 ffe0a0")]
METAL = ramp("0c0f2a 1f2750 3a4778 6a7cb4 b4cdf4")
GOLD = ramp("5c2c28 a8612c e8a53a ffdf7c")
MOSS = ramp("14402e 1f6a3c 3f9a48 86d85c d8ff9c")
TILES = [ramp("141c44 2a3a78 4660a8 7c9cec dcecff"), ramp("1c2450 364682 5470b4 8cb0e8 e8f4ff"),
         ramp("10342e 1c5a44 2f8258 74c868 dcffa0"), ramp("2a0c18 641a24 a03028 ec7a3c ffe09a")]
LIT = [ramp("7a2c2c ff8a3c ffc860 fff0b0"), ramp("7a2c2c ff8a3c ffc860 fff0b0"),
       ramp("1c6a4c 58c878 a8f09c f0ffd0"), ramp("8a1e20 ff7a30 ffb848 ffec9c")]
DANGER = ramp("5c0a24 c0183a ff3a4c ffb0a0")


def grid(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    return x, y


def noise(x, y, sx, sy, seed, w, h):
    """Smooth noise that repeats after h rows."""
    rows = max(1, round(h / sy))
    g = np.random.default_rng(seed).random((rows, int(w / sx) + 3))
    u, v = x / sx, y / h * rows
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    j0, j1 = j % rows, (j + 1) % rows
    return (g[j0, i] * (1 - a) + g[j0, i + 1] * a) * (1 - b) + (g[j1, i] * (1 - a) + g[j1, i + 1] * a) * b


class Art:
    def __init__(self, w, h):
        self.im = np.zeros((h, w, 4), np.uint8)
        self.x, self.y = grid(w, h)
        self.w, self.h = w, h

    def paint(self, m, c, alpha=255):
        self.im[m, :3] = c
        self.im[m, 3] = alpha

    def tone(self, m, v, colors):
        k = np.clip((v * len(colors)).astype(int), 0, len(colors) - 1)
        for i, c in enumerate(colors):
            self.paint(m & (k == i), c)

    def box(self, x0, y0, x1, y1):
        return (self.x >= x0) & (self.x < x1) & (self.y >= y0) & (self.y < y1)

    def n(self, sx, sy, seed):
        return noise(self.x, self.y, sx, sy, seed, self.w, self.h)

    def outline(self):
        m = self.im[..., 3] > 0
        g = m.copy()
        g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
        self.paint(g & ~m, NAVY)


def bar(a, x0, y0, x1, y1, colors, grain=0., seed=1, across=False):
    """A squared timber, lit from above and the left, with a dark line around it."""
    a.paint(a.box(x0 - 2, y0 - 2, x1 + 2, y1 + 2), NAVY)
    m = a.box(x0, y0, x1, y1)
    t = (a.y - y0) / max(y1 - y0 - 1, 1) if across else (a.x - x0) / max(x1 - x0 - 1, 1)
    v = np.select([t < .14, t < .45, t < .8], [.93, .66, .5], .28)
    g = a.n(18, 2, seed) if across else a.n(2, 24, seed)
    a.tone(m, np.clip(v + (g - .5) * grain, 0, .99), colors)


def window(a, s, y0):
    """A lit window in the middle of the wall. Each stage has its own."""
    cx, lit = a.w / 2, LIT[s]
    if s == 0:
        a.paint(a.box(cx - 20, y0 - 4, cx + 20, y0 + 50), NAVY)
        bar(a, cx - 22, y0 - 6, cx + 22, y0 - 1, BEAM[s], .3, 31, True)
        bar(a, cx - 22, y0 + 46, cx + 22, y0 + 51, BEAM[s], .3, 32, True)
        m = a.box(cx - 16, y0 + 2, cx + 16, y0 + 43)
        a.tone(m, np.clip(.95 - (a.y - y0) / 62 + (a.n(9, 9, 33) - .5) * .2, .28, .99), lit)
        a.paint(m & ((a.x - cx + 16) % 8 >= 6), NAVY)
        a.paint(m & ((a.y - y0 - 2) % 14 >= 12), NAVY)
    elif s == 1:
        r = np.hypot(a.x - cx + .5, np.minimum(a.y - y0 - 14, 0))
        for grow, c in ((20, NAVY), (18, WALL[1][4]), (15, NAVY)):
            a.paint((r < grow) & (a.y < y0 + 42 + grow / 5) & (a.y > y0 - 8), c)
        m = (r < 13) & (a.y < y0 + 42) & (a.y > y0 - 2)
        a.tone(m, np.clip(1 - np.hypot(a.x - cx, (a.y - y0 - 26) * .8) / 34, 0, .99), ramp("3a1a38 7a2c34 c8582c ff9c40 ffd880"))
        a.paint(a.box(cx - 4, y0 + 24, cx + 4, y0 + 42), lit[3])
        a.paint(a.box(cx - 2, y0 + 17, cx + 2, y0 + 24), lit[2])
        bar(a, cx - 18, y0 + 42, cx + 18, y0 + 47, WALL[1][2:], 0, 34, True)
    elif s == 2:
        r = np.hypot(a.x - cx + .5, a.y - y0 - 22)
        a.paint(r < 22, NAVY)
        a.tone((r < 20) & (r > 15), .35 + .6 * ((a.y - y0) < 18), BEAM[s])
        a.tone(r < 14, np.clip(.99 - r / 24, 0, .99), lit)
        a.paint((r < 15) & ((np.abs(a.x - cx + .5) < 1.5) | (np.abs(a.y - y0 - 22) < 1.5)), NAVY)
    else:
        a.paint(a.box(cx - 15, y0 - 3, cx + 15, y0 + 51), NAVY)
        for k in (-1, 1):
            m = a.box(cx + k * 6.5 - 4.5, y0, cx + k * 6.5 + 4.5, y0 + 48)
            a.tone(m, np.clip(.45 + (a.y - y0) / 90 + (a.n(5, 8, 35) - .5) * .2, 0, .99), lit)
            a.paint(m & (np.abs(a.y - y0 - 24) < 2), NAVY)
        for y in (y0 - 7, y0 + 48):
            bar(a, cx - 18, y, cx + 18, y + 5, METAL, 0, 36, True)


def wall(s):
    a = Art(128, 192)
    full = np.ones((a.h, a.w), bool)
    if s in (0, 3):
        step = 16 if s == 0 else 21
        plank = np.floor((a.x - 64) / step)
        t = ((a.x - 64) % step) / step
        v = .42 + .16 * ((plank * 5) % 3 - 1) + (a.n(3, 40, 10 + s) - .5) * .5
        a.tone(full, np.clip(v, 0, .85), WALL[s])
        a.paint(t >= 1 - 2 / step, NAVY)
        a.paint((t < 2 / step) & (a.n(4, 30, 20 + s) > .45), WALL[s][4])
    elif s == 1:
        for row in range(8):
            y0, g = row * 24, np.random.default_rng(50 + row)
            x = -g.integers(4, 30)
            while x < 128:
                w = int(g.integers(26, 50))
                m = a.box(x, y0, x + w, y0 + 24)
                a.tone(m, np.clip(g.uniform(.34, .66) + (a.n(9, 9, 51) - .5) * .5, 0, .8), WALL[1])
                a.paint(m & (a.y < y0 + 2), WALL[1][4])
                a.paint(m & (a.y >= y0 + 20) & (a.y < y0 + 22), WALL[1][0])
                a.paint(m & ((a.y >= y0 + 22) | (a.x >= x + w - 2)), NAVY)
                x += w
        moss = (a.n(13, 12, 52) > .7) & (a.n(3, 3, 53) > .45)
        a.tone(moss, .1 + .5 * a.n(4, 4, 54), MOSS[:3])
    else:
        t = ((a.x - 64) % 18) / 18
        v = np.select([t < .18, t < .45, t < .75], [.62, .86, .5], .25) + (a.n(3, 28, 60) - .5) * .55
        a.tone(full, np.clip(v, 0, .99), WALL[2])
        a.paint(t >= 16 / 18, NAVY)
        moss = (a.n(16, 24, 61) > .62) & (a.n(4, 4, 62) > .35)
        a.tone(moss, np.clip(a.n(5, 5, 63) * .8 + .05, 0, .75), MOSS)
    # A beam or belt between the storeys.
    if s == 0:
        for y in (4, 100):
            bar(a, -3, y, 131, y + 11, BEAM[0][:5], .3, 11, True)
            for x in range(8, 128, 28):
                a.paint(a.box(x - 2, y + 3, x + 2, y + 7), GOLD[2])
    elif s == 1:
        bar(a, -3, 4, 131, 15, WALL[1][1:] + [BEAM[1][4]], .25, 12, True)
    elif s == 2:
        for y in (6, 102):
            bar(a, -3, y, 131, y + 8, ramp("6a5a34 8e7a44 b49a58 d8c47c"), 0, 13, True)
            a.paint(a.box(0, y, 128, y + 8) & ((a.x + a.y) % 8 < 2), (74, 60, 36))
    else:
        for y in (4, 100):
            bar(a, -3, y, 131, y + 13, METAL[:4], .15, 14, True)
            for x in range(8, 128, 16):
                m = np.hypot(a.x - x + .5, a.y - y - 6) < 3
                a.paint(m, GOLD[2])
                a.paint(m & (a.y < y + 5), GOLD[3])
    window(a, s, 30)
    return a.im


def edge(s):
    """The side to climb, as seen on a wall that stands to its left: the pale edge is on the right."""
    a = Art(28, 192)
    if s == 1:
        a.paint(a.box(0, 0, 28, 192), NAVY)
        for k in range(8):
            y, x0 = k * 24, 2 if k % 2 else 9
            m = a.box(x0, y + 1, 26, y + 22)
            a.tone(m, np.clip(.56 + (a.n(7, 7, 70) - .5) * .45 + .2 * (a.y < y + 4) - .25 * (a.y > y + 18), 0, .8), BEAM[1])
    else:
        bar(a, 4, -4, 26, 196, BEAM[s][:5], .55, 71 + s)
    if s == 0:  # Rope round the post.
        for y in (22, 118):
            a.paint(a.box(2, y - 2, 28, y + 16), NAVY)
            a.tone(a.box(3, y, 27, y + 14), .3 + .69 * (((a.y - y) * 1. + a.x * .35) % 5 / 5), ramp("6c4a34 a87c4c d8b070 f4dca4"))
    elif s == 2:  # A creeper winds up the log.
        for k, phase in enumerate((0, 3.1)):
            line = 14 + 8 * np.sin(a.y / 192 * 4 * np.pi + phase)
            a.paint(np.abs(a.x - line) < 3, MOSS[0])
            a.paint(np.abs(a.x - line) < 1.5, MOSS[1 + k])
        g = np.random.default_rng(74)
        for k in range(20):
            y = k * 9.6 + 4
            x = 14 + 8 * np.sin(y / 192 * 4 * np.pi + (k % 2) * 3.1) + (4 if k % 3 else -4)
            d = np.abs(a.x - x) + np.abs(((a.y - y + 96) % 192) - 96) * 1.3
            a.paint(d < 5, MOSS[2])
            a.paint((d < 3.5) & (a.y < y + 1), MOSS[3])
    elif s == 3:
        for y in (20, 68, 116, 164):
            bar(a, 2, y, 28, y + 9, METAL, 0, 75, True)
            a.paint(a.box(12, y + 3, 16, y + 6), GOLD[3])
    # Claw marks and worn hollows of all who climbed here before.
    g = np.random.default_rng(80 + s)
    for k in range(6):
        y0 = k * 32 + 4 + g.integers(0, 6)
        for j in range(3):
            line = a.x - (10 + j * 5) - (a.y - y0) * .22
            m = (np.abs(line) < 1.1) & (a.y > y0 + j * 2) & (a.y < y0 + 13 + j * 2) & (a.x < 24)
            a.paint(m, BEAM[s][0])
            a.paint(np.roll(m, 1, 1) & ~m & (a.x < 24), BEAM[s][4])
    a.paint(a.box(23, 0, 26, 192), BEAM[s][5])
    a.paint(a.box(20, 0, 23, 192) & (a.n(4, 10, 90 + s) > .35), BEAM[s][4])
    a.paint(a.box(26, 0, 28, 192), NAVY)
    return a.im


def cap(s):
    """The flat-topped roof. Its walkable edge is the first row."""
    a = Art(152, 52)
    c = 76
    out = np.abs(a.x - c + .5)
    if s == 1:
        for x0, y0, x1, y1, seed in ((2, 2, 150, 16, 101), (8, 20, 144, 30, 102), (13, 34, 139, 42, 103)):
            bar(a, x0, y0, x1, y1, BEAM[1], .3, seed, True)
        for x in (18, 42, 106, 130):
            a.paint(a.box(x - 1, 4, x + 1, 16), NAVY)
        moss = (a.y < 9 + 9 * a.n(6, 9, 104)) & (a.n(15, 52, 105) > .6) & a.box(2, 0, 150, 30)
        a.tone(moss, .2 + .7 * a.n(3, 3, 106), MOSS)
    else:
        # Rows of round tiles between a ridge and eaves that curl up at both ends.
        curl = np.clip((out - 52) / 24, 0, 1)**2 * 7
        top, low = 8., 34 - curl
        slope = (a.y - top) / (low - top)
        m = (slope >= 0) & (slope < 1) & (out < 62 + 13 * np.clip(slope, 0, 1))
        t = ((a.x - c) % 12) / 12
        v = np.select([t < .2, t < .5, t < .84], [.6, .88, .5], .1) - .28 * (((a.y - top) % 9) >= 7) - .12 * slope
        a.tone(m, np.clip(v, 0, .8), TILES[s][:4])
        end = (a.y >= low) & (a.y < low + 9) & (out < 75)
        r = np.hypot((a.x - c) % 12 - 5.5, a.y - low - 3.5)
        a.paint(end, NAVY)
        a.paint(end & (r < 5), TILES[s][2])
        a.paint(end & (r < 2.6), TILES[s][4] if s != 0 else TILES[s][3])
        for side in (-1, 1):
            a.paint((np.abs((a.x - c) * side - 72) < 4) & (a.y > 21) & (a.y < 31), TILES[s][3])
        bar(a, 10, 2, 142, 8, TILES[s], .1, 107, True)
        bar(a, 12, 44, 140, 50, BEAM[s][:5], .3, 108, True)
        if s == 2:
            moss = (a.y < 14 + 20 * a.n(7, 9, 109)) & (a.n(13, 52, 110) > .48) & (a.im[..., 3] > 0)
            a.tone(moss, .25 + .7 * a.n(3, 3, 111), MOSS)
    # The crest in the middle hides the joint of the two halves.
    r = np.hypot(a.x - c + .5, a.y - 24)
    a.paint(r < 11, NAVY)
    a.tone(r < 9, np.clip(.9 - (a.y - 15) / 26, 0, .99), GOLD)
    a.paint(r < 5.5, NAVY)
    a.paint(r < 3, DANGER[2] if s != 2 else MOSS[3])
    a.paint((a.y < 2) & (a.im[..., 3] > 0), TILES[s][4])
    a.paint((a.y < 1) & (out < 75), TILES[s][4])
    a.outline()
    return a.im


def foot(s):
    """The sill under the wall, on brackets that stick out a little."""
    a = Art(140, 32)
    bar(a, 3, 2, 137, 14, BEAM[s][:5], .35, 120 + s, True)
    for x in (9, 27, 113, 131) if s != 1 else (12, 128):
        bar(a, x - 6, 17, x + 6, 27, BEAM[s][:5] if s != 3 else METAL, .1, 124, True)
    bar(a, 64, 1, 76, 27, GOLD if s in (0, 3) else BEAM[s][:5], 0, 125)
    a.outline()
    return a.im


def gate(s):
    """The way in: two posts with the dark inside between them. The last row is the ground."""
    a = Art(128, 160)
    c = 64
    out = np.abs(a.x - c + .5)
    a.paint(a.box(6, 0, 122, 160), ramp("080a22 0c0c28 06161a 14060e")[s], 226)
    deep = a.box(22, 0, 106, 160)
    a.paint(deep, ramp("04051a 060620 031014 0c0308")[s], 240)
    for side in (0, 1):
        x = 2 if not side else 110
        if s == 1:
            a.paint(a.box(x - 2, 0, x + 18, 160), NAVY)
            for k in range(7):
                y = k * 24 - 4
                a.tone(a.box(x, y + 1, x + 16, y + 22), np.clip(.5 + (a.n(6, 6, 130) - .5) * .5 + .2 * (a.y < y + 4), 0, .75), WALL[1])
        else:
            bar(a, x, -4, x + 16, 164, [BEAM[s][0], BEAM[s][0], BEAM[s][1], BEAM[s][2], BEAM[s][3]], .4, 131 + side)
        bar(a, x - 2 + 2 * (x < 9), 146, x + 18 - 2 * (x > 99), 158, METAL[:4] if s == 3 else ramp("2c3c38 48605a 688478 92b0a0") if s == 2 else WALL[1][1:], .2, 133, True)
    # A cross beam with a curtain or chains.
    bar(a, 20, 44, 108, 52, BEAM[s][:4], .3, 134, True)
    if s in (0, 3):
        red = ramp("2a0c24 4c1430 741c38 9c2a40") if s == 0 else ramp("141430 20224a 30346a 464c8c")
        for k in range(4):
            x0 = 24 + k * 20
            m = a.box(x0, 54, x0 + 18, 78 + (k % 2) * 3)
            a.tone(m, np.clip(.6 + .35 * np.sin((a.x - x0) * .55) - (a.y - 54) / 70, 0, .99), red)
    elif s == 2:
        g = np.random.default_rng(135)
        for x in range(26, 104, 9):
            h = g.integers(10, 32)
            a.paint(a.box(x, 54, x + 2, 54 + h), MOSS[1])
            for y in range(58, 54 + h, 7):
                a.paint(np.abs(a.x - x - 1) + np.abs(a.y - y) < 4, MOSS[2])
    else:
        # Folded paper streamers on a rope.
        a.paint(a.box(20, 54, 108, 57) & ((a.x + a.y) % 6 < 4), GOLD[2])
        for x in (28, 46, 76, 94):
            for k in range(4):
                a.paint(a.box(x + k * 2 - 2 * (k % 2) * 2, 58 + k * 6, x + k * 2 - 2 * (k % 2) * 2 + 6, 63 + k * 6), (226 - k * 22, 228 - k * 20, 248 - k * 12))
    return a.im


def thorns(s):
    """Spikes that stick out to the right of a wall."""
    a = Art(26, 96)
    g = np.random.default_rng(140 + s)
    if s == 2:
        for phase, c in ((0, MOSS[0]), (2.4, ramp("2a4a24")[0])):
            line = 5 + 2.5 * np.sin(a.y / 96 * 6 * np.pi + phase)
            a.paint(np.abs(a.x - line) < 4, NAVY)
            a.paint(np.abs(a.x - line) < 2.5, c)
            a.paint((a.x - line > .5) & (a.x - line < 2), MOSS[2])
    elif s == 1:
        bar(a, 1, -4, 6, 100, GOLD, .2, 141)
    else:
        bar(a, 1, -4, 6, 100, METAL, .2, 142)
    for k in range(4):
        y, n = k * 24 + 12, 25 - 3 * (k % 2)
        t = np.clip((a.x - 4) / (n - 4), 0, 1)
        bend = (a.y - y) + (np.sin(t * 2.4) * (3 if k % 2 else -3) if s == 2 else 0)
        half = (8.5 if s != 2 else 7) * (1 - t)**(.7 if s != 2 else .9)
        m = (a.x >= 4) & (a.x < n) & (np.abs(bend) < half + 2)
        a.paint(m, NAVY)
        m = (a.x >= 4) & (a.x < n) & (np.abs(bend) < half + .2)
        # Before the red sky of the keep they are pale steel, and red only at the very tips.
        metal = ramp("0a0814 15122a 262048 8f8cc4 f0ecff") if s == 3 else METAL if s != 2 else ramp("2a4a24 4a6a2c 8a8a3c c8b05c")
        a.tone(m, np.clip(.72 - bend / 17, 0, .99), metal[1:])
        a.tone(m & (t > (.36 if s != 3 else .66)), np.clip(.7 - bend / 14, .3, .99), DANGER)
    return a.im


PIECES = [("Wall", wall, "Repeats from top to bottom. Its window is in the middle, windowY below the top."),
          ("Edge", edge, "The side that can be climbed, for a wall on the left. Repeats from top to bottom."),
          ("Cap", cap, "The roof. It stands out capOver on both sides."),
          ("Foot", foot, "The sill below the wall. It stands out footOver on both sides."),
          ("Gate", gate, "The way in below it. Its last row is the ground."),
          ("Thorns", thorns, "Spikes on a wall on the left. Repeats from top to bottom.")]


def main():
    made = {name: [draw(s) for s in range(4)] for name, draw, _ in PIECES}
    step = max(im[0].shape[0] for im in made.values()) + 4
    width = sum(im[0].shape[1] + 4 for im in made.values())
    sheet = np.zeros((step * 4, width, 4), np.uint8)
    out = ["#pragma once", '#include "Sprites.h"', "// Made by tools/draw_climb.py together with art/Climb.png, at twice the game's size.",
           "namespace blast::climbing", "{", "// The texture's index in the ART list in main.gd.", "inline constexpr int sheet = 10;",
           f"// Each stage has its own row of pieces, stageStep below the last.\ninline constexpr int stageStep = {step};",
           "inline constexpr float capOver = 6, footOver = 3, windowY = 28;"]
    x = 0
    for name, _, note in PIECES:
        h, w = made[name][0].shape[:2]
        for s, im in enumerate(made[name]):
            sheet[s * step:s * step + h, x:x + w] = im
        out += [f"// {note}", f"inline constexpr Tile {name} = {{{x}, 0, {w}, {h}}};"]
        x += w + 4
    Image.fromarray(sheet).save(ROOT / "art/Climb.png", optimize=True)
    (ROOT / "native/ClimbArt.h").write_text("\n".join(out + ["} // namespace blast::climbing", ""]))
    print(sheet.shape)


if __name__ == "__main__":
    main()
