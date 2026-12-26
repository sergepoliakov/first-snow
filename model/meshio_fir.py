"""Studio mesh handoff: Blender metres, world-space, +Z up. UV0 irradiance, UV1 surface."""

import struct, json, math
import numpy as np


def unit(a):
    a = np.asarray(a)
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-10)


def linear(h):
    return np.asarray([int(h[i : i + 2], 16) for i in (0, 2, 4)]) / 255.0


def paint(h):
    return linear(h) ** 2.2


class Scene:
    def __init__(self):
        self.groups = {}

    def add(self, key, p, f, c, n=None, u=None, w=None):
        p = np.array(p, dtype="f")
        f = np.asarray(f, "I").reshape(-1, 3)
        if len(f) == 0:
            return
        if n is None:
            n = np.zeros(p.shape, "f")
            r = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]])
            for i in range(3):
                np.add.at(n, f[:, i], r)
            n = unit(n)
        if isinstance(c, str):
            c = paint(c)
        c = np.broadcast_to(c, (len(p), 3)).astype("f")
        if u is None:
            u = p[:, :2] * 0.25
        self.groups.setdefault(key, []).append(
            (
                p,
                f,
                c,
                np.asarray(n, "f"),
                np.asarray(u, "f"),
                np.asarray(w, "f") if w is not None else None,
            )
        )

    def assembled(self):
        for name, g in self.groups.items():
            off = np.cumsum([0] + [len(x[0]) for x in g])
            stack = lambda i: np.concatenate([x[i] for x in g])
            f = np.concatenate([x[1] + np.uint32(o) for x, o in zip(g, off)])
            yield name, stack(0), f, stack(2), stack(3), stack(4), (
                stack(5) if g[0][5] is not None else None
            )

    def save(self, filename):
        J = {
            "asset": {"generator": "Fir study | Blender", "version": "2.0"},
            "scenes": [{"nodes": []}],
            "scene": 0,
            "nodes": [],
            "meshes": [],
            "materials": [],
            "accessors": [],
            "bufferViews": [],
        }
        B = bytearray()

        def acc(a, dim, typ=5126, b=False):
            if dim != 1:
                assert a.shape[1] == dim, a.shape
            a = np.ascontiguousarray(a)
            i = len(J["accessors"])
            j = {
                "bufferView": i,
                "componentType": typ,
                "count": a.size // dim,
                "type": ["", "SCALAR", "VEC2", "VEC3", "VEC4"][dim],
            }
            if b:
                j.update(min=a.min(0).tolist(), max=a.max(0).tolist())
            if typ == 5121:
                j.update(normalized=True)
            J["accessors"].append(j)
            J["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes})
            B.extend(a.tobytes())
            B.extend(b"\0" * (-len(B) % 4))
            return i

        for i, (key, p, f, c, n, uv, st) in enumerate(self.assembled()):
            name = "F_" + key
            J["nodes"].append({"mesh": i, "name": name})
            J["scenes"][0]["nodes"].append(i)

            def conv(a):
                return np.stack((a[:, 0], a[:, 2], -a[:, 1]), 1).astype("<f")

            col = np.column_stack([np.rint(np.clip(c, 0, 1) * 255), np.full(len(p), 255)]).astype(
                "u1"
            )
            attrs = {
                "POSITION": acc(conv(p), 3, b=True),
                "NORMAL": acc(conv(n), 3),
                "COLOR_0": acc(col, 4, 5121),
                "TEXCOORD_0": acc(uv.astype("<f"), 2),
            }
            if st is not None:
                attrs["TEXCOORD_1"] = acc(st.astype("<f"), 2)
            J["meshes"].append(
                {
                    "name": name,
                    "primitives": [
                        {
                            "attributes": attrs,
                            "indices": acc(f.astype("<I"), 1, 5125),
                            "material": i,
                        }
                    ],
                }
            )
            J["materials"].append(
                {
                    "name": "Slot_" + key,
                    "doubleSided": True,
                    "pbrMetallicRoughness": {
                        "baseColorFactor": [1, 1, 1, 1],
                        "metallicFactor": 0,
                        "roughnessFactor": 0.6,
                    },
                }
            )
        J["buffers"] = [{"byteLength": len(B)}]
        j = json.dumps(J, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        with open(filename, "wb") as fh:
            fh.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(j) + len(B), len(j), 0x4E4F534A))
            fh.write(j)
            fh.write(struct.pack("<II", len(B), 0x004E4942))
            fh.write(B)
        print(
            filename,
            len(J["meshes"]),
            len(B) // 1000000,
            "MB",
            sum(len(x[1]) for g in self.groups.values() for x in g),
            "tri",
            flush=True,
        )
