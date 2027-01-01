import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { join } from "node:path";
import { stripTypeScriptTypes } from "node:module";

const [, , core, rendering] = process.argv;
if (!core || !rendering) throw Error("Supply trusted core and rendering checkout paths");
const read = (root, path) => readFile(join(root, path), "utf8");
const runtime = await read(core, "node/packages/runtime/src/runtime/tile-runtime.ts");
const adapter = await read(rendering, "packages/3d-tiles-babylon/src/gltf/gltf-tile-adapter.ts");
const visibility = await read(core, "node/packages/runtime/src/runtime/node-visibility.ts");

// Keep the methods intact. Fail on source layout changes instead of silently
// substituting a local implementation. Only run against trusted checkouts.
function method(source, name) {
    const start = source.indexOf("    " + name + "(");
    const end = source.indexOf("\n    }", start);
    assert.ok(start >= 0 && end > start, name);
    return source.slice(start, end + 6);
}
const methods = ["private async activatePipelineTile", "protected async loadContent",
    "private async releaseUnusedResult", "protected async acceptContentResult"]
    .map(name => method(runtime, name)).join("\n");
const source = visibility + `
const TileReadinessState = { Ready: "ready", Cancelled: "cancelled", Failed: "failed", Preparing: "preparing" };
const TileContentKind = { Renderable: "renderable" };
const voxelFailure = () => undefined;
export class Runtime {
${methods}
}
export class Host {
${method(adapter, "public async activate")}
}`;
const js = stripTypeScriptTypes(source, { mode: "transform" });
const { Runtime, Host } = await import("data:text/javascript;base64," + Buffer.from(js).toString("base64"));
const noop = () => {};
const makeContent = () => ({ id: "field", attempts: 0 });
const tile = { id: "coast", activationId: 1 };
const result = handle => ({ kind: "renderable", handle });
function fixture(activate) {
    return Object.assign(new Runtime(), {
        adapter: { activation: { activate } }, provisionalContents: new Set(),
        refreshImplicitChildBounds: noop, refreshNodeReadiness: noop, markDirty: noop,
        events: { emit: noop }, startTiming: noop, invokeHooks: noop, contentLoadContext: noop,
        reportError: noop, recordMetric: noop
    });
}

// A second report arrives before the first promise resolves.
const first = makeContent();
let votes;
const split = fixture(async ({ readiness }) => {
    votes = await Promise.all(["one", "two"].map(h => readiness.ready(first.id, result(h))));
});
await split.activatePipelineTile(tile, [first], 1, new AbortController().signal);
assert.deepEqual(votes, [true, false]);
assert.equal(first.handle, "one");
assert.equal(first.status, "ready");

const failed = makeContent();
let retry;
const onError = fixture(async ({ readiness }) => {
    const reporting = readiness.failed(failed.id, Error("decode"));
    retry = await readiness.ready(failed.id, result("late"));
    await reporting;
});
await onError.activatePipelineTile(tile, [failed], 1, new AbortController().signal);
assert.equal(retry, false);
assert.equal(failed.status, "failed");
assert.equal(failed.handle, undefined);

// Test Babylon's cleanup at the readiness boundary, without a GPU.
for (const kind of ["renderable", "voxels"]) {
    for (const decision of [true, false, "throw"]) {
        const released = [], errors = [];
        const payload = kind === "voxels"
            ? { kind, voxels: { release: () => released.push(kind) } } : result(kind);
        const host = Object.assign(new Host(), {
            load: async () => payload, disposeHandle: h => released.push(h)
        });
        await host.activate({ tile, pendingContents: [makeContent()], signal: new AbortController().signal,
            readiness: {
                ready: async () => {
                    if (decision === "throw") throw Error("rejected");
                    return decision;
                },
                failed: async (_, error) => errors.push(error.message)
            }
        });
        assert.deepEqual(released, decision === true ? [] : [kind]);
        assert.deepEqual(errors, decision === "throw" ? ["rejected"] : []);
    }
}

// Abort after dispatch. The combined loader ignores cancellation.
for (const conditional of [false, true]) {
    const started = Promise.withResolvers(), delayed = Promise.withResolvers();
    const controller = new AbortController(), released = [], content = makeContent();
    const combined = fixture();
    if (conditional) combined.visibilityScopes = new Map([[tile, {}]]);
    combined.adapter.content = { load() { started.resolve(); return delayed.promise; } };
    combined.releaseHandle = async (_, __, handle) => released.push(handle);
    const loading = combined.loadContent(tile, content, controller.signal);
    await started.promise;
    controller.abort();
    if (conditional) await loading;
    delayed.resolve(result("late"));
    await loading;
    await new Promise(resolve => setImmediate(resolve));
    assert.deepEqual(released, ["late"]);
    assert.equal(content.status, "cancelled");
    assert.equal(content.attempts, 0);
    assert.equal(content.handle, undefined);
}
// Wire the extracted host and runtime together. The producer finishes after
// the runtime has already returned its activation slot.
for (const kind of ["renderable", "voxels"]) {
    const started = Promise.withResolvers(), delayed = Promise.withResolvers();
    const controller = new AbortController(), released = [], content = makeContent();
    const host = Object.assign(new Host(), {
        load() { started.resolve(); return delayed.promise; },
        disposeHandle: h => released.push(h)
    });
    let producing;
    const runtime = fixture(context => (producing = host.activate(context)));
    const activation = runtime.activatePipelineTile(tile, [content], 1, controller.signal);
    await started.promise;
    controller.abort();
    await activation;
    assert.equal(content.status, "cancelled");
    assert.deepEqual(released, []);
    delayed.resolve(kind === "renderable" ? result(kind)
        : { kind, voxels: { release: () => released.push(kind) } });
    await producing;
    assert.deepEqual(released, [kind]);
    assert.equal(content.status, "cancelled");
    assert.equal(content.attempts, 0);
    assert.equal(content.handle, undefined);
    assert.equal(content.voxels, undefined);
}
console.log("PASS: duplicate, failure, six adapter outcomes, four late loads");
