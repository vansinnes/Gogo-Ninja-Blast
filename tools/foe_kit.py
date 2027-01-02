"""What the enemies' drawings in tools/foes share: the ninja's brush, a strip of frames, and a contact sheet.

Art pixels are half a game unit. Everybody faces right. x points that way, y points down, and (0, 0) is the
ground between the feet, or the middle of whatever flies.
"""
from dataclasses import dataclass
import numpy as np
from PIL import Image
from draw_ninja import (Canvas, ramp, pt, mix, grow, joint, turn, spline, INK, RIM, LIGHT,  # noqa: F401
                        CLOTH, FAR, STEEL, FARSTEEL, RED, FARRED, GOLD, BLADE, LACQUER)


@dataclass
class Strip:
    """Frames of one move. They share one size, with (0, 0) of the drawing at ox, oy in each."""
    name: str
    frames: list  # Of uint8 arrays, h by w by 4, with alpha 0 or 255.
    ox: int
    oy: int


def crop(name, frames, ox, oy, pad=1):
    """A strip cut down to what its frames use, with a clear border so neighbours never bleed in."""
    used = np.any([f[:, :, 3] > 0 for f in frames], 0)
    ys, xs = np.where(used.any(1))[0], np.where(used.any(0))[0]
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    assert y0 and x0 and y1 < used.shape[0] and x1 < used.shape[1], f"{name} runs off its canvas"
    return Strip(name, [np.pad(f[y0:y1, x0:x1], ((pad, pad), (pad, pad), (0, 0))) for f in frames],
                 int(ox - x0 + pad), int(oy - y0 + pad))


def preview(strips, path, scale=3, back=(44, 46, 84)):
    """Every strip on its own row, enlarged, for looking at while drawing."""
    width = max(s.frames[0].shape[1] * len(s.frames) for s in strips)
    sheet = Image.new("RGBA", (width, sum(s.frames[0].shape[0] for s in strips)), (*back, 255))
    y = 0
    for s in strips:
        h, w = s.frames[0].shape[:2]
        for i, f in enumerate(s.frames):
            sheet.alpha_composite(Image.fromarray(f), (i * w, y))
        y += h
    sheet.resize((sheet.width * scale, sheet.height * scale), 0).save(path)
