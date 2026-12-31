"""Generate coordinate fixtures only. No scientific observations are synthesized."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
KEY = "https://github.com/pandaGaume/tensor-tiles-specification#p4"
PRESSURE = [1,2,3,5,7,10,20,30,50,70,100,125,150,175,200,225,250,300,350,
            400,450,500,550,600,650,700,750,775,800,825,850,875,900,925,950,975,1000]


def axis(name, unit, count, sampling):
    return dict(name=name, unit=unit, group=0, baseTiles=count, sampling=sampling)


def explicit(name, unit, values, blocks=1):
    return axis(name, unit, blocks, dict(kind="explicit", values=values))


def grid(name, axes, shape, fields, meta):
    return dict(specification="tt/1.0-wd02-proposal", id=name, revision="p4-layout-1",
                scheme="tt:regular-grid:1", axes=axes, maxLevels=[0], availableLevels=[[0]],
                tileShape=shape, halo=[0]*len(shape), coverage="dense",
                fields=[dict(id=i, name=k, unit=u, dataType=1, valueShape=[])
                        for i, (k,u) in enumerate(fields,1)],
                extensions={KEY:dict(status="coordinate fixture only", **meta)})


def descriptors():
    for m in json.loads((HERE / "manifests.json").read_text()):
        key = m["body"].lower() + "-angle"
        yield key, grid(key, [explicit("cosine","1",[i/1024-1 for i in range(2049)],3)],
                        [683], [("source_angle_index","1")],
                        dict(source=m["file"],sourceRevision=m["revision"],array="angle"))
    yield "marine", grid("marine-daily-currents", [
        explicit("time","h",[12,36],2),
        explicit("depthIndex","1",list(range(50)),10),
        explicit("latitude","degrees_north",[(i-960)/12 for i in range(2041)],13),
        explicit("longitude","degrees_east",[(i-2160)/12 for i in range(4320)],36)],
        [1,5,157,120], [("uo","m s-1"),("vo","m s-1")],
        dict(source="cmems_mod_glo_phy-cur_anfc_0.083deg_P1D-m",epoch="2025-01-01T00:00:00Z",
             statistic="daily mean",depthPositive="down",coordinateModel="nominal 1/12 degree"))
    yield "era5", grid("era5-hourly-temperature", [
        explicit("time","h",list(range(24)),24),
        explicit("pressure","hPa",PRESSURE),
        explicit("latitude","degrees_north",[i/4-90 for i in range(721)],7),
        explicit("longitude","degrees_east",[i/4 for i in range(1440)],12)],
        [1,37,103,120], [("t","K")],
        dict(source="reanalysis-era5-pressure-levels",epoch="2025-01-01T00:00:00Z",
             statistic="instantaneous",longitudeConvention="[0,360)"))


if __name__ == "__main__":
    for key, d in descriptors():
        (HERE/"descriptors"/(key+".json")).write_text(json.dumps(d, separators=(",",":"))+"\n")
