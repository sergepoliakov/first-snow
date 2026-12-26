"""Window fir. Christmas Eve, silk edition. Crown in metres."""

import math
import numpy as np
from meshio_fir import Scene, paint, unit
from math import sin, cos, pi, radians

S = Scene()
T = 2 * pi
g = np.random.default_rng(1625)
rnd = g.uniform
O = np.array([0.90, 7.90, 0.0])
Z = np.array([0, 0, 1.0])


def az(a):
    return np.array([cos(a), sin(a), 0.0])


def rows(n, m, loop=False):
    a = (np.arange(n - 1)[:, None] * m + np.arange(m if loop else m - 1)[None, :]).ravel()
    b = a + 1 if not loop else a // m * m + (a + 1) % m
    return np.stack([a, b, b + m, a, b + m, a + m], 1).reshape(-1, 3)


rig = (0, 0, 0, 0)


def tags(uv, n):
    a = np.repeat(np.array(uv).reshape(-1, 4), n, axis=0)
    return a[:, :2], a[:, 2:]


def tube(key, P, rad, c, k=8):
    P = np.asarray(P)
    d = unit(np.gradient(P, axis=0))
    v = unit(np.cross(d, ([0, 1.0, 0.06] if abs(d[0, 1]) < 0.86 else [1.0, 0, 0.08])))
    u = np.cross(d, v)
    a = np.arange(k) * T / k
    N = v[:, None, :] * np.cos(a)[None, :, None] + u[:, None, :] * np.sin(a)[None, :, None]
    Q = P[:, None, :] + N * np.broadcast_to(rad, (len(P),))[:, None, None]
    S.add(
        key,
        Q.reshape(-1, 3),
        rows(len(P), k, True),
        c,
        N.reshape(-1, 3),
        *(tags(rig, len(P) * k) if key == "Bark" else ())
    )


def lathe(key, pos, curve, color, k=36, gain=0, flutes=24):
    r, h = np.array(curve).T
    a = np.arange(k) * T / k
    R = r[:, None] * (1 + gain * np.sin(flutes * a)[None, :])
    p = np.stack((R * np.cos(a), R * np.sin(a), np.broadcast_to(h[:, None], R.shape)), 2)
    S.add(key, p.reshape(-1, 3) + pos, rows(len(r), k, True), color)


def sphere(key, C, r, c, k=26, l=16, s=(1, 1, 1)):
    phi = np.linspace(-pi / 2 + 0.0004, pi / 2 - 0.0004, l + 1)[:, None]
    a = np.arange(k)[None, :] * T / k
    n = np.stack(
        [
            np.cos(phi) * np.cos(a),
            np.cos(phi) * np.sin(a),
            np.broadcast_to(np.sin(phi), (l + 1, k)),
        ],
        2,
    ).reshape(-1, 3)
    S.add(key, C + n * r * s, rows(l + 1, k, True), c, unit(n / s))


def beadline(key, pos, major, minor, c, seg=64):
    a = np.linspace(0, 2 * pi, seg + 1)
    tube(key, pos + major * np.stack([np.cos(a), np.sin(a), a * 0], 1), minor, c, 6)


def R(z):
    return 0.59 * max(0, 1 - (z - 0.32) / 1.97) ** 0.697 + 0.024


if __name__ == "__main__":
    # Each twig has a parent centre line; needles share no planar image or alpha cards.
    twigrig = []
    woodrig = []
    twig = []
    tip = []
    wood = []
    root = O.copy()
    knots = np.linspace(0, 2.30, 150)
    tube(
        "Bark",
        [root + Z * z for z in knots],
        np.interp(
            knots,
            (0, 0.05, 0.15, 0.6, 1.34, 2.17, 2.30),
            [0.065, 0.054, 0.043, 0.036, 0.025, 0.011, 0.003],
        ),
        "583721",
        26,
    )
    for j in range(21):
        a = rnd(0, T)
        t = np.linspace(0, 1, 12)
        P = np.array(
            [
                root
                + az(a + 0.18 * sin(8 * f + a)) * (0.044 - 0.013 * f + 0.01 * math.exp(-f * 10))
                + Z * 0.84 * f
                for f in t
            ]
        )
        tube("Bark", P, 0.0026 * rnd(0.6, 1.5), "79533a" if j % 2 else "362117", 5)

    def sprig(p, d, scale=1):
        twigrig.append(rig)
        twig.append((p, p + d, scale))

    def stick(a, b, r):
        woodrig.append(rig)
        wood.append((a, b, r))

    def branch(z, theta, L, i, top, hero=False):
        global rig
        rig = (z, 0.113 + 0.088 * sin(theta * 7.54 + i), cos(theta), -sin(theta))
        E = az(theta)
        D = az(theta + pi / 2)
        c = root + z * Z
        amp = rnd(-0.155, 0.155)
        bend = rnd(-0.09, 0.052)
        lift = rnd(0.18, 0.34)
        flair = rnd(-0.032, 0.029)

        def func(t):
            return c + L * (
                t * E
                + (amp * t * t + 0.011 * sin(8 * t + i) * t) * D
                + Z
                * (
                    (top * 0.54 - 0.286 + bend) * t
                    + lift * t**3.8
                    + 0.021 * t * sin(8 * t + i)
                    + flair * sin(t * pi)
                )
            )

        n = max(8, round(L * 29))
        P = [func(f) for f in np.linspace(0, 1, n)]
        tube("Bark", P, np.linspace(0.0085, 0.0017, n) * (0.72 + 0.38 * L), "624326", 7)
        for j in range(1, n):
            sprig(P[j - 1], P[j] - P[j - 1], 1)
        tip.append((P[-1], E, theta))
        for s in [-1, 1]:
            for j, f in enumerate(np.linspace(0.145, 0.984, max(4, int(25 * L)))):
                f += rnd(-0.018, 0.018)
                p = func(f)
                sk = unit(
                    E * rnd(0.47, 0.95)
                    + D * s * rnd(0.76, 1.14)
                    + Z * rnd(-0.34, 0.35)
                    + top * 0.28
                    + 0.15 * f**4
                )
                l = (L * (0.419 - 0.245 * f) + 0.023) * rnd(0.68, 1.28)
                q = sk * l
                stick(p, p + q, 0.00175)
                sprig(p, q, 1.0)
                for h in range(max(2, int(l / 0.020))):
                    a = 0.15 + 0.795 * (h + 0.35) / max(2, int(l / 0.020))
                    v = unit(
                        sk * 0.67
                        + (-D * s * 0.76 + E * 0.47) * (-1 if h % 2 else 1)
                        + Z * rnd(-0.18, 0.79)
                    )
                    w = v * (0.019 + 0.34 * l * (1 - 0.64 * a)) * rnd(0.76, 1.18)
                    b = p + a * q
                    stick(b, b + w, 0.00088)
                    sprig(b, w, rnd(0.82, 1.16))

    for i, z in enumerate(
        [
            0.34,
            0.45,
            0.585,
            0.672,
            0.819,
            0.955,
            1.027,
            1.158,
            1.314,
            1.429,
            1.539,
            1.70,
            1.84,
            1.925,
            2.029,
            2.14,
        ]
    ):
        top = i / 15
        m = int(11 - 4.5 * top) + [1, -2, 2, -1][i % 4] + int(rnd(0, 2))
        start = rnd(-0.5, 0.5) + i * 2.39
        for j in range(m):
            a = start + (j + rnd(-0.24, 0.24)) * T / m
            length = (
                R(z)
                * rnd(0.84, 1.118)
                * (
                    1.0
                    + 0.065 * sin(3 * a + z * 5)
                    + 0.052 * sin(a * 7 - z * 2)
                    + 0.053 * cos(i * 2.7)
                )
            )
            if abs((a + 0.81 + pi) % T - pi) < 0.42 and 0.94 < z < 1.29:
                length = min(length, 0.30)
            if 0.7 > z and cos(a) > 0.5:
                length = min(length, 0.644)
            if sin(a) > 0.3 or cos(a) < -0.3:
                length = min(length, 0.564 / max(sin(a), -cos(a), 0.2))
            branch(z + rnd(-0.046, 0.036), a, length, i + j, top)
            # Some older limbs carry a second, shorter, upturned spray in the gap.
            if (2 * i + 3 * j) % 8 < 3:
                branch(
                    z + 0.062,
                    a + 0.22 + 0.09 * sin(i + j),
                    length * rnd(0.62, 0.88),
                    i + j + 5,
                    min(1, top + 0.21),
                )
    for j in range(6):
        rig = (2.10, 0.07, cos(j * T / 6), -sin(j * T / 6))
        d = 0.095 * az(j * T / 6) + Z * 0.165
        stick(root + 2.10 * Z, root + 2.10 * Z + d, 0.003)
        sprig(root + 2.10 * Z, d)
    sprig(root + 2.095 * Z, Z * 0.21)
    # A free tip facing the red macro bauble. Kept clear of the branch immediately below it.
    theta = -0.81
    rig = (1.248, 0.09, cos(theta), -sin(theta))
    E = az(theta)
    D = az(theta + pi / 2)
    H = root + E * 0.487 + Z * 1.224
    P = np.array(
        [
            root + E * (0.507 * t) + Z * (1.248 - 0.064 * t + 0.041 * t**4)
            for t in np.linspace(0, 1, 22)
        ]
    )
    H = P[-2]
    hero = H - Z * 0.096
    tube("Bark", P, np.linspace(0.008, 0.0028, len(P)), "735133", 12)
    for a, b in zip(P[:-1], P[1:]):
        sprig(a, b - a)
    for j in range(27):
        b = P[4 + j // 2]
        d = E * 0.04 + D * (-1 if j % 2 else 1) * rnd(0.035, 0.089) + Z * rnd(0.001, 0.044)
        stick(b, b + d, 0.0011)
        sprig(b, d)
    print("twigs", len(twig), "hero", hero, flush=True)
    A, B, Rd = map(np.array, zip(*wood))
    e = unit(B - A)
    x = unit(np.cross(e, [0.0, 0.07, 1.0]))
    y = np.cross(e, x)
    k = 4
    a = np.arange(k) * T / k
    N = x[:, None, :] * np.cos(a)[None, :, None] + y[:, None, :] * np.sin(a)[None, :, None]
    V = np.concatenate(
        (A[:, None, :] + N * Rd[:, None, None], B[:, None, :] + N * Rd[:, None, None] * 0.39), 1
    )
    F = rows(2, k, True)[None, :, :] + (np.arange(len(A)) * 2 * k)[:, None, None]
    S.add(
        "Bark",
        V.reshape(-1, 3),
        F.reshape(-1, 3),
        "69492d",
        np.tile(N, (1, 2, 1)).reshape(-1, 3),
        *tags(woodrig, 2 * k)
    )
    # Curved, tapering individual needles. Twin face normals follow each stem and brighten at the tip.
    A, B, G = map(np.array, zip(*twig))
    L = np.linalg.norm(B - A, axis=1)
    K = np.maximum(7, (L / 0.00214).astype(int))
    count = 0
    for batch in np.array_split(np.arange(len(A)), 8):
        ids = np.repeat(batch, K[batch])
        n = len(ids)
        count += n
        jj = np.arange(n) - np.repeat(np.cumsum(K[batch]) - K[batch], K[batch])
        f = (jj + rnd(0.03, 0.96, n)) / K[ids]
        M = B[ids] - A[ids]
        v = unit(M)
        u = unit(np.cross(v, [0.027, 0, 1.0]))
        b = np.cross(u, v)
        a = (
            np.pi * jj
            + np.sin(jj * 1.35) * 1.03
            + rnd(-0.41, 0.41, n)
            + np.repeat(rnd(-0.3, 0.3, len(batch)), K[batch])
        )
        dr = unit(
            v * rnd(0.37, 1.24, (n, 1))
            + u * np.cos(a[:, None])
            + 0.7 * b * np.sin(a[:, None])
            + Z * rnd(-0.15, 0.51, (n, 1))
        )
        side = unit(np.cross(dr, b + 0.16 * v))
        nn = unit(np.cross(side, dr))
        nn[nn[:, 2] < 0] *= -1
        p = A[ids] + M * f[:, None]
        l = G[ids] * rnd(0.018, 0.034, n) * (1.11 - 0.27 * f)
        w = side * rnd(0.00073, 0.00129, (n, 1))
        mid = p + dr * (l * 0.56)[:, None] + 0.0008 * nn
        end = p + dr * l[:, None] + nn * (0.0017 + 0.0022 * f[:, None])
        # Camera-side patches carry a second bend. Distant needles use a tapered two-triangle strip.
        close = np.linalg.norm(p - hero, axis=1) < 0.318
        mult = (
            rnd(0.77, 1.20, n)
            * (0.70 + 0.32 * f)
            * np.clip(np.linalg.norm((p - root)[:, :2], axis=1) * 1.35 + 0.51, 0.57, 1.0)
        )
        shade = np.repeat(rnd(0.0, 1.0, len(batch)), K[batch])[:, None]
        tint = (paint("153d30") * (1 - shade) + paint("648958") * shade) * mult[:, None]
        for hi in [False, True]:
            mask = close == hi
            idx = np.where(mask)[0]
            if not len(idx):
                continue
            if hi:
                verts = [
                    p - 0.41 * w,
                    p + 0.41 * w,
                    mid - w,
                    mid + w,
                    end - 0.46 * w,
                    end + 0.46 * w,
                ]
                norms = [
                    nn - 0.59 * side,
                    nn + 0.59 * side,
                    nn - 0.44 * side,
                    nn + 0.44 * side,
                    nn - 0.25 * side + 0.26 * dr,
                    nn + 0.25 * side + 0.26 * dr,
                ]
                cols = [0.58, 0.67, 0.87, 1, 1.39, 1.52]
            else:
                verts = [p - w, p + w, end - 0.34 * w, end + 0.34 * w]
                norms = [
                    nn - 0.44 * side,
                    nn + 0.44 * side,
                    nn - 0.31 * side + 0.18 * dr,
                    nn + 0.31 * side + 0.18 * dr,
                ]
                cols = [0.61, 0.69, 1.24, 1.43]
            pack = lambda seq: np.stack([x[idx] for x in seq], axis=1).reshape(-1, 3)
            index = (
                rows(len(verts) // 2, 2)[None, :, :]
                + (np.arange(len(idx)) * len(verts))[:, None, None]
            )
            # Face the interpolated normal; both faces remain visible in the UE foliage material.
            rev = np.sum(np.cross(side[idx], dr[idx]) * nn[idx], axis=1) < 0
            index[rev] = index[rev, :, ::-1]
            S.add(
                "Spray" + str(batch[0] // (len(A) // 4 + 1)),
                pack(verts),
                index.reshape(-1, 3),
                pack([tint * x for x in cols]),
                unit(pack(norms)),
                *tags(np.array(twigrig)[ids[idx]], len(verts))
            )
    print("needles", count, flush=True)
    S.save("Spruce.glb")
    np.savez("tree.npz", tips=np.array([t[0] for t in tip]), hero=hero, H=H, count=count)
