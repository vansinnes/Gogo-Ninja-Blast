#!/usr/bin/env python3
"""Paints art/Tornado.png at twice the game's size, and writes native/WhirlArt.h: the tornado of the ninja's ultimate.

Run it from anywhere with Python 3, numpy and Pillow. The sheet has the frames of the half behind him, and then those of
the half in front of him. Together they are ribbons of wind and steel that wind round a funnel, and they loop.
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


rows = FRAMES // COLUMNS
sheet = np.zeros((H * rows * 2, W * COLUMNS, 4), np.uint8)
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
}} // namespace blast
""")
