# Writes the sounds of the walls: audio/Cue25.wav, the blade scraping down one, and Cue26.wav, the kick off it.
# Run: python3 tools/make_climb_sounds.py . from the project folder, with NumPy installed.
import numpy as np, wave, sys
R = sys.argv[1]
S = 32000
rng = np.random.default_rng(25)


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


# Scrape. The engine starts it again every .24 s (Run::holdWall), so its ends fade across that overlap.
T = t(.3)
n = len(T)
grain = noise(n, 500, 3000) * (.45 + .55 * np.abs(noise(n, 20, 90)))  # the edge catching on the grain
steel = noise(n, 3200, 8000) * (.35 + .65 * np.abs(noise(n, 30, 160)))
ring = sum(a * np.sin(2 * np.pi * f * T + 14 * np.sin(2 * np.pi * 11 * T + k)) for k, (f, a) in enumerate(((2310, .5), (3470, .35), (5120, .2))))
x = grain + .5 * steel + .09 * ring
fade = np.clip(np.minimum(T, T[-1] - T) / .06, 0, 1)
save(25, x * np.sin(fade * np.pi / 2), .2)

# Kick: the thud of two soles on timber, then the cloth of his leap.
T = t(.26)
n = len(T)
low = np.sin(2 * np.pi * np.cumsum(72 + 130 * np.exp(-T * 48)) / S) * np.exp(-T * 24)
knock = (noise(n, 300, 1700) + .5 * np.sin(2 * np.pi * 410 * T)) * np.exp(-T * 75)
air = noise(n, 900, 4200) * np.sin(np.pi * np.clip((T - .015) / .22, 0, 1))**2 * np.exp(-T * 5)
x = np.tanh(1.3 * low + .7 * knock + .55 * air)
x *= np.minimum(T / .001, 1) * np.minimum((T[-1] - T) / .03, 1)
save(26, x, .55)
