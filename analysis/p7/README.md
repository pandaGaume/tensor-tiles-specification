# P7 · Selecting a forecast from a scene

Informative interoperability note. This review leaves the Tensor Tiles draft and the optional glTF extension unchanged.

Two forecasts cover the same coast at noon. Revision 8 corrects the current velocity in revision 7. A viewer can choose the right spatial branch with P7. The solver still needs a catalog entry that identifies the corresponding field and its sampling grid. The same seabed and optical lookup table can serve both forecasts.

## What the probe found

The [Babylon adapter](https://github.com/pandaGaume/spacexr-rendering/blob/fce0f456d35ea2c67bcac626c1970452bab12251/packages/3d-tiles-babylon/src/gltf/node-visibility.ts) validates the document and detaches the conditions. The [runtime](https://github.com/pandaGaume/3d-tiles-core/blob/bfe01ba9db1f147d5648136a1bf9b681e77acca9/node/packages/runtime/src/runtime/node-visibility.ts) evaluates them. Both branches in the fixture require the exact string `2026-12-31T12:00Z` and a numeric revision.

| Host input | Eligible branches |
| --- | --- |
| Noon and number 7 | A |
| Noon and number 8 | B |
| Noon and string `"7"` | Neither |
| `2026-12-31T12:00:00Z` and number 7 | Neither |
| 13:00, revision omitted, default visibility | Both |
| 13:00, revision omitted, explicit `visible: false` | Neither |

A missing key triggers the static fallback for the entire rule. Even a known timestamp mismatch cannot prevent both default-visible branches from appearing. For mutually exclusive forecast branches, set the static flag to false and submit both keys together. Keep unconditional context such as bathymetry outside those branches. A hidden ancestor excludes every descendant.

The host compares scalar values directly. Agree on a timestamp representation at catalog ingestion. Keep revision types intact. A document declaring a string revision outside its numeric domain fails validation. The same value supplied as a frame key simply fails to match.

The [host API](https://github.com/pandaGaume/3d-tiles-core/blob/bfe01ba9db1f147d5648136a1bf9b681e77acca9/docs/3d-tiles-2-visibility.md) distinguishes two calls worth checking in a viewer. On a stationary camera, `processFrame()` retains the last keys. Calling `update(camera)` clears them. Pass the full snapshot on camera updates.

## Proposed application policy

1. Resolve the complete scene selection against the catalog. If the mapping is missing or ambiguous, withhold the forecast overlay. Keep a missing mapping distinct from a missing tile or a failed fetch.
2. For a cube, resolve the time slice through the catalog. For a regular grid with a time axis, locate the block and the sample within it. Two times in one block can share a download.
3. Cache immutable blocks by dataset identity, dataset revision, root, levels and indices. Include the field projection when it changes the returned representation. A scene revision can reuse a block if the catalog still points to the same immutable data. Conversely, a corrected field needs a new data revision even when its scene timestamp stays fixed.
4. Track each active request separately from its cache key. On A → B → A, cancel the first A and check the current request token before publishing a result. In the probe, the first producer ignores cancellation. The runtime helper rejects the wait and later calls the supplied release callback exactly once. The second A completes independently. Follow the [P6 ownership rules](../p6/README.md) for borrowed voxel buffers.

A useful integration test would hold the camera fixed, change only the forecast revision and count actual requests for velocity, bathymetry and the optical table. Only velocity should require a new download when the other two blocks remain resident and unchanged.

## Reproduce

Use Node.js 24 and trusted checkouts of 3d-tiles-core at `bfe01ba9db1f147d5648136a1bf9b681e77acca9` and spacexr-rendering at `fce0f456d35ea2c67bcac626c1970452bab12251`. From the specification root, run

```sh
node analysis/p7/check.mjs ../3d-tiles-core ../spacexr-rendering
```

[check.mjs](check.mjs) passed on Node 24.24.0. It transforms three TypeScript files in memory and resolves the adapter's error class directly from the runtime source. Node may print an experimental API warning. The three files were identical at the later heads `985eeda` and `aba9a57`.

The fixture exercises the mapper, visibility scopes and cancellation helper. It supplies its own document fragment, abort signal and release callback. It does not run the frame scheduler, a catalog, network I/O, a glTF loader or GPU rendering.
