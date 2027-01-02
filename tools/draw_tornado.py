#!/usr/bin/env python3
"""Paints art/Tornado.png at twice the game's size, and writes native/WhirlArt.h: the tornado of the ninja's ultimate.

Run it from anywhere with Python 3, numpy and Pillow. The sheet has the frames of the half behind him, and then those of
the half in front of him. Together they are ribbons of wind and steel that wind round a funnel, and they loop.
Below them is its lightning: arcs that leap out of its side, and coils that run round it.
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
W, H, FRAMES, COLUMNS = 400, 330, 12, 4
TAU = 2 * np.pi
# The ribbons, from deep wind to bright steel. The last is the red of his scarf.
COLORS = [(38, 62, 140), (70, 112, 214), (111, 180, 255), (117, 250, 255), (226, 252, 255), (227, 35, 63)]
rng = np.random.default_rng(8)


def radius(t):
    return 15 + 148 * np.clip(t, 0, 1.1)**1.35


def place(t, turn, phase):
    """Where a point of the funnel is on the sheet: t runs from the ground to the top, turn goes round it."""
    sway = 15 * np.sin(t * 5.5 - phase) * t
    r = radius(t)
    return W / 2 + sway + r * np.cos(turn), H - 22 - t * (H - 78) + r * .2 * np.sin(turn)


ribbons = []
for i in range(64):
    bright = rng.random()
    color = 5 if i % 15 == 7 else 4 if bright > .8 else 3 if bright > .58 else 2 if bright > .33 else 1 if bright > .12 else 0
    ribbons.append(dict(t=(i + rng.random()) / 64, turn=rng.random() * TAU, long=rng.uniform(1.1, 3.1), color=color,
                        thick=rng.uniform(3.2, 7) * (1.3 if color < 3 else .8), speed=1 if i % 3 else 2,
                        rise=rng.uniform(.015, .05)))
ribbons.sort(key=lambda q: q["color"])


def frame(f, front):
    phase = f / FRAMES * TAU
    img = np.zeros((H, W, 4))
    yy, xx = np.mgrid[0:H, 0:W]
    if not front:
        # The body of the wind: dim, and darker towards its middle.
        t = (H - 22 - yy) / (H - 78)
        r = radius(t)
        off = (xx - W / 2 - 15 * np.sin(t * 5.5 - phase) * t) / r
        body = (np.abs(off) < 1) & (t > -.02) & (t < 1)
        streak = np.sin(off * 5 + t * 26 + phase * 2) > .1
        img[body] = (24, 38, 100, 165)
        img[body & streak] = (44, 78, 164, 180)
        img[body & (np.abs(off) > .88)] = (111, 180, 255, 200)
    for q in ribbons:
        s = np.linspace(0, 1, 260)
        turn = q["turn"] + phase * q["speed"] + s * q["long"]
        x, y = place(q["t"] + s * q["rise"], turn, phase)
        keep = np.sin(turn) >= 0 if front else np.sin(turn) < 0
        # A ribbon is thin at its tail, widest near its head, and narrows where it turns away at the sides.
        size = q["thick"] * np.sin(np.pi * s**1.7)**.8 * (.45 + .55 * np.abs(np.sin(turn))) * (.55 + .8 * q["t"])
        alpha = (245 if q["color"] > 2 else 205) if front else 170
        for a, b, h in zip(x[keep], y[keep], size[keep]):
            if h < .35:
                continue
            l, rr, u, d = int(round(a - 1)), int(round(a + 1)), int(round(b - h)), int(round(b + h))
            l, u = max(l, 0), max(u, 0)
            img[u:d + 1, l:rr + 1] = (*COLORS[q["color"]], alpha)
            # The upper edge of a bright ribbon catches the light.
            if front and q["color"] in (2, 3) and h > 1.6:
                img[u:u + 1, l:rr + 1] = (*COLORS[4], alpha)
    return img.astype(np.uint8)


# The lightning has the colours of the storm's in tools/draw_living.py, from its edge to its core.
BOLT = [(75, 53, 200), (74, 120, 245), (111, 216, 255), (191, 234, 255), (255, 255, 255)]
ARC_W, ARC_H, ARCS, STAGES = 200, 280, 8, 3
COIL_W, COIL_H, COILS = 320, 90, 5
RING_H, RINGS = 290, 4


def jag(points, step, bend, g):
    """A crooked line along a smooth one: short uneven steps, thrown to one side and then the other."""
    points = np.array(points, float)
    along = np.concatenate(([0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))))
    n = max(2, int(along[-1] / step))
    at = np.sort(np.concatenate(([0, 1], (np.arange(1, n) + g.uniform(-.34, .34, n - 1)) / n))) * along[-1]
    path = np.stack([np.interp(at, along, points[:, k]) for k in range(2)], 1)
    way = np.gradient(path, axis=0)
    way /= np.hypot(*way.T)[:, None] + 1e-6
    side = g.choice([-1, 1]) * np.where(np.arange(n + 1) % 2, 1, -1) * g.uniform(.35, 1, n + 1) * bend
    side[0] = side[-1] = 0
    return path + np.stack([-way[:, 1], way[:, 0]], 1) * side[:, None]


def strand(v, path, widths):
    """Adds a line to v, which is 1 in the middle of the lightning and 0 at its edge."""
    yy, xx = np.mgrid[0:v.shape[0], 0:v.shape[1]]
    for (a, b), w0, w1 in zip(zip(path[:-1], path[1:]), widths[:-1], widths[1:]):
        d = b - a
        t = np.clip(((xx - a[0]) * d[0] + (yy - a[1]) * d[1]) / max(d @ d, 1e-6), 0, 1)
        far = np.hypot(xx - a[0] - d[0] * t, yy - a[1] - d[1] * t)
        np.maximum(v, 1 - far / np.maximum(w0 + (w1 - w0) * t, .1), out=v)


def shade(v):
    im = np.zeros((*v.shape, 4), np.uint8)
    for k, low in enumerate((0, .2, .36, .5, .66)):
        im[v > low] = (*BOLT[k], 255)
    return im


def arc(i, stage):
    """An arc leaves the left edge near the top, swings out like a slash and comes back in, or whips out into the air."""
    v = np.full((ARC_H, ARC_W), -1.)
    shape, g = np.random.default_rng(60 + i), np.random.default_rng(700 + i * 10 + stage)
    wide, tall = shape.uniform(108, 150), shape.uniform(88, 118)
    loose = i % 4 == 3
    turn = np.radians(np.linspace(-86, 30 if loose else 86, 40))
    mid = ARC_H / 2 + (30 if loose else 0)
    line = np.stack([8 + wide * np.cos(turn)**.8 * (1 + .09 * stage), mid + tall * np.sin(turn)], 1)
    path = jag(line, 19, 7.5 + 1.5 * stage, g)
    n = len(path)
    # Thickest in the middle of the swing, and thinner in each stage.
    size = (9 - 2.3 * stage) * (.42 + .58 * np.sin(np.linspace(.12, .93, n) * np.pi))
    if stage == 2:
        # Only pieces of it are left.
        for a in range(0, n - 2, 4):
            strand(v, path[a:a + 3], size[a:a + 3] * [.6, 1, .4])
    else:
        strand(v, path, size)
    for k in range((5, 4, 2)[stage]):
        # Forks fly on outwards.
        a = path[int(g.uniform(.12, .9) * (n - 1))]
        out = np.array([a[0] - 8, (a[1] - mid) * 1.1])
        out = out / (np.hypot(*out) + 1e-6)
        lean = g.uniform(-.7, .7)
        out = np.array([out[0] * np.cos(lean) - out[1] * np.sin(lean), out[0] * np.sin(lean) + out[1] * np.cos(lean)])
        b = np.clip(a + out * g.uniform(26, 58), (4, 5), (ARC_W - 5, ARC_H - 6))
        fork = jag([a, b], 9, 4, g)
        strand(v, fork, np.linspace(4.4 - stage, 1.1, len(fork)))
        if len(fork) > 3:
            c = fork[2]
            twig = jag([c, np.clip(c + [g.uniform(4, 16), g.choice([-1, 1]) * g.uniform(10, 20)], 4, (ARC_W - 5, ARC_H - 6))], 7, 2.5, g)
            strand(v, twig, np.linspace(2.8, 1, len(twig)))
    return shade(v)


def coil(i):
    """Runs round the front of the funnel, from its left side to its right."""
    v = np.full((COIL_H, COIL_W), -1.)
    g = np.random.default_rng(900 + i)
    turn = np.linspace(np.pi * (1 - .02), np.pi * .02, 40)
    line = np.stack([COIL_W / 2 + 152 * np.cos(turn), 24 + 34 * np.sin(turn) + np.linspace(6, -6, 40)], 1)
    path = jag(line, 20, 6.5, g)
    strand(v, path, 6.4 * (.3 + .7 * np.sin(np.linspace(.05, .95, len(path)) * np.pi)))
    for k in range(4):
        a = path[int(g.uniform(.15, .85) * len(path))]
        fork = jag([a, np.clip(a + [g.uniform(-34, 34), g.choice([-1, 1]) * g.uniform(12, 24)], 4, (COIL_W - 5, COIL_H - 5))], 8, 3.5, g)
        strand(v, fork, np.linspace(3.4, 1, len(fork)))
    return shade(v)


def ring(i):
    """The shock that bursts out when it starts and ends."""
    v = np.full((RING_H, W), -1.)
    g = np.random.default_rng(950 + i)
    turn = np.linspace(0, TAU, 90) + i
    path = jag(np.stack([W / 2 + 176 * np.cos(turn), RING_H / 2 + 118 * np.sin(turn)], 1), 21, 8, g)
    strand(v, path, 4.5 + 2.5 * np.sin(np.linspace(0, TAU * 3, len(path))))
    for k in range(11):
        a = path[int((k + g.random()) / 11 * (len(path) - 1))]
        out = (a - [W / 2, RING_H / 2]) / [176, 118]
        b = np.clip(a + out * g.uniform(-38, 24), 5, (W - 6, RING_H - 6))
        fork = jag([a, b], 9, 4, g)
        strand(v, fork, np.linspace(3.6, 1, len(fork)))
    return shade(v)


rows = FRAMES // COLUMNS
funnels = H * rows * 2
coils = funnels + ARC_H * STAGES
sheet = np.zeros((coils + COIL_H + RING_H, W * COLUMNS, 4), np.uint8)
for i in range(ARCS):
    for stage in range(STAGES):
        y, x = funnels + stage * ARC_H, i * ARC_W
        sheet[y:y + ARC_H, x:x + ARC_W] = arc(i, stage)
for i in range(COILS):
    sheet[coils:coils + COIL_H, i * COIL_W:(i + 1) * COIL_W] = coil(i)
for i in range(RINGS):
    sheet[coils + COIL_H:, i * W:(i + 1) * W] = ring(i)
for front in range(2):
    for f in range(FRAMES):
        y, x = (front * rows + f // COLUMNS) * H, f % COLUMNS * W
        sheet[y:y + H, x:x + W] = frame(f, front)
Image.fromarray(sheet).save(ROOT / "art/Tornado.png", optimize=True)
(ROOT / "native/WhirlArt.h").write_text(f"""#pragma once
#include "Sprites.h"
// Made by tools/draw_tornado.py together with art/Tornado.png. The sheet is drawn at twice the game's size.
namespace blast
{{
// whirlSheet is the texture's index in the ART list in main.gd. The half in front of the ninja comes after the one behind him.
inline constexpr int whirlSheet = 11, funnelFrames = {FRAMES}, funnelColumns = {COLUMNS};
inline constexpr Tile FunnelArt = {{0, 0, {W}, {H}}};
// Lightning that leaps out to the right and back to its left edge: a column for each arc, and a row for each stage as it dies.
inline constexpr Tile ArcArt = {{0, {funnels}, {ARC_W}, {ARC_H}}};
// Lightning that runs round the front of the funnel.
inline constexpr Tile CoilArt = {{0, {coils}, {COIL_W}, {COIL_H}}};
// The shock ring at its start and end.
inline constexpr Tile ShockArt = {{0, {coils + COIL_H}, {W}, {RING_H}}};
inline constexpr int shocks = {RINGS}, arcs = {ARCS}, arcStages = {STAGES}, coils = {COILS};
}} // namespace blast
""")
