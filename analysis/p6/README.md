# P6 | CPU voxel interoperability review

December 31, 2026 · Implementation evidence for [WD02](../../proposals/wd02/README.md) · Informative

## Decision

Reuse the P6 selection and ownership lifecycle for spatial content. A numerical consumer can read a selected grid through its neutral interfaces. Keep the independent TT provider for nonspatial axes and queries that outlive camera selection. This review changes neither the P6 runtime nor the TT wire format.

| Evidence | Revision |
| --- | --- |
| [Neutral grid contract](https://github.com/pandaGaume/3d-tiles-core/blob/ba2623fbc087ca9aa590508bf54efb264edd4511/node/packages/runtime/src/ports/voxels.ts) and [lifecycle tests](https://github.com/pandaGaume/3d-tiles-core/blob/ba2623fbc087ca9aa590508bf54efb264edd4511/node/packages/runtime/tests/voxel-lifecycle.test.ts) | ba2623f |
| [Grid factory](https://github.com/pandaGaume/spacexr-rendering/blob/fe1da9dac4433d30f076ed1c9a863e51c8a685d9/packages/3d-tiles-babylon/src/gltf/voxel-grid.ts), [sentinel handling](https://github.com/pandaGaume/spacexr-rendering/blob/fe1da9dac4433d30f076ed1c9a863e51c8a685d9/packages/3d-tiles-babylon/src/gltf/voxel-metadata.ts) and [fixture](https://github.com/pandaGaume/spacexr-rendering/blob/fe1da9dac4433d30f076ed1c9a863e51c8a685d9/packages/3d-tiles-babylon/tests/voxel-fixture.ts) | fe1da9d |

## What transfers

| P6 behavior | TT consequence |
| --- | --- |
| The first grid coordinate varies fastest. Components are interleaved. | For a compatible physical grid, describe a scalar as [z,y,x] and a vector as [z,y,x,C]. No spatial transpose is needed. A glTF box uses right, forward and up. An ellipsoid uses longitude, latitude and height. Neither implies a TT cube face. |
| Padding has separate before and after counts. | WD02 halos are symmetric. Extract the interior with zero halo, or regenerate both sides from verified neighbors. Never rewrite a one-sided count as a symmetric halo. |
| A sparse accessor replaces entries in a base array. | Unlisted entries can be valid zeroes. A missing tile, a missing sample and an omitted sparse replacement are three separate cases. |
| Each property tests its complete raw tuple for noData. | Emit one independent mask per field. For FLOAT32, compare in source precision. A partially matching vector remains valid. |
| sample returns normalized and transformed values. | Do not apply scale or offset twice. Component-wise scales cannot generally be expressed by one WD02 scalar scale. Choose a decoded target type and quantify rounding before claiming equivalence. |
| The runtime owns accepted buffers. | Read synchronously while resident. Copy before asynchronous work unless a lifetime guarantee exists. A consumer must never release the runtime's grid. Count copies against a separate memory budget. |

A borrowed raw view is possible only when the shape, component order, precision, validity handling, padding and lifetime all agree. Native TT serialization also requires little-endian bytes. The current CPU port has no FLOAT16 value type. The packed half-float SpaceXR star table needs a separate precision policy.

## Reproducible check

With Node.js 24 and the rendering checkout at the revision above, run from the specification repository:

```sh
node analysis/p6/check.mjs ../spacexr-rendering/packages/3d-tiles-babylon
```

The [probe](check.mjs) imports the actual TypeScript grid factory. It supplies prepared, expanded accessors matching the P6 fixture. No binary glTF decoding occurs. The test owns its standalone grid and simulates eviction by calling release. This is a test of the CPU boundary only.

The interior dimensions are [3,2,4] with before [1,0,0] and after [0,1,0]. This yields 48 stored cells, including padding. For interior coordinates the source offset is 1 + x + 4y + 12z. The destination is x + 3y + 6z. A flat prefix copy would include padding and lose valid values.

| Measurement | Result |
| --- | ---: |
| Expanded P6 attribute buffers | 816 bytes |
| Interior cells checked after release | 24 |
| Decoded FP32 temperature, velocity and quality | 480 bytes |
| Three byte-per-sample masks | 72 bytes |
| Owned snapshot after release | 552 bytes |
| Borrowed view after release | 0 bytes |

The probe passed at the pinned revision. These counts exclude object overhead, framing and temporary allocations. The quality field changes from normalized UINT8 to rounded FLOAT32. The difference in size is specific to this padded fixture and is no compression benchmark.

## Remaining checks

The [upstream report](https://github.com/pandaGaume/3d-tiles-core/blob/ba2623fbc087ca9aa590508bf54efb264edd4511/docs/3d-tiles-2-voxels.md) records framework and browser tests separately. This audit did not rerun them. It does not validate network loading, a full TT round trip, GPU presentation, geodetic resampling or real weather data.

Before freezing a common interface, check P7 time selection, cancellation of stale requests, the lifetime of retained snapshots across refresh and cache identity across forecast revisions. Keep glTF parsing in the host adapter. Preserve the separation between a native voxel payload and an optional DOTV_tensor_tiles link.
