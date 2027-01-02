#!/usr/bin/env python3
"""Draws the Oni King and the old master for the opening story: art/StoryKing.png, art/StoryMaster.png,
art/StoryClose.png and story/king_art.gd.

Run: python3 tools/story/king.py . from the project folder, with Python 3, numpy and Pillow.
The king is put together from the parts of art/Boss.png, at twice its size. The master and the boy are posed from a
small skeleton with the ninja's brush, in tools/draw_ninja.py. The close-ups are painted with smooth shapes.
"""
import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from draw_ninja import ramp, pt, mix, joint  # noqa: E402

# ---- The king ----------------------------------------------------------------------------------------------------
# Every pixel of the boss art becomes a palette number. These are the art's colours and what they turn into, as in
# tools/draw_entrance.py.
KING = [((2, 0, 6), (5, 1, 12)), ((5, 6, 35), (13, 9, 46)), ((46, 4, 29), (50, 4, 40)), ((12, 13, 60), (21, 17, 70)),
        ((86, 3, 43), (88, 7, 54)), ((24, 25, 84), (33, 27, 96)), ((58, 23, 61), (66, 20, 76)), ((37, 39, 112), (46, 42, 126)),
        ((137, 4, 47), (132, 8, 54)), ((89, 49, 74), (92, 36, 84)), ((193, 6, 60), (184, 10, 64)), ((136, 73, 65), (138, 66, 84)),
        ((52, 73, 152), (34, 66, 176)), ((234, 19, 70), (238, 24, 84)), ((172, 103, 74), (180, 96, 96)),
        ((119, 102, 133), (112, 84, 140)), ((73, 128, 199), (58, 120, 222)), ((205, 133, 90), (214, 122, 104)),
        ((43, 189, 235), (86, 194, 246)), ((238, 161, 96), (238, 148, 110)), ((250, 190, 126), (250, 178, 128)),
        ((159, 175, 249), (166, 166, 252)), ((144, 243, 252), (164, 236, 255)), ((240, 248, 254), (222, 240, 255))]
CLEAR = len(KING)
PINK, MAUVE, BLACK, CYAN = CLEAR + 1, CLEAR + 2, 0, 18
COL = np.array([k[1] for k in KING] + [(0, 0, 0), (250, 78, 172), (178, 40, 132)], float)
W, H, PX, PY = 640, 420, 330, 400  # The space the parts share, in pixels of the boss art, and the ground between his feet.
boss = Image.open(ROOT / "art/Boss.png").convert("RGBA")


def shift(m, dx, dy):
    """The value that lies dx, dy away, empty past the border."""
    o = np.zeros_like(m)
    h, w = m.shape[:2]
    o[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)] = m[max(dy, 0):h - max(-dy, 0), max(dx, 0):w - max(-dx, 0)]
    return o


def scale2x(l):
    p = np.pad(l, 1, mode="edge")
    a, b, c, d = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1]
    o = l.repeat(2, 0).repeat(2, 1)
    o[0::2, 0::2] = np.where((c == a) & (c != d) & (a != b), a, l)
    o[0::2, 1::2] = np.where((a == b) & (a != c) & (b != d), b, l)
    o[1::2, 0::2] = np.where((d == c) & (d != b) & (c != a), c, l)
    o[1::2, 1::2] = np.where((b == d) & (b != a) & (d != c), d, l)
    return o


def frame(x, y, w, h, ox, oy, dx=0, dy=0, sword=False):
    """One picture of the boss as palette numbers, four times enlarged, without the dark line around him."""
    im = np.zeros((H, W, 4), np.uint8)
    im[PY + oy + dy:PY + oy + dy + h, PX + ox + dx:PX + ox + dx + w] = np.array(boss.crop((x, y, x + w, y + h)))
    solid = im[..., 3] > 128
    src = np.array([k[0] for k in KING], float)
    l = ((im[..., None, :3].astype(float) - src)**2).sum(-1).argmin(-1)
    l[~solid] = CLEAR
    edge = solid & ~(shift(solid, 1, 0) & shift(solid, -1, 0) & shift(solid, 0, 1) & shift(solid, 0, -1))
    l[edge & (im[..., :3].sum(2) < 150)] = CLEAR
    l[374:392, 285:372] = CLEAR  # The shadow under his apron.
    l[394:] = np.where(l[394:] == CYAN, BLACK, l[394:])
    return scale2x(scale2x(l))


def inside(points):
    """The part of the 4x space within a polygon, given in pixels of the boss art."""
    m = Image.new("1", (W * 4, H * 4))
    ImageDraw.Draw(m).polygon([(4 * x, 4 * y) for x, y in points], fill=1)
    return np.array(m)


def part(l, points):
    return np.where(inside(points), l, CLEAR)


def moved(l, dx=0, dy=0, turn=0., about=(0, 0), size=1., flip=False):
    """Turned by turn degrees clockwise and resized about a point, then moved. flip mirrors top and bottom first."""
    Y, X = np.mgrid[0:H * 4, 0:W * 4]
    x, y = (X + .5) / 4 - about[0] - dx, (Y + .5) / 4 - about[1] - dy
    c, s = cos(radians(turn)), sin(radians(turn))
    u, v = (x * c + y * s) / size, (-x * s + y * c) / size
    if flip:
        u = -u
    u, v = np.floor((u + about[0]) * 4).astype(int), np.floor((v + about[1]) * 4).astype(int)
    ok = (u >= 0) & (v >= 0) & (u < W * 4) & (v < H * 4)
    o = np.full(l.shape, CLEAR)
    o[ok] = l[v[ok], u[ok]]
    return o


def over(base, top, ink=3):
    """Lays one part over another, with a dark line where they meet."""
    m = top != CLEAR
    halo = np.array(Image.fromarray(m).convert("L").filter(ImageFilter.MaxFilter(2 * ink + 1))) > 0
    o = np.where(halo & (base != CLEAR), BLACK, base)
    return np.where(m, top, o)


def limb(a, b, ra, rb, bands=(1, 3, 5, 7), folds=0.):
    """A round limb of dark cloth, lit from the upper right, in the 4x space."""
    Y, X = np.mgrid[0:H * 4, 0:W * 4] / 4.
    a, b = pt(*a), pt(*b)
    d = b - a
    n = max(hypot(*d), .01)
    px, py = X - a[0], Y - a[1]
    t = np.clip((px * d[0] + py * d[1]) / n**2, 0, 1)
    r = ra + (rb - ra) * t
    ex, ey = (px - t * d[0]) / r, (py - t * d[1]) / r
    shade = .42 + .42 * (.35 * ex - .8 * ey)
    along, across = (px * d[0] + py * d[1]) / n, (py * d[0] - px * d[1]) / n
    if folds:
        shade = shade - folds * (np.sin(along * .55 + across * .22) > .72)
    lab = np.array(bands)[np.clip((shade * 4).astype(int), 0, 3)]
    return np.where(ex * ex + ey * ey <= 1, lab, CLEAR)


IDLE = frame(455, 385, 458, 245, -293, -242)
RAISE = frame(587, 0, 293, 380, -135, -377)
BACK = frame(456, 899, 460, 242, -288, -239)
CHEST = frame(918, 899, 452, 242, -300, -239)

# His great sword, standing upright with the edge to the left. The hand that hides the foot of the blade is gone.
GUARD = (224, 268)
SWORD = over(moved(part(RAISE, [(206, 10), (233, 10), (233, 232), (206, 232)]), 0, 32),
             part(RAISE, [(206, 262), (239, 262), (239, 278), (234, 279), (233, 372), (217, 372), (216, 279), (206, 279)]), 2)
BLADE = part(SWORD, [(200, 30), (240, 30), (240, 262), (200, 262)])
SWORD_SIZE = .92
# The forearm with the closed gauntlet. It points left.
FIST = (323, 273)
FOREARM = part(CHEST, [(310, 274), (315, 262), (322, 258), (360, 252), (372, 256), (375, 275), (372, 288), (350, 289), (330, 290), (316, 284)])
GAUNTLET = part(CHEST, [(310, 274), (315, 262), (322, 258), (339, 257), (345, 268), (343, 284), (330, 290), (316, 284)])
PAD = part(IDLE, [(288, 219), (286, 240), (262, 274), (246, 276), (229, 284), (226, 274), (250, 228)])
# The left hip plate, whole. The sword hides its outer end in every picture, so that is a copy of what is next to it.
PLATE = part(RAISE, [(234, 299), (262, 299), (286, 318), (286, 330), (276, 349), (234, 338)])
HIP = np.where(PLATE == CLEAR, part(moved(PLATE, -11, 0), [(231, 302), (240, 302), (240, 342), (219, 342), (222, 322)]), PLATE)
HIP = moved(HIP, 3, 1)
GRIP = (163, 196)  # Where his hand closes, in all poses in which he holds the master.


def bare(l, dx, dy, edge):
    """A picture of him without the arm on the left and without the sword. edge is the left side of his body."""
    o = l.copy()
    o[inside([(0, edge[0][1])] + edge + [(edge[-1][0], 300 + dy), (0, 300 + dy)])] = CLEAR
    o[:, :205 * 4] = CLEAR
    o[inside([(0, 295), (246 + dx, 295), (246 + dx, 334 + dy), (221 + dx, 335 + dy), (221 + dx, 350), (0, 350)])] = CLEAR
    hip = moved(HIP, dx, dy)
    zone = inside([(215 + dx, 300 + dy), (292 + dx, 300 + dy), (292 + dx, 334 + dy), (274 + dx, 350 + dy), (246 + dx, 336 + dy), (215 + dx, 336 + dy)])
    o = np.where(hip != CLEAR, hip, np.where(zone & (o != CLEAR), BLACK, o))
    o[inside([(0, 280), (edge[-1][0], 280), (edge[-1][0], 299 + dy), (272 + dx, 303 + dy), (256 + dx, 304 + dy), (240 + dx, 308 + dy), (229 + dx, 316 + dy), (226 + dx, 324 + dy), (0, 324 + dy)])] = CLEAR
    # The handle lay across his belt here.
    zone = inside([(286 + dx, 302 + dy), (388 + dx, 292 + dy), (392 + dx, 305 + dy), (388 + dx, 313 + dy), (288 + dx, 322 + dy)])
    fill = moved(RAISE, dx + 3, dy)
    Y, X = np.mgrid[0:H * 4, 0:W * 4] / 4.
    fill = np.where(inside([(330 + dx, 270), (373 + dx, 270), (373 + dx, 332 + dy), (330 + dx, 332 + dy)]),
                    np.where(np.sin((X - dx) * .5 + (Y - dy) * .18) > .55, 1, BLACK), fill)
    o = np.where(zone, np.where(fill == CLEAR, BLACK, fill), o)
    return o


def sword(l, fist, turn, along=24, mirror=False, part=None):
    """Puts the sword in a hand at fist. turn is clockwise from upright, along how far the guard is from the hand."""
    a = radians(turn)
    at = pt(*fist) + pt(sin(a), -cos(a)) * along * SWORD_SIZE
    s = moved(SWORD if part is None else part, at[0] - GUARD[0], at[1] - GUARD[1], turn, GUARD, SWORD_SIZE, mirror)
    tip = at + pt(sin(a), -cos(a)) * 212 * SWORD_SIZE
    return over(l, s), tip


def reach(l, shoulder, grip=GRIP, turn=14., size=1.08, pad=62.):
    """The arm that holds the master: cloth, forearm, and the shoulder plate lifted over it. Also gives the hand alone."""
    turned = lambda p: moved(p, grip[0] - FIST[0], grip[1] - FIST[1], turn, FIST, size)
    a = radians(turn)
    elbow = pt(*grip) + pt(cos(a), sin(a)) * 53 * size
    l = over(l, limb(elbow, shoulder, 15, 20, folds=.22))
    l = over(l, turned(FOREARM))
    l = over(l, moved(PAD, shoulder[0] - 280, shoulder[1] - 246, pad, (283, 236), 1.1))
    return l, turned(GAUNTLET)


def wave(l, amount, edge=440):
    """The torn ends of his banner blow a little."""
    o = l.copy()
    for x in range(edge * 4, W * 4):
        k = min(1, (x / 4 - edge) / 40)
        o[:, x] = np.roll(l[:, x], round(amount * 4 * k * sin(x / 40 + amount)))
    return o


def light(l, left, right):
    """Eclipse light on his left edges, cold light on his right ones."""
    full = l != CLEAR
    o = l.copy()

    def near(n, dx, dy):
        m = np.zeros_like(full)
        for t in range(1, n + 1):
            m |= ~shift(full, round(dx * t), round(dy * t))
        return m & full
    o[near(right, 1, -.45)] = CYAN
    o[near(left + 1, -1, -.5)] = MAUVE
    o[near(left, -1, -.5)] = PINK
    return o


def render(l, size=2., rim=(3, 2)):
    """From the 4x space to the sheet: each pixel takes the colour that covers most of it. Then the rim light."""
    w, h = round(W * size), round(H * size)
    best, out = np.full((h, w), -1.), np.full((h, w), CLEAR)
    for k in np.unique(l):
        m = Image.fromarray(((l == k) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.7))
        v = np.array(m.convert("F").resize((w, h), Image.BOX))
        t = v > best
        best[t], out[t] = v[t], k
    lit = light(out, *rim)
    return np.dstack([COL[lit], (lit != CLEAR) * 255.]).astype(np.uint8)


LABELS = []  # The first frame of the thrust and its hand, for the silhouettes.


def king():
    """Every frame with the same size and pivot, the hands that go in front of the master, and where things are."""
    s = lambda p: (round((p[0] - PX) * 2), round((p[1] - PY) * 2))
    reels, hands, facts = {}, {}, {}

    def add(name, l, hand=None, tip=None, grip=None):
        reels.setdefault(name, []).append(render(l))
        if hand is not None:
            hands.setdefault(name + "Hand", []).append(render(hand))
            facts.setdefault("GRIP", {}).setdefault(name, []).append(s(grip))
        if tip is not None:
            facts.setdefault("TIP", {}).setdefault(name, []).append(s(tip))

    add("Stand", IDLE, tip=(37, 183 + 158))
    fist = part(RAISE, [(329, 300), (343, 285), (366, 290), (367, 300), (363, 318), (338, 318), (330, 312)])
    hold = bare(IDLE, 0, 0, [(290, 222), (286, 240), (281, 256), (280, 272), (283, 288), (286, 300)])
    hold = over(hold, moved(part(RAISE, [(343, 285), (350, 266), (366, 260), (386, 280), (384, 296), (367, 300), (363, 318), (338, 318), (328, 300)]), 6, 0), 2)
    fist = moved(fist, 6, 0)
    for i in range(2):
        l, tip = sword(wave(hold, i * 2), (353, 303), 111, 22, True)
        l = over(l, fist, 2)
        g = (GRIP[0], GRIP[1] + i * 1.5)
        l, hand = reach(l, (277, 242), g)
        add("Hold", l, hand, tip, g)
    back = bare(BACK, 3, 3, [(300, 225), (296, 240), (291, 262), (290, 285), (290, 303)])
    pad = moved(part(RAISE, [(341, 219), (347, 207), (395, 205), (428, 262), (405, 250), (370, 262)]), 19, 3)
    back = np.where(pad != CLEAR, pad, back)
    arm = part(BACK, [(363, 222), (372, 211), (386, 211), (396, 222), (406, 250), (404, 268), (390, 276), (373, 272), (376, 252), (367, 242)])
    knuckles = part(BACK, [(363, 222), (372, 211), (386, 211), (395, 222), (394, 238), (378, 249), (367, 242)])
    for i in range(2):
        move = (4 + i * 5, 26 - i * 2)
        l = over(back, moved(arm, *move))
        l, hand = reach(wave(l, i * 2), (292, 242), GRIP)
        l, tip = sword(l, (380 + move[0], 230 + move[1]), -80, 24)
        l = over(l, moved(knuckles, *move), 2)
        add("DrawBack", l, hand, tip, GRIP)
    chest = bare(CHEST, -5, 3, [(272, 225), (270, 240), (268, 262), (268, 285), (270, 303)])
    for i in range(2):
        l = over(chest, moved(FOREARM, -12 - i * 2, 2))
        l, hand = reach(wave(l, 3 - i * 3), (262, 242), GRIP)
        l, tip = sword(l, (313 - i * 2, 275), -71, 24)
        blade = sword(np.full_like(l, CLEAR), (313 - i * 2, 275), -71, 24, part=BLADE)[0]
        l = over(l, moved(GAUNTLET, -12 - i * 2, 2), 2)
        add("Thrust", l, hand, tip, GRIP)
        LABELS[:] = LABELS or [l, hand, blade]
    l, tip = sword(hold, (353, 303), 111, 22, True)
    l = over(l, fist, 2)
    l, _ = reach(l, (277, 246), (180, 250), -6, 1.1, 42)
    for k, (dx, dy) in enumerate(((-20, 10), (-22, 1), (-21, -8), (-4, -16))):
        # The fingers of the open hand.
        a = pt(178, 250) + pt(dx * .35, dy * .9)
        m = a + pt(dx * .6, dy * .25 + 1)
        l = over(l, limb(a, m, 5, 4.4), 2)
        l = over(l, limb(m, m + pt(dx * .5, dy * .1 + 5), 4.3, 3.2), 2)
    add("Drop", l, tip=tip)
    for x, y, w, h, ox, oy in ((1374, 653, 457, 243, -296, -240), (457, 653, 456, 244, -295, -241), (0, 899, 454, 243, -296, -240), (1374, 653, 457, 243, -296, -240)):
        add("Leave", moved(frame(x, y, w, h, ox, oy), about=(PX, PY), flip=True))
    return reels, hands, facts


# ---- Smooth shapes, for the master, the boy and the close-ups -----------------------------------------------------
INK = (9, 8, 28)
COLD, WARM = (128, 226, 255), (255, 92, 150)
SKIN = [(82, 40, 56), (156, 92, 92), (218, 160, 134), (246, 208, 178)]
HAIR = [(84, 92, 148), (150, 164, 206), (214, 226, 244), (252, 254, 255)]
ROBE = [(36, 40, 84), (66, 78, 128), (112, 132, 178), (168, 192, 222)]
SASH = [(64, 8, 36), (122, 16, 46), (186, 30, 58), (236, 66, 76)]
BEAD = [(54, 22, 34), (116, 50, 44), (190, 104, 62), (250, 206, 140)]
WOOD = [(72, 36, 34), (128, 74, 50), (190, 124, 76), (236, 184, 124)]
SUIT = [(14, 13, 38), (30, 28, 68), (50, 48, 104), (82, 80, 150)]


def smooth(points, closed=True, n=10):
    """A curve through the points. A point given twice in a row is a corner."""
    p = [np.array(q, float) for q in points]
    m = len(p)
    at = (lambda i: p[i % m]) if closed else (lambda i: p[min(max(i, 0), m - 1)])
    out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        if (b == c).all():
            continue
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


class Paint:
    """Draws shapes with an ink line at twice the final size. Coordinates are final pixels from ox, oy."""
    S = 2

    def __init__(self, w, h, ox=0, oy=0, ink=2.5):
        self.w, self.h, self.ox, self.oy, self.ink = w, h, ox, oy, ink
        self.rgb = np.zeros((h * self.S, w * self.S, 3), np.uint8)
        self.a = np.zeros((h * self.S, w * self.S), bool)
        self.last = self.a.copy()
        self.move = lambda p: p

    def place(self, turn=0., at=(0, 0), size=1., flip=False):
        """What is drawn from now on is mirrored, resized, turned clockwise and moved."""
        c, s, f = cos(radians(turn)), sin(radians(turn)), -1 if flip else 1
        self.move = lambda p: np.array([(f * x * size * c - y * size * s + at[0], f * x * size * s + y * size * c + at[1]) for x, y in p])
        self.size = size

    size = 1.

    def mask(self, points):
        m = Image.new("1", (self.w * self.S, self.h * self.S))
        q = (self.move(points) + (self.ox, self.oy)) * self.S
        ImageDraw.Draw(m).polygon([tuple(v) for v in q], fill=1)
        return np.array(m)

    def lay(self, m, color, ink=True):
        if ink:
            r = max(1, round(self.ink * self.S * min(self.size, 1)))
            near = spread(m, r)
            self.rgb[near & self.a & ~m] = INK
        self.rgb[m] = color
        self.a |= m
        self.last = m

    def blob(self, points, color, ink=True, closed=True):
        self.lay(self.mask(smooth(points)), color, ink)
        return self.last

    def tone(self, points, color, within=None):
        """A patch of light or shadow on the last shape."""
        m = self.mask(smooth(points)) & (self.last if within is None else within)
        self.rgb[m] = color

    def strip(self, points, wide):
        line = smooth(points, False)
        t = np.linspace(0, len(wide) - 1, len(line))
        r = np.interp(t, range(len(wide)), wide)
        d = np.gradient(line, axis=0)
        side = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), .01)[:, None] * r[:, None]
        return np.concatenate([line + side, (line - side)[::-1]])

    def limb(self, points, wide, color, ink=True):
        """A bent, tapering shape along points, half as wide as the numbers in wide say."""
        self.lay(self.mask(self.strip(points, wide)), color, ink)
        return self.last

    def line(self, points, wide, color, within=None):
        m = self.mask(self.strip(points, wide)) & (self.last if within is None else within)
        self.rgb[m] = color

    def dot(self, x, y, rx, ry, color, ink=True):
        a = np.linspace(0, 2 * pi, 28)[:-1]
        self.lay(self.mask(np.stack([x + rx * np.cos(a), y + ry * np.sin(a)], 1)), color, ink)
        return self.last

    def finish(self, left=COLD, right=WARM, rim=2.5, outline=2., up=.7):
        """Rim light on both sides, a dark outline, and smooth edges."""
        full, rgb = self.a, self.rgb.copy()
        for colour, way, n in ((right, 1, rim * .8), (left, -1, rim)):
            if colour is None:
                continue
            m = np.zeros_like(full)
            for t in range(1, round(n * self.S) + 1):
                m |= ~shift(full, way * t, -round(up * t))
            rgb[m & full] = colour
        edge = spread(full, round(outline * self.S)) if outline else full
        rgb[edge & ~full] = INK
        flat = np.dstack([rgb * (edge[..., None]), edge * 255]).astype(np.uint8)
        return shrink(flat, self.S)


def spread(m, r):
    """Grows a mask by r pixels, rounded."""
    f = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r * .62))
    return np.array(f) > 255 * .055


def shrink(im, s):
    h, w = im.shape[:2]
    q = im.astype(float).reshape(h // s, s, w // s, s, 4)
    a = q[..., 3:].sum((1, 3))
    rgb = (q[..., :3] * q[..., 3:]).sum((1, 3)) / np.maximum(a, 1)
    return np.dstack([rgb, a / (s * s)]).round().clip(0, 255).astype(np.uint8)


def sage(p, near_leg, far_leg, near_arm, far_arm, beard, head=(0, 0, 0), eye="open", sway=0., beads=0., tied=None, hold=None):
    """The master, facing right. (0, 0) is his neck and his hip is at (-3, 92).

    Legs are knee and ankle, arms are elbow and hand, beard is two points, and head is a move and a turn.
    """
    place = p.move
    hip = pt(-3, 92)

    def foot(a, k, shade):
        d = pt(*a) - pt(*k)
        t = atan2(d[1], d[0]) - pi / 2
        q = lambda x, y: (a[0] + cos(t) * x - sin(t) * y, a[1] + sin(t) * x + cos(t) * y)
        p.limb([k, a], [10, 6.5], SKIN[1 + shade])
        p.line([mix(pt(*k), pt(*a), .1) - (5, 0), q(-6, 0)], [3, 3], SKIN[shade])
        p.blob([q(-8, -5), q(7, -5), q(12, 4), q(26, 8), q(28, 13), q(-9, 13), q(-11, 4)], HAIR[1 + shade])
        p.tone([q(-12, 6), q(30, 9), q(30, 15), q(-12, 15)], HAIR[shade])
        p.limb([q(-12, 15), q(28, 15)], [2.4, 2.4], WOOD[1 + shade])
        p.line([q(8, 0), q(14, 12)], [1.6, 1.6], SASH[2])

    def arm(s, e, h, shade, sleeve=1.):
        s, e, h = pt(*s), pt(*e), pt(*h)
        d = (h - e) / max(hypot(*(h - e)), .01)
        wrist = h - d * 8
        cuff = e + (h - e) * .62
        drop = pt(-3 + sway * .5, 34 * sleeve) if d[1] < .8 else pt(-15, 0)
        p.limb([e, wrist], [7.5, 5], SKIN[2 - shade])
        p.line([e + (0, 5), wrist + (0, 4)], [2.5, 2.], SKIN[1 - shade])
        p.blob([h + d * 9 + (1, 3), h + d * 8 + (1, -5), h - d * 2 + (0, -8), wrist + (0, -5), wrist + (0, 5), h - d * 1 + (0, 8)], SKIN[2 - shade])
        for k in (-2.4, .8, 4):
            p.line([h + d * 1 + (0, k), h + d * 9 + (0, k)], [.8, .8], SKIN[0])
        u = pt(-d[1], d[0])
        u = u if u[1] > 0 or abs(u[1]) < .2 else -u
        c = ROBE[1 - shade], ROBE[2 - shade], ROBE[3 - shade]
        p.blob([s + (-15, -4), s + (0, -14), s + (14, -4), e + (8, -13), cuff - u * 11, cuff - u * 11, cuff + drop * .5, cuff + drop, cuff + drop,
                mix(cuff, e, .6) + drop * .8, e + (-9, 9), mix(s, e, .5) + (-16, 2)], c[1])
        sl = p.last
        p.line([cuff - u * 10, cuff + drop * .5, cuff + drop], [4, 4.5, 3], ROBE[0], sl)
        p.line([cuff - u * 10 - d * 4, cuff + drop * .5 - d * 6, cuff + drop - d * 7], [1.3, 1.6, 1.3], c[2], sl)
        p.line([e + (-12, 12), mix(cuff, e, .6) + drop * .9, cuff + drop + (-8, 2)], [7, 9, 4], c[0], sl)
        p.line([mix(s, e, .3) + (6, 0), e + (-2, 2), e + (4, 14)], [1, 3.2, .6], c[0], sl)
        p.line([mix(s, e, .55) + (9, -4), e + (3, -3)], [.6, 2.4], c[0], sl)
        p.line([s + (-4, -10), mix(s, e, .5) + (4, -6), e + (4, -9)], [1, 2.6, .6], c[2], sl)

    fk, fa = far_leg
    nk, na = near_leg
    arm((11, 20), *far_arm, 1)
    foot(fa, fk, -1)
    foot(na, nk, 0)
    # The skirt of his robe hangs over his knees and ends above the ankles.
    fa, na, fk, nk = pt(*fa), pt(*na), pt(*fk), pt(*nk)
    left, right = (na, fa) if na[0] < fa[0] else (fa, na)
    kl, kr = (nk, fk) if nk[0] < fk[0] else (fk, nk)
    low = lambda a, x, y: a + (x + sway * .8, y)
    skirt = [(-29, 84), (-33, 104), kl + (-18, -6), low(left, -25, -26), low(left, -24, -15), low(left, -24, -15), low(left, 4, -11),
             mix(left, right, .55) + (sway, -19), low(right, 12, -13), low(right, 21, -19), low(right, 21, -19), kr + (19, -2), (30, 106), (27, 84)]
    p.blob(skirt, ROBE[2])
    sk = p.last
    p.tone([(-36, 86), (-16, 92), mix(pt(-22, 100), left, .5), low(left, -2, -8), low(left, -34, -6), kl + (-34, 0)], ROBE[1], sk)
    p.line([(8, 90), mix(pt(8, 92), right, .5) + (-2, 0), mix(left, right, .6) + (sway, -14)], [2, 5.5, 8], ROBE[1], sk)
    p.line([(8, 90), mix(pt(8, 92), right, .5), mix(left, right, .62) + (sway, -14)], [.8, 1.4, 1.8], ROBE[0], sk)
    p.line([(-14, 92), mix(pt(-14, 92), left, .6), low(left, -8, -14)], [.7, 2.6, 1.2], ROBE[0], sk)
    p.line([(19, 94), kr + (8, 0), low(right, 10, -18)], [1, 4, 1.5], ROBE[3], sk)
    p.line([low(left, -30, -17), low(left, 4, -13), mix(left, right, .55) + (sway, -21), low(right, 12, -15), low(right, 26, -21)], [2.2] * 5, ROBE[0], sk)

    p.blob([(-15, -9), (-34, 8), (-39, 28), (-35, 60), (-30, 88), (-30, 88), (28, 88), (28, 88), (32, 58), (31, 26), (22, 4), (11, -9)], ROBE[2])
    body = p.last
    p.tone([(-46, 8), (-26, 10), (-20, 44), (-10, 92), (-40, 92)], ROBE[1], body)
    p.line([(-26, 30), (-22, 56), (-8, 76)], [.6, 3, .6], ROBE[0], body)
    p.line([(-33, 62), (-18, 76), (-2, 82)], [.6, 2.6, .6], ROBE[0], body)
    p.line([(26, 30), (27, 54), (21, 80)], [1, 3.4, 1], ROBE[3], body)
    # Collar: white under the crossed robe.
    p.limb([(-12, -10), (2, 10), (14, 30)], [5, 5.5, 5], HAIR[2], False)
    p.limb([(-17, -8), (-4, 22), (16, 50), (26, 82)], [5, 6, 5.5, 4], ROBE[1])
    p.line([(-20, -8), (-7, 22), (13, 50), (23, 82)], [1, 1.2, 1.2, 1], ROBE[3])
    p.limb([(13, -8), (15, 12), (4, 34)], [4, 5, 4], ROBE[1])
    # Prayer beads, twice round the neck.
    for i in range(15):
        t = -1 + 2 * i / 14
        x, y = 2 + t * 19 + beads * (1 - t * t), 8 + 46 * (1 - t * t)**.8
        m = p.dot(x, y, 4.6, 4.6, BEAD[1 if i % 7 else 3])
        p.line([(x - 2, y - 2), (x - .5, y - 2.5)], [1.3, 1.2], BEAD[3 if i % 7 else 3], m)
    # Sash, its knot and ends.
    for k, (x, long) in enumerate(((8, 52), (17, 40))):
        p.blob([(x - 4, 90), (x + 4, 90), (x + 6 - sway * .5, 90 + long * .6), (x + 7 - sway * 1.2, 90 + long), (x + 7 - sway * 1.2, 90 + long),
                (x - 1 - sway * 1.2, 86 + long), (x - 6 - sway * 1.2, 92 + long), (x - 6 - sway * 1.2, 92 + long), (x - 4 - sway * .5, 90 + long * .5)], SASH[2 - k])
        p.line([(x + 1, 94), (x - sway * .5, 90 + long * .6), (x - sway, 88 + long)], [.8, 1.6, .6], SASH[1 - k])
    p.blob([(-31, 76), (0, 80), (29, 75), (30, 92), (0, 97), (-32, 92)], SASH[2])
    p.tone([(-36, 84), (0, 90), (32, 86), (32, 100), (-36, 100)], SASH[1])
    p.line([(-20, 78), (4, 83), (28, 79)], [.8, 1.5, .8], SASH[3])
    p.line([(-31, 85), (0, 89), (30, 84)], [.7, .9, .7], SASH[0])
    p.dot(12, 87, 8, 8, SASH[2])
    p.line([(7, 84), (11, 81), (16, 83)], [1, 1.8, 1], SASH[3])

    # Head.
    hx, hy, ht = head
    old, c, s = p.move, cos(radians(ht)), sin(radians(ht))
    local = lambda x, y: (hx + 2 + .84 * (c * x - s * y), hy - 31 + .84 * (s * x + c * y))
    p.limb([(-3, 4), local(-6, 14)], [11, 12], SKIN[1])
    L = lambda q: [local(x, y) for x, y in q]
    # Topknot.
    p.blob(L([(-22, -34), (-30, -46), (-47, -50), (-56, -42), (-56, -42), (-46, -40), (-52, -32), (-52, -32), (-38, -32), (-28, -24)]), HAIR[2])
    p.line(L([(-26, -34), (-38, -43), (-50, -44)]), [1, 2.4, .6], HAIR[3])
    p.line(L([(-28, -30), (-38, -35), (-46, -35)]), [.8, 1.8, .6], HAIR[1])
    p.limb(L([(-20, -40), (-28, -25)]), [3.6, 3.6], SASH[2])
    face = p.blob(L([(-24, -10), (-14, -32), (6, -38), (22, -30), (28, -14), (28, -6), (31, 0), (39, 10), (37, 14), (29, 15), (30, 22), (24, 32), (6, 32), (-12, 24)]), SKIN[2])
    p.tone(L([(-26, 0), (4, 6), (16, 22), (28, 22), (26, 40), (-24, 36)]), SKIN[1], face)
    p.tone(L([(4, -36), (20, -30), (26, -14), (14, -18), (2, -24)]), SKIN[3], face)
    p.line(L([(8, -21), (18, -20), (25, -17)]), [.5, .9, .4], SKIN[1], face)
    p.line(L([(29, 2), (36, 10)]), [1, 2], SKIN[3], face)
    p.line(L([(10, 4), (13, 10), (18, 13)]), [.5, 1, .5], SKIN[0], face)
    if eye == "open":
        p.line(L([(15, -1), (21, -4), (28, -1)]), [.8, 2.2, 1], INK, face)
        p.line(L([(19, 0), (26, 0)]), [1.5, 1.3], (250, 250, 255), face)
        p.line(L([(23, -1), (24, 1.4)]), [1.5, 1.5], INK, face)
    else:
        p.line(L([(14, -2), (20, 2), (27, 0)]), [.6, 1.6, .7], INK, face)
        p.line(L([(12, 0), (8, 3)]), [.8, .3], SKIN[0], face)
    hair = p.blob(L([(-2, -32), (-8, -37), (-20, -34), (-30, -24), (-33, -8), (-31, 8), (-36, 22), (-36, 22), (-24, 20), (-22, 28), (-22, 28), (-15, 16), (-14, 3), (-9, -7), (-3, -14), (1, -22)]), HAIR[2])
    p.tone(L([(-40, -12), (-27, -8), (-16, 6), (-20, 30), (-42, 20)]), HAIR[1], hair)
    for q in (((-4, -29), (-16, -27), (-27, -12)), ((-2, -22), (-14, -14), (-22, 4)), ((-8, -10), (-18, 2), (-26, 18))):
        p.line(L(q), [.5, 1.3, .5], HAIR[0], hair)
    p.line(L([(-7, -35), (-18, -31), (-28, -20)]), [.6, 2., .6], HAIR[3], hair)
    p.blob(L([(-12, -2), (-5, -5), (-2, 2), (-7, 11), (-12, 8)]), SKIN[2])
    p.line(L([(-9, 1), (-6, 2), (-7, 7)]), [.7, 1, .6], SKIN[0])
    # The beard falls by itself, whichever way the head is turned.
    m1, tip = pt(*beard[0]), pt(*beard[1])
    root = [pt(*local(-9, 15)), pt(*local(30, 19))]
    d = (tip - m1) / max(hypot(*(tip - m1)), .01)
    u = pt(-d[1], d[0])
    b = p.blob([root[0], pt(*local(6, 13)), pt(*local(20, 17)), root[1], m1 - u * 15, mix(m1, tip, .5) - u * 9, tip - u * 5 + d * 7, tip - u * 5 + d * 7, tip - d * 5 - u * 1, tip + u * 2, tip + u * 2, mix(m1, tip, .6) + u * 5, mix(m1, tip, .45) + u * 13, mix(m1, tip, .45) + u * 13, m1 + u * 13], HAIR[2])
    mid = (root[0] + root[1]) / 2
    p.tone([root[0] + u * 6, mid, m1 + u * 2, tip + d * 4, m1 + u * 26], HAIR[1], b)
    for k in (-.55, -.1, .45):
        p.line([mid - u * k * 26, m1 - u * k * 22, mix(m1, tip, .85) - u * k * 8], [.4, 1.5, .4], HAIR[0] if k > 0 else HAIR[1], b)
    p.line([mid - u * 11, m1 - u * 11, mix(m1, tip, .8) - u * 4], [.6, 2, .5], HAIR[3], b)
    p.blob(L([(33, 14), (24, 14), (13, 22), (8, 36), (8, 36), (19, 29), (30, 21)]), HAIR[3])
    b = b | p.last
    p.line(L([(24, 18), (16, 25), (11, 32)]), [.6, 1.1, .4], HAIR[1])
    p.blob(L([(9, -8), (18, -15), (30, -10), (36, 2), (36, 2), (26, -5), (16, -5), (7, -1), (7, -1)]), HAIR[3])
    p.line(L([(12, -5), (20, -8), (29, -5)]), [.5, 1.1, .5], HAIR[1])
    if hold:
        hold(p)
    before = p.rgb.copy()
    arm((-16, 22), *near_arm, 0)
    p.beard = b & (p.rgb == before).all(2)


BEARDS = []


def night(rgb):
    """Nearly black, with the shapes just visible."""
    k = (rgb @ np.array([.3, .5, .2]) / 255)[..., None]
    return (np.array([12, 4, 18]) + k * np.array([46, 14, 40])).astype(np.uint8)


def drawn(w, h, ox, oy, painter, turn=0., at=(0, 0), size=.9, dark=False, **finish):
    p = Paint(w, h, ox, oy)
    p.place(turn, at, size)
    painter(p)
    if dark:
        p.rgb = night(p.rgb)
    im = p.finish(**finish)
    if hasattr(p, "beard"):
        # The same picture with only his beard, which hangs over the king's fist.
        m = p.beard
        m = m.reshape(h, 2, w, 2).mean((1, 3))
        BEARDS.append(np.dstack([im[..., :3], im[..., 3] * m]).astype(np.uint8))
    return im


def child(p, down):
    """The boy he raised, facing right, with a wooden sword that is up or struck down. (0, 0) is between his feet."""
    lean = 16 if down else -5
    a = radians(lean)
    T = lambda x, y: (sin(a) * -(y + 46) + cos(a) * x + (3 if down else 0), -46 + cos(a) * (y + 46) + sin(a) * x)
    L = lambda q: [T(x, y) for x, y in q]
    # Scarf ends, flying behind him.
    for k, (x, y) in enumerate(((-62, -96), (-54, -78))):
        p.blob([T(-10, -84), T(-30, -92 + k * 6), T(-46, y + 8), (x, y), (x, y), T(-44, y + 20), T(-28, -80 + k * 8), T(-8, -74)], SASH[1 + k])
        p.line([T(-14, -80), T(-32, -85 + k * 8), (x + 8, y + 5)], [.6, 1.8, .6], SASH[2 + k] if k else SASH[2])
    grip = (34, -52) if down else (-2, -128)
    tip = (100, -44) if down else (-52, -172)
    for hip, knee, foot, c in (((6, -40), (24, -26) if down else (16, -24), (26, -5) if down else (15, -5), 0), ((-5, -40), (-16, -24) if down else (-12, -22), (-30, -5) if down else (-16, -5), 1)):
        p.limb([hip, knee, foot], [10, 9.5, 6], SUIT[c + 1])
        p.line([(hip[0] - 4, hip[1] + 6), (knee[0] - 5, knee[1]), (foot[0] - 3, foot[1] - 4)], [.8, 3, 1], SUIT[c])
        p.limb([(knee[0] * .45 + foot[0] * .55, knee[1] * .5 + foot[1] * .5), (foot[0], foot[1] - 2)], [7, 5.6], HAIR[1 - c])
        p.blob([(foot[0] - 7, foot[1] - 4), (foot[0] + 4, foot[1] - 4), (foot[0] + 15, foot[1] + 1), (foot[0] + 15, foot[1] + 5), (foot[0] - 8, foot[1] + 5)], SUIT[1 + c])
    far = T(8, -70)
    p.limb([far, ((far[0] + grip[0]) / 2 + 6, (far[1] + grip[1]) / 2 + 5), (grip[0] + 4, grip[1])], [7, 6, 4.5], SUIT[1])
    b = p.blob(L([(-15, -76), (0, -81), (14, -76), (15, -56), (14, -36), (-15, -36), (-17, -56)]), SUIT[2])
    p.tone(L([(-22, -80), (-6, -74), (-4, -36), (-22, -30)]), SUIT[1], b)
    p.line(L([(10, -74), (-8, -48)]), [1.2, 1.2], SUIT[3], b)
    p.blob(L([(-16, -47), (0, -45), (15, -48), (15, -39), (0, -37), (-17, -39)]), SASH[2])
    p.line(L([(-14, -41), (0, -39), (14, -41)]), [1, 1.5, 1], SASH[1])
    # Wooden sword.
    d = pt(*tip) - pt(*grip)
    d = d / hypot(*d)
    p.limb([pt(*grip) - d * 14, grip, tip], [2.6, 3, 2.4], WOOD[2])
    p.line([pt(*grip) - d * 12, grip, tip], [.8, 1, .8], WOOD[3])
    # Head: the same hood and headband as when he is grown, with large eyes.
    h = p.blob(L([(-26, -98), (-46, -106), (-46, -106), (-26, -122), (-2, -130), (18, -124), (27, -108), (25, -90), (14, -79), (-10, -78), (-22, -84)]), SUIT[2])
    p.tone(L([(-48, -108), (-22, -106), (-14, -76), (-40, -76)]), SUIT[1], h)
    p.line(L([(-26, -118), (-4, -126), (12, -123)]), [.8, 2.4, .8], SUIT[3], h)
    f = p.blob(L([(4, -112), (26, -110), (29, -100), (25, -87), (8, -86), (1, -98)]), SKIN[2], False)
    p.tone(L([(2, -94), (30, -93), (28, -80), (0, -80)]), SUIT[1], f)
    p.blob(L([(-2, -116), (27, -113), (29, -105), (-3, -106)]), SASH[2], False)
    p.line(L([(-2, -107), (28, -106)]), [1, 1], SASH[1])
    p.line(L([(13, -100), (13.5, -96)]), [2.6, 2.4], INK, f)
    p.line(L([(23, -100), (23, -96.5)]), [1.9, 1.7], INK, f)
    p.line(L([(14, -100), (14, -99)]), [.9, .9], (255, 255, 255), f)
    p.blob(L([(-17, -86), (2, -80), (18, -83), (20, -74), (4, -68), (-16, -74)]), SASH[2])
    p.line(L([(-12, -80), (4, -74), (17, -78)]), [.7, 1.4, .7], SASH[1])
    p.line(L([(-8, -84), (4, -79), (15, -81)]), [.5, 1.2, .5], SASH[3])
    near = T(-9, -70)
    elbow = ((near[0] + grip[0]) / 2 + (-2 if down else -12), (near[1] + grip[1]) / 2 + (11 if down else 2))
    p.limb([near, elbow, grip], [8.5, 7, 5], SUIT[2])
    p.line([near, elbow, grip], [1, 2.4, 1], SUIT[3])
    p.dot(*grip, 6, 6, SKIN[2])


def struck(p):
    sage(p, ((14, 133), (-22, 170)), ((26, 129), (2, 170)), ((34, 58), (66, 40)), ((44, 40), (74, 14)), ((16, 22), (40, 44)), (-12, -16, -30), "closed", -12, 6)


def master():
    box = 420, 420, 190, 130
    held = []
    for i, (a, b) in enumerate((((-6, 0), (10, 4)), ((4, -4), (-4, 10)), ((-12, -6), (16, -4)))):
        held.append(drawn(*box, lambda p: sage(p, ((6 + a[0], 140 + a[1] * .5), (-14 + a[0] * 1.6, 184 + a[1])), ((20 + b[0] * .6, 136), (14 + b[0] * 1.4, 182 + b[1])),
                                              ((20, 42 + i), (56, 16)), ((36, 42), (64, 8)), ((18, 34), (23 + i * 2, 74)), (-6, -17, -13), sway=(0, 5, -5)[i]), 3))
    stab = [drawn(*box, struck, 8),
            drawn(*box, lambda p: sage(p, ((8, 140), (-12, 184)), ((18, 138), (8, 184)), ((-20, 66), (-16, 104)), ((20, 66), (30, 100)), ((20, 24), (22, 64)), (-4, -16, 12), "closed", -5, 2), 5)]
    slump = [drawn(*box, lambda p: sage(p, ((2, 143), (-8, 191)), ((8, 143), (4, 191)), ((-20, 64), (-20, 104)), ((12, 66), (14, 106)), ((20, 28), (20, 68)), (0, -14, 26), "closed"), 0)]
    ground = 520, 330, 250, 312
    fall = [drawn(*ground, lambda p: sage(p, ((34, 124), (2, 161)), ((36, 133), (24, 177)), ((-26, 56), (-44, 84)), ((30, 52), (48, 78)), ((16, 34), (10, 70)), (-2, 2, 4), "closed", -12), -26, (-36, -154)),
            drawn(*ground, lambda p: sage(p, ((36, 120), (14, 166)), ((38, 124), (34, 175)), ((-34, 50), (-58, 30)), ((30, 46), (54, 66)), ((18, 30), (18, 62)), (-4, 1, -10), "closed", -8), -62, (-76, -74))]
    lie = [drawn(*ground, lambda p: sage(p, ((2, 145), (-8, 198)), ((8, 145), (0, 200)), ((-30, 54), (2, 72)), ((34, 50), (14, 70)), ((16, 34), (10, 64)), (-3, 0, -6), "closed"), -89, (-92, -34))]

    def staff(p):
        p.limb([(36, 62), (44, 0), (52, -70)], [3.4, 4, 3.4], WOOD[2])
        p.line([(35, 62), (43, 0), (50.5, -68)], [1, 1.2, 1], WOOD[3])
    teach = [drawn(*ground, lambda p: sage(p, ((0, 145), (-12, 198)), ((10, 145), (14, 198)), ((16, 56), (39, 36)), ((10, 50), (-20, 66)), ((20, 32), (22, 66)), (0, 0, 4), hold=staff), 0, (0, -190))]
    return {"Held": held, "Stabbed": stab, "Slump": slump}, {"Fall": fall, "Lie": lie, "Teach": teach, "Boy": [drawn(*ground, lambda p: child(p, False), 0, (0, 0), 1.), drawn(*ground, lambda p: child(p, True), 0, (0, 0), 1.)]}


NAVY = [(9, 7, 34), (22, 19, 70), (42, 38, 118), (82, 84, 186)]
CORD = [(70, 6, 40), (134, 10, 52), (214, 20, 72), (255, 92, 110)]
GILT = [(96, 40, 50), (180, 96, 76), (242, 168, 100), (255, 222, 160)]


def gauntlet(p):
    """The king's armoured arm, in from the right, closed round a throat. Coordinates fit close()."""
    def cord(x, y0, y1, lean, r):
        p.limb([(x, y0), (x + lean * .5 + 14, (y0 + y1) / 2), (x + lean, y1)], [r, r + 2, r], CORD[2])
        m = p.last
        p.line([(x - r * .5, y0), (x + lean * .5 + 14 - r * .5, (y0 + y1) / 2), (x + lean - r * .5, y1)], [r * .2, r * .3, r * .2], CORD[3], m)
        for i in range(12):
            y = y0 + (y1 - y0) * (i + .5) / 12
            x1 = x + lean * (i + .5) / 12 + 14 * sin(pi * (i + .5) / 12)
            p.line([(x1 - r - 3, y + 9), (x1 + r + 3, y - 9)], [2.2, 2.6], CORD[0], m)
    # Sleeve, bracer with its lames, and cords.
    b = p.blob([(840, 462), (1000, 448), (1150, 440), (1400, 440), (1400, 440), (1400, 760), (1400, 760), (1120, 748), (960, 720), (836, 690), (836, 690)], NAVY[2])
    p.tone([(800, 600), (1000, 620), (1410, 640), (1410, 780), (800, 760)], NAVY[1], b)
    p.tone([(800, 672), (1000, 690), (1410, 715), (1410, 780), (800, 760)], NAVY[0], b)
    p.tone([(850, 474), (1000, 462), (1410, 454), (1410, 484), (1000, 494), (850, 508)], NAVY[3], b)
    for i in range(1, 6):
        y0, y1 = 462 + i * 38, 440 + i * 53
        p.line([(840, y0), (1060, (y0 + y1) / 2 + 5), (1410, y1)], [3.4, 4.4, 4.4], INK, b)
        p.line([(840, y0 + 6), (1060, (y0 + y1) / 2 + 12), (1410, y1 + 8)], [1.2, 2.2, 2], NAVY[3 if i < 3 else 2], b)
    for x in (960, 1085, 1250):
        for i in range(5):
            y = 490 + i * 46 + (x - 900) * (i - 1) * .03
            p.line([(x - 9, y - 9), (x + 9, y + 9)], [3, 3], CORD[2], b)
            p.line([(x + 9, y - 9), (x - 9, y + 9)], [3, 3], CORD[1], b)
    cord(1160, 428, 752, 10, 15)
    cord(1192, 428, 756, 10, 15)
    # The thumb lies along the jaw.
    p.limb([(742, 520), (668, 462), (590, 452)], [36, 31, 20], NAVY[1])
    p.line([(736, 500), (668, 442), (592, 440)], [4, 7, 3], NAVY[3])
    p.line([(664, 434), (676, 492)], [3, 3], INK)
    # Back of the hand with its plate.
    h = p.blob([(590, 480), (700, 458), (800, 466), (862, 480), (862, 690), (780, 706), (660, 700), (580, 680)], NAVY[1])
    p.tone([(560, 620), (700, 650), (880, 640), (880, 720), (560, 720)], NAVY[0], h)
    q = p.blob([(668, 486), (700, 476), (806, 482), (822, 500), (818, 620), (800, 650), (690, 652), (664, 628)], NAVY[2])
    p.tone([(640, 600), (740, 612), (830, 560), (840, 670), (640, 670)], NAVY[1], q)
    p.line([(676, 500), (704, 488), (806, 494)], [3, 7, 3], NAVY[3], q)
    p.line([(676, 500), (674, 560), (676, 620)], [3, 4, 2], NAVY[3], q)
    for x, y in ((694, 508), (796, 514), (694, 630), (794, 630)):
        m = p.dot(x, y, 7, 7, GILT[2])
        p.line([(x - 3, y - 3), (x + 1, y - 4)], [2, 2], GILT[3], m)
    m = p.dot(745, 568, 27, 27, GILT[2])
    p.dot(745, 568, 20, 20, NAVY[0], False)
    for i in range(5):
        a = -pi / 2 + i * 2 * pi / 5
        p.dot(745 + 10.5 * cos(a), 568 + 10.5 * sin(a), 6.6, 6.6, GILT[2], False)
    p.dot(745, 568, 3, 3, NAVY[0], False)
    cord(846, 462, 700, 4, 14)
    cord(876, 462, 706, 4, 14)
    # Four fingers, lowest first, each of three plates.
    for i in (3, 2, 1, 0):
        y = 500 + i * 55
        a, k, e = (650, y + 8), (545 - i % 2 * 4, y - 2), (452 + (i - 1) * (i - 1) * 6, y + 12)
        f = p.limb([a, k, e], [31, 32, 25], NAVY[2 if i < 3 else 1])
        p.tone([(a[0] + 20, a[1] + 8), (k[0], k[1] + 10), (e[0] - 40, e[1] + 4), (e[0] - 30, e[1] + 50), (a[0] + 20, a[1] + 50)], NAVY[1 if i < 3 else 0], f)
        p.line([(a[0], a[1] - 21), (k[0], k[1] - 23), (e[0] - 6, e[1] - 14)], [3, 6, 2], NAVY[3], f)
        for x in (606, 528):
            p.line([(x + 6, y - 34), (x - 6, y + 6), (x + 2, y + 44)], [3.2, 3.6, 3.2], INK, f)
            p.line([(x - 2, y - 34), (x - 13, y + 4), (x - 5, y + 20)], [1.4, 2.6, .8], NAVY[3], f)


def close(speak):
    """His face in the king's grip, which comes from the right. 1280 by 720, and 80 more on the left, right and top."""
    p = Paint(1440, 860, 80, 80, ink=5)
    # Shoulders.
    p.place()
    b = p.blob([(280, 800), (330, 640), (430, 560), (560, 520), (700, 540), (800, 600), (860, 800)], ROBE[2])
    p.tone([(280, 760), (330, 620), (440, 560), (520, 560), (520, 740)], ROBE[1], b)
    for q in ([(440, 570), (410, 650), (400, 740)], [(490, 560), (480, 640), (500, 740)]):
        p.line(q, [3, 9, 4], ROBE[0], b)
    p.line([(350, 640), (420, 580), (520, 540)], [3, 7, 2], ROBE[3], b)
    p.limb([(500, 480), (520, 600)], [95, 100], SKIN[1])
    p.line([(470, 480), (490, 600)], [3, 9], SKIN[0])
    p.limb([(430, 540), (500, 640), (600, 740)], [22, 30, 30], HAIR[2])
    p.limb([(405, 555), (470, 650), (560, 750)], [20, 26, 26], ROBE[1])
    # Face, in the same measures as the small one.
    Z = 7.7
    p.place(-15, (535, 262), Z)
    N = p.move
    L = lambda q: q
    p.ink = 5
    hairback = p.blob([(-20, -30), (-34, -40), (-50, -41), (-62, -33), (-62, -33), (-52, -32), (-60, -22), (-60, -22), (-46, -25), (-40, -16), (-40, -16), (-32, -22), (-22, -22)], HAIR[2])
    p.tone([(-22, -24), (-40, -30), (-64, -24), (-60, -10), (-20, -14)], HAIR[1], hairback)
    for q in ([(-22, -28), (-38, -35), (-54, -35)], [(-24, -25), (-40, -29), (-52, -27)]):
        p.line(q, [.2, .8, .2], HAIR[0], hairback)
    p.line([(-24, -33), (-36, -38), (-50, -39)], [.3, 1., .2], HAIR[3], hairback)
    p.limb([(-19, -37), (-27, -21)], [3.4, 3.4], SASH[2])
    p.line([(-17.5, -35), (-24.5, -21)], [.7, .7], SASH[3])
    p.line([(-21, -36), (-28, -23)], [.8, .8], SASH[1])
    jaw = 6 if speak else 0
    face = p.blob([(-24, -10), (-14, -32), (4, -38), (20, -32), (27, -19), (28, -13), (26.5, -8), (29, -2), (38, 8), (38.5, 11), (36, 13.5), (30, 14), (30, 17), (31, 19), (29, 22 + jaw), (24, 33 + jaw), (6, 33), (-12, 24)], SKIN[2])
    p.tone([(-26, -4), (-4, -4), (4, 4), (10, 14), (20, 21), (30, 21), (28, 44), (-24, 40)], SKIN[1], face)
    p.tone([(6, -5), (14, -10), (26, -10), (28, -5), (24, 4), (14, 6), (7, 2)], SKIN[1], face)
    p.tone([(4, -38), (18, -33), (26, -20), (27, -13), (20, -20), (8, -26), (-2, -30)], SKIN[3], face)
    p.tone([(26, -3), (30, 0), (38, 9), (34, 9), (29, 5)], SKIN[3], face)
    p.tone([(10, 7), (17, 5), (23, 9), (20, 14), (13, 13)], SKIN[3], face)
    for q in ([(2, -26), (12, -24.5), (23, -24)], [(5, -21), (14, -20), (24, -18.5)], [(-4, -31), (8, -30.5), (18, -30)]):
        p.line(q, [.1, .5, .1], SKIN[1], face)
    p.line([(29, 5), (27, 9), (22, 14)], [.1, .6, .2], SKIN[0], face)
    p.line([(33, 12.5), (36, 12), (37.5, 10)], [.2, .9, .2], SKIN[0], face)
    p.line([(8, 7), (12, 9), (17, 8.5)], [.1, .5, .1], SKIN[0], face)
    for q in ([(8, -1), (3, -3), (-1, -6)], [(8, 1), (3, 1.5), (-1, 0)], [(8, 3), (4, 5), (1, 7)]):
        p.line(q, [.5, .4, .1], SKIN[0], face)
    # The gentle eye, half open, wet.
    p.blob([(10, 1), (14, -3.4), (20, -4.6), (25.5, -2), (23, 1.8), (16, 3)], (236, 240, 250), False)
    eye = p.last
    p.dot(20, -1.2, 3.1, 3.7, (70, 96, 150), False)
    iris = p.last & eye
    p.rgb[p.last & ~eye] = SKIN[1]
    p.rgb[iris] = (70, 96, 150)
    p.dot(20.3, -1.3, 1.5, 1.9, INK, False)
    p.rgb[p.last & ~eye] = SKIN[1]
    p.dot(18.9, -2.2, .8, .9, (255, 255, 255), False)
    p.last = eye
    p.tone([(8, -7), (28, -7), (27, -3), (20, -3.2), (12, -1)], SKIN[1], eye | p.last)
    whole = p.a.copy()
    p.line([(9, 1.6), (13, -2.4), (20, -4), (26.4, -2)], [.3, .9, 1.1, .5], INK, whole)
    p.line([(11, 2), (16, 3.2), (23, 2)], [.15, .5, .2], SKIN[0], whole)
    p.line([(10, 5), (15, 6.4), (21, 5)], [.1, .45, .1], SKIN[0], whole)
    p.blob([(11, 3.4), (13, 4.4), (12.4, 8), (10.8, 9.2), (9.8, 7.6)], (206, 240, 255), False)
    p.line([(11.4, 5), (10.9, 7.4)], [.2, .4], (255, 255, 255))
    if speak:
        m = p.blob([(20, 17), (27, 16), (31, 18), (30, 24), (24, 27), (18, 24)], (52, 10, 30))
        p.tone([(20, 23), (28, 21), (30, 30), (18, 30)], SASH[2], m)
        p.tone([(21, 15), (31, 15), (31, 18.6), (22, 18.8)], (236, 232, 236), m)
    # Ear and hair.
    hair = p.blob([(-3, -33), (-9, -38), (-20, -35), (-30, -25), (-33, -8), (-31, 8), (-37, 20), (-37, 20), (-27, 17), (-29, 30), (-29, 30), (-21, 22), (-18, 30), (-18, 30), (-14, 16), (-13, 3), (-8, -7), (-2, -14), (2, -22)], HAIR[2])
    p.tone([(-40, -14), (-28, -12), (-18, 2), (-18, 34), (-44, 28)], HAIR[1], hair)
    for q in ([(-2, -29), (-16, -28), (-28, -13)], [(0, -24), (-14, -19), (-24, 0)], [(-4, -17), (-14, -8), (-22, 10)], [(-9, -8), (-17, 2), (-25, 22)], [(-11, 1), (-16, 10), (-20, 25)]):
        p.line(q, [.15, .75, .15], HAIR[0], hair)
    for q in ([(-6, -35.5), (-18, -32), (-28, -20)], [(-2, -26), (-13, -22), (-21, -8)], [(-5, -13), (-13, -4), (-17, 8)]):
        p.line(q, [.15, .9, .15], HAIR[3], hair)
    e = p.blob([(-12, -3), (-7, -7), (-2, -4), (-2, 2), (-5, 7), (-8, 12), (-12, 8)], SKIN[2])
    p.tone([(-14, -2), (-9, 0), (-7, 14), (-16, 12)], SKIN[1], e)
    p.line([(-9, -2), (-6, -4), (-4, -1), (-6, 4)], [.3, .6, .5, .2], SKIN[0], e)
    # Beard, in long locks that fall straight down.
    p.place(0, (0, 0), 1)
    R = lambda x, y: tuple(N([(x, y)])[0])
    j = jaw * 4
    beard = p.blob([R(-9, 13), R(2, 10), R(12, 15), R(19, 20 + jaw), R(25, 23 + jaw), R(31, 20 + jaw), (800, 420 + j), (812, 560), (776, 690), (760, 760), (560, 760), (520, 640), (490, 420)], HAIR[2])
    p.tone([R(-12, 10), (530, 400), (600, 520), (640, 740), (440, 740), (440, 400)], HAIR[1], beard)
    for q in ([R(0, 16), (540, 440), (560, 560)], [R(6, 17), (590, 450), (600, 560)], [R(12, 20), (650, 450), (650, 560)], [R(20, 27 + jaw), (720, 440 + j), (716, 560)], [R(26, 27 + jaw), (766, 430 + j), (760, 560)]):
        p.line(q, [1, 5, 2], HAIR[0], beard)
    for q in ([R(9, 17), (622, 440), (628, 560)], [R(16, 24 + jaw), (690, 440 + j), (690, 560)], [R(28, 24 + jaw), (788, 430 + j), (784, 560)]):
        p.line(q, [1, 6, 2], HAIR[3], beard)
    p.place(-15, (535, 262), Z)
    up = -1 if speak else 0
    p.blob([(33, 14), (26, 13.5 + up), (16, 17), (9, 25), (5, 37), (5, 37), (12, 32), (11, 41), (11, 41), (19, 31), (26, 21), (33, 18 + up)], HAIR[3])
    mo = p.last
    p.tone([(30, 20), (20, 25), (8, 42), (22, 42)], HAIR[1], mo)
    p.line([(29, 16), (19, 21), (11, 33)], [.15, .7, .15], HAIR[1], mo)
    p.blob([(6, -5), (10, -12), (18, -15.5), (28, -14), (31, -9), (30, -2), (33, 6), (33, 6), (27.5, 0), (25, -6.5), (17, -8), (10, -4.5), (4, 3), (4, 3)], HAIR[3])
    br = p.last
    p.tone([(4, 4), (11, -7), (18, -10), (26, -9), (34, 8), (25, -4), (16, -6), (8, -1)], HAIR[1], br)
    for q in ([(9, -6), (14, -12), (19, -13)], [(17, -9), (20, -13), (25, -13)], [(25, -8), (27, -12), (29, -11)]):
        p.line(q, [.1, .45, .1], HAIR[0], br)
    p.place()
    gauntlet(p)
    # The ends of his beard hang out below the fist.
    for k, (x, y, e) in enumerate(((560, 672, 540), (790, 664, 812), (620, 684, 606), (735, 680, 742), (678, 690, 672))):
        q = p.blob([(x - 42, y - 8), (x, y + 4), (x + 42, y - 8), (x + 36, y + 40), (e, 800), (e, 800), (x - 34, y + 44)], HAIR[2 if k > 1 else 1])
        p.line([(x + 16, y), (x + 14, y + 40), (e, 740)], [1, 5, 1], HAIR[3 if k > 1 else 2], q)
        p.line([(x - 16, y), (x - 15, y + 40), (e, 740)], [1, 5, 1], HAIR[1 if k > 1 else 0], q)
    return p.finish(rim=6, outline=4)


def zoomed(l, box, size, soft=3.):
    """Part of the 4x space, much enlarged, with smooth borders between its colours."""
    best, out = np.full((size[1], size[0]), -1.), np.full((size[1], size[0]), CLEAR)
    for k in np.unique(l):
        m = Image.fromarray(((l == k) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft))
        v = np.array(m.convert("F").resize(size, Image.BICUBIC, tuple(4 * q for q in box)))
        t = v > best
        best[t], out[t] = v[t], k
    return out


def silhouettes(l, hand, blade):
    """The stab as three layers of 1280 by 720, black with a thin bright edge: the king, the master, the king's fist."""
    k, x, y = 2.75, 85, 150
    rim = (255, 222, 226)
    out = []
    for lab in (l, hand):
        z = zoomed(lab, (x, y, x + 1280 / k, y + 720 / k), (1280, 720), 2.2)
        rgb = night(COL[z].astype(np.uint8))
        if lab is l:
            steel = zoomed(blade, (x, y, x + 1280 / k, y + 720 / k), (1280, 720), 2.2)
            rgb[steel != CLEAR] = (232, 120, 148)
            rgb[np.isin(steel, [15, 21, 22, 23])] = (255, 248, 244)
        Y, X = np.mgrid[0:720, 0:1280]
        rgb[(z == 13) & (abs(X - (287 - x) * k) < 40) & (abs(Y - (216 - y) * k) < 22)] = (255, 70, 60)
        full = z != CLEAR
        if lab is l:
            edge = np.zeros_like(full)
            for dx, dy in ((1, 0), (2, 0), (-1, 0), (-2, 0), (0, -1), (0, -2)):
                edge |= ~shift(full, dx, dy)
            rgb[edge & full] = rim
        out.append(np.dstack([rgb, full * 255]).astype(np.uint8))
    man = drawn(1280, 720, 0, 0, struck, 8, ((GRIP[0] - x) * k, (GRIP[1] - y) * k), .9 * k / 2, True, left=rim, right=rim, rim=2, outline=1)
    return [out[0], man, out[1]]


def bleed(im, n=4):
    """Carries colour into the clear pixels next to a shape, so filtering does not darken its edge."""
    rgb, known = im[..., :3].astype(float), im[..., 3] > 0
    for _ in range(n):
        total, count = np.zeros_like(rgb), np.zeros(known.shape)
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            m = shift(known, *d)
            total += shift(rgb, *d) * m[..., None]
            count += m
        new = ~known & (count > 0)
        rgb[new] = (total / np.maximum(count, 1)[..., None])[new]
        known |= new
    rgb[~known] = 0
    return np.dstack([rgb.round(), im[..., 3]]).astype(np.uint8)


def pack(reels, path, width=4096):
    """Lays reels on shelves. reels: name, frames and pivot. Returns name to rectangle, count and pivot."""
    table, done = {}, []
    for name, (frames, pivot) in reels.items():
        used = np.any([f[..., 3] > 0 for f in frames], 0)
        ys, xs = np.where(used.any(1))[0], np.where(used.any(0))[0]
        y0, y1, x0, x1 = max(ys[0] - 2, 0), ys[-1] + 3, max(xs[0] - 2, 0), xs[-1] + 3
        cut = [bleed(f[y0:y1, x0:x1]) for f in frames]
        done.append((name, cut, (pivot[0] - x0, pivot[1] - y0)))
    done.sort(key=lambda d: -d[1][0].shape[0])
    x = y = shelf = right = 0
    spots = []
    for name, cut, pivot in done:
        h, w = cut[0].shape[:2]
        if x + w * len(cut) > width:
            x, y, shelf = 0, y + shelf, 0
        assert w * len(cut) <= width, name
        spots.append((x, y))
        table[name] = (x, y, w, h), len(cut), pivot
        x, shelf = x + w * len(cut), max(shelf, h)
        right = max(right, x)
    sheet = np.zeros((y + shelf, right, 4), np.uint8)
    assert sheet.shape[0] <= 4096
    for (name, cut, _), (x, y) in zip(done, spots):
        for i, f in enumerate(cut):
            sheet[y:y + f.shape[0], x + i * f.shape[1]:x + (i + 1) * f.shape[1]] = f
    Image.fromarray(sheet).save(ROOT / path, optimize=True)
    print(path, sheet.shape[1], sheet.shape[0])
    return table


def main():
    reels, hands, facts = king()
    hung, grounded = master()
    beards = {"HeldBeard": BEARDS[:3], "StabbedBeard": BEARDS[3:5], "SlumpBeard": BEARDS[5:6]}
    foot = PX * 2, PY * 2
    sheets = [pack({n: (f, foot) for n, f in {**reels, **hands}.items()}, "art/StoryKing.png"),
              pack({**{n: (f, (190, 130)) for n, f in {**hung, **beards}.items()}, **{n: (f, (250, 312)) for n, f in grounded.items()}}, "art/StoryMaster.png", 2048)]
    black = silhouettes(*LABELS)
    sheets.append(pack({"MasterClose": ([close(False)], (80, 80)), "MasterCloseSpeak": ([close(True)], (80, 80)), "KingBlack": ([black[0]], (0, 0)),
                        "MasterBlack": ([black[1]], (0, 0)), "FistBlack": ([black[2]], (0, 0))}, "art/StoryClose.png", 2900))
    lines = ["class_name StoryKingArt", "# Written by tools/story/king.py, together with the sheets. Change the drawings there.",
             "# The king faces left, and so do his hands. The master and the boy face right. Leave faces right.",
             "const SHEETS: Array[String] = [", '\t"res://art/StoryKing.png",', '\t"res://art/StoryMaster.png",',
             '\t"res://art/StoryClose.png",', "]",
             "# name: [sheet, first frame, frames side by side, pivot]. The pivot of Held, Stabbed and Slump is his neck. Put it on GRIP.",
             "# Draw the king, the master, the king's ...Hand and then the master's ...Beard.",
             "# The pivot of the five pictures in StoryClose.png is the top left corner of a screen of 1280 by 720.", "const REELS := {"]
    for i, t in enumerate(sheets):
        for n, (q, count, pivot) in t.items():
            lines.append(f'\t"{n}": [{i}, Rect2({q[0]}, {q[1]}, {q[2]}, {q[3]}), {count}, Vector2({pivot[0]}, {pivot[1]})],')
    lines += ["}", "# From the king's pivot, for each frame: the neck in his fist, and the tip of his sword."]
    for n in ("GRIP", "TIP"):
        lines.append(f"const {n} := {{" + ", ".join(f'"{k}": [' + ", ".join(f"Vector2({x}, {y})" for x, y in v) + "]" for k, v in facts[n].items()) + "}")
    (ROOT / "story").mkdir(exist_ok=True)
    (ROOT / "story/king_art.gd").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
