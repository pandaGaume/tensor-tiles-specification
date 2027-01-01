import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { stripTypeScriptTypes } from "node:module";
import { join } from "node:path";

const [, , core, rendering] = process.argv;
if (!core || !rendering) throw Error("Pass the core and rendering checkout paths");

// Load trusted source from the two checkouts. Resolve the adapter's one
// runtime dependency to its actual declaration, without building a workspace.
async function moduleURL(root, path, runtime) {
    let source = await readFile(join(root, path), "utf8");
    if (runtime) source = source.replace('"@spacexr/3d-tiles-runtime"', JSON.stringify(runtime));
    const js = stripTypeScriptTypes(source, { mode: "transform" });
    return "data:text/javascript;base64," + Buffer.from(js).toString("base64");
}
const ports = await moduleURL(core, "node/packages/runtime/src/ports/document.ts");
const { VisibilityScope, waitForVisibleLoad } = await import(await moduleURL(core,
    "node/packages/runtime/src/runtime/node-visibility.ts"));
const { mapNodeVisibility, NODE_VISIBILITY: V, VISIBILITY_CONDITIONS: C } =
    await import(await moduleURL(rendering, "packages/3d-tiles-babylon/src/gltf/node-visibility.ts", ports));

const A = { timestamp: "2026-12-31T12:00Z", revision: 7 };
const B = { ...A, revision: 8 };
const later = "2026-12-31T13:00Z";
const tiles = [{}, {}];
function branches(visible, first = A) {
    const doc = {
        extensionsUsed: [V, C],
        extensions: { [C]: { dimensions: [
            { name: "timestamp", domain: [A.timestamp, later] },
            { name: "revision", domain: [7, 8] }
        ] } },
        nodes: [first, B].map(conditions => ({
            extensions: { [V]: { visible, extensions: { [C]: { conditions } } } }
        }))
    };
    const rules = mapNodeVisibility(doc, tiles, "forecast.gltf");
    return tiles.map(tile => new VisibilityScope(rules.get(tile)));
}
const strict = branches(false);
const eligible = (keys, scopes = strict) => scopes.map(s => !s.isHidden(keys));
assert.deepEqual(eligible(A), [true, false]);
assert.deepEqual(eligible(B), [false, true]);
assert.deepEqual(eligible({ ...A, wavelength: 550 }), [true, false]);
assert.deepEqual(eligible({ ...A, revision: "7" }), [false, false]);
assert.deepEqual(eligible({ ...A, timestamp: later }), [false, false]);
assert.deepEqual(eligible({ ...A, timestamp: "2026-12-31T12:00:00Z" }), [false, false]);
assert.deepEqual(eligible({ timestamp: later }, branches(undefined)), [true, true]);
assert.deepEqual(eligible({ timestamp: later }), [false, false]);
assert.equal(new VisibilityScope({ visible: true }, strict[0]).isHidden(B), true);
assert.throws(() => branches(false, { ...A, revision: "7" }), { code: "INVALID_VISIBILITY_CONDITIONS" });

// A producer ignores cancellation. Returning to the same keys cannot
// revive the first request. The application supplies the release callback.
const old = Promise.withResolvers();
const controller = new AbortController();
const released = [];
const pending = waitForVisibleLoad(old.promise, controller.signal, async x => { released.push(x); });
assert.deepEqual(eligible(B), [false, true]);
controller.abort();
await assert.rejects(pending, { name: "AbortError" });
assert.deepEqual(eligible({ ...A }), [true, false]);
const fresh = await waitForVisibleLoad(Promise.resolve("new A"), new AbortController().signal);
old.resolve("old A");
await new Promise(resolve => setImmediate(resolve));
assert.deepEqual(released, ["old A"]);
assert.equal(fresh, "new A");
console.log("PASS: typed selection, fallback, inheritance, domain validation, late release");
