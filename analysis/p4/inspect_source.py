"""Read-only numerical probes. Air expects the original unpacked file.
For Marine and ERA5 use a NetCDF subset with the coordinates in README.md.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
from build import HERE, PRESSURE


def require(ok, message):
    if not ok:
        raise ValueError(message)


def air(data, m):
    require(data[:4] != b"ARP1", "Run SpaceXR unpackAir before verifying")
    require(len(data) == m["bytes"], "unexpected unpacked length")
    require(hashlib.sha256(data).hexdigest() == m["sha256"], "manifest mismatch")
    size, = struct.unpack_from("<I", data)
    h = json.loads(data[4:4+size])
    require(h["body"] == m["body"] and h["top"] == m["top"], "header mismatch")
    at, shape, dtype = h["places"]["angle"]
    require(shape == [2049] and dtype == "f4" and at >= 0, "angle layout")
    a = struct.unpack_from("<2049f", data, 4+size+at)
    require(all(map(math.isfinite, a)), "invalid angle")
    require(all(x <= y for x,y in zip(a,a[1:])), "non-monotone angle")
    require(len(h["suns"]) == m["star"]["count"], "sun count")
    return dict(angle=[a[0],a[1024],a[-1]], places=h["places"],
                waves=h["waves"], suns=h["suns"], scales=h["scales"])


def weather(ds, kind):
    import numpy as np
    marine = kind == "marine"
    z = "depth" if marine else ("pressure_level" if "pressure_level" in ds.coords else "level")
    t = "valid_time" if "valid_time" in ds.coords else "time"
    levels = ds[z].values.astype(float)
    require(len(levels) == (50 if marine else 37), "incomplete vertical axis")
    if marine:
        require(ds[z].attrs.get("positive") == "down" and ds[z].attrs.get("units") == "m", "depth convention")
        require(np.all(np.diff(levels)>0), "depth order")
        require(np.allclose(levels[[0,-1]],[.494025,5727.917],atol=.01), "depth endpoints")
        target = levels[0]
    else:
        unit = ds[z].attrs.get("units")
        require(unit in ("Pa","hPa","millibars","millibar","mbar"), "pressure units")
        factor = 100 if unit == "Pa" else 1
        require(np.array_equal(np.sort(levels)/factor, PRESSURE), "pressure list")
        target = 850*factor
    when = np.datetime64("2025-01-01T12:00")
    coords = {z:target,t:when}
    for name,val in (("latitude",45),("longitude",0)):
        values = ds[name].values
        hits = np.where(np.isclose(values,val,rtol=0,atol=1e-5))[0]
        require(len(hits)==1, "missing or ambiguous probe")
        coords[name] = values[hits[0]]
    out = {}
    for key in (["uo","vo"] if marine else ["t"]):
        v = ds[key]
        require(v.attrs.get("units") in (("m s-1","m/s","m s**-1") if marine else ("K",)), "units")
        val = float(v.sel(coords).item())
        if math.isnan(val):
            out[key] = None
        else:
            require(math.isfinite(val) and (abs(val)<=5 if marine else val>0), "invalid sample")
            out[key] = val
    return dict(vertical=levels.tolist(), verticalUnits=ds[z].attrs["units"], sample=out,
                time=str(when), lat=45, lon=0)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("case", choices=["earth","mars","marine","era5"])
    p.add_argument("file",type=Path)
    a = p.parse_args()
    if a.case in ("earth","mars"):
        manifest = next(m for m in json.loads((HERE/"manifests.json").read_text())
                        if m["body"].lower()==a.case)
        result = air(a.file.read_bytes(),manifest)
    else:
        import xarray as xr
        with xr.open_dataset(a.file,mask_and_scale=True) as ds:
            result = weather(ds,a.case)
    with a.file.open("rb") as stream:
        result["inputSha256"] = hashlib.file_digest(stream,"sha256").hexdigest()
    print(json.dumps(result,indent=2,allow_nan=False))
