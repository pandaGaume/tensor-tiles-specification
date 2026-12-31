"""Coordinate, address and parser tests. No remote field values required."""
import hashlib
import json
import math
import struct
import unittest
from build import HERE, descriptors, KEY
from inspect_source import air, weather
from jsonschema import Draft202012Validator

D = dict(descriptors())


def address(d, point):
    if len(point) != len(d["axes"]):
        raise ValueError("rank")
    return [divmod(a["sampling"]["values"].index(x), n)
            for a,x,n in zip(d["axes"],point,d["tileShape"])]


def cube(x,y,z):
    # Q3, normalized coordinates before applying tile counts.
    frames = [(x,y,-z),(y,-x,-z),(-x,-y,-z),(-y,x,-z),(z,y,x),(-z,y,-x)]
    axis = max(range(3),key=lambda i:abs((x,y,z)[i]))
    root = [(0,2),(1,3),(4,5)][axis][(x,y,z)[axis]<0]
    c,u,v = frames[root]
    if c == 0:
        raise ValueError("zero direction")
    return root, .5+2/math.pi*math.atan(v/c), .5+2/math.pi*math.atan(u/c)


class P4(unittest.TestCase):
    def test_descriptors(self):
        delta = Draft202012Validator(json.loads((HERE.parents[1]/"proposals/wd02/schemas/descriptor-delta.json").read_text()))
        for name,d in D.items():
            self.assertEqual(json.loads((HERE/"descriptors"/(name+".json")).read_text()),d)
            delta.validate(d)
            for a,n in zip(d["axes"],d["tileShape"]):
                v = a["sampling"]["values"]
                self.assertEqual(len(v),n*a["baseTiles"])
                self.assertTrue(all(x<y for x,y in zip(v,v[1:])))
            self.assertEqual(d["maxLevels"],[0])

    def test_air_endpoints(self):
        for k in ["earth-angle","mars-angle"]:
            self.assertEqual([address(D[k],[x])[0] for x in [-1,0,1]],[(0,0),(1,341),(2,682)])
            self.assertNotEqual(-1+1/2049,-1)
        self.assertNotEqual(D["earth-angle"]["extensions"][KEY]["sourceRevision"],
                            D["mars-angle"]["extensions"][KEY]["sourceRevision"])

    def test_synthetic_air(self):
        # Structural canary. This file is unrelated to the two production hashes.
        h = json.dumps(dict(body="test",top=10,places={"angle":[0,[2049],"f4"]},
                            suns=[0],scales={},waves=[])).encode()
        raw = struct.pack("<I",len(h))+h+struct.pack("<2049f",*range(2049))
        m = dict(body="test",top=10,star=dict(count=1),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
        self.assertEqual(air(raw,m)["angle"],[0,1024,2048])
        with self.assertRaises(ValueError):
            air(raw[:-1]+b"x",m)

    def test_marine(self):
        self.assertEqual(address(D["marine"],[12,0,45,0]), [(0,0),(0,0),(9,87),(18,0)])
        self.assertEqual(address(D["marine"],[36,49,90,-180]), [(1,0),(9,4),(12,156),(0,0)])
        with self.assertRaises(ValueError):
            address(D["marine"],[12,0,-90,0])
        with self.assertRaises(ValueError):
            address(D["marine"],[12,.494025,45,0])

    def test_era5(self):
        self.assertEqual(address(D["era5"],[12,850,45,0]),[(12,0),(0,30),(5,25),(0,0)])
        self.assertEqual(address(D["era5"],[23,1000,90,359.75])[-2:],[(6,102),(11,119)])
        with self.assertRaises(ValueError):
            address(D["era5"],[12,85000,45,0])

    def test_composite_candidate(self):
        self.assertEqual(cube(1,0,0),(0,.5,.5))
        self.assertEqual(cube(1,1,1),(0,0,1))
        self.assertEqual(cube(0,0,-1),(5,.5,.5))
        sketch = json.loads((HERE/"composite.json").read_text())
        axes = [a for c in sketch["components"] for a in c["axes"]]
        self.assertCountEqual(axes, sketch["axisOrder"])
        self.assertEqual(len(set(axes)),len(axes))
        probe = sketch["probe"]
        root,y,x = cube(*probe["direction"])
        self.assertEqual(root,probe["root"])
        self.assertEqual([probe["hour"],0,int(8*y),int(8*x)],probe["indices"])
        self.assertEqual((root,y,x),(0,0,.5))
        for hour in (0,12,23):
            p = address(D["era5"],[hour,850,45,0])
            self.assertEqual([p[0][0],p[1][0],int(8*y),int(8*x)],[hour,0,0,4])
        self.assertIsNone(D["era5"].get("components"))

    def test_weather_probe_synthetic(self):
        import numpy as np
        class Axis:
            def __init__(self, values, units, positive=None):
                self.values = np.array(values)
                self.attrs = dict(units=units, positive=positive)
        class Field(Axis):
            def sel(self, coords):
                self.coords = coords
                return self.values
        class Dataset(dict):
            @property
            def coords(self):
                return self
        ds = Dataset(latitude=Axis([45],"degrees_north"),longitude=Axis([0],"degrees_east"),
                     level=Axis(list(reversed(D["era5"]["axes"][1]["sampling"]["values"])),"hPa"),
                     t=Field([270],"K"))
        self.assertEqual(weather(ds,"era5")["sample"],{"t":270.0})
        self.assertEqual(ds["t"].coords["level"],850)
        ds.update(depth=Axis(np.linspace(.494025,5727.917,50),"m","down"),
                  uo=Field([0],"m/s"),vo=Field([np.nan],"m/s"))
        self.assertEqual(weather(ds,"marine")["sample"],{"uo":0.0,"vo":None})
        ds["depth"].attrs["positive"]="up"
        with self.assertRaises(ValueError):
            weather(ds,"marine")

    def test_mask(self):
        fill = struct.unpack("<f",struct.pack("<f",9.96921e36))[0]
        self.assertTrue(math.isfinite(fill))
        self.assertEqual([v!=fill for v in [0.,fill,-1.]],[True,False,True])

    def test_counts(self):
        for name,count in [("era5",24*37*721*1440),("marine",2*50*2041*4320)]:
            d = D[name]
            self.assertEqual(math.prod(a["baseTiles"] for a in d["axes"])*math.prod(d["tileShape"]),count)


if __name__ == "__main__":
    unittest.main()
