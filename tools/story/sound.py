#!/usr/bin/env python3
"""Makes the story cutscene's music, audio/StoryScore.ogg, and its effects, the other audio/Story*.ogg.

Run: python3 tools/story/sound.py . from the project folder, with NumPy, SciPy and ffmpeg installed.
Everything is synthesised here. The music is in A minor at 160 beats a minute where it has a beat, like
audio/Chase.wav, and every time in it is a second of the cutscene.
"""
import subprocess
import sys
from pathlib import Path
import numpy as np
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, fftconvolve, lfilter, sosfilt

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
S = 44100
LONG = 69.0
BEAT = 60 / 160
rng = np.random.default_rng(66)
TAU = 2 * np.pi


def secs(d):
    return np.arange(int(S * d)) / S


def hz(note):
    """C4 is middle C. hz("A4") is 440."""
    step = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}[note[0]]
    step += {"#": 1, "b": -1}.get(note[1], 0)
    return 440 * 2 ** ((step + 12 * (int(note[-1]) - 4)) / 12)


def band(x, lo=None, hi=None, order=2):
    if lo:
        x = sosfilt(butter(order, lo, "high", fs=S, output="sos"), x)
    if hi:
        x = sosfilt(butter(order, min(hi, S * .47), "low", fs=S, output="sos"), x)
    return x


def unit(x):
    return x / max(np.abs(x).max(), 1e-9)


def noise(n, lo=None, hi=None):
    return unit(band(rng.normal(size=n), lo, hi))


def gate(n, rise, fall):
    """Fades a note in and out, so that it never clicks."""
    e = np.ones(n)
    a, b = min(int(rise * S), n // 2), min(int(fall * S), n // 2)
    e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b:
        e[-b:] = np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return e


# --- Instruments. Each returns mono samples that peak near 1, or a pair of them for left and right.

def pluck(f, d, soft=.35, ring=1., twang=0.):
    """A koto string (Karplus and Strong): a burst of noise goes round a loop that dulls it. twang bends it in."""
    n = int(S * d)
    s = .5 + .3 * ring                      # How little each round dulls it.
    period = S / f - 1
    whole, part = int(period), period % 1
    keep = .5 ** (1 / (f * (.5 + 1.1 * ring)))
    loop = np.convolve([(1 - s) / 2, s, (1 - s) / 2], [1 - part, part]) * keep
    a = np.zeros(whole + 4)
    a[0], a[whole:] = 1, -loop
    burst = np.zeros(n)
    k = whole + 1
    burst[:k] = rng.uniform(-1, 1, k)
    burst = lfilter([1 - soft], [1, -soft], burst)
    pick = max(int(k * .13), 1)             # Plucked near the bridge, which thins some overtones.
    burst[pick:] -= burst[:-pick] * .8
    x = unit(lfilter([1], a, burst))
    if twang:
        at = np.arange(n) + twang * f ** -.5 * S * .01 * np.exp(-np.arange(n) / S * 9)
        x = np.interp(at, np.arange(n), x)
    click = noise(int(S * .012), 1800, 7000) * np.exp(-secs(.012) * 400) * .3
    x[:len(click)] += click
    return unit(band(x, f * .6)) * gate(n, .001, .05)


def saw(phase, step):
    """A sawtooth with its corner rounded, so that high notes stay clean."""
    p = phase % 1
    x = 2 * p - 1
    low, high = p < step, p > 1 - step
    u = p / step
    x = np.where(low, x - (2 * u - u * u - 1), x)
    u = (p - 1) / step
    return np.where(high, x - (u * u + 2 * u + 1), x)


def strings(f, d, rise=.25, fall=.4, bright=5., players=7, shake=.005, slide=None):
    """An ensemble: every player is a little out of tune, with a vibrato of their own. slide is the note it comes from."""
    T = secs(d)
    out = np.zeros((2, len(T)))
    for v in range(players):
        rate, late = 4.8 + rng.random() * 1.2, rng.random() * TAU
        drift = 2 ** (rng.normal() * 7 / 1200)
        bend = 1 + shake * np.minimum(T / .6, 1) * np.sin(TAU * rate * T + late)
        g = f * drift * bend
        if slide:
            g = g * (slide / f) ** np.exp(-T * 9)
        x = saw(np.cumsum(g) / S + rng.random(), f / S)
        side = (v / max(players - 1, 1) - .5) * 1.5
        out += np.array([[np.cos((side + 1) * np.pi / 4)], [np.sin((side + 1) * np.pi / 4)]]) * x
    for c in range(2):
        x = band(out[c], f * .8, min(f * bright, 9000))
        body = band(x, 380, 900, 1) * .5 + band(x, 2200, 3600, 1) * .25
        out[c] = (x + body) * gate(len(T), rise, fall)
    return out / np.abs(out).max()


def flute(f, d, rise=.07, fall=.18, breath=.16, scoop=-.6, shake=.011):
    """A shakuhachi: it scoops up to the note, and its vibrato and breath grow."""
    T = secs(d)
    grown = np.clip((T - .25) / .7, 0, 1)
    g = f * 2 ** (scoop * np.exp(-T * 17) / 12) * (1 + shake * grown * np.sin(TAU * 4.9 * T - 1))
    p = TAU * np.cumsum(g) / S
    beat = 1 + .2 * grown * np.sin(TAU * 4.9 * T)
    x = (np.sin(p) + .33 * np.sin(2 * p + .4) + .16 * np.sin(3 * p + 1) * beat + .05 * np.sin(4 * p)) * beat
    air = noise(len(T), f * .9, f * 3.2) * (.55 + 1.3 * np.exp(-T * 14)) + .5 * noise(len(T), 2500, 7500)
    return unit(x + breath * 1.3 * air) * gate(len(T), rise, fall)


def choir(f, d, rise=.8, fall=.9, vowel=(560, 950)):
    """Men's voices on a dark ah or oh."""
    T = secs(d)
    out = np.zeros((2, len(T)))
    for v in range(6):
        p = np.cumsum(f * 2 ** (rng.normal() * 9 / 1200) * (1 + .005 * np.sin(TAU * (4.2 + .3 * v) * T + v * 2))) / S
        p = TAU * p + rng.random() * TAU
        x = np.zeros(len(T))
        for k in range(1, int(min(3200 / f, 24)) + 1):
            q = f * k
            a = np.exp(-((q - vowel[0]) / 180) ** 2) + .6 * np.exp(-((q - vowel[1]) / 200) ** 2)
            a += .16 * np.exp(-((q - 2600) / 400) ** 2) + .22 / k
            x += a * np.sin(p * k + k * k)
        side = v / 5
        out[0] += x * np.cos(side * np.pi / 2)
        out[1] += x * np.sin(side * np.pi / 2)
    return out / np.abs(out).max() * gate(len(T), rise, fall)


def brass(f, d, rise=.06, fall=.3, rasp=1.):
    """Low horns and throats. They open up as they get louder."""
    T = secs(d)
    x = sum(saw(np.cumsum(f * 2 ** (c / 1200) * (1 - .03 * np.exp(-T * 20) + .002 * np.sin(TAU * 5 * T + c))) / S
                + rng.random(), f / S) for c in (-8, 0, 7))
    dull, sharp = band(x, None, f * 3), band(x, None, min(f * 14, 5000))
    blare = np.minimum(T / (rise * 2.5), 1) * np.exp(-T * .7)
    x = np.tanh((dull + sharp * blare * 1.2 * rasp) * .9) * (1 + .25 * rasp * np.sin(TAU * 27.5 * T) * np.exp(-T * 2))
    return unit(x) * gate(len(T), rise, fall)


def taiko(d=1.2, low=52, drop=70, decay=5.5, skin=.5):
    """A big drum: its pitch falls, its skin has overtones of its own, and a stick strikes it."""
    T = secs(d)
    p = TAU * np.cumsum(low * (1 + .01 * rng.normal()) + drop * np.exp(-T * 28)) / S
    x = np.sin(p) * np.exp(-T * decay) + .38 * np.sin(p * 1.59 + 1) * np.exp(-T * decay * 1.8)
    x += .22 * np.sin(p * 2.3) * np.exp(-T * decay * 2.6) + .12 * np.sin(p * 2.92) * np.exp(-T * decay * 3.4)
    x += skin * noise(len(T), 250, 2400) * np.exp(-T * 60) + skin * .25 * noise(len(T), 2000, 6000) * np.exp(-T * 180)
    return unit(np.tanh(x * 1.5)) * gate(len(T), .0008, .05)


def rim(d=.12):
    T = secs(d)
    x = sum(a * np.sin(TAU * f * T) * np.exp(-T * k) for f, a, k in ((820, 1, 70), (1310, .6, 90), (2150, .4, 130)))
    return unit(x + .6 * noise(len(T), 1200, 7000) * np.exp(-T * 160))


def shime(d=.18):
    T = secs(d)
    return unit(np.sin(TAU * (390 * T - 1.2 * np.exp(-T * 60))) * np.exp(-T * 32) + .6 * noise(len(T), 900, 6500) * np.exp(-T * 55))


def metal(parts, d, hit=.4, top=9000):
    """Anything that rings: bells, gongs and blades. parts are (pitch, loudness, how fast it dies)."""
    T = secs(d)
    x = sum(a * (np.sin(TAU * f * T + i) + .6 * np.sin(TAU * f * 1.0035 * T + i * 2)) * np.exp(-T * k) for i, (f, a, k) in enumerate(parts))
    return unit(unit(x) + hit * noise(len(T), 2000, top) * np.exp(-T * 70)) * gate(len(T), .001, min(.2, d / 4))


def temple_bell(d=5., f=110.):
    return metal([(f * r, a, k) for r, a, k in ((1, .5, .5), (2, .7, .7), (2.4, .4, .9), (3, .35, 1.2), (4.1, .25, 1.8), (5.4, .15, 2.6), (6.8, .08, 4))], d, .08, 4000)


def gong(d=4., f=82.):
    T = secs(d)
    spots = (1, 1.48, 2.02, 2.53, 3.01, 3.94, 5.3, 6.9, 9.4, 12.7, 17)
    x = sum((1 / (1 + i * .45)) * np.sin(TAU * f * r * T + i * 1.7) * np.exp(-T * (.9 + i * .28)) * (1 - .8 * np.exp(-T * max(30 - i * 2.5, 5)))
            for i, r in enumerate(spots))
    return unit(unit(x) + .35 * noise(len(T), 1500, 7000) * np.minimum(T / .06, 1) * np.exp(-T * 3)) * gate(len(T), .001, .5)


def boom(d=2.5, low=33, decay=2.):
    """What is felt more than heard, under every great hit."""
    T = secs(d)
    x = np.sin(TAU * np.cumsum(low + 95 * np.exp(-T * 15)) / S) * np.exp(-T * decay)
    return unit(np.tanh(1.8 * x) + .5 * noise(len(T), 60, 700) * np.exp(-T * 9)) * gate(len(T), .001, .3)


def heart(d=.75):
    T = secs(d)
    x = np.zeros(len(T))
    for at, g, f in ((0, 1, 50), (.24, .72, 62)):
        q = T[T >= at] - at
        x[len(T) - len(q):] += g * (np.sin(TAU * np.cumsum(f + 45 * np.exp(-q * 40)) / S) * np.exp(-q * 15)
                                    + .25 * np.sin(TAU * f * 2.1 * q) * np.exp(-q * 22)) * np.minimum(q / .008, 1)
    return unit(band(x, 30, 400))


def swell(d, lo=400, hi=7000, power=3.):
    """Noise that rushes up to its end."""
    T = secs(d)
    u = T / d
    a, b = noise(len(T), lo, hi * .35), noise(len(T), hi * .25, hi)
    return (a * (1 - u) + b * u) * u ** power * gate(len(T), .05, .012)


# --- The mixing desk

class Desk:
    def __init__(self, long):
        self.n = int(S * long)
        self.dry, self.wet = np.zeros((2, self.n)), np.zeros((2, self.n))

    def add(self, x, at, gain=1., pan=0., send=.25):
        """pan goes from -1 to 1. send is how much of it the hall hears."""
        if x.ndim == 1:
            x = np.array([x * np.cos((pan + 1) * np.pi / 4), x * np.sin((pan + 1) * np.pi / 4)]) * 1.2
        i = int(round(at * S))
        if i < 0:
            x, i = x[:, -i:], 0
        x = x[:, :max(self.n - i, 0)] * gain
        self.dry[:, i:i + x.shape[1]] += x
        self.wet[:, i:i + x.shape[1]] += x * send

    def hall(self, tail=3.2, damp=3800, early=.02):
        """The sound of a large wooden hall: noise that dies away, its high end first."""
        T = secs(tail)
        out = np.zeros((2, self.n))
        for c in range(2):
            n = rng.normal(size=len(T))
            ir = band(n, 180, damp) * np.exp(-T * 6.9 / tail) + .6 * band(n, 2000, 9000) * np.exp(-T * 20 / tail)
            ir *= np.minimum(T / .03, 1)
            for k in range(9):              # The first echoes, from the walls.
                ir[int((early + rng.random() * .07) * S)] += rng.choice((-1, 1)) * 5 * .8 ** k
            ir /= np.sqrt((ir ** 2).sum())
            out[c] = fftconvolve(band(self.wet[c], 160), ir)[:self.n]
        return out


def curve(points, n):
    """Gain over time, from (second, gain) pairs."""
    at, v = zip(*points)
    return np.interp(np.arange(n) / S, at, v)


# --- The score

def score():
    d = Desk(LONG)
    # The theme of the master and his pupil: note, start and length in beats. It is heard three times.
    theme = [("E5", 0, 1.5), ("F5", 1.5, .5), ("E5", 2, 1), ("C5", 3, 1), ("B4", 4, 1.5), ("C5", 5.5, .5), ("A4", 6, 2.6)]
    answer = [("A4", 0, 1), ("C5", 1, 1), ("E5", 2, 1.5), ("A5", 3.5, 1.5), ("G5", 5, .5), ("E5", 5.5, 1.5), ("F5", 7, .5), ("E5", 7.5, 3)]

    # 0.0 The snow, the maple and the moon. One koto, one flute, a bell far off.
    d.add(temple_bell(5, 110), .05, .2, -.3, .9)
    for i, n in enumerate(("A2", "E3", "A3", "B3", "C4", "E4")):
        d.add(pluck(hz(n), 3, .45), .15 + i * .11, .3 - i * .02, -.35 + i * .12, .5)
    for n, at, long in theme:
        d.add(flute(hz(n), long * .41 + .12, breath=.2), .55 + at * .4, .27, .15, .7)
    for i, (n, at) in enumerate((("E4", 1.75), ("A4", 2.15), ("F3", 2.55), ("C4", 2.66), ("E4", 3.0), ("B4", 3.2))):
        d.add(pluck(hz(n), 2.5, .4, twang=.5), at, .22, -.3 + .1 * i, .5)
    for n in ("A3", "E4"):
        d.add(strings(hz(n), 3.9, 1.5, .8, 3), 0, .07, send=.6)

    # 3.6 The eclipse and the army.
    d.add(boom(3, 34), 3.6, .6, send=.3)
    d.add(gong(3.6, 78), 3.6, .32, .2, .5)
    for n, g in (("A2", .3), ("E3", .24), ("Bb3", .17), ("E4", .1)):
        d.add(choir(hz(n), 3.5, .5, .5), 3.65, g, send=.7)
    for i, (at, g) in enumerate(((3.6, 1), (4.35, .55), (4.53, .6), (4.73, .8), (5.1, .95), (5.85, .6), (6.03, .65), (6.22, .85), (6.6, 1))):
        d.add(taiko(1.4, 48 + i % 2 * 5), at, .5 * g, -.3 + .6 * (i % 2), .4)
    for n, at, long in (("A1", 3.6, 1.1), ("Bb1", 4.73, .45), ("A1", 5.1, 1.1), ("E2", 6.22, .4), ("Eb2", 6.6, .45)):
        d.add(brass(hz(n), long + .15), at, .3, send=.4)
    d.add(swell(1.1, 300, 5000), 5.9, .14, send=.3)

    def battle(start, bars, weight, tune=()):
        """The chase: drums on every half beat, a plucked figure above them, and short low strings."""
        roots = ("A", "A", "F", "G", "A", "F")
        for bar in range(bars):
            t = start + bar * 4 * BEAT
            root = roots[bar % len(roots)]
            for s in range(16):
                at = t + s * BEAT / 4
                hard = {0: 1, 3: .55, 6: .8, 8: .9, 11: .5, 12: .7, 14: .6}.get(s, 0)
                if hard:
                    d.add(taiko(.7, 56 if s % 8 else 47, decay=8), at, .44 * hard * weight, -.25 if s % 2 else .15, .18)
                if weight > .8 or s % 2 == 0:
                    d.add(shime(), at, (.15 if s % 4 == 0 else .07) * weight * (.8 + .4 * rng.random()), .45, .15)
                if s in (4, 12):
                    d.add(rim(), at, .22 * weight, -.5, .3)
            scale = {"A": ("A3", "E4", "A4", "C5", "B4", "A4", "E4", "C4"), "F": ("F3", "C4", "F4", "A4", "C5", "A4", "F4", "C4"),
                     "G": ("G3", "D4", "G4", "B4", "D5", "B4", "G4", "D4")}[root]
            for s in range(16):
                x = pluck(hz(scale[s % 8]), .5, .2, .6)
                d.add(x, t + s * BEAT / 4, (.25 if s % 4 == 0 else .17) * weight, -.4 + .8 * (s % 2), .18)
            for s in range(8):
                f = hz(root + "2")
                d.add(strings(f, .17, .012, .05, 9, 5, 0), t + s * BEAT / 2, (.34 if s % 4 == 0 else .24) * weight, send=.15)
                d.add(strings(f / 2, .17, .012, .05, 9, 3, 0), t + s * BEAT / 2, .22 * weight, send=.1)
        for n, at, long, g in tune:
            f = hz(n)
            d.add(strings(f, long * BEAT + .1, .03, .12, 7), start + at * BEAT, .3 * g, send=.35)
            d.add(strings(f / 2, long * BEAT + .1, .03, .12, 7), start + at * BEAT, .22 * g, send=.35)
            d.add(brass(f / 2, long * BEAT + .08, .03, .1, .5), start + at * BEAT, .2 * g, .1, .3)

    # 7.0 The run, four bars up to the door. The last half bar is held breath.
    d.add(taiko(1.5, 45), 7.0, .5, 0, .4)
    battle(7.0, 3, .8, [("A4", 4, 1.5, .55), ("C5", 5.5, .5, .55), ("E5", 6, 2, .6), ("F5", 8, 1.5, .65), ("E5", 9.5, .5, .6), ("C5", 10, 1, .6), ("D5", 11, 1, .7)])
    for i in range(6):                      # 11.5 to 12.1, as he leaves the ground
        d.add(taiko(.5, 52 + i * 3, decay=9), 11.5 + i * BEAT / 4, .25 + .05 * i, -.3 + i * .12, .2)
    for n in ("E4", "G#4", "B4", "E5"):
        d.add(strings(hz(n), .62, .02, .1, 6, slide=hz(n) * .94), 11.5, .16, send=.5)
    d.add(swell(.82, 500, 9000, 4), 12.17, .3, send=.1)

    # 13.0 The doors. Then the moonlight falls in, and nobody breathes.
    d.add(boom(3.5, 31, 1.5), 13.0, 1.05, send=.3)
    d.add(taiko(2, 42, 110, 3.5, .8), 13.0, .8, 0, .5)
    d.add(gong(5, 73), 13.0, .5, 0, .6)
    for n in ("A1", "E2", "A2"):
        d.add(brass(hz(n), 1.5, .02, 1.), 13.0, .28, send=.5)
    for n, g in (("A4", .1), ("E5", .09), ("B5", .07), ("C5", .06)):
        d.add(strings(hz(n), 3., 1.1, 1., 3, shake=.003), 13.4, g, send=.9)
    d.add(choir(hz("A3"), 2.8, 1, 1, (400, 800)), 13.5, .11, send=.9)
    d.add(flute(hz("E5"), 1.5, .25, .5, .3), 14.2, .13, -.2, .9)
    d.add(temple_bell(4, 82.4), 14.6, .16, .4, .9)

    # 16.0 The hall, and at its end the king. His motif: A, B flat, A, and down to E flat.
    for n, g in (("A1", .22), ("E2", .13)):
        d.add(strings(hz(n), 5.1, .8, .7, 5), 16, g, send=.4)
    for n, at, long in (("A1", 16.3, .9), ("Bb1", 17.2, .45), ("A1", 17.65, .8), ("Eb2", 18.6, 1.9)):
        d.add(brass(hz(n), long + .2, .09, .35), at, .36, send=.5)
        d.add(choir(hz(n) * 2, long + .5, .15, .5), at, .19, send=.7)
    for at, g in ((16.3, .6), (17.2, .5), (17.65, .6), (18.6, 1), (19.8, .4), (20.4, .35)):
        d.add(taiko(1.6, 42, 60, 4), at, .5 * g, 0, .5)
    d.add(gong(2.4, 69), 18.6, .24, -.2, .6)
    d.add(metal([(1760, .5, 3), (2637, .4, 4), (3729, .3, 5), (4978, .2, 7)], 1.6, .2), 18.6, .09, .2, .8)
    for n in ("A5", "Bb5"):
        d.add(strings(hz(n), 2.2, .4, .6, 3, shake=.002), 18.7, .035, send=.8)

    # 21.0 The master's face.
    for n, at, long, g in (("A4", 21.0, .8, .2), ("C5", 21.75, .45, .22), ("E5", 22.15, .85, .27), ("F5", 22.95, .32, .26), ("E5", 23.22, .75, .25)):
        d.add(strings(hz(n), long + .15, .12, .25, 4.5, 5, .008), at, g, send=.6)
    for chord, at, long in ((("A2", "E3", "C4"), 21, 1.2), (("F2", "C3", "A3"), 22.15, .95), (("E2", "B2", "G#3"), 23.05, .95)):
        for n in chord:
            d.add(strings(hz(n), long + .2, .25, .3, 3.5), at, .13, send=.6)
    for i, n in enumerate(("A3", "E4", "A4")):
        d.add(pluck(hz(n), 1.6, .5), 21.05 + .1 * i, .15, -.2, .5)
    d.add(swell(.75, 300, 7000), 23.25, .25, send=.2)

    # 24.0 The fight. At 28.8 the blades lock for a moment, and at 30.0 he breaks free.
    d.add(boom(2, 36, 3), 24, .6, send=.25)
    d.add(gong(3, 92), 24, .22, .3, .4)
    battle(24, 3, 1., [("A4", 0, 1, .8), ("E5", 1, 1.5, .9), ("F5", 2.5, .5, .8), ("E5", 3, 1, .8), ("C5", 4, 1, .8), ("B4", 5, .5, .7), ("C5", 5.5, .5, .7),
                       ("A4", 6, 2, .8), ("C5", 8, 1, .9), ("F5", 9, 1, .95), ("A5", 10, 2, 1.)])
    d.add(taiko(1.4, 44), 28.5, .55, 0, .3)
    for i in range(12):                     # The lock: everything climbs
        d.add(taiko(.4, 50 + i * 2, decay=10), 28.8 + i * .1, .2 + .03 * i, .3 * (-1) ** i, .2)
    for n, g in (("E3", .22), ("B3", .18), ("F4", .16), ("B4", .15)):
        d.add(strings(hz(n), 1.5, .1, .06, 7, slide=hz(n) * .84), 28.52, g, send=.35)
    d.add(boom(1.6, 38, 3.5), 30, .6, send=.2)
    d.add(gong(2, 98), 30, .22, -.3, .4)
    battle(30, 1, 1.05, [("A5", 0, 1.5, 1.), ("G5", 1.5, .5, .85), ("A5", 2, 1, .95), ("B5", 3, 1.3, 1.)])

    # 31.6 Time slows. One high note, a heart, and the blade drawn back.
    d.add(boom(2.4, 30, 1.6), 31.6, .7, send=.5)
    d.add(strings(hz("E6"), 2.05, .02, .35, 2.5, 5, .003), 31.55, .11, send=.9)
    d.add(strings(hz("F6"), 1.3, .9, .2, 2.5, 5, .003), 32.3, .05, send=.9)
    for at, g in ((31.95, .5), (32.65, .6), (33.3, .7)):
        d.add(heart(), at, g, 0, .15)
    d.add(swell(1.2, 200, 3000, 2.5), 32.45, .1, send=.3)

    # 34.0 The thrust.
    T = secs(2.)
    shriek = sum(np.sin(TAU * np.cumsum(f * (1 + .02 * np.exp(-T * 6))) / S + f) for f in (1864, 1975, 2093, 2794)) * np.exp(-T * 3.4)
    d.add(unit(shriek) * gate(len(T), .002, .3), 34.0, .16, 0, .8)
    for n in ("A1", "Bb1", "E2", "Eb3"):
        d.add(brass(hz(n), 1.3, .01, .8, 1.3), 34.0, .27, send=.5)
        d.add(strings(hz(n) * 4, 1.1, .008, .9, 8), 34.0, .13, send=.6)
    d.add(boom(2.6, 29, 1.6), 34.0, 1.1, send=.3)
    d.add(gong(3.2, 65), 34.0, .4, 0, .5)
    d.add(taiko(1.8, 40, 120, 4, 1), 34.0, .75, 0, .4)
    for i in range(5):                      # Leaves, falling
        d.add(pluck(hz(("E6", "C6", "B5", "F5", "E5")[i]), 1.5, .5), 34.75 + i * .2, .1, -.5 + i * .25, .9)

    # 36.0 The scream. The theme again, with everything there is.
    for n, at, long in theme:
        for octave, g in ((1, .33), (.5, .26), (2, .1)):
            d.add(strings(hz(n) * octave, long * .42 + .2, .05, .2, 6, 9, .009), 36.4 + at * .42, g, send=.5)
        d.add(brass(hz(n) / 2, long * .42 + .12, .04, .15, .4), 36.4 + at * .42, .15, send=.4)
    for chord, at, long in ((("A1", "A2", "E3", "C4"), 36.4, 1.4), (("F1", "F2", "C3", "A3"), 37.8, 1.1), (("E2", "B2", "G#3", "D4"), 38.9, 1.1)):
        for n in chord:
            d.add(strings(hz(n), long + .2, .05, .25, 5), at, .18, send=.4)
            d.add(choir(hz(n) * (2 if hz(n) < 100 else 1), long + .3, .1, .3, (700, 1150)), at, .15, send=.6)
        d.add(taiko(1.8, 43, 90, 4, .7), at, .7, 0, .4)
        d.add(boom(1.6, 32, 2.6), at, .5, send=.2)
    d.add(strings(hz("E4"), .6, .3, .05, 4), 35.9, .15, send=.5)
    for i in range(8):
        d.add(taiko(.6, 46, decay=8), 39.0 + i * .125, .2 + .05 * i, .3 * (-1) ** i, .3)

    # 40.0 The blades in his back. The music breaks off with the third, and he goes down.
    for at, g in ((40.2, .55), (40.5, .65), (40.9, 1)):
        d.add(boom(1.3, 34, 3.5), at, .75 * g, send=.3)
        for n in ("E2", "F2", "B2"):
            d.add(brass(hz(n), .3 + g * .3, .008, .2), at, .24 * g, send=.4)
        d.add(strings(hz("F5"), .3, .006, .2, 8), at, .13 * g, send=.6)
    T = secs(3.)
    fall = sum(saw(np.cumsum(f * 2 ** (-T * .55)) / S, f / S) for f in (440, 443, 661, 332))
    d.add(unit(band(fall, 100, 1400)) * gate(len(T), .1, 1.6), 40.95, .15, 0, .7)
    d.add(boom(2, 30, 2.2), 42.3, .45, send=.5)
    d.add(boom(3, 27, 1.5), 43.6, .7, send=.6)

    # 44.6 They leave. The king's motif, emptied out.
    for n, g in (("A1", .2), ("A2", .06)):
        d.add(strings(hz(n), 5.8, 1.3, .9, 4), 44.1, g, send=.5)
    for n, at, long in (("A1", 44.9, 1.3), ("Bb1", 46.2, .6), ("A1", 46.8, 1.2), ("E1", 48.1, 1.4)):
        d.add(choir(hz(n) * 2, long + .5, .3, .6, (380, 700)), at, .16, send=.8)
        d.add(brass(hz(n) * (2 if n == "E1" else 1), long, .2, .5, .3), at, .1, send=.6)
    for at in (45.1, 46.3, 47.5, 48.7):
        d.add(taiko(1.6, 40, 40, 4, .2), at, .24, 0, .7)
    d.add(boom(2.5, 29, 1.6), 49.6, .75, send=.7)
    d.add(temple_bell(4, 98), 49.75, .1, 0, 1.)

    # 50.4 Darkness, and a heart that goes on.
    for at, g in ((51.0, .3), (52.2, .4), (53.2, .52), (54.0, .68)):
        d.add(heart(), at, g, 0, .2)
    d.add(strings(hz("A5"), 4.2, 3, .3, 2.5, 4, .002), 50.6, .03, send=.9)
    d.add(swell(.6, 800, 9000, 3), 54.0, .09, send=.5)

    # 54.6 He wakes in moonlight. The theme, slowly, and very softly beside the master.
    d.add(boom(2, 36, 2.4), 54.6, .4, send=.4)
    d.add(metal([(1318.5, .5, 1.2), (1760, .4, 1.6), (2637, .25, 2.2), (3951, .1, 4)], 3., .03), 54.6, .1, 0, .9)
    for n, at, long in theme:
        d.add(pluck(hz(n), 3, .45, 1, .4), 55.1 + at * .36, .24, -.15, .55)
        d.add(pluck(hz(n) / 2, 2.5, .5), 55.13 + at * .36, .1, -.35, .55)
    for i, n in enumerate(("A2", "E3", "A3")):
        d.add(pluck(hz(n), 3, .5), 55.0 + i * .09, .17, -.3, .5)
    for n, at, long in answer:
        d.add(flute(hz(n), long * .36 + .16, breath=.17), 57.8 + at * .36, .24 if at < 3 else .28, .12, .75)
    for chord, at, long in ((("A2", "E3", "C4"), 55.1, 2.8), (("F2", "C3", "A3"), 57.8, 1.1), (("C3", "G3", "E4"), 58.9, 1.), (("D3", "A3", "F4"), 59.85, .8), (("E3", "B3", "G#4"), 60.55, 1.)):
        for i, n in enumerate(chord):
            d.add(strings(hz(n), long + .5, .5, .6, 3, shake=.006), at, .085, send=.7)
            if at > 57:
                d.add(pluck(hz(n), 2.2, .5), at + i * .12, .15, -.3 + .2 * i, .5)
    d.add(swell(.9, 300, 6000), 60.6, .1, send=.3)

    # 61.5 The vow. Three bars that end on the slam.
    bar = (66.4 - 61.5) / 3
    steps = bar / 16
    for b in range(3):
        t, w = 61.5 + b * bar, (.5, .75, 1.)[b]
        for s in range(16):
            hard = {0: 1, 6: .6, 8: .8, 14: .5}.get(s, 0) if b == 0 else {0: 1, 3: .5, 6: .8, 8: .9, 11: .5, 12: .7, 14: .7}.get(s, 0)
            if b == 2 and s >= 8:
                hard = .6 + .05 * (s - 8)   # The roll into it
            if hard:
                d.add(taiko(.9, 46 + s % 2 * 6, decay=6.5), t + s * steps, .5 * hard * w, .25 * (-1) ** s, .25)
            if b:
                d.add(shime(), t + s * steps, (.13 if s % 4 == 0 else .06) * w, .45, .2)
            notes = (("A3", "E4", "A4", "C5"), ("F3", "C4", "F4", "A4"), ("E3", "B3", "E4", "G#4"))[b]
            d.add(pluck(hz(notes[s % 4]), .7, .25, .7), t + s * steps, .17 * (.6 + w * .4), -.4 + .8 * (s % 2), .3)
        for n in (("A1", "A2", "E3"), ("F1", "F2", "C3"), ("E2", "B2", "G#3"))[b]:
            d.add(strings(hz(n), bar + .1, .15, .15, 5), t, .17 * (.7 + w * .5), send=.35)
            d.add(choir(hz(n) * (2 if hz(n) < 100 else 1), bar + .2, .3, .25, (680, 1100)), t, .13 * w, send=.6)
    for n, at, long in (("A4", 0, 1), ("C5", 1, 1), ("E5", 2, 2), ("F5", 4, 1.5), ("E5", 5.5, .5), ("A5", 6, 2), ("G#5", 8, 1), ("B5", 9, 1), ("E6", 10, 2)):
        t, long = 61.5 + at * bar / 4, long * bar / 4
        g = .18 + .014 * at
        d.add(strings(hz(n), long + .12, .06, .12, 6, 8, .008), t, g, send=.45)
        d.add(strings(hz(n) / 2, long + .12, .06, .12, 6, 6, .008), t, g, send=.45)
        if at >= 4:
            d.add(brass(hz(n) / 4, long + .1, .04, .1, .5), t, g * .8, send=.35)
    d.add(swell(1.2, 400, 10000, 3.5), 65.2, .3, send=.2)

    # 66.4 The last word, and the wind up into the first stage.
    d.add(boom(2.6, 30, 1.5), 66.4, 1.15, send=.25)
    d.add(taiko(2, 41, 130, 3.5, 1), 66.4, .9, 0, .4)
    d.add(taiko(.6, 60, 90, 9, .9), 66.31, .4, -.3, .3)
    d.add(gong(2.6, 82), 66.4, .5, 0, .5)
    for n, g in (("A1", .36), ("E2", .3), ("A2", .28), ("E3", .2), ("C4", .14)):
        d.add(brass(hz(n), 1.9, .012, 1.2, 1.1), 66.4, g, send=.45)
        d.add(strings(hz(n) * 2, 1.9, .012, 1.2, 7), 66.4, g * .5, send=.5)
        d.add(choir(hz(n) * 2, 1.9, .03, 1.2, (700, 1150)), 66.4, g * .5, send=.6)
    d.add(swell(1.35, 500, 12000, 2.6), 67.25, .5, send=.12)
    T = secs(1.35)
    lift = np.sin(TAU * np.cumsum(180 * 2 ** (T / 1.35 * 2.6)) / S) * (T / 1.35) ** 2.2 * gate(len(T), .05, .012)
    d.add(lift, 67.25, .13, 0, .2)

    # The hall is hushed wherever the story holds its breath.
    n = d.n
    wet = d.hall()
    out = d.dry + .62 * wet * curve([(0, 1.2), (12.1, 1), (12.35, .25), (12.95, .1), (13, 1), (33.3, 1), (33.75, 0), (33.99, 0), (34, 1),
                                     (40.15, 1), (40.25, .5), (41.3, .8), (50.2, 1), (51, .8), (54.5, .8), (54.65, 1.2), (61, 1.2), (62, 1), (69, 1)], n)
    out *= curve([(0, .62), (3.5, .62), (3.6, .8), (7, 1), (12.2, 1), (13, 1), (16, .72), (21, .85), (23.8, .9), (24, 1.15), (31.5, 1.15), (31.55, 1), (31.7, .95),
                  (33.3, .9), (33.75, .03), (33.985, 0), (33.995, 1), (40, 1), (44, 1), (50, 1), (52, 1), (54.6, .8), (57.3, .7), (58, .48), (61.2, .5), (61.5, .85), (64.8, 1), (68.57, 1),
                  (68.63, .25), (68.97, 0), (69, 0)], n)
    return master(out)


def master(x):
    """Gentle: takes the rumble out, leans on the loudest parts, and stops short of clipping."""
    x = np.array([band(c, 26) for c in x])
    x += .22 * np.array([band(c, 3500, None, 1) for c in x])
    level = np.sqrt(np.maximum(lfilter([1 - np.exp(-1 / (S * .12))], [1, -np.exp(-1 / (S * .12))], (x ** 2).mean(0)), 1e-12))
    over = np.maximum(level / .17, 1)
    x = x * over ** -.45 * 1.15
    peak = np.abs(x).max(0)
    w = int(S * .004)
    need = np.minimum(1, .84 / np.maximum(maximum_filter1d(peak, 2 * w + 1), 1e-9))
    return x * uniform_filter1d(need, w)


# --- Effects

def room(x, tail=.9, amount=.25, damp=3500):
    """A little of the hall on one effect. Returns it longer by the tail."""
    T = secs(tail)
    ir = band(rng.normal(size=len(T)), 200, damp) * np.exp(-T * 6.9 / tail) * np.minimum(T / .012, 1)
    ir /= np.sqrt((ir ** 2).sum())
    x = np.pad(x, (0, len(T)))
    return x + amount * fftconvolve(x, ir)[:len(x)]


def layer(d, *parts):
    """Parts are (sound, second, gain)."""
    out = np.zeros(int(S * d))
    for x, at, g in parts:
        i = int(at * S)
        x = x[:len(out) - i]
        out[i:i + len(x)] += x * g
    return out


def chips(d, count, lo, hi, late=1.5):
    """Splinters or rubble: many short knocks that thin out."""
    out = np.zeros(int(S * d))
    for _ in range(count):
        at, f = rng.random() ** late * (d - .1), np.exp(rng.uniform(np.log(lo), np.log(hi)))
        q = secs(.09)
        x = (np.sin(TAU * f * q) + .5 * np.sin(TAU * f * 1.57 * q) + .7 * noise(len(q), f * .7, f * 4)) * np.exp(-q * rng.uniform(45, 130))
        i = int(at * S)
        out[i:i + len(q)] += x * rng.uniform(.2, 1) * (1 - at / d)
    return unit(out)


def whoosh(d, top=5000, peak=.4, lo=300):
    """A blade or cloth through the air: a band of noise that rises and falls."""
    T = secs(d)
    e = np.where(T < peak * d, (T / (peak * d)) ** 2, np.exp(-(T - peak * d) / d * 6))
    return unit(noise(len(T), lo, top * .4) * e * .7 + noise(len(T), top * .35, top) * e ** 2) * gate(len(T), .004, d * .2)


def ring(f, d, kill):
    """A steel blade that sings."""
    return metal([(f * r, a, kill * k) for r, a, k in ((1, .6, 1), (1.47, .5, 1.1), (2.09, .6, 1.3), (2.56, .4, 1.5), (3.39, .35, 1.9), (4.2, .25, 2.4), (5.4, .15, 3))], d, .5, 12000)


def knock(f=150, d=.25, k=30):
    T = secs(d)
    x = np.sin(TAU * (f * T - 1.5 * np.exp(-T * 50))) * np.exp(-T * k) + .5 * np.sin(TAU * f * 2.7 * T) * np.exp(-T * k * 1.8)
    return unit(x + .5 * noise(len(T), 300, 3000) * np.exp(-T * 110)) * gate(len(T), .001, .03)


def effects():
    thud = lambda d=.8, low=45, k=7: taiko(d, low, 90, k, .6)
    yield "Step", room(layer(.16, (knock(175, .15, 38), 0, 1), (noise(int(S * .05), 1500, 5000) * np.exp(-secs(.05) * 90), .004, .25)), .25, .15), .42
    yield "Leap", layer(.55, (knock(120, .25, 24), 0, .7), (whoosh(.5, 4200, .3, 250), .03, .9)), .5
    yield "Door", room(layer(2.1, (boom(1.6, 34, 3), 0, 1.3), (thud(1, 48), 0, .9), (noise(int(S * .5), 200, 5500) * np.exp(-secs(.5) * 13), 0, .75),
                             (chips(.5, 60, 300, 1800, 1.2), .01, .9), (chips(1.9, 75, 220, 1500, 1.3), .15, .5), (thud(.8, 60), .42, .35),
                             (knock(95, .4, 14), .62, .45), (knock(130, .3, 18), .95, .25)), 1.2, .35), .9
    for i, (d, top, f) in enumerate(((.42, 7500, 2100), (.38, 9000, 2500), (.55, 6500, 1750))):
        cut = noise(int(S * .09), 2500, 11000) * np.exp(-secs(.09) * 55)
        yield f"Slash{i + 1}", layer(d, (whoosh(d, top, .2, 500), 0, .9), (cut, d * .2, .6), (ring(f, d * .8, 9), d * .2, .16)), .62
    yield "Clash", room(layer(.9, (ring(1480, .9, 3.6), 0, .8), (ring(2230, .7, 5), .004, .4), (knock(210, .2, 30), 0, .5),
                              (noise(int(S * .03), 3000, 14000) * np.exp(-secs(.03) * 150), 0, .8)), .6, .25, 7000), .7
    T = secs(1.2)                           # Two blades grind: steel that catches and lets go, with sparks
    grip = .55 + .45 * unit(band(rng.normal(size=len(T)), 9, 38))
    rough = .5 + .5 * np.sign(np.sin(TAU * np.cumsum(70 + 60 * T + 18 * unit(band(rng.normal(size=len(T)), None, 6))) / S))
    steel = sum(a * np.sin(TAU * np.cumsum(f * (1 + .05 * T + .006 * unit(band(rng.normal(size=len(T)), None, 20)))) / S) for f, a in ((1510, .5), (2380, .6), (3420, .5), (4890, .3)))
    grind = (steel * .32 + noise(len(T), 1800, 9000) * .8) * band(rough, None, 900, 1) * grip * gate(len(T), .03, .12) * (.65 + .35 * T / 1.2)
    yield "Lock", layer(1.25, (unit(grind), 0, .8), (ring(1480, .5, 8), 0, .5), (noise(len(T), 60, 260) * grip, 0, .25)), .55
    yield "HitBody", layer(.5, (thud(.45, 62, 13), 0, .9), (noise(int(S * .14), 250, 2600) * np.exp(-secs(.14) * 32), 0, .7), (chips(.25, 9, 700, 2200), .02, .35)), .6
    yield "Stab", room(layer(1.5, (noise(int(S * .05), 3500, 14000) * np.exp(-secs(.05) * 70), 0, .9), (ring(2700, .5, 8), 0, .35),
                             (boom(1.4, 31, 2.8), .05, 1.1), (noise(int(S * .2), 180, 1300) * np.exp(-secs(.2) * 22), .045, .7)), 1., .3), .9
    yield "Pierce", room(layer(.55, (whoosh(.16, 9000, .6, 900), 0, .55), (noise(int(S * .13), 300, 3200) * np.exp(-secs(.13) * 34), .09, .9),
                               (thud(.45, 55, 11), .09, .9), (ring(2350, .35, 11), .09, .16)), .4, .15), .72
    yield "Knees", room(layer(.6, (knock(88, .35, 15), 0, 1), (knock(104, .3, 17), .11, .75), (whoosh(.35, 2500, .2, 250), 0, .25), (chips(.3, 6, 900, 2200), .02, .2)), .5, .25), .6
    yield "Fall", room(layer(.9, (thud(.8, 44, 8), 0, 1), (knock(80, .4, 13), .02, .7), (knock(118, .25, 22), .17, .4), (whoosh(.5, 2200, .25, 200), .02, .3),
                             (ring(1900, .45, 9), .2, .13), (ring(1980, .35, 11), .36, .08)), .7, .3), .7
    groan = band(saw(np.cumsum(46 + 9 * np.sin(secs(1.15) * 5)) / S, .002), 150, 1100) * (.4 + .6 * np.abs(noise(int(S * 1.15), 5, 30)))
    yield "DoorsShut", room(layer(2.6, (unit(groan) * gate(len(groan), .25, .1), 0, .22), (noise(int(S * 1.1), 60, 420) * gate(int(S * 1.1), .5, .05), 0, .28),
                                  (boom(1.4, 32, 2.6), 1.1, 1.1), (knock(72, .6, 9), 1.1, .9), (knock(190, .2, 30), 1.32, .4), (knock(165, .2, 30), 1.42, .25)), 1.6, .45, 2200), .85
    yield "Heart", heart(.8), .8
    q = secs(1.1)
    lit = metal([(880, .4, 3), (1318.5, .5, 3), (1760, .5, 3.6), (2637, .35, 4.5), (3951, .2, 6)], 1.1, .25)
    yield "Eye", room(layer(1.45, (swell(.3, 900, 8000, 2), 0, .6), (lit, .3, .8), (boom(.9, 42, 5), .3, .6), (noise(len(q), 400, 2600) * np.exp(-q * 5) * (.6 + .4 * noise(len(q), 8, 40)), .3, .25)), .8, .3, 6000), .68
    flap = sum(layer(.5, (whoosh(.16, 2600, .3, 200), at, g)) for at, g in ((0, 1), (.13, .6), (.25, .35)))
    yield "Cloth", flap, .32
    yield "Slam", room(layer(2., (boom(1.9, 30, 2), 0, 1.3), (thud(1.2, 44, 5), 0, 1), (noise(int(S * .25), 300, 6000) * np.exp(-secs(.25) * 24), 0, .6), (gong(1.9, 98), 0, .5)), 1.2, .3), .92
    yield "Blip", knock(640, .05, 95), .1


def cry():
    """A raw shout without words: a throat that strains, breaks and falls. It is meant to sit under the scream's letters."""
    T = secs(1.9)
    f = np.interp(T, [0, .09, .35, .8, 1.3, 1.9], [150, 265, 318, 300, 235, 130])
    wild = band(rng.normal(size=len(T)), None, 32)
    f = f * (1 + .022 * unit(wild) + .012 * np.sin(TAU * 6.1 * T) * np.clip(T - .4, 0, 1))
    phase = np.cumsum(f) / S
    # The breath is cut off sharply once a cycle, and every second one is weaker, which makes it hoarse.
    p = phase % 1
    glottis = np.where(p < .62, np.sin(np.pi * p / .62) ** 2, 0)
    strain = np.interp(T, [0, .2, .9, 1.9], [.15, .5, .42, .1])
    source = np.diff(glottis, prepend=0) * 60 * (1 - strain * (np.floor(phase) % 2)) + noise(len(T), 600, 7000) * (.16 + .3 * p) * (.5 + strain)
    # The mouth goes from a closed "n" to an open "o".
    out = np.zeros(len(T))
    for lo, hi, width, g in ((330, 640, 110, 1), (1050, 980, 140, .75), (2450, 2500, 220, .4), (3350, 3300, 300, .25)):
        c = np.interp(T, [0, .12, .5, 1.9], [lo, lo + (hi - lo) * .6, hi, hi * .88])
        y = np.zeros(len(T))
        a1 = a2 = 0.
        r = np.exp(-np.pi * width / S)
        cs = 2 * r * np.cos(TAU * c / S)
        for i in range(len(T)):
            v = source[i] * (1 - r) + cs[i] * a1 - r * r * a2
            a2, a1 = a1, v
            y[i] = v
        out += g * unit(y)
    e = np.interp(T, [0, .07, .3, 1., 1.6, 1.9], [0, .7, 1, .85, .35, 0])
    return room(np.tanh(unit(band(out, 120, 7500)) * 2.2) * e, 1.3, .55, 3500)


def save(name, x, peak=None, quality=5):
    """peak is for effects. The score is mastered already."""
    x = np.atleast_2d(x)
    if peak:
        x = x - x.mean(1, keepdims=True)
        x = np.tanh(x / np.abs(x).max() * 1.35)
        k = int(S * .0008)
        x[:, :k] *= np.linspace(0, 1, k)
        k = int(S * .04)
        x[:, -k:] *= np.linspace(1, 0, k)
        x = x / np.abs(x).max() * peak
    raw = (x.T * 32767).round().clip(-32767, 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(S), "-ac", str(len(x)), "-i", "-", "-map_metadata", "-1", "-fflags", "+bitexact",
                    "-c:a", "libvorbis", "-q:a", str(quality), str(ROOT / f"audio/Story{name}.ogg")], input=raw, check=True)


if __name__ == "__main__":
    only = sys.argv[2:]  # Names, to make just those
    if not only or "Score" in only:
        save("Score", score())
    for name, x, peak in effects():
        if not only or name in only:
            save(name, x, peak)
    if not only or "Cry" in only:
        save("Cry", cry(), .6)
