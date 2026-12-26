"""Repeatable five-end warp satin. One tile spans 60 millimetres."""

import numpy as np
from PIL import Image

rng = np.random.default_rng(1307)
size = 1024
Y, X = np.mgrid[:size, :size] / size
u = X * 145
v = Y * 215
stitch = (np.floor(u) + 2 * np.floor(v)) % 5 == 0
long = np.cos(v * 2 * np.pi)
cross = np.cos(u * 2 * np.pi)
w = rng.normal(0, 1, 215)[np.floor(v).astype(int)]
f = rng.normal(0, 1, 145)[np.floor(u).astype(int)]
warp = 0.75 * long + 0.25 * cross
H = (
    np.where(stitch, 0.66 * cross + 0.24 * long - 0.55, warp)
    + 0.21 * w
    + 0.09 * f
    + 0.19 * rng.normal(size=X.shape)
)
C = np.clip(
    0.81 + 0.105 * H + 0.035 * w + 0.019 * f + 0.034 * np.sin(2 * np.pi * (X * 3 + Y * 17)),
    0.25,
    1,
)
n = np.stack(
    [0.079 * (np.roll(H, 1, k) - np.roll(H, -1, k)) for k in (1, 0)] + [np.ones_like(H)], 2
)
n /= np.linalg.norm(n, axis=2, keepdims=True)
Image.fromarray(np.uint8(255 * (0.5 * n + 0.5))).save("T_Satin_N.png")
Image.fromarray(np.uint8(C[:, :, None] * [255.0, 240.0, 248.0])).save("T_Satin.png")
