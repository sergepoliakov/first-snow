"""The near-camera branch, bark and extra points of light."""

import math
import numpy as np
from fir import O, R, S, T, Z, az, cos, g, paint, pi, rnd, rows, sin, sphere, tube, unit

data = np.load("tree.npz")
hero = data["hero"]
H = data["H"]
tips = data["tips"]
a = -0.81
E = az(a)
D = az(a + pi / 2)


# Close-view Nordmann shoots. Thin folded blades with a curved spine and a lighter tip.
def sprout(p, b, h, n, scale=1.0, twist=0.0):
    p = np.array(p)
    b = np.array(b)
    e = unit(b - p)
    x = unit(np.cross(Z, e))
    y = unit(np.cross(e, x))
    tube(
        "SprigWood",
        [p + (b - p) * t + Z * (h * t * (t - 1)) for t in np.linspace(0, 1, 12)],
        np.linspace(0.00185, 0.00055, 12) * scale,
        "644225",
        7,
    )
    ids = np.arange(n)
    t = (ids + rnd(0.1, 0.92, n)) / n
    sign = (-1.0) ** ids
    base = p + (b - p) * t[:, None] + Z * (h * t * (t - 1))[:, None]
    ang = rnd(-0.33, 0.93, n) + twist * sign
    d = unit(
        x * sign[:, None] * np.cos(ang[:, None])
        + y * np.sin(ang[:, None])
        + e * (0.38 + 0.6 * t[:, None] + rnd(-0.2, 0.31, (n, 1)))
    )
    side = unit(np.cross(y, d) + rnd(-0.15, 0.15, (n, 3)))
    norm = unit(np.cross(d, side))
    length = rnd(0.023, 0.036, n) * (1.09 - 0.38 * t) * scale
    w = rnd(0.00086, 0.00142, (n, 1)) * side * scale
    verts = []
    nr = []
    col = []
    colors = paint("385a32") * (1.0 - t[:, None] * 0.62) + paint("568c56") * (t[:, None] * 0.73)
    colors *= rnd(0.65, 1.19, (n, 1))
    for v, girth in [(0.0, 0.34), (0.3, 0.95), (0.76, 1.0), (0.95, 0.70), (1, 0.14)]:
        mid = base + d * length[:, None] * v + 0.0045 * norm * v * v
        for sx in [-1, 0, 1]:
            verts.append(mid + girth * w * sx + (0.00026 * norm if sx == 0 else 0))
            nr.append(unit(norm + sx * 0.32 * side - 0.23 * v * d))
            col.append(colors * (0.62 + 0.60 * v) * ([1, 0.82, 1.13][sx + 1]))
    pack = lambda a: np.stack(a, 1).reshape(-1, 3)
    F = rows(5, 3)[:, ::-1][None, :, :] + 15 * np.arange(n)[:, None, None]
    S.add("Tips", pack(verts), F.reshape(-1, 3), pack(col), pack(nr))


# The bauble wire goes over the branch at H, leaving the centre 8 mm free.
p = H - 0.009 * E
L = p - 0.125 * D + 0.045 * Z - 0.002 * E
R0 = p + 0.128 * D + 0.069 * Z - 0.038 * E
tube(
    "SprigWood",
    [L, 0.5 * (L + p) - 0.007 * Z, p, H, R0 - 0.084 * D - 0.048 * Z, R0],
    np.array([0.0015, 0.0026, 0.0035, 0.0038, 0.0032, 0.0016]),
    "8b5930",
    10,
)
sprout(H - 0.008 * D, L, 0.009, 78, 1.06)
sprout(H + 0.011 * D, R0, 0.028, 88, 1.04)
for i in range(5):
    side = (-1) ** i
    p = H + side * (0.027 + 0.016 * i) * D + Z * (0.006 + 0.005 * i) + E * (-0.014)
    sprout(
        p,
        p + D * side * rnd(0.024, 0.067) + Z * rnd(0.02, 0.07) + E * rnd(-0.035, 0.047),
        0.014,
        37,
        0.86,
        side * 0.13,
    )
for j in range(12):
    p = tips[g.integers(0, len(tips))]
    if math.dist(p, hero) < 0.19:
        continue
    sprout(p, p + unit(p - O - p[2] * Z) * 0.044 + 0.036 * Z, 0.01, 32, 0.94)
# A few unswept needles at the foot. Bark buttresses have the same zero level as the oak floor.
for j in range(63):
    a = rnd(0, T)
    f = az(a)
    l = rnd(0.007, 0.025)
    ds = np.linspace(0, 1, 8)
    tube(
        "Root",
        [
            O
            + f * (0.046 + l * (1 - t) ** 3 + 0.007 * (1 - t))
            + Z * 0.26 * t
            + az(a + 1.57) * 0.003 * sin(t * 7 + j)
            for t in ds
        ],
        rnd(0.002, 0.005) * np.maximum(0.23, 1.0 - ds),
        "6a4124" if j % 3 else "936344",
        5,
    )
for i in range(195):
    a = rnd(0, T)
    d = rnd(0.065, 0.42) * rnd(0.46, 1)
    o = O + d * az(a) + Z * 0.00165
    e = az(rnd(0, T))
    s = unit(np.cross(e, Z))
    S.add(
        "SprigWood",
        [o - s * 0.001, o + s * 0.001, o + 0.018 * e + 0.001 * Z, o + 0.026 * e],
        [[0, 1, 2], [1, 2, 3]],
        "344228" if i % 5 else "a58756",
    )
# More than one depth of warm practicals to keep a real falloff behind the hero.
for i in range(175):
    t = rnd(0.04, 0.996)
    z = 0.36 + t * 1.80
    r = R(z) * rnd(0.66, 1.08)
    a = rnd(0, 2 * pi)
    b = O + r * az(a) + z * Z
    if math.dist(b, hero) < 0.15:
        continue
    sphere("Pinlight", b, rnd(0.0025, 0.0054), "ffad42" if i % 3 else "ffd381", 9, 5)
# Finely punched rim along the ridges of the topper
center = O + Z * 2.345
front = az(-0.78)
right = az(0.79)
for i in range(5):
    a = i * T / 5
    v = right * sin(a) + Z * cos(a)
    for j in range(1, 9):
        f = j / 10.0
        p = center + front * (0.046 * (1 - f) + 0.002) + v * 0.15 * f
        sphere("Pinlight", p, 0.0022 * (1 - 0.38 * f), "ffca60", 8, 5)
# Save the native Blender meshes before handoff, retaining the exact point colours.
P = H + E * 0.0235 + Z * 0.0034
sprout(P - 0.015 * E, P + 0.015 * E + 0.005 * Z, 0.004, 29, 0.64, 0.11)
for j in range(3):
    a = j * 2.399
    p = P + 0.014 * E + 0.0055 * Z
    sphere(
        "SprigWood",
        p + (D * sin(a) + Z * cos(a)) * 0.00097,
        0.00193,
        ["955634", "6e3822", "8d542d"][j],
        11,
        6,
        (1.17, 1.11, 0.83),
    )
# Warmer internal lights between the lowest two tiers and the champagne paper.
for j in range(106):
    a = rnd(-2.5, 0.85)
    z = rnd(0.275, 0.932)
    p = O + R(z) * rnd(0.72, 1.00) * az(a) + z * Z
    if np.linalg.norm(p - hero) < 0.205:
        continue
    sphere(
        "Pinlight",
        p,
        rnd(0.0026, 0.0048),
        "ffbc55" if j % 2 else "ffa637",
        10,
        6,
        (1.0, 1.0, 1.18),
    )

S.save("Botany.glb")
