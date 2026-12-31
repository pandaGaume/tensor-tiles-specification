"""Annex C document fragments. These tests do not load a glTF scene."""
import json
import math
import unittest
from pathlib import Path
from urllib.parse import urljoin

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None

ROOT = Path(__file__).resolve().parents[1]
KEY = "https://github.com/pandaGaume/tensor-tiles-specification#binding-0.1"
EXT = "DOTVISION_tensor_tiles"


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def fixture(name):
    return read("examples/bindings/" + name + ".json")


def check_ocean(link, d):
    if any(link[k] != d[k] for k in ("id", "revision")):
        raise ValueError("wrong dataset")
    if set(link["fieldIds"]) - {f["id"] for f in d["fields"]}:
        raise ValueError("unknown field")
    if "address" not in link:
        return
    a = link["address"]
    levels = a["levels"]
    if not 0 <= a["root"] < 6 or len(levels) != 2 or len(a["indices"]) != 3:
        raise ValueError("invalid cube address")
    if any(not 0 <= x <= y for x, y in zip(levels, d["maxLevels"])):
        raise ValueError("level out of range")
    for axis, i in zip(d["axes"], a["indices"]):
        if not 0 <= int(i) < axis["baseTiles"] << levels[axis["group"]]:
            raise ValueError("index out of range")


class BindingTests(unittest.TestCase):
    def setUp(self):
        self.payload = fixture("ocean-link")
        self.link = self.payload["links"][0]
        self.d = read("examples/ocean.json")

    def test_carriers_and_fallback(self):
        v1 = fixture("tiles-1.fragment")
        v2 = fixture("tiles-2.fragment")
        candidate = fixture("candidate.fragment")
        for owner in (v1["root"], v2["nodes"][0]):
            self.assertEqual(owner["extras"].pop(KEY), self.payload)
            self.assertEqual(owner["extras"], {"source": "survey"})
        self.assertNotIn(EXT, candidate["extensionsRequired"])
        self.assertEqual(candidate["nodes"][0]["extensions"].pop(EXT), self.payload)
        candidate["extensionsUsed"].remove(EXT)
        self.assertEqual(candidate, v2)

    def test_nested_document(self):
        uri = "https://example.org/a/nested/tiles/entry.glb"
        self.assertEqual(urljoin(uri, self.link["descriptor"]),
                         "https://example.org/a/nested/ocean.json")

    def test_ocean_point(self):
        radius = self.d["extensions"]["https://example.org/tt/metadata"]["sphereRadiusMeters"]
        s = self.d["axes"][0]["sampling"]
        t = (radius - 6370900 - s["min"]) / (s["max"] - s["min"])
        z = math.floor(4 * t ** (1 / s["exponent"]))
        row = col = math.floor(8 * .5)
        self.assertEqual([z, row, col], [2, 4, 4])
        self.link["address"] = dict(root=0, levels=[3, 2], indices=list(map(str, [z, row, col])))
        check_ocean(self.link, self.d)
        self.link["address"]["indices"][0] = "4"
        with self.assertRaises(ValueError):
            check_ocean(self.link, self.d)

    def test_identity(self):
        check_ocean(self.link, self.d)
        for override in (dict(id="other"), dict(revision="2"), dict(fieldIds=[99])):
            with self.assertRaises(ValueError):
                check_ocean({**self.link, **override}, self.d)

    @unittest.skipUnless(Draft202012Validator, "requires jsonschema")
    def test_schema(self):
        schema = read("schemas/scene-binding.schema.json")
        Draft202012Validator.check_schema(schema)
        v = Draft202012Validator(schema, format_checker=Draft202012Validator.FORMAT_CHECKER)
        v.validate(self.payload)
        self.assertFalse(v.is_valid({**self.payload, "bindingVersion": "2"}))
        for bad in (dict(fieldIds=[]), dict(fieldIds=[1, 1]), dict(tile="a.ttile")):
            self.link.update(bad)
            self.assertFalse(v.is_valid(self.payload))
            self.link.clear()
            self.link.update(fixture("ocean-link")["links"][0])
        self.link.update(tile="a.ttile", address=dict(root=0, levels=[3, 2], indices=["2", "4", "4"]))
        v.validate(self.payload)
        for bad in ("01", "-1", 2):
            self.link["address"]["indices"][0] = bad
            self.assertFalse(v.is_valid(self.payload))


if __name__ == "__main__":
    unittest.main()
