// CPU interoperability probe, Node 24. No glTF reader or production adapter.
import assert from "node:assert/strict";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
if (!process.argv[2]) throw Error("Pass the 3d-tiles-babylon package directory");
const {createVoxelGrid} = await import(pathToFileURL(resolve(process.argv[2],"src/gltf/voxel-grid.ts")).href);

// Prepare expanded accessors with the same samples as the pinned P6 fixture.
const temp = Float32Array.from({length:48}, (_,i)=>250+i);
temp[5] = -999.9;
const velocity = new Float32Array(48*3);
velocity.set([1,-2,3],3*3);
velocity.set([-9,-9,-9],7*3);
velocity.set([-9,8,7],43*3);
const quality = new Uint8Array(48);
quality[1] = 255;
quality[43] = 128;
const descriptor = {shape:"box",classId:"probe",dimensions:[3,2,4],
    padding:{before:[1,0,0],after:[0,1,0]}};
const grid = createVoxelGrid(descriptor,"https://example.org/probe.glb",
    {box:[0,0,0,1,0,0,0,1,0,0,0,1]}, {
    t:{property:"temperature",type:"SCALAR",componentType:"FLOAT32",normalized:false,noData:[Math.fround(-999.9)]},
    v:{property:"velocity",type:"VEC3",componentType:"FLOAT32",normalized:false,noData:[-9,-9,-9]},
    q:{property:"quality",type:"SCALAR",componentType:"UINT8",normalized:true,noData:[255],scale:[2],offset:[1]}
}, {t:{values:temp,sparse:false},v:{values:velocity,sparse:true},q:{values:quality,sparse:false}});

function snapshot(attribute,width) {
    const [nx,ny,nz] = grid.dimensions;
    const values = new Float32Array(nx*ny*nz*width);
    const mask = new Uint8Array(nx*ny*nz);
    for(let z=0;z<nz;z++) for(let y=0;y<ny;y++) for(let x=0;x<nx;x++) {
        const i = (z*ny+y)*nx+x;
        const tuple = attribute.sample(x,y,z);
        assert.equal(attribute.isValid(x,y,z),tuple !== undefined);
        if(tuple === undefined) continue;
        assert.equal(tuple.length,width);
        assert.ok(tuple.every(Number.isFinite));
        values.set(tuple,i*width);
        mask[i]=1;
    }
    return {shape:width===1?[nz,ny,nx]:[nz,ny,nx,width],values,mask};
}

assert.equal(grid.byteLength,816);
const borrowed=grid.attributes.v.values;
const t=snapshot(grid.attributes.t,1), v=snapshot(grid.attributes.v,3), q=snapshot(grid.attributes.q,1);
assert.deepEqual(t.shape,[4,2,3]);
assert.deepEqual(v.shape,[4,2,3,3]);
assert.deepEqual(grid.attributes.t.sample(-1,0,0),[250]);
assert.deepEqual(grid.attributes.t.sample(0,2,0),[259]);
assert.throws(()=>grid.attributes.t.sample(3,0,0),RangeError);
// This test owns its grid. In production only the runtime releases accepted grids.
grid.release();
assert.equal(borrowed.byteLength,0);
assert.throws(()=>grid.attributes.t.sample(0,0,0));
for(let i=0;i<24;i++){
    const source=1+i%3+4*(Math.floor(i/3)%2)+12*Math.floor(i/6);
    assert.equal(t.mask[i],Number(source!==5));
    assert.equal(v.mask[i],Number(source!==7));
    assert.equal(q.mask[i],Number(source!==1));
    if(t.mask[i]) assert.equal(t.values[i],250+source);
    if(q.mask[i]) assert.equal(q.values[i],Math.fround(source===43?1+256/255:1));
    if(v.mask[i]) assert.deepEqual([...v.values.slice(i*3,i*3+3)],
        source===3?[1,-2,3]:source===43?[-9,8,7]:[0,0,0]);
}
const bytes=[t,v,q].reduce((n,f)=>n+f.values.byteLength+f.mask.byteLength,0);
assert.equal(bytes,552);
console.log("PASS: 24 cells, 3 independent masks, 552 owned bytes after P6 release");
