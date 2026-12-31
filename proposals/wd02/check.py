"""WD02 review fixtures. No array engine or SpaceXR runtime is involved."""
import json
import unittest
from itertools import product
from pathlib import Path
from struct import pack, unpack

from jsonschema import Draft202012Validator, ValidationError

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


SCHEMA = read("schemas/descriptor-delta.json")
Draft202012Validator.check_schema(SCHEMA)
DELTA = Draft202012Validator(SCHEMA)


def check_levels(d):
    DELTA.validate(d)
    m = d["maxLevels"]
    if {a["group"] for a in d["axes"]} != set(range(len(m))):
        raise ValueError("group mismatch")
    for v in d.get("availableLevels", []):
        if len(v) != len(m) or any(x > y for x, y in zip(v, m)):
            raise ValueError("invalid level vector")


def outcome(d, r, state="present"):
    # Regular-grid fixture. The input request has already passed type checks.
    levels, q = r["levels"], r["indices"]
    if (r["root"] != 0 or any(d[k] != r[k] for k in ("id", "revision"))
            or r["field"] not in [f["id"] for f in d["fields"]]
            or len(levels) != len(d["maxLevels"]) or len(q) != len(d["axes"])
            or any(not 0 <= x <= y for x, y in zip(levels, d["maxLevels"]))
            or any(not 0 <= i < a["baseTiles"] << levels[a["group"]]
                   for i, a in zip(q, d["axes"]))):
        return "INVALID_ADDRESS"
    if "availableLevels" in d and levels not in d["availableLevels"]:
        return "LEVEL_UNPUBLISHED"
    if state == "absent" and d["coverage"] == "sparse":
        return "MISSING_TILE"
    return "OK" if state == "present" else "ERROR"


def bands_valid(d):
    bands = d["extensions"]["https://example.org/tt/metadata"]["vacuumWavelengthNm"]
    return (d["fields"][0]["valueShape"] == [len(bands)]
            and all(a < b for a, b in zip([0] + bands, bands)))


class Review(unittest.TestCase):
    def setUp(self):
        self.catalog = read("examples/catalog.json")
        self.d = read("examples/" + self.catalog["descriptor"])
        self.r = read("examples/request.json")

    def test_levels(self):
        check_levels(self.d)
        self.assertEqual(len(self.d["availableLevels"]), 4)
        for levels in ([], [[0, 0], [0, 0]], [[2, 0]], [[0]], [[-1, 1]]):
            with self.assertRaises((ValueError, ValidationError)):
                check_levels(dict(self.d, availableLevels=levels))
        with self.assertRaises(ValidationError):
            check_levels(dict(self.d, compression="none"))
        self.d["axes"][0]["group"] = 2
        with self.assertRaises(ValueError):
            check_levels(self.d)

    def test_coverage(self):
        d, r = self.d, self.r
        self.assertEqual(outcome(d, r), "OK")
        self.assertEqual(outcome(d, dict(r, indices=[2,2,1])), "INVALID_ADDRESS")
        self.assertEqual(outcome(d, r, "absent"), "ERROR")
        sparse = dict(d, coverage="sparse")
        self.assertEqual(outcome(sparse, r, "absent"), "MISSING_TILE")
        self.assertEqual(outcome(sparse, r, "timeout"), "ERROR")
        coarse = dict(r, levels=[0,2], indices=[0,2,1])
        self.assertEqual(outcome(sparse, coarse, "absent"), "LEVEL_UNPUBLISHED")
        del d["availableLevels"]
        self.assertEqual(outcome(d, coarse), "OK")

    def test_catalog(self):
        schema = read("schemas/catalog.json")
        Draft202012Validator.check_schema(schema)
        v = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        v.validate(self.catalog)
        bindings = self.catalog["bindings"]
        self.assertEqual(len(bindings), len({b["name"] for b in bindings}))
        for field in ("compression", "validity"):
            broken = [dict(b) for b in bindings]
            for b in broken:
                b.pop(field, None)
            self.assertFalse(v.is_valid(dict(self.catalog, bindings=broken)))
        for key in ("id", "revision"):
            self.assertEqual(self.catalog[key], self.d[key])
        tokens = {k: "-".join(map(str, v)) if isinstance(v, list) else str(v)
                  for k,v in self.r.items()}
        paths = {b["kind"]: b["uri"].format(**tokens) for b in self.catalog["bindings"]}
        self.assertEqual(paths, {"tt-native-1": "native/0/1-2/1-2-1.ttile",
                                 "zarr-v3": "zarr/0/1-2/f1", "tiledb-dense": "tiledb/0/1-2"})

    def test_equivalent_selection(self):
        # Synthetic sample IDs, exactly representable in FP32.
        shape = self.d["tileShape"]
        start = [i*n for i,n in zip(self.r["indices"], shape)]
        self.assertEqual(start, [8,32,16])
        def sample(i,j,k,c):
            return ((i*64+j)*64+k)*3+c
        native = [sample(i+8,j+32,k+16,c) for i,j,k,c in product(
            *map(range, shape), range(3))]
        raw = pack("<6144f", *native)
        self.assertEqual(len(raw), 24576)
        zarr = [sample(i,j,k,c) for i,j,k,c in product(
            range(8,16),range(32,48),range(16,32),range(3))]
        cells = product(*(range(lo, hi+1) for lo,hi in [(8,15),(32,47),(16,31)]))
        tiledb = [sample(*cell,c) for cell in cells for c in range(3)]
        self.assertEqual(list(unpack("<6144f",raw)), zarr)
        self.assertEqual(zarr, tiledb)

    def test_coordinates_and_bands(self):
        coords = []
        for a,q,n in zip(self.d["axes"], self.r["indices"], self.d["tileShape"]):
            s = a["sampling"]
            count = n * (a["baseTiles"] << self.r["levels"][a["group"]])
            coords.append(s["min"] + (s["max"]-s["min"]) * (q*n+.5)/count)
        self.assertEqual(coords, [10625, .015625, -.484375])
        self.assertTrue(bands_valid(self.d))
        self.d["extensions"]["https://example.org/tt/metadata"]["vacuumWavelengthNm"].reverse()
        self.assertFalse(bands_valid(self.d))


if __name__ == "__main__":
    unittest.main()
