"""The ribbon, red glass ornament, lights, star and eight packages."""

import math
import numpy as np
from fir import (
    O,
    R,
    S,
    T,
    Z,
    az,
    beadline,
    cos,
    g,
    lathe,
    paint,
    pi,
    rnd,
    rows,
    sin,
    sphere,
    tube,
    unit,
)

data = np.load("tree.npz")
hero = data["hero"]
tips = data["tips"]
H = data["H"]
gold = "e7ae54"
brass = "ae7536"
red = "ad0c1c"


def mark(keys, center, v, offset):
    for x in keys:
        arr = S.groups.get(x, [])
        for i in range(len(arr) - 1, -1, -1):
            p, f, c, n, uv, w = arr[i]
            if w is not None:
                break
            arr[i] = (
                p,
                f,
                c,
                n,
                np.tile((center[0] - 0.9, center[1] - 7.9), (len(p), 1)),
                np.tile((center[2], v + offset), (len(p), 1)),
            )


def ball(key, o, r, c, a, major=False):
    sphere(key, o, r, c, 144 if major else 40, 90 if major else 24)
    # Pressed brass scalloped cap, lip, crimp lines, loop, and a fine hanging wire to the twig.
    m = r / 0.055
    cap = o + Z * (r - 0.001 * m)
    lathe(
        "Gilt",
        cap,
        [
            (0.0118 * m, 0),
            (0.0116 * m, 0.001 * m),
            (0.0105 * m, 0.008 * m),
            (0.0092 * m, 0.0095 * m),
            (0.006 * m, 0.01 * m),
            (0.00025, 0.01 * m),
        ],
        gold,
        96 if major else 30,
        0.055,
        24 if major else 10,
    )
    if major:
        for i in range(18):
            A = T * i / 18
            end = cap + 0.0115 * az(A)
            sphere("Gilt", end, 0.00135, gold, 12, 6, (1, 1, 1.3))
        for z, rad in [(0.0017, 0.0118), (0.008, 0.0105), (0.010, 0.009), (0.0101, 0.0046)]:
            beadline("Gilt", cap + Z * z, rad, 0.00049, gold)
        for i in range(36):
            a0 = T * i / 36
            tube(
                "Gilt",
                [cap + 0.01085 * az(a0) + Z * 0.002, cap + 0.0098 * az(a0) + Z * 0.0079],
                0.00028,
                "f8c877",
                5,
            )
    d = az(a + pi / 2)
    e = az(a)
    hook = cap + 0.009 * m * Z
    h = hook + Z * 0.0059 * m
    tube(
        "Gilt",
        [
            h + 0.0062 * m * (d * cos(t) + Z * sin(t))
            for t in np.linspace(-pi / 2, 1.5 * pi, 36 if major else 16)
        ],
        0.00064 * m,
        gold,
        7,
    )
    q = h + Z * 0.005 * m
    v = [
        q + d * 0.001 * m,
        q + d * 0.0013 * m + Z * 0.003 * m,
        (q + H) * 0.5 if major else (q + hook + Z * 0.022 * m) * 0.5,
    ]
    end = H if major else o + Z * (r + 0.029 * m)
    v = (
        v[:2]
        + [end + d * 0.0016 * m - Z * 0.0037 * m]
        + [end + 0.0037 * m * (d * cos(t) + Z * sin(t)) for t in np.linspace(-0.42, 3.77, 14)]
    )
    tube("Gilt", v, 0.00044 * m, "d4a24c", 7)


def ribbon():
    # A bias-cut ribbon held by successive tucks. Arc length is also the silk warp coordinate.
    angles = np.linspace(10.08, 30.91, 2273)
    P = []
    col = []
    for a in angles:
        t = (a - 10.08) / 20.83
        r0 = R(0.415 + 1.69 * t)
        j = 4.76 * (a - 17.52) + 0.47 * sin(2.2 * a) + 0.23 * sin(a * 5.2)
        pull = ((1 + cos(j)) * 0.5) ** 4
        off = a - 18.0396
        center = np.exp(-((off / 0.37) ** 2))
        z = (
            0.455
            + t * 1.69
            + 0.036 * sin(2.15 * a + 1.8)
            + 0.022 * cos(a)
            + (0.031 + 0.011 * sin(3 * a)) * cos(j)
            + 0.022 * pull
        )
        z += center * (1.001 - z + 0.12 * off)
        E = az(a)
        L = az(a + pi / 2)
        r = (
            R(z)
            + 0.043
            + 0.022 * sin(4 * a + 0.5)
            - 0.059 * pull
            + 0.012 * sin(6.6 * a)
            + 0.016 * sin(2.1 * a)
        )
        r += center * (0.510 + 0.034 * sin(9 * off + 0.46) - r)
        p = O + E * r + Z * z
        roll = (
            0.27 * sin(2.21 * a + 0.9)
            + 0.41 * sin(5.1 * a + 1.9)
            + 0.21 * cos(8.2 * a)
            + 0.23
            + (0.86 * sin(2.89 * a) + 0.28) * pull
        )
        roll = roll * (1 - 0.80 * center) + (0.305 + 0.43 * sin(9 * off)) * center
        w = 0.0455 * (1 - 0.225 * t) * (1 - 0.33 * pull)
        y = Z * cos(roll) + E * sin(roll)
        n = E * cos(roll) - Z * sin(roll)
        v = np.linspace(-1, 1, 43)[:, None]
        fold = (
            0.0056 * np.cos(4.65 * v + 1.5 * sin(3.78 * a) + 0.66 * sin(j + 0.4))
            + 0.0021 * np.cos(8.4 * v + 2.7 * sin(2.7 * a))
            + 0.002 * np.sin(5.8 * v - 7.45 * a)
        )
        fold += pull * (
            0.006 * np.sin(7.4 * v - j) + 0.0026 * np.cos(11.7 * v + 6 * a)
        ) + 0.0012 * np.cos(10 * v + 12 * a)
        fold += center * (
            0.0047 * np.sin(3.4 * v + 10 * off) + 0.003 * np.cos(6.4 * v - 18 * off)
        )
        fold += np.maximum(np.abs(v) - 0.87, 0) ** 2 * 0.097
        pts = p + w * y * v + n * fold + L * v * (0.005 * sin(3.7 * a) + 0.012 * pull)
        P.append(pts)
        col.append(
            paint("9e1018")
            * (
                0.85
                + 0.11 * np.sin(4.3 * v + 1.7 * sin(3 * a))
                + 0.06 * np.cos(9 * v - 3 * a)
                - 0.14 * pull
                + 0.08 * np.sin(2.7 * a + v)
            )
        )
    P = np.array(P)
    fa = rows(len(P), P.shape[1])[:, ::-1]
    tangent = np.gradient(P, axis=0)
    across = np.gradient(P, axis=1)
    n = unit(np.cross(tangent, across))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 21], axis=0), axis=1))]
    uv = np.stack(np.broadcast_arrays(d[:, None] / 0.060, np.linspace(0, 1.45, 43)[None, :]), 2)
    coord = np.stack([d / d[-1], (angles - 10.08) / 20.83], 1)
    S.add(
        "Velvet",
        P.reshape(-1, 3),
        fa,
        np.array(col).reshape(-1, 3),
        n.reshape(-1, 3),
        uv.reshape(-1, 2),
        np.repeat(coord, 43, axis=0),
    )
    # Rolled selvedge in deep red silk with twin strands of pale spun gold.
    for i, sg in [(0, 1), (-1, -1)]:
        tube("Braid", P[:, i], 0.00080, "a52b24", 6)
        tube("Braid", P[:, i] + 0.00053 * n[:, i], 0.00049, "e3b46a", 6)
        h = i + sg
        for shift in [0, pi]:
            u = d[:, None] * T / 0.012 + shift
            tube(
                "Braid",
                P[:, h]
                + n[:, h] * (0.00045 + 0.00027 * np.sin(u))
                + unit(across[:, h]) * 0.00029 * np.cos(u),
                0.00029,
                "d49c4b" if shift else "ffe4a5",
                5,
            )
        tube("Braid", P[:, i + 2 * sg] + n[:, i + 2 * sg] * 0.00044, 0.00022, "e7a95b", 5)
    print(
        "silk",
        round(d[-1], 3),
        "m ; ball distance",
        np.linalg.norm(P - hero, axis=-1).min(),
        flush=True,
    )
    for j, (p, f, c, nn, uv0, uv1) in enumerate(S.groups["Braid"]):
        S.groups["Braid"][j] = (
            p,
            f,
            c,
            nn,
            np.repeat(coord, len(p) // len(P), axis=0),
            np.tile([1.1, -2.0], (len(p), 1)),
        )
    np.save("drape.npy", P)
    return P[:, 21]


rline = ribbon()
mark(["Braid"], O + Z * 1.1, -2, 0)
ball("Crimson", hero, 0.055, "aa1012", -0.81, True)
S.groups["CrownPin"] = S.groups.pop("Gilt")
chosen = [(hero, 0.055)]
for i in g.permutation(len(tips)):
    h = tips[i].copy()
    p = h - O
    if h[2] > 2.09 or h[2] < 0.39:
        continue
    a = math.atan2(p[1], p[0])
    r = rnd(0.026, 0.045) * (1.02 - 0.20 * p[2] / 2.15)
    m = r / 0.055
    o = h - Z * (r + 0.029 * m)
    if math.dist(o, hero) < 0.205:
        continue
    if any(math.dist(o, u) < r + s + 0.052 for u, s in chosen):
        continue
    if np.linalg.norm(rline - o, axis=1).min() < r + 0.044:
        continue
    chosen.append((o, r))
    j = len(chosen)
    sw = [
        "a40718",
        "d99535",
        "cab882",
        "9d0619",
        "6a141d",
        "c79047",
        "204d40",
        "cc1223",
        "b58b3a",
        "d2a256",
        "c9b988",
    ]
    c = sw[j % len(sw)]
    k = "Satin" if j % 5 == 0 else ("Brass" if j % len(sw) in [1, 2, 5, 8, 9, 10] else "Lacquer")
    ball(k, o, r, c, a)
    if j % 4 == 3:
        for dz, rr in ((-0.13, 0.00067), (0, 0.0013), (0.13, 0.00067)):
            beadline("Braid", o + Z * dz * r, r * (1 - dz * dz) ** 0.5, rr, "f4d08a", 38)
    mark([k, "Braid", "Gilt"], o, (j * 0.618033) % 1, 0)
    if len(chosen) == 94:
        break
# Individually modelled filaments on a dark braided two-wire cable.
lpos = []
for i in range(451):
    t = i / 450
    a = -1.25 + 0.044 * sin(87 * i) + T * 10.6 * (t * 0.754 + t * t * 0.246)
    z = (
        0.315
        + 1.892 * t
        + 0.047 * sin(3 * a + 0.2)
        + 0.016 * sin(7 * a + 0.2)
        + 0.019 * sin(a + 0.8)
        + 0.019 * sin(5.37 * i)
    )
    r = R(z) * (0.993 + 0.065 * sin(4 * a) + 0.051 * sin(7 * a + 0.6)) + 0.018
    # Run the cable around the back of the hero hanger and under the silk.
    inset = 0.224 * math.exp(-(((i - 200) / 3.65) ** 4)) + 0.088 * math.exp(
        -(((i - 155) / 4.7) ** 4)
    )
    b = O + az(a) * (r - inset) + Z * (z + 0.028 * cos(i * 1.12) * (inset / 0.22))
    lpos.append(b)
    b = b + az(a) * 0.007 + Z * 0.002
    if np.linalg.norm(b - hero) < 0.145 or np.linalg.norm(rline - b, axis=1).min() < 0.042:
        continue
    if any(np.linalg.norm(b - u) < r0 + 0.009 for u, r0 in chosen):
        continue
    r = rnd(0.00345, 0.0057)
    tube("Wire", [b - az(a) * 0.009 - Z * 0.005, b], 0.0039, "172e1c", 6)
    sphere(
        "Amber" if i % 7 == 0 else "Filament",
        b,
        r,
        "ff853b" if i % 7 == 0 else "ffb459",
        10,
        6,
        (1.0, 1.0, 1.37),
    )
print("wire clearance", round(np.linalg.norm(np.asarray(lpos) - hero, axis=1).min() - 0.055, 3))
tube("Wire", lpos, 0.00114, "172518", 5)
for i, (u, h, dr) in enumerate(
    [
        (-0.119, -0.056, 0.175),
        (-0.099, -0.031, 0.171),
        (-0.156, 0.031, 0.191),
        (-0.122, 0.085, 0.225),
        (0.104, 0.071, 0.138),
        (0.079, -0.028, 0.152),
        (0.121, -0.041, 0.182),
        (0.089, 0.027, 0.143),
        (0.174, 0.099, 0.167),
        (-0.030, 0.142, 0.130),
        (-0.041, -0.084, 0.203),
        (-0.183, -0.103, 0.112),
    ]
):
    e = az(-0.62)
    d = az(-0.62 + pi / 2)
    b = hero + d * u + Z * h - e * dr
    sphere(
        "Filament" if i % 4 else "Amber",
        b,
        0.0031 + 0.001 * sin(i) ** 2,
        "ffb85c" if i % 4 else "ff932c",
        12,
        6,
        (1.0, 1.0, 1.38),
    )
for i in range(90):
    a = rnd(0, T)
    z = rnd(0.38, 2.12)
    r = R(z) * rnd(0.49, 0.91)
    sphere("Filament", O + az(a) * r + Z * z, rnd(0.0028, 0.0045), "ffc876", 8, 5)
# Cut-metal topper with a folded ridge, bevel cord and relief.
center = O + 2.345 * Z
front = az(-0.78)
right = az(0.79)


def star(center, s, front, right, key="Star", trim=True):
    points = [
        center
        + s * (1 if j % 2 == 0 else 0.463) * (sin(pi * j / 5) * right + cos(pi * j / 5) * Z)
        for j in range(10)
    ]
    for i in range(10):
        a = points[i]
        b = points[(i + 1) % 10]
        for sign in (1, -1):
            top = center + s * 0.295 * sign * front
            S.add(
                key,
                np.array([a, b, top]),
                [[0, 1, 2] if sign < 0 else [1, 0, 2]],
                ("e9a440", "ffdf88", "f0b849", "bd7523")[i % 4],
            )
        if trim:
            tube("Braid", [a, b], 0.0019, "fbdca2", 6)
    if trim:
        for i in range(0, 10, 2):
            tube("Braid", [center + s * 0.30 * front, points[i]], 0.0013, "ffdca0", 5)


star(center, 0.151, front, right)
lathe(
    "Gilt", O + Z * 2.21, [(0.014, 0), (0.012, 0.034), (0.006, 0.079), (0.001, 0.106)], gold, 30
)
mark(["Gilt", "Braid"], center, 2, 0)
# Stand, hidden in the final setup by parcels
lathe(
    "Base",
    O,
    [
        (0.001, 0.004),
        (0.136, 0.004),
        (0.154, 0.017),
        (0.154, 0.041),
        (0.12, 0.049),
        (0.083, 0.071),
        (0.069, 0.126),
        (0.057, 0.128),
    ],
    "323528",
    56,
)
beadline("Base", O + 0.055 * Z, 0.11, 0.003, "b89058")
print("baubles", len(chosen), flush=True)


def gift(x, y, h, w, d, H, a, c, r, k=0):
    O1 = np.array([x, y, h])
    A = az(a)
    B = az(a + pi / 2)
    U = O1 + Z * H

    def box(key, o, w, d, h, col, bevel=0.0017):
        pts = []
        faces = []
        ns = []
        b = min(bevel, 0.34 * min(w, d, h))
        axes = [A, B, Z]
        dim = [w / 2, d / 2, h / 2]
        for i in range(3):
            for sg in [-1, 1]:
                j = (i + 1) % 3
                l = (i + 2) % 3
                t = np.array([-1, -0.76, -0.36, 0.0])

                def span(mx):
                    return np.r_[-mx + b + t * b, mx - b - t[::-1] * b]

                q = sg * axes[i] * dim[i]
                ix = len(pts)
                for v in span(dim[l]):
                    for u in span(dim[j]):
                        p = q + axes[l] * v + axes[j] * u
                        f = sum(
                            axes[m] * np.clip(np.dot(p, axes[m]), -dim[m] + b, dim[m] - b)
                            for m in range(3)
                        )
                        n = unit(p - f)
                        pts.append(o + f + b * n)
                        ns.append(n)
                faces.extend((rows(8, 8)[:, ::sg] + ix).tolist())
        S.add(key, pts, faces, col, ns)

    box("Paper", O1 + Z * (H * 0.485), w, d, H * 0.97, c, 0.0026)
    box("Paper", U - Z * 0.016, w + 0.005, d + 0.005, 0.033, c, 0.0016)
    rw = min(w, d) * 0.128
    for step in (0, 1):
        X, Y = (A, B) if step == 0 else (B, A)
        ww, dd = (w, d) if step == 0 else (d, w)
        P = U + (0.0024 + step * 0.0019) * Z
        box(
            "Bow",
            P,
            ww + 0.009 if not step else rw,
            rw if not step else ww + 0.009,
            0.0023,
            r,
            0.0005,
        )
        for side in [-1, 1]:
            q = O1 + Z * H * 0.5 + X * (ww * 0.5 + 0.0034) * side
            box(
                "Bow",
                q,
                0.002 if step == 0 else rw,
                rw if step == 0 else 0.002,
                H + 0.001,
                r,
                0.0005,
            )
            for dir in [-1, 1]:
                e = q + X * side * 0.0012 + dir * Y * (rw * 0.5 - 0.002)
                tube("Braid", [e - Z * (H * 0.49), e + Z * H * 0.494], 0.00042, "d4a156", 4)
    for i in range(6):
        E = az(a + T * i / 6 + 0.3)
        F = az(a + T * i / 6 + 0.3 + pi / 2)
        st = []
        l = rnd(0.24, 0.40) * min(w, d)
        for t in np.linspace(0, 1, 27):
            p = (
                U
                + Z * (0.006 + l * 0.51 * (sin(t * pi) ** 0.95) * (1 + 0.76 * cos(t * pi)))
                + E * l * sin(t * pi) ** 0.89
                + F * (0.018 * sin(t * T))
            )
            for u in np.linspace(-1, 1, 5):
                st.append(p + F * rw * 0.47 * u + Z * 0.003 * (1 - u * u))
        S.add("Bow", st, rows(27, 5), r)
    sphere("Bow", U + Z * 0.014, rw * 0.35, r, 18, 10, (1, 1, 0.79))
    if k:
        for u in np.arange(-w * 0.5 + 0.015, w * 0.5, 0.032):
            for z in np.arange(0.021, H - 0.04, 0.034):
                if abs(u) < 0.025:
                    continue
                M = O1 + A * u - B * (d * 0.5 + 0.0008) + Z * z
                S.add(
                    "Braid",
                    [M + A * 0.002, M + Z * 0.004, M - A * 0.002, M - Z * 0.004],
                    [(0, 1, 2), (0, 2, 3)],
                    "d7ad74",
                )
    mark(["Braid", "Bow", "Paper"], O1 + Z * H * 0.5, 4, (x - 0.62) * 0.8)


gift(0.64, 7.32, 0.002, 0.34, 0.293, 0.235, 0.205, "851424", "d59847", 1)
gift(0.65, 7.33, 0.240, 0.22, 0.192, 0.105, -0.21, "d9c39a", "811326")
gift(0.986, 7.233, 0.001, 0.235, 0.209, 0.136, -0.18, "184035", "b79155")
gift(1.34, 7.42, 0.001, 0.326, 0.25, 0.192, -0.52, "c4a06e", "860921", 1)
gift(1.53, 7.80, 0.002, 0.293, 0.26, 0.29, -0.29, "67101c", "e5b259")
gift(1.53, 7.81, 0.297, 0.19, 0.193, 0.092, 0.07, "d4bc86", "1d4737")
gift(1.594, 7.1, 0.001, 0.192, 0.168, 0.12, 0.105, "801222", "d69c46")
gift(1.187, 7.045, 0.003, 0.135, 0.138, 0.112, 0.19, "dbc9a9", "8d1a1a")
# Export the ornaments and silk together for the public model.
S.save("Ornaments.glb")
