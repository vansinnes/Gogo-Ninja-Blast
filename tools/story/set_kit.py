"""The brush of tools/story/sets.py: flat bands of colour inside hard shapes, painted at twice the sheet's size."""
from math import cos, hypot, pi, sin
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

SS = 2


def ramp(*colors):
    return np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in colors], np.float32)


INK = ramp("05041a")[0]
CYAN = ramp("7feaff")[0]
LACQUER = ramp("14051a", "2c0a22", "52102a", "85182f", "b92535", "e24540", "ff7d5c")
DARKRED = ramp("0a0413", "16071c", "2a0b27", "44102f", "651a38", "8c2841", "bd4450")
WOOD = ramp("06051a", "0e0b28", "1a1438", "291f4b", "3b2d60", "54437c")
WARM = ramp("12061a", "260c22", "45162a", "6c2831", "96433a", "c26b46", "ec9f5e")
GOLD = ramp("2e1118", "6a3214", "a8651c", "dc9a33", "ffc95a", "fff0b4")
STONE = ramp("0a0c26", "161b42", "272f62", "3e4a86", "5d6fae", "8ba0d6")
IRON = ramp("07061a", "13122e", "232347", "3a3c68", "5c6290", "9aa6d0")
CLOTH = ramp("1c0418", "3d0820", "6b0c2a", "a01232", "d01f3e", "f0485a")


def field(w, h, sx, sy, seed, octaves=3, wrap=False):
    """Soft noise from 0 to 1. sx and sy are the size of its largest spots."""
    rng, out, total = np.random.default_rng(seed), np.zeros((h, w), np.float32), 0
    for o in range(octaves):
        f = .5 ** o
        nx, ny = max(1, round(w / sx / f)), max(1, round(h / sy / f))
        g = rng.random((ny + 3, nx + 3)).astype(np.float32)
        if wrap:
            g[:, nx:] = g[:, :3]
        im = Image.fromarray(g).resize((w, h), Image.BICUBIC, (1, 1, nx + 1, ny + 1))
        out += f * np.asarray(im)
        total += f
    return np.clip((out / total - .5) * 1.5 + .5, 0, 1)


def band(v, colors):
    return colors[np.clip((v * len(colors)).astype(int), 0, len(colors) - 1)]


class Pic:
    """A picture of w by h sheet pixels. Shapes are given in sheet pixels."""

    def __init__(self, w, h, back=None):
        self.w, self.h = w, h
        self.rgb = np.zeros((h * SS, w * SS, 3), np.float32)
        self.a = np.zeros((h * SS, w * SS), np.float32)
        if back is not None:
            self.rgb[:] = back
            self.a[:] = 1
        self.seed = 0

    def spot(self, points, width=None):
        """The box and mask of a polygon, or of a line of some width."""
        p = np.array(points, float) * SS
        pad = 2 + (width or 0) * SS
        x0, y0 = np.maximum(np.floor(p.min(0) - pad).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(p.max(0) + pad).astype(int), (self.w * SS, self.h * SS))
        if x1 <= x0 or y1 <= y0:
            return None
        im = Image.new("L", (x1 - x0, y1 - y0))
        q = [tuple(r) for r in p - (x0, y0)]
        d = ImageDraw.Draw(im)
        if width is None:
            d.polygon(q, fill=255)
        else:
            d.line(q, fill=255, width=max(1, round(width * SS)), joint="curve")
        m = np.asarray(im) > 0
        ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        return (slice(y0, y1), slice(x0, x1)), m, xs / SS, ys / SS

    def poly(self, points, colors, v=.5, grain=0., along="y", ink=0., wear=0.):
        """v is a number or a function of x and y. grain adds wood grain that runs along x or y."""
        s = self.spot(points)
        if s is None:
            return
        box, m, x, y = s
        self.seed += 1
        value = np.asarray(v(x, y) if callable(v) else v, np.float32) + np.zeros_like(x)
        h, w = m.shape
        if grain:
            long, thin = (900, 7)
            n = field(w, h, *((thin, long) if along == "y" else (long, thin)), 1000 + self.seed, 3, w == self.w * SS)
            value += grain * (n - .5)
        if wear:
            value += wear * (field(w, h, 60, 60, 2000 + self.seed, 4) - .5)
        c = colors if colors.ndim == 1 else band(np.clip(value, 0, .999), colors)
        self.rgb[box][m] = np.broadcast_to(c, (*m.shape, 3))[m]
        self.a[box][m] = 1
        if ink:
            self.line(list(points) + [points[0]], INK, ink)

    def rect(self, x0, y0, x1, y1, colors, v=.5, **kw):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], colors, v, **kw)

    def line(self, points, color, width=1.5, alpha=1., only=False):
        s = self.spot(points, width)
        if s is None:
            return
        box, m, _, _ = s
        if only:
            m = m & (self.a[box] > 0)
        self.rgb[box][m] = self.rgb[box][m] * (1 - alpha) + np.asarray(color) * alpha
        self.a[box][m] = np.maximum(self.a[box][m], alpha)

    def disc(self, x, y, rx, ry, colors, v=.5, **kw):
        t = np.linspace(0, 2 * pi, 72, endpoint=False)
        self.poly(np.stack([x + rx * np.cos(t), y + ry * np.sin(t)], 1), colors, v, **kw)

    def ball(self, x, y, r, colors, ink=1.5, squash=1.):
        """A round stud, lit from the top left."""
        self.disc(x, y, r + ink, r * squash + ink, INK)
        self.disc(x, y, r, r * squash, colors,
                  lambda a, b: .98 - .78 * np.hypot(a - x + r * .38, (b - y + r * .42) / squash) / (1.45 * r))

    def grid(self):
        y, x = np.mgrid[0:self.h * SS, 0:self.w * SS].astype(np.float32)
        return x / SS, y / SS

    def light(self, amount, color, mode="add", levels=6, rough=.12, size=90, seed=5, wrap=False):
        """Light in flat steps. amount is a field from 0 to 1, the steps have rough edges."""
        n = field(self.w * SS, self.h * SS, size, size * .6, seed, 4, wrap)
        q = np.ceil(np.clip(amount + (amount > .01) * rough * (n - .5), 0, 1) * levels - .35) / levels
        q = np.clip(q, 0, 1)[..., None]
        if mode == "add":
            self.rgb += np.asarray(color) * q * (self.a[..., None] > 0)
        else:  # Towards a tint of the picture itself.
            self.rgb *= 1 + (np.asarray(color) - 1) * q
        np.clip(self.rgb, 0, 255, self.rgb)

    def paste(self, im, x, y, alpha=1.):
        """im is float h by w by 4 in sheet pixels, with alpha from 0 to 1."""
        im = big(im)
        x, y = round(x * SS), round(y * SS)
        h, w = im.shape[:2]
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, self.w * SS), min(y + h, self.h * SS)
        if x1 <= x0 or y1 <= y0:
            return
        part, box = im[y0 - y:y1 - y, x0 - x:x1 - x], (slice(y0, y1), slice(x0, x1))
        a = part[..., 3:] * alpha
        b = self.a[box][..., None]
        out = a + b * (1 - a)
        self.rgb[box] = (part[..., :3] * a + self.rgb[box] * b * (1 - a)) / np.maximum(out, 1e-4)
        self.a[box] = out[..., 0]

    def rim(self, color, dx, dy, width=1.5, alpha=.8):
        """Light on the edges that face dx, dy."""
        a = self.a > .5
        lit = np.zeros_like(a)
        for k in range(1, int(width * SS) + 1):
            lit |= a & ~nd.shift(a, (-dy * k, -dx * k), order=0, mode="nearest")
        self.rgb[lit] = self.rgb[lit] * (1 - alpha) + np.asarray(color) * alpha

    def done(self):
        """Back to the sheet's size, as float h by w by 4."""
        a = self.a[..., None]
        pre = np.concatenate([self.rgb * a, a], 2).reshape(self.h, SS, self.w, SS, 4).mean((1, 3))
        pre[..., :3] /= np.maximum(pre[..., 3:], 1e-4)
        return pre


def big(im):
    return im.repeat(SS, 0).repeat(SS, 1)


def smooth(im, scale, k=28, sig=.75, seed=3):
    """Redraws pixel art as flat areas of k colours with smooth borders, scale times as large. Like tools/draw_title.py."""
    im = np.asarray(im.convert("RGBA"), np.float32)
    a, rgb = im[..., 3] > 128, im[..., :3]
    space = lambda c: np.sqrt(c / 255) @ np.array([[.6, 1, -.35], [.75, -1, -.35], [.15, 0, .7]], np.float32)
    x = space(rgb)
    rng = np.random.default_rng(seed)
    s = x[a]
    s = s[rng.choice(len(s), min(len(s), 20000))]
    c = [s[0]]
    d = ((s - c[0]) ** 2).sum(1)
    for _ in range(k - 1):
        c.append(s[rng.choice(len(s), p=d / d.sum())])
        d = np.minimum(d, ((s - c[-1]) ** 2).sum(1))
    c = np.array(c)
    for _ in range(18):
        near = ((s[:, None] - c) ** 2).sum(2).argmin(1)
        for j in range(k):
            if (near == j).any():
                c[j] = s[near == j].mean(0)
    names = np.concatenate([((r[:, :, None] - c) ** 2).sum(3).argmin(2) for r in np.array_split(x, 12)])
    names[~a] = k
    h, w = names.shape
    size = (round(w * scale), round(h * scale))
    up = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize(size, Image.BICUBIC))
    best, out = np.full(size[::-1], -1, np.float32), np.zeros((*size[::-1], 4), np.float32)
    second, other = best.copy(), out.copy()
    for j in range(k + 1):
        m = (names == j).astype(np.float32)
        if m.sum() < 2:
            continue
        g = up(nd.gaussian_filter(m, sig))
        col = np.zeros(4, np.float32)
        if j < k:
            col = np.append(rgb[names == j].mean(0), 1)
        t, u = g > best, (g > second) & (g <= best)
        second = np.where(t, best, np.where(u, g, second))
        other = np.where(t[..., None], out, np.where(u[..., None], col, other))
        best = np.where(t, g, best)
        out = np.where(t[..., None], col, out)
    gap = best - second
    gy, gx = np.gradient(gap)
    mixed = np.clip(.5 + gap / (np.hypot(gx, gy) + 1e-4) * .6, .5, 1)[..., None]
    pa, pb = out[..., 3:] * mixed, other[..., 3:] * (1 - mixed)
    alpha = pa + pb
    return np.concatenate([(out[..., :3] * pa + other[..., :3] * pb) / np.maximum(alpha, 1e-4), alpha], 2)


def remap(im, colors, gain=1., lift=0., warp=None):
    """The same picture in another ramp, chosen by brightness."""
    v = im[..., :3] @ np.array([.35, .45, .2], np.float32) / 255 * gain + lift
    t = np.clip(v, 0, .999) * (len(colors) - 1)
    i = t.astype(int)
    f = np.round((t - i) * 3)[..., None] / 3
    out = im.copy()
    out[..., :3] = colors[i] * (1 - f) + colors[np.minimum(i + 1, len(colors) - 1)] * f
    return out


def over(a, b):
    """b in front of a."""
    t = b[..., 3:]
    alpha = t + a[..., 3:] * (1 - t)
    return np.concatenate([(b[..., :3] * t + a[..., :3] * a[..., 3:] * (1 - t)) / np.maximum(alpha, 1e-4), alpha], 2)


def image(im):
    """To a PNG, with the colours bled into clear pixels near the edges."""
    a = im[..., 3]
    rgb = im[..., :3].copy()
    if a.min() < .999:
        clear = a < .02
        near = nd.distance_transform_edt(clear, return_indices=True)
        idx = near[1]
        bled = rgb[idx[0], idx[1]]
        use = clear & (near[0] < 5)
        rgb[clear] = 0
        rgb[use] = bled[use]
    return Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).round().astype(np.uint8), "RGBA")
