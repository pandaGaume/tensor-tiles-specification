import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { describe, convert } from "./quantities.mjs";

const load = path => JSON.parse(readFileSync(new URL("../../"+path, import.meta.url)));
const p4 = id => load("analysis/p4/descriptors/"+id+".json");
const tag = (quantity,unit) => ({quantity,unit});
const get = (d,name) => describe(d).entries.find(x => x.name === name).tag;
const near = (x,y) => assert.ok(Math.abs(x-y) < 1e-10, x+" vs "+y);

test("ERA5: pressure conversion preserves all 37 coordinates and their order", () => {
    const d = p4("era5"), source = get(d,"pressure"), pa = tag("Pressure","Pa");
    const values = d.axes[1].sampling.values;
    assert.equal(values.length,37);
    assert.equal(convert(values[30],source,pa),85000);
    for (const x of values) assert.equal(convert(convert(x,source,pa),pa,source),x);
    assert.throws(() => convert(850,source,tag("Length","m")));
});

test("absolute temperature and interval use different rules", () => {
    const kelvin = get(p4("era5"),"t");
    near(convert(0,tag("Temperature","c"),kelvin),273.15);
    near(convert(18,tag("TemperatureDelta","f"),tag("TemperatureDelta","k")),10);
    assert.throws(() => convert(-1,kelvin,kelvin));
    assert.throws(() => convert(1,kelvin,tag("TemperatureDelta","k")));
});

test("marine: preserve signed components and distinguish depth indices", () => {
    const d = p4("marine");
    for (const k of ["uo","vo"]) {
        const speed = get(d,k);
        near(convert(-1,speed,tag("Speed","kph")),-3.6);
        assert.equal(convert(0,speed,tag("Speed","kph")),0);
    }
    assert.deepEqual(describe(d).context.basis,{uo:"east",vo:"north"});
    assert.throws(() => convert(1,get(d,"depthIndex"),tag("Length","m")));
    assert.throws(() => convert(1,tag("Speed","m/s"),tag("Speed","kph")));
});

test("duration and orientation stay separate from the calendar and frame", () => {
    for (const d of [p4("era5"),p4("marine")]) {
        assert.equal(convert(12,get(d,"time"),tag("Timespan","s")),43200);
        near(convert(45,get(d,"latitude"),tag("Angle","r")),Math.PI/4);
        near(convert(-180,get(d,"longitude"),tag("Angle","r")),-Math.PI);
    }
});

test("SpaceXR: a cosine is a ratio, an angle lookup result is an index", () => {
    for (const id of ["earth-angle","mars-angle"]) {
        const d = p4(id);
        const c = get(d,"cosine");
        for (const x of d.axes[0].sampling.values) assert.equal(convert(x,c,c),x);
        assert.throws(() => convert(.5,c,tag("Angle","r")));
        assert.equal(get(d,"source_angle_index"),null);
    }
});

test("radiance has no registered Quantia 0.3.0 unit", () => {
    const d = load("proposals/wd02/examples/radiance.json");
    assert.equal(convert(1000,get(d,"height"),tag("Length","Km")),1);
    assert.throws(() => convert(1,get(d,"spectral_radiance"),tag("Power","W")));
});

test("mislabeled sources cannot silently reuse the fixture mapping", () => {
    const d = p4("era5");
    d.axes[1].unit="m";
    assert.throws(() => describe(d));
    assert.throws(() => convert(NaN,tag("Length","m"),tag("Length","Km")));
});

test("synthetic LOD example: normalize units, mask invalid cells, then reduce", () => {
    const kg = tag("Mass","kg"), m2 = tag("Area","m2"), K = tag("Temperature","k");
    const cells = [
        {valid:true, mass:convert(500,tag("Mass","g"),kg), area:1, temp:convert(0,tag("Temperature","c"),K)},
        {valid:true, mass:1, area:convert(30000,tag("Area","cm2"),m2), temp:293.15},
        {valid:false, mass:9.96921e36, area:4, temp:9.96921e36}
    ];
    const valid = cells.filter(c => c.valid);
    const sum = (rows,f) => rows.reduce((acc,c) => acc+f(c),0);
    const area = sum(valid,c=>c.area);
    near(sum(valid,c=>c.mass),1.5);
    near(sum(valid,c=>c.temp*c.area)/area,288.15);
    near(area/sum(cells,c=>c.area),.5);
});
