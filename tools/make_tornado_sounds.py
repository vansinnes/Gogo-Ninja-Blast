# Writes the sounds of the ultimate: audio/Cue27.wav, the tornado, and Cue28.wav, its gauge filling up.
# Run: python3 tools/make_tornado_sounds.py . from the project folder, with NumPy installed.
import numpy as np, wave, sys
R = sys.argv[1]
S = 32000
rng = np.random.default_rng(27)


def t(d):
    return np.arange(int(S * d)) / S


def noise(n, lo, hi):
    F = np.fft.rfft(rng.normal(size=n + S // 4))
    f = np.fft.rfftfreq(n + S // 4, 1 / S)
    x = np.fft.irfft(F / (1 + (lo / np.maximum(f, 1))**4) / (1 + (f / hi)**4))[:n]
    return x / np.abs(x).max()


def save(i, x, peak):
    x = x * peak / np.abs(x).max()
    with wave.open(f"{R}/audio/Cue{i:02d}.wav", "wb") as o:
        o.setnchannels(1)
        o.setsampwidth(2)
        o.setframerate(S)
        o.writeframes((x * 32767).astype("<i2").tobytes())


# The tornado lasts 2 s (whirlTime in native/Run.h) and dies away just after. Two blades of wind pass by on every turn.
T = t(2.4)
n = len(T)
turns = 2 * np.pi * np.cumsum(5 + 4 * np.clip(T / .4, 0, 1)) / S
howl = noise(n, 180, 700) * (.6 + .4 * np.sin(turns))
rush = noise(n, 800, 3600) * (.25 + .75 * np.clip(np.sin(turns), 0, 1)**2)
rumble = noise(n, 35, 120)
steel = sum(a * np.sin(2 * np.pi * f * T) for f, a in ((2630, .5), (3910, .35), (5480, .2))) * np.clip(np.sin(turns + 1), 0, 1)**8
x = np.tanh(1.1 * howl + .9 * rush + .9 * rumble + .1 * steel)
# Lightning crackles through it: bursts of tiny sharp snaps, most of them where the blades pass.
snaps = np.zeros(n)
for at in np.sort(rng.uniform(.02, 2.05, 26)):
    for k in range(rng.integers(3, 9)):
        i = int((at + k * rng.uniform(.004, .011)) * S)
        m = min(n - i, int(.02 * S))
        snaps[i:i + m] += rng.normal(size=m) * np.exp(-np.arange(m) / S * rng.uniform(350, 900)) * rng.uniform(.3, 1)
hum = np.sign(np.sin(2 * np.pi * 100 * T)) * noise(n, 300, 2500) * .25
x = .8 * x + .55 * np.clip(snaps, -1.4, 1.4) + hum
x *= np.minimum(T / .09, 1) * np.clip((T[-1] - T) / .45, 0, 1)**1.5
save(27, x, .6)

# Ready: a blade leaves its scabbard and rings, a fifth above itself.
T = t(.9)
n = len(T)
draw = noise(n, 2400, 7500) * np.exp(-((T - .07) / .045)**2)
ring = sum(a * np.sin(2 * np.pi * f * np.maximum(T - at, 0)) * np.exp(-np.maximum(T - at, 0) * k) * (T > at)
           for f, a, at, k in ((880, .5, .09, 6), (1320, .55, .19, 5), (2640, .22, .19, 7), (3960, .1, .19, 10)))
x = (.5 * draw + ring) * np.minimum(T / .004, 1) * np.minimum((T[-1] - T) / .05, 1)
save(28, x, .42)
