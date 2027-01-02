#!/usr/bin/env python3
"""Packs the enemies drawn in tools/foes into art/Enemies.png, and writes native/Foes.h.

Run it from anywhere with Python 3, numpy and Pillow. Each file in tools/foes draws one enemy. Art pixels are
half a game unit.
"""
from importlib import import_module
from pathlib import Path
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
FILES = ["guard", "caster", "wisp", "brute", "drone", "runner", "crow", "bursts"]
WIDTH = 2048


def main():
    strips = [s for name in FILES for s in import_module("foes." + name).strips()]
    at, x, y, tall = {}, 0, 0, 0
    # Tall strips first, side by side in rows.
    for s in sorted(strips, key=lambda s: -s.frames[0].shape[0]):
        h, w = s.frames[0].shape[:2]
        if x + w * len(s.frames) > WIDTH:
            x, y, tall = 0, y + tall, 0
        at[s.name] = x, y
        x, tall = x + w * len(s.frames), max(tall, h)
    sheet = np.zeros((y + tall, WIDTH, 4), np.uint8)
    out = ["#pragma once", '#include "Sprites.h"',
           "// Made by tools/draw_enemies.py together with art/Enemies.png. Change the drawings in tools/foes.", "namespace blast", "{",
           "// That texture's index in the ART list in main.gd.", "inline constexpr int foeSheet = 4;",
           "// Frames of one move, side by side. Sizes are in art pixels, which are half a game unit. All face right.", "struct Reel",
           "{", "    Tile art; // The first frame.", "    int frames;",
           "    int x, y; // Where each frame has the ground between the feet, or the middle of what flies.", "};"]
    for s in strips:
        h, w = s.frames[0].shape[:2]
        x, y = at[s.name]
        for i, f in enumerate(s.frames):
            sheet[y:y + h, x + i * w:x + i * w + w] = f
        out.append(f"inline constexpr Reel {s.name} = {{{{{x}, {y}, {w}, {h}}}, {len(s.frames)}, {s.ox}, {s.oy}}};")
    Image.fromarray(sheet).save(ROOT / "art/Enemies.png", optimize=True)
    (ROOT / "native/Foes.h").write_text("\n".join(out + ["} // namespace blast", ""]))
    print(len(strips), "strips", sheet.shape)


if __name__ == "__main__":
    main()
