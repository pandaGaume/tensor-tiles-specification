# P8 · Who releases a tile after cancellation?

A viewer switches forecasts while Babylon is loading an ocean field. The old request can still return a grid after the runtime has moved on. Which component releases it?

With separate activation and presentation adapters, Babylon owns the result until `await readiness.ready(contentId, result)` returns true. With a combined content loader, the runtime receives the result and releases unused resources. This distinction matters when a solver and a viewer share a cache.

This interoperability note covers SpaceXR's implementation. It leaves the Tensor Tiles format and glTF extension unchanged.

## Results

The [probe](check.mjs) passed all 12 cases on Node.js 24.24.0.

| Cases | Situation | Observed behavior |
| ---: | --- | --- |
| 1 | Two distinct handles offered for the same content before the first promise resolves | The first offer succeeds. The second returns false. The first handle stays attached. |
| 1 | A producer offers a handle while failure reporting is pending | The offer returns false. The content stays failed. |
| 6 | Babylon offers a renderable or voxel grid. The callback accepts, declines or throws. | Acceptance leaves the resource intact. A decline or exception triggers one cleanup call. An exception also triggers a failure report. |
| 2 | A combined loader ignores cancellation, with and without a visibility rule | The runtime releases the late handle once. The canceled attempt costs no retry. With a rule, the runtime returns before the loader completes. Without one, it awaits the loader. |
| 2 | Babylon finishes a renderable or voxel grid after the runtime returns from a canceled activation | The runtime declines the late offer. Babylon releases it once. The tile stays canceled and retains neither resource. |

The duplicate case uses **two distinct handles**. Never offer the same resource twice. Releasing a rejected alias could invalidate the accepted handle.

## Implications for Tensor Tiles

Consider two forecast revisions that share one optical lookup table. If the scene releases its grid while a solver is reading the table, the solver still needs valid bytes.

- Give each consumer its own release operation when sharing an immutable cache entry. Keep the underlying storage alive until the last consumer finishes. For a borrowed P6 grid without a retention mechanism, copy the required samples and validity mask before asynchronous work.
- Track the active request separately from the block identity. When the viewer returns to revision A, an old A response still belongs to the canceled request. See the [P7 selection review](../p7/README.md).
- Keep glTF loading in the host adapter. A Tensor Tiles reader can decode the binary payload independently. It needs no Babylon scene or glTF parser.
- Treat a canceled request and reclaimed memory as separate events. Account for outstanding producer work until cleanup completes.

Before adopting shared storage, test two independent consumers against the actual cache. Release the scene first, verify the solver can still read the expected samples and mask, then release the solver and count one final storage cleanup. Repeat in reverse order and with eviction pending. The current probe does not establish that guarantee.

## Reproduce

Use trusted checkouts of [3d-tiles-core](https://github.com/pandaGaume/3d-tiles-core/commit/985eedae52d77165f58f48fa4a26a375458bb74d) at `985eedae52d77165f58f48fa4a26a375458bb74d` and [spacexr-rendering](https://github.com/pandaGaume/spacexr-rendering/commit/aba9a57b8d04e2066044652c71b7d683a949d743) at `aba9a57b8d04e2066044652c71b7d683a949d743`. Run from the specification root with Node.js 24.

```sh
node analysis/p8/check.mjs ../3d-tiles-core ../spacexr-rendering
```

The probe extracts four methods from [TileRuntime](https://github.com/pandaGaume/3d-tiles-core/blob/985eedae52d77165f58f48fa4a26a375458bb74d/node/packages/runtime/src/runtime/tile-runtime.ts) and the [Babylon activation method](https://github.com/pandaGaume/spacexr-rendering/blob/aba9a57b8d04e2066044652c71b7d683a949d743/packages/3d-tiles-babylon/src/gltf/gltf-tile-adapter.ts). It loads the runtime visibility helper and transforms TypeScript in memory. Node may print an experimental API warning. Source layout changes may require updating the extractor.

Synthetic loaders control completion order. Counters replace disposal and release operations. The fixture stubs events, hooks, metrics, voxel validation and spatial updates. It checks ownership decisions and calls to cleanup functions. It does not measure GPU memory, run a renderer, decode payloads or exercise the full frame scheduler. The upstream [acceptance report](https://github.com/pandaGaume/3d-tiles-core/blob/985eedae52d77165f58f48fa4a26a375458bb74d/docs/3d-tiles-2-support.md) covers the broader test suite.
