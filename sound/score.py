"""28-second looping mix. Offline at 48 kHz, stereo. Input locations are relative to this file."""

from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import sosfilt, butter, fftconvolve
import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path, help="Output stereo WAV file")
output = parser.parse_args().output
if output.exists():
    parser.error("Choose a new filename to keep the existing mix intact.")
output.parent.mkdir(exist_ok=True, parents=True)
base = Path(__file__).resolve().parent
rate = 48000
N = 28 * rate
rng = np.random.default_rng(252610)


def load(k):
    f = base / "sounds" / k / "audio.wav"
    sr, y = wavfile.read(f)
    assert sr == rate and y.shape[1] == 2
    return y.astype(np.float64) / 32768.0


def sec(d):
    return np.arange(int(rate * d)) / rate


def s(t, a, b):
    x = np.clip((t - a) / (b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


tm = sec(28)
fx = np.zeros((N, 2))
score = np.zeros_like(fx)
hall = np.zeros_like(fx)


def put(t, y, g=1.0, pan=0.0, wet=0.23, target=fx):
    if y.ndim == 1:
        y = y[:, None] * np.array([(1.0 - pan) ** 0.5, (1.0 + pan) ** 0.5])[None, :]
    start = int(round(t * rate))
    a = max(0, start)
    b = min(N, start + len(y))
    z = y[a - start : b - start] * g
    target[a:b] += z
    hall[a:b] += z * wet


def band(x, hz, kind="band", n=3):
    return sosfilt(butter(n, hz, btype=kind, fs=rate, output="sos"), x, axis=0)


def noise(d, hz):
    x = band(rng.normal(size=int(d * rate)), hz)
    return x / np.std(x)


def soundbed():
    y = load("winter")
    t = np.arange(len(y)) / rate
    # Align the first orchestral hit with the leading edge of the wood fracture. Make room for the silence.
    w = s(t, 0.359, 0.89) * (1.0 - s(t, 12.42, 13.23))
    put(-0.342, y * w[:, None], 1.58, wet=0.029, target=score)
    y = load("solstice")
    t = np.arange(len(y)) / rate
    put(13.512, y * (1 - s(t, 13.34, 14.435))[:, None], 1.06, wet=0.035, target=score)
    # Cold wind has one continuous phase across the join.
    for i in (0, 1):
        v = (0.38 + 0.46 * (1 + np.sin(2 * np.pi * tm / 7 + 0.7)) / 2) * (
            (1 - s(tm, 5.15, 7.16)) + s(tm, 25.5, 28)
        )
        v = np.maximum(v, 0.074 * (1 - s(tm, 12, 13.4)))
        v[:4080] = np.linspace(v[-1], v[4080], 4080)
        wind = (
            noise(28.5, [85, 418]) * 0.0106
            + noise(28.5, [431, 1227]) * 0.0027
            + noise(28.5, [1250, 4690]) * 0.00114
        )
        y = wind[:N].copy()
        y[:24000] = wind[N:] * (1 - s(tm[:24000], 0, 0.5)) + y[:24000] * s(tm[:24000], 0, 0.5)
        fx[:, i] += v * y


def chime(t, f, g, d=1.4, pan=0.0, ice=False):
    a = sec(d)
    x = np.zeros(len(a))
    for r, w, b in (
        [
            (1, 0.76, 0.48),
            (1.006, 0.32, 0.38),
            (1.662, 0.28, 0.19),
            (2.73, 0.19, 0.109),
            (3.99, 0.093, 0.076),
        ]
        if ice
        else [(1, 0.83, 0.32), (1.002, 0.18, 0.4), (2.745, 0.29, 0.172), (5.409, 0.11, 0.073)]
    ):
        x += w * np.sin(2 * np.pi * r * f * a) * np.exp(-a / (b * d))
    put(t, x * s(a, 0, 0.00148) * (1 - s(a, 0.81 * d, d)), g, pan, 0.56)


def swish(at, d, g, lo=166, hi=2100, pan=0.0):
    t = sec(d)
    x = noise(d, [lo, hi])
    x *= np.sin(np.pi * t / d) ** 3
    p = np.linspace(-0.45, 0.45, len(t)) + pan
    put(at - d * 0.5, np.column_stack([x * (1 - p), x * (1 + p)]), g, 0, 0.31)


def bump(t, g, basehz, d=0.54, pan=0.0):
    a = sec(d)
    x = np.exp(-a / (0.21 * d)) * np.sin(
        2 * np.pi * (basehz * a + basehz * 0.048 * (1 - np.exp(-a / 0.023)))
    )
    x += 0.188 * np.exp(-a / (0.082 * d)) * noise(d, [basehz * 2.1, basehz * 9.2])
    put(t, x * s(a, 0, 0.003) * (1 - s(a, 0.78 * d, d)), g, pan, 0.17)


def wood():
    a = load("wood")
    z = np.arange(len(a)) / rate
    v = np.interp(
        z, [0, 0.13, 2.32, 2.508, 3.55, 3.8, 5.36, 6.2], [0, 6.97, 6.7, 1.0, 0.77, 5.38, 4.41, 0]
    )
    put(3.223, a * v[:, None], 1.15, 0.0, 0.315)
    # Smaller crack on the same hinge, travelling across the screen.
    t = sec(0.69)
    w = noise(0.69, [140, 914]) * np.exp(-12 * t) * s(t, 0, 0.0037)
    put(5.82, w, 0.062, 0.39, 0.246)
    bump(5.777, 0.25, 48, 0.83, -0.08)
    bump(5.834, 0.127, 96, 0.39, 0.28)
    for j in range(49):
        t = 5.83 + rng.exponential(0.443)
        h = rng.uniform(0.038, 0.116)
        a = sec(h)
        q = rng.uniform(685, 3889)
        pan = rng.uniform(-0.92, 0.93)
        x = (
            (
                np.sin(2 * np.pi * q * a)
                + 0.4 * np.sin(2 * np.pi * q * 2.39 * a)
                + 0.49 * noise(h, [2600, 9800])
            )
            * np.exp(-a / (h * 0.104))
            * s(a, 0, 0.00041)
        )
        g = rng.uniform(0.0049, 0.026) * np.exp(-(t - 5.86) * 0.83)
        put(t, x, g, pan, 0.212)
        if j % 3 == 0:
            put(t + h * 1.64, x, g * 0.52, pan, 0.22)
    for i, (t, hz) in enumerate([(6.434, 107), (6.718, 129), (7.421, 149), (7.612, 131)]):
        bump(t, 0.069 - i * 0.008, hz, 0.24, (-1) ** i * 0.23)


def magic():
    chime(0.21, 2140, 0.0095, 2.11, -0.29, True)
    chime(1.96, 2765, 0.007, 1.41, 0.27, True)
    swish(2.073, 1.58, 0.0121, 750, 3540, -0.17)
    chime(5.587, 2794, 0.024, 0.74, 0.089, True)
    swish(6.958, 2.79, 0.0142, 125, 1061, -0.08)
    for j in range(14):
        t = 6.55 + 0.141 * j
        swish(t, 0.32 + rng.uniform(0.15, 0.38), 0.0048, 1980, 8550, 0.36 * np.sin(j * 2.4))
    for j in range(7):
        t = 9.61 + j * 0.26
        swish(t, 0.68, 0.0092, 561, 4897, 0.43 * np.cos(j * 2.39))
        chime(
            t + 0.07,
            880 * 2 ** ([2, 5, 9, 12, 14, 19, 21][j] / 12),
            0.0081,
            0.62,
            0.52 * np.sin(j * 2.39),
            True,
        )
    chime(12.075, 1318.5, 0.038, 0.91, -0.13, True)
    chime(12.118, 2093.0, 0.011, 0.75, 0.047, True)
    # Brief quiet, relay clicks, then a climbing D-major celesta figure.
    t = sec(0.069)
    put(
        13.55,
        0.5 * noise(0.069, [1890, 7309]) * np.exp(-141 * t) * s(t, 0, 0.0007),
        0.076,
        0.124,
        0.2,
    )
    for i, k in enumerate([0, 4, 7, 9, 12, 16, 19, 21, 24, 28]):
        t = 13.73 + 2.02 * (i / 9) ** 0.858
        chime(
            t, 587.33 * 2 ** (k / 12), 0.0173 if i % 2 else 0.023, 0.92, 0.38 * np.cos(i * 1.95)
        )
    swish(15.731, 1.367, 0.015, 118, 2890, -0.09)
    bump(15.819, 0.167, 56.3, 0.881)
    chime(15.835, 1174.66, 0.048, 2.77, 0.16, True)
    for j in range(5):
        bump(16.19 + 0.111 * j, 0.043, 144.5 + j * 16, 0.19, rng.uniform(-0.32, 0.37))
    swish(26.73, 1.64, 0.005, 690, 3720, 0.03)


soundbed()
wood()
magic()
for c in (0, 1):
    t = sec(1.63)
    imp = noise(1.63, [180, 6060]) * s(t, 0, 0.016) * np.exp(-5.1 * t)
    imp /= np.linalg.norm(imp)
    wet = fftconvolve(hall[:, c], imp) * 0.69
    fx[:, c] += wet[:N]
    fx[: len(wet) - N, c] += wet[N:]
z = score + fx
z = band(np.tile(z, (2, 1)), 31, "high", 2)[N:]
z = 0.886 * np.tanh(z * 1.96)
wavfile.write(output, rate, (z * 32767).round().astype(np.int16))
print(
    "peak dB",
    20 * np.log10(abs(z).max()),
    "RMS",
    20 * np.log10(np.mean(z * z) ** 0.5),
    "seam",
    z[0] - z[-1],
)
