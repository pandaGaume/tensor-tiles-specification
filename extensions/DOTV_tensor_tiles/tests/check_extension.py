"""Offline checks for the optional DOTV_tensor_tiles fixtures."""
import base64
import json
import struct
import unittest
from pathlib import Path

from jsonschema import Draft202012Validator
from referencing import Registry, Resource

EXT = Path(__file__).resolve().parents[1]
ROOT = EXT.parents[1]
KEY = "DOTV_tensor_tiles"
EXAMPLES = EXT / "examples"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def decode(uri):
    return base64.b64decode(uri.split(",", 1)[1], validate=True)


def payload(document):
    if document["extensionsUsed"].count(KEY) != 1 or KEY in document.get("extensionsRequired", []):
        raise ValueError("invalid declarations")
    return document["nodes"][0]["extensions"][KEY]


def check_link(link):
    d = read(EXAMPLES / link["descriptor"])
    if any(link[k] != d[k] for k in ("id", "revision")):
        raise ValueError("dataset mismatch")
    if set(link["fieldIds"]) - {f["id"] for f in d["fields"]}:
        raise ValueError("unknown field")
    if "address" in link:
        a = link["address"]
        if any(int(i) >= 2**64 for i in a["indices"]):
            raise ValueError("index overflow")
        if d["id"] == "grid" and a != dict(root=0, levels=[0], indices=["0", "0"]):
            raise ValueError("wrong fixture address")


class ExtensionChecks(unittest.TestCase):
    def setUp(self):
        self.asset = read(EXAMPLES / "Triangle.gltf")
        self.binding = payload(self.asset)
        self.link = self.binding["links"][0]
        path = EXT / "schema/node.DOTV_tensor_tiles.schema.json"
        shared = ROOT / "schemas/scene-binding.schema.json"
        registry = Registry().with_resource(shared.as_uri(), Resource.from_contents(read(shared)))
        schema = dict(read(path), **{"$id": path.as_uri()})
        Draft202012Validator.check_schema(schema)
        self.validator = Draft202012Validator(schema, registry=registry,
                                              format_checker=Draft202012Validator.FORMAT_CHECKER)

    def test_examples(self):
        for name in ("Triangle.gltf", "tileset.fragment.json"):
            doc = read(EXAMPLES / name)
            binding = payload(doc)
            self.validator.validate(binding)
            check_link(binding["links"][0])
            if name.endswith(".json"):
                self.assertIn("3DTILES_tileset", doc["extensionsRequired"])

    def test_optional_declarations(self):
        self.asset["extensionsRequired"] = [KEY]
        with self.assertRaises(ValueError):
            payload(self.asset)
        self.asset.pop("extensionsRequired")
        self.asset["extensionsUsed"] = []
        with self.assertRaises(ValueError):
            payload(self.asset)

    def test_fallback_geometry(self):
        doc = self.asset
        doc.pop("extensionsUsed")
        node = doc["nodes"][doc["scenes"][doc["scene"]]["nodes"][0]]
        node.pop("extensions")
        pos = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]["POSITION"]
        acc = doc["accessors"][pos]
        view = doc["bufferViews"][acc["bufferView"]]
        data = decode(doc["buffers"][view["buffer"]]["uri"])
        self.assertEqual(len(data), acc["count"] * 12)
        self.assertEqual(struct.unpack("<9f", data), (0,0,0,1,0,0,0,1,0))

    def test_tile(self):
        self.assertEqual(decode(self.link["tile"]), bytes.fromhex((ROOT / "examples/grid.hex").read_text()))

    def test_bad_links(self):
        for change in (dict(revision="2"), dict(fieldIds=[9])):
            with self.assertRaises(ValueError):
                check_link({**self.link, **change})
        self.link["address"]["indices"][0] = str(2**64)
        with self.assertRaises(ValueError):
            check_link(self.link)
        self.link.pop("address")
        self.assertFalse(self.validator.is_valid(self.binding))
        self.assertFalse(self.validator.is_valid(dict(bindingVersion="9", links=[{}])))


if __name__ == "__main__":
    unittest.main()
