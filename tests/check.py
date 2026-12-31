"""Smoke tests for the WD 01 examples. Run with Python 3.9+."""
import itertools
import json
import math
from pathlib import Path
import struct
import unittest

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def descriptor(name):
    return json.loads((EXAMPLES / (name + ".json")).read_text(encoding="utf-8"))


def fields(buf):
    """Read the fixture subset only. All tags, lengths and varints fit one byte."""
    pos = 0
    while pos < len(buf):
        tag, value = struct.unpack_from("BB", buf, pos)
        pos += 2
        if tag >= 128 or value >= 128 or tag < 8:
            raise ValueError("outside the fixture subset")
        if tag % 8 == 2:
            end = pos + value
            if end > len(buf):
                raise ValueError("truncated field")
            value = buf[pos:end]
            pos = end
        elif tag % 8:
            raise ValueError("unsupported wire type")
        yield tag >> 3, value


def face(d):
    if not all(map(math.isfinite, d)) or not any(d):
        raise ValueError("invalid direction")
    i = max(range(3), key=lambda k: abs(d[k]))
    return [(0, 2), (1, 3), (4, 5)][i][d[i] < 0]


def split(addresses, vertical):
    result = set()
    for z, y, x in addresses:
        if vertical:
            result.update((2*z+i, y, x) for i in range(2))
        else:
            result.update((z, 2*y+i, 2*x+j) for i in range(2) for j in range(2))
    return result


class Examples(unittest.TestCase):
    def test_wire(self):
        blob = bytes.fromhex((EXAMPLES / "grid.hex").read_text())
        tile = dict(fields(blob))
        self.assertEqual(tile[1], 1)
        self.assertEqual(dict(fields(tile[2])), {2: bytes(1), 3: bytes(2)})
        field = dict(fields(tile[3]))
        self.assertEqual(field[1], 1)
        data = list(fields(field[2]))
        self.assertEqual([v for k, v in data if k == 1], descriptor("grid")["tileShape"])
        self.assertEqual(dict(data)[2], 1)
        self.assertEqual(struct.unpack("<4f", dict(data)[9]), (1, 2, 3, 4))
        with self.assertRaises(ValueError):
            list(fields(blob[:-1]))

    def test_faces(self):
        for d in itertools.product((-1, 0, 1), repeat=3):
            x, y, z = d
            if x:
                self.assertEqual(face(d), 0 if x > 0 else 2)
            elif y:
                self.assertEqual(face(d), 1 if y > 0 else 3)
            elif z:
                self.assertEqual(face(d), 4 if z > 0 else 5)
            else:
                with self.assertRaises(ValueError):
                    face(d)

    def test_refinement(self):
        a = {(1, 2, 5)}
        self.assertEqual(split(a, True), {(2, 2, 5), (3, 2, 5)})
        children = split(split(a, True), False)
        self.assertEqual(children, split(split(a, False), True))
        self.assertEqual(len(children), 8)

    def test_depth(self):
        d = descriptor("ocean")
        self.assertEqual([a["group"] for a in d["axes"]], [1, 0, 0])
        z = d["axes"][0]
        n = 2 * z["baseTiles"] * d["tileShape"][0]
        s = z["sampling"]
        depths = [s["min"] + (s["max"] - s["min"]) * ((j+.5)/n)**s["exponent"]
                  for j in range(n)]
        self.assertEqual((depths[0], depths[-1]), (.78125, 175.78125))

    def test_spectrum(self):
        d = descriptor("radiance")
        bands = next(iter(d["extensions"].values()))["vacuumWavelengthNm"]
        self.assertEqual(d["fields"][0]["valueShape"], [len(bands)])
        self.assertEqual(bands[1], 550)


if __name__ == "__main__":
    unittest.main()
