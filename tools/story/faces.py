#!/usr/bin/env python3
"""Draws art/StoryFace.png: close-ups of the ninja for the opening story, each 1280 by 720.

Run from the project root with Python 3, numpy, scipy and Pillow: python3 tools/story/faces.py .
The face is traced from tools/title/Title.png as smooth shapes, turned to the right. story/fighters_art.gd
says where each picture is, and tools/story/fighters.py writes that.
"""
import sys
from math import cos, pi, radians, sin
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from fighters import curve, bleed, ROOT, FACES

W, H, S = 1280, 720, 3
INK, NIGHT, NAVY, DUSK, HAZE = "#020208", "#0b0b1e", "#15152f", "#201c44", "#322c60"
CYAN, ICE, SKY = "#4feaff", "#b8fbff", "#1aa6e0"
RED, HOT, WINE, MAROON, PINK = "#e60a2e", "#ff3b46", "#7c0524", "#3d0018", "#ffb4b0"
PLATE, PLATE2, PLATE3 = "#3a3272", "#5a50a0", "#a79cf0"
SKIN, SKIN2, SKIN3, SKIN4 = "#c97a62", "#8e4a4c", "#552940", "#f3ab84"


class Panel:
    """A picture made of flat shapes. turn and about tilt everything that is drawn after they are set."""

    def __init__(self, back=None):
        self.im = Image.new("RGB", (W * S, H * S), back or INK)
        self.a = Image.new("L", (W * S, H * S), 255 if back else 0)
        self.origin, self.turn, self.about, self.zoom = (0, 0), 0, (W / 2, H / 2), 1
        self.clip = None

    def at(self, points):
        p = (np.array(points, float) - self.origin - self.about) * self.zoom
        c, s = cos(radians(self.turn)), sin(radians(self.turn))
        return p @ np.array([[c, s], [-s, c]]) + self.about

    def mask(self, outline):
        m = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(m).polygon([tuple(q * S) for q in self.at(outline)], fill=255)
        return m

    def put(self, m, color, alpha=1.):
        if self.clip is not None:
            m = Image.fromarray(np.minimum(np.asarray(m), np.asarray(self.clip)))
        if alpha < 1:
            m = m.point(lambda v: int(v * alpha))
        self.im.paste(color, (0, 0), m)
        if self.clip is None:
            self.a = Image.fromarray(np.maximum(np.asarray(self.a), np.asarray(m)))

    def shape(self, points, color, ink=0., smooth=True, alpha=1.):
        """Returns its mask, to clip what lies on it."""
        line = curve(points, True) if smooth else np.array(points, float)
        if ink:
            self.stroke(np.vstack([line, line[:1]]), ink, ink, INK, smooth=False, even=True)
        m = self.mask(line)
        self.put(m, color, alpha)
        return m

    def stroke(self, points, w0, w1, color, smooth=True, even=False, alpha=1.):
        """A line that swells and tapers: w0 and w1 are half its width near its ends."""
        line = curve(points, False, 12) if smooth else np.array(points, float)
        d = np.gradient(line, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.hypot(*d.T), .01)[:, None]
        t = np.linspace(0, 1, len(line))
        w = w0 + (w1 - w0) * t
        if not even:
            w = w * np.minimum(1, np.minimum(t * 7, (1 - t) * 5) + .04)
        if even:
            m = Image.new("L", self.im.size, 0)
            q = [tuple(v) for v in self.at(line) * S]
            ImageDraw.Draw(m).line(q, fill=255, width=int(w0 * 2 * S * self.zoom), joint="curve")
        else:
            m = self.mask(np.vstack([line + n * w[:, None], (line - n * w[:, None])[::-1]]))
        self.put(m, color, alpha)

    def done(self):
        a = np.asarray(self.a, np.float32).reshape(H, S, W, S)
        rgb = np.asarray(self.im, np.float32) * np.asarray(self.a, np.float32)[..., None]
        cover = a.sum((1, 3))
        rgb = rgb.reshape(H, S, W, S, 3).sum((1, 3)) / np.maximum(cover, 1)[..., None]
        out = np.dstack([rgb, cover / S / S]).clip(0, 255).round().astype(np.uint8)
        return bleed(out) if cover.min() == 0 else out


def calm():
    """In profile, as on the title screen."""
    c = Panel()
    c.origin = (330, 290)
    # Ends of the headband on the wind.
    c.shape([(520, 430), (430, 400), (330, 310), (200, 270), (60, 290), (60, 480), (200, 440), (330, 460), (470, 500)], RED, 7)
    c.shape([(60, 330), (180, 330), (290, 410), (400, 450), (480, 480), (440, 500), (320, 466), (200, 446), (150, 400), (60, 370)], MAROON)
    c.stroke([(140, 292), (260, 318), (380, 400), (470, 440)], 9, 4, WINE)
    c.stroke([(300, 300), (380, 352), (450, 410)], 5, 2, PINK)
    c.shape([(500, 500), (400, 510), (300, 530), (200, 590), (60, 640), (60, 740), (190, 690), (270, 610), (370, 560), (480, 540)], RED, 7)
    c.shape([(60, 680), (180, 640), (270, 590), (400, 540), (380, 560), (270, 620), (190, 690), (60, 740)], MAROON)
    # Hood.
    hood = [(648, 92), (700, 84), (820, 112), (960, 146), (1060, 168), (1160, 240), (1290, 350), (1360, 440), (1440, 512), (1464, 560), (1440, 640), (1404, 720),
            (1384, 790), (1390, 850), (1404, 912), (1360, 880), (1318, 850), (1280, 900), (1200, 960), (1180, 1010), (900, 980), (600, 800), (470, 660),
            (456, 590), (478, 520), (536, 440), (600, 330), (596, 250), (648, 170)]
    m = c.shape(hood, DUSK, 9)
    c.clip = m
    c.shape([(650, 110), (720, 150), (740, 210), (826, 238), (700, 280), (600, 320), (560, 260)], INK)
    c.shape([(800, 396), (850, 430), (870, 470), (790, 574), (560, 574), (440, 600), (440, 700), (700, 860), (760, 700), (740, 680), (780, 610), (850, 520), (880, 450)], INK)
    c.shape([(610, 500), (700, 430), (800, 396), (850, 440), (720, 510), (600, 530)], INK)
    c.shape([(720, 332), (660, 440), (570, 500), (540, 440), (640, 370)], INK)
    c.stroke([(790, 270), (760, 290), (735, 325)], 8, 4, INK)
    c.shape([(880, 380), (1000, 330), (1180, 350), (1290, 430), (1320, 500), (1180, 500), (1060, 540), (1000, 590), (900, 640), (890, 520)], HAZE, alpha=.45)
    c.stroke([(1170, 426), (1080, 480), (1006, 560), (1010, 480), (1016, 408)], 9, 8, INK)
    c.stroke([(880, 470), (850, 560), (760, 680)], 9, 5, INK)
    c.stroke([(896, 570), (884, 640), (876, 700)], 9, 5, INK)
    c.stroke([(1040, 220), (1100, 290), (1150, 380)], 3, 7, NAVY)
    # Moonlight on its edges.
    for line, w in (([(640, 96), (700, 100), (820, 130), (950, 162), (1052, 184), (1150, 256), (1276, 366), (1346, 452), (1420, 520), (1448, 590)], 15),
                    ([(640, 190), (612, 232), (604, 290)], 8), ([(646, 330), (580, 388), (536, 440)], 9), ([(540, 520), (480, 530), (462, 580), (460, 640)], 11)):
        c.stroke(line, w, w, CYAN)
    c.stroke([(700, 96), (820, 124), (950, 155), (1050, 176), (1150, 246), (1280, 360)], 4, 5, ICE)
    # Shadow inside the hood.
    c.shape([(1020, 560), (1120, 516), (1240, 500), (1340, 510), (1440, 570), (1410, 700), (1380, 790), (1410, 920), (1310, 850), (1290, 900), (1200, 980), (940, 960),
             (790, 800), (900, 690), (1010, 600)], INK)
    c.shape([(1000, 660), (1100, 690), (1230, 760), (1262, 790), (1284, 880), (1280, 908), (1214, 950), (1170, 1010), (960, 900), (930, 770), (960, 700)], NAVY)
    c.shape([(960, 860), (1060, 870), (1180, 900), (1280, 900), (1210, 960), (1150, 1020), (960, 940)], NIGHT)
    c.stroke([(1266, 770), (1270, 810), (1288, 870), (1280, 906)], 5, 4, SKY)
    c.shape([(958, 700), (985, 740), (1012, 810), (1000, 770), (1004, 720)], INK)
    c.stroke([(1210, 800), (1150, 850), (1060, 870)], 6, 3, INK)
    # Headband, brow and eye.
    c.shape([(1010, 606), (1060, 570), (1160, 538), (1240, 556), (1306, 600), (1328, 622), (1308, 748), (1250, 720), (1180, 674), (1090, 634)], RED)
    c.shape([(1010, 606), (1060, 570), (1150, 540), (1130, 580), (1190, 620), (1100, 628)], WINE)
    c.stroke([(1066, 592), (1140, 600), (1210, 636)], 5, 3, MAROON)
    c.stroke([(1130, 566), (1220, 600), (1292, 650)], 5, 4, HOT)
    c.stroke([(1180, 660), (1250, 700), (1306, 736)], 7, 5, WINE)
    c.stroke([(1306, 606), (1318, 640), (1306, 740)], 9, 7, PINK)
    c.shape([(1084, 634), (1180, 672), (1260, 722), (1270, 752), (1200, 720), (1120, 670)], INK)
    c.shape([(1110, 676), (1136, 668), (1172, 686), (1204, 726), (1212, 764), (1180, 768), (1140, 736), (1116, 704)], "#f4ffff", 5)
    c.shape([(1164, 698), (1188, 712), (1202, 744), (1184, 756), (1164, 736)], "#8fdcff")
    c.stroke([(1120, 712), (1150, 752), (1190, 774)], 4, 3, SKY)
    c.clip = None
    # Shoulder, then the scarf over it.
    c.shape([(60, 860), (160, 830), (300, 850), (430, 950), (480, 1060), (480, 1100), (60, 1100)], PLATE, 9)
    c.shape([(60, 960), (200, 940), (330, 1010), (380, 1100), (60, 1100)], INK)
    c.stroke([(70, 930), (190, 910), (310, 970), (400, 1060)], 10, 6, PLATE2)
    c.stroke([(80, 1040), (170, 1020), (250, 1060)], 14, 8, PLATE3)
    scarf = [(60, 690), (180, 640), (330, 608), (470, 640), (640, 740), (800, 800), (960, 870), (1100, 950), (1200, 1000), (1246, 1060), (1200, 1120), (560, 1120),
             (470, 1000), (330, 850), (200, 790), (60, 800)]
    m = c.shape(scarf, RED, 9)
    c.clip = m
    c.shape([(160, 690), (260, 690), (330, 740), (480, 790), (640, 880), (560, 870), (430, 830), (280, 780), (60, 790), (60, 740)], MAROON)
    c.shape([(330, 640), (440, 680), (560, 720), (600, 776), (480, 750), (350, 700)], MAROON)
    c.shape([(650, 776), (760, 820), (900, 880), (1000, 980), (1180, 1070), (1160, 1120), (1040, 1120), (960, 1020), (860, 930), (760, 880)], MAROON)
    c.shape([(430, 830), (560, 880), (680, 1000), (800, 1120), (640, 1120), (520, 960), (440, 890)], MAROON)
    c.stroke([(560, 870), (700, 960), (900, 1120)], 7, 9, INK)
    c.stroke([(200, 740), (400, 790), (600, 880)], 4, 7, INK)
    c.stroke([(480, 640), (700, 750), (960, 860), (1180, 980)], 8, 8, HOT)
    c.stroke([(190, 660), (330, 620), (420, 636)], 6, 3, PINK)
    c.stroke([(1196, 1000), (1232, 1050), (1216, 1080)], 10, 7, PINK)
    c.clip = None
    return c.done()


def scream():
    """Head on: eyes wide, and the mask drawn tight over an open mouth."""
    c = Panel()
    c.turn, c.about = -5, (640, 400)
    # Hood, darker towards its edge.
    m = c.shape([(640, -70), (460, -40), (300, 60), (210, 230), (196, 420), (236, 600), (190, 800), (1090, 800), (1044, 600), (1084, 420), (1070, 230), (980, 60), (820, -40)], DUSK, 12)
    c.clip = m
    for s in (-1, 1):
        q = lambda *p: [(640 + s * x, y) for x, y in p]
        c.shape(q((470, 300), (330, 120), (200, 30), (300, 60), (420, 160), (480, 260)), HAZE)
        c.shape(q((460, 480), (390, 400), (350, 260), (330, 340), (350, 470), (400, 600), (470, 700)), INK)
        c.shape(q((440, 260), (360, 180), (290, 90), (330, 210), (350, 280)), NIGHT)
        c.stroke(q((180, 0), (290, 90), (360, 240), (370, 400)), 6, 12, INK)
        c.stroke(q((60, -30), (110, 20), (130, 70)), 10, 5, INK)
    c.stroke([(1078, 400), (1060, 230), (970, 70), (820, -28)], 9, 10, CYAN)
    c.stroke([(202, 440), (214, 240), (300, 76), (450, -24)], 12, 13, CYAN)
    c.stroke([(214, 380), (226, 236), (308, 90)], 4, 4, ICE)
    c.stroke([(236, 590), (214, 680), (190, 760)], 10, 8, CYAN)
    # The face in the opening.
    face = c.shape([(640, 36), (470, 62), (350, 170), (318, 330), (336, 500), (400, 640), (470, 740), (810, 740), (880, 640), (944, 500), (962, 330), (930, 170), (810, 62)], SKIN2, 12)
    c.clip = face
    c.shape([(360, 250), (460, 262), (600, 300), (640, 330), (690, 296), (820, 262), (930, 250), (950, 440), (330, 440)], SKIN)
    c.shape([(600, 290), (640, 300), (680, 290), (672, 420), (640, 440), (608, 420)], SKIN4)
    c.shape([(320, 230), (400, 250), (390, 330), (350, 440), (310, 440)], SKIN3)
    c.shape([(960, 230), (890, 250), (900, 330), (930, 440), (970, 440)], SKIN3)
    c.stroke([(612, 300), (600, 350), (606, 410)], 7, 5, SKIN2)
    # Headband, pushed up in the middle by his brow.
    c.shape([(300, 60), (980, 60), (980, 262), (870, 236), (740, 206), (640, 222), (540, 206), (410, 236), (300, 262)], RED)
    c.shape([(300, 30), (980, 30), (980, 130), (640, 84), (300, 130)], MAROON)
    c.stroke([(310, 176), (470, 142), (640, 150), (810, 142), (970, 176)], 8, 8, WINE)
    c.stroke([(330, 222), (470, 184), (600, 190)], 9, 4, WINE)
    c.stroke([(950, 222), (810, 184), (690, 190)], 9, 4, WINE)
    c.stroke([(400, 132), (540, 108), (700, 110)], 7, 4, HOT)
    c.stroke([(302, 268), (410, 242), (540, 212), (640, 228), (740, 212), (870, 242), (980, 268)], 8, 8, INK)
    # The hood throws its shadow over his brow.
    c.shape([(300, 30), (980, 30), (980, 250), (900, 190), (760, 150), (640, 164), (520, 150), (380, 190), (300, 250)], INK, alpha=.34)
    for s in (-1, 1):
        q = lambda *p: [(640 + s * x, y) for x, y in p]
        c.shape(q((20, 262), (90, 254), (190, 236), (300, 250), (330, 330), (290, 300), (190, 282), (96, 300), (40, 330)), SKIN3)
        # Brows pulled together and up in the middle, in grief and rage.
        c.shape(q((34, 292), (44, 262), (96, 246), (180, 236), (262, 252), (318, 292), (250, 276), (170, 268), (96, 280), (58, 304)), INK, smooth=False)
        c.stroke(q((16, 246), (30, 276), (22, 312)), 7, 4, INK)
        # Sharp, staring eyes. The iris is clear of both lids and trembles in the engine.
        outline = q((62, 356), (92, 316), (150, 296), (220, 300), (276, 326), (262, 372), (222, 408), (156, 416), (100, 398))
        c.shape(outline, INK, smooth=False)
        white = c.shape(q((80, 356), (104, 328), (154, 312), (214, 314), (256, 332), (244, 366), (212, 394), (156, 402), (108, 388)), "#f6fdff", smooth=False)
        c.clip = white
        x = 640 + s * 164 + 3
        ring = lambda r, k=1.: [(x + r * cos(a), 355 + r * k * sin(a)) for a in np.linspace(0, 2 * pi, 24)[:-1]]
        c.shape(ring(37), "#081634")
        c.shape(ring(31), "#15478f")
        c.shape([(x - 29, 362), (x, 372), (x + 29, 362), (x + 18, 380), (x, 387), (x - 18, 380)], "#46b4f0")
        c.shape(ring(9), INK)
        c.shape([(x - 22, 340), (x - 8, 332), (x - 3, 343), (x - 15, 352)], "#ffffff")
        c.stroke(q((70, 340), (110, 318), (156, 308), (216, 310), (262, 330)), 13, 11, "#7f9fd4", alpha=.85)
        for a in ((232, 372, 208, 366), (238, 346, 216, 350), (98, 380, 114, 372), (92, 352, 112, 354)):  # Strained veins.
            c.stroke([(640 + s * a[0], a[1]), (640 + s * (a[0] + a[2]) / 2, (a[1] + a[3]) / 2 + 3), (640 + s * a[2], a[3])], 2.4, 1.2, "#e06a7c")
        c.clip = face
        c.stroke(q((54, 360), (98, 316), (152, 300), (220, 303), (296, 330)), 9, 13, INK)
        c.stroke(q((84, 420), (150, 438), (226, 424), (270, 392)), 5, 3, SKIN3)
        c.stroke(q((30, 360), (52, 392), (92, 424)), 5, 3, SKIN3)
    # Mask, dragged open by the cry: cloth hangs in folds from his nose to his jaw over the hollow of his mouth.
    m = c.shape([(300, 430), (400, 452), (520, 444), (592, 408), (640, 392), (688, 408), (760, 444), (880, 452), (980, 430), (960, 820), (320, 820)], DUSK, 9)
    c.clip = Image.fromarray(np.minimum(np.asarray(m), np.asarray(face)))
    c.stroke([(330, 446), (430, 462), (530, 454), (600, 420), (640, 405), (676, 418)], 6, 5, HAZE)
    for s in (-1, 1):
        q = lambda *p: [(640 + s * x, y) for x, y in p]
        c.shape(q((400, 440), (280, 500), (230, 580), (210, 680), (220, 840), (400, 840)), NIGHT)
        c.shape(q((56, 424), (110, 470), (190, 500), (230, 560), (176, 536), (100, 506)), INK, smooth=False)
        c.stroke(q((250, 466), (224, 540), (206, 620), (200, 720)), 10, 3, INK)
        c.stroke(q((300, 470), (270, 560), (258, 680)), 9, 3, INK)
        c.stroke(q((130, 462), (190, 480), (236, 470)), 6, 2, HAZE)
        c.stroke(q((180, 540), (192, 610), (182, 690)), 8, 3, HAZE)
    hole = c.shape([(604, 500), (676, 500), (748, 528), (800, 590), (806, 660), (770, 760), (510, 760), (474, 660), (480, 590), (532, 528)], INK)
    c.clip = Image.fromarray(np.minimum(np.asarray(hole), np.asarray(face)))
    c.shape([(560, 556), (640, 544), (720, 556), (770, 610), (772, 680), (730, 780), (550, 780), (508, 680), (510, 610)], "#2a0616")
    c.shape([(560, 690), (610, 664), (640, 672), (670, 664), (720, 690), (740, 780), (540, 780)], "#8c1430")
    c.stroke([(570, 700), (610, 684), (636, 690)], 7, 3, "#c8344a")
    c.shape([(520, 590), (556, 536), (640, 520), (724, 536), (760, 590), (722, 584), (640, 570), (558, 584)], "#cfe2f6", smooth=False)  # Teeth.
    c.clip = Image.fromarray(np.minimum(np.asarray(m), np.asarray(face)))
    c.stroke([(478, 620), (500, 560), (560, 514), (640, 500), (720, 514), (780, 560), (802, 620)], 8, 8, HAZE)
    for s in (-1, 1):  # Folds fan out from the nose to the torn edge.
        for x, x2, w in ((10, 26, 6), (34, 84, 7), (54, 132, 6)):
            c.stroke([(640 + s * x, 414), (640 + s * (x + x2) * .48, 462), (640 + s * x2, 506 + abs(x2) * .12)], w, 3, INK)
    # Tears pour down in sheets.
    c.clip = face
    for s in (-1, 1):
        q = lambda *p: [(640 + s * x, y) for x, y in p]
        c.shape(q((150, 406), (196, 404), (244, 378), (262, 400), (258, 470), (284, 560), (276, 760), (226, 760), (222, 600), (196, 500), (176, 450)), "#1f8fdc", smooth=False)
        c.shape(q((168, 410), (200, 408), (244, 386), (252, 410), (246, 470), (270, 560), (262, 760), (246, 760), (240, 600), (214, 500)), ICE, smooth=False)
        c.stroke(q((226, 404), (228, 470), (252, 560), (254, 700)), 5, 5, "#ffffff")
        c.stroke(q((96, 400), (84, 430), (100, 480)), 9, 5, ICE)
    c.clip = None
    # Scarf at the bottom corners.
    for s in (-1, 1):
        q = lambda *p: [(640 + s * x, y) for x, y in p]
        m = c.shape(q((560, 640), (420, 650), (300, 690), (180, 740), (100, 840), (560, 840)), RED, 10)
        c.clip = m
        c.shape(q((560, 700), (420, 716), (300, 760), (220, 840), (560, 840)), MAROON)
        c.stroke(q((540, 656), (420, 668), (310, 706)), 7, 4, HOT)
        c.clip = None
    return c.done()


def eye(openness, fury=0.):
    """One eye fills the picture. He lies on his side, so everything is tilted. In fury it lights his face."""
    SKIN, SKIN2, SKIN3, SKIN4 = ("#58c8e6", "#2f6f9c", "#1e3a6c", "#a8f4ff") if fury else (globals()[k] for k in ("SKIN", "SKIN2", "SKIN3", "SKIN4"))
    DEEP = "#131a40" if fury else "#2c1230"
    c = Panel(SKIN3)
    c.turn, c.about = -13, (640, 380)
    drop = 34 * fury
    c.shape([(-200, 300), (200, 330), (640, 300), (1100, 330), (1500, 300), (1500, 640), (-200, 640)], SKIN2, smooth=False)
    c.shape([(900, 320), (1060, 360), (1180, 460), (1260, 620), (1500, 640), (1500, 260), (1100, 250)], SKIN)
    c.shape([(1080, 300), (1160, 380), (1230, 500), (1330, 600), (1500, 560), (1500, 280)], SKIN4)
    c.shape([(-200, 200), (140, 300), (240, 420), (190, 560), (-200, 700)], DEEP)
    # Socket, in shadow.
    c.shape([(230, 400), (360, 290), (560, 250), (800, 270), (980, 360), (1070, 480), (960, 540), (700, 610), (420, 570), (280, 490)], SKIN3)
    lid = np.array([(270, 452), (380, 356), (540, 296), (710, 300), (870, 366), (1010, 500)], float)
    low = np.array([(270, 452), (380, 510), (540, 556), (710, 560), (880, 530), (1010, 500)], float)
    shut = low * .8 + lid * .2 + [0, 12]
    top = shut + (lid - shut) * openness
    if fury:
        top[1:5] += [(0, 26), (0, 30), (0, 34), (0, 22)]
        low[1:5] -= [(0, 8), (0, 18), (0, 18), (0, 8)]
    if openness > .05:
        ball = c.shape(np.vstack([curve(top, False), curve(low, False)[::-1]]), "#dcecfa" if not fury else "#eafdff", smooth=False)
        c.clip = ball
        c.stroke([(260, 470), (400, 540), (620, 560), (900, 530)], 18, 14, "#9db6dc")
        x, y = 660, 432
        ring = lambda r, n=40, k=0.: [(x + (r + (k if i % 2 else 0)) * cos(a), y + (r + (k if i % 2 else 0)) * sin(a)) for i, a in enumerate(np.linspace(0, 2 * pi, n + 1)[:-1])]
        if fury:
            c.shape(ring(210, 48, 60), "#9df6ff", smooth=False)
            c.shape(ring(146), "#0a5fb4")
            c.shape(ring(132), "#16b9f4")
            c.shape(ring(60, 44, 58), "#8cf6ff", smooth=False)
            c.shape(ring(50, 36, 34), "#ffffff", smooth=False)
            c.shape(ring(17), "#04245a")
        else:
            c.shape(ring(140), "#081634")
            c.shape(ring(124), "#15478f")
            c.shape([(x - 118, y + 20), (x - 60, y + 96), (x, y + 122), (x + 70, y + 98), (x + 118, y + 24), (x + 60, y + 40), (x, y + 52), (x - 60, y + 40)], "#2f86d8")
            for i in range(28):
                a = 2 * pi * i / 28
                c.stroke([(x + 60 * cos(a), y + 60 * sin(a)), (x + 88 * cos(a), y + 88 * sin(a)), (x + (112 - i % 3 * 8) * cos(a), y + (112 - i % 3 * 8) * sin(a))], 3.4, 1.4, ("#58b8f4", "#0c2c66")[i % 2])
            c.shape(ring(52), INK)
            c.shape([(x - 84 + 30 * cos(a), y - 52 + 30 * sin(a)) for a in np.linspace(0, 2 * pi, 20)[:-1]], "#eafdff")  # The moon.
            c.shape([(x + 46 + 12 * cos(a), y + 52 + 9 * sin(a)) for a in np.linspace(0, 2 * pi, 14)[:-1]], "#9fe4ff")
        c.stroke(top + [0, 20], 30, 26, "#5b79ac" if not fury else "#37a6dc", alpha=.75)
        c.clip = None
        c.stroke(low + [0, 4], 7, 9, INK)
        c.stroke(low[1:5] + [0, 20], 6, 4, SKIN if fury else SKIN2)
    # Upper lid, its crease and the lashes.
    c.stroke(top, 17 + 5 * fury, 20, INK)
    for i, (k, dx, dy) in enumerate(((.06, -66, 8), (.15, -60, -18), (.26, -44, -34), (.76, 34, -30), (.86, 60, -20), (.95, 82, -4))):
        line = curve(top, False, 12)
        p = line[int(k * (len(line) - 1))]
        way = .55 - .95 * openness
        c.stroke([p, p + [dx * .6, dy * (.3 if openness < .2 else 1) + 16 * way], p + [dx, dy * (.2 if openness < .2 else 1.5) + 40 * way]], 9, 2, INK)
    crease = top * .55 + lid * .45 + [0, -34 - 14 * openness + drop * 1.3]
    c.stroke(crease[0:6], 7, 5, DEEP)
    c.stroke(crease[1:5] + [6, -14], 7, 3, SKIN)
    if fury:
        for a, b, d in (((170, 300), (226, 350), (236, 420)), ((110, 330), (170, 390), (190, 460))):  # A scowl.
            c.stroke([a, b, d], 9, 4, INK)
        c.stroke([(560, 590), (720, 602), (880, 584)], 7, 4, ICE)
        c.stroke([(380, 262), (560, 246), (760, 250)], 5, 3, CYAN)
    # Dust, and the track that a tear has washed through it.
    for x, y, w in ((1040, 590, 60), (1120, 560, 40), (300, 600, 70), (470, 622, 50), (960, 612, 26)):
        c.stroke([(x - w, y + 8), (x, y), (x + w, y + 10)], 6, 3, "#173058" if fury else "#3c1c34")
    c.stroke([(985, 520), (1030, 560), (1050, 610), (1100, 680)], 9, 6, "#4f8fc4")
    c.stroke([(985, 520), (1030, 560), (1050, 610), (1100, 680)], 4, 3, ICE)
    # Brow, headband above it and the mask below.
    c.shape([(250, 250 + drop * 3.6), (400, 190 + drop * 2.9), (640, 168 + drop * 1.5), (880, 196 - drop * .3), (1090, 280 - drop), (1040, 272 - drop * .6), (860, 232 + drop * .4), (640, 218 + drop * 1.7), (420, 246 + drop * 3), (270, 290 + drop * 3.5)], INK)
    band = c.shape([(-300, -400), (1600, -400), (1600, 250), (1180, 186), (900, 128 + drop * .5), (640, 112 + drop), (380, 130 + drop * 1.6), (100, 190 + drop * 1.6), (-300, 250)], RED, 11, smooth=False)
    c.clip = band
    c.shape([(-300, -400), (1600, -400), (1600, 20), (900, -30), (400, -20), (-300, 60)], MAROON, smooth=False)
    c.stroke([(-200, 150), (200, 60), (640, 30), (1100, 70), (1500, 160)], 16, 14, WINE)
    c.stroke([(-200, 214), (120, 150 + drop), (420, 90 + drop)], 14, 4, WINE)
    c.stroke([(1500, 214), (1160, 140), (840, 84)], 14, 4, WINE)
    c.stroke([(300, 8), (640, -14), (980, 8)], 8, 5, HOT)
    c.clip = None
    m = c.shape([(-300, 560), (60, 610), (300, 660), (560, 676), (820, 672), (1060, 690), (1300, 700), (1600, 660), (1600, 1300), (-300, 1300)], DUSK, 11, smooth=False)
    c.clip = m
    c.shape([(-300, 660), (200, 720), (600, 730), (1000, 760), (1600, 740), (1600, 1300), (-300, 1300)], NIGHT, smooth=False)
    c.stroke([(-280, 576), (60, 626), (300, 676), (560, 692), (820, 688), (1060, 704)], 6, 5, HAZE)
    c.stroke([(700, 690), (600, 740), (420, 790)], 12, 4, INK)
    c.stroke([(980, 700), (1040, 760), (1160, 820)], 12, 4, INK)
    c.clip = None
    # Edge of the hood, with the moon on it.
    hood = [(-400, -500), (200, -500), (90, -100), (40, 130), (34, 380), (80, 620), (180, 900), (200, 1300), (-400, 1300)]
    c.shape(hood, NIGHT, 12)
    c.stroke([(186, -400), (82, -100), (32, 130), (26, 380), (72, 620), (170, 900)], 11, 11, CYAN if fury else SKY)
    c.stroke([(120, -160), (4, 120), (-6, 380), (36, 620)], 9, 6, INK)
    return c.done()


PICTURES = {"FaceCalm": calm, "FaceScream": scream, "EyeClosed": lambda: eye(0), "EyeHalf": lambda: eye(.42), "EyeOpen": lambda: eye(1), "EyeBurn": lambda: eye(1, 1.)}


def main():
    sheet = np.zeros((3 * 724, 2 * 1284, 4), np.uint8)
    for i, name in enumerate(FACES):
        y, x = i // 2 * 724, i % 2 * 1284
        sheet[y:y + H, x:x + W] = PICTURES[name]()
    Image.fromarray(sheet).save(ROOT / "art/StoryFace.png", optimize=True)


if __name__ == "__main__":
    main()
