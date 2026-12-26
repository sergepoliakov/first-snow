"""The six-armed snow crystal. Model tiny facets at enlarged import scale."""

import numpy as np
from fir import S, T, cos, rnd, sin, unit

X = np.array((1.0, 0.0, 0.0))


def vec(a):
    return np.array([0.0, sin(a), cos(a)])


pos = []
norm = []
colors = []
faces = []


def face(p, c, jitter=0.0):
    a = np.array(p)
    N = unit(np.cross(a[1] - a[0], a[2] - a[0]))
    if N[0] < 0:
        N = -N
        a = a[::-1]
    start = len(pos)
    norm.extend([N] * len(a))
    pos.extend(a)
    colors.extend([[c, max(0.01, min(0.99, jitter)), rnd(0.025, 0.975)]] * len(a))
    faces.extend((start, start + i, start + i + 1) for i in range(1, len(a) - 1))


def blade(p, e, l, w, h, kind=0, flat=0.61):
    b = np.cross(e, X)
    q = p + l * e
    # Cross section, from glass knife edge to basal plane, to a diagonal growth step along the axis.
    a = np.array([-0.99, -0.86, -0.72, -0.19, -0.11, 0.0, 0.11, 0.19, 0.72, 0.86, 0.99])
    xs = np.array([-0.19, 0.06, 0.17, 0.21, 0.24, 0.32, 0.24, 0.21, 0.17, 0.06, -0.19])
    if kind == 1:
        xs *= 1.18
    if kind == 2:
        a = np.array([-0.99, -0.69, 0.69, 0.99])
        xs = np.array([-0.24, 0.08, 0.08, -0.24])
    k = (
        [0.78, 0.52, 0.07, 0.64, 0.83, 0.49, 0.62, 0.085, 0.65, 0.82]
        if kind == 1
        else [0.80, 0.49, 0.05, 0.25, 0.39, 0.27, 0.21, 0.05, 0.52, 0.83]
    )
    if kind == 2:
        k = [0.72, 0.15, 0.83]
    h0 = p + h * X
    h1 = q + h * X
    for t in [0]:
        for s in [0, 1]:
            ends = []
            for u, v in zip(a, xs):
                end = h1 - e * w * (abs(u) * flat) if s else h0 + e * w * (abs(u) * 0.39)
                ends.append(end + b * w * u * (1 if s else 0.78) + X * v * w)
            if not s:
                prev = np.array(ends)
        for j in range(len(a) - 1):
            face(
                [prev[j], prev[j + 1], ends[j + 1], ends[j]], k[j], 0.21 + 0.62 * j / (len(a) - 1)
            )
        for j in range(len(a) - 1):
            shift = (e * 0.135 - X * 0.208) * w
            face([ends[j], ends[j + 1], ends[j + 1] + shift, ends[j] + shift], 0.88, 0.56)
        for z in [-1, 1]:
            i = 0 if z < 0 else -1
            face([prev[i], ends[i], ends[i] - X * w * 0.24, prev[i] - X * w * 0.24], 0.94, 0.31)


def platelet(c, r, z, style=0, phase=0.0):
    ring = np.array([vec(j * T / 6 + phase) for j in range(6)])
    rings = [
        (1.0, -0.185),
        (0.86, 0.0),
        (0.75, 0.109),
        (0.53, 0.083),
        (0.32, 0.089),
        (0.15, 0.045),
    ]
    if style == 1:
        rings = [(1.0, -0.23), (0.54, 0.16), (0.12, 0.23)]
    base = c + X * z
    outer = base + r * (ring - X * 0.25)
    for i, (v, h) in enumerate(rings):
        inner = base + r * (ring * v + X * h)
        for j in range(6):
            c1 = [0.92, 0.67, 0.43, 0.1, 0.36, 0.16][i] if not style else [0.91, 0.84, 0.54][i]
            face([outer[j - 1], outer[j], inner[j], inner[j - 1]], c1, 0.09 + 0.15 * j)
        outer = inner
    face(outer, 0.27, 0.23)


def notch(p, e, w, l):
    d = np.cross(e, X)
    for sg in [-1, 1]:
        b = p - d * w * sg
        u = p + e * l
        face([p, b, u], 0.62 if sg < 0 else 0.86, 0.66)


def seed(p, e, L, w, h):
    d = np.cross(e, X)
    for j in range(int(L * 2.9)):
        t = rnd(0.1, 0.93)
        s = rnd(-0.74, 0.74)
        if abs(s) < 0.29:
            s *= 0.3
        q = p + t * L * e + w * d * s
        platelet(q, rnd(0.031, min(0.117, w * 0.60)), h + w * 0.24, 1)


scheme = [
    (0.118, 0.108, 0.212),
    (0.201, 0.135, 0.315),
    (0.288, 0.225, 0.385),
    (0.422, 0.319, 0.413),
    (0.518, 0.174, 0.282),
    (0.61, 0.231, 0.389),
    (0.738, 0.166, 0.308),
    (0.815, 0.103, 0.233),
    (0.902, 0.065, 0.186),
]
for j in range(6):
    a = j * T / 6
    E = vec(a)
    D = np.cross(E, X)
    L = 13.1 * rnd(0.956, 1.021)
    blade(0.31 * E, E, L - 0.31, 0.366 * rnd(0.91, 1.11), 0.084, 1)
    seed(0.51 * E, E, L - 0.54, 0.337, 0.104)
    for s in [-1, 1]:
        B = vec(a + s * T / 6)
        C = vec(a + s * 2 * T / 6)
        for i, (r, b, w) in enumerate(scheme):
            length = L * b * rnd(0.79, 1.095)
            x = rnd(1.0, 1.21) * w
            center = E * (r * L + rnd(-0.092, 0.092))
            h = rnd(-0.052, 0.015)
            blade(center, B, length, x, h)
            if i in (2, 3, 5, 6):
                for k, t in enumerate([0.28, 0.48, 0.69]):
                    if rnd(0, 1) > 0.85:
                        continue
                    px = center + B * t * length
                    end = length * (1.0 - t) * rnd(0.28, 0.55)
                    blade(px, E if k != 1 else C, end, x * rnd(0.35, 0.62), h - 0.049, 2)
                    if i == 3 and k < 2:
                        blade(px, C if k != 1 else E, end * 0.77, x * 0.46, h - 0.074, 2)
            if length > 1.3:
                seed(center, B, length, x, h)
                # Terrace growth and fine reentrant notches at the basal edge.
                for v0 in [0.245, 0.505, 0.68]:
                    if rnd(0, 1) < 0.61:
                        q0 = center + v0 * B * length
                        d0 = np.cross(B, X) * x * (1.0 if rnd(0, 1) < 0.5 else -1.0)
                        blade(
                            q0 + d0 * 0.72,
                            B,
                            length * rnd(0.094, 0.23),
                            rnd(0.23, 0.55) * x,
                            h - 0.023,
                            2,
                        )
                        platelet(q0 + d0 * 0.79, rnd(0.068, 0.168), h + 0.051, 1)
                for v0 in [0.66, 0.87]:
                    d0 = np.cross(B, X) * x * 0.72
                    q0 = center + B * (length * v0) + X * (h + 0.228 * x)
                    vv = q0 + 0.31 * x * B
                    face([q0 + d0, vv, vv - B * 0.049], 0.78, 0.65)
                    face([q0 - d0, vv, vv - B * 0.044], 0.62, 0.31)
                for f in np.linspace(0.21, 0.90, int(1.4 * length)):
                    notch(
                        center + B * f * length + X * (h + x * 0.26),
                        E,
                        x * 0.073,
                        rnd(0.16, 0.69) * x,
                    )
            if i in (4, 6, 7) and rnd(0, 1) < 0.53:
                platelet(center + E * 0.38 + B * 0.10, rnd(0.115, 0.212), 0.012, 0)
        for i in range(14):
            b = j * 2.33 + i * 2.54 + s
            dist = (i + rnd(0.01, 0.72)) * 0.75 + 1.3
            center = E * dist + D * (0.19 * s)
            size = rnd(0.058, 0.175)
            blade(center, B, rnd(0.27, 0.78), size, 0.085, 2)
            if i % 2:
                platelet(center + B * 0.314, size, 0.127, 1)
        for k in range(46):
            d = rnd(0.058, 0.97)
            p = E * d * L + D * (s * rnd(0.14, 0.34))
            platelet(p, rnd(0.031, 0.119), 0.147, 1)
    for t in [0.156, 0.186, 0.245]:
        if t < 0.2:
            blade(E * t * L, vec(a + 2 * T / 6), t * L, 0.083 if t > 0.17 else 0.059, -0.021, 2)
    for t in [0.42, 0.58, 0.83, 0.94]:
        notch(E * t * L + X * 0.216, E, 0.037, 0.48)
platelet(X * 0.0, 1.44, 0.181, 0, T / 12)
platelet(X * 0.0, 0.81, 0.321, 0)
platelet(X * 0.0, 0.386, 0.431, 0, T / 12)
# Import a hundred times larger for sub-millimetre facets. Actor restores metric size.
P = np.array(pos) * 0.001
S.add("Crystal", P * 100, faces, colors, norm, P[:, 1:] * 30 + 0.5)
S.save("DecemberIce.glb")
np.savez("crystal.npz", p=P, f=faces, c=colors, n=norm)
